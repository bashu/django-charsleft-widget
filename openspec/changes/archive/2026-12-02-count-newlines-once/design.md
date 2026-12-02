# Design

## Context

See proposal.md - Why. Relevant facts:

- HTML forms always submit textarea line breaks as `\r\n`, while the
  textarea's value (what `maxlength` limits and the script counts) uses `\n`.
- Django passes the submitted string through unchanged:
  `Widget.value_from_datadict` returns `data.get(name)`, and
  `CharField.to_python` only strips surrounding whitespace.
- `CharsLeftArea.get_context` computes `chars_left` as
  `maxlength - len(value)`.

## Goals / Non-Goals

**Goals:**
- Text the browser lets the user type up to `maxlength` passes `max_length`.
- Server-rendered and script counts agree for any value, including one with
  `\r\n` loaded from the database.

**Non-Goals:**
- Changing `maxlength`, the soft-limit idea, or the script.
- Normalizing line breaks for other widgets or fields.
- Migrating stored data.

## Decisions

### D1: Normalize in `value_from_datadict`

```python
def value_from_datadict(self, data, files, name):
    value = super().value_from_datadict(data, files, name)
    if isinstance(value, str):
        value = normalize_newlines(value)
    return value
```

`django.utils.text.normalize_newlines` does exactly this conversion (`\r\n`
and `\r` to `\n`), so the widget reuses it instead of its own replacement.

This runs before the field's `to_python` and validators, so `max_length` and
the cleaned value both see `\n`. It is the widget's own hook for turning
submitted data into a value, and it covers forms, model forms and the admin.

Applied whether or not the widget has a `maxlength`: the conversion is the
same either way, and keeping one code path is simpler than branching on an
attribute.

The lone `\r` case is the same conversion the HTML specification applies to
the textarea's value; browsers never submit it, but non-browser clients may.

Alternative: count each `\n` as two in the script. Rejected: the browser's
`maxlength` still counts one, so at the limit the counter would show a
negative number while the browser still accepted input.

### D2: Count normalized line breaks in `get_context`

`chars_left` is computed on the value passed through `normalize_newlines`,
so a value stored with `\r\n` before this change gets the same count on the
server as in the script. The rendered textarea content is not changed: the
browser normalizes it anyway when it parses the textarea.

## Risks / Trade-offs

- [Text saved from now on uses `\n` instead of `\r\n`] -> noted as backwards
  incompatible in `CHANGES.rst`; Django renders both the same way in a
  textarea, and code that splits lines on `\n` keeps working.
- [A record saved with `\r\n` before this change is reported as changed
  (`has_changed()`, admin change history) the first time its form is saved
  again, even without edits] -> one-time and harmless; noted in
  `CHANGES.rst`.

## Migration Plan

None required. Projects that need `\r\n` in stored text can subclass the
widget and override `value_from_datadict`.
