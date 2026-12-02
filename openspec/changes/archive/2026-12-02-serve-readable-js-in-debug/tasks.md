# Tasks

## 1. Widget

- [x] 1.1 Replace `MediaMixin.Media` with the `media` property from design D1, keeping the comment on relative paths

## 2. Tests

- [x] 2.1 Parametrize `test_media_urls` over `DEBUG` (`True` -> `charsleft.js` and `charsleft.css`, `False` -> `charsleft.min.js` and `charsleft.min.css`)
- [x] 2.2 Run `just test` and `just typecheck`; verify they pass, including the existing manifest-storage and import tests

## 3. Docs and checks

- [x] 3.1 Add a new `Unreleased` section to `CHANGES.rst` with the entry; verify it with docutils
- [x] 3.2 Run the example (`DEBUG = True`) and verify the page loads `charsleft_widget/js/charsleft.js` and `charsleft_widget/css/charsleft.css` and the counter works
- [x] 3.3 Run `openspec validate serve-readable-js-in-debug --strict`; verify it passes
