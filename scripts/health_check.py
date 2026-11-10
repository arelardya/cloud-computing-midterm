"""Non-mutating health check through Nginx. Exit nonzero on failure."""
import argparse
import json
import time
from urllib.error import URLError
from urllib.request import urlopen


def check(base_url, timeout=60):
    deadline = time.monotonic() + timeout
    last_error = "no response"
    while time.monotonic() < deadline:
        try:
            with urlopen(base_url.rstrip("/") + "/api/reports", timeout=3) as response:
                if response.status != 200 or not isinstance(json.load(response), list):
                    raise ValueError("API must return HTTP 200 and a JSON list")
            with urlopen(base_url.rstrip("/") + "/", timeout=3) as response:
                if response.status != 200 or 'id="report-form"' not in response.read().decode():
                    raise ValueError("Frontend page is missing the reporting form")
            print("Health check passed: Nginx frontend and reports API")
            return
        except (URLError, OSError, ValueError) as error:
            last_error = str(error)
            time.sleep(1)
    raise RuntimeError(f"Health check failed: {last_error}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url", nargs="?", default="http://127.0.0.1:18080")
    parser.add_argument("--timeout", type=int, default=60)
    args = parser.parse_args()
    try:
        check(args.url, args.timeout)
    except RuntimeError as error:
        raise SystemExit(str(error))
