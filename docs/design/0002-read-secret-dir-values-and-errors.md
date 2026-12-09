# 0002: `read_secret_dir`: values as written, failures as `SecretError`

<!-- Add a line for this record to the index in docs/design/README.md (CI checks). -->

Status: Implemented
Date: 2026-12-03
Authors: Stephen Cox

## Context

[0001](0001-scope.md) ported `read_secret_dir` from interpose v0.5.0 unchanged but for the error type.
Review of the port found places where it falls short
([issue #1](https://github.com/andronics/secret/issues/1)):

- In a directory that can be listed but not searched, and for a symlink into one, Python 3.13 raises a
  bare `PermissionError` and 3.14 silently leaves the secrets out.
- A path containing a NUL byte raises a bare `ValueError`.
- On a file that isn't UTF-8, the `SecretError`'s `__context__` holds the file's bytes.
- Every CRLF or lone CR in a file, inside the value too, reads as LF.

Charter clause 6 wants no secret in a message or cause, and (a review item) no exception the module
doesn't define escaping it. All of this changes what a caller gets, so it is settled before 1.0.0, after
which it would be breaking.

## Decision

The signature, the surface and `charter-surface.json` don't change.

### Values

The file is decoded as UTF-8 with no newline translation. Exactly one trailing `\r\n` or `\n` is removed.
Everything else is the value.

| File's bytes | Before | After |
|---|---|---|
| `abc\n`, `abc\r\n` | `abc` | `abc` |
| `abc\n\n` | `abc\n` | `abc\n` |
| `a\r\nb\n` | `a\nb` | `a\r\nb` |
| `abc\r` | `abc` | `abc\r` |
| `abc\n\r` | `abc\n` | `abc\n\r` |

### Errors

- Each entry that doesn't start with a dot is examined. It is **skipped** if it isn't a regular file, or
  doesn't lead to one: a dangling link, a link through a file, a link loop. Any other failure to examine
  it raises `SecretError("cannot read secret 'NAME' in DIR: REASON")`, the same on every Python.
- So a directory that can't be searched fails if it has such an entry, and is empty if it has none.
- A path the operating system can't take (a NUL byte) raises
  `SecretError("cannot read secrets directory 'DIR': REASON")`, with `DIR` escaped.
- One bad entry fails the whole call, as an unreadable file does today.
- The error for a file that isn't UTF-8 is raised outside the `except` block, so neither `__cause__` nor
  `__context__` holds the `UnicodeDecodeError`.

### Tests

Each row and rule above gets a test that fails without the change. The permission cases fake the
`PermissionError` instead of changing modes, so they need no skip when run as root. The two repeated
assertions in `TestMasking` and `TestValue` are replaced by the variants they miss (`format(s)` or
`str.format`, and `"a" != Secret("a")`).

### Not changed

A call during an update of the directory (a Kubernetes secret rotation) can still mix old and new values or
fail. It stays documented on the wiki.

## Alternatives considered

- Keep translating newlines: a multi-line secret silently differs from its file, and can't be got back.
- Strip nothing: most editors and `echo` end a file with a newline that isn't part of the secret.
- Strip all trailing whitespace: a value can end in a space.
- Skip an entry that can't be examined: a configured secret would look unset.
- Let `PermissionError` through and document it: a caller catching `SecretError` would miss it.
- Read through one resolved `..data` for a snapshot: logic for one platform's layout, with no report of
  the problem.

## Consequences

- A file with CRLF line breaks inside it, or ending in a lone CR, now keeps those CRs. This differs from
  interpose v0.5.0, so 0001's "the API is that of interpose v0.5.0 except the import name and the error
  type" no longer holds, nor does its trailing-CR wording. This record supersedes those two statements
  only; the rest of 0001 stands. A consumer migrating should check such files.
- A setup that silently got an empty or partial mapping on 3.14 now gets `SecretError`.
- interpose's settings strips all trailing whitespace from `_FILE` and `secret_file` values, so one file
  can give different values by the two routes, as it can today. That is the settings module's decision.
- Wiki: API-Reference, Troubleshooting, Security, Architecture-Internals.
- On approval: a Change log row in 0001 points here, and the rejected alternatives go into `TODO.md`.
- Rollback: revert the one PR; nothing is released.

## Open questions

1. **Keep a lone trailing CR?** *Decided 2026-12-03: yes.* Only LF and CRLF end a line in files these programs
   write, and "as written" then has one exception, not two.
2. **Fail the whole call for one entry that can't be examined?** *Decided 2026-12-03: yes*, as for an
   unreadable file today.
3. **Leave the rotation limit documented only?** *Decided 2026-12-03: yes.*

## Change log

| Date | Change |
|---|---|
