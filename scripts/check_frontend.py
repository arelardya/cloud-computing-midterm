"""Check inline vanilla JavaScript syntax with Node.js (no npm install needed)."""
from html.parser import HTMLParser
from pathlib import Path
import subprocess


class Scripts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.code = []

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.active = "src" not in dict(attrs)

    def handle_endtag(self, tag):
        if tag == "script":
            self.active = False

    def handle_data(self, data):
        if self.active:
            self.code.append(data)


if __name__ == "__main__":
    parser = Scripts()
    parser.feed(Path("frontend/index.html").read_text())
    if not parser.code:
        raise SystemExit("No inline frontend JavaScript found")
    subprocess.run(["node", "--check"], input="\n".join(parser.code), text=True, check=True)
    print("Frontend JavaScript syntax passed")
