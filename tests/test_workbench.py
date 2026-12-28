import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / "environments/local.postman_environment.json"


class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="api workbench ")
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.env = self.directory / "local environment.json"
        shutil.copyfile(ENV, self.env)

    def cli(self, *args):
        return subprocess.run([sys.executable, "-B", ROOT / "workbench.py", "run", *args],
                              cwd=self.directory, capture_output=True, text=True, timeout=10)

    def test_results_and_no_secrets(self):
        dest = self.directory / "my report.json"
        result = self.cli("--environment", self.env, "--report", dest)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout.splitlines(), ["member 200", "anonymous 401", "expired 401"])
        rows = json.loads(dest.read_text())
        self.assertEqual(rows, [{"case": name, "status": code} for name, code in
                               [("member", 200), ("anonymous", 401), ("expired", 401)]])

    def test_helpful_error_for_missing_flag(self):
        result = self.cli()
        self.assertEqual(result.returncode, 2)
        self.assertIn("--environment", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_read_only_and_existing_report(self):
        dest = self.directory / "prior.json"
        dest.write_text("preserve")
        dest.chmod(0o400)
        result = self.cli("--environment", self.env, "--report", dest)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(dest.read_text(), "preserve")
        self.assertIn("report", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_no_network_for_foreign_environment(self):
        self.env.write_text(self.env.read_text().replace("127.0.0.1", "example.invalid"))
        result = self.cli("--environment", self.env)
        self.assertEqual(result.returncode, 1)
        self.assertIn("environment", result.stderr)
        self.assertNotIn("example.invalid", result.stderr)

    def test_invalid_or_truncated_input(self):
        for source in ["{", "[]", '{"values":[]}']:
            self.env.write_text(source)
            result = self.cli("--environment", self.env)
            self.assertEqual(result.returncode, 1)
            self.assertIn("environment", result.stderr)

    def test_second_environment(self):
        result = self.cli("--environment", ROOT / "environments/sandbox.postman_environment.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("member 200", result.stdout)

    def test_fixture_denies_missing_credentials_and_other_workspaces(self):
        from http.client import HTTPConnection
        import workbench

        with workbench.fixture("sandbox") as port:
            for path, status in [("/local/me", 404), ("/sandbox/me", 401)]:
                with self.subTest(path=path):
                    connection = HTTPConnection("127.0.0.1", port, timeout=2)
                    try:
                        connection.request("GET", path)
                        response = connection.getresponse()
                        self.assertEqual(response.status, status)
                        if status == 401:
                            self.assertEqual(response.getheader("WWW-Authenticate"), "Bearer")
                    finally:
                        connection.close()

    def test_collection_cannot_omit_expired_case_or_replace_it_with_anonymous(self):
        from unittest.mock import patch
        import workbench

        collection = json.loads(workbench.COLLECTION.read_text())
        edited = self.directory / "edited.json"
        collection["item"][-1]["request"]["header"] = []
        with patch.object(workbench, "COLLECTION", edited):
            for length in (3, 2):
                edited.write_text(json.dumps({"item": collection["item"][:length]}))
                with self.subTest(length=length), self.assertRaises(ValueError):
                    workbench.run("local")
