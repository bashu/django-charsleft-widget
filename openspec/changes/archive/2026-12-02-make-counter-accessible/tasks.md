# Tasks

## 1. Counter linked to the textarea

- [x] 1.1 Update `test_render` expected markup with `aria-describedby="id_field_charsleft"` on the textarea and `id="id_field_charsleft"` on the counter, and add tests for a widget without an id (no `id`/`aria-describedby` rendered) and for a form field with `help_text` (`aria-describedby="id_field_helptext id_field_charsleft"`); verify they fail on the current code
- [x] 1.2 In `get_context()`, set `widget.counter_id` and append it to `widget.attrs["aria-describedby"]` (design D1), and render the id on the `count` element in `textarea.html`; verify the tests from 1.1 pass
- [x] 1.3 Extend `test_render_uses_project_template_override` to render `widget.counter_id` with id `id_field`; verify it passes

## 2. Russian counter text

- [x] 2.1 Change the `ru` translation of the counter message to `Осталось символов: <span class="current">%(current)s</span>` (design D2), keeping the message id and the rest of the `.po` file, and run `compilemessages`; verify the `.po` diff against HEAD holds only the `msgstr` line

## 3. Docs

- [x] 3.1 Add CHANGES.rst entries for the fixed Russian counter text and for the `aria-describedby` link, update the template-override snippet and mention `widget.counter_id` in the context entry; verify the snippet matches the shipped template and the file renders with docutils without warnings

## 4. Integration

- [x] 4.1 Run `just test` and `just typecheck`; verify both pass
- [x] 4.2 In the example (`runserver` + browser), verify the counters still update while typing, the over-limit field is still marked, and each textarea's `aria-describedby` points at an existing counter element
- [x] 4.3 Run `openspec validate make-counter-accessible --strict`; verify it passes

## Workflow follow-up

- Archive the change after implementation and review, syncing the `charsleft-area` spec.
- Release 3.0.0 with `versionflow`.
