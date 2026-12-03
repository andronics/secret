# Quick Start

From nothing to a working secret in a few minutes. Everything else is in [API Reference](API-Reference).

## Prerequisites

- Python >= 3.13 and [uv](https://docs.astral.sh/uv/)
- Nothing else: no accounts, services or network access.

## Install

```sh
uv add git+https://github.com/andronics/secret@v1.0.0
```

This pins release 1.0.0. For a newer one, change the tag: see
[Releases](https://github.com/andronics/secret/releases).
Install from the URL: the project called `secret` on PyPI is unrelated.

## First run

Save this as `demo.py` and run `uv run python demo.py`:

```python
from pathlib import Path
from tempfile import TemporaryDirectory

from secret import read_secret_dir

with TemporaryDirectory() as directory:
    Path(directory, "token").write_text("hunter2\n", encoding="utf-8")
    token = read_secret_dir(Path(directory))["token"]

print(token)
print(repr(token))
print(token.reveal())
```

It prints:

```text
********
Secret('********')
hunter2
```

In a real program you pass the mount point, such as `Path("/run/secrets")`.

## Next steps

- [API Reference](API-Reference): the public API
- [Troubleshooting](Troubleshooting) if something doesn't work
