# simple-media-editor plan

The full plan and gates are in
`doc/03_plan/simple_media_editor_research_and_implementation_plan.md`. This page is the status.

## Goal
One project for painting, animation, editing, sound and 3D, where a person and a script make the
same undoable edits.

## Milestones
- [x] M0: contract, fixtures, audit
- [ ] M1: real image loop. Built and tested from source; the native build computes wrong numbers and no window was opened
- [ ] M2 to M5: one real operation exists in Edit, Audio, Animate, 3D and Deliver; the rest is open

## Next
1. Open the window on a machine with a display and `spl_winit`, and paint with a real pointer.
2. Recheck `simple native-build` and `simple run` with the first release after rc.82: the fraction defect is
   fixed in the compiler source since 2026-12-22, and ormastes/simple#19710 binds the durable file calls.
3. `simple-ide --profile media` as host.
4. Text and vector tools on the canvas (A05), then linked audio (A10).

## Decisions
- Clip sources must match the canvas size and frame rate. Refusing is better than silent scaling.
- The mix is float WAV and is not limited, so nothing is lost above full scale.
- The editor draws its own panels: Engine2D adds about 50 seconds to start-up from source.
