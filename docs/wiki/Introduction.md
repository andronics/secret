# Introduction

## What it is

`secret` keeps a secret value from reaching output by accident. A `Secret` isn't a `str`: printing it,
formatting it or logging it gives `********`, and only `reveal()` gives the value. It also reads a
directory of secret files, such as a Docker or Kubernetes secrets mount. It is for Python programs and
libraries that pass tokens and passwords around. It uses the standard library only.

It doesn't encrypt anything, store secrets or fetch them from a secret store, and it doesn't decide where
your configuration comes from.

## How it works

You wrap a value as soon as you have it, pass the `Secret` around, and call `reveal()` where the value is
used, for example when you build an `Authorization` header. `read_secret_dir` does the wrapping for you:
one `Secret` per file, keyed by the file's name.

## When not to use it

- To protect a value from code in the same process, a debugger or a memory dump: the value is held as a
  plain string. See [Security](Security).
- To manage secrets (rotation, access control, audit): use a secret manager, and wrap what it returns.
- For binary secrets: `Secret` takes a `str`, and the directory reader reads UTF-8 only.
