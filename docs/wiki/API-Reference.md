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
- Names starting with a dot are skipped. So is anything that doesn't lead to a regular file: a
  subdirectory, a dangling link, a link loop. It doesn't recurse.
- The value is the file as written, minus exactly one trailing LF or CRLF. Line breaks inside it, a lone
  trailing CR and other whitespace stay.
- A missing directory gives an empty mapping.

```python
from pathlib import Path

from secret import read_secret_dir

secrets = read_secret_dir(Path("/run/secrets"))
password = secrets.get("db_password")
```

Raises `SecretError` if the path can't be listed (it isn't a directory, permission is denied, or it
holds a NUL byte), or an entry can't be examined or read, or a file isn't UTF-8. One bad entry fails the
whole call. See [Troubleshooting](Troubleshooting).

### `SecretError(Exception)`

A secret can't be read. The message names the directory or file, never a value. `SecretError.category` is
`"invalid"`.

### `__version__: str`, `__description__: str`

The installed package's version and description.

## Stability

The public API follows [semantic versioning](https://semver.org/): breaking changes only in a major
release, and they're announced in the CHANGELOG. The first release will be 1.0.0; until then it may change.
The names and signatures are recorded in `charter-surface.json`, and CI fails if they differ from it.

Coming from `interpose.secret` (v0.5.0):

- Import from `secret`, and catch `SecretError` where you caught `ConfigError` around `read_secret_dir`.
- CRLF and CR inside a value, and a lone trailing CR, are now kept. Check files that have them.
- A directory or link that can't be searched now raises `SecretError`.
