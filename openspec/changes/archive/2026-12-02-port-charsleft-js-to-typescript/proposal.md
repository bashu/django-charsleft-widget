# Proposal

## Why

`charsleft.js` is a small, self-contained script, and django-clearable-widget
has already moved its script to TypeScript the same way. Writing it in
TypeScript lets the compiler catch mistakes the plain script hides today: a
strict-mode spike on the current code flags a number assigned to
`textContent`, `matches()` called on a `ParentNode` that may be a `Document`,
and `parseInt()` fed a possibly missing `data-maxlength` attribute.

## What Changes

- Move the script source to
  `src/charsleft_widget/static/charsleft_widget/ts/charsleft.ts`, written in
  strict TypeScript, next to the compiled output, and exclude the `ts/`
  directory from the wheel and sdist so it is never shipped.
- Add a `tsconfig.json` that compiles it to
  `src/charsleft_widget/static/charsleft_widget/js/charsleft.js` as a classic
  browser script (no modules), as today.
- Add a `just tsc` recipe that compiles with `tsc` and then runs `just minify`.
- The compiled `charsleft.js` and `charsleft.min.js` stay committed; the
  package, its markup, its JavaScript behaviour and its public API
  (`window.charsleft(scope)`) do not change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is a tooling and source-language change with no change to the
widget's observable behaviour, so the change sets `skip_specs: true`.

## Impact

- New files: `static/charsleft_widget/ts/charsleft.ts`, `tsconfig.json`.
- Changed: `justfile`; `pyproject.toml` (build exclusion for `ts/`);
  `charsleft.js` and `charsleft.min.js` become build outputs (regenerated,
  behaviour unchanged).
- Tooling: `tsc` (TypeScript 6, installed via MacPorts here) is needed only to
  rebuild the script, not to install, use or test the package. No npm,
  `package.json` or `node_modules`.
- CI and Python tests are unaffected; the built wheel and sdist contain the
  same files as before.
