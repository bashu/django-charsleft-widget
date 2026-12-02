## ADDED Requirements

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
