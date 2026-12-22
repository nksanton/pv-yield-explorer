"""Bundle the shared Python code into the standalone Colab notebook."""

import json
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    notebook_path = root / "pv_yield_explorer.ipynb"
    notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
    core_cell = next(cell for cell in notebook["cells"] if cell.get("id") == "pv-core")
    core_source = (root / "pv_yield" / "core.py").read_text(encoding="utf-8")
    generated_comment = "# Bundled from pv_yield/core.py. Run python tools/sync_notebook.py after changes.\n"
    core_cell["source"] = (generated_comment + core_source).splitlines(keepends=True)
    core_cell["execution_count"] = None
    core_cell["outputs"] = []
    notebook_path.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
