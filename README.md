# Simple Media Editor

Layered photography & painting, vector illustration, 2D animation, 3D modeling & motion, compositing, video editing, sound & music, color finishing, and delivery workbench for the [Simple](https://github.com/ormastes/simple) ecosystem.

Scaffolded with `simple spm create simple-media-editor --profile gui-heavy` against `ormastes/simple@release/1.0.0`.

## Ecosystem Links

- **Core SDK & reusable media/drawing/audio/3D owners:** https://github.com/ormastes/simple
- **IDE workbench host (`--profile media` integration):** https://github.com/ormastes/simple-ide
- **Ecosystem catalog & showcase (`simply`):** https://github.com/ormastes/simply (https://ormastes.github.io/simply/)

## Install via SPM

```sh
spm install simple-media-editor --source
```

## Workspaces

1. **Library** — asset bins, dependencies, proxy status, relinking
2. **Canvas** — Paint, Draw, and Develop on one editable layer tree
3. **3D** — scene outliner, mesh, UV, rig, and PBR surface authoring
4. **Animate** — dope sheet, value curves, holds, and camera cuts
5. **Composite** — typed node graph and nested compositions
6. **Edit** — source/program monitors and exact-frame timeline
7. **Audio** — waveform repair, multitrack mixer, automation, and MIDI
8. **Color** — comparison wipe, scopes, wheels, and color pipeline
9. **Deliver** — preflight checks, render queue, and verified exports

Agent review spans all nine workspaces via typed `media.plan` / `media.preview` / `media.apply` / `media.history` transactions.

## Documentation & Fixtures

| Path | Description |
|---|---|
| [`doc/03_plan/simple_media_editor_research_and_implementation_plan.md`](doc/03_plan/simple_media_editor_research_and_implementation_plan.md) | Research, SDK source audit, architecture, milestones M0–M5, and acceptance gates A01–A14 |
| [`doc/04_architecture/sdk_media_audit_2026-12-22.md`](doc/04_architecture/sdk_media_audit_2026-12-22.md) | Verified reusable SDK owners in `ormastes/simple@10fe0055d07` and ownership boundaries |
| [`doc/05_design/simple_media_workspace_designs.pdf`](doc/05_design/simple_media_workspace_designs.pdf) | 10-page workspace UI mockups for the *Beacon* reference project |
| [`test/fixtures/agent_contract_kit/README.md`](test/fixtures/agent_contract_kit/README.md) | Executable Draft 2020-12 JSON Schema and *Beacon* rev-41 agent transaction oracle |

## Running Locally

```sh
# Entrypoint (pure module, no stdlib link required)
SIMPLE_LIB=<path-to-simple>/src simple run src/main.spl

# Unit specs (std.spec resolves src/lib and src/compiler/00.common under cwd)
mkdir -p src/compiler
ln -s <path-to-simple>/src/lib src/lib
ln -s <path-to-simple>/src/compiler/00.common src/compiler/00.common
SIMPLE_MCDC_MODE=off simple run test/01_unit/media/contract_spec.spl
rm -f src/lib src/compiler/00.common && rmdir src/compiler
```

To run the Python agent contract oracle (requires Python 3.10+ and `jsonschema >= 4.18`):

```sh
cd test/fixtures/agent_contract_kit
python3 check_contract.py
python3 check_contract.py --replay
```

## License

Apache-2.0 — see [`LICENSE`](LICENSE).
