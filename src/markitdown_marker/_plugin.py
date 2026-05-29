from __future__ import annotations

import os
import tempfile
from typing import Any, BinaryIO

from markitdown import (
    DocumentConverter,
    DocumentConverterResult,
    MarkItDown,
    MissingDependencyException,
    StreamInfo,
)


__plugin_interface_version__ = 1

ACCEPTED_MIME_TYPE_PREFIXES = [
    "application/pdf",
    "application/x-pdf",
]

ACCEPTED_FILE_EXTENSIONS = [".pdf"]

PRIORITY_MARKER_PDF = -1.0


def register_converters(markitdown: MarkItDown, **kwargs: Any) -> None:
    """Register the Marker-backed PDF converter ahead of built-in PDF support."""
    markitdown.register_converter(
        MarkerPdfConverter(default_options=_marker_options_from_kwargs(kwargs)),
        priority=PRIORITY_MARKER_PDF,
    )


class MarkerPdfConverter(DocumentConverter):
    """Convert PDFs with Datalab Marker and return Markdown to MarkItDown."""

    def __init__(self, *, default_options: dict[str, Any] | None = None):
        super().__init__()
        self._default_options = default_options or {}
        self._models: dict[str, Any] | None = None

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,
    ) -> bool:
        mimetype = (stream_info.mimetype or "").lower()
        extension = (stream_info.extension or "").lower()

        if extension in ACCEPTED_FILE_EXTENSIONS:
            return True

        return any(mimetype.startswith(prefix) for prefix in ACCEPTED_MIME_TYPE_PREFIXES)

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,
    ) -> DocumentConverterResult:
        marker = _load_marker()
        options = {
            **_default_marker_options(),
            **self._default_options,
            **_marker_options_from_kwargs(kwargs),
        }

        file_stream.seek(0)
        suffix = stream_info.extension or ".pdf"
        tmp_path = None

        try:
            with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
                tmp.write(file_stream.read())
                tmp_path = tmp.name

            converter = self._build_converter(marker, options)
            rendered = converter(tmp_path)
            markdown = _markdown_from_rendered(marker, rendered)

            return DocumentConverterResult(markdown=markdown)
        finally:
            if tmp_path:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass

    def _build_converter(self, marker: "_MarkerModules", options: dict[str, Any]) -> Any:
        if self._models is None:
            self._models = marker.create_model_dict()

        config = dict(options)
        config_parser = marker.ConfigParser(config)

        converter_kwargs: dict[str, Any] = {
            "artifact_dict": self._models,
            "config": config_parser.generate_config_dict(),
            "renderer": config_parser.get_renderer(),
        }

        processor_list = config_parser.get_processors()
        if processor_list is not None:
            converter_kwargs["processor_list"] = processor_list

        llm_service = config_parser.get_llm_service()
        if llm_service is not None:
            converter_kwargs["llm_service"] = llm_service

        return marker.PdfConverter(**converter_kwargs)


class _MarkerModules:
    def __init__(self, PdfConverter: Any, ConfigParser: Any, create_model_dict: Any, text_from_rendered: Any):
        self.PdfConverter = PdfConverter
        self.ConfigParser = ConfigParser
        self.create_model_dict = create_model_dict
        self.text_from_rendered = text_from_rendered


def _load_marker() -> _MarkerModules:
    try:
        from marker.config.parser import ConfigParser
        from marker.converters.pdf import PdfConverter
        from marker.models import create_model_dict
        from marker.output import text_from_rendered
    except ImportError as exc:
        raise MissingDependencyException(
            "Marker PDF support requires the optional dependency 'marker-pdf'. "
            "Install it with: pip install marker-pdf"
        ) from exc

    return _MarkerModules(
        PdfConverter=PdfConverter,
        ConfigParser=ConfigParser,
        create_model_dict=create_model_dict,
        text_from_rendered=text_from_rendered,
    )


def _default_marker_options() -> dict[str, Any]:
    return {
        "output_format": "markdown",
        "force_ocr": True,
        "redo_inline_math": True,
        "use_llm": False,
        "paginate_output": False,
        "disable_tqdm": True,
    }


def _marker_options_from_kwargs(kwargs: dict[str, Any]) -> dict[str, Any]:
    options: dict[str, Any] = {}
    for key, value in kwargs.items():
        if key.startswith("marker_"):
            options[key.removeprefix("marker_")] = value
    return options


def _markdown_from_rendered(marker: _MarkerModules, rendered: Any) -> str:
    markdown = getattr(rendered, "markdown", None)
    if isinstance(markdown, str):
        return markdown

    output = getattr(rendered, "output", None)
    if isinstance(output, str):
        return output

    text, _extension, _images = marker.text_from_rendered(rendered)
    return text
