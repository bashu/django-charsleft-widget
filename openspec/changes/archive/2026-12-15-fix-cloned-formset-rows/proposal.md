# Proposal

## Why

In a Django admin inline, a row added with "Add another" is a clone of the
hidden `empty-form` template, renamed from `__prefix__` to its index. The
counter in such a row never updates: reproduced in the Django 6.1 admin with a
`TabularInline`, where the new row's counter stays at 10 after 12 characters
are typed, and `window.charsleft(row)` does not revive it. The spec already
promises that widgets added after page load work, so this is a bug in
the most common case of it. Two things break:

- The script marks bound containers with `data-charsleft-bound`, and it binds
  the `empty-form` template on page load; the clone copies the attribute, so
  the new row is skipped as already bound.
- The script finds the textarea by `data-charsleft-field`, which the admin
  does not rename: it still names the `__prefix__` field, so even a fresh bind
  finds nothing.

## What Changes

- The script no longer binds handlers to each textarea. It listens for
  `input` and `change` on the document and updates the counter of the
  `.charsleft` container the edited textarea is in, so widgets added after
  page load, cloned admin inline rows included, count with no call from the
  page. The `data-charsleft-bound` attribute is no longer set.
- The counter uses the textarea inside its container instead of looking it
  up by `data-charsleft-field`. The attribute is still rendered.
- `window.charsleft(scope)` stays and now only brings the counters inside
  `scope` in line with their fields, for values set by a script (which fires
  no `input` event).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `charsleft-area`: "Binding widgets added later" no longer requires
  binding; widgets added later, including cloned admin inline rows, count
  as the user types, and `window.charsleft(scope)` re-syncs counters.

## Impact

- `src/charsleft_widget/static/charsleft_widget/ts/charsleft.ts`, and the
  compiled `js/charsleft.js` and `js/charsleft.min.js`.
- `CHANGES.rst` (fix entry); README describes widgets added after load.
- No Python, template, CSS or translation change; no automated JS tests exist,
  so the fix is checked by hand in a Django admin with an inline.
- Not backwards incompatible: `window.charsleft(scope)` keeps its signature.
  Code that read or set `data-charsleft-bound`, an undocumented internal
  attribute, is affected.
