## ADDED Requirements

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

## MODIFIED Requirements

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

## REMOVED Requirements

### Requirement: Soft limit option
**Reason**: Its behaviour is now the only one: the textarea never carries `maxlength` (see "No browser input limit"), so the opt-in flag has nothing left to switch.
**Migration**: Drop `soft_limit=True` from `CharsLeftArea(...)` calls; the behaviour is unchanged. Code that relied on the default hard browser limit has no replacement: keep `max_length` on the form field, which rejects over-limit text on submit.
