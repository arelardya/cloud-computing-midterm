import concurrent.futures
import http.client
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

from app import TaskServer, TaskStore


class APITests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.start_server()

    def start_server(self):
        self.server = TaskServer(("127.0.0.1", 0), TaskStore(self.directory.name))
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def stop_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def tearDown(self):
        self.stop_server()
        self.directory.cleanup()

    def request(self, method="GET", path="/tasks", value=None, raw=None, headers=None):
        body = raw if raw is not None else (
            json.dumps(value).encode() if value is not None else None
        )
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            connection.request(method, path, body, headers or {"Content-Type": "application/json"})
            response = connection.getresponse()
            self.assertIn("application/json", response.getheader("Content-Type"))
            return response.status, json.loads(response.read())
        finally:
            connection.close()

    def test_crud_and_normalization(self):
        self.assertEqual(self.request(), (200, []))
        task = {"title": "Finish API", "assignee": "Farrel", "note": ""}
        self.assertEqual(self.request("POST", value={"title": " Finish API ", "assignee": "Farrel"}), (201, task))
        self.assertEqual(self.request(), (200, [task]))
        self.assertEqual(self.request("DELETE", "/tasks?index=0"), (200, {"deleted": task}))
        self.assertEqual(self.request(), (200, []))

    def test_invalid_bodies_do_not_mutate_data(self):
        for value in [{}, [], {"title": " "}, {"title": 3}, {"title": "x", "note": None}, {"title": "x" * 201}, {"title": "x", "extra": "y"}]:
            with self.subTest(value=value):
                self.assertEqual(self.request("POST", value=value)[0], 400)
        for body in [b"{", b"\xff", b"", b"[" * 2000]:
            self.assertEqual(self.request("POST", raw=body)[0], 400)
        self.assertEqual(self.request("POST", raw=b"{}", headers={"Content-Type": "text/plain"})[0], 400)
        self.assertEqual(self.request("POST", raw=b"x" * 17000)[0], 413)
        self.assertEqual(self.request(), (200, []))

    def test_invalid_index_and_missing_routes(self):
        self.request("POST", value={"title": "Keep me"})
        for query in ["", "?index=", "?index=-1", "?index=no", "?index=1.2", "?index=0&index=0"]:
            with self.subTest(query=query):
                self.assertEqual(self.request("DELETE", "/tasks" + query)[0], 400)
        self.assertEqual(self.request("DELETE", "/tasks?index=2")[0], 404)
        self.assertEqual(self.request("DELETE", "/tasks?index=" + "9" * 100)[0], 404)
        self.assertEqual(self.request(path="/missing")[0], 404)
        self.assertEqual(self.request("PUT")[0], 405)
        self.assertEqual(len(self.request()[1]), 1)

    def test_data_survives_server_restart_and_fresh_process(self):
        self.request("POST", value={"title": "Persistent ✓"})
        self.stop_server()
        self.start_server()
        self.assertEqual(self.request()[1][0]["title"], "Persistent ✓")
        # A separate interpreter proves the state does not depend on Python memory.
        result = subprocess.run(
            [sys.executable, "-c", "from app import TaskStore; import sys; print(TaskStore(sys.argv[1]).list_tasks()[0]['title'])", self.directory.name],
            cwd=Path(__file__).resolve().parents[1], check=True, capture_output=True, text=True,
        )
        self.assertEqual(result.stdout.strip(), "Persistent ✓")

    def test_corrupt_storage_is_preserved(self):
        path = Path(self.directory.name) / "tasks.json"
        for contents in ["broken JSON", "{}", '[{"title":3}]']:
            path.write_text(contents)
            with self.assertLogs(level="ERROR"):
                self.assertEqual(self.request()[0], 500)
                self.assertEqual(self.request("POST", value={"title": "New"})[0], 500)
            self.assertEqual(path.read_text(), contents)

    def test_concurrent_posts_do_not_lose_data(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(lambda i: self.request("POST", value={"title": f"Task {i}"}), range(20)))
        self.assertTrue(all(status == 201 for status, _ in results))
        self.assertEqual({task["title"] for task in self.request()[1]}, {f"Task {i}" for i in range(20)})


if __name__ == "__main__":
    unittest.main()
