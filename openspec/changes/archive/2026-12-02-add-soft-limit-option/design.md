# Design

## Context

See proposal.md - Why. Current state:

- `forms.CharField.widget_attrs` adds `maxlength` to the widget's attributes
  from `max_length`; `CharsLeftArea.get_context` reads it from
  `widget["attrs"]` to compute `chars_left` and `counter_id`.
- The template writes `data-maxlength` from `widget.attrs.maxlength`; the
  script reads only `data-maxlength`, never the textarea's attribute.
- The script never shortens the value and already shows negative counts and
  `charsleft-overflow`.

## Goals / Non-Goals

**Goals:**
- Opt-in soft limit, per widget instance, with the default unchanged.
- One template for both modes.

**Non-Goals:**
- Blocking submit in the browser (`setCustomValidity`) or any other script
  change; validation stays on the server.
- A project-wide setting for the mode.
- Changing the default.

## Decisions

### D1: Keyword-only constructor argument

```python
def __init__(self, attrs=None, *, soft_limit=False):
    super().__init__(attrs)
    self.soft_limit = soft_limit
```

Used as `widget=CharsLeftArea(soft_limit=True)`. Keyword-only, so it cannot be
confused with `attrs`. Django deep-copies widgets per form; the copy keeps
plain instance attributes, so the setting survives.

Alternative: a separate `SoftCharsLeftArea` class - another public name for a
single flag.

### D2: Drop the attribute in `get_context`, expose the limit separately

`get_context` reads `maxlength` from the built attributes as today, stores it
as `widget["maxlength"]` (an `int`, or `None`), and, with `soft_limit`,
removes `maxlength` from `widget["attrs"]` so Django's textarea template does
not render it. `chars_left` and `counter_id` are computed from the stored
value, so they behave the same in both modes.

The attribute is removed from the per-render context only: `self.attrs` and
the attributes the form field added stay intact.

### D3: Template reads `widget.maxlength`

`data-maxlength="{{ widget.maxlength|unlocalize }}"` instead of
`widget.attrs.maxlength`, because in soft mode the attribute is gone. In the
default mode both hold the same number, so the rendered markup is unchanged.
A project template that still reads `widget.attrs.maxlength` works in the
default mode; in soft mode it renders an empty `data-maxlength`, and the
script skips that container (TypeScript port: missing or non-numeric limit).
The README mentions `widget.maxlength` for template overrides.

## Risks / Trade-offs

- [With the soft limit the user finds out about too-long text only on
  submit] -> that is the point of the option; the negative counter and
  `charsleft-overflow` show it while typing.
- [Soft limit with `maxlength` set only through `attrs`, without a field
  `max_length`] -> nothing validates the length on the server; the README
  says the soft limit relies on the field's `max_length`.

## Migration Plan

None: the option is off by default.
