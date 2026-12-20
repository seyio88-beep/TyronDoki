"""Utilities for the folder-based .chr character format."""
import json
import re
from pathlib import Path


def create_character(library: Path, name: str, character_id: str | None = None) -> Path:
    library = Path(library)
    library.mkdir(parents=True, exist_ok=True)
    safe_id = character_id or re.sub(r"[^a-z0-9_-]", "", name.lower().replace(" ", "_"))
    if not safe_id:
        raise ValueError("A character ID is required.")
    folder = library / f"{safe_id}.chr"
    folder.mkdir(exist_ok=False)
    for child in ("sprites", "expressions", "sounds"):
        (folder / child).mkdir()
    data = {
        "format": "TyronDoki Character",
        "version": 1,
        "name": name,
        "id": safe_id,
        "enabled": True,
        "color": "#FF8FB1",
        "default_expression": "normal"
    }
    (folder / "character.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return folder


def load_character(folder: Path) -> dict:
    folder = Path(folder)
    if folder.suffix != ".chr" or not folder.is_dir():
        raise ValueError("Select a .chr character folder.")
    config = folder / "character.json"
    if not config.is_file():
        raise ValueError("The .chr folder is missing character.json.")
    data = json.loads(config.read_text(encoding="utf-8"))
    if data.get("format") != "TyronDoki Character":
        raise ValueError("Unrecognized character format.")
    return data
