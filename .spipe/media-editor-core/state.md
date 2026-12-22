# Feature: media-editor-core

## Raw Request
with spipe skill impl fully media editor and related simple lib updates. make production level. fable to plan.

## Refined Goal
A person or a script can create a project, paint, animate, cut, mix, model, undo, save safely and export.

## Acceptance Criteria
- AC-1: stroke, cancel and undo on real pixels. PASS `editor_app_spec`
- AC-2: masks, opacity and visibility reach the export. PASS `deliver_spec`
- AC-3: save survives a crash at each stage. PASS `save_recover_spec`
- AC-4: agent contract kit, 7 requests and 15 refusals. PASS `contract_kit_spec`
- AC-5: each defect has a spec that was red first. PASS `session_isolation_spec`, `contract_kit_spec` (compiled)
- AC-6: one real operation per later area; unbound workspaces say so. PASS except Library and Composite, reported as disabled
- AC-7: knowledge update: README, protocol page, plan, gate ledger. PASS

## Phase
ship: PR open, waits for the SDK PR

## Log
- found by looking at the captured window: a planned layer was added twice in compiled code. `list.push(x)` as an expression changes the list there. Fixed here and in the SDK.
- found by a real export: `Result ?? default` returns a pointer in compiled code. Worked around; filed in the SDK.
- rule since then: run each spec interpreted and compiled.
- native build with rc.82: links in about 10 minutes, runs, and computes wrong fractions. `self_check.spl` refuses it.
- evidence: 12 rounds of `kill -9` during saves, no acknowledged edit lost.
- blocked: no display, no spl_winit library, native arithmetic (fixed in the compiler source after rc.82, not released).
- next branch `work/media-editor-transcript`: captions, passage cut, roll, held keys, folder sync. PASS `transcript_spec`, `save_recover_spec`
- SDK PR for `simple run`: https://github.com/ormastes/simple/pull/19710
- SDK PR: https://github.com/ormastes/simple/pull/19703
