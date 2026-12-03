"""Secret values: masked wherever they are shown, revealed only on request.

A `Secret` is not a `str`, so it can't reach a log line, an f-string or an exception message as
its value by accident: `str()`, `repr()` and `format()` all give `MASK`. Call `reveal()` at the
point of use.
"""

from __future__ import annotations

import errno
import hmac
import os
import stat
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType

__all__ = ["MASK", "Secret", "SecretError", "read_secret_dir"]

MASK = "********"


class SecretError(Exception):
    """A secret can't be read. Its message names the file, never the value."""

    category = "invalid"


class Secret:
    """A secret value. `str()` and `repr()` are masked; `reveal()` gives the value.

    Equality compares values (in constant time); a Secret is truthy when its value is not empty.
    """

    __slots__ = ("_value",)

    def __init__(self, value: str) -> None:
        if not isinstance(value, str):
            # Secret(Secret(...)) or Secret(b"...") would hide a bug, and str() of either a leak.
            raise TypeError(f"Secret takes a str, not {type(value).__name__}")
        self._value = value

    def reveal(self) -> str:
        return self._value

    def __repr__(self) -> str:
        return f"Secret({MASK!r})"

    def __str__(self) -> str:
        return MASK

    def __format__(self, spec: str) -> str:
        # object.__format__ already uses str() for "", but raises for any other spec.
        return format(MASK, spec)

    def __bool__(self) -> bool:
        # "Is it set?" is answerable without revealing it (mitm-proxy's config hash asks).
        return bool(self._value)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Secret):
            return NotImplemented
        # surrogatepass: no str may fail to encode, as the error would carry the value.
        return hmac.compare_digest(
            self._value.encode("utf-8", "surrogatepass"),
            other._value.encode("utf-8", "surrogatepass"),
        )

    def __hash__(self) -> int:
        return hash(self._value)


def read_secret_dir(directory: Path) -> Mapping[str, Secret]:
    """Read each regular file in `directory` as a `Secret`, keyed by file name.

    The value is the file's text as written, minus one trailing LF or CRLF.
    A missing directory means no secrets. Dot-entries are skipped (a Kubernetes secret volume's
    `..data` and timestamped directories), as is what isn't a regular file or a link to one.
    Raises `SecretError` if the directory, or an entry in it, can't be read.
    """
    try:
        names = sorted(os.listdir(directory))
    except FileNotFoundError:
        return MappingProxyType({})
    except OSError as e:
        raise SecretError(f"cannot read secrets directory {directory}: {e.strerror}") from None
    except ValueError as e:
        # A path the OS can't take, such as one with a NUL byte: escaped in the message.
        raise SecretError(f"cannot read secrets directory {str(directory)!r}: {e}") from None
    secrets: dict[str, Secret] = {}
    for name in names:
        if name.startswith("."):
            continue
        value = _read_entry(directory, name)
        if value is not None:
            secrets[name] = value
    return MappingProxyType(secrets)


def _read_entry(directory: Path, name: str) -> Secret | None:
    """The entry as a `Secret`, or None if it doesn't lead to a regular file."""
    path = directory / name
    failed = f"cannot read secret {name!r} in {directory}"
    try:
        # Not Path.is_file(): what it does with a refused stat() differs between Pythons.
        if not stat.S_ISREG(path.stat().st_mode):
            return None
    except (FileNotFoundError, NotADirectoryError):
        return None
    except OSError as e:
        if e.errno == errno.ELOOP:
            return None
        raise SecretError(f"{failed}: {e.strerror}") from None
    # Apart from the above: once it is known to be there, no failure to read it may skip it.
    text: str | None = None
    try:
        text = path.read_text(encoding="utf-8", newline="")
    except OSError as e:
        raise SecretError(f"{failed}: {e.strerror}") from None
    except UnicodeDecodeError:
        pass
    if text is None:
        # Raised out here: inside the handler, __context__ would hold the file's bytes.
        raise SecretError(f"{failed}: not UTF-8") from None
    return Secret(text[:-2] if text.endswith("\r\n") else text.removesuffix("\n"))
