# Tasks

## 1. Widget and template

- [x] 1.1 Add the keyword-only `soft_limit` argument to `CharsLeftArea.__init__` (design D1)
- [x] 1.2 In `get_context`, add `widget.maxlength` and, with `soft_limit`, remove `maxlength` from the rendered attributes (design D2); update the docstring
- [x] 1.3 Render `data-maxlength` from `widget.maxlength` in `charsleft_widget/textarea.html` (design D3)

## 2. Tests

- [x] 2.1 Test soft-limit rendering: no `maxlength` on the textarea, `data-maxlength`, counter and counter link as in the default
- [x] 2.2 Test soft-limit rendering over the limit: negative counter and `charsleft-overflow`
- [x] 2.3 Test that the soft limit leaves the widget's own `attrs` intact after rendering
- [x] 2.4 Extend the template-override test with `widget.maxlength`
- [x] 2.5 Run `just test` and `just typecheck`; verify they pass

## 3. Docs and example

- [x] 3.1 Document `soft_limit` in `README.rst` and `PYPIREADME.rst`, including that it relies on the field's `max_length`, and mention `widget.maxlength` for template overrides
- [x] 3.2 Make the example's only field use the soft limit, starting over the limit with `django.utils.lorem_ipsum.COMMON_P` (replaces the separate over-limit and soft-limit fields)
- [x] 3.3 Add an entry to the `Unreleased` section of `CHANGES.rst`; verify the rst files with docutils

## 4. Checks

- [x] 4.1 In the example (headless Chrome), verify typing past the limit in the soft-limit field is accepted, the counter goes negative and the container gets `charsleft-overflow`, while the default field still stops at its limit (checked before the example was reduced to its single soft-limit field)
- [x] 4.2 Run `openspec validate add-soft-limit-option --strict`; verify it passes
