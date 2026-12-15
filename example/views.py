from django import forms
from django.forms.fields import CharField
from django.utils.lorem_ipsum import COMMON_P
from django.views.generic import FormView

from charsleft_widget import CharsLeftArea


class TestForm(forms.Form):
    field = CharField(
        label="Textarea",
        max_length=128,
        widget=CharsLeftArea(
            attrs={
                # Tailwind classes; the in-[.charsleft-overflow] variant turns the
                # border red while the text is over the limit.
                "class": (
                    "block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                    " shadow-sm focus:border-indigo-500 focus:outline-none focus:ring-2"
                    " focus:ring-indigo-500/20 in-[.charsleft-overflow]:border-red-500"
                    " in-[.charsleft-overflow]:focus:ring-red-500/20"
                ),
            },
        ),
        initial=COMMON_P,
    )


class TestView(FormView):
    form_class = TestForm
