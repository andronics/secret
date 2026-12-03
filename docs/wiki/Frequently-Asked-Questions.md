# Frequently Asked Questions

## Is a `Secret` encrypted?

No. It stops the value being shown by accident; the value is a plain string in memory. See
[Security](Security).

## Why can't I use a `Secret` as a string?

On purpose: if it were a `str`, it could reach a log line or a message as its value. Call `reveal()` where
the value is used. See [API Reference](API-Reference).

## Is this the `secret` package on PyPI, or the standard library's `secrets`?

Neither. Install it from its GitHub URL: see [Quick Start](Quick-Start). The standard library's `secrets`
generates random tokens; this holds and masks values you already have.

## How do I move from `interpose.secret`?

Import from `secret`, and catch `SecretError` where you caught `ConfigError` around `read_secret_dir`.
`read_secret_dir` also reads line breaks and unsearchable paths differently: see
[API Reference](API-Reference#stability).
