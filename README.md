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

## What Works Today

A command-line program for a small two-track project: pictures (PNG) on one track, sound (WAV) on the other. The workspaces above are designs; there is no window yet.

```sh
simple run src/main.spl new demo/show.media 24 1280x720 48000 2     # frame rate, size, sample rate, channels
simple run src/main.spl import demo/show.media title title.png      # paths are relative to the project's folder
simple run src/main.spl import demo/show.media voice voice.wav
simple run src/main.spl add demo/show.media intro title 0 48        # start frame, length in frames
simple run src/main.spl add demo/show.media speech voice 12         # a sound may leave out the length
simple run src/main.spl trim-in demo/show.media speech 6            # source frames
simple run src/main.spl trim-out demo/show.media speech 40
simple run src/main.spl show demo/show.media
simple run src/main.spl export demo/show.media demo/out
```

**Export does not write a video file.** The SDK has no writer for a container with picture and sound. Export writes a new folder with `sound.wav` (16-bit PCM, plays in any audio player), `frame_000000.png` and so on (one for each frame), and `timing.sdn` (frame rate, sample rate and the first sample of each frame). Another tool can join them, for example `ffmpeg -framerate 24 -i out/frame_%06d.png -i out/sound.wav show.mp4`; this command has not been tested here.

- Import reads PNG and WAV with 16-bit PCM or 32-bit float samples. Pictures must have the project's size and sound its sample rate and channel count; nothing is scaled or converted.
- Clips on one track cannot overlap, so there is no mixing and no layering. Cuts fall on frames.
- Every edit saves the next revision. A save that started from an older revision is refused, and a failed save leaves the file as it was. Earlier revisions are not kept.
- A project refers to its files and does not copy them. Export stops when one has changed since it was imported.
- Export never writes into a folder that exists. After a crash, `<project>.staged` or `<folder>.partial` can remain; the next save or export names it and asks you to delete it.
- The whole export is built in memory before it is written, so it is limited to 36000 frames and 57,600,000 samples (10 minutes of stereo at 48000 Hz).

## Running Locally

```sh
# std modules resolve from src/lib
ln -s <path-to-simple>/src/lib src/lib
simple run src/main.spl
simple test test/03_system/export_spec.spl
rm -f src/lib
```

CI builds the program natively and runs every spec as native code. `std.spec` itself does not build natively, so `scripts/native_specs.shs` first turns the specs into plain modules.

To run the Python agent contract oracle (requires Python 3.10+ and `jsonschema >= 4.18`):

```sh
cd test/fixtures/agent_contract_kit
python3 check_contract.py
python3 check_contract.py --replay
```

## License

Apache-2.0 — see [`LICENSE`](LICENSE).
