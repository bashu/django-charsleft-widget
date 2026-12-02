django-charsleft-widget
=======================

.. image:: https://badge.fury.io/py/django-charsleft-widget.svg
    :target: https://badge.fury.io/py/django-charsleft-widget

.. image:: https://img.shields.io/pypi/pyversions/django-charsleft-widget.svg
    :target: https://pypi.python.org/pypi/django-charsleft-widget/

.. image:: https://img.shields.io/pypi/djversions/django-charsleft-widget.svg
    :target: https://pypi.python.org/pypi/django-charsleft-widget/

.. image:: https://github.com/bashu/django-charsleft-widget/actions/workflows/test.yml/badge.svg
    :target: https://github.com/bashu/django-charsleft-widget/actions/workflows/test.yml

django-charsleft-widget is a custom widget that limits the number of characters that can be entered in a textarea field.

.. raw:: html

    <p align="center">
        <img src="https://raw.githubusercontent.com/bashu/django-charsleft-widget/develop/showcase.gif">
    </p>

Installation
------------

First install the module, preferably in a virtual environment. It can be installed from PyPI:

.. code-block:: bash

    pip install django-charsleft-widget

Setup
-----

Add ``charsleft_widget`` to  ``INSTALLED_APPS``:

.. code-block:: python

    INSTALLED_APPS += (
        'charsleft_widget',
    )

The widget brings its own CSS and JS as form media, so render
``{{ form.media }}`` in the template of any page that shows the form:

.. code-block:: html+django

    {{ form.media }}
    {{ form }}

If the page does not render ``{{ form.media }}``, include the assets with the
bundled templates instead:

.. code-block:: html+django

    {% include "charsleft_widget/charsleft_widget_css.html" %} {# Before the closing head tag #}
    {% include "charsleft_widget/charsleft_widget_js.html" %} {# Before the closing body tag #}

When deploying on production server, don't forget to run:

.. code-block:: shell

    python manage.py collectstatic

Usage
-----

All you need now is to import ``CharsLeftArea`` class and override
field's widget, for example:

.. code-block:: python

    from django.forms.fields import CharField

    from charsleft_widget import CharsLeftArea

    class Form(forms.Form):

        field = CharField(max_length=128, widget=CharsLeftArea)

By default the textarea keeps its ``maxlength`` attribute, so the browser
stops input at the limit and cuts pasted text to fit. Pass
``soft_limit=True`` to let the user type past the limit instead: the counter
goes negative and turns red, and the form rejects the text on submit:

.. code-block:: python

    field = CharField(max_length=128, widget=CharsLeftArea(soft_limit=True))

The soft limit relies on the field's ``max_length`` to reject text that is
too long. A project template overriding ``charsleft_widget/textarea.html``
should read the limit from ``widget.maxlength``, which the soft limit keeps,
rather than from ``widget.attrs.maxlength``, which it removes.

Please see ``example`` application. This application is used to
manually test the functionalities of this package. This also serves as
a good example.

You need Django 5.2 or above to run that.

Contributing
------------

If you like this module, forked it, or would like to improve it, please let us know!
Pull requests are welcome too. :-)

License
-------

``django-charsleft-widget`` is released under the BSD license.
