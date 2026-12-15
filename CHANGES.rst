Changes
-------

5.0.0 (2026-12-15)
~~~~~~~~~~~~~~~~~~

* **Backwards incompatible**: the ``soft_limit`` option is gone and its
  behaviour is now the only one: the textarea is always rendered without
  ``maxlength``, so the browser no longer stops input or cuts pasted text at
  the limit. The counter goes negative and the field's ``max_length``
  rejects the text on submit. ``CharsLeftArea(soft_limit=True)`` now raises
  ``TypeError``: drop the argument. A limit given only through
  ``attrs={"maxlength": ...}``, without ``max_length`` on the form field, is
  no longer enforced by the browser, so nothing enforces it. A project
  template overriding ``charsleft_widget/textarea.html`` must read the limit
  from ``widget.maxlength``: ``widget.attrs.maxlength`` is no longer set, and
  an empty ``data-maxlength`` leaves the counter without updates.
* Fixed the counter not updating on any widget of the page when a field
  name, for example through a form prefix, contains a quote or a backslash:
  the script threw on the first such widget and bound none of the rest.
* Fixed the counter in formset rows added after the page loaded by cloning
  a template row, as the Django admin's "Add another" does for inlines: the
  clone was taken for an already bound widget and its textarea was looked
  up by the template's field name. The script now listens for edits on the
  document instead of binding each textarea, so widgets added after page
  load count without any call. ``window.charsleft(element)`` now only
  re-syncs counters, for values set by a script. The script no longer sets
  the ``data-charsleft-bound`` attribute.
* With ``DEBUG = True`` the widget's form media now loads the readable
  ``charsleft.js`` and ``charsleft.css`` instead of the minified files, which
  are still used otherwise. The bundled ``charsleft_widget_js.html`` and
  ``charsleft_widget_css.html`` templates keep loading the minified files.
* The over-limit counter colour now follows the Django admin's
  ``--error-fg`` variable, so it stays readable in the admin's dark theme;
  ``#ba2121`` is still used where the variable is not defined. The counter's
  font size is now ``0.8125rem`` instead of ``13px``, so it follows the
  user's font size setting, and it gets a small gap below the textarea.

4.0.0 (2026-12-02)
~~~~~~~~~~~~~~~~~~

* Added the ``soft_limit`` option: ``CharsLeftArea(soft_limit=True)`` renders
  the textarea without ``maxlength``, so the user can type or paste past the
  limit; the counter goes negative and the form's ``max_length`` validation
  rejects the text on submit. The template context gets ``widget.maxlength``,
  the limit as a number in both modes.
* Fixed text with line breaks failing ``max_length`` although it fitted:
  browsers count a line break as one character for ``maxlength`` and in the
  counter, but submit it as ``\r\n``, which Django counted as two. The
  widget now converts ``\r\n`` and ``\r`` in the submitted value to ``\n``,
  and the server-rendered counter counts a line break once as well.
* **Backwards incompatible**: text submitted through the widget is cleaned,
  and so saved, with ``\n`` line breaks instead of ``\r\n``. A record saved
  with ``\r\n`` before is reported as changed (``has_changed()``, the admin
  change history) the first time its form is saved again, even without
  edits. To keep ``\r\n``, subclass the widget and override
  ``value_from_datadict``.

3.0.0 (2026-12-02)
~~~~~~~~~~~~~~~~~~

* Fixed a crash on startup with ``ManifestStaticFilesStorage`` and
  ``DEBUG = False`` before ``collectstatic`` had run: the widget no longer
  looks up its static file URLs when the package is imported, so every
  ``manage.py`` command, including ``collectstatic`` itself, starts again.
* The widget is now rendered by the form renderer (``FORM_RENDERER`` or the
  renderer the form passes in), like Django's own widgets.
* The server now adds the ``charsleft-overflow`` class to a widget whose
  initial text is already over the limit, so it is marked even before the
  script runs or without JavaScript.
* Screen readers now read the counter with the field: when the textarea has
  an ``id``, the counter gets the id ``<id>_charsleft`` and the textarea's
  ``aria-describedby`` points to it, after the help text and error ids
  Django adds.
* Fixed the Russian counter text: ``Осталось N знаков`` did not agree with
  the number (``Осталось 1 знаков``); it now reads ``Осталось символов: N``,
  whose wording does not depend on the number. The script updates only the
  number while typing, so translations should use such wording too.
