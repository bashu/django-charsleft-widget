# Proposal

## Why

The hard browser limit (`maxlength` on the textarea) is the worse default:
the browser silently cuts pasted text at the limit, and it counts UTF-16 code
units, so with emoji it stops input while the counter and Django's
`max_length` still have room. The soft limit added in 4.0.0 fixes both, and
the counter, over-limit indication and server-side validation already handle
text past the limit. Keeping the hard limit as an opt-out flag is not worth
the extra mode: length validation belongs to the form field's `max_length`,
and the widget only shows the count.

## What Changes

- **BREAKING**: `CharsLeftArea` no longer accepts `soft_limit`;
  `CharsLeftArea(soft_limit=True)` raises `TypeError`. The constructor is
  Django's `Textarea(attrs=None)` again.
- **BREAKING**: the textarea is always rendered without the `maxlength`
  attribute. The browser no longer stops input or cuts pasted text at the
  limit; the counter goes negative, the container gets `charsleft-overflow`,
  and the field's `max_length` validation rejects the text on submit. The
  limit is still written to `data-maxlength` and to `widget.maxlength`.
- **BREAKING**: `widget.attrs.maxlength` is no longer in the template
  context; a project template overriding `charsleft_widget/textarea.html`
  must read `widget.maxlength`.
- A limit set only through `attrs={"maxlength": ...}`, without `max_length`
  on the form field, is shown by the counter but enforced by nothing. That is
  a documented non-goal: the widget does not validate.
- README, PyPI README, example and `CHANGES.rst` drop the option and describe
  the new default.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `charsleft-area`: the rendered textarea never carries `maxlength`; the
  soft-limit option requirement is removed; the template context no longer
  mentions a soft-limit mode.

## Impact

- `src/charsleft_widget/widgets.py`: drop `__init__`, always remove
  `maxlength` from the rendered attributes in `get_context`.
- `tests/test_widgets.py`: rendering expectations lose `maxlength` on the
  textarea; soft-limit tests are folded into the default ones.
- `README.rst`, `PYPIREADME.rst`, `example/views.py`, `CHANGES.rst`.
- No change to the template, JavaScript, CSS or translations: they already
  read the limit from `widget.maxlength` / `data-maxlength`.
- Requires a major release; the version is bumped by the owner with
  `versionflow`, not in this change.
