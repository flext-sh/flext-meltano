# AGENTS.md — flext-meltano

Law: `~/.agents/rules/law.md`. Workspace contract: the branch-matched
[FLEXT root](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md)
(`../AGENTS.md` inside the workspace). This file holds only this package's facts.

**Package:** `flext_meltano` · ~5.2k src LOC · deps: `flext-cli`, `flext-core`

## Overview

Enterprise data-integration layer. Owns the thin-driver Singer base classes (ADR-006)
that every `flext-tap-*`, `flext-target-*`, and `flext-dbt-*` connector extends.
Connectors stay thin; reusable pipeline/executor/consumer lifecycle lives here.

## Structure

```text
src/flext_meltano/
├── api.py cli.py base.py pipeline_mgr.py
├── services/
│   ├── consumer_bases/   # Tap / Target / Dbt bases (connectors subclass)
│   ├── declarative_tap.py  # builds the singer_sdk tap (its direct import is bead flext-3jsmb)
│   ├── executor_base.py executor.py library_runner.py singer_sdk.py singer_target.py
├── constants.py typings.py protocols.py models.py utilities.py
└── _constants/ _typings/ _protocols/ _models/ _utilities/
```

## Code Map

| Symbol                        | Kind  | Location                                      | Role                                             |
| ----------------------------- | ----- | --------------------------------------------- | ------------------------------------------------ |
| `FlextMeltano`                | class | `api.py`                                      | facade: `.tap` / `.target` / `.dbt` / `.execute` |
| `Tap` / `Target` / `Dbt`      | ABC   | `services/consumer_bases/facade.py`           | connector bases                                  |
| `FlextMeltanoTapServiceBase`  | class | `services/consumer_bases/tap_service_base.py` | tap lifecycle                                    |
| `FlextMeltanoExecutorBase`    | class | `services/executor_base.py`                   | execution mechanics                              |
| `FlextMeltanoPipelineManager` | class | `pipeline_mgr.py`                             | CLI pipeline boundary                            |

## Conventions (specific to this package)

- Connectors extend `Tap` / `Target` / `Dbt` and keep connector-specific behavior in
  their own package (ADR-006).
- Never `import singer_sdk` in a connector — only via `services/declarative_tap.py`.
- Do not fork executor/consumer lifecycle; extend the bases. CLI-domain `u` helpers come
  from `flext_cli`.
- Config/settings canonical pattern: ADR-005 (SSOT) and ADR-024 (DI config contract).
- Codemod governance (ast-grep + make mod): ADR-014.

## Commands

Run workspace gates through the selector-free verbs of the workspace root
Makefile, following the parent's Build & Test section:

```bash
make check
make tests
make build
```

Root `make check` includes Meltano in the governed workspace inventory. Attached
Meltano uses the workspace's runtime environment; a standalone checkout or member
worktree without a containing superproject owns its runtime environment and runs
the same public verbs from its own root. Source diagnostics and a completed
workspace check remain separate evidence; an incomplete report does not pass.
