# API Reference

## Public API

Import every name from `secret`. Anything not listed here is internal.

### `Secret(value: str)`

A secret value. Raises `TypeError` if `value` isn't a `str` (`bytes` and another `Secret` included).

| Use | Result |
|---|---|
| `s.reveal()` | the value |
| `str(s)`, `f"{s}"`, `"%s" % s` | `********` |
| `repr(s)`, `f"{s!r}"` | `Secret('********')` |
| `f"{s:>10}"` | the mask, formatted as asked |
| `bool(s)` | `False` only when the value is empty |
| `s == other` | compares two `Secret` values in constant time; never equal to a `str` |
| `hash(s)` | the value's hash, so a `Secret` can be a set member or dictionary key |

```python
from secret import Secret

token = Secret("hunter2")
header = {"Authorization": f"Bearer {token.reveal()}"}
```

### `MASK: str`

`"********"`, what a `Secret` shows. Use it to mask other output the same way.

### `read_secret_dir(directory: Path) -> Mapping[str, Secret]`

Reads each regular file in `directory` as a `Secret`, keyed by file name, in name order. The mapping is
read-only.

- A symlink to a regular file counts, so a Kubernetes secret volume works.
- Names starting with a dot are skipped, as are subdirectories. It doesn't recurse.
- Line breaks are normalised: every CRLF or lone CR in the file, inside the value too, reads as LF. Then
  one trailing LF is removed. Other whitespace stays.
- A missing directory gives an empty mapping.

```python
from pathlib import Path

from secret import read_secret_dir

secrets = read_secret_dir(Path("/run/secrets"))
password = secrets.get("db_password")
```

Raises `SecretError` if the path can't be listed (it isn't a directory, or permission is denied), or a
file can't be read or isn't UTF-8. One bad file fails the whole call. One case doesn't raise it: see
[Troubleshooting](Troubleshooting).

### `SecretError(Exception)`

A secret can't be read. The message names the directory or file, never a value. `SecretError.category` is
`"invalid"`.

### `__version__: str`, `__description__: str`

The installed package's version and description.

## Stability

The public API follows [semantic versioning](https://semver.org/): breaking changes only in a major
release, and they're announced in the CHANGELOG. The first release will be 1.0.0; until then it may change.
The names and signatures are recorded in `charter-surface.json`, and CI fails if they differ from it.

Coming from `interpose.secret` (v0.5.0): import from `secret`, and catch `SecretError` where you caught
`ConfigError` around `read_secret_dir`. Nothing else changes.
