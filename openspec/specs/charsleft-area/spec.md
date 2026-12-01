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
class SHALL be removed once the text fits again.

#### Scenario: Text over the limit
- **WHEN** a field with `maxlength` 10 contains 12 characters
- **THEN** the counter shows -2
- **AND** the container has the `charsleft-overflow` class

#### Scenario: Text shortened to fit
- **WHEN** the user deletes characters from an over-limit field until 10 or fewer remain
- **THEN** the counter shows 0 or more
- **AND** the container no longer has the `charsleft-overflow` class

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
