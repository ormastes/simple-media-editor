# Simple Media agent contract fixtures

This is a proposed, local conformance exercise for Simple IDE implementers. It uses a small state-only Python oracle and a JSON Schema. No native Simple integration, file conversion, display, sound processing or generated media is included.

## Run the checks

Use Python 3.10+ with the `jsonschema` package (4.18 or newer). From this directory run the following.

```sh
python3 check_contract.py
python3 check_contract.py --replay
```

The first command checks the saved outputs and refusal cases. The second prints expected responses in JSON Lines format. For a Simple implementation, translate the input rows to typed commands and compare independently read domain results against the fixtures. Map the received opaque plan and commit handles to the fixture labels. The test validator uses Draft 2020-12. Fields and units are intentionally strict.

| File | Role |
|---|---|
| beacon.json | Minimal project state at revision 41. Integer program and source ranges are half-open. This fixture describes a 12-second 24 fps project at 48 kHz. |
| request.schema.json | Strict request shapes for query, plan, preview, apply and undo. Four proposal operations cover constant opacity, linear yaw keys, unit-speed unlinked clip split and absolute music gain in dB. |
| requests.jsonl | Seven requests from initial inspection to independent post-undo query. Each line is an object. Run these in order in a single fresh session. |
| expected.jsonl | One matching reference response per successful request. Preview evaluates model values only. |
| rejections.jsonl | Each row is a case descriptor. Submit only its request to a fresh revision-41 session. Verify the named refusal and zero mutation. Subcommand indices start at zero. |
| check_contract.py | Independent numerical, rollback, retry and stale-plan assertions. A duplicate successful request returns the stored receipt, even after undo. |

## Limits of the example

There is one project and one caller. Test handles are predictable for reproducible fixtures. A product must use scoped expiring handles, durable mutation receipts, authorization, independently observed render/file results and bounded resources. This subset handles one linear rotation channel with a key at frame 0, forward unit-speed clips, one-step requests against the top undo record and single-target edits. Use a new request ID for a new query. A repeated read returns its original snapshot in the oracle. Never use the test oracle as a production server.

For the visual and audio effects, the separate installed SSpec must check pixels, transformed points, decoded frame and sample boundaries, and a measured gain change. State-only success leaves these checks open.

