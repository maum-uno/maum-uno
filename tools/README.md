# Public Utilities (`tools/`)

Four small, constructive utilities licensed under **[GNU GPL-3.0](./LICENSE)** and designed around Python's standard library (plus `playwright` or `Pillow` only where strictly required):

| Script | Purpose | Dependencies |
| :--- | :--- | :--- |
| [`web_inspect.py`](./web_inspect.py) | Verify HTTP status, console JS errors, broken assets, selector visibility, and capture mobile/desktop screenshots. | `playwright` |
| [`image_compositor.py`](./image_compositor.py) | White-halo alpha defringing, contact shadows, and 4x supersampled micro-typography badges. | `Pillow` |
| [`pubmed_search.py`](./pubmed_search.py) | Query NCBI PubMed for peer-reviewed papers, metadata, and abstracts. | None (stdlib only) |
| [`task_guard.py`](./task_guard.py) | Protect `task.md` roadmaps against accidental >30% truncation or deletion by AI agents. | None (stdlib only) |
