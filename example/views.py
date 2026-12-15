from django import forms
from django.forms.fields import CharField
from django.utils.lorem_ipsum import COMMON_P
from django.views.generic import FormView

from charsleft_widget import CharsLeftArea


class TestForm(forms.Form):
    field = CharField(max_length=128, widget=CharsLeftArea, initial=COMMON_P)


class TestView(FormView):
    form_class = TestForm
