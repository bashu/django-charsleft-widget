# Tasks

## 1. TypeScript setup

- [x] 1.1 Add `tsconfig.json` from design D3; verify `tsc -p . --showConfig` prints the expected options
- [x] 1.2 Add the `build.exclude` entry for `ts/` to `pyproject.toml` (design D1)

## 2. Port the script

- [x] 2.1 Write `static/charsleft_widget/ts/charsleft.ts` with the `Window` declaration (design D2), the typed functions and the three fixes from design D4, keeping the existing comments, plus a header comment saying `charsleft.js` is generated from it; verify `tsc -p . --noEmit` reports no errors
- [x] 2.2 Show that strict checking works: temporarily assign the number to `textContent` again and verify `tsc` reports an error, then restore it
- [x] 2.3 Add a `just tsc` recipe that runs `tsc -p .` and then `just minify` (design D5); verify it regenerates `charsleft.js` and `charsleft.min.js` and `node --check` accepts both
- [x] 2.4 Review the diff of the generated `charsleft.js` against the previous hand-written version; verify the logic is unchanged (same selectors, events, code-point counting, `charsleft-overflow` toggling, bound-marker, `window.charsleft`)
- [x] 2.5 In the example (`runserver` + headless Chrome check from the previous changes), verify counting, emoji, over-limit marking, `input`/`change` updates, re-binding and widgets added later behave as before

## 3. Integration

- [x] 3.1 Run `just test`, and verify that `uv build` artifacts (wheel and sdist) do not contain `ts/` or `tsconfig.json`
- [x] 3.2 Run `openspec validate port-charsleft-js-to-typescript --strict`; verify it passes

## Workflow follow-up

- Archive the change after implementation and review.
