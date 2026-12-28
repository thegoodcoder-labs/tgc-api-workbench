# API Workbench

![The Good Coder Labs · API Workbench · Developer Tools](docs/cover.svg)

[Português](README.pt-BR.md) · Developer Tools · Pre-1.0

Check how an HTTP client handles a valid fixture, missing authentication and an expired fixture before connecting to an API. The collection runs against a disposable local server. Both environments use synthetic data. Python 3.11+ is the only runtime requirement for the built-in runner.

## Quick start

From the project directory, run the following command. No package installation, account or network service is required. Allow local loopback connections.

```sh
python3 -B workbench.py run --environment environments/local.postman_environment.json
```

Expected stdout, in order, with exit code 0 and empty stderr:

```text
member 200
anonymous 401
expired 401
```

The two 401 responses are expected denials. Each response includes the selected workspace and authentication result. The server closes on completion. Replace `local` in the filename with `sandbox` for the second environment.

## Run in Postman

1. Run `python3 -B workbench.py serve --environment environments/local.postman_environment.json`.
2. Import [the collection](auth.postman_collection.json) and the [local environment](environments/local.postman_environment.json) in a desktop client. Select that environment. Check that baseUrl points at the printed loopback address. Run all three requests. Expect nine passing assertions.
3. Press Ctrl+C to stop serving. To switch, repeat with the [sandbox environment](environments/sandbox.postman_environment.json) in both places. Remove imported copies when done.

The local endpoint is GET /local/me on port 8765, or GET /sandbox/me on 8766. The wrong workspace returns 404. A busy port causes exit 1. Stop your own previous fixture or use the other environment. Never supply real credentials. This example matches static fixture labels. It does not issue tokens, verify expiry times or implement production authentication.

## CLI contract

| Command after `python3 -B workbench.py` | stdout | stderr | Exit |
|---|---|---|---|
| `run --environment environments/local.postman_environment.json --report "my report.local.json"` | Three lines above | Empty | 0 |
| `run` | Empty | Usage and missing flag | 2 |
| Same report command with an existing read-only file | Empty | Cannot create report | 1 |
| `serve --environment environments/sandbox.postman_environment.json` | Listening address | Empty | 0 after Ctrl+C |

Use a new filename under an existing writable directory. Only case names and statuses are saved. Remove the generated report when done. The Python runner reads the three bundled GET cases, starts a server on an ephemeral loopback port and checks status and body independently. It never evaluates collection JavaScript or follows redirects. Use the Postman collection runner to exercise the JavaScript assertions. This tool does not run arbitrary collections.

## Development and ownership

Run `python3 -B -m unittest discover -s tests -v` from this directory. Tests include paths with spaces, missing flags and read-only output. For a failed change, stop the server and restore the last reviewed collection, environments and runner together through a revert PR.

The Good Coder Labs · Maintainer [LuccaGianKolenez](https://github.com/LuccaGianKolenez) · [MIT](LICENSE) · [Security](SECURITY.md) · [Changes](CHANGELOG.md) · [Contribution guide](https://github.com/thegoodcoder-labs/.github/blob/main/CONTRIBUTING.md) · [Conduct](https://github.com/thegoodcoder-labs/.github/blob/main/CODE_OF_CONDUCT.md) · [Brand terms](https://github.com/thegoodcoder-labs/.github/blob/main/TRADEMARKS.md). Postman is referenced for interoperability. No endorsement is implied.
