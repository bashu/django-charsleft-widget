# Design

## Context

See proposal.md - Why. After `fix-widget-rendering-and-media`, `CharsLeftArea`
renders `charsleft_widget/textarea.html` through `get_context()`, which adds
`widget.chars_left`. The textarea itself is rendered by Django's
`django/forms/widgets/textarea.html` from `widget.attrs`.

Django (5.0+) puts `aria-describedby` into the attrs a bound field passes to
its widget: `<auto_id>_helptext` when the field has help text and
`<auto_id>_error` when it has errors, unless the widget's own `attrs` already
set `aria-describedby`. The widget receives these in `get_context(attrs=...)`.

## Goals / Non-Goals

**Goals:**
- The counter is read with the field by screen readers.
- A Russian counter text that agrees with any number, with the script still
  replacing only the number.

**Non-Goals:**
- Live announcements (`aria-live`) while typing or near the limit.
- Changes to `charsleft.js` / `charsleft.css`.
- Server-side plural forms or plural-aware JavaScript.

## Decisions

### D1: Counter id derived from the textarea id

`get_context()` sets `widget.counter_id = f"{id}_charsleft"` when the final
attrs have an `id` and there is a `maxlength`, else `None`, and appends it to
`widget.attrs["aria-describedby"]` (space-separated, after existing ids, so
Django's help text and error ids keep their order and come first). The
template renders `id="{{ widget.counter_id }}"` on the `count` element when
set.

- The `_charsleft` suffix follows Django's `_helptext` / `_error` pattern and
  keeps the id unique per field, including formset prefixes, because the
  textarea id already is.
- Without an id (form with `auto_id=False`, or a bare widget) nothing is
  rendered: an id made up from `name` could collide between forms on one
  page, and a broken reference is worse than none.
- Alternative: `aria-labelledby` or putting the counter inside the `label` -
  replaces or changes the field's name; the limit is a description, not a
  name.
- Alternative: `aria-describedby` on the container - not read when the
  textarea gets focus.

### D2: Neutral wording in the translation, not in the message

The English message and its id stay
`<span class="current">%(current)s</span> characters remaining`. The Russian
translation moves the number to the end and uses wording that does not
depend on it: `Осталось символов: <span class="current">%(current)s</span>`.
A translation may reorder the text around the `current` element freely, so
each language can choose such wording without changing the message.

- Alternative: change the English message to a neutral
  `Characters left: N` - changes the default text for everyone (a markup
  break) to fix one translation; rejected. English still reads
  "1 characters remaining" for a count of one, as before; projects that want
  other wording can override `charsleft_widget/textarea.html`.
- Alternative: `blocktranslate count` - picks the plural form on the server,
  but the script updates only the number, so the noun would go stale while
  typing.
- Alternative: plural forms in `data-` attributes chosen with
  `Intl.PluralRules` in the script - correct wording, but a second
  translation path and more script; rejected for now.

## Risks / Trade-offs

- [Projects overriding the template] -> the template-override snippet in
  CHANGES.rst for 3.0.0 is updated to the new template.
- [Negative counts are read as "minus 17 characters remaining"] -> understandable;
  revisit with live announcements.
- [A widget-level `aria-describedby` in `attrs` stops Django adding its help
  text id] -> Django's own behaviour; the counter id is still appended to
  whatever the attrs hold.

## Migration Plan

Ships in 3.0.0 together with the template-context change. No data or
settings migration.
