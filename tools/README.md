# Public Utilities (`tools/`)

Four small, constructive utilities licensed under **[GNU GPL-3.0](./LICENSE)** and designed around Python's standard library (plus `playwright` or `Pillow` only where strictly required):

| Script | Purpose | Dependencies |
| :--- | :--- | :--- |
| [`web_inspect.py`](./web_inspect.py) | Verify HTTP status, console JS errors, broken assets, selector visibility, and capture mobile/desktop screenshots. | `playwright` |
| [`image_compositor.py`](./image_compositor.py) | White-halo alpha defringing, contact shadows, and 4x supersampled micro-typography badges. | `Pillow` |
| [`pubmed_search.py`](./pubmed_search.py) | Query NCBI PubMed for peer-reviewed papers, metadata, and abstracts. | None (stdlib only) |
| [`task_guard.py`](./task_guard.py) | Protect `task.md` roadmaps against accidental >30% truncation or deletion by AI agents. | None (stdlib only) |

## Quick start

Zero-dependency tools work immediately with Python 3.10+:

```bash
# 1. Check task.md integrity across a workspace (30% deletion guard)
python tools/task_guard.py . --check

# 2. Search PubMed for peer-reviewed studies
python tools/pubmed_search.py "microplastics water filtration" -c 3
```

Optional dependencies for visual QA and image compositing:

```bash
pip install -r requirements.txt
playwright install chromium

# 3. Inspect a web page (HTTP status, JS console errors, mobile screenshot)
python tools/web_inspect.py https://example.com --mobile

# 4. Run image compositor self-test or defringe a cutout
python tools/image_compositor.py --test-suite
python tools/image_compositor.py --defringe input.png -o output.webp --erode 2
```

## Tests

```bash
python -m unittest discover -s tests -v
```
