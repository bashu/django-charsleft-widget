# Proposal

## Why

Nothing ties the counter to its textarea: a screen reader user focusing the
field is not told that it has a limit or how much room is left. The counter
text is also wrong in the shipped Russian translation, "Осталось 1 знаков" /
"Осталось 3 знаков": the noun does not agree with the number, and since the
script only replaces the number while typing, it could not follow it even
with a plural-aware message.

## What Changes

- When the textarea has an `id`, the counter gets the id `<textarea id>_charsleft`
  and the textarea's `aria-describedby` references it, so screen readers read
  the counter when the field gets focus. Ids Django already puts in
  `aria-describedby` (help text, errors) are kept, the counter's id is added
  after them.
- The Russian translation of the counter text becomes
  `Осталось символов: N`, whose wording does not depend on the number. The
  English message and its id stay as they are; each translation picks such
  wording on its own.
- No live announcements while typing (`aria-live`): the count is read when
  the field gets focus. Announcing near the limit can be added later.
- `charsleft.js` and `charsleft.css` do not change: the script still updates
  the `current` element.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `charsleft-area`: the rendered markup changes (counter id, the textarea's
  `aria-describedby`) and the template context gains
  the counter's id; a new requirement covers linking the counter to the
  textarea for assistive technology.

## Impact

- Code: `src/charsleft_widget/widgets.py`,
  `src/charsleft_widget/templates/charsleft_widget/textarea.html`.
- Translations: `src/charsleft_widget/locale/ru/LC_MESSAGES/django.po` (new
  translation, same message id).
- Docs: `CHANGES.rst` (Unreleased, to ship as 3.0.0), including the updated
  template-override snippet. No new backwards-incompatible changes.
- Tests: `tests/test_widgets.py` expected markup, plus the counter link with
  and without an id and alongside help text.
- No new dependencies.
