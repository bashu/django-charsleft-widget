from collections.abc import Mapping
from typing import Any

from django import forms
from django.core.files.uploadedfile import UploadedFile
from django.utils.datastructures import MultiValueDict
from django.utils.text import normalize_newlines


class MediaMixin:
    # Relative paths: Django resolves them through the static files storage when the
    # media is rendered. Resolving them here would run at import time and fail before
    # ``collectstatic`` when manifest storage is used.
    class Media:  # pylint: disable=C1001
        css = {"screen": ("charsleft_widget/css/charsleft.min.css",)}
        js = ("charsleft_widget/js/charsleft.min.js",)


class CharsLeftArea(MediaMixin, forms.Textarea):
    """Textarea that shows how many characters are left before its ``maxlength``."""

    template_name = "charsleft_widget/textarea.html"

    def value_from_datadict(
        self,
        data: Mapping[str, Any],
        files: MultiValueDict[str, UploadedFile],
        name: str,
    ) -> Any:
        r"""Return the submitted value with ``\r\n`` and ``\r`` line breaks as ``\n``.

        Browsers count a textarea line break as one character for ``maxlength``
        but submit it as ``\r\n``, which ``max_length`` would count as two.
        """
        value = super().value_from_datadict(data, files, name)
        if isinstance(value, str):
            value = normalize_newlines(value)
        return value

    def get_context(
        self,
        name: str,
        value: Any,
        attrs: dict[str, Any] | None,
    ) -> dict[str, Any]:
        """Add ``widget.chars_left`` and ``widget.counter_id`` to the widget context.

        ``chars_left`` is the number of characters left before ``maxlength``,
        or ``None`` without a limit. ``counter_id`` is the counter element's id,
        which the textarea's ``aria-describedby`` points to, or ``None`` without
        a limit or without an id.
        """
        context = super().get_context(name, value, attrs)
        widget = context["widget"]
        widget_attrs = widget["attrs"]

        maxlength = widget_attrs.get("maxlength")
        # len() counts code points, like Django's max_length validation does; a line
        # break counts once, as in the browser and in the submitted value.
        widget["chars_left"] = (
            None
            if maxlength is None
            else int(maxlength) - len(normalize_newlines(widget["value"] or ""))
        )

        widget["counter_id"] = None
        if maxlength is not None and (field_id := widget_attrs.get("id")):
            widget["counter_id"] = f"{field_id}_charsleft"
            # Keep ids Django already set (help text, errors) first.
            described_by = widget_attrs.get("aria-describedby", "").split()
            widget_attrs["aria-describedby"] = " ".join(
                [*described_by, widget["counter_id"]],
            )

        return context
