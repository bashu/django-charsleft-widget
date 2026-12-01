from django import forms
from django.forms.fields import CharField
from django.views.generic import FormView

from charsleft_widget import CharsLeftArea


class TestForm(forms.Form):
    field = CharField(max_length=128, widget=CharsLeftArea)
    # Starts over the limit, as after lowering a field's max_length: the text must stay
    # intact.
    overflow = CharField(
        max_length=10,
        widget=CharsLeftArea,
        initial="This text is over the limit",
    )


class TestView(FormView):
    form_class = TestForm
