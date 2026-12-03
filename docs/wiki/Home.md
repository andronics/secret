# secret

Secret values: masked wherever they are shown, revealed only on request

`secret` is a small Python library for passwords and tokens that mustn't show up in output by accident. A
`Secret` shows `********` wherever it is printed, formatted or logged, and gives its value only to
`reveal()`. It also reads a directory of secret files into `Secret`s. Standard library only.

```python
from secret import Secret

token = Secret("hunter2")
print(f"token={token}")  # token=********
print(token.reveal())  # hunter2
```

## Table of Contents

**Getting started**: [Introduction](Introduction) · [Quick Start](Quick-Start)

**Using it**: [API Reference](API-Reference)

**Help**: [Troubleshooting](Troubleshooting) · [FAQ](Frequently-Asked-Questions) · [Security](Security)

**Developers**: [Contributing](Contributing) · [Architecture Internals](Architecture-Internals) · [Testing Guide](Testing-Guide) · [Release Process](Release-Process)
