# MarkItDown Marker Plugin

Marker-backed PDF converter for MarkItDown. This plugin replaces MarkItDown's built-in lightweight PDF extractor when plugins are enabled, giving scientific PDFs a conversion path with Marker's layout, table, equation, inline math, and OCR handling.

## Installation

Install the plugin from GitHub:

```bash
pip install git+https://github.com/vicenley/markitdown-marker.git
```

For the existing local `mid` environment:

```bash
/Users/vlk/.local/venvs/markitdown/bin/python -m pip install git+https://github.com/vicenley/markitdown-marker.git
```

For local development:

```bash
pip install -e .
```

## Usage

Enable MarkItDown plugins:

```bash
mid --use-plugins paper.pdf -o paper.md
```

Python:

```python
from markitdown import MarkItDown

md = MarkItDown(
    enable_plugins=True,
    marker_force_ocr=True,
    marker_redo_inline_math=True,
)
result = md.convert("paper.pdf")
print(result.markdown)
```

## Options

Pass options to `MarkItDown(...)` or `convert(..., option=value)`:

- `marker_force_ocr`: default `True`; improves math OCR and scanned/partially scanned PDFs.
- `marker_redo_inline_math`: default `True`; asks Marker to redo inline math when supported.
- `marker_use_llm`: default `False`; enables Marker's hybrid LLM mode when supported/configured.
- `marker_output_format`: default `"markdown"`.
- `marker_paginate_output`: default `False`.
- `marker_processors`: optional list of Marker processor names/classes.
- `marker_disable_tqdm`: default `True`.

The plugin imports Marker lazily. If Marker is not installed, conversion raises MarkItDown's `MissingDependencyException` with install guidance.

## Notes

Marker is a heavy dependency because it loads document AI models. The first conversion can be slow while Marker downloads and initializes its local models.

By default this plugin sets `marker_use_llm=False`, so conversion uses local Marker models and does not call an LLM service. Enabling `marker_use_llm=True` may require additional configuration and can change the data handling profile depending on the LLM service used.
