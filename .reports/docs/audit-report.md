# Docs Audit Report

Scope: flext-meltano
Files scanned: 68
Issues: 39
Docstring coverage: 100.0% (34/34)

| file | type | severity | message |
| --- | --- | --- | --- |
| docs/guides/maintenance-guide.md | command_contract | high | line 89: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 92: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 99: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 109: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 112: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 143: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 144: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 147: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 148: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 151: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 152: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 159: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 160: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 163: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 164: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 167: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 168: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 175: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 178: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 223: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 316: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 327: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-guide.md | command_contract | high | line 424: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-quickstart.md | command_contract | high | line 52: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-quickstart.md | command_contract | high | line 55: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-quickstart.md | command_contract | high | line 62: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-quickstart.md | command_contract | high | line 65: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-quickstart.md | command_contract | high | line 138: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-quickstart.md | command_contract | high | line 141: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-quickstart.md | command_contract | high | line 148: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-quickstart.md | command_contract | high | line 184: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-quickstart.md | command_contract | high | line 209: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-quickstart.md | command_contract | high | line 222: Make verb `docs` is not declared by the config SSOT |
| docs/guides/maintenance-quickstart.md | command_contract | high | line 244: Make verb `docs` is not declared by the config SSOT |
| docs/guides/phase_4_implementation_plan.md | command_contract | high | line 180: Make verb `test` is not declared by the config SSOT |
| docs/guides/phase_4_implementation_plan.md | command_contract | high | line 578: Make verb `test` is not declared by the config SSOT |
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
