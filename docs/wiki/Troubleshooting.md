# Troubleshooting

## Diagnostics

The library logs nothing and has no debug switches. What it has to say is in the exception:
`SecretError` for a directory or file it can't read.

## Common problems

### "cannot read secrets directory ...: Not a directory"

The path is a file. Pass the directory that holds the secret files, not one of them.

### "cannot read secrets directory ...: Permission denied"

The user running the program can't list the directory. Fix its ownership or mode.

### "cannot read secret '...' in ...: Permission denied"

The file's mode or owner doesn't let the program read it. In a container, check which user the process runs
as against the mounted file's owner.

### "cannot read secret '...' in ...: not UTF-8"

The file holds bytes that aren't UTF-8 text, often a binary key or a file saved in another encoding. Store
binary data encoded (base64, for example) and decode it after `reveal()`.

### `TypeError: Secret takes a str, not ...`

You passed `bytes`, a number, `None` or another `Secret`. Decode or convert first, and don't wrap twice.

### The mapping is empty, but the directory holds files

- Check the path: a missing directory isn't an error, it means no secrets.
- Files whose names start with a dot, and subdirectories, are skipped.
- On Python 3.14, a directory you can list but not search (no `x` permission) also gives an empty mapping.
  On 3.13 the same directory raises a bare `PermissionError`. Give the directory `x` permission
  ([issue #1](https://github.com/andronics/secret/issues/1)).

### A multi-line secret doesn't match the file

Line breaks are normalised: CRLF and lone CR read as LF. If the exact bytes matter, store the value
encoded (base64, for example) and decode it after `reveal()`
([issue #1](https://github.com/andronics/secret/issues/1)).

### The value shows as `********`

That's the point. Call `reveal()` where you need the value.
