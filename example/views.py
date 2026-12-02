from django import forms
from django.forms.fields import CharField
from django.utils.lorem_ipsum import COMMON_P
from django.views.generic import FormView

from charsleft_widget import CharsLeftArea


class TestForm(forms.Form):
    # Starts over the limit, as after lowering a field's max_length: the text must stay
    # intact. With the soft limit the browser lets the user type past the limit; the
    # form rejects it on submit.
    field = CharField(
        max_length=128,
        widget=CharsLeftArea(soft_limit=True),
        initial=COMMON_P,
    )


class TestView(FormView):
    form_class = TestForm
