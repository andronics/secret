# TODO

Short-lived working list. Bugs and features with discussion belong in GitHub issues; this file is for what
the team (and its AI assistants) should know at a glance.

## Open

## Decided against (don't re-propose without reading this first)

<!-- One line each: the idea, why not, and a link to the issue, PR or design record. For example:
- Helm chart: kustomize base + Flux overlays cover our clusters; a chart doubles the maintenance (design 0003).
-->

- Raising a settings `ConfigError`: it needs settings, the cycle charter 0001 removes (design 0001).
- A `SecretError` subclass or category per failure: no caller handles them differently (design 0001).
- The name `secrets`: the standard library's (design 0001).
- The name `secret-value`: a longer import change for every consumer (design 0001).
- Owning the repository in `metalayerlab`: not interceptor mechanism (design 0001).
- A private repository: every consumer's CI would need a token (design 0001).
- Newline translation, or stripping nothing or all trailing whitespace: each changes a secret (design 0002).
- Skipping an entry that can't be examined: a configured secret would look unset (design 0002).
- Letting `PermissionError` through: a caller catching `SecretError` would miss it (design 0002).
- A snapshot read through `..data`: one platform's layout, no reported problem (design 0002).
