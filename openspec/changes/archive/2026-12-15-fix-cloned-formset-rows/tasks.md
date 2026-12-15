# Tasks

## 1. Script

- [x] 1.1 In `ts/charsleft.ts`, replace per-textarea binding with `input` and `change` listeners on `document` that update the counter of the edited textarea's `.charsleft` container (design D1); verify `grep -E "charsleftBound|boundContainers|formset:added|__prefix__"` finds nothing in `ts/` and `js/`
- [x] 1.2 Make the counter use its container's own textarea instead of matching `data-charsleft-field` (design D2)
- [x] 1.3 Make `window.charsleft(scope)` update the counters in `scope`, and call it for `document` when the DOM is ready (design D3)
- [x] 1.4 Run `just tsc`, keep only the `js/` files in the diff (revert `css/charsleft.min.css` if only its final newline changed); verify `tsc` reports no errors

## 2. Docs

- [x] 2.1 Rewrite the fix entry in the `Unreleased` section of `CHANGES.rst` for the delegated listeners, mentioning that `data-charsleft-bound` is no longer set; verify with docutils
- [x] 2.2 Say in `README.rst` and `PYPIREADME.rst` that widgets added after load count without extra code and that `window.charsleft(element)` re-syncs counters after a script sets a value; verify with docutils

## 3. Checks

- [x] 3.1 In a throwaway Django admin with a `TabularInline` using the widget (headless Chrome), verify: a row added with "Add another" counts (12 chars with `max_length` 10 shows -2 and `charsleft-overflow`), other rows are unaffected, a second added row works too, no listeners are attached to the textareas, and a value set by a script followed by `window.charsleft(row)` updates the counter
- [x] 3.2 On the example page, verify the field counts, and a row cloned and renamed by hand counts
- [x] 3.3 Run `just check` and `openspec validate fix-cloned-formset-rows --strict`; verify both pass

## Workflow follow-up

- Archive the change after review, syncing the delta into `openspec/specs/charsleft-area/spec.md`.
