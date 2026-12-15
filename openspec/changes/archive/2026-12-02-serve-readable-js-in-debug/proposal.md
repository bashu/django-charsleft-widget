# Proposal

## Why

The widget's form media always loads `charsleft.min.js` and
`charsleft.min.css`, so in development the browser's tools show one minified
line of each. django-tz-detect, and
Django's own admin, load the readable script when `DEBUG` is true and the
minified one otherwise; the package already ships both versions of both
files.

## What Changes

- The widget's form media references `charsleft_widget/js/charsleft.js` and
  `charsleft_widget/css/charsleft.css` when Django's `DEBUG` setting is true,
  and the `.min` files otherwise; the JS and the CSS switch together, for
  uniformity. `DEBUG` is read each time the media is built, not at import.
- The bundled include templates (`charsleft_widget_js.html`,
  `charsleft_widget_css.html`) stay unchanged and keep loading the minified
  files: a template cannot reliably tell whether `DEBUG` is on, and
  `{{ form.media }}` is the documented way to load the assets.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `charsleft-area`: "Declared static assets" picks the JS and CSS files by
  `DEBUG`.

## Impact

- `src/charsleft_widget/widgets.py`: `MediaMixin` builds the media in a
  `media` property instead of a static `Media` class.
- `tests/test_widgets.py`: media tests for both `DEBUG` values.
- `CHANGES.rst`: an entry in a new `Unreleased` section (4.0.0 is out).
- Not backwards incompatible: with `DEBUG = False` the media is the same as
  before. `MediaMixin.Media` no longer exists; `MediaMixin` is not exported
  from the package and not documented.
