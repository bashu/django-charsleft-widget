import importlib
import re
from pathlib import Path
from typing import Any

from django import forms
from django.core.management import call_command
from django.forms import Textarea
from django.forms.renderers import DjangoTemplates
from django.http import HttpRequest

import pytest
from pytest_django import Settings
from pytest_django.asserts import assertHTMLEqual

from charsleft_widget import widgets
from charsleft_widget.widgets import CharsLeftArea

MANIFEST_STORAGE = {
    "BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage",
}


class RecordingRenderer(DjangoTemplates):
    def __init__(self) -> None:
        super().__init__()
        self.template_names: list[str] = []

    def render(
        self,
        template_name: str,
        context: dict[str, Any],
        request: HttpRequest | None = None,
    ) -> str:
        self.template_names.append(template_name)
        return super().render(template_name, context, request)


@pytest.mark.parametrize(
    ("value", "maxlength", "expected_content", "expected_current", "expected_class"),
    [
        pytest.param("test", 10, "test", 6, "charsleft", id="value"),
        pytest.param("<b>", 10, "&lt;b&gt;", 7, "charsleft", id="escaped"),
        pytest.param(None, 5, "", 5, "charsleft", id="none"),
        pytest.param(
            "x" * 20,
            10,
            "x" * 20,
            -10,
            "charsleft charsleft-overflow",
            id="over-limit",
        ),
    ],
)
def test_render(
    value: str | None,
    maxlength: int,
    expected_content: str,
    expected_current: int,
    expected_class: str,
) -> None:
    html = CharsLeftArea().render(
        "field",
        value,
        {"id": "id_field", "maxlength": maxlength},
    )

    assertHTMLEqual(
        html,
        f'<div class="{expected_class}" data-charsleft-field="field" data-maxlength="{maxlength}">'  # noqa: E501
        f'<textarea name="field" cols="40" rows="10" id="id_field" maxlength="{maxlength}" aria-describedby="id_field_charsleft">\n{expected_content}</textarea>'  # noqa: E501
        f'<span class="count" id="id_field_charsleft"><span class="current">{expected_current}</span> characters remaining</span>'  # noqa: E501
        "</div>",
    )


@pytest.mark.parametrize(
    ("value", "expected_current", "expected_class"),
    [
        pytest.param("test", 6, "charsleft", id="value"),
        pytest.param("x" * 12, -2, "charsleft charsleft-overflow", id="over-limit"),
    ],
)
def test_render_soft_limit(
    value: str,
    expected_current: int,
    expected_class: str,
) -> None:
    html = CharsLeftArea(soft_limit=True).render(
        "field",
        value,
        {"id": "id_field", "maxlength": 10},
    )

    assertHTMLEqual(
        html,
        f'<div class="{expected_class}" data-charsleft-field="field" data-maxlength="10">'  # noqa: E501
        f'<textarea name="field" cols="40" rows="10" id="id_field" aria-describedby="id_field_charsleft">\n{value}</textarea>'  # noqa: E501
        f'<span class="count" id="id_field_charsleft"><span class="current">{expected_current}</span> characters remaining</span>'  # noqa: E501
        "</div>",
    )


def test_render_soft_limit_keeps_widget_attrs() -> None:
    widget = CharsLeftArea({"maxlength": 10}, soft_limit=True)

    widget.render("field", "test")

    assert widget.attrs == {"cols": "40", "rows": "10", "maxlength": 10}


def test_render_without_id_has_no_counter_link() -> None:
    html = CharsLeftArea().render("field", "test", {"maxlength": 10})

    assert " id=" not in html
    assert "aria-describedby" not in html


def test_render_in_form_keeps_help_text_link() -> None:
    class Form(forms.Form):
        field = forms.CharField(max_length=10, help_text="Help", widget=CharsLeftArea)

    html = f"{Form()['field']}"

    assert 'aria-describedby="id_field_helptext id_field_charsleft"' in html
    assert 'id="id_field_charsleft"' in html


def test_render_without_maxlength_is_plain_textarea() -> None:
    html = CharsLeftArea().render("field", "test", {"id": "id_field"})

    assertHTMLEqual(html, Textarea().render("field", "test", {"id": "id_field"}))


def test_import_before_collectstatic(settings: Settings, tmp_path: Path) -> None:
    """With manifest storage and no manifest yet, even ``collectstatic`` must be able to start."""  # noqa: E501
    settings.DEBUG = False
    settings.STATIC_ROOT = tmp_path
    settings.STORAGES = {**settings.STORAGES, "staticfiles": MANIFEST_STORAGE}

    importlib.reload(widgets)


@pytest.mark.parametrize(
    ("debug", "suffix"),
    [
        pytest.param(True, "", id="debug"),
        pytest.param(False, ".min", id="production"),
    ],
)
def test_media_urls(settings: Settings, debug: bool, suffix: str) -> None:  # noqa: FBT001
    settings.DEBUG = debug

    media = f"{CharsLeftArea().media}"

    assert (
        f'<link href="/static/charsleft_widget/css/charsleft{suffix}.css" media="screen"'  # noqa: E501
        in media
    )
    assert f'<script src="/static/charsleft_widget/js/charsleft{suffix}.js">' in media


def test_media_urls_with_manifest_storage(settings: Settings, tmp_path: Path) -> None:
    settings.DEBUG = False
    settings.STATIC_ROOT = tmp_path
    settings.STORAGES = {**settings.STORAGES, "staticfiles": MANIFEST_STORAGE}
    call_command("collectstatic", interactive=False, verbosity=0)

    media = f"{CharsLeftArea().media}"

    assert re.search(
        r'href="/static/charsleft_widget/css/charsleft\.min\.[0-9a-f]{12}\.css" media="screen"',  # noqa: E501
        media,
    )
    assert re.search(
        r'src="/static/charsleft_widget/js/charsleft\.min\.[0-9a-f]{12}\.js"',
        media,
    )


def test_render_uses_given_renderer() -> None:
    renderer = RecordingRenderer()

    CharsLeftArea().render("field", "test", {"maxlength": 10}, renderer=renderer)

    assert "charsleft_widget/textarea.html" in renderer.template_names


def test_render_uses_project_template_override(
    settings: Settings,
    tmp_path: Path,
) -> None:
    template_path = tmp_path / "charsleft_widget" / "textarea.html"
    template_path.parent.mkdir()
    template_path.write_text(
        "{{ widget.name }}={{ widget.value }}/{{ widget.chars_left }}/{{ widget.counter_id }}/{{ widget.maxlength }}",  # noqa: E501
    )
    settings.TEMPLATES = [{**settings.TEMPLATES[0], "DIRS": [tmp_path]}]
    settings.FORM_RENDERER = "django.forms.renderers.TemplatesSetting"

    html = CharsLeftArea().render("field", "test", {"id": "id_field", "maxlength": 10})

    assert html == "field=test/6/id_field_charsleft/10"


class LimitForm(forms.Form):
    field = forms.CharField(max_length=5, widget=CharsLeftArea)


def test_line_break_at_limit_is_valid() -> None:
    form = LimitForm({"field": "ab\r\ncd"})

    assert form.is_valid()
    assert form.cleaned_data["field"] == "ab\ncd"


def test_line_break_over_limit_counts_once() -> None:
    form = LimitForm({"field": "ab\r\ncde"})

    assert not form.is_valid()
    assert "(it has 6)" in form.errors["field"][0]


def test_render_counts_line_break_once() -> None:
    html = CharsLeftArea().render("field", "ab\r\ncd", {"maxlength": 10})

    assert '<span class="current">5</span>' in html
