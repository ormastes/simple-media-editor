# media.* protocol, version 1

One JSON object per line in, one per line out. `simple-media-editor run` serves it. The base is
`test/fixtures/agent_contract_kit`; this page adds what the kit does not have.

## Requests

Every request has `v` (1), `op`, `project` and `request` (an ID chosen by the caller).

| `op` | More fields | Result |
|---|---|---|
| `media.describe` | | `workspaces`: name, enabled, operations, limits |
| `media.query` | `at`, `frame` | `observed` |
| `media.sample` | `at`, `layer` (ID, or `*` for the flattened canvas), `x`, `y` | `rgba` |
| `media.plan` | `base`, `edits` (1 to 128) | `plan`, `changes` |
| `media.preview` | `base`, `plan`, `frames` (1 to 16) | `quality` (`state-only`), `samples` |
| `media.apply` | `base`, `plan` | `commit` |
| `media.history` | `base`, `action` (`undo` or `redo`), `commit` | `undone` or `redone` |

`base` and `at` must be the current revision. Unknown and missing fields are refused.

### `observed`

`media.query` returns one, `media.preview` one per frame in `samples`.

| Field | Meaning |
|---|---|
| `frame`, `sample_frame` | the frame, and the audio sample at which it starts |
| `layers` | layer ID to `opacity` (its curve at this frame, else its own value) and `visible` |
| `curves` | list of `id`, `property`, `value` at this frame |
| `gain_db` | audio track ID to gain |
| `clips` | clip ID to `track`, `program` `[start, end)` and `source` `[in, out)` in frames |

`media.transcript` with `at` returns `captions` in program order: `id`, `clip`, `lang`, `program` `[start, end)` and
`text`, once for each clip that shows the caption's source.

**This differs from the kit.** The kit's `expected.jsonl` names four values of its one project:
`yaw_deg`, `title_opacity`, `music_gain_db` and `voice_gain_db`. A project here can hold any layer or
track, so the values are listed by ID. `test/support/beacon.spl` maps one to the other, and
`contract_kit_spec` compares after that mapping, not byte by byte. Refusals here also carry `detail`.

## Edits

| `op` | Fields besides `op` and `id` |
|---|---|
| `layer.add` | |
| `layer.opacity` | `value` 0 to 1 |
| `layer.visible` | `visible` |
| `layer.mask` | `x`, `y`, `width`, `height`, `coverage` 0 to 255 |
| `layer.exposure` | `ev` -10 to 10 |
| `paint.stroke` | `color` `#RRGGBBAA`, `radius`, `hardness`, `opacity`, `spacing`, `pressure` (`none`, `size`, `opacity`, `both`), `erase`, `samples` `[[x, y, pressure], ...]` (up to 4096) |
| `animation.key` | `property` (`yaw_deg`, or `opacity` of a layer), `frame`, `value`, `interpolation` `linear`, or `hold` to keep the value until the next key |
| `clip.insert` | `track`, `source`, `start`, `source_in`, `source_out`, `source_duration` |
| `clip.split` | `frame`, `right_id` |
| `clip.trim_in`, `clip.trim_out` | `source_frame` |
| `clip.move` | `track`, `start` |
| `clip.ripple_delete` | |
| `clip.roll` | `right_id`, `frame`: moves the cut between two touching clips |
| `transcript.cut` | `from_frame`, `to_frame` (source frames), `right_id`: removes the passage from this clip and closes the gap on its track; the part after the cut is `right_id` |
| `caption.add` | `source`, `lang`, `from_frame`, `to_frame` (source frames), `text` |
| `caption.text` | `text` |
| `caption.remove` | |
| `audio.add` | `source` |
| `audio.gain` | `db` -120 to 12 |
| `mesh.add` | `obj` (OBJ text) |
| `mesh.move_vertex` | `vertex`, `x`, `y`, `z` |
| `mesh.add_face` | `a`, `b`, `c` |
| `mesh.delete_face` | `face` |

An edit that would move or shorten a locked clip is refused as `Locked`, also when it names another clip.

Pixel (x, y) covers x to x+1, so its center is x+0.5. `source` is a path inside the project folder.

## Rules

- A plan is checked edit by edit, each on the result of the one before. One refusal refuses all,
  and `index` names it. Nothing changes until `media.apply`.
- Repeating a request ID returns the stored reply. The same ID with other content is
  `RequestConflict`. Replies of apply, undo and redo are saved with the project; others last as
  long as the process.
- Undo and redo are new revisions. They name the commit they expect and refuse any other with
  `WrongHead`.
- When `run` prints a reply that changes the project, the change is already on disk.
- Plans last as long as the process.

Refusal: `{"ok":false,"error":CODE,"detail":TEXT,"revision":N}`. Codes: `Schema`,
`UnknownProject`, `RequestConflict`, `StaleRevision`, `UnknownPlan`, `WrongHead`, `Locked`,
`UnknownTarget`, `DuplicateId`, `Range`, `Unsupported`, `Io`, `Corrupt`.

## Project folder

`project.sdn` names three files in `chunks/`: the state, the undo history and the stored replies.
Files in `chunks/` are named by the SHA-256 of their content and never change. A save syncs new
chunks and then replaces `project.sdn`. A crash therefore leaves the old revision or the new one.
Unused chunks are removed after that. History keeps at most 200 commits and 512 MiB of pixels.
