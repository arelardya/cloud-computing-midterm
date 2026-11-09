"""Task API with JSON file storage. Run one server process per data directory."""

import json
import logging
import os
from pathlib import Path
import re
import tempfile
from threading import Lock
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


MAX_BODY_BYTES = 16_384
FIELD_LIMITS = {
    "title": 200,
    "facility": 200,
    "location": 100,
    "assignee": 100,
    "reporter": 100,
    "description": 1000,
    "note": 1000,
}


class APIError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def validate_task(value):
    if not isinstance(value, dict):
        raise APIError(400, "body must be a JSON object")
    if set(value) - FIELD_LIMITS.keys():
        raise APIError(400, "unknown task field")
    task = {}
    for name, limit in FIELD_LIMITS.items():
        if name not in value:
            continue
        field = value.get(name, "")
        if not isinstance(field, str):
            raise APIError(400, f"{name} must be a string")
        field = field.strip()
        if len(field) > limit:
            raise APIError(400, f"{name} must be at most {limit} characters")
        task[name] = field
    if not task.get("title") and not task.get("facility"):
        raise APIError(400, "title or facility is required")
    # Maintain title/assignee/note keys for backward compatibility if title was used
    if "title" in value and "facility" not in value:
        task.setdefault("assignee", "")
        task.setdefault("note", "")
    return task


class TaskStore:
    def __init__(self, directory):
        filename = os.environ.get("STORAGE_FILE", "tasks.json")
        self.path = Path(directory) / filename
        self.lock = Lock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write([])

    def _read(self):
        try:
            tasks = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(tasks, list):
                raise ValueError("storage must be a list")
            for task in tasks:
                validate_task(task)
            return tasks
        except (OSError, ValueError, APIError) as error:
            raise APIError(500, "task storage could not be read") from error

    def _write(self, tasks):
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.path.parent,
                prefix=".tasks-", suffix=".tmp", delete=False,
            ) as output:
                temporary = Path(output.name)
                json.dump(tasks, output, ensure_ascii=False, indent=2)
                output.write("\n")
                output.flush()
                os.fsync(output.fileno())
            os.replace(temporary, self.path)
        except OSError as error:
            raise APIError(500, "task storage could not be written") from error
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def list_tasks(self):
        with self.lock:
            return self._read()

    def add(self, task):
        with self.lock:
            tasks = self._read()
            tasks.append(task)
            self._write(tasks)
        return task

    def delete(self, index):
        with self.lock:
            tasks = self._read()
            if index >= len(tasks):
                raise APIError(404, "task index not found")
            deleted = tasks.pop(index)
            self._write(tasks)
        return deleted


class TaskHandler(BaseHTTPRequestHandler):
    # One request per connection also prevents unread invalid bodies being reused.
    protocol_version = "HTTP/1.0"
    server_version = "TaskAPI/1.0"

    def send_json(self, status, value):
        body = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_error(self, code, message=None, explain=None):
        self.send_json(code, {"error": message or "request failed"})

    def read_task(self):
        if self.headers.get("Transfer-Encoding"):
            raise APIError(400, "transfer encoding is not supported")
        if self.headers.get_content_type() != "application/json":
            raise APIError(400, "Content-Type must be application/json")
        lengths = self.headers.get_all("Content-Length", [])
        if len(lengths) != 1 or not re.fullmatch(r"[0-9]+", lengths[0]):
            raise APIError(400, "a valid Content-Length is required")
        if len(lengths[0]) > 10:
            raise APIError(413, "request body is too large")
        length = int(lengths[0])
        if length > MAX_BODY_BYTES:
            raise APIError(413, "request body is too large")
        if length == 0:
            raise APIError(400, "body must contain valid JSON")
        raw = self.rfile.read(length)
        if len(raw) != length:
            raise APIError(400, "incomplete request body")
        try:
            value = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError, RecursionError) as error:
            raise APIError(400, "body must contain valid UTF-8 JSON") from error
        return validate_task(value)

    def handle_api(self):
        try:
            url = urlsplit(self.path)
            if url.path not in ("/reports", "/tasks"):
                raise APIError(404, "route not found")
            store = self.server.store
            if self.command == "GET":
                self.send_json(200, store.list_tasks())
            elif self.command == "POST":
                self.send_json(201, store.add(self.read_task()))
            elif self.command == "DELETE":
                query = parse_qs(url.query, keep_blank_values=True)
                indices = query.get("index", [])
                if len(indices) != 1 or not re.fullmatch(r"[0-9]+", indices[0]):
                    raise APIError(400, "index must be a non-negative integer")
                # Longer values cannot refer to an in-memory list position.
                if len(indices[0].lstrip("0")) > 18:
                    raise APIError(404, "task index not found")
                index = int(indices[0].lstrip("0") or "0")
                self.send_json(200, {"deleted": store.delete(index)})
            else:
                raise APIError(405, "method not allowed")
        except APIError as error:
            if error.status == 500:
                logging.exception("Task storage failure")
            self.send_json(error.status, {"error": str(error)})
        except (TimeoutError, ValueError):
            self.send_json(400, {"error": "invalid or incomplete request"})

    do_GET = handle_api
    do_POST = handle_api
    do_DELETE = handle_api
    do_PUT = handle_api
    do_PATCH = handle_api
    do_OPTIONS = handle_api


class TaskServer(ThreadingHTTPServer):
    def __init__(self, address, store):
        self.store = store
        super().__init__(address, TaskHandler)

    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(10)
        return connection, address


def main():
    logging.basicConfig(level=logging.INFO)
    directory = os.environ.get("DATA_DIR", "/var/lib/backend_data")
    port = int(os.environ.get("PORT", "8000"))
    with TaskServer(("0.0.0.0", port), TaskStore(directory)) as server:
        logging.info("Task API listening on port %s", port)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
