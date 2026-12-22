# SDK Media Audit (2026-12-22)

Audit snapshot of reusable media, drawing, audio, video, 3D, and animation owners already present in `ormastes/simple` on `release/1.0.0`.

- **Donor repository:** `https://github.com/ormastes/simple`
- **Donor branch:** `release/1.0.0`
- **Verified commit:** `10fe0055d07ea8e8c44bdf143e4602249895049d`
- **Companion plan:** [`doc/03_plan/simple_media_editor_research_and_implementation_plan.md`](../03_plan/simple_media_editor_research_and_implementation_plan.md)
- **Workspace designs:** [`doc/05_design/simple_media_workspace_designs.pdf`](../05_design/simple_media_workspace_designs.pdf)
- **Agent contract kit:** [`test/fixtures/agent_contract_kit/README.md`](../../test/fixtures/agent_contract_kit/README.md)

## Ownership Boundary

| Repository | Responsibility |
|---|---|
| `ormastes/simple` | Reusable SDK/runtime contracts and libraries (drawing, image codecs, audio, media timeline, mesh authoring, animation, UI core, SPM). Do **not** duplicate these modules in product repos. |
| `ormastes/simple-ide` | IDE workbench shell and `--profile media` integration host (shared docking, command palette, extension host v2, semantic access). |
| `ormastes/simple-media-editor` | Standalone Simple Media Editor product composition, workspace docs, agent contract fixtures, acceptance specs, and standalone SPM packaging. |

## Existing Reusable SDK Code (`ormastes/simple@10fe0055d07ea8e8c44bdf143e4602249895049d`)

### Raster, Drawing, and Photography
- `src/lib/common/drawing/document.spl`
- `src/lib/common/drawing/selection.spl`
- `src/lib/common/drawing/vector.spl`
- `src/lib/common/drawing/vector_shapes.spl`
- `src/lib/nogc_async_mut/drawing/brush.spl`
- `src/lib/nogc_async_mut/drawing/compositor.spl`
- `src/lib/nogc_async_mut/drawing/rasterizer.spl`
- `src/lib/nogc_async_mut/drawing/tool_app.spl`
- `src/lib/nogc_async_mut/compositor/` (`damage.spl`, `frame.spl`, `gpu_command.spl`, `gpu_surface.spl`, `layer.spl`, `rasterizer.spl`, `stacking.spl`, `tile.spl`)
- `src/lib/common/image/` (`png_decode.spl`, `png_encode.spl`, `png_filters.spl`, `jpeg_decode.spl`, `jpeg_encode.spl`, `jpeg_sanitize.spl`, `jpegls.spl`, `dng.spl`, `bmp.spl`, `gif_decode.spl`, `webp_decode.spl`, `webp_vp8_decode.spl`, `jxl_decode.spl`, `jxl_execution_router.spl`, `tiff_ifd.spl`, `qoi.spl`, `pnm.spl`, `ppm_decode.spl`, `photo/adjust.spl`)

### Audio and Music
- `src/lib/common/audio/` (`wav_decode.spl`, `wav_encode.spl`, `flac.spl`, `flac_bits.spl`, `aiff.spl`, `rf64.spl`, `aac_lc_channel_header.spl`, `aac_lc_config.spl`)
- `src/lib/common/engine/audio/` (`simple_audio_contract.spl`, `simple_audio_device.spl`, `simple_audio_environment.spl`, `simple_audio_period_ring.spl`, `simple_audio_q15.spl`, `sound_contract.spl`, `sound_synth.spl`)
- `src/lib/nogc_async_mut/engine/audio/` (`audio_group.spl`, `audio_manager.spl`, `bus.spl`, `doppler.spl`, `effects.spl`, `hrtf.spl`, `listener_system.spl`, `mixer_snapshot.spl`, `occlusion.spl`, `sound_engine.spl`, `types.spl`)
- `src/lib/common/media/` (`midi.spl`, `tempo_map.spl`, `dsp.spl`)
- `src/lib/nogc_async_mut/editor/panels/audio_mixer.spl`
- `src/app/sound/main.spl`

### Video and Timeline
- `src/lib/common/media/` (`core.spl`, `container.spl`, `pixel.spl`, `timecode.spl`, `timeline.spl`, `mov_video.spl`, `dash_fmp4.spl`, `dash_vod.spl`, `hls_rendition.spl`, `hls_uri.spl`, `hls_vod.spl`, `bench.spl`)
- `src/lib/nogc_async_mut/media/mod.spl`

### 3D, Animation, and Asset CLIs
- `src/lib/nogc_async_mut/engine/mesh_authoring/mesh_edit.spl`
- `src/lib/nogc_async_mut/engine/mesh_authoring/mesh_obj.spl`
- `src/lib/nogc_async_mut/engine/animation/` (`blender.spl`, `clip.spl`, `ik_solver.spl`, `skeleton.spl`, `skinning.spl`, `timeline.spl`)
- `src/lib/nogc_async_mut/engine/render/` (`gpu_mesh3d.spl`, `sprite_animation.spl`)
- `src/app/model3d/main.spl`
- `src/app/spritesheet/main.spl`

## Existing Plans in `ormastes/simple`

- `doc/03_plan/app/universal_platform/simple_universal_software_infrastructure_plan_2026-12-08.md` (WP-18..WP-24: raster/vector, photography, game studio, 3D, sound, music, video)
- `doc/03_plan/app/game_platform/game_platform_master_plan.md`
- `doc/03_plan/agent_tasks/media_compression_stack.md`
- `doc/03_plan/agent_tasks/sound_engine.md`
- `doc/03_plan/agent_tasks/studio_web_gui_media_assets_carbon.md`

## First Integration Targets (M0–M1)

1. Close the SDK brush no-op and `new` vs `create` mismatch in `DrawingToolApp` (`ormastes/simple`).
2. Unify duplicate compositor copies and add tagged pixel/color space conversion + ordered layer flattening (`ormastes/simple`).
3. Extend `ormastes/simple-ide` with `--profile media` while keeping standalone SPM launch through `ormastes/simple-media-editor`.
4. Implement typed `media.plan` / `media.preview` / `media.apply` / `media.history` transactions matching `test/fixtures/agent_contract_kit/`.
5. Prove acceptance gates A01–A04 end-to-end with independent pixel/PNG readback before widening to M2–M5.
