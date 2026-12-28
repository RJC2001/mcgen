"""Structures from the command line: ``python -m mcgen --kind blacksmith --seed 5 forge.nbt``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .aloft import STANDS
from .animals import ANIMALS
from .events import EVENTS
from .gadgets import GADGETS
from .generator import KINDS, RANDOM, SIZES, WEARS, Config, files, generate, give_command, place_command, world_folders
from .kinds import GROUPS, SHOWN, TABS
from .lairs import LAIRS
from .paths import find_game_dir, structure_name
from .styles import STYLES


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="mcgen", description="Random structures for Minecraft's structure block.")
    for name, values in (("group", (*GROUPS, *TABS, *SHOWN)), ("kind", KINDS), ("mob", {**LAIRS, **ANIMALS}), ("biome", STYLES), ("size", SIZES), ("wear", WEARS),
                         ("cellar", ("yes", "no")), ("loot", ("yes", "no")), ("redstone", ("yes", "no")), ("stand", STANDS), ("gadget", ("no", *GADGETS, *EVENTS))):
        p.add_argument("--" + name, choices=[RANDOM, *values], default={"loot": "yes", "redstone": "yes", "gadget": "no"}.get(name, RANDOM),
                       metavar=name.upper(), help=", ".join(values))
    p.add_argument("--seed", type=int, help="the same seed and choices give the same structure")
    p.add_argument("--world", type=Path, help="folder of a world: the file goes where its structure blocks look")
    p.add_argument("--picture", type=Path, help="also draw the structure to this PNG file")
    p.add_argument("file", nargs="?", type=Path, help="the .nbt file to write")
    a = p.parse_args(argv)
    s = generate(Config(**{k: getattr(a, k) for k in ("group", "kind", "mob", "biome", "size", "wear", "cellar", "loot", "redstone", "stand", "gadget")}), a.seed)
    name = structure_name(a.file.stem if a.file else s.suggested_name()) or s.suggested_name()
    folders = world_folders(a.world) if a.world else [a.file.parent if a.file else Path()]
    for folder in folders:                 # a city comes in many files, in a folder of its own
        for key, data in files(s, name).items():
            path = a.file.with_suffix(".nbt") if a.file and not a.world and not s.parts else folder / f"{key}.nbt"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            print(path)
    if a.picture:
        from .assets import Assets, find_jars
        from .render import Mesh
        jars = find_jars(find_game_dir())
        Mesh(Assets(jars[0] if jars else None), s.scene(), s.style).draw(900, 900, -35, 30, smooth=2).save(a.picture)
    print(f"{s.config.kind} {s.config.mob} {s.config.biome} {s.config.size} {s.size} seed {s.seed}", file=sys.stderr)
    print(place_command(name, s))
    print(give_command(name, s))
    return 0
