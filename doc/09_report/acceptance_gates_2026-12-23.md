# Acceptance gates A01 to A14, 2026-12-23

"Spec" means a scenario that passes in the interpreter and compiled. No gate is closed: all of
them ask for an installed build, and the GUI parts need a real window. This host has no display.

A native build with rc-1.0.0-rc.82 links and runs, but its arithmetic is wrong: opacity rendered as
0.0 instead of 0.50. The editor now refuses to open a project in such a build. The defect is
`llvm_float_truncated_across_blocks_2026-12-22` in `ormastes/simple`, fixed there after rc.82 was cut;
no release has the fix yet, so a correct native build is not shown.

Toolchain: every result below comes from the seed compiler built from `ormastes/simple` source.
`simple run` of rc-1.0.0-rc.82 loads the app for 3.5 minutes and then stops: `rt_file_fsync` has no
runtime binding (ormastes/simple#19710 adds it). That release has no `simple test`, so CI builds a probe and runs no spec.

| Gate | Shown | Not shown |
|---|---|---|
| A01 Paint | Dab, stroke, cancel, one commit per gesture (`editor_app_spec`, SDK `raster_edit_spec`) | real pointer, installed build |
| A02 Blend | Legacy and linear results, mask, hidden layer, group opacity (SDK `raster_flatten_spec`) | groups in the app |
| A03 Persistence | Stop at each save stage, damage, undo after reopening (`save_recover_spec`); 12 rounds of `kill -9` during saves lost no acknowledged edit; a system call trace shows files and folders synced in order; PNG decoded by separate Python code | power loss |
| A04 Access | Kit: 7 requests and 15 refusals, compared by value after mapping field names (see the protocol page); a second process is refused while one edits; pointer and script give equal pixels (`contract_kit_spec`, `editor_app_spec`) | two live windows |
| A05 Photo/vector | exposure edit exists, no scenario of its own | 16-bit, RAW, vector, text |
| A06 Mesh | import, move, add and remove face, undo, export (`deliver_spec`, `session_isolation_spec`) | UV, material, camera |
| A07 Animation | yaw 90 at frame 72 (`contract_spec`), animated opacity in video, held keys (`transcript_spec`) | camera cuts, parenting |
| A08 Composite | nothing | all |
| A09 Audio | gain -6.0206 dB halves; channels, resampling by the SDK, exact length (`deliver_spec`) | trim, routing, recording, automation |
| A10 Video | split, trim, ripple; frame 17982 is `00:10:00;00` (`deliver_spec`); roll and locked neighbours (`transcript_spec`) | linked audio, B-frames, proxies |
| A11 Transcript | two occurrences of one source; correcting text moves no clip; a cut shortens only the named clip; Korean captions; undo; SRT and VTT times (`transcript_spec`), kept over reopening (`save_recover_spec`) | linked audio follows a cut, speech recognition, a panel in the window |
| A12 Delivery | 288 frames and 576,000 samples per channel for 12 s, checked by separate Python code | compressed formats, color tags |
| A13 Resilience | damaged chunk, repeated names, disk write failure is reported, no partial export | devices, GPU, workers |
| A14 Packaging | newer format is refused | installation, providers |

Compiler: the specs and the command line ran on the seed built from `ormastes/simple`. The
rc.82 release has no test runner, so CI there checks compilation and prints a warning that specs did not run.

## Speed
1920x1080, one layer, compiled: planning, applying and saving a 100-point stroke takes about
1.3 s, most of it saving.
