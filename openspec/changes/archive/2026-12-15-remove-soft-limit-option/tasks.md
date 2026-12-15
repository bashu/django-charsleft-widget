# Tasks

## 1. Widget and tests

- [x] 1.1 Remove `CharsLeftArea.__init__` and its `soft_limit` attribute (design D1); verify no `soft_limit` remains in `src/` (no test for the `TypeError`: that is Python's behaviour, not the widget's)
- [x] 1.2 In `get_context`, always pop `maxlength` from the per-render attributes and keep `widget.maxlength`, `chars_left`, `counter_id` as today (design D2); update the docstring; verify `just typecheck` passes
- [x] 1.3 Update `test_render` to expect no `maxlength` on the textarea, and fold `test_render_soft_limit` into it (its over-limit case is already covered); verify with `just test`
- [x] 1.4 Replace `test_render_soft_limit_keeps_widget_attrs` with a default-widget test: `attrs={"maxlength": 10}` renders no `maxlength` and leaves `widget.attrs` intact; verify with `just test`
- [x] 1.5 Extend `test_render_uses_project_template_override` so `widget.attrs.maxlength` renders nothing; verify with `just test` (no form test for `max_length` rejecting 12 characters: that is Django's validation, checked manually in 3.1)

## 2. Docs and example

- [x] 2.1 Rewrite the usage section of `README.rst` and `PYPIREADME.rst`: no browser limit, the counter goes negative and red, `max_length` on the field rejects the text; a limit set only through `attrs` is not enforced; template overrides read `widget.maxlength`; verify both files render with docutils
- [x] 2.2 Drop `soft_limit=True` from `example/views.py` and update its comment; verify the example form renders
- [x] 2.3 Add a **Backwards incompatible** entry to the `Unreleased` section of `CHANGES.rst`: `soft_limit` removed (`TypeError`), textarea without `maxlength`, `widget.attrs.maxlength` gone, attrs-only limits unenforced; do not touch the version; verify with docutils

## 3. Checks

- [x] 3.1 In the example (headless Chrome), verify typing and pasting past the limit is accepted, the counter goes negative, the container gets `charsleft-overflow`, and submit shows the `max_length` error (the example page has no submit button, so the submit was checked with a POST through Django's test client)
- [x] 3.2 Run `just check` and `openspec validate remove-soft-limit-option --strict`; verify both pass

## Workflow follow-up

- Archive the change after review; the owner bumps the major version with `versionflow`.
