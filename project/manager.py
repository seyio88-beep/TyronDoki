"""Create and validate TyronDoki project folders."""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

PROJECT_FILE = "project.tdoki.json"


def _safe_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9 _-]", "", name).strip()
    if not cleaned:
        raise ValueError("Project name must contain letters or numbers.")
    return cleaned


def create_project(parent: Path, name: str) -> Path:
    parent = Path(parent).expanduser()
    if not parent.is_dir():
        raise ValueError("Choose an existing parent folder.")
    root = parent / _safe_name(name)
    root.mkdir(parents=False, exist_ok=False)
    for folder in ("characters.chrs", "backgrounds", "audio", "scripts"):
        (root / folder).mkdir()
    metadata = {
        "format": "TyronDoki Project",
        "format_version": 1,
        "name": root.name,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "renpy_target": "8"
    }
    (root / PROJECT_FILE).write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    (root / "README.txt").write_text("TyronDoki project folder. Open this folder in TyronDoki.\n", encoding="utf-8")
    return root


def open_project(path: Path) -> dict:
    root = Path(path).expanduser()
    metadata_path = root / PROJECT_FILE
    if not metadata_path.is_file():
        raise ValueError(f"No {PROJECT_FILE} found in the selected folder.")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    if metadata.get("format") != "TyronDoki Project":
        raise ValueError("This folder is not a valid TyronDoki project.")
    metadata["path"] = root
    return metadata
