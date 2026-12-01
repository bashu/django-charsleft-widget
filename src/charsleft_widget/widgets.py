from typing import Any

from django import forms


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

    def get_context(
        self,
        name: str,
        value: Any,
        attrs: dict[str, Any] | None,
    ) -> dict[str, Any]:
        """Add ``widget.chars_left``: characters left before ``maxlength``, or ``None`` without a limit."""  # noqa: E501
        context = super().get_context(name, value, attrs)
        widget = context["widget"]

        maxlength = widget["attrs"].get("maxlength")
        # len() counts code points, like Django's max_length validation does.
        widget["chars_left"] = (
            None if maxlength is None else int(maxlength) - len(widget["value"] or "")
        )

        return context
