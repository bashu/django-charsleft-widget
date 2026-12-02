# Design

## Context

- `MediaMixin` declares a static inner `class Media` with relative paths to
  `charsleft.min.css` and `charsleft.min.js`; Django's `MediaDefiningClass`
  turns it into the widget's `media` property.
- The paths are relative on purpose: resolving them at import fails before
  `collectstatic` with manifest storage (requirement "No static storage
  access on import").
- Django's admin widgets choose `.min` by `settings.DEBUG` inside a `media`
  property (for JS only; here the CSS follows the same rule, for
  uniformity); django-tz-detect does the same in its template tag.

## Goals / Non-Goals

**Goals:**
- Readable JS and CSS in `{{ form.media }}` with `DEBUG = True`, minified
  otherwise.
- No settings access at import; tests can switch `DEBUG` per test.

**Non-Goals:**
- Changing the bundled include templates.
- A separate setting for the choice.

## Decisions

### D1: `media` property on `MediaMixin`

```python
class MediaMixin:
    @property
    def media(self) -> forms.Media:
        # Read DEBUG on each access, not at import: readable files in
        # development, minified ones otherwise.
        suffix = "" if settings.DEBUG else ".min"
        return forms.Media(
            css={"screen": (f"charsleft_widget/css/charsleft{suffix}.css",)},
            js=(f"charsleft_widget/js/charsleft{suffix}.js",),
        )
```

The paths stay relative, so the static files storage still resolves them when
the media is rendered (hashed names with manifest storage, for all four
files). `CharsLeftArea` gets Django's generated `media` property from the
widget metaclass, which starts from `super().media`, that is this property;
a subclass that declares its own `class Media` still extends it.

Alternative: keep `class Media` and compute the name at class creation -
reads settings at import and freezes the choice.

### D2: Include templates unchanged

A template can only see `debug` through the `debug` context processor, which
also requires the client to be in `INTERNAL_IPS`; a template tag would be new
public API for the fallback path. They keep the minified files.

## Risks / Trade-offs

- [With `DEBUG = True` and manifest storage without `collectstatic` the
  readable files must be collected too] -> all four files are in the package's
  `static/`, so `collectstatic` and the development server serve both.
- [`MediaMixin.Media` is gone] -> undocumented and not exported; nothing in
  the package or docs uses it.

## Migration Plan

None.
