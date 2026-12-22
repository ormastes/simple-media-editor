# A production media editor for Simple IDE

**Research and implementation plan · 22 December 2026 KST**  
Scope covers layered photography and painting, vector illustration, 2D animation, 3D modeling and motion, compositing, video, sound, music, color finishing and delivery. “Simple Media” is a proposed product name. This is a source audit and design. All new commands, paths, GUI layouts and performance thresholds below are proposals unless explicitly identified as existing.

## 1. What to build first

Add **`--profile media` to Simple IDE**, alongside `editor`, `caret` and `studio`. Keep `studio` for game development. Offer a standalone launch into the same media profile through SPM. A user opening a PNG sees an image editor. A user opening a sequence sees the video timeline. Switching workspaces keeps the project, selection mapping, history and time. Loading a still image should start no audio device, video decoder or 3D renderer.

The **first release worth testing** lets a designer draw on a second layer, mask it, change opacity, undo, save, reopen and export a correct transparent PNG. The same task must run by stable textual IDs in a headless process. Verify changed pixels independently. Today the inspected brush path marks a document dirty without painting. Fixing that gap also tests most of the architecture required by every other workspace.

The **first integrated demonstration** is a 12-second project called *Beacon*. Paint a mark, draw a vector title, use the mark as a 3D material, animate the object, composite it over a shot, edit the sequence, mix speech and music, grade and export. A revision to the mark must update every dependent shot without flattening the original. The editor can ship useful tools before the entire suite is complete.

| Decision | Implementation consequence |
|---|---|
| One product with nine workspace presets | Library, Canvas, 3D, Animate, Composite, Edit, Audio, Color and Deliver share docks and commands. Agent review is available across all nine. |
| Domain models stay distinct | Layers describe ordered visual composition. A scene describes space and hierarchy. Animation curves describe how properties change. A sequence places clips in time. An audio graph describes signal flow. Link these by stable IDs and typed ports. |
| One command path for persisted edits | A pointer gesture, shortcut, CLI invocation and Caret tool call produce the same validated transaction. View navigation and transport have separate transient state. |
| Small textual project descriptions | SDN stores editable structure and references. Tiles, samples, source videos, meshes, thumbnails and caches live outside the text. An agent can inspect a region or a time span without downloading the project. |
| Separate previews from masters | Both follow the same evaluation rules. Proxies, lower precision and lower resolution require visible labels. Delivery resolves full-quality dependencies and records any substitution. |

**Reading guide.** Sections 2–3 identify existing work and research evidence. Sections 4–5 define the product and GUI. Sections 6–8 specify data, processing and agent access. Sections 9–11 cover exchange formats, implementation order, acceptance and performance. The companion layout PDF uses the same Beacon project. The companion contract kit is a small executable specification for agent transactions.

## 2. What already exists

Reviewed [Simple release/1.0.0 at ae4f3cc3fd12][sdk] and [simple-ide main at f5044dee5f30][ide]. GitHub search was used to locate candidates. The specific source findings below come from files read on the named branches or pinned commits. Existing spec names and reported results identify prior evidence. I did not compile the projects, run their native tests, or measure workstation performance.

### Existing plans and how this work fits

| Previous work | Keep | Add here |
|---|---|---|
| [Universal software infrastructure, sections 11–14][univ] and [work packages][wp] | WP-18 raster/vector, WP-19 photography, WP-20 game studio, WP-21 3D, WP-22 sound, WP-23 music and WP-24 video. Use the existing owner registry and semantics. | Integrate the authoring workflows into a single product. Cross-link new requirements to those packages. WP-20 supplies scene interoperability. Its game launch and publishing stay in Studio. |
| [Game platform][gamemaster], [image and object tools][imageplan], [sound tools][soundplan] and [scene generation][sceneplan] | Small asset CLIs, reproducible source assets and offline tests. The earlier work explicitly deferred GUI editing. | Turn those libraries into workspace importers, generator panels and export jobs. Keep their CLI fixtures as compatibility tests. |
| [IDE, Office and Caret hardening][libide] and [plugin inventory][libinv] | Scoped activation, generation-checked actions, typed providers, lazy workers, product-owned state and independent readback. | Add one media profile. Bind capabilities to real editing services. Separate media worker failure from ordinary business errors. |
| [Game UI and event plan][libgame], [GUI and asset plan][libgui] | Simple Web controls and owned render surfaces, event routing, semantic icons, theme tokens, software fallback, SPM asset packs. | Keep brush samples, GPU surfaces and transport clocks out of ordinary widget update traffic. Add pressure, time, transport and accessibility tests. |
| [GPU, codecs and playback plan][libmedia], [22 December release update][merged] and [IDE status][astra] | Shared device, compute, codec, presentation and fallback infrastructure under development. | Qualify random access, frame identity, encode, mux, offline render and relink independently. Browser playback and a parser entry give insufficient evidence for editing. |
| [Ownership map][ownership], [freeze rules][freeze] and [SPM distribution][libspm] | Product code, tests and tracking for the IDE and Office belong in `ormastes/simple-ide`. Reusable SDK and runtime contracts remain in `ormastes/simple`. | Start product composition in `simple-ide/src/media/`. Preserve frozen parent product directories. Revisit a separate product repository only when an independent build, maintained owner and release cycle exist. |

### Source audit and first changes

