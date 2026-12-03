# Design records

Why the code is the way it is. Copy [0000-template.md](0000-template.md) to `NNNN-short-title.md` before a
new feature, a new dependency, or a public-interface change, and add a line below. Status moves Proposed →
Approved (by a human) → Implemented; supersede an implemented record with a new one, never rewrite it.
Amend an approved record by adding a dated row to its Change log, never by rewriting its decision; a
change to the decision itself is a new record that supersedes it.

**Index:** read this first, then open only the records relevant to your task. CI checks that every record is listed.

| # | Title | Status | Decision in one line |
|---|---|---|---|
| [0001](0001-scope.md) | Scope: secret values | Implemented | One reason to change: how a secret value is held, shown and read |
| [0002](0002-read-secret-dir-values-and-errors.md) | read_secret_dir values and errors | Implemented | Values as written but for one trailing line break; every failure is a SecretError holding no file content |
