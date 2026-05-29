from __future__ import annotations

import io
import builtins
import sys
import types

import pytest

from markitdown import MarkItDown, MissingDependencyException, StreamInfo
from markitdown_marker._plugin import MarkerPdfConverter


def test_registers_marker_converter_before_builtin_pdf():
    md = MarkItDown(enable_plugins=False)
    from markitdown_marker import register_converters

    register_converters(md)

    converters = [registration.converter for registration in md._converters]
    assert isinstance(converters[0], MarkerPdfConverter)


def test_missing_marker_dependency_raises_markitdown_exception(monkeypatch):
    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name.startswith("marker."):
            raise ImportError(name)
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    converter = MarkerPdfConverter()

    with pytest.raises(MissingDependencyException):
        converter.convert(
            io.BytesIO(b"%PDF-1.4"),
            StreamInfo(extension=".pdf", mimetype="application/pdf"),
        )


def test_converter_passes_scientific_pdf_defaults_to_marker(monkeypatch):
    captured = {}

    class FakeRendered:
        markdown = "$$x^2$$"

    class FakeConfigParser:
        def __init__(self, config):
            captured["config"] = config

        def generate_config_dict(self):
            return {"generated": True}

        def get_renderer(self):
            return "renderer"

        def get_processors(self):
            return None

        def get_llm_service(self):
            return None

    class FakePdfConverter:
        def __init__(self, **kwargs):
            captured["converter_kwargs"] = kwargs

        def __call__(self, path):
            captured["path"] = path
            return FakeRendered()

    marker_pkg = types.ModuleType("marker")
    marker_config = types.ModuleType("marker.config")
    marker_config_parser = types.ModuleType("marker.config.parser")
    marker_converters = types.ModuleType("marker.converters")
    marker_converters_pdf = types.ModuleType("marker.converters.pdf")
    marker_models = types.ModuleType("marker.models")
    marker_output = types.ModuleType("marker.output")

    marker_config_parser.ConfigParser = FakeConfigParser
    marker_converters_pdf.PdfConverter = FakePdfConverter
    marker_models.create_model_dict = lambda: {"models": True}
    marker_output.text_from_rendered = lambda rendered: ("fallback", "md", {})

    for name, module in {
        "marker": marker_pkg,
        "marker.config": marker_config,
        "marker.config.parser": marker_config_parser,
        "marker.converters": marker_converters,
        "marker.converters.pdf": marker_converters_pdf,
        "marker.models": marker_models,
        "marker.output": marker_output,
    }.items():
        monkeypatch.setitem(sys.modules, name, module)

    converter = MarkerPdfConverter(default_options={"use_llm": True})
    result = converter.convert(
        io.BytesIO(b"%PDF-1.4"),
        StreamInfo(extension=".pdf", mimetype="application/pdf"),
        marker_force_ocr=False,
    )

    assert result.markdown == "$$x^2$$"
    assert captured["config"]["output_format"] == "markdown"
    assert captured["config"]["redo_inline_math"] is True
    assert captured["config"]["use_llm"] is True
    assert captured["config"]["force_ocr"] is False
    assert captured["converter_kwargs"]["artifact_dict"] == {"models": True}
    assert captured["converter_kwargs"]["config"] == {"generated": True}
    assert captured["converter_kwargs"]["renderer"] == "renderer"
