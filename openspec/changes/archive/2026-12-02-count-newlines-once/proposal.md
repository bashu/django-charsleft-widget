# Proposal

## Why

A browser counts a line break in a textarea as one character, both for the
`maxlength` attribute and in the textarea's value the script counts, but
submits it as `\r\n`, two characters. Django does not normalize line breaks
(`CharField.to_python` only strips surrounding whitespace), so `max_length`
validation counts each line break twice.

Checked in headless Chrome against Django 6.1 with `maxlength="5"` and
`max_length=5`: typing `ab`, Enter, `cd` fills the field to the limit (the
browser refuses another character, the counter would show 0), the browser
posts `ab\r\ncd`, and the form fails with "Ensure this value has at most 5
characters (it has 6)". A text the widget presents as fitting is rejected, by
one character per line break. On the re-rendered form the server-side counter
counts the submitted `\r\n` as two as well, so it shows a negative number for
a text the browser shows as fitting.

## What Changes

- `CharsLeftArea` converts line breaks in the submitted value (`\r\n`, and a
  lone `\r`) to `\n` before the form field cleans and validates it, so
  `max_length` counts a line break once, like the browser and the counter.
- The server-rendered counter (`widget.chars_left`) counts a line break as one
  character too, including for an initial value that still contains `\r\n`
  (for example, text saved before this change), matching what the script
  shows once it binds.
- **BREAKING (minor)**: values submitted through the widget are cleaned with
  `\n` line breaks instead of `\r\n`, so text saved from now on uses `\n`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `charsleft-area`: adds a requirement that a line break counts as one
  character in validation, in the server-rendered counter and in the script.

## Impact

- `src/charsleft_widget/widgets.py`: `value_from_datadict` and the
  `chars_left` calculation in `get_context`.
- `tests/test_widgets.py`: new tests for the submitted value, validation at
  the limit and the server-rendered count.
- `CHANGES.rst`: a fix entry and a backwards-incompatible note.
- No template, JavaScript or CSS change: the script already counts the
  textarea's value, in which the browser uses `\n`.
