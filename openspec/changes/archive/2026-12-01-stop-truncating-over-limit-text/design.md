# Design

## Context

`charsleft.js` binds to each `.charsleft` container, reads `data-maxlength`
and, on every `input`/`change` event and once right after binding, calls a
helper that both counts the code points and, when the text is too long,
assigns the shortened text back to `field.value`. That assignment is the
bug (see proposal.md - Why). The server-side template already renders
`maxlength - len(value)`, which can be negative.

The textarea also carries Django's `maxlength` attribute. Browsers enforce
it on typing and pasting but count UTF-16 code units, not code points, and
they do not shorten a value that was already over the limit when the page
loaded.

## Goals / Non-Goals

**Goals:**

- The script only reads the field; the count and the container class are its
  only outputs.
- The over-limit state is visible and can be restyled by projects.

**Non-Goals:**

- Server-side rendering of the `charsleft-overflow` class. The template receives
  the count as a pre-formatted string today; reworking the template context
  belongs to the rendering change. Without JavaScript the user still sees
  the negative count.
- Reconciling the browser's UTF-16 `maxlength` with code-point counting.
- Announcing the count to screen readers (separate accessibility change).
- Porting the script to TypeScript (separate change).

## Decisions

- **Count, never truncate.** The helper returns `maxlength - length` without
  clamping and without writing to the field. Alternatives considered:
  truncating only on user input, not on bind (still silently drops pasted
  text that the browser let through, and duplicates what `maxlength`
  already does); blocking input with `beforeinput` (fights the browser and
  input methods). Neither is needed: the browser's `maxlength` prevents
  growing the text, and form validation rejects anything still too long.
- **State as a container class `charsleft-overflow`.** A class on the
  `.charsleft` container, toggled with `classList.toggle(name, over)`, lets
  projects style the whole widget (border, count, message). Prefixed to
  avoid clashing with page-wide classes such as `.over` or `.error`.
  Alternative: a `data-` attribute; a class is simpler to target in CSS and
  matches the existing `.charsleft` naming.
- **Default style.** The stylesheet colours the count with Django admin's
  error red (`#ba2121`) under `.charsleft.charsleft-overflow .count`. Projects
  can override it with a more specific rule.
- **Minified builds via `just minify`.** The `.min.*` files are committed and
  must be rebuilt after editing the sources; the recipe uses the `minify`
  CLI, as in django-clearable-widget, so the step is repeatable.

## Risks / Trade-offs

- [A project relied on truncation to keep values within the limit] ->
  Django's `max_length` validation still rejects over-long values, and the
  browser's `maxlength` still stops typing; the form shows a validation
  error instead of silently cutting text. Noted in `CHANGES.rst`.
- [No automated JS tests] -> Check by hand in the example project with a
  field whose initial value is over the limit, before and after shortening
  it.
