"""Folders of the program and of the game, and small JSON files."""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path


def app_data_dir() -> Path:
    override = os.environ.get("MCGEN_DATA_DIR")
    if override:
        return Path(override)
    if sys.platform == "win32" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / "mcgen"
    return Path.home() / ".local" / "share" / "mcgen"


def system_language() -> str:
    """The language of a first start, as the installer picks it: Polish on a Polish Windows, else English."""
    if sys.platform == "win32":
        import ctypes
        polish = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x15
    else:
        polish = os.environ.get("LANG", "").startswith("pl")
    return "pl" if polish else "en"


def settings_path() -> Path:
    return app_data_dir() / "settings.json"


def load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save_json(path, data) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def find_game_dir() -> Path | None:
    """The folder of the game with its versions and worlds."""
    home = Path.home()
    places = [Path(os.environ["APPDATA"]) / ".minecraft"] if os.environ.get("APPDATA") else []
    places += [home / ".minecraft", home / "Library" / "Application Support" / "minecraft"]
    return next((p for p in places if (p / "versions").is_dir() or (p / "saves").is_dir()), None)


def worlds(game: Path | None) -> list[Path]:
    """Worlds of the game, the one played last first."""
    saves = game / "saves" if game else None
    if saves is None or not saves.is_dir():
        return []
    found = [p for p in saves.iterdir() if (p / "level.dat").is_file()]
    return sorted(found, key=lambda p: (p / "level.dat").stat().st_mtime, reverse=True)


_POLISH = str.maketrans("ąćęłńóśźż", "acelnoszz")


def structure_name(text: str) -> str:
    """The text as a name the structure block takes: small letters, digits, ``_``, ``-`` and ``.``."""
    text = text.strip().lower().translate(_POLISH)
    if text.endswith(".nbt"):
        text = text[:-4]
    return re.sub(r"[^a-z0-9_.-]+", "_", text).strip("_.")[:60]
