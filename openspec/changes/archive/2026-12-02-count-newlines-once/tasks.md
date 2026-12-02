# Tasks

## 1. Widget

- [x] 1.1 Add `value_from_datadict` to `CharsLeftArea` converting `\r\n` and `\r` to `\n` for string values (design D1)
- [x] 1.2 Compute `chars_left` in `get_context` on the value with normalized line breaks (design D2)

## 2. Tests

- [x] 2.1 Test that a form with `max_length` 5 accepts `ab\r\ncd` and cleans it to `ab\ncd`
- [x] 2.2 Test that `ab\r\ncde` with `max_length` 5 fails, reporting 6 characters
- [x] 2.3 Test that rendering `ab\r\ncd` with `maxlength` 10 shows 5 characters left
- [x] 2.4 Run `just test` and `just typecheck`; verify they pass

## 3. Docs and checks

- [x] 3.1 Add a fix entry and a backwards-incompatible note (`\n` line breaks, one-time `has_changed()`) to a new `Unreleased` section in `CHANGES.rst`; verify it with docutils
- [x] 3.2 Repeat the headless Chrome check from the proposal with a throwaway server outside the repository that renders and validates a form using `CharsLeftArea`; verify a line break at the limit now passes
- [x] 3.3 Run `openspec validate count-newlines-once --strict`; verify it passes
