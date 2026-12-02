## ADDED Requirements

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

## MODIFIED Requirements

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
