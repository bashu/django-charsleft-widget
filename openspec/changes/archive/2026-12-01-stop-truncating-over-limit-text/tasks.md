# Tasks

## 1. Tooling

- [x] 1.1 Add a `just minify` recipe that rebuilds `js/charsleft.min.js` and `css/charsleft.min.css` from their sources with the `minify` CLI; verify `just minify` runs and `git diff` on the `.min.*` files shows only formatting-level differences, if any

## 2. Counting without truncation

- [x] 2.1 In `charsleft.js`, make the counting helper return `maxlength` minus the code-point length without clamping and without assigning to `field.value`; verify in the example that a field with an over-long initial value keeps all its text after the page loads and shows a negative count
- [x] 2.2 Toggle the `charsleft-overflow` class on the `.charsleft` container on every count update; verify in the browser's inspector that the class appears while the text is over the limit and disappears once it fits
- [x] 2.3 Add a `.charsleft.charsleft-overflow .count` rule (colour `#ba2121`) to `charsleft.css`; verify the count turns red only while over the limit
- [x] 2.4 Run `just minify` and verify the example page, which loads the `.min.*` files, behaves as in 2.1-2.3

## 3. Example and docs

- [x] 3.1 Add a second field to the example form whose initial value is longer than its `max_length`; verify `manage.py check` passes and the page shows it with a negative count
- [x] 3.2 Add a `CHANGES.rst` entry under a new unreleased version: the script no longer cuts text that is over the limit and marks the widget with `charsleft-overflow` instead; verify the file renders (`python -m docutils CHANGES.rst /dev/null` or equivalent) without warnings

## 4. Integration check

- [x] 4.1 Run `just test` and verify the Python test suite still passes unchanged
- [x] 4.2 In the example, check the spec scenarios by hand: emoji counts as one, typing and pasting update the count, adding a widget and calling `window.charsleft(row)` binds it, calling `window.charsleft(document)` twice does not double-count

## Workflow follow-up

- Archive the change once implemented and reviewed, so `openspec/specs/charsleft-area/spec.md` is created.
