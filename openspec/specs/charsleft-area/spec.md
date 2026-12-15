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
The counter of a widget added to the page after load (for example, a formset
row cloned by the Django admin, or markup inserted by ajax) SHALL update as
the user edits its field, without the page calling anything. The script
SHALL expose `window.charsleft(scope)`, which updates the counters inside
`scope` to their fields' current values; calling it any number of times
SHALL NOT make one change update a counter more than once.

#### Scenario: Formset row added after load
- **WHEN** a page inserts a new row with a widget and calls `window.charsleft(row)`
- **THEN** the new widget's counter updates as the user types

#### Scenario: Repeated binding
- **WHEN** `window.charsleft(document)` is called again after the page has loaded
- **THEN** each change to a field updates its counter once

#### Scenario: Admin inline row added
- **WHEN** the user clicks "Add another" in a Django admin inline whose field uses the widget with `max_length` 10, and types 12 characters into the new row
- **THEN** the new row's counter shows -2 and its container has the `charsleft-overflow` class
- **AND** the counters of the other rows do not change

#### Scenario: Cloned and renamed row
- **WHEN** a page clones a widget's row, renames its fields and inserts it, without calling anything
- **THEN** the clone's counter updates as the user types into the clone's textarea

#### Scenario: Value set by a script
- **WHEN** a page sets a field's value from a script and calls `window.charsleft(row)`
- **THEN** the row's counter matches the new value

### Requirement: Rendered markup
With a `maxlength` attribute, the widget SHALL render a container with the
`charsleft` class and `data-charsleft-field` / `data-maxlength` attributes,
holding the textarea Django renders for the field and a `count` element whose
`current` element holds `maxlength` minus the value's length in code points.

#### Scenario: Field with a value
- **WHEN** the widget is rendered with name `field`, value `test`, id `id_field` and `maxlength` 10
- **THEN** the output is a `charsleft` container with `data-charsleft-field="field"` and `data-maxlength="10"`, holding `<textarea name="field" cols="40" rows="10" id="id_field" aria-describedby="id_field_charsleft">test</textarea>` (no `maxlength` attribute) followed by a `count` element with `id="id_field_charsleft"` and the content `<span class="current">6</span> characters remaining`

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
`template_name`, where `attrs` has no `maxlength`), plus `widget.maxlength`:
the limit as an integer, or `None` when there is no `maxlength`;
`widget.chars_left`: the characters left as an integer, or `None` when there
is no `maxlength`; and `widget.counter_id`: the counter's id, or `None` when
there is no `maxlength` or no `id`.

#### Scenario: Override renders from context
- **WHEN** an overriding template renders `widget.name`, `widget.value`, `widget.chars_left`, `widget.counter_id` and `widget.maxlength` for name `field`, value `test`, id `id_field` and `maxlength` 10
- **THEN** they hold `field`, `test`, `6`, `id_field_charsleft` and `10`

#### Scenario: No maxlength in the attributes
- **WHEN** an overriding template renders `widget.attrs.maxlength` for a widget with `maxlength` 10
- **THEN** it renders nothing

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

### Requirement: No browser input limit
The rendered textarea SHALL NOT carry a `maxlength` attribute, so the browser
neither stops input nor cuts pasted text at the limit. The limit SHALL only be
shown by the counter and the over-limit indication; rejecting text over the
limit is left to the form field's validation, and a limit given only through
the widget's attributes is not enforced.

#### Scenario: Typing past the limit
- **WHEN** the user types into a field with `maxlength` 10 that already holds 10 characters
- **THEN** the browser accepts the character, the counter shows -1 and the container has the `charsleft-overflow` class

#### Scenario: Pasting text longer than the limit
- **WHEN** the user pastes 15 characters into an empty field with `maxlength` 10
- **THEN** the field holds all 15 characters and the counter shows -5

#### Scenario: Over-limit text rejected on submit
- **WHEN** a form field with `max_length` 10 using the widget receives a 12-character value
- **THEN** the form reports that the value has 12 characters

#### Scenario: Widget's own attributes kept
- **WHEN** the widget is created with `attrs={"maxlength": 10}` and rendered
- **THEN** the rendered textarea has no `maxlength` attribute
- **AND** the widget's `attrs` still hold `maxlength` 10
