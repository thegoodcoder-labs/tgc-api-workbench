"""Exercise the bundled Postman requests against an isolated loopback fixture."""
import argparse
from contextlib import contextmanager
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
from threading import Event, Thread
from urllib.parse import urlsplit

HOST = "127.0.0.1"
COLLECTION = Path(__file__).with_name("auth.postman_collection.json")
EXPECTED = {
    "member": (200, "Bearer fixture-member"),
    "anonymous": (401, None),
    "expired": (401, "Bearer fixture-expired"),
}


def environment(path):
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))["values"]
        values = {row["key"]: row["value"] for row in rows if row["enabled"] is True}
        url = urlsplit(values["baseUrl"])
        if (len(rows) == len(values) == 2 and values["workspace"] in ("local", "sandbox")
                and url.port and url.port >= 1024 and values["baseUrl"] == f"http://{HOST}:{url.port}"):
            return values["workspace"], url.port
    except (OSError, KeyError, ValueError, TypeError, AttributeError):
        pass
    raise ValueError("Invalid environment. Use a bundled loopback environment.")


class Fixture(BaseHTTPRequestHandler):
    timeout = 3

    def log_message(self, *_):
        # Do not log request headers, URLs or client information.
        pass

    def do_GET(self):
        if self.path != f"/{self.server.workspace}/me":
            self.send_error(404)
            return
        authorized = self.headers.get_all("Authorization") == ["Bearer fixture-member"]
        body = json.dumps({"authenticated": authorized,
                           "workspace": self.server.workspace}).encode()
        self.send_response(200 if authorized else 401)
        if not authorized:
            self.send_header("WWW-Authenticate", "Bearer")
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


@contextmanager
def fixture(workspace, port=0):
    with ThreadingHTTPServer((HOST, port), Fixture) as server:
        server.workspace = workspace
        thread = Thread(target=server.serve_forever, args=(0.05,), daemon=True)
        thread.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            thread.join()


def run(workspace):
    items = json.loads(COLLECTION.read_text(encoding="utf-8"))["item"]
    if [item["name"] for item in items] != list(EXPECTED):
        raise ValueError("Unexpected collection cases.")
    results = []
    with fixture(workspace) as port:
        for item in items:
            name, request = item["name"], item["request"]
            if request["method"] != "GET" or request["url"] != "{{baseUrl}}/{{workspace}}/me":
                raise ValueError("Unexpected collection endpoint.")
            status, credential = EXPECTED[name]
            expected = [{"key": "Authorization", "value": credential}] if credential else []
            if request["header"] != expected:
                raise ValueError("Unexpected collection headers.")
            headers = {row["key"]: row["value"] for row in request["header"]}
            conn = HTTPConnection(HOST, port, timeout=3)
            try:
                conn.request("GET", f"/{workspace}/me", headers=headers)
                response = conn.getresponse()
                payload = json.loads(response.read())
                if (response.status != status
                        or payload != {"authenticated": name == "member", "workspace": workspace}):
                    raise ValueError(f"Unexpected response for {name}.")
                results.append({"case": name, "status": response.status})
            finally:
                conn.close()
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("serve", "run"):
        command = commands.add_parser(name)
        command.add_argument("--environment", type=Path, required=True)
        if name == "run":
            command.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        workspace, port = environment(args.environment)
        if args.command == "serve":
            with fixture(workspace, port):
                print(f"Serving {workspace} on http://{HOST}:{port}", flush=True)
                try:
                    Event().wait()
                except KeyboardInterrupt:
                    return 0
        results = run(workspace)
        if args.report:
            try:
                with args.report.open("x", encoding="utf-8") as output:
                    output.write(json.dumps(results, indent=2) + "\n")
            except OSError as exc:
                raise ValueError("Cannot create report. Choose a new writable path.") from exc
        for row in results:
            print(row["case"], row["status"])
        return 0
    except ValueError as exc:
        print(exc, file=sys.stderr)
    except (KeyError, TypeError, OSError):
        print("Check the collection and local port availability.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
