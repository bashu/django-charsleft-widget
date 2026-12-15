# Design

## Context

See proposal.md - Why. Relevant facts, checked in Django 6.1
(`contrib/admin/static/admin/js/inlines.js`):

- "Add another" clones the `#<prefix>-empty` row with jQuery `clone(true)`:
  DOM attributes are copied, natively added event listeners are not.
- `updateElementIndex` then rewrites only `id`, `name` and `for` of every
  element in the row; `data-*` attributes and `aria-describedby` keep
  `__prefix__`.
- `charsleft.ts` adds `input` and `change` listeners to each textarea when it
  binds a container, marks the container with `data-charsleft-bound`, and
  finds the textarea through `data-charsleft-field`.
- Both events bubble, and every counter update recomputes the count from the
  field's whole value, so the update does not depend on which listener runs
  it or how often.

## Goals / Non-Goals

**Goals:**
- Widgets added after page load, cloned admin inline rows included, count
  without any call from the page.
- No per-widget bound state to keep track of.

**Non-Goals:**
- Fixing the stale references the admin leaves in a clone's
  `aria-describedby`: it keeps pointing at the template's counter (and at
  Django's own help text and error ids). Django does not fix them for its
  own widgets either.
- Automated JS tests; the project has none, and adding a JS test toolchain
  is a separate decision.
- Removing `data-charsleft-field` from the markup: the spec requires it and
  project templates or styles may use it.

## Decisions

### D1: Delegated listeners on the document

Two listeners, `input` and `change`, registered on `document` when the script
loads. For an event whose target is a textarea inside a `.charsleft`
container, they update that container's counter. A widget therefore works
from the moment it is in the page, whoever inserted it, and nothing records
which widgets are bound: there is no binding.

Alternative: bind each textarea and track bound containers (a `WeakSet`,
skipping the `__prefix__` template and binding admin rows on
`formset:added`, the way Django's own admin widgets do) - it works, but
needs bound-state bookkeeping and an admin-specific hook, and still needs a
call from pages with their own formset scripts.

### D2: The counter uses its container's own textarea

`container.querySelector("textarea")` instead of matching
`data-charsleft-field`. The shipped template puts exactly one textarea in the
container; the name cannot be relied on, because the admin renames the
textarea but not the attribute.

### D3: `window.charsleft(scope)` re-syncs counters

It keeps its name and signature and updates the counters of the containers
in `scope` (the scope itself included). The script calls it for `document`
when the DOM is ready, to pick up values the browser restored; pages call it
after setting a value from a script. Calling it again is harmless: it only
recomputes counts.

## Risks / Trade-offs

- [A page that stops `input` or `change` propagation from the textarea
  stops the counter] -> unusual for a plain textarea; such a page can call
  `window.charsleft(row)` itself.
- [The document listeners run for every textarea edit on the page] -> one
  `closest(".charsleft")` lookup per event, which returns at once for other
  textareas.
- [A project template that puts several textareas in one `.charsleft`
  container counts the first one] -> the shipped template has one; edits to
  the other textareas leave the counter alone, since the listener updates it
  only for the textarea it counts.
- [Code reading `data-charsleft-bound` breaks] -> undocumented internal
  attribute; mentioned in `CHANGES.rst`.

## Migration Plan

None: a script fix shipped with the next release. Pages that already call
`window.charsleft(row)` keep working.
