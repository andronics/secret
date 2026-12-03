# Security

## Threat model

**Protects against** a secret reaching output by accident: logs, f-strings, `print`, container and
dataclass reprs, exception messages and tracebacks that format the object.

**Doesn't protect against** anyone who can run code in the process or read its memory. In particular:

- The value is a plain `str` in memory, never encrypted or wiped.
- `reveal()` gives an ordinary string; masking ends there.
- `pickle` writes the value out, so don't pickle a `Secret` to disk or send it to another host.
- Private attribute access (`_value`) and debuggers show the value.
- A traceback that captures local variables can show a revealed copy, or the file's text inside
  `read_secret_dir`.
- `==` is constant-time between two `Secret`s of equal length; it can reveal the length. `hash()` is the
  plain value's hash.

`read_secret_dir` trusts the directory it is given: it follows symlinks, including ones that lead outside
it, and reads whole files with no size limit. Give it only a directory that untrusted users can't write to.

Files are read one at a time, not as a snapshot. If the directory is updated during a call (a Kubernetes
secret rotation, say), the result can mix old and new values, or the call can fail. Call it again after an
update.

**Known limit:** when a file isn't UTF-8, the `SecretError`'s suppressed `__context__` still holds the
`UnicodeDecodeError`, and with it the file's bytes. Tracebacks don't print it, but a tool that walks
`__context__` could ([issue #1](https://github.com/andronics/secret/issues/1)).

## Secrets

- The library never logs or stores anything. It reads files only in the directory you pass to
  `read_secret_dir`, and reads no environment variables.
- It has no credentials of its own, so there is nothing of its own to rotate. Rotating your secrets is up to
  whatever writes the files; call `read_secret_dir` again to see new values.
- CI scans every commit with gitleaks, and secrets in history fail the build.

## Hardening

- **Supply chain:** no run-time dependencies. Development dependencies are pinned in the lock file and
  updated weekly by Dependabot. GitHub Actions are pinned to commit SHAs.
- **Input:** `Secret` accepts only a `str`, so wrapping `bytes` or another `Secret` fails loudly.
- **Files:** restrict the secrets directory and its files to the user that runs your program.

## Reporting a vulnerability

Report privately through [GitHub security advisories](https://github.com/andronics/secret/security/advisories/new), never in a public issue.
