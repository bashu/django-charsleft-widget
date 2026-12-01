# Design

## Context

See proposal.md - Why. Current state of `src/charsleft_widget/widgets.py`:

- `MediaMixin.Media` builds asset URLs with `staticfiles_storage.url()` in the
  class body. `charsleft_widget/__init__.py` imports `widgets`, so this runs in
  `django.setup()` for every project that installs the app.
- `CharsLeftArea.render()` builds the final attrs to look up `maxlength`; without
  it, it returns the plain `Textarea` output. Otherwise it calls
  `super().render()` (form renderer) and wraps the result with
  `render_to_string("charsleft_widget/textarea.html", ...)` (template engine
  directly, renderer dropped). The template receives the pre-rendered textarea
  as a string plus `name`, `maxlength` and `current`, the last two as strings.
- The counter text is a `blocktrans` whose message id,
  `<span class="current">%(current)s</span> characters remaining`, has a `ru`
  translation.

The same fix was made in django-clearable-widget; this design follows it and
covers what differs: the limit, the counter and the no-limit fallback.

## Goals / Non-Goals

**Goals:**
- No side effects at import time.
- Use the standard widget rendering path, so the widget behaves like Django's
  built-in widgets towards renderers and template overrides.
- Keep the default rendered markup equivalent (same elements, attributes and
  text), so `charsleft.js` and `charsleft.css` need no change.

**Non-Goals:**
- Accessibility of the counter, plural forms in the counter text - separate
  changes.
- Dropping the textarea's `maxlength` attribute (soft limit) - deferred.
- Changes to `charsleft.js` / `charsleft.css`.
- Removing the standalone include templates.

## Decisions

### D1: Relative paths in `Media`

Declare `css = {"screen": ("charsleft_widget/css/charsleft.min.css",)}` and
`js = ("charsleft_widget/js/charsleft.min.js",)`. Django's
`Media.absolute_path()` passes relative paths through `static()` when the media
is rendered, which uses `staticfiles_storage` and yields hashed names under
manifest storage. `MediaMixin` stays as the holder of `Media`; it moves before
`forms.Textarea` in the bases, as in clearable, so its `Media` is the one
picked up first.

Alternatives: a lazy `media` property calling `staticfiles_storage.url()`
(reimplements what `Media` does); catching `ValueError` (hides the problem and
still freezes the URL at import).

### D2: `template_name` + `get_context()` instead of overriding `render()`

Set `template_name = "charsleft_widget/textarea.html"` and replace `render()`
with `get_context()`, which calls the parent and adds
`widget["chars_left"]`: `int(maxlength) - len(value)` when the final attrs
carry `maxlength`, else `None`. The value is the formatted one from the
standard context (`None` counts as empty); `len()` counts code points, as
today and as `max_length` validation does.

The template branches on `chars_left`:

```
{% load i18n l10n %}
{% if widget.chars_left is None %}
  {% include "django/forms/widgets/textarea.html" %}
{% else %}
  <div class="charsleft{% if widget.chars_left < 0 %} charsleft-overflow{% endif %}"
       data-charsleft-field="{{ widget.name }}"
       data-maxlength="{{ widget.attrs.maxlength|unlocalize }}">{% include "django/forms/widgets/textarea.html" %}<span class="count">{% blocktranslate with current=widget.chars_left|unlocalize %}<span class="current">{{ current }}</span> characters remaining{% endblocktranslate %}</span></div>
{% endif %}
```

- The wrapper has no whitespace between its tags, as today's markup. Not
  `{% spaceless %}` (used in django-clearable-widget): it removes whitespace
  between tags, which here includes a whitespace-only textarea value, so such
  a value would be rendered empty and lost on submit.

- The fallback stays inside the same template, so overrides and renderers see
  one template name in both cases. Alternative: choosing the template in
  `get_context()` is not possible - `Widget.render()` always uses
  `self.template_name`.
- `blocktranslate ... with current=...` keeps the message id unchanged, so the
  shipped translation still applies.
- `unlocalize` keeps numbers plain: today they are rendered with
  `force_str()`, and `charsleft.js` writes plain numbers too; with
  `USE_THOUSAND_SEPARATOR` a localized `1,000` would break `data-maxlength`
  parsing.
- The server-side `charsleft-overflow` class (deferred by the previous
  change) is now a one-line condition on the context.

Alternatives: keep `render()` but call `renderer.render()` for the wrapper
(fixes the renderer bug, keeps a non-standard context); a new template name to
avoid breaking overrides (existing overrides would be ignored silently instead
of failing visibly) - rejected, as in clearable.

### D3: Docs point to `{{ form.media }}`

README / PYPIREADME "Setup" and the example's `site_base.html` /
`homepage.html` switch to `{{ form.media }}`. The include templates are
mentioned as the alternative for pages that render the widget outside a form
with media.

### D4: Tests

Ported from clearable's `tests/test_widgets.py` and adapted:
- Exact markup with `assertHTMLEqual` for a value, an HTML value, `None`, an
  over-limit value (with `charsleft-overflow`) and the no-limit fallback
  compared with `Textarea().render()`; these replace the two current tests.
- Import check: `importlib.reload(widgets)` under manifest storage,
  `DEBUG=False` and an empty `STATIC_ROOT`.
- Renderer check with a recording `DjangoTemplates` subclass.
- Template override via `TemplatesSetting` and a template in `tmp_path`,
  rendering `widget.name`, `widget.value` and `widget.chars_left`.
- Media URLs with default storage and with manifest storage after
  `collectstatic`.

## Risks / Trade-offs

- [Projects overriding `charsleft_widget/textarea.html` get a dict in
  `{{ widget }}` and lose `name`/`maxlength`/`current`] -> BREAKING entry in
  CHANGES.rst with a migration snippet (the shipped template).
- [Whitespace of the rendered markup differs from today] -> HTML-equivalence
  tests guard the markup; `charsleft.js` relies on classes and attributes,
  not whitespace.
- [`TemplatesSetting` needs `django.forms` in `INSTALLED_APPS` or the forms
  templates in `DIRS` to find `django/forms/widgets/textarea.html`] -> same
  requirement as any Django widget; no action.

## Migration Plan

Ship as 3.0.0 with the BREAKING note. Rollback: pin 2.x. No data or settings
migration.
