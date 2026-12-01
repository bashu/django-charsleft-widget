# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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

### Requirement: Overridable template context
The wrapper template `charsleft_widget/textarea.html` SHALL receive Django's
standard widget context (`widget` with `name`, `value`, `attrs` and
`template_name`), plus `widget.chars_left`: the characters left as an integer,
or `None` when there is no `maxlength`, and `widget.counter_id`: the counter's
id, or `None` when there is no `maxlength` or no `id`.

#### Scenario: Override renders from context
- **WHEN** an overriding template renders `widget.name`, `widget.value`, `widget.chars_left` and `widget.counter_id` for name `field`, value `test`, id `id_field` and `maxlength` 10
- **THEN** they hold `field`, `test`, `6` and `id_field_charsleft`
