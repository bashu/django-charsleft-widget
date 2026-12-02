# Spec Delta

## ADDED Requirements

### Requirement: Rendered markup
With a `maxlength` attribute, the widget SHALL render a container with the
`charsleft` class and `data-charsleft-field` / `data-maxlength` attributes,
holding the textarea Django renders for the field and a `count` element whose
`current` element holds `maxlength` minus the value's length in code points.

#### Scenario: Field with a value
- **WHEN** the widget is rendered with name `field`, value `test`, id `id_field` and `maxlength` 10
- **THEN** the output is a `charsleft` container with `data-charsleft-field="field"` and `data-maxlength="10"`, holding `<textarea name="field" cols="40" rows="10" id="id_field" maxlength="10">test</textarea>` followed by a `count` element with `<span class="current">6</span> characters remaining`

#### Scenario: Value with HTML
- **WHEN** the widget is rendered with value `<b>` and `maxlength` 10
- **THEN** the textarea content is rendered as `&lt;b&gt;`
- **AND** the counter shows 7

#### Scenario: Empty field
- **WHEN** the widget is rendered with value `None` and `maxlength` 5
- **THEN** the textarea is empty and the counter shows 5

### Requirement: Plain textarea without a limit
Without a `maxlength` attribute, the widget SHALL render the same HTML as
Django's own `Textarea` widget, with no container and no counter.

#### Scenario: No maxlength
- **WHEN** the widget is rendered with name `field`, value `test` and no `maxlength`
- **THEN** the output is the same HTML that `Textarea` renders for the same arguments

### Requirement: Rendering through the form renderer
The widget SHALL be rendered entirely by the form renderer it is given, or the
project's `FORM_RENDERER` when none is given, including the wrapper template.

#### Scenario: Custom renderer passed by the form
- **WHEN** the widget is rendered with an explicit renderer
- **THEN** that renderer renders `charsleft_widget/textarea.html`

#### Scenario: Project-level template override
- **WHEN** `FORM_RENDERER` is `TemplatesSetting` and the project provides its own `charsleft_widget/textarea.html`
- **THEN** the widget is rendered with the project's template

### Requirement: Overridable template context
The wrapper template `charsleft_widget/textarea.html` SHALL receive Django's
standard widget context (`widget` with `name`, `value`, `attrs` and
`template_name`), plus `widget.chars_left`: the characters left as an integer,
or `None` when there is no `maxlength`.

#### Scenario: Override renders from context
- **WHEN** an overriding template renders `widget.name`, `widget.value` and `widget.chars_left` for name `field`, value `test` and `maxlength` 10
- **THEN** they hold `field`, `test` and `6`

### Requirement: No static storage access on import
Importing the package and loading the Django app SHALL NOT access static files
storage, so the project starts regardless of whether static files have been
collected.

#### Scenario: Manifest storage before collectstatic
- **WHEN** `ManifestStaticFilesStorage` is configured, `DEBUG` is `False` and no manifest exists
- **THEN** `django.setup()` and importing `charsleft_widget` succeed

### Requirement: Declared static assets
The widget SHALL declare its minified CSS (media `screen`) and JS as form media,
resolved through the configured static files storage when the media is rendered.

#### Scenario: Default storage
- **WHEN** the widget's media is rendered with the default storage and `STATIC_URL` `/static/`
- **THEN** it links `/static/charsleft_widget/css/charsleft.min.css` with media `screen` and `/static/charsleft_widget/js/charsleft.min.js`

#### Scenario: Manifest storage after collectstatic
- **WHEN** the widget's media is rendered with `ManifestStaticFilesStorage` after `collectstatic`
- **THEN** both URLs point to the hashed file names

## MODIFIED Requirements

### Requirement: Over-limit indication
While the text is longer than `maxlength`, the counter SHALL show a negative
number and the widget container SHALL carry the `charsleft-overflow` class; the
class SHALL be removed once the text fits again. The server-rendered markup
SHALL follow the same rule for the initial value.

#### Scenario: Text over the limit
- **WHEN** a field with `maxlength` 10 contains 12 characters
- **THEN** the counter shows -2
- **AND** the container has the `charsleft-overflow` class

#### Scenario: Text shortened to fit
- **WHEN** the user deletes characters from an over-limit field until 10 or fewer remain
- **THEN** the counter shows 0 or more
- **AND** the container no longer has the `charsleft-overflow` class

#### Scenario: Over-limit value rendered by the server
- **WHEN** the widget is rendered with a 20-character value and `maxlength` 10
- **THEN** the rendered counter shows -10
- **AND** the rendered container has the `charsleft-overflow` class, before any script runs
