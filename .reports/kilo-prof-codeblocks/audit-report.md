# Docs Audit Report

Scope: flext-meltano
Files scanned: 68
Issues: 3

| file | type | severity | message |
| --- | --- | --- | --- |
| docs/architecture/security-architecture.md | python_codeblock | medium | block #0: unused-import: [*] `flext_meltano.p` imported but unused
 --> docs/architecture/security-architecture.md#block0.py:3:30
  |
1 | import secrets
2 |
3 | from flext_meltano import m, p
  |                              ^
4 |
5 | secret = secrets.token_urlsafe(16)
  |
help: Remove unused import: `flext_meltano.p`
  |
2 |
  - from flext_meltano import m, p
3 + from flext_meltano import m
4 |
  |

Found 1 error.
[*] 1 fixable with `--fix`. |
| docs/configuration.md | python_codeblock | medium | block #6: unused-import: [*] `flext_meltano.p` imported but unused
 --> docs/configuration.md#block6.py:1:30
  |
1 | from flext_meltano import m, p
  |                              ^
2 |
3 | tap_config = m.Meltano.TapConfig.model_validate({
  |
help: Remove unused import: `flext_meltano.p`
  |
  - from flext_meltano import m, p
1 + from flext_meltano import m
2 |
  |

Found 1 error.
[*] 1 fixable with `--fix`. |
| docs/configuration.md | python_codeblock | medium | block #11: unused-import: [*] `flext_meltano.p` imported but unused
 --> docs/configuration.md#block11.py:1:30
  |
1 | from flext_meltano import m, p
  |                              ^
2 |
3 | stream = m.Meltano.StreamDefinition.model_validate({
  |
help: Remove unused import: `flext_meltano.p`
  |
  - from flext_meltano import m, p
1 + from flext_meltano import m
2 |
  |

Found 1 error.
[*] 1 fixable with `--fix`. |
