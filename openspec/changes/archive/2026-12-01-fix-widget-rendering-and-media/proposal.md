# Proposal

## Why

`CharsLeftArea` declares its static assets by calling `staticfiles_storage.url()`
in the `Media` class body, which runs when the package is imported, i.e. during
`django.setup()`. With `ManifestStaticFilesStorage` and `DEBUG = False`, before
`collectstatic` has produced a manifest, this raises
`ValueError: Missing staticfiles manifest entry` and every `manage.py` command
fails, including the `collectstatic` run that would create the manifest. The
widget also renders its wrapper with `render_to_string()`, bypassing the form
renderer, so `FORM_RENDERER` and the renderer passed by the form are ignored.
The same two bugs were fixed in django-clearable-widget 3.0.0.

## What Changes

- Declare `Media` assets as relative static paths, so URLs are resolved through
  `static()` when the media is rendered, not at import time. Importing the
  package no longer touches static files storage.
- Render the widget through Django's form widget template machinery
  (`template_name` + `get_context()`), so the wrapper template is rendered by
  the form renderer in use. Without a `maxlength` the widget still renders a
  plain textarea, as today.
- **BREAKING** (template overrides only): the context of
  `charsleft_widget/textarea.html` changes from the pre-rendered `widget`
  string, `name`, `maxlength` and `current` to Django's standard widget
  context (`widget` dict), extended with the limit and the characters left.
  Projects that override this template must update it. The default rendered
  markup stays the same.
- The server marks a value that is already over the limit with the
  `charsleft-overflow` class, so the over-limit state is visible without
  JavaScript too (the script already does this in the browser).
- Document `{{ form.media }}` as the primary way to include the widget's CSS
  and JS in README and the example project. The `charsleft_widget_css.html` /
  `charsleft_widget_js.html` include templates stay as an alternative for
  pages that cannot render `{{ form.media }}`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `charsleft-area`: adds requirements for the rendered markup, the fallback
  without `maxlength`, rendering through the form renderer, the overridable
  template context, no static storage access on import and the declared
  static assets; the over-limit indication now also applies to the
  server-rendered markup.

## Impact

- Code: `src/charsleft_widget/widgets.py`,
  `src/charsleft_widget/templates/charsleft_widget/textarea.html`.
- Translations: the message id stays the same, so the shipped `ru`
  translation keeps working.
- Docs: `README.rst`, `PYPIREADME.rst`, `CHANGES.rst`; example project
  templates under `example/templates/`.
- Tests: `tests/test_widgets.py` gains coverage for the exact markup, import
  with manifest storage, renderer usage, template overrides and media paths.
- No new dependencies; supported Django versions unchanged (5.2+). The
  template-context break makes the next release 3.0.0.
