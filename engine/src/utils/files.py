import json
from pathlib import Path
from typing import Any

# ---------- Generic helpers ----------


def read_text(path: str | Path) -> str:
    """Read any text file and return its contents."""
    path = Path(path)
    return path.read_text(encoding="utf-8")


def write_text(path: str | Path, content: str) -> None:
    """Write plain text to a file (overwrites if exists)."""
    path = Path(path)
    path.write_text(content, encoding="utf-8")


# ---------- Markdown ----------


def read_markdown(path: str | Path) -> str:
    """Read a Markdown (.md) file."""
    return read_text(path)


def write_markdown(path: str | Path, content: str) -> None:
    """Write text to a Markdown (.md) file."""
    write_text(path, content)


# ---------- HTML ----------


def read_html(path: str | Path) -> str:
    """Read an HTML (.html) file."""
    return read_text(path)


def write_html(path: str | Path, content: str) -> None:
    """Write HTML content to file."""
    write_text(path, content)


# ---------- JSON ----------


def read_json(path: str | Path) -> Any:
    """Read JSON and return the parsed Python object."""
    path = Path(path)
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: str | Path, data: Any, indent: int = 4) -> None:
    """Write Python object as JSON."""
    path = Path(path)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=indent)
