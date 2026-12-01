# Tasks

## 1. Media without import-time side effects

- [x] 1.1 Add a test that reloads `charsleft_widget.widgets` (`importlib.reload`) with `ManifestStaticFilesStorage`, `DEBUG=False` and no manifest; verify it fails on the current code with `Missing staticfiles manifest entry`
- [x] 1.2 Replace `staticfiles_storage.url()` calls in `MediaMixin.Media` with relative static paths and put `MediaMixin` first in the bases (design D1); verify the test from 1.1 passes
- [x] 1.3 Add tests for rendered media: default storage yields `/static/charsleft_widget/...` URLs, manifest storage with collected files yields hashed names; verify both pass
- [x] 1.4 Add a CHANGES.rst entry for the import-time crash fix under the Unreleased section; verify the file renders with docutils without warnings

## 2. Rendering through the form renderer

- [x] 2.1 Replace the two current render tests with exact-markup tests (`assertHTMLEqual`) for a value, an HTML value, `None`, an over-limit value and the no-limit fallback (compared with `Textarea().render()`), matching today's markup except the server-side `charsleft-overflow` class; verify all but the over-limit case pass on the current code
- [x] 2.2 Add a test that renders the widget with an explicit renderer and asserts the renderer rendered `charsleft_widget/textarea.html`; verify it fails on the current code
- [x] 2.3 Set `template_name`, replace `render()` with `get_context()` adding `widget.chars_left`, and rewrite `textarea.html` to include `django/forms/widgets/textarea.html` inside the wrapper, with the fallback branch, the `charsleft-overflow` condition, `unlocalize` and `blocktranslate ... with` (design D2); verify the tests from 2.1 and 2.2 pass
- [x] 2.4 Add a test that a template override (`TemplatesSetting`, template in `tmp_path`) receives `widget.name`, `widget.value` and `widget.chars_left`; verify it passes
- [x] 2.5 Run `makemessages -l ru` in `src/charsleft_widget` and verify the `.po` file keeps the same message id and translation (only reference/line comments may change), then render the widget under `ru` and verify the counter text is translated
- [x] 2.6 Add CHANGES.rst entries: rendering through the form renderer, the server-side `charsleft-overflow` class, and a BREAKING entry for template overrides with the shipped template as the migration snippet; verify the snippet matches the shipped template and the file renders with docutils without warnings

## 3. Documentation and example

- [x] 3.1 Update README and PYPIREADME "Setup" to use `{{ form.media }}` and describe the include templates as the alternative (design D3); verify both render with docutils without warnings
- [x] 3.2 Switch `example/templates/site_base.html` / `homepage.html` to `{{ form.media }}`; verify the example homepage loads the CSS and JS once and both counters work, including the over-limit field (`runserver` + browser check)

## 4. Integration

- [x] 4.1 Run `just test` and `just typecheck`; verify both pass
- [x] 4.2 Run `openspec validate fix-widget-rendering-and-media --strict`; verify it passes

## Workflow follow-up

- Archive the change after implementation and review, syncing the `charsleft-area` spec.
- Release as 3.0.0 (template-context break) with `versionflow`.
