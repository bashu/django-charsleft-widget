# Proposal

## Why

When a `CharsLeftArea` is rendered with a value longer than its `maxlength`
(for example, an edit form after the field's `max_length` was lowered), the
script cuts the value down to `maxlength` as soon as it binds to the field,
before the user has touched it. Saving the form then silently stores the
truncated text: the user loses data without any warning. The server already
shows a negative count for such a value, and the script overwrites it with
`0`.

## What Changes

- The script no longer changes the field's value. It only counts: the
  remaining number becomes negative when the text is longer than
  `maxlength`, matching what the server renders.
- While the text is over the limit, the script marks the widget container
  with the `charsleft-overflow` class, and the widget's stylesheet highlights
  the count, so the user sees the problem instead of losing text. Rejecting
  an over-long value stays the job of the form's validation (`max_length`).
- Typing past the limit is still prevented by the browser through the
  textarea's `maxlength` attribute, which Django sets from the field's
  `max_length`; this change does not add or remove that.
- Add a `just minify` recipe that rebuilds `charsleft.min.js` and
  `charsleft.min.css` with the `minify` CLI, and rebuild both files.
- The public API (`window.charsleft(scope)`) and the rendered markup stay the
  same.

## Capabilities

### New Capabilities

- `charsleft-area`: the `CharsLeftArea` form widget - its character counter
  and how the counter behaves in the browser. This change introduces the
  client-side counting requirements; rendering and static assets are added
  to this capability by later changes.

### Modified Capabilities

None (no existing specs).

## Impact

- Code: `src/charsleft_widget/static/charsleft_widget/js/charsleft.js`,
  `src/charsleft_widget/static/charsleft_widget/css/charsleft.css` and their
  `.min.*` builds.
- Tooling: `justfile` (`minify` recipe); the `minify` CLI is needed only to
  rebuild assets, not to use or test the package.
- Example: an extra field with an over-long initial value to check the
  behaviour by hand.
- Docs: `CHANGES.rst`.
- Tests: Python tests are unaffected (server-side rendering does not
  change); the script has no automated tests, so the behaviour is checked by
  hand in the example project.
- No new dependencies; no breaking changes.
