# simple-media-editor - guide for coding agents

Simple language project `simple-media-editor` (spm profile: gui-heavy). Manifest: `package.sdn`.

## Commands
- Run:   `simple run src/main.spl`  (or `simple spm start`)
- Test:  `simple test test/`  (one spec: `simple test test/main_spec.spl`)
- Build: `simple native-build --entry src/main.spl --output ./simple-media-editor`
- Lint:  `simple lint src/main.spl`

## Layout
- `src/` code (`src/main.spl` entry), `test/` SSpec specs, `doc/plan.md` project plan.

## Working rules
- Add or update a spec for every behaviour change; run `simple test test/` before finishing.
- Keep `doc/plan.md` current when scope or milestones change.
- Write all code in Simple (`.spl`/`.shs`); keep config in `.sdn`.

## Simple primer
- Files: `.spl` source, `.shs` shell-style scripts, `.sdn` data/config (e.g. `package.sdn`).
- Indentation is syntax (4 spaces); a block opens with `:` (no block braces, no semicolons).
- `val x = 1` is immutable (preferred); `var n = 0` is mutable; local types are optional.
- `fn add(a: i64, b: i64) -> i64:` returns its last expression; `return` also works.
- Strings interpolate: `"hi {who}"`; for literal braces use raw `r"..."` or triple-quoted text.
- Generics use angle brackets: `List<T>`, `Option<T>`, `Result<T, E>` (never `[]` for generics).
- Optional values: `T?` / `Option<T>`; check with `.is_some()` / `.is_none()`, not `== nil`.
- No inheritance: use `struct`/`class` + `trait`/`impl`, composition and mixins.
- Control flow: `if`/`elif`/`else`, `match v:` with `case` arms, `for x in xs:`, `while c:`.
- Imports: `use std.io_runtime.{file_read}`; own code: `use src.main.{greeting}`.
- Tests are SSpec specs (`test/*_spec.spl`): `describe` / `it` / `expect(x).to_equal(y)`.
- Run `simple run src/main.spl`; test `simple test test/`; lint `simple lint <file.spl>`.
- Never skip or weaken a failing test; fix the code or record a bug.

Start here:
- Install: https://github.com/ormastes/simple/blob/release/1.0.0/doc/07_guide/install/simple_1_0_install.md
- Syntax quick reference: https://github.com/ormastes/simple/blob/release/1.0.0/doc/07_guide/quick_reference/syntax_quick_reference.md
- Type system: https://github.com/ormastes/simple/blob/release/1.0.0/doc/07_guide/language/type_system.md
- Testing guide: https://github.com/ormastes/simple/blob/release/1.0.0/doc/07_guide/infra/testing.md