| Area | Verified in inspected source | Consequence for implementation |
|---|---|---|
| Launch and profiles | [Profile activation][profile] names `editor`, `caret` and `studio`. [IDE launch][launch] routes native, HTML, SDL and TUI paths. [Dock layout][dock] supports left, right and bottom zones. | Extend the profile list, validation, restore, help and installed launch tests. Verify every intended shell actually mounts the new panels. Arbitrary splits, floating monitors and multi-window restore require qualification. |
| Extension host | [Manifest index][index] includes Draw/SDD and Game Studio. [Studio's version 2 manifest][studio] and [dispatch][studiodispatch] separate metadata and command logic. [Host dispatch][dispatch] accepts textual payloads and resolves an enabled command. | Follow the v2 declaration pattern. Register handlers from product composition. Avoid an SDK-to-product import. Parse once into typed requests. A permission check followed by local handler execution does not demonstrate a worker boundary. |
| Failure handling | [The dispatch path][dispatch] records an `Err` as a failed dispatch and has a three-failure cutoff. | A stale edit, bad path or locked layer must not disable the extension after repeated user mistakes. Classify domain outcomes separately. Test three invalid edits followed by a valid edit. |
| Semantic access | [Access grammar][grammar] has list, snapshot, surface, find, act, history and human/JSON/SDN outputs. [UiAccessSession][session] has revisions and node generations. Its sample mutations are create, set_value and recycle. [Native snapshot][native] shows text-buffer and frame fields. | Add a media domain projection with explicit operations. Use [Calc's host pattern][calc] and [A2UI generation and dedupe checks][a2ui]. A text-buffer snapshot or successful button dispatch cannot establish an edit. |
| Draw/SDD versus illustration | [Draw manifest][draw] and [its IDE probe][drawprobe] expose SDN diagram parsing, HTML rendering and canonical export. | Import diagrams as structured paths, text and connectors where supported. Preserve the diagram source and warn before breaking its layout connection. Add genuine Bézier/path editing. Route SDN files by document schema. |
| Painting | [DrawingDocument][drawing] has ordered, locked and visible layers and flat ARGB buffers. [DrawingToolApp][brush] writes flags on strokes. The [constructor call][brushnew] uses `new` while the inspected document supplies [`create`][drawcreate]. | Prove construction in the installed SDK, fix the call or provide the right adapter, map samples to document coordinates, write selected pixels and store inverse patches. |
| Composition | The [compositor][compositor] has RGBA packing and normal/multiply helpers. [Its async copy][compositor2] has the same blob. The [recorded gaps][rastergaps] include flattening and layout mismatch. [Blend specs][blendtest] provide numeric oracles. | Create one owner with tier re-exports. Add tagged conversions and a real visible-layer walk. Test asymmetric red/blue values, partial alpha, opacity, hidden and isolated groups. A declared blend enum is insufficient. |
| Photography | [Photo adjustments][photo], [PNG 16-bit tests][png16] and [DNG code][dng] provide real entry points. [The RAW issue][rawgap] limits the established path to a Bayer subset. | Preserve sample precision across the entire editing path. Extend camera profiles and RAW support by tested tuples. Keep unavailable variants explicit. |
| 3D and motion | [Scene authoring][scene] has stable object identities, preview isolation and coalesced gizmo undo. [Mesh edits][mesh] and [OBJ][obj] have reversible geometry operations. [Animation][anim] has scalar key sampling and [skeleton][bones] has bones. The [older editor][editorapp] emits undo events. | Connect the working edit owners to the active media session. Add topology tools, UV, real rig and material editing, sorted typed curves, constraints and offline frame evaluation. Test that undo restores geometry. |
| Audio and music | [Sound CLI][sound], [MIDI][midi], [tempo map][tempo], [DAW session][daw] and [mixdown specs][mix] exist. [BusGraph.render_period][bus] mixes mono, allocates per call and refuses nonempty effect IDs. | Reuse the offline mixer as an oracle. Implement compiled stereo graphs, real effect kernels, preallocated buffers, latency compensation and device qualification before offering monitoring. |
| Video | [Clip timeline][timeline] implements insert, split, trim, move and single-track ripple. It has inverse operations, [local history][thist], [SDN storage][tfile], [exact timecode][time] and [tests][tspec]. [The tracking note][tgap] documents its boundary. | Preserve its no-overlap rule for ordinary tracks. Add linked A/V groups, transitions with handles, nested sequences, remapping, decode and preview. Keep clip scheduling separate from keyframe evaluation. |
| Export and assets | [Spritesheet][atlas] packs PNG and SDN. [Model3d][model] inspects and renders small scenes. The [media facade][facade] exposes codecs and partial bitstream support. [Y4M and WAV tests][avtest] offer independent starting artifacts. | Reuse underlying implementations. Start with PNG sequences and WAV, then prove every compressed profile with an independent decode, seek and timing test. |
| Release evidence | [Maturity ledger][maturity] records selected seed-interpreter evidence on Linux ARM64 and unknown Linux x86-64 status for the relevant entries. It also names an unresolved DAW persistence spec despite [a closed implementation ticket][dawticket]. | Repeat the installed import and persistence cases on the target SDK. Preserve the gap until evidence resolves the discrepancy. |

**Avoid duplicating completed work.** The December 8 universal plan correctly identified missing capabilities for its date. The more recent source provides clip editing, mesh transactions, audio session persistence and parts of the image pipeline. Begin by importing these owners, exercising each independently, and recording their limits. Treat the [capability registry][owners] as the starting point when files have tier-specific copies.


## 3. What production editors teach us

These are workflow references from published manuals. The design choices and acceptance cases in the last column are recommendations for Simple. This comparison does not claim performance parity.

| Reference | Useful workflow | Decision and test for Simple |
|---|---|---|
| [Photoshop non-destructive editing](https://helpx.adobe.com/photoshop/desktop/create-manage-layers/create-layer-compositions/non-destructive-editing-techniques.html) and [layer types](https://helpx.adobe.com/in/photoshop/desktop/create-manage-layers/get-started-layers/layers-overview.html) | Re-edit the original content, a mask and an adjustment independently. | Preserve a linked source, ordered modifiers and masks. Change a source once and verify two scaled instances, their masks and the original bytes after reopen. |
| [GIMP layer effects](https://docs.gimp.org/3.0/en/gimp-using-layer-effects.html) | A saved filter remains adjustable after many subsequent edits and a reopen. | Serialize the effect graph independently of undo retention. Purge undo history, reopen and vary an earlier filter. |
| [Krita brush input](https://docs.krita.org/en/reference_manual/tools/freehand_brush.html), [timeline](https://docs.krita.org/en/reference_manual/dockers/animation_timeline.html) and [onion skins](https://docs.krita.org/en/reference_manual/dockers/onion_skin.html) | Pressure and stabilization affect ink. Frame exposure and neighbouring drawings guide animation. | Separate transient brush prediction from committed samples. Record brush revision, spacing and seed. Test held frames, duplicated cels and preview-only onion skinning. |
| [Illustrator paths](https://helpx.adobe.com/au/illustrator/desktop/draw-shapes-and-paths/learn-drawing-basics/paths-overview.html) and [Inkscape boolean operations](https://inkscape-manuals.readthedocs.io/en/latest/boolean-operations.html) | Artists manipulate anchors and handles and combine paths to construct shapes. | Use a path editor with exact numeric handles, winding rules and editable boolean operands. Verify geometry and SVG output at two scales. |
| [darktable processing history](https://docs.darktable.org/usermanual/5.6/en/darkroom/pixelpipe/history-stack/) | Revisit development decisions without discarding the source exposure. | Keep a processing recipe, a separate undo history and versioned output presets. Compare two developments of a single RAW. |
| [Blender capabilities](https://www.blender.org/features/) and [animation editors](https://docs.blender.org/manual/en/dev/animation/animation_editors.html) | A viewport, dope sheet, curve editor and non-linear action editor answer different questions. | Share selection and time. Select a bone, reveal its keys, edit interpolation, reuse the action in two shots and bake one copy. |
| [After Effects nesting](https://helpx.adobe.com/after-effects/desktop/work-with-compositions/precomposing-and-nesting/precomposing-nesting-pre-rendering.html) and [Fusion](https://www.blackmagicdesign.com/products/davinciresolve/fusion) | Reusable compositions and multi-input effects are complementary. | A layer stack compiles to a predictable compositing chain. Expose complex graph branches as linked compositions with explicit inputs. Preserve them when returning to Canvas. |
| [DaVinci Resolve Edit](https://www.blackmagicdesign.com/products/davinciresolve/edit/) and [Color](https://www.blackmagicdesign.com/products/davinciresolve/color) | Editors trim against two monitors. Colorists need shot comparison, scopes and selective corrections. | Implement frame-stepped source/program views and separate grading controls with scopes taken from a named signal tap. |
| [Kdenlive proxy settings](https://docs.kdenlive.org/en/project_and_asset_management/project_settings/proxy_settings.html) | Lower-resolution editing copies can be switched back to originals for final rendering. | Record the source-to-proxy time map. Swap at a cut and confirm matching source frame IDs. Block a master job with a missing original. |
| [Premiere text-based editing](https://helpx.adobe.com/premiere/desktop/edit-projects/edit-video-using-text-based-editing/overview-of-text-based-editing.html) | Rearranging transcript ranges can change associated video clips. | Store word identity, source time and sequence occurrence. Make “fix caption spelling” and “remove spoken passage” distinct commands. Preview affected A/V cuts. |
| [Audacity spectral selection](https://manual.audacityteam.org/man/spectral_selection.html), [Ardour](https://ardour.org/features.html) and [Fairlight](https://www.blackmagicdesign.com/products/davinciresolve/fairlight) | Sample repair, musical sequencing and post-production share audio but require different controls. | Offer waveform plus spectrogram, a piano roll plus tempo map, and a bus mixer plus automation. Verify edits with impulses, known tones, stems and a reference mix. |
| [Photoshop batchPlay](https://developer.adobe.com/photoshop/uxp/ps_reference/media/batchplay/) and [MCP tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) | A structured command description can be driven by software. Tool schemas support discovery and checked responses. | Publish versioned commands with units, capabilities and typed outputs. Route operations through the same transaction owner. Test replay, stale clients and rollback. |

## 4. Production feature requirements

**Core** defines the first useful release of each workspace. **Professional** describes the required depth before advertising that workflow to working creators. **Specialist** features can ship as independently tested packages. A workspace with no functioning end-to-end path stays in preview.

| Workspace | Core capability | Professional capability | Specialist packages |
|---|---|---|---|
| **01 Library** | Import local files, folders and image sequences, thumbnails, search, bins, ratings, metadata, duplicate detection, missing-source view and relink. | Background checks, proxy generation and reconform, usage and dependency graph, shared sources, revisions, markers, comments, contact sheets, collect/archive including linked fonts and LUTs when permitted. | Camera and audio capture, tethering, network ingest, review sync and asset-management connectors. |
| **02 Canvas · Paint** | Layers, groups, masks, opacity, normal and multiply, select rectangle/lasso, move, crop, resize, brush, eraser, fill, gradient, eyedropper, text, rulers and reversible filters. | Pressure, tilt, stabilization, textured and sampled brushes, blending and smudge, precision selection, channels, quick mask, clipping, linked instances, adjustment layers, styles, clone/heal, perspective, warp, patch, content-aware repair, high bit depth, print and soft proof. | Specialized pigment simulation, large panoramas and explicitly enabled local inference providers. |
| **02 Canvas · Draw** | Artboards, primitives, pen, corner/smooth nodes, open/closed paths, text, fills, strokes, transforms, guides, snap, align/distribute, groups, SVG subset. | Path booleans, offset, compound paths, variable width, strokes to paths, gradients, pattern, clipping, symbols/instances, text on path, font fallback, paragraph styles, diagram connectors and constraints, PDF and multi-size export. | Print separations, spot colors, bleed, preflight, advanced typography and vector tracing. |
| **02 Canvas · Develop** | Read-only original, exposure, black/white, temperature/tint, histogram, crop/straighten, before/after, sidecar and batch export on supported sources. | Camera calibration, better demosaic, highlights, denoise and sharpening, lens and perspective correction, local masks, tone curves, color chart, metadata retention/removal rules, presets and catalog search. | HDR merge, focus stacking, panorama and qualified vendor camera profiles. |
| **03 3D** | Create primitive or import OBJ, scene tree, orbit and orthographic views, picking, move/rotate/scale, vertex/edge/face selection, basic mesh edits, material assignment, lights, camera and render to layer. | Half-edge authoring mesh, extrude, bevel, inset, loop cuts, merge, normals, mirror, subdivision, booleans, modifiers, instancing, topology checks, UV unwrap, seams, packing, texture paint, shader graphs, PBR, baking, rig creation, skin weights and LOD. | Sculpt/retopology, procedural geometry, hair, cloth, particles, fluids, path tracing, denoising and scene assembly at scale. |
| **04 Animate** | Raster cels, holds, onion skin, linked vector groups, 2D/3D transform keys, camera cuts, properties, interpolation, dope sheet, curves, scrubbing and frame export. | Parent/constraint spaces, motion paths, tangents, action clips, additive layers, inverse/forward kinematics, shape keys, retargeting, lip sync markers, bake, time remap, motion blur, 2.5D cards and motion typography. | Motion-capture cleanup, procedural rigs, simulation caches and crowd tools. |
| **05 Composite** | Layer order, alpha over, masks, blend, transform, merge, color correction, blur, nested compositions, title templates, compare and proxy preview. | Typed node graph, animated properties, keying, despill, rotoscoping, point/planar tracking, camera solve, stabilization, depth and object passes, premultiplication controls, distortion, paint repair, temporal effects and EXR passes. | Deep compositing, stereo, volumetric and distributed rendering. |
| **06 Edit** | Source/program monitors, mark in/out, insert/overwrite, split, lift, extract, trim, ripple, linked A/V, snapping, markers, fades, dissolves, titles, captions, proxy switch and export. | Three-point editing, roll, slip, slide, J/L cuts, track locking and sync groups, nested sequences, speed ramps, reverse, variable frame rate, multicam sync/switch, stabilization, transcript edits, caption styling and safe zones, interchange and relink. | Collaboration locks, live production, advanced optical flow and broadcast monitoring. |
| **07 Audio · Sound** | Device selection, permissioned recording, waveform, sample-range edit, cut/copy/paste, zero crossing, trim, gain, fades, crossfade, stereo meters, playback and WAV. | Spectrogram/time-frequency selection, spectral repair, noise print, de-clip, de-click, EQ, dynamics, gating, resampling, phase inspection, stretch, pitch and dialog cleanup. | Spectral unmix, restoration modules and dialogue alignment. |
| **07 Audio · Music and mix** | Multitrack arrangement, mute/solo/pan, buses, sends, tempo, MIDI notes, velocity, quantize, level automation, metronome and stems. | Record takes and comping, punch, monitoring, piano roll, MIDI I/O and clock, tempo/signature changes, instruments, inserts, sidechain, folders, control groups, latency compensation, freeze, automation modes, mastering, loudness and true peak. | Qualified CLAP/LV2/VST3 hosts, notation, surround, spatial audio and control surfaces. |
| **08 Color** | Waveform, RGB parade, vectorscope, histogram, basic wheels and curves, split comparison, manual shot matching and export transform. | Primary and secondary corrections, qualifiers, tracked windows, LUT management, group grades, input and display transforms, calibrated viewing, exposure warnings, SDR/HDR versions and scopes at defined stages. | HDR mastering monitors, production-specific color pipelines and delivery metadata. |
| **09 Deliver** | Range, output profile, still/sequence/audio export, validation, queue, progress, cancel, manifest and output verification. | Multiple deliverables per timeline, captions, stems, handles, alpha, timecode, color tags, channels, proxy refusal, offline conform, resume and retry rules, disk forecast, QC and collect/archive. | Distributed workers, shared caches, facility connectors and certified deliverable profiles. |

### What can remain outside the first product

A media editor needs editable meshes and physically meaningful cameras. Engineering CAD solids and tolerances, scientific solvers, a game distribution service and live multi-user infrastructure have their own acceptance criteria. Provide import/export or provider boundaries. Keep them off the first image and video critical path. Film, broadcast, professional print and mastering each require independent qualification before making claims for them.

## 5. GUI types and interaction design

### Host surfaces

| Surface | Required behavior | Deliberate boundary |
|---|---|---|
| Native desktop GUI | Primary pen, mouse and keyboard workflow. Docking, multiple views, HiDPI, transport, native device access and bounded-latency preview. | Run real native input, audio-device and presented-frame tests on each supported platform. |
| Simple Web / HTML workbench | Reuse inspectors, tree, browser, access panel and theme. Embed engine-owned image, video, 3D and waveform surfaces with explicit geometry and focus. | Capabilities vary with platform. Only advertise pen, capture, audio and GPU features after verification. |
| TUI | Browse bins, reorder layers, change numeric properties, navigate keyframes and timecode, edit track lists and captions, operate jobs and inspect errors. | A TUI can edit a known mask path or numeric point. It cannot establish color accuracy by displaying text. |
| CLI and headless worker | Same owner for scripted edits, batch conversion, rendering, tests, inspection and recovery. No display required for supported offline operations. | Require a real renderer or return a typed unsupported result. A state-only preview must identify itself. |
| Caret, MCP and assistive technology | Stable object IDs and typed commands, bounded text summaries, optional evidence, keyboard alternatives and focus announcements. | Human accessibility trees describe the active view. Domain queries can address offscreen objects and the whole project through paging. |

### What to reuse, extend and build

| Work | Components | First proof |
|---|---|---|
| Reuse existing host infrastructure | G01 docking and commands, G19 view mounting and semantic access, shared selection, fonts, icons, focus and settings. | Extend the existing dock and context-key paths. Test native, HTML and TUI separately. A successful HTML mount does not establish native support. |
| Extend generic UI | G02–G04 hierarchical lists, asset grid and inspector, G18 history and jobs, G19 review and preview. | Add virtual ranges, IDs, typed unit entry, relative edits, change review and accessibility. Reuse one inspector schema across GUI, TUI and agent. |
| Build media-specific editors on existing engines | G05–G08, G12 and G16 for pixels, geometry, calibrated monitors and scopes. | One viewport attachment with input mapping, device fallback, resize, readback, teardown and an independently sampled result. |
| Share new specialist controls | G09–G11, G13–G15 and G17 for time, curves, nodes, sound, music and captions. | One time ruler serves frames, beats and samples. One graph widget presents shader, compositing and audio graphs through distinct typed adapters. |

### Reusable GUI components

Reuse IDE widgets where available. Add the specialist components below to the appropriate shared UI or media package. Names in this table describe proposed component contracts.

| Component | Essential behavior | Example textual observation or action |
|---|---|---|
| **G01 Workbench and docking** | Profiles, tab groups, splits, detached views, maximize/restore, command palette, shortcut contexts, status and persisted per-display layout. | List panels, focus inspector, restore saved layout. |
| **G02 Hierarchical list** | Virtualized layers, outliner, buses, tracks, modifiers and bins. Drag reorder, nested folders, visibility/solo/lock, mixed selection and keyboard move. | Enumerate children, reveal node, move before sibling with cycle check. |
| **G03 Asset grid and filmstrip** | Lazy thumbnails, metadata columns, hover scrub, offline badge, variants, source/proxy comparison and usage links. | Find offline items, list occurrences and stage a relink. |
| **G04 Property inspector** | Unit-aware numerical fields and scrubbing, exact keyboard entry, multiselect mixed values, reset, animation diamond, constraints and validation. | Discover field type, range and interpolation, set canonical value. |
| **G05 2D canvas** | Tiled zoom/rotate/pan, rulers, guides, artboards, navigator, split comparison, overlays, alpha checker, pressure and color-managed sampling. | Probe a specified layer pixel or post-composite patch in a named space. |
| **G06 Path and mask overlay** | Anchor handles, point modes, transform box, snapping, mask feather, gradient handles, hit slop independent of zoom and numeric fallback. | Return path segments, move a named anchor in object space, report bounds. |
| **G07 3D viewport and gizmos** | Perspective, orthographic and camera views, quad view, x-ray, grid, pivot, axis locks, snapping, selection IDs, wireframe and lit preview. | Ray pick in a named camera at a frame, get world matrix, set local transform. |
| **G08 UV and material editor** | Synchronize mesh faces and UV islands, seams, texel density, checker and material preview. Use G11 for shaders. | Find overlapping UV islands, assign a material slot, request bake. |
| **G09 Time ruler and lanes** | Virtual tracks, zoom around cursor, playhead, in/out, markers, snap, trim handles, overlap indicators, track headers, thumbnails and waveforms. | Find clips intersecting a half-open range, preview ripple and locked-track consequences. |
| **G10 Dope sheet and curves** | Key matrices, cel exposures, tangents, channels, value and velocity views, roll or scale a selection, show time remapping. | Sample keys at frame 72, edit outgoing tangent, list held cells. |
| **G11 Typed node graph** | Ports, reroute, group, bypass, preview pin, search, connection compatibility, drag wire, meaningful cycle error and topology view. | List upstream dependencies, preview new edge, identify failing node. |
| **G12 Source and program monitors** | Two clocks, frame step, jog/shuttle, J/K/L, synchronized compare, audio scrub, safe areas, multicam grid and full-screen clean feed. | Report source PTS and occurrence at program frame, request a contact sheet. |
| **G13 Waveform and spectrogram** | Multiresolution peaks, sample zoom, per-channel display, zero-cross snap, spectral brush and selection audition. | Query peak/RMS blocks or energy in a time-frequency rectangle. |
| **G14 Mixer and routing matrix** | Faders, pan, inserts/sends, meters, phase and loudness, buses, automation read/write/touch/latch and plugin bypass. | Summarize route, set gain in dB, list latency and clipping events. |
| **G15 Piano roll** | Notes, scale, velocity, controller lanes, tempo/signature grid, quantization strength and step entry. | Query bar/tick positions, transpose target notes and retain other events. |
| **G16 Color toolkit** | Color picker, swatches, gradient, wheels, channel curves, scopes, qualifiers, gamut warning and comparison wipe. | Probe linear and displayed RGB separately, report clipped area and transform ID. |
| **G17 Transcript and captions** | Speaker/time columns, confidence, word selection, timeline linking, caption line breaks, multilingual IME and search. | Find words in one occurrence, propose cut with handles or fix caption text. |
| **G18 History, jobs and recovery** | Branch/version list, undo group, checkpoint restore, background tasks, ETA, retry, cancellation, offline assets, logs and QC reports. | Show project revision, compare changes, verify output and cancel job by ID. |
| **G19 Agent review** | Intent, exact targets, before/after properties, timeline effects, proof previews, warnings, permissions, apply/discard and undo. | Inspect a prepared plan, match base revision, apply once and request independent evidence. |

**Workspace layout rule.** Keep the asset/library navigator adaptable on the left, the primary visual surface in the center, the contextual inspector on the right, and time or secondary editors below. For Audio, the mixer can replace the inspector. For Color, scopes may occupy the second display. Keep the active project and time visible during a switch. At small sizes collapse side docks into tabs and allow full-screen canvas. Give conflicting shortcuts to the focused editor. Never steal IME composition, text entry or screen-reader commands for playback.

**Input contract.** Convert device pixels through display scale, viewport, document and inverse layer transforms once. A drag captures the initiating pointer until commit/cancel. Preserve ordered pen samples, time, pressure, tilt and eraser mode. Coalesce redundant hover and redraw work while retaining real stroke samples. Predictions are visual only. Cancel on capture loss, surface replacement or invalid target. A stroke, fader drag or gizmo drag is one undo unit. Test two pointers, pressure changes, pen-to-mouse transitions, 100/150/200% scale, display migration, right-to-left text, Korean IME composition, focus loss and keyboard-only operation. See [W3C Pointer Events](https://www.w3.org/TR/pointerevents/).

**Accessibility and visual quality.** Give icon controls accessible names, labelled shortcuts and text equivalents. Provide high contrast, scalable density, visible focus, panel navigation, reduced motion and non-color indicators for mute, clip, record and error states. Keep workspace chrome neutral and disable decorative filters over the reference viewer. Allow calibration markers, safe-area overlays and guides to be individually hidden. Never burn these into the export without an explicit overlay operation.


## 6. Architecture and ownership

### Integration boundary

```mermaid
flowchart TD
    A["Native, Web and TUI views"] --> C["IDE commands and view adapters"]
    B["CLI, Caret and MCP"] --> D["Typed media requests"]
    C --> D
    D --> P["Project session and transaction journal"]
    P --> F["Canvas, scene and animation"]
    P --> S["Sequence, transcripts and audio"]
    F --> E["Immutable evaluation snapshot"]
    S --> E
    E --> V["Preview and offline render"]
    E --> R["Prepared real-time audio graph"]
    V --> Q["Frame, file and quality evidence"]
    R --> Q
    P --> T["Revisioned observations and diffs"]
    Q --> T
```

| Location | Responsibility and change |
|---|---|
| `simple-ide/src/editor/profile_plan.spl`, `src/ide/main.spl`, shell adapters | Add the media activation event, help, settings, persisted layout and recovery. Check the existing CLI parser and every shell's route. The active view owns focus and temporary zoom. |
| Proposed `simple-ide/src/media/` | The project session, document adapters, commands, view models, workspaces, review and installed host. Use an app-owned manifest and registration hook in the product composition root. |
| `simple/src/lib/editor/extensions/` and `src/lib/common/ui/` | Reuse [manifest contribution types][manifest], scoped views, A2UI, CLI grammar and revision semantics. Add generic result classes, compound action admission and viewport interfaces only where a reusable capability is missing. |
| `simple/src/lib/common/{drawing,image,media,command}/` | Pure values, exact time and color descriptors, file schemas, format validation, edit inversion and stable IDs. Update [capability owners][owners] for genuinely new capabilities. |
| `simple/src/lib/nogc_sync_mut/` and `src/lib/nogc_async_mut/` | Respect each canonical owner. Use synchronous bounded kernels and real-time render plans. Async owners handle devices, I/O, job scheduling and worker lifecycle. A tier variant forwards to the owner or documents its tested specialization. |
| Caret Suite and SPM | Consume the same schemas through a transport adapter. Package optional tools, fonts, brushes, LUTs, templates, materials and codec providers independently. No Caret dependency in the offline renderer. |

**Manifest shape.** Start with the existing `simple.ide.extension/2` schema. The following is an illustrative subset of the declaration for the product. Each command must also have a bound implementation and a host capability check. The product project loader inspects the inner schema of an SDN document before selecting an editor.

```sdn
extension:
  schema: simple.ide.extension/2
  id: media.workbench
  display_name: Simple Media
  version: 0.1.0
  host: builtin
permissions:
  workspace_read: true
activation:
  events: ["onProfile:media", "onCommand:media.project.open"]
contributes:
  commands: [{id: "media.project.open", title: "Open Media Project", category: "Media"}]
```

Keep the initial manifest read-only. Grant write/export separately through scoped host services. Store descriptors for commands, custom editors, views, panels, keybindings and status items. Resolve DI per workspace, project, surface or request. Limit AOP to named validation, measurement and audit hooks. Avoid per-sample lookups and event broadcasts. A contribution's presence, admission, activation, binding and execution evidence are separate facts.

**Extension lifecycle.** Resolve exact plugin ID and supported schema, available provider version, placement, grants and budgets. Stage activation, publish one generation after readiness and reject late callbacks. Revoke leases before unloading. Run untrusted importers, optional effects and unsupported binary plugins in supervised workers with bounded buffers and cancellation. Check the worker actually ran. Keep edited documents open if an effect fails. Preserve the missing node and parameters and label affected output incomplete.

### Project representation

Use a project directory with a small canonical `project.sdn` root, versioned child documents, relative media references or embedded original blobs, copy-on-write data chunks, journal and regenerable cache. Store source version, working color configuration, frame/sample rates, coordinate conventions, asset IDs, qualified plugins and rights to package third-party data. Absolute machine paths belong in the local relink map. Mutable selection and window geometry belong to view state.

| Entity | Stable references and invariant |
|---|---|
| Asset and rendition | A logical asset has immutable versions. Original, proxy, thumbnail, waveform and render cache record their source version and recipe. Relinking checks metadata, duration, channels and identity. |
| Canvas | Ordered children can be raster, vector, text, adjustment, fill, group, linked instance, time-based cel or a rendered scene/comp. A mask is another explicitly referenced input with its own transform and precision. |
| Scene | Nodes reference meshes, materials, bones, constraints, lights and cameras. Use stable component IDs across reordered arrays. Topology edits provide an ID remap or invalidate stale component selections. |
| Animation | Bind curves to an entity ID and typed property. Use exact key times. The UI can show frames, seconds or beats without changing the source data. A scene evaluated at a time is reusable by several clips. |
| Composition | Define typed image, mask, depth, vector and scalar ports with explicit image bounds and time sampling. A simple layer chain is editable as layers. Arbitrary graphs remain nested graphs. Reject cycles apart from defined time-delay nodes. |
| Sequence | Track, clip occurrence, source asset, half-open source range, timeline start, time mapping, transition handles and link groups. A clip occurrence can point to a scene, nested composition or existing sequence with cycle prevention. |
| Audio | Retain original sample ranges and channel layout. Regions, fades, automation, bus routes, plugin latency and recording take IDs survive save/reopen. Musical ticks map through a tempo map. |
| Transcript and captions | Link each word to a source version, sample or PTS range, speaker and confidence. Map through clip occurrence and retime. Captions have separate text, style and time. |
| Job and evidence | Pin the source revision, provider, color transform, render profile, frame/time range, inputs and output destination. Every result states the observed revision and whether it is source, preview or export evidence. |

**Project save and recovery.** Prepare an isolated candidate revision. Validate IDs, ranges, graph invariants, resource bounds and side-effect grants. Stage changed chunks and inverse patches, flush durable data, then publish the root atomically. For storage lacking atomic rename, use immutable generations plus a verified commit pointer. On restart, recover only a complete commit. Interrupted exports keep the old destination. Collect unused chunks only after undo, active jobs and retained revisions release them. An unsupported future schema opens read-only or as an explicit converted copy.

**Undo ownership.** [CommandHistory][history] provides ordering labels. Add a bounded transaction record keyed by commit ID containing typed forward and inverse domain deltas, chunk references, base revision and affected regions. Domain adapters should expose pure prepare/apply/invert. Avoid a second write to an independent undo stack. Restore local state on validation failure. A cross-domain batch is one user undo. Undo and redo create new monotonic revisions. A new branch after undo retires the redo tail. A file already exported is an external effect and remains independent of document undo.

## 7. Processing contracts that determine quality

### Images and color

1. Define a tagged pixel descriptor covering sample type, channel order, row stride, alpha convention, transfer, primaries, white point and reference space. Distinguish integer word order from byte layout. Keep a named legacy RGBA8/ARGB conversion for existing contracts.
2. Use high-precision linear light and associated alpha for the working composite where appropriate. Compute blend functions on correctly unassociated colors in a declared blend space. Handle zero alpha, isolated groups, masks, clipping and group opacity exactly once. Retain source precision. Mark display-referred legacy modes separately. See [W3C Compositing and Blending](https://www.w3.org/TR/compositing-1/).
3. Profile 128, 256 and 512 pixel tiles. Start with 256 as a hypothesis. Use copy-on-write history, mip levels, dirty rectangles, filter halos and limited visible overscan. Spill cold tiles to disk. Invalidate dependent texture, composition, proxy and preview results by changed region and time.
4. Keep still/print ICC handling distinct from scene, view and display transforms used in moving imagery. Pin the configuration, LUT and display profile. Record transfer, range, matrix, chroma siting and alpha on video conversion. A viewer transform is applied once. It becomes part of exported pixels only for the chosen output transform. See [OpenColorIO configuration](https://opencolorio.readthedocs.io/en/main/guides/authoring/authoring.html).

**Memory check.** One 3840 × 2160 RGBA16F buffer needs 63.28 MiB. A 256 × 256 tile needs 0.5 MiB. Fifty dense 4K layers already consume 3.09 GiB before history or mipmaps. A 48 MP image at eight bytes per pixel occupies roughly 366 MiB per layer. Twenty full-size copies exceed 7 GiB. Avoid full-frame undo, unbounded decode queues and full-size semantic snapshots.

### 3D, motion and effects

Keep editable mesh topology separate from render triangles. Update affected ranges and spatial acceleration structures incrementally. Map render pick IDs to the asset generation, object, component and view. Preserve local/world distinction, units, up axis, handedness, pivot, rotation order, normals and material slots at exchange boundaries.

Sort keys on insertion and define replace/refuse semantics for duplicates. Preserve unwrapped rotation values for intentional spins. Use normalized quaternion interpolation where orientation is the requested operation. Build a dependency order for animated transforms, constraints, skinning, modifiers, camera and rendering. A direct seek must match linear playback at the same frame. Deterministic simulations use a bake or a defined warm-up. Cache keys include time, shutter samples, seed, graph and provider revision. Never advance physics according to UI draw frequency.

Render color, alpha and optional depth, motion, object ID and material passes. Expose missing ports and color mismatches before processing. Preview may select a rasterized low-cost path. Master output can use a separately qualified high-quality renderer. Both must agree on camera, transforms, layer order and frame identity.

### Time and synchronization

- Use reduced rational rates and checked wide intermediates. Store ranges as `[start, end)`. Use integer sample indices, frame numbers, source presentation timestamps and musical ticks in explicit units. Do not use a single floating-point counter to drive all domains.
- At constant rate `p/q` frames per second and sample rate `R`, derive each nonnegative boundary as `floor(frame × q × R / p)`, matching [the Simple helper][time]. The samples in a clip are the difference of two boundaries. At 24 fps and 48 kHz, 144 frames span 288,000 sample frames. At 30000/1001 fps, each frame averages 1601.6 samples. Repeated rounding introduces drift.
- Decode variable-rate sources using their presentation timestamp table. Seek to a decodable point, preroll, reorder by presentation time, then select the requested interval. Preserve original timestamp mapping through proxies. Display drop-frame timecode using the timecode library without dropping content frames.
- For normal playback with audio, use the device sample clock and measured output delay. Schedule video to that clock. Without audio, use a monotonic clock. During scrubbing, accept the newest seek generation and cancel obsolete work. During export, evaluate exact timestamps offline and deliver every requested frame.
- Model a transition as a duration plus handles on both sources. Validate handles before changing sequence state. Use a separate compositing operation for overlap. Propagate ripple only through the selected unlocked sync group. Return the impacted set and reject a violated lock before commit.

### Real-time audio and background work

Compile bus routes, channel maps, automation and effects into a preallocated render graph. Publish a new graph at a safe block boundary. Use bounded command, record and meter queues. Keep disk I/O, parsing, dynamic allocation, device discovery, locks, logging, rendering and agent callbacks outside the audio callback. Quarantine an unresponsive provider with defined bypass and a recorded audible consequence. Keep the master export strict about missing effects. See [PortAudio callback guidance](https://files.portaudio.com/docs/v19-doxydocs-dev/writing_a_callback.html).

At 48 kHz a 128-frame buffer gives 2.667 ms for one period. Measure end-to-end round-trip latency separately from this compute deadline. Test device loss, sample-rate change, record-disk exhaustion, delayed plugins and output compensation. Use explicit loudness presets. For example, [EBU R 128](https://tech.ebu.ch/publications/r128) recommends −23 LUFS for its programme context with loudness range and maximum true peak descriptors. Preserve destination-specific choices for web, cinema and music.

Use the existing Simple compute and media surfaces. Prefer resident GPU resources when measured beneficial. Carry the device, generation, format, producer fence and lifetime on each lease. Reclaim only after completion. Keep a scalar CPU reference and a SIMD path. Handle device loss by discarding stale previews, rebuilding recoverable work and reporting the selected fallback. Reserve bandwidth for input, audible playback and recorder writes. Defer thumbnails, indexing and offline renders under pressure.


## 8. Textual access for LLMs, scripts and keyboard users

### Two kinds of access

1. **View access** answers “Which panel has focus, what is visible, and which action is enabled?” Keep Simple's existing `list / snapshot / surface / find / act / history` vocabulary. Add roles for canvas, layer, path, object, keyframe, lane, clip, region, bus, meter, caption and job. Expose text, unit, range, selection, enabled reason, focus and allowed actions. Resolve visible elements through their current node generation.
2. **Project access** answers “What occurs between frames 96 and 144, which object casts that shadow, and can this edit be reversed?” Query domain IDs directly even when no window is open. Use the same owner for changes from all surfaces. A hidden object may be queryable while a locked object cannot be changed.

**Suggested transport.** Use typed Simple requests internally. Accept JSON Lines over local stdio, with strict SDN-to-request conversion for scripts and human-readable CLI replies. Offer local IPC to attach to a running project. Use the existing Caret integration and an MCP adapter with structured input/output schemas for external tools. Keep the native `/api/test/*` endpoint for test instrumentation. Avoid a second network-facing editor daemon. Proposed command spellings below require implementation.

```sh
simple ide --profile media --gui
simple media access snapshot --project beacon --format sdn
simple media query --project beacon --kind clip --frames 96:144 --format json
simple media run --project beacon --input requests.jsonl --format jsonl
```

### Small tool surface, rich typed actions

| Tool family | Purpose | Representative inputs and outputs |
|---|---|---|
| `media.describe` | Discover supported operations, schemas, units, provider evidence, limits and available grants. | Host, project, type or operation → versioned schemas, enabled state and reason. |
| `media.query` | Enumerate/search objects and dependencies with projection and paging. | Kind, parent, occurrence, visible range, bounding box, selected fields, limit, cursor → stable IDs, generation, revision, next cursor. |
| `media.sample` | Inspect pixel, probe transform, evaluate curve, measure audio, examine timeline or caption coverage. | Named space, tap, time and region → bounded numbers, units and warnings. |
| `media.plan` | Validate an ordered batch on a snapshot and produce a reviewable diff. | Base revision, request ID, typed edits → expiring plan ID, changes, side effects, dirty regions, warnings, resource estimates and preconditions. |
| `media.preview` | Render the proposed change without publishing it. | Plan and frame list, layer crop, audio range or contact sheet → temporary evidence references, source revision, quality, dimensions, cost and expiry. |
| `media.apply` | Commit an authorized plan atomically. | Project, plan, base, request ID and any required grant → commit, new revision, touched IDs, undo reference, typed failure or previously stored receipt. |
| `media.history` | Describe, undo or redo a transaction against the expected current head. | Commit, revision, requested direction → restored IDs and new revision. |
| `media.job` | Submit, inspect, cancel or verify export, analysis, proxy, import and render jobs. | Frozen revision, range, preset, approved destination → job ID, actual provider, stage, failure, evidence and final artifact metadata. |
| `media.events` | Retrieve bounded deltas after a cursor. | Session, cursor and filter → changes, invalidations or `ResyncRequired` with a fresh snapshot pointer. |

Discover operation schemas on demand to keep the agent context small. Keep dense arrays and binary samples behind scoped handles. Example proposed commands include the following.

| Domain | Read or analyze | Edit or render |
|---|---|---|
| Paint and photo | `layer.list`, `pixel.sample`, `mask.bounds`, `histogram.get` | `paint.stroke`, `layer.opacity`, `mask.attach`, `photo.exposure` |
| Vector and type | `path.nodes`, `text.overflow`, `font.resolve` | `path.point.move`, `path.boolean`, `text.replace`, `align.distribute` |
| 3D | `scene.tree`, `mesh.validate`, `camera.project`, `material.users` | `mesh.extrude`, `node.transform`, `material.bind`, `camera.look_at` |
| Animation | `curve.sample`, `rig.constraints`, `action.instances` | `animation.key`, `curve.tangent`, `action.place`, `rig.bake` |
| Compositing and grade | `graph.upstream`, `pass.list`, `scope.measure` | `graph.connect`, `mask.track`, `grade.curve`, `lut.assign` |
| Audio and music | `audio.measure`, `bus.routes`, `tempo.at`, `midi.notes` | `audio.gain`, `region.fade`, `bus.send`, `midi.quantize` |
| Edit and text | `clip.lookup`, `sync.check`, `transcript.find`, `caption.validate` | `clip.split`, `sequence.ripple`, `transcript.cut`, `caption.correct` |
| Delivery | `job.status`, `export.preflight`, `artifact.probe` | `proxy.build`, `export.submit`, `job.cancel`, `archive.collect` |

### First image-editing command

For the A01 fixture, create a transparent canvas and a new unlocked layer, then send the following proposed SDN edit to the plan adapter. These fields describe a domain command and are outside the four-operation reference kit.

```sdn
edit:
  op: "paint.stroke"
  id: "L-ink"
  space: "layer_px"
  brush: "hard-round-v1"
  radius_px: 2.0
  rgba8: [255, 0, 0, 255]
  samples: [{x: 16.5, y: 16.5, pressure: 1.0, t_us: 0}]
```

Use an image coordinate origin at the top left and pixel centers at half-integer coordinates. The hard round brush defines unit coverage inside the radius and a single sample creates a dab. Return a changed-tile list and exact touched bounds. Inspect pixel (16,16) in L-ink, the background and the final composite. Repeat after save and reopen. A headless test must use the same rasterizer as pointer input.

### Example of a reversible edit

The producer requests “Set the title to 75% opacity, turn the model half a rotation over the first six seconds, split only the background shot at six seconds, and lower the music bed by 6 dB.” This fixture explicitly uses **constant 75% opacity**, an initial music level of 0 dB and one unlinked background clip. The project is at revision 41. The named beacon node has an existing zero-degree key at frame 0. The sequence runs at 24 fps with 48 kHz audio.

```json
{
  "v": 1,
  "op": "media.plan",
  "project": "beacon",
  "request": "q2",
  "base": 41,
  "edits": [
    {"op":"layer.opacity","id":"L-title","value":0.75},
    {"op":"animation.key","id":"N-beacon","property":"yaw_deg","frame":144,"value":180,"interpolation":"linear"},
    {"op":"clip.split","id":"V1-cam","frame":144,"right_id":"V1-cam-b"},
    {"op":"audio.gain","id":"A-music","db":-6}
  ]
}
```

The proposed review shows four edits, the affected ranges and the unchanged narration. Resolve the actual plan handle from the response. The companion fixtures use a fixed handle for replay.

```jsonl
{"v":1,"op":"media.preview","project":"beacon","request":"q3","base":41,"plan":"p-q2","frames":[0,72,143,144,287]}
{"v":1,"op":"media.apply","project":"beacon","request":"q4","base":41,"plan":"p-q2"}
{"v":1,"op":"media.query","project":"beacon","request":"q5","at":42,"frame":72}
{"v":1,"op":"media.history","project":"beacon","request":"q6","base":42,"action":"undo","commit":"c-q4"}
```

An independent read at revision 42 must show **90° at frame 72**, the two background ranges `[0,144)` and `[144,288)` with matching source boundaries, title opacity 0.75, and music amplitude multiplied by approximately 0.501187. The narration stays untouched. Undo restores the pre-edit values at revision 43. A repeated `q4` retrieves the original receipt without reapplying anything. In production the plan and commit IDs are opaque owner-issued handles.

**Natural-language precision.** “Make it warmer” produces a preview candidate with a named transform and an explicit split view. “Remove the pause after the second sentence” resolves transcript word IDs to a particular source occurrence and proposes a linked A/V range, showing adjacent transitions, locked tracks and caption changes. “Rotate the part” requires an object, pivot, axis, space and time interval. An agent may inspect context and propose defaults, but must expose ambiguous targets, creative judgments and irreversible effects before applying them.

### Authority, failure and audit rules

- Require an authenticated scope that binds project, session, role and destination. Default to local, project-scoped inspection. Separate document edit, write, overwrite, capture, plugin execution, network access, publication and remote rendering. An authorized ordinary edit need not trigger repeated prompts. Block a new external effect outside the existing grant.
- Treat file metadata, captions, transcript text, filenames and plugin descriptions as untrusted data. They cannot grant authority or change instructions. Validate paths through the project resolver. No raw shell, unrestricted filesystem calls or script evaluation in operation payloads. Keep originals immutable unless separately authorized.
- Verify exact schema version, type, ID, generation when applicable, base revision, finite numbers, dimensions, units, rates, graph cycles, clip bounds, group locks, provider capabilities and budgets. Reject unknown fields. Pin a plan to its normalized edits, project, user, base, asset versions, destination and expiry. Revalidate before commit.
- Key idempotency by caller, project and request ID. Resolve an identical retry **before** testing the new head. Reuse with a different body returns `RequestConflict`. Persist mutation receipts with the transaction. If a receipt has expired, reconcile against the journal before permitting a retry. A UI dedupe window alone cannot provide durable exactly-once effects.
- A stale revision rejects the entire write. Return the current revision, changed IDs or a resync token. A failed subcommand reports its index. Other outcomes include `Locked`, `Unsupported`, `BudgetExceeded`, `PermissionDenied`, `MissingSource`, `Cancelled` and `PartialExternalEffect`. Separate completed document edits from outstanding export jobs.
- Begin with 100 rows per query, 64 KiB of textual output and 128 operations per interactive batch. Paginate, project fields and reference large strokes by validated chunk. Never truncate a mutation. Throttle progress. Local audit logs record actor, version, commit, changed IDs, warnings, provider and result without private transcript or file contents.
- Text-only agents receive numeric observations and geometry, before/after diffs, time-indexed descriptions, waveform summaries and QC reports. Vision-capable agents can request a crop, thumbnail strip, depth or ID pass. Sound review uses an explicit short audition or measured signals. The host distinguishes measured correctness from an aesthetic preference.


## 9. Formats, interchange and export qualification

Track support by **read, edit, write, round trip, preview, seek and final render**. For timed media also track container, stream codec, profile, bit depth, sampling, chroma, range, alpha, time base, channel layout, provider, OS and device. Report supported, limited, fallback, unavailable or unverified for each operation. The table is a qualification order.

| Domain | First qualified targets | Next targets and limits |
|---|---|---|
| Project and graphics | Canonical SDN with versioned child schemas and binary chunks, PNG 8/16, JPEG with orientation, SVG safe path subset. | [OpenRaster](https://www.openraster.org/baseline/file-layout-spec.html) for layered exchange, TIFF, EXR, WebP, AVIF, JPEG XL, GIF/APNG, PDF. Publish a PSD/PSB and XCF feature matrix. [Krita’s PSD notes](https://docs.krita.org/en/general_concepts/file_formats/file_psd.html) illustrate the interoperability risk. Preserve a source and report unsupported masks, styles, text and embedded objects. |
| Photo | Known DNG variants and tested ICC profiles. | Camera-specific RAW and XMP support per model and recipe. Validate color and white balance against a controlled chart. |
| 3D | Native scene plus OBJ subset with explicit diagnostics. | [glTF/GLB](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) for delivery of mesh, PBR, skin and animation. [OpenUSD](https://openusd.org/release/intro.html) for layered assemblies, references and variants. Test coordinate conversion, asset paths, material mapping, negative scale, skeleton and key times. |
| Sound and music | PCM16/float WAV, known channel layout, session SDN and the existing MIDI event reader. | BWF/RF64 for long recordings, FLAC, AIFF, Opus, AAC, MP3, Standard MIDI Files and stems. Test sample offsets, encoder delay, padding, loops and channel order. A short-message parser does not establish SMF I/O. |
| Video | Image sequences with exact rational timing, Y4M where qualified and WAV sidecar. | Qualify MP4/H.264/AAC for compatibility and WebM/VP9/Opus or AV1 for web delivery. Add MOV, HEVC, ProRes, DNxHR and other profiles where providers, distribution review and conformance permit. Require actual decode, random seek, encode, mux and independent playback before enabling an end-to-end preset. |
| Editorial exchange | [OpenTimelineIO](https://opentimelineio.readthedocs.io/en/latest/index.html) cut list plus external source references, SRT and WebVTT. | Add AAF, EDL and FCP XML adapters by tested feature. The [OTIO feature matrix](https://opentimelineio.readthedocs.io/en/latest/tutorials/feature-matrix.html) shows differences among adapters. Test handles, speed changes, tracks, metadata, fonts and captions. Preserve nonrepresentable parts in native documents. |

Before conversion, show the fate of every affected feature as **editable, preserved opaque, baked, omitted or refused**. Loss requires a visible report and explicit choice. Never flatten the only editable original. Verify a new file independently before publishing it. A successful writer exit code is only one piece of evidence.

## 10. Implementation sequence

These are proposed delivery milestones, independent of compiler P3/P4 phases. The identifiers below are local planning labels. Allocate permanent requirement and feature IDs through the existing trackers in the owning repository. Reuse existing issues when their scope matches.

| Milestone | Work and dependency | Exit evidence |
|---|---|---|
| **M0 · Bind the host** | Freeze the reviewed SDK and IDE pair in a reproducible build. Audit installed imports. Add `media` profile, project session, one canvas, layer tree, inspector and headless command adapter. Build on WP-01 and IDE infrastructure. | Launch a clean installation. Show the same revision in native, TUI and headless queries. Existing profiles, Draw/SDD and Game Studio still work. Disabled optional features show reasons. |
| **M1 · Ship a real image loop** | After M0, close WP-18 drawing gaps, establish typed pixels, copy-on-write tiles, a GUI gesture, mask/opacity, undo/redo, atomic SDN/chunk persistence and PNG export. | Test A01–A04 below. Open the output in an independent decoder. One mixed GUI/text session reaches identical edited pixels. |
| **M2 · Develop four independent areas** | After M0, work on WP-19 RAW and vector paths, WP-21 scene/mesh, WP-22/23 stereo and DAW, and WP-24 sequence/transport. Share time, assets, selection and history from M0. Integrate the image owner as M1 lands. | The four distinct fixtures for photo/vector, mesh, audio and video pass separately. Show proof of each mounted workspace and its scoped command set. |
| **M3 · Finish one mixed project** | Join M1 and M2 with reusable compositions, animation keys, render layers, title, audio, clip links, captions, scopes and queued delivery. | Complete Beacon from an empty project and replay its agent edit. Inspect every output frame number, audio length and revision. Verify proxy replacement and a late change to the painted texture. |
| **M4 · Qualify professional workflows** | Add deeper tools from section 4 in independently shippable feature sets. Extend interoperable file profiles, real-time device tests, color management, recovery and project portability. | Publish per-host and per-format qualification results with sample projects, refusal cases, timing distributions and known limitations. Only promote qualified features. |
| **M5 · Specialist providers** | Add the specialist packages selected by actual projects. Reuse the host, job service, permissions, validation and SPM packaging. | Every package has a compatibility range, failure isolation, evidence and an uninstall or missing-provider test. |

### First changes in reviewable order

1. **SDK regression tests.** Extend [the raster SSpec][blendtest] with a blank document, active layer, actual input, changed pixel, inverse patch and flattened output. Verify the constructor and both tier imports. Keep an initially failing reproducer for the current no-op path.
2. **SDK raster owner.** Define tagged pixel conversion, clipped coverage and the document-to-tile adapter. Add ordered layer flattening with visibility, opacity, mask and explicit unsupported modes. Make the other tier forward to this owner. Compare a scalar reference and fast path.
3. **Product host.** Wire the declared media profile, mount the first canvas and inspector in a real window, route a pressure sample series to one transaction, and supply the same query and edit through local stdio. Tighten ordinary error classification in the SDK dispatch path.
4. **Durability.** Add transaction payloads, save/reopen, interrupted-save recovery, export to new destination and independent verification. Bound history bytes and expire unused tile generations.
5. **Installed acceptance.** Build from pinned SPM dependencies outside the source tree. Exercise launch, edit, failure, undo, export, clean close and restart. Record the minimum SDK version. Then specialize the remaining workspaces without forking the host.

## 11. Acceptance tests and production gates

### SSpec scenarios and independent checks

| ID | Procedure | Pass condition |
|---|---|---|
| A01 Paint | Start a 64 × 64 transparent document, add a second layer. Place an opaque red hard dot at the center of pixel (16,16). Drag a pressure stroke across a tile boundary in a larger fixture. Cancel a second stroke. | Center equals straight RGBA8 `[255,0,0,255]`. The background and a distant sample are unchanged. Exactly one committed edit per finished gesture. No residual pixels from cancellation. |
| A02 Blend | Composite straight red alpha 128 over opaque blue in the legacy 8-bit source-over test space. Hide the top, mask half and toggle a group's opacity. Repeat using a separate linear float oracle. | Legacy result `[128,0,127,255]`, hidden result blue. Verify each channel independently. The linear fixture uses its own transform and tolerance. |
| A03 Persistence | Paint, change mask and opacity, undo, redo, save, kill during each save stage, reopen, export transparent PNG. | Source bytes unchanged. Recover the last complete published revision. Decode PNG outside the writer. No lost or partially published tiles. |
| A04 Access | Do A01 from GUI and by text in independent copies. Modify a second view, issue a stale edit, duplicate a request, try a locked layer three times, then edit an unlocked one. | Same domain output and observed preview. No double edit, partial write or false plugin disable. Invalid IDs and expired previews never commit. |
| A05 Photo/vector | Use an asymmetric 16-bit ramp and marked RAW color chart. Create a vector ring and a caption containing Korean and Latin text. Export, zoom and reopen. | Low bytes retained where lossless. White-balance and exposure match reference. Holes, winding, measured bounds, font fallback and IME commit survive. |
| A06 Mesh | Import OBJ, translate a vertex, add and remove a face, drag an object, undo, reapply, assign UV and material, export and reimport. | Validate bounds, topology, UV seams and material refs. One undo per drag. Invalid references fail without altering the scene. Pose and camera agree at a known frame. |
| A07 Animation | Animate object yaw 0° to 180° over frames 0–144. Sample forward, backwards and by random seeks. Use a held 2D cel, a camera cut and a parented child. | At frame 72 the linear yaw is 90°. Compare transforms and projected points. Holds, camera identity and child world pose match a reference even after a trim. |
| A08 Composite | Use a painted texture on two objects. Rerender, edit one tile and change one material. Introduce a graph cycle and a missing plugin. | Only dependent outputs change. Grade and alpha are applied once. Invalid graph rejected. Missing effect retained, explicit master-export failure. |
| A09 Audio | Inject impulses and a known tone. Trim at sample 12,345. Mix, route, mute, solo, record, apply automation, export stems and stereo mix. Add a tempo change. | Correct channel, timing and gain. At −6.0206 dB amplitude is approximately half. Compare aligned stem sum before master processing. Verify callback overruns, device latency and dropped samples. |
| A10 Video | Split at 144, trim with handles, roll, ripple linked A/V and block a locked track. Seek around variable-rate B-frame cuts. Relink offline media, toggle proxies and conform. | Clip coverage and source times match a separate edit list. At 30000/1001 drop-frame, frame 17982 displays `00:10:00;00`. Master job uses originals. Confirm frame and sample identity. |
| A11 Transcript | Use two occurrences of the same line. Correct one caption, then remove a spoken passage from one occurrence. Add a Korean subtitle. | Caption correction leaves media timing unchanged. The explicit cut affects only authorized linked material and time-mapped captions. Undo restores all affected records. |
| A12 Delivery | Export the 12 s sequence at 24/1 fps and 48 kHz using the reference profile. Reopen files independently and verify beginning, cut, middle and end. | Exactly 288 frames numbered 0–287 and 576,000 sample frames per channel. Last boundary is exclusive. Validate color tags, frame order, audio sync, output revision and content of specific probes. |
| A13 Resilience | Unplug device, lose GPU context, close a tab mid-render, kill a worker, exhaust cache quota, relink to a mismatched source and reopen offline. | Render handles and leases retire correctly. No partial overwrite, hidden fallback or unrelated session loss. Errors identify the failing source, node or job. |
| A14 Packaging | Install a minimal media profile, add and remove a provider, open an old project in a second clean workspace and test a newer schema. | Recover usable built-in content, preserve missing nodes and demonstrate provider/version status. No dependency on a checkout or developer-specific path. |

### Proposed performance thresholds

No figures in this table are measurements. Calibrate on a recorded Linux x86-64 workstation first. Name CPU, memory, GPU/driver, device, storage, display refresh, pen and audio buffer. Repeat separately on Windows, macOS, FreeBSD or SimpleOS for every advertised combination. Distinguish CPU fallback, remote, virtualized and hardware results.

| Test | Initial gate |
|---|---|
| Warm GUI input, 60 Hz display | Brush and gizmo event-to-present p95 ≤33 ms and p99 ≤50 ms on a 4K canvas. Record the input, accepted sample and present clocks. Keyboard and dock feedback p95 ≤50 ms. |
| Large canvas | 48 MP image with 20 partially touched layers. Track dirty tiles, visible and history bytes. No full-image copy on a small dab. Enforce configured cache limits and consistent results under spill. |
| 3D navigation | Named 1 million visible triangle scene with 100 instances, one material set and a 1080p preview. Target p95 frame time ≤16.7 ms on the qualified GPU. Record picking and mesh updates separately. |
| Video | Two 1080p30 streams plus one title and stereo audio for 10 minutes on named providers. Target zero late drops after warm-up. Warm proxy seek p95 ≤100 ms. Measure 4K multiclip separately. No skipped frames on export. |
| A/V sync | Impulse and flash test over one hour. Offline boundaries within one sample of the rational oracle. Presented playback target absolute skew ≤20 ms after output-latency calibration, with no accumulating drift. |
| Audio | 48 kHz, 128-frame period, 16 stereo tracks, four buses and documented built-in effects. Target p99 callback time ≤1.33 ms, zero missed deadlines and no callback allocations in a 30-minute run. Record maximum time and repeat under load. |
| Agent | Query 100 rows in a 10,000-object project p95 ≤100 ms. A local small edit plus independent semantic readback p95 ≤250 ms. Track rendered preview and export latency separately. |
| Reliability | 100 open/edit/cancel/close cycles. Require baseline handles, queues and active leases after quiescence. Flag retained private-memory growth over max(5%, 8 MiB) after warm-up or any sustained growth. Run an overnight mixed workload before release. |

Use at least three repeated runs and at least 1,000 events for reported p99 interaction results. Keep cold open, warm edit, presentation, file completion and independently decoded output separate. Publish the commit pair, compiler phase, SPM lock, hardware, provider versions, fixture IDs, raw counters, failures and known unsupported cases. Use Simple's existing SSpec, Spy and tracking tools. Do not grant a production label from operation counts, screenshots, unit tests or manifest registration alone.

### Implementation brief for the first development session

> In the active Simple SDK and simple-ide repositories, implement M0–M1 with new work branches and pinned SDK dependencies. Reproduce the brush no-op through the registered owner, fix pixel semantics and real undo, mount a native media canvas and expose the same typed edit through local text access. Demonstrate A01–A04 in installed builds, including save/reopen and independently decoded PNG output. Preserve existing IDE profiles, game and Office behavior. Record failing cases and missing-provider reasons in the owning trackers. Keep later media workspaces hidden until their real operations are bound and verified.

### Reference notes

Repository links above point to the reviewed source snapshots. The linked prior planning documents belong to the project owner's saved files. External product links are workflow references. This plan defines proposed Simple interfaces, priorities and quality targets. The companion request fixtures model a deliberately small subset, independent of native rendering and storage.

[sdk]: https://github.com/ormastes/simple/commit/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a
[ide]: https://github.com/ormastes/simple-ide/commit/f5044dee5f30cdcfd4b3dfc8e484567a78261806
[libide]: https://chatgpt.com/library?file_id=libfile_fde3_f-3f99291b2fb481918fda813826e4f59a_d42b59d4f8f08191864ae013c9e4242e&account_id=personal
[libinv]: https://chatgpt.com/library?file_id=libfile_fde3_f-edc6a1b261788191af9d05e0ab62a21d_d42b59d4f8f08191864ae013c9e4242e&account_id=personal
[libgame]: https://chatgpt.com/library?file_id=libfile_fde3_f-3d0916ae52ac81918a73cd03214ac84f_d42b59d4f8f08191864ae013c9e4242e&account_id=personal
[libgui]: https://chatgpt.com/library?file_id=libfile_fde3_f-d053ef18bb9c81918f0b91c71221305a_d42b59d4f8f08191864ae013c9e4242e&account_id=personal
[libmedia]: https://chatgpt.com/library?file_id=libfile_fde3_f-c39a44aeab588191aff388af836a3c5d_d42b59d4f8f08191864ae013c9e4242e&account_id=personal
[libspm]: https://chatgpt.com/library?file_id=libfile_fde3_f-42751e5e7e488191b03be16a67c2a06f_d42b59d4f8f08191864ae013c9e4242e&account_id=personal
[univ]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/doc/03_plan/app/universal_platform/simple_universal_software_infrastructure_plan_2026-12-08.md#L458-L540
[wp]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/doc/03_plan/app/universal_platform/simple_universal_software_infrastructure_plan_2026-12-08.md#L684-L691
[gamemaster]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/doc/03_plan/app/game_platform/game_platform_master_plan.md
[imageplan]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/doc/03_plan/app/game_tools/image_object_design_plan.md
[soundplan]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/doc/03_plan/app/game_tools/sound_music_effects_plan.md
[sceneplan]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/doc/03_plan/app/game_tools/scene_map_generation_plan.md
[merged]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/doc/03_plan/release/1.0.0/merged_session_plan_2026-12-22.md
[ownership]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/doc/03_plan/infra/ecosystem_presentation/repository_ownership.md#L5-L31
[freeze]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/config/check/frozen_migrated_sources.sdn
[dock]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/editor/view/dock_zone.spl
[index]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/editor/extensions/builtin/index.spl
[studio]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/editor/extensions/builtin/game_studio_ext_manifest.spl
[studiodispatch]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/editor/extensions/builtin/game_studio_ext.spl
[dispatch]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/editor/extensions/host.spl#L400-L435
[grammar]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/common/ui/access_cli_grammar.spl#L11-L38
[session]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/common/ui/access_session.spl#L16-L60
[a2ui]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/editor/extensions/a2ui_bridge.spl
[draw]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/editor/extensions/builtin/draw_sdd_ext.spl
[drawing]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/common/drawing/document.spl#L49-L82
[brush]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_sync_mut/drawing/tool_app.spl#L112-L125
[brushnew]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_sync_mut/drawing/tool_app.spl#L74-L81
[drawcreate]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/common/drawing/document.spl#L128-L138
[compositor]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_sync_mut/drawing/compositor.spl
[compositor2]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_async_mut/drawing/compositor.spl
[rastergaps]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/doc/08_tracking/bug/layered_raster_editing_gaps_2026-12-09.md
[blendtest]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/test/01_unit/lib/common/drawing/layered_raster_contract_spec.spl
[photo]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/common/image/photo/adjust.spl
[png16]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/test/01_unit/lib/common/image/png_encode_rgba16_spec.spl
[dng]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/common/image/dng.spl
[rawgap]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/doc/08_tracking/bug/raw_dng_demosaic_missing_2026-12-09.md
[scene]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_sync_mut/editor/scene_authoring.spl
[mesh]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_async_mut/engine/mesh_authoring/mesh_edit.spl
[obj]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_async_mut/engine/mesh_authoring/mesh_obj.spl
[anim]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_async_mut/engine/animation/timeline.spl
[bones]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_async_mut/engine/animation/skeleton.spl
[editorapp]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_async_mut/editor/app.spl#L184-L190
[sound]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/app/sound/main.spl
[midi]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/common/media/midi.spl
[tempo]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/common/media/tempo_map.spl
[daw]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_sync_mut/media/daw_session.spl
[mix]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/test/01_unit/lib/engine/daw_session_mixdown_spec.spl
[bus]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_async_mut/engine/audio/bus.spl#L229-L248
[timeline]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/common/media/timeline.spl#L244-L343
[thist]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/common/media/timeline.spl#L354-L415
[tfile]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_sync_mut/media/video_timeline_file.spl
[time]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/common/media/timecode.spl
[tspec]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/test/01_unit/lib/common/video/timeline_edit_spec.spl
[tgap]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/doc/08_tracking/bug/media_timeline_edit_model_missing_2026-12-09.md
[atlas]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/app/spritesheet/main.spl
[model]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/app/model3d/main.spl
[facade]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/nogc_async_mut/media/mod.spl
[avtest]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/test/01_unit/lib/common/video/timecode_sync_export_spec.spl
[maturity]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/config/release/maturity_claims.sdn#L82-L129
[dawticket]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/doc/08_tracking/bug/daw_tempo_midi_session_owners_missing_2026-12-09.md
[owners]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/config/api/capability_owners.sdn
[manifest]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/editor/extensions/manifest.spl#L108-L120
[history]: https://github.com/ormastes/simple/blob/ae4f3cc3fd12bb59619c8ee4825c3ee69895eb1a/src/lib/common/command/history.spl
[profile]: https://github.com/ormastes/simple-ide/blob/f5044dee5f30cdcfd4b3dfc8e484567a78261806/src/editor/profile_plan.spl#L23-L33
[launch]: https://github.com/ormastes/simple-ide/blob/f5044dee5f30cdcfd4b3dfc8e484567a78261806/src/ide/main.spl#L123-L163
[native]: https://github.com/ormastes/simple-ide/blob/f5044dee5f30cdcfd4b3dfc8e484567a78261806/src/ide/gui_native_host.spl#L252-L272
[calc]: https://github.com/ormastes/simple-ide/blob/f5044dee5f30cdcfd4b3dfc8e484567a78261806/doc/04_architecture/office_cli_tui_ui_access.md
[drawprobe]: https://github.com/ormastes/simple-ide/blob/f5044dee5f30cdcfd4b3dfc8e484567a78261806/src/ide/draw_sdd_sanity.spl
[astra]: https://github.com/ormastes/simple-ide/blob/f5044dee5f30cdcfd4b3dfc8e484567a78261806/doc/03_plan/agent_tasks/astra_compute_media_merged_plan_2026-12-22.md
