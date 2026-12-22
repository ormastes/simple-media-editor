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

## Status

**No released compiler runs the editor yet.** It works with a compiler built from the
`ormastes/simple` source (see [Running Locally](#running-locally)). With the released
rc-1.0.0-rc.82, `simple run` stops at `rt_file_fsync` (fix proposed in ormastes/simple#19710), and
`simple native-build` gives a program that truncates some fractions (fixed in the compiler source on
2026-12-22, after that release). The editor detects the second case at start and
opens no project. No real window has been opened yet; `gui --capture` draws the same picture to a file.

## What works today

| Workspace | Works | Not yet |
|---|---|---|
| **Canvas** | layers, opacity, visibility, masks, round brush and eraser, image import, PNG export | text, vector tools, 16-bit color, RAW |
| **Animate** | linear and held keys for layer opacity and `yaw_deg` | cameras, parenting |
| **Edit** | insert, split, trim, move, roll, ripple delete, exact rational frame rates; captions that follow their clip, cutting a spoken passage, SRT and VTT export | speech recognition, captions drawn on video, transitions, linked audio |
| **Audio** | WAV tracks, gain, stereo mix | playback, recording, effects, automation |
| **Color** | exposure of a canvas layer | scopes, grading |
| **3D** | OBJ mesh add, move vertex, add and delete face, OBJ export | viewport, materials, UV editing |
| **Deliver** | Y4M video and WAV audio | compressed formats, render queue |
| **Library**, **Composite** | nothing yet | everything |

`media.describe` reports the same list to scripts. Gate status is in
[`doc/09_report/acceptance_gates_2026-12-23.md`](doc/09_report/acceptance_gates_2026-12-23.md).

## Use

```sh
simple run src/main.spl -- create --project film --name film --width 1920 --height 1080 --frames 240
simple run src/main.spl -- import-image --project film --layer L-photo --input photo.jpg
simple run src/main.spl -- run --project film --input edits.jsonl     # or --input - for a pipe
simple run src/main.spl -- export-png --project film --output frame.png
simple run src/main.spl -- export-video --project film --output film.y4m
simple run src/main.spl -- export-audio --project film --output film.wav
simple run src/main.spl -- export-captions --project film --lang ko --output film.ko.srt
simple run src/main.spl -- gui --project film                         # needs a display and spl_winit
simple run src/main.spl -- gui --project film --capture window.png    # the window as a picture
```

Clip and audio sources are paths inside the project folder. Exports never replace a file.

Window keys: `b` brush, `e` eraser, `h` pan, `[` `]` size, `0` fit, wheel zoom, arrows step a
frame, Ctrl+Z undo, Ctrl+Shift+Z redo, Ctrl+S save, Esc cancels a stroke. Closing saves.

The request format is in [`doc/04_architecture/media_protocol_v1.md`](doc/04_architecture/media_protocol_v1.md).

## Documentation & Fixtures

| Path | Description |
|---|---|
| [`doc/03_plan/simple_media_editor_research_and_implementation_plan.md`](doc/03_plan/simple_media_editor_research_and_implementation_plan.md) | Research, SDK source audit, architecture, milestones M0–M5, and acceptance gates A01–A14 |
| [`doc/04_architecture/sdk_media_audit_2026-12-22.md`](doc/04_architecture/sdk_media_audit_2026-12-22.md) | Verified reusable SDK owners in `ormastes/simple@10fe0055d07` and ownership boundaries |
| [`doc/05_design/simple_media_workspace_designs.pdf`](doc/05_design/simple_media_workspace_designs.pdf) | 10-page workspace UI mockups for the *Beacon* reference project |
| [`test/fixtures/agent_contract_kit/README.md`](test/fixtures/agent_contract_kit/README.md) | Executable Draft 2020-12 JSON Schema and *Beacon* rev-41 agent transaction oracle |

## Running Locally

The app needs the `ormastes/simple` libraries under its own `src/`, and the seed compiler from the
same checkout (`cargo build --profile bootstrap` in `src/compiler_rust`, result
`target/bootstrap/simple`). It is `simple` in all commands on this page:

```sh
mkdir -p src/compiler
ln -s <path-to-simple>/src/lib src/lib
ln -s <path-to-simple>/src/compiler/00.common src/compiler/00.common
simple test test/                                                       # interpreter
SIMPLE_JIT_SPEC_ENTRY=1 simple run test/02_integration/media/cli_spec.spl   # the same spec, compiled
```

Run specs both ways: compiled code has behaved differently from the interpreter.

To run the Python agent contract oracle (requires Python 3.10+ and `jsonschema >= 4.18`):

```sh
cd test/fixtures/agent_contract_kit
python3 check_contract.py
python3 check_contract.py --replay
```

## License

Apache-2.0 — see [`LICENSE`](LICENSE).
