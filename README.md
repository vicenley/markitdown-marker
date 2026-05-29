# MarkItDown Marker Plugin

Marker-backed PDF converter for MarkItDown. This plugin replaces MarkItDown's built-in lightweight PDF extractor when plugins are enabled, giving scientific PDFs a conversion path with Marker's layout, table, equation, inline math, and OCR handling.

## Installation

Install into the same Python environment that runs `markitdown` or your `mid`
alias.

If you use `pip` directly:

```bash
pip install git+https://github.com/vicenley/markitdown-marker.git
```

If you use a virtual environment:

```bash
source .venv/bin/activate
pip install git+https://github.com/vicenley/markitdown-marker.git
```

If `mid` is an alias or wrapper and you are not sure which Python environment it
uses, inspect it first:

```bash
which mid
head -n 1 "$(which mid)"
```

Then install with that Python executable. For example, on the original
development machine:

```bash
/Users/vlk/.local/venvs/markitdown/bin/python -m pip install git+https://github.com/vicenley/markitdown-marker.git
```

Verify that MarkItDown sees the plugin:

```bash
mid --list-plugins
```

You should see a plugin named `marker`.

For local development:

```bash
git clone https://github.com/vicenley/markitdown-marker.git
cd markitdown-marker
pip install -e .
```

## Usage

Enable MarkItDown plugins:

```bash
mid --use-plugins paper.pdf -o paper.md
```

The first run can take a while because Marker downloads local model weights and
initializes them. Later runs should skip the model download.

### Example

Download a scientific paper PDF and convert it to Markdown:

```bash
curl -L https://quantum-journal.org/papers/q-2023-03-20-955/pdf/ -o q-2023-03-20-955.pdf
mid --use-plugins q-2023-03-20-955.pdf -o q-2023-03-20-955.md
```

Check for extracted display equations:

```bash
grep -n '\$\$' q-2023-03-20-955.md | head
```

The output Markdown should contain LaTeX-style equations such as:

```tex
$$\frac{\mathrm{d}}{\mathrm{d}t} |\psi(t)\rangle = A(t) |\psi(t)\rangle, \quad |\psi(0)\rangle = |\psi_0\rangle, \tag{1}$$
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
