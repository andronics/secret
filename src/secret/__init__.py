"""Secret values: masked wherever they are shown, revealed only on request"""

from importlib.metadata import PackageNotFoundError, metadata, version

from secret._secret import MASK, Secret, SecretError, read_secret_dir

try:
    __version__ = version("secret")
    # pyproject.toml's description, read rather than repeated as a literal ruff would have to wrap.
    __description__ = metadata("secret")["Summary"]
except PackageNotFoundError:  # pragma: no cover - a source tree that was never installed
    __version__ = "0+unknown"
    __description__ = ""

__all__ = [
    "MASK",
    "Secret",
    "SecretError",
    "__description__",
    "__version__",
    "read_secret_dir",
]
