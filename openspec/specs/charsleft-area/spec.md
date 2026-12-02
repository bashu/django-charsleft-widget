# charsleft-area Specification

## Purpose

Provides a textarea form widget that shows how many characters are left
before the field's `maxlength`, updated in the browser as the user edits it.

## Requirements

### Requirement: Counting in code points
The counter SHALL count characters as Unicode code points, the way Django's
`max_length` validation counts them, so a character outside the Basic
Multilingual Plane (for example, an emoji) counts as one character.

#### Scenario: Emoji in the text
- **WHEN** a field with `maxlength` 10 contains `ab😀`
- **THEN** the counter shows 7

### Requirement: Live count update
The counter SHALL show `maxlength` minus the current text length and SHALL
update whenever the field's value changes through typing, pasting, input
methods or a `change` event.

#### Scenario: Typing
- **WHEN** the user types a character into a field with `maxlength` 10 and text `abc`
- **THEN** the counter changes from 7 to 6

#### Scenario: Value restored by the browser
- **WHEN** the browser restores or autofills a value before the script binds to the field
- **THEN** the counter matches the restored value once the script has bound

### Requirement: Field value is never changed
The script SHALL NOT change the field's value, including when the text is
longer than `maxlength`. Rejecting an over-long value is left to the form's
validation.

#### Scenario: Value over the limit on page load
- **WHEN** the widget is rendered with a 20-character value and `maxlength` 10, and the script binds to it
- **THEN** the field still contains all 20 characters
- **AND** submitting the form sends all 20 characters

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

### Requirement: Binding widgets added later
The script SHALL bind to widgets present when the page loads and SHALL expose
`window.charsleft(scope)` to bind widgets added to the page later; binding the
same widget twice SHALL NOT attach duplicate handlers.

#### Scenario: Formset row added after load
- **WHEN** a page inserts a new row with a widget and calls `window.charsleft(row)`
- **THEN** the new widget's counter updates as the user types

#### Scenario: Repeated binding
- **WHEN** `window.charsleft(document)` is called again after the page has loaded
- **THEN** each change to a field updates its counter once

### Requirement: Rendered markup
With a `maxlength` attribute, the widget SHALL render a container with the
`charsleft` class and `data-charsleft-field` / `data-maxlength` attributes,
holding the textarea Django renders for the field and a `count` element whose
`current` element holds `maxlength` minus the value's length in code points.

#### Scenario: Field with a value
- **WHEN** the widget is rendered with name `field`, value `test`, id `id_field` and `maxlength` 10
- **THEN** the output is a `charsleft` container with `data-charsleft-field="field"` and `data-maxlength="10"`, holding `<textarea name="field" cols="40" rows="10" id="id_field" maxlength="10" aria-describedby="id_field_charsleft">test</textarea>` followed by a `count` element with `id="id_field_charsleft"` and the content `<span class="current">6</span> characters remaining`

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
`template_name`), plus `widget.maxlength`: the limit as an integer, or `None`
when there is no `maxlength`, in both the default and the soft-limit mode;
`widget.chars_left`: the characters left as an integer, or `None` when there
is no `maxlength`; and `widget.counter_id`: the counter's id, or `None` when
there is no `maxlength` or no `id`.

#### Scenario: Override renders from context
- **WHEN** an overriding template renders `widget.name`, `widget.value`, `widget.chars_left`, `widget.counter_id` and `widget.maxlength` for name `field`, value `test`, id `id_field` and `maxlength` 10
- **THEN** they hold `field`, `test`, `6`, `id_field_charsleft` and `10`

### Requirement: No static storage access on import
Importing the package and loading the Django app SHALL NOT access static files
storage, so the project starts regardless of whether static files have been
collected.

#### Scenario: Manifest storage before collectstatic
- **WHEN** `ManifestStaticFilesStorage` is configured, `DEBUG` is `False` and no manifest exists
- **THEN** `django.setup()` and importing `charsleft_widget` succeed

### Requirement: Declared static assets
The widget SHALL declare its CSS (media `screen`) and its JS as form media,
resolved through the configured static files storage when the media is
rendered. Both SHALL be the unminified files when Django's `DEBUG` setting is
true at the time the media is built, and the minified files otherwise.

#### Scenario: Default storage
- **WHEN** the widget's media is rendered with the default storage, `STATIC_URL` `/static/` and `DEBUG = False`
- **THEN** it links `/static/charsleft_widget/css/charsleft.min.css` with media `screen` and `/static/charsleft_widget/js/charsleft.min.js`

