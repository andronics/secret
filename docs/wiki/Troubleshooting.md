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

The same message appears when the directory can be listed but not searched, or a link points into such a
directory. Give those directories `x` permission.

### "cannot read secrets directory '...': listdir: embedded null character in path"

The path holds a NUL byte, usually from a badly parsed setting. Fix where the path comes from.

### "cannot read secret '...' in ...: not UTF-8"

The file holds bytes that aren't UTF-8 text, often a binary key or a file saved in another encoding. Store
binary data encoded (base64, for example) and decode it after `reveal()`.

### `TypeError: Secret takes a str, not ...`

You passed `bytes`, a number, `None` or another `Secret`. Decode or convert first, and don't wrap twice.

### The mapping is empty, but the directory holds files

- Check the path: a missing directory isn't an error, it means no secrets.
- Files whose names start with a dot, and subdirectories, are skipped.
- Links that lead nowhere are skipped.

### A value ends in a stray `\r` or line break

Exactly one trailing LF or CRLF is removed. A file ending in a blank line, or in a lone CR, keeps the rest.
Rewrite the file without it.

### The value shows as `********`

That's the point. Call `reveal()` where you need the value.
