# Proposal

## Why

The widget keeps the textarea's `maxlength` attribute, so the browser enforces
the limit while the user types. That has two drawbacks some projects do not
want:

- The browser silently cuts pasted text at the limit; the user may not notice
  the end of a pasted paragraph is gone.
- The browser counts `maxlength` in UTF-16 code units, so an emoji takes two,
  while the counter and Django's `max_length` count it as one. With emoji the
  browser stops accepting input although the counter still shows characters
  left and the server would accept the text.

The widget already supports text over the limit: the counter goes negative,
the container gets `charsleft-overflow`, and the script never shortens the
value. Only the hard browser limit is in the way.

## What Changes

- `CharsLeftArea` takes a new keyword-only argument `soft_limit` (default
  `False`). With `soft_limit=True` the textarea is rendered without the
  `maxlength` attribute; the counter still counts against the limit (kept in
  `data-maxlength`), goes negative when the text is too long, and the form
  field's `max_length` validation rejects the text on submit.
- The template context gets `widget.maxlength`: the limit as an integer, or
  `None`, in both modes. The shipped template reads `data-maxlength` from it
  instead of `widget.attrs.maxlength`, which is gone in soft mode.
- Without `soft_limit` nothing changes: same markup, same behaviour.
- The README documents the option; the example's field uses the soft limit
  and starts over the limit.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `charsleft-area`: adds the soft-limit option, and adds `widget.maxlength`
  to the template context.

## Impact

- `src/charsleft_widget/widgets.py`: `__init__` and `get_context`.
- `src/charsleft_widget/templates/charsleft_widget/textarea.html`:
  `data-maxlength` from `widget.maxlength`.
- `tests/test_widgets.py`: soft-limit rendering tests; the template-override
  test also checks `widget.maxlength`.
- `README.rst`, `PYPIREADME.rst`, `CHANGES.rst`, `example/views.py`.
- No JavaScript or CSS change: the script reads `data-maxlength` and already
  handles negative counts.
- Not backwards incompatible: the option is off by default, and a project
  template override that reads `widget.attrs.maxlength` keeps working unless
  it turns the option on.
