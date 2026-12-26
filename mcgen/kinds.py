"""The list of everything that can be built."""

from __future__ import annotations

from typing import Callable, NamedTuple

GROUPS = ("village", "defence", "wonders", "scenery", "monsters")


class Kind(NamedTuple):
    key: str
    group: str
    make: Callable
    biomes: tuple                      # where chance puts it; empty means anywhere


KINDS: dict[str, Kind] = {}


def kind(key: str, group: str, biomes: tuple = ()):
    def add(make):
        KINDS[key] = Kind(key, group, make, biomes)
        return make
    return add


def load() -> dict[str, Kind]:
    """All kinds, in the order of the groups."""
    from . import houses, lairs, sites  # noqa: F401  (they add themselves)
    return dict(sorted(KINDS.items(), key=lambda k: GROUPS.index(k[1].group)))
