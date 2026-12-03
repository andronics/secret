# 0001: Scope: secret values

<!-- Add a line for this record to the index in docs/design/README.md (CI checks). -->

Status: Implemented
Date: 2026-12-03
Authors: Stephen Cox

## Context

The library `interpose` (metalayerlab) holds four modules on one version. Secrets moves out first, because
settings depends on it and it depends on nothing. Today `interpose.secret` imports `ConfigError` from
`interpose.settings` inside a function to hide the cycle. This module meets charter-v1
([charter 0001](https://github.com/andronics/charter/blob/main/docs/design/0001-module-charter.md)).
interpose's own split record isn't written yet; 1.0.0 waits for it.

## Decision

- **One reason to change:** how a secret value is held, shown and read from a secrets directory.
- **Name and home:** distribution and import name `secret`, in the public repository `andronics/secret`.
- **Owns:**
  - `Secret`: `str()`, `repr()` and `format()` give `MASK`; `reveal()` gives the value; equality is in
    constant time; hashable; truthy when not empty; takes a `str` only.
  - `MASK`.
  - `read_secret_dir(directory)`: a read-only mapping of file name to `Secret`, from the regular files.
    Dot-entries are skipped, a trailing newline (LF or CRLF; also a lone CR) is removed, and a missing
    directory is empty.
  - `SecretError`.
- **Doesn't own:** where secrets are configured, `_FILE` variables, layering or defaults (settings); any
  secret store or network source; logging of any kind.
- **Surface:** `MASK`, `Secret`, `SecretError`, `read_secret_dir`, plus the template's `__version__` and
  `__description__`; snapshot in `charter-surface.json`. The code is in `secret/_secret.py`, which is
  private: consumers import from `secret`.
- **Errors:** `SecretError(Exception)`, exported, `category = "invalid"`, no subclasses. Messages name the
  directory or file, never a value, and set no cause (`from None`). `TypeError` for a non-`str` value
  stays: a programming error, not a module error.
- **Setup functions:** none. `read_secret_dir` reads only the directory it is handed.
- **Dependencies:** the standard library only. It sits at the bottom: settings will depend on it, and it
  depends on no module.
- **Versioning:** first release 1.0.0 (`Release-As: 1.0.0`). The API is that of interpose v0.5.0 except
  the import name and the error type.

## Alternatives considered

- Keep raising `ConfigError`: needs settings, which is the cycle charter 0001 removes.
- A category per failure (`failed` for an unreadable file): no caller handles them differently today, and
  changing a raised error's category later is breaking.
- Name `secrets`: the standard library's; the kit refuses it.
- Name `secret-value`, imported as `secret_value`: free on PyPI, but a longer change for every consumer.
- Owner `metalayerlab`: the module isn't interceptor mechanism, and most of its consumers are elsewhere.
- A private repository: every consumer's CI would need a token to fetch it.

## Consequences

- Consumers change one import (`interpose.secret` to `secret`). Anything that catches `ConfigError` around
  `read_secret_dir` (sluice) must catch `SecretError`.
- settings imports `Secret` and `MASK` from here and declares the dependency.
- PyPI has an unrelated project called `secret`: pins are by git URL, and Dependabot could confuse them.
- **Known gap, carried over:** in a directory that can be listed but not searched, `read_secret_dir`
  raises a bare `PermissionError` on Python 3.13, and on 3.14 returns an empty mapping.
- **Known limit:** on a non-UTF-8 file the suppressed `__context__` still holds the `UnicodeDecodeError`,
  and with it the file's bytes. Tracebacks don't print it.
- Wiki: Introduction, Quick-Start, API-Reference, Security, Troubleshooting, Testing-Guide,
  Architecture-Internals.

## Open questions

1. **Category `invalid` for every failure?** *Decided 2026-12-03: yes.*
2. **Fix the unsearchable-directory gap in the port?** *Decided: no.* The port carries one designed change;
   the gap is filed as an issue and fixed in its own PR before 1.0.0.
3. **Drop the `UnicodeDecodeError` from `__context__`?** *Decided: not in the port.* Same issue, same PR.

## Change log

| Date | Change |
|---|---|
| 2026-12-03 | Correction to "Owns": the file is read with universal newlines, so every CRLF or lone CR, inside the value too, becomes LF before one trailing LF is removed. Checked on 3.13 and 3.14; the behaviour is interpose's, unchanged. |
| 2026-12-03 | Correction to "Consequences": the known gap includes a symlink into a directory that can't be searched, and a call during an update of the directory isn't a snapshot. Both are in [issue #1](https://github.com/andronics/secret/issues/1). |
| 2026-12-03 | [0002](0002-read-secret-dir-values-and-errors.md) supersedes two statements: the trailing-newline wording in "Owns", and that the API is interpose v0.5.0's but for the import name and error type. It also settles open questions 2 and 3's follow-up. |
