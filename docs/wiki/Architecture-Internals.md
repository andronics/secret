# Architecture Internals

How secret works inside: for contributors, reviewers and AI assistants. User-facing behaviour belongs on the other pages.

## Overview

Two things in one small module: a wrapper type that masks its value, and a function that reads a directory
into a mapping of those wrappers. No state, no configuration, no logging, no dependencies.

## Components

| Module | Responsibility |
|---|---|
| `secret/__init__.py` | The public names, re-exported; the package version and description |
| `secret/_secret.py` | `MASK`, `Secret`, `SecretError`, `read_secret_dir` |

## Data flow

1. `read_secret_dir` lists the directory in name order. A missing directory returns an empty mapping.
2. It skips dot-entries and anything that isn't a regular file (symlinks are followed).
3. It reads each file as UTF-8 text (line breaks become LF), removes one trailing LF and wraps it in a
   `Secret`.
4. It returns a read-only view. Nothing is cached: each call reads again.

A failure raises `SecretError` with `from None`, so no cause carries file content into a traceback. There
are no retries. Two cases fall short of this and are open in [issue #1](https://github.com/andronics/secret/issues/1).

`Secret` holds the value in one slot, so there is no `__dict__` for `vars()` or a serialiser to dump.
`__str__`, `__repr__` and `__format__` are the three ways Python renders an object, and all give `MASK`.

## Design decisions

Why things are the way they are is recorded in [docs/design/](https://github.com/andronics/secret/tree/main/docs/design). Rejected ideas and the reasons are in [TODO.md](https://github.com/andronics/secret/blob/main/TODO.md) under "Decided against".

- The module owns only how a secret is held, shown and read, and depends on nothing
  ([0001](https://github.com/andronics/secret/blob/main/docs/design/0001-scope.md)).
- It raises its own `SecretError`, not a settings error, so nothing above it is imported (0001).