#### Scenario: Debug mode
- **WHEN** the widget's media is rendered with the default storage, `STATIC_URL` `/static/` and `DEBUG = True`
- **THEN** it links `/static/charsleft_widget/css/charsleft.css` with media `screen` and `/static/charsleft_widget/js/charsleft.js`

#### Scenario: Manifest storage after collectstatic
- **WHEN** the widget's media is rendered with `ManifestStaticFilesStorage` after `collectstatic` and `DEBUG = False`
- **THEN** both URLs point to the hashed file names

### Requirement: Counter linked to the textarea
When the textarea has an `id`, the counter SHALL have the id
`<textarea id>_charsleft` and the textarea's `aria-describedby` SHALL
reference it, after any ids already there (such as Django's help text and
error ids), so assistive technology reads the counter with the field. Without
an `id`, neither attribute SHALL be rendered.

#### Scenario: Field with an id
- **WHEN** the widget is rendered with id `id_field` and `maxlength` 10
- **THEN** the counter has `id="id_field_charsleft"`
- **AND** the textarea has `aria-describedby="id_field_charsleft"`

#### Scenario: Field with help text in a form
- **WHEN** a form field with `help_text` uses the widget and is rendered with auto id `id_field`
- **THEN** the textarea has `aria-describedby="id_field_helptext id_field_charsleft"`

#### Scenario: Field without an id
- **WHEN** the widget is rendered with `maxlength` 10 and no `id`
- **THEN** neither the counter nor the textarea carries an `id` or `aria-describedby` attribute

#### Scenario: No live announcements
- **WHEN** the user types into the field
- **THEN** the counter is not announced by assistive technology (it has no `aria-live` region); it is read when the field gets focus

### Requirement: Line breaks counted once
A line break SHALL count as one character everywhere the widget is involved:
the widget SHALL convert `\r\n` and a lone `\r` in the submitted value to `\n`
before the form field cleans it, and the server-rendered counter SHALL count
the value as if its line breaks were `\n`. This matches the browser, which
counts a line break once for `maxlength` and in the value the script counts,
but submits it as `\r\n`.

#### Scenario: Text at the limit with a line break
- **WHEN** a form field with `max_length` 5 using the widget receives the submitted value `ab\r\ncd`
- **THEN** the form is valid
- **AND** the cleaned value is `ab\ncd`

#### Scenario: Text over the limit with a line break
- **WHEN** a form field with `max_length` 5 using the widget receives the submitted value `ab\r\ncde`
- **THEN** the form reports that the value has 6 characters

#### Scenario: Initial value with Windows line breaks
- **WHEN** the widget is rendered with value `ab\r\ncd` and `maxlength` 10
- **THEN** the rendered counter shows 5

### Requirement: Soft limit option
The widget SHALL accept a keyword-only `soft_limit` argument, `False` by
default. With `soft_limit=True` and a `maxlength`, the textarea SHALL be
rendered without the `maxlength` attribute, so the browser does not stop
input at the limit, while the container keeps `data-maxlength` and the
counter, over-limit indication and counter link behave as with the default.
Rejecting text over the limit is left to the form field's validation.

#### Scenario: Soft limit rendering
- **WHEN** the widget is created with `soft_limit=True` and rendered with name `field`, value `test`, id `id_field` and `maxlength` 10
- **THEN** the output is a `charsleft` container with `data-charsleft-field="field"` and `data-maxlength="10"`, holding `<textarea name="field" cols="40" rows="10" id="id_field" aria-describedby="id_field_charsleft">test</textarea>` (no `maxlength` attribute) followed by a `count` element with `id="id_field_charsleft"` and the content `<span class="current">6</span> characters remaining`

#### Scenario: Soft limit with text over the limit
- **WHEN** the widget is created with `soft_limit=True` and rendered with a 12-character value and `maxlength` 10
- **THEN** the textarea has no `maxlength` attribute
- **AND** the counter shows -2 and the container has the `charsleft-overflow` class

#### Scenario: Typing past the limit
- **WHEN** the user types into a soft-limit field that is already at its limit of 10 characters
- **THEN** the browser accepts the character, the counter shows -1 and the container has the `charsleft-overflow` class

#### Scenario: Default keeps the browser limit
- **WHEN** the widget is created without arguments and rendered with `maxlength` 10
- **THEN** the textarea has `maxlength="10"`
