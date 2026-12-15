## MODIFIED Requirements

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
