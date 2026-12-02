# Design

## Context

See proposal.md - Why. Current state:

- `src/charsleft_widget/static/charsleft_widget/js/charsleft.js` is a
  hand-written classic script (an IIFE, no modules) loaded through the
  widget's `Media`.
- `just minify` builds `charsleft.min.js` and `charsleft.min.css` with the
  `minify` CLI; both outputs are committed.
- `tsc` 6.0.2 is available from MacPorts, with the DOM type definitions. No
  npm project exists, and none is wanted.
- django-clearable-widget did the same port (archived change
  `port-clearable-js-to-typescript`); its layout, `tsconfig.json`, build
  exclusion and recipe were verified there and are reused here unchanged in
  shape.

## Goals / Non-Goals

**Goals:**
- `static/charsleft_widget/ts/charsleft.ts` is the single source of the
  script; `charsleft.js` is generated from it.
- Strict type checking, so `null` and element-type mistakes are compile
  errors.
- Generated code stays readable and behaves like the current script.

**Non-Goals:**
- Bundling, ES modules or an npm/`package.json` setup.
- Changing behaviour, markup or `window.charsleft`.
- Reworking how the script finds the textarea (by `data-charsleft-field`
  name) - kept as is.
- JavaScript tests; running `tsc` in CI (outputs are committed, as with
  minification).

## Decisions

### D1: Source in `static/charsleft_widget/ts/`, excluded from the build

As in clearable: the source sits next to the `js/` and `css/` it belongs with,
and `pyproject.toml` excludes the directory for all targets, since hatchling
would otherwise ship it in both the wheel and the sdist:

```toml
build.exclude = [ "src/charsleft_widget/static/charsleft_widget/ts" ]
```

### D2: Classic script, not a module

No `import`/`export`, so `tsc` emits a plain script that a `<script>` tag
loads as today. The global is declared by extending `Window`:

```ts
interface Window {
    charsleft: (scope: ParentNode) => void;
}
```

`tsc` adds `"use strict"` at the top of the output, so the hand-written one
inside the IIFE is dropped.

### D3: `tsconfig.json`

Clearable's file with the paths changed:

```json
{
  "compilerOptions": {
    "strict": true,
    "target": "es2020",
    "lib": ["es2020", "dom"],
    "types": [],
    "rootDir": "src/charsleft_widget/static/charsleft_widget/ts",
    "outDir": "src/charsleft_widget/static/charsleft_widget/js"
  },
  "include": ["src/charsleft_widget/static/charsleft_widget/ts/*.ts"]
}
```

### D4: Typing the existing code

The port keeps the structure (`countCharsLeft`, `updateCount`,
`addCharsleftHandlers`, `ready`) and its comments, and adds types. A spike
with strict mode on the current code, after typing parameters and
`querySelectorAll<HTMLElement>` / `querySelector<HTMLTextAreaElement>`, leaves
three errors, fixed as follows:

- `current.textContent = charsLeft` assigns a number -> `` `${charsLeft}` ``
  (same text the browser produced by conversion).
- `scope.matches(...)` on `ParentNode`, which has no `matches` (a `Document`
  passed by the page-load call) -> `scope instanceof HTMLElement &&
  scope.matches(".charsleft")`; the current `scope.matches &&` test does the
  same at runtime, and `HTMLElement` (not `Element`) lets the scope join the
  `HTMLElement[]` list of containers.
- `parseInt(container.getAttribute("data-maxlength"), 10)` with a possibly
  `null` attribute -> read `container.dataset.maxlength` and skip the
  container when it is missing or not a number. The field name is read the
  same way, from `container.dataset.charsleftField`. The server always renders
  the attribute, so this only changes markup the widget never produces
  (today it would show `NaN`).

### D5: Build recipe

`just tsc` runs `tsc -p .` and then `just minify`. `tsc` exits non-zero on
type errors, so a broken source never reaches the minified file.

## Risks / Trade-offs

- [Generated `charsleft.js` differs in formatting from the hand-written
  one] -> review the diff once for behavioural equivalence, and run the
  browser check from the previous changes on the example page.
- [Someone edits `charsleft.js` by hand and the next build overwrites it] ->
  a header comment in `charsleft.ts` (kept by `tsc`) says the JS is
  generated.
- [`tsc` is a MacPorts install, not pinned] -> outputs are committed; the
  recipe comment names the tool.

## Migration Plan

None for users: the shipped files and behaviour are unchanged.