* **Backwards incompatible** for projects that override
  ``charsleft_widget/textarea.html``: the template now gets Django's
  standard widget context, where ``widget`` is a dict with ``name``,
  ``value``, ``attrs`` and so on, plus ``widget.chars_left`` (characters
  left as a number, or ``None`` without a ``maxlength``) and
  ``widget.counter_id`` (the counter's id, or ``None``), instead of the
  already rendered textarea; ``name``, ``maxlength`` and ``current`` are
  gone. Render the textarea by including Django's template, as the shipped
  template does:

  .. code-block:: html+django

      {% load i18n l10n %}

      {% if widget.chars_left is None %}
        {% include "django/forms/widgets/textarea.html" %}
      {% else %}
        {# No whitespace between the tags, and no spaceless: it would also strip a whitespace-only value. #}
        <div class="charsleft{% if widget.chars_left < 0 %} charsleft-overflow{% endif %}"
             data-charsleft-field="{{ widget.name }}"
             data-maxlength="{{ widget.attrs.maxlength|unlocalize }}">{% include "django/forms/widgets/textarea.html" %}<span class="count"{% if widget.counter_id %} id="{{ widget.counter_id }}"{% endif %}>{% blocktranslate with current=widget.chars_left|unlocalize %}<span class="current">{{ current }}</span> characters remaining{% endblocktranslate %}</span></div>
      {% endif %}

* Fixed silent data loss: when a field was rendered with text longer than
  its ``maxlength`` (for example, after the field's ``max_length`` was
  lowered), the script cut the text down as soon as the page loaded, and
  saving the form stored the shortened text. The script no longer changes
  the field's value: the count goes negative and the widget gets the
  ``charsleft-overflow`` class, which the bundled stylesheet shows in red.
  Over-long values are rejected by the form's ``max_length`` validation.
* Added a ``just minify`` recipe to rebuild ``charsleft.min.js`` and
  ``charsleft.min.css``.

2.0.0 (2026-11-14)
~~~~~~~~~~~~~~~~~~

* Removed Jinja2 support: the ``USE_JINJA`` setting is no longer recognised
  and the ``charsleft_widget/textarea.jinja`` template is gone; the widget
  always renders ``charsleft_widget/textarea.html``.
* Moved the package to a ``src`` layout and switched the build backend from
  setuptools to hatchling; tests moved to a top-level ``tests`` directory.
* Shipped a ``py.typed`` marker, so type checkers now use the package's
  inline type hints.

1.3.0 (2026-10-10)
~~~~~~~~~~~~~~~~~~

* Dropped Python 3.10 support; Python 3.11 is now the minimum supported
  version.

1.2.0 (2026-09-08)
~~~~~~~~~~~~~~~~~~

* Dropped the jQuery dependency: ``charsleft.js`` is now plain JavaScript
  with no reliance on ``window.jQuery`` or ``window.django.jQuery``.
  Pages that inject markup after page load (formsets, ajax) now re-bind
  newly-added ``.charsleft`` widgets via ``window.charsleft(scope)``
  instead of the former ``$.fn.charsleft`` jQuery plugin.

1.1.0 (2026-08-14)
~~~~~~~~~~~~~~~~~~

* Added Django 6.0 and 6.1 support, alongside existing Django 5.2 support (fixes #7).
* Dropped Python < 3.10 support.
* Fixed ``charsleft.js``: a page without both jQuery and a ``django`` global
  crashed with ``ReferenceError: django is not defined``; typing past
  ``maxlength`` right on an emoji or other astral character split its UTF-16
  surrogate pair and corrupted the field; only ``keyup``/``change`` were
  handled, so paste-via-mouse and IME input didn't update the count;
  dynamically-added widgets (formsets, ajax) were never wired up; and the
  ``charsleft`` helper leaked onto ``window``.
* Fixed ``USE_JINJA`` rendering: ``textarea.jinja`` lived under
  ``templates/``, where Django's Jinja2 backend (``APP_DIRS`` scans each
  app's ``jinja2/`` directory) could never find it; moved it to
  ``charsleft_widget/jinja2/``.
* Removed ``charsleft_widget/fields.py``, a pre-Django-1.7 ``maxlength``
  shim superseded by Django core and unused since.
* ``locale/`` and ``jinja2/`` assets weren't declared in ``package-data``
  and were silently missing from built wheels/sdists; added.
* Increased test coverage to 100%; added tests for ``Media``, a value
  already over ``maxlength``, and the Jinja2 backend actually being used.
* Reformatted code and templates, and fixed ruff lint findings.

1.0.0 (2021-11-30)
~~~~~~~~~~~~~~~~~~

* Added Django 3+ support.
* Dropped Python 2.7 support.
* Dropped Django 1.10 / 1.11 support.
