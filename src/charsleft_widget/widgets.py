from collections.abc import Mapping
from typing import Any

from django import forms
from django.conf import settings
from django.core.files.uploadedfile import UploadedFile
from django.utils.datastructures import MultiValueDict
from django.utils.text import normalize_newlines


class MediaMixin:
    @property
    def media(self) -> forms.Media:
        # Read DEBUG on each access, not at import: readable files in development,
        # minified ones otherwise. Relative paths: Django resolves them through the
        # static files storage when the media is rendered. Resolving them here would
        # fail before ``collectstatic`` when manifest storage is used.
        suffix = "" if settings.DEBUG else ".min"
        return forms.Media(
            css={"screen": (f"charsleft_widget/css/charsleft{suffix}.css",)},
            js=(f"charsleft_widget/js/charsleft{suffix}.js",),
        )


class CharsLeftArea(MediaMixin, forms.Textarea):
    """Textarea that shows how many characters are left before its ``maxlength``."""

    template_name = "charsleft_widget/textarea.html"

    def __init__(
        self,
        attrs: dict[str, Any] | None = None,
        *,
        soft_limit: bool = False,
    ) -> None:
        """With ``soft_limit``, render the textarea without ``maxlength``.

        The browser then lets the user type past the limit; the counter goes
        negative, and the form field's ``max_length`` rejects the text on submit.
        """
        super().__init__(attrs)
        self.soft_limit = soft_limit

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
        """Add ``widget.maxlength``, ``chars_left`` and ``counter_id`` to the context.

        ``maxlength`` is the limit as an integer, or ``None`` without one; with
        ``soft_limit`` it is also removed from the textarea's attributes.
        ``chars_left`` is the number of characters left before the limit, or
        ``None`` without a limit. ``counter_id`` is the counter element's id,
        which the textarea's ``aria-describedby`` points to, or ``None`` without
        a limit or without an id.
        """
        context = super().get_context(name, value, attrs)
        widget = context["widget"]
        widget_attrs = widget["attrs"]

        maxlength = widget_attrs.get("maxlength")
        if maxlength is not None:
            maxlength = int(maxlength)
            if self.soft_limit:
                # Only this render's attributes: self.attrs stays as it is.
                del widget_attrs["maxlength"]
        widget["maxlength"] = maxlength

        # len() counts code points, like Django's max_length validation does; a line
        # break counts once, as in the browser and in the submitted value.
        widget["chars_left"] = (
            None
            if maxlength is None
            else maxlength - len(normalize_newlines(widget["value"] or ""))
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
