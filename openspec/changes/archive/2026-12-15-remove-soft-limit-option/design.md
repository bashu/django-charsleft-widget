# Design

## Context

See proposal.md - Why. Current state:

- `CharField.widget_attrs` puts `maxlength` into the widget's attributes from
  `max_length`. `CharsLeftArea.get_context` reads it from the built
  attributes, stores it as `widget.maxlength`, and with `soft_limit` deletes
  it from this render's attributes only (`self.attrs` stays intact).
- The shipped template already reads `data-maxlength` from
  `widget.maxlength`; the script reads only `data-maxlength`; the CSS and the
  translations do not depend on the attribute. Only `widgets.py` decides
  whether the textarea gets `maxlength`.

## Goals / Non-Goals

**Goals:**
- One mode: the soft-limit behaviour, with no constructor argument.

**Non-Goals:**
- Length validation in the widget. Django widgets cannot raise
  `ValidationError`; the form field's `max_length` does it. A limit given
  only through `attrs`, without `max_length`, stays unenforced.
- A deprecation period for `soft_limit` (accepting and ignoring it with a
  warning).
- Any change to the template, script, CSS or translations.

## Decisions

### D1: Remove `__init__` instead of keeping a no-op argument

`CharsLeftArea` falls back to `Textarea.__init__(attrs=None)`.
`CharsLeftArea(soft_limit=True)` raises `TypeError`, so an outdated call is
reported at startup instead of being silently accepted.

Alternative: keep `soft_limit` and emit `DeprecationWarning` - a
compatibility layer for an option whose only effect is now the default; the
owner asked for removal, and the release is major anyway.

### D2: Always drop `maxlength` from this render's attributes

`get_context` pops `maxlength` from `widget["attrs"]` (the per-render dict
built by `build_attrs`), converts it to `int` and stores it as
`widget["maxlength"]`. `chars_left`, `counter_id` and `aria-describedby` are
computed from it as today. `self.attrs` and the field-provided attributes are
not mutated, so the widget instance can be rendered repeatedly and shared by
deep-copied form fields.

Alternative: strip it in `build_attrs` or in `widget_attrs` - either changes
`self.attrs` or depends on the field, and `get_context` already owns the
limit.

## Risks / Trade-offs

- [Projects relying on the browser to stop input at the limit] -> the counter
  turns red past the limit and `max_length` rejects the text on submit;
  `CHANGES.rst` marks the change as backwards incompatible.
- [A limit set only through `attrs` was enforced by the browser and now is
  not enforced at all] -> README and `CHANGES.rst` say the limit must come
  from the form field's `max_length`.
- [Project template overrides that read `widget.attrs.maxlength` (as the
  template quoted in the 3.0.0 changelog did) render an empty
  `data-maxlength`; the script then skips the container and the counter stops
  updating] -> `CHANGES.rst` tells them to read `widget.maxlength`.

## Migration Plan

Projects drop `soft_limit=True` from their widget calls and update template
overrides to `widget.maxlength`. Released as a major version; the owner bumps
it with `versionflow`. Rollback is pinning the previous major version.
