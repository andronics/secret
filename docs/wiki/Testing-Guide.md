# Testing Guide

## Running the tests

```sh
uv run pytest                                            # unit tests, with an 80% coverage floor
uv run pytest tests/unit/test_version.py --no-cov        # a subset, no coverage floor
RUN_INTEGRATION=1 uv run pytest -m integration --no-cov  # integration tests (real external systems), no coverage floor
```

CI runs the unit tests on every supported Python version, together with ruff, mypy (strict), the wiki checks and the manifest checks. All of them block a merge.

On a self-hosted runner (the `CI_RUNNER` variable) CI installs no system packages: the ones `contrib/system-packages.txt` lists for a job must already be installed. With `apt-get` they are checked with `dpkg-query`; without `apt-get` but with `pacman`, the `pacman-build:` and `pacman-runtime:` names are checked with `pacman -T`, and a list with apt names but no pacman names fails.

## Test layout

| Path | What goes there |
|---|---|
| `tests/unit/` | Fast and offline: no network, no real external systems. Most tests. |
| `tests/integration/` | Real dependencies, marked `@pytest.mark.integration`; skipped unless `RUN_INTEGRATION=1` |

`tests/unit/test_secret.py` covers masking, comparison, the directory reader and `SecretError`. It uses
pytest's `tmp_path` and `caplog`; there are no test data files. Failures that depend on permissions or
timing are faked by patching `Path.stat` (`refuse_stat`) or `Path.read_text` with `monkeypatch`, so they run
as any user, root included. `test_unreadable_file` is skipped
when run as root, which can read a file whatever its mode.

## The charter suite

The package claims `charter-v1` in `[tool.charter]`. Run its suite with:

```sh
uv run python -m charter
```

`sh scripts/checks.sh` runs it too (`scripts/checks.d/90-project-charter.sh`), on one Python version.

One of its tests compares the public names and signatures with `charter-surface.json`. After a deliberate
change to them, or when the charter pin moves, rewrite the file and commit the difference:

```sh
uv run python -m charter.suite.surface
```

## Writing tests

- Every behaviour change needs a test that fails without it. A bug fix starts with the failing test.
- Assert outcomes (outputs, side effects, errors), not internal calls.
- Use placeholders for anything that looks real: `example.org`, `192.0.2.0/24`, fake tokens.
- Don't lower the coverage floor or skip a test to make CI pass.

Use real files under `tmp_path` for the directory reader. Test that a secret doesn't appear somewhere with a
sentinel value, and assert it is absent from the output.
