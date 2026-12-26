"""Command blocks that do something at the press of a button.

Every command looks for players by distance and works only straight up or down
from its block, so a structure may be turned or put down twice.
"""

from __future__ import annotations

import json

from . import blocks as B
from .blocks import State
from .build import LIMIT, Build

NEAR = "distance=..7"


def _snbt(value) -> str:
    return json.dumps(value, separators=(",", ":"))


def effect(name: str, seconds: int, power: int = 0) -> str:
    return f"effect give @p[{NEAR}] minecraft:{name} {seconds} {power}"


def sound(name: str, pitch: float = 1) -> str:
    return f"playsound minecraft:{name} block @a[distance=..16] ~ ~ ~ 1 {pitch}"


def prize(items) -> str:
    """One of the things, by weight, for whoever is near: ``(name, weight, count)``."""
    entries = []
    for name, weight, count in items:      # as games up to 1.21.11 have it, and as 26.3 does: each skips the other
        entries.append({"type": "minecraft:item", "name": "minecraft:" + name, "weight": weight,
                        "functions": [{"function": "minecraft:set_count", "count": count}],
                        "modifier": {"type": "minecraft:set_count", "count": count}})
    return f"loot give @p[{NEAR}] loot " + _snbt({"pools": [{"rolls": 1, "entries": entries}]})


PAY = f"clear @p[{NEAR}] minecraft:emerald 1"
GIFTS = (("bread", 6, 4), ("cookie", 6, 8), ("apple", 6, 3), ("arrow", 5, 16), ("iron_ingot", 5, 3), ("gold_ingot", 4, 3), ("lapis_lazuli", 4, 6),
         ("experience_bottle", 4, 5), ("ender_pearl", 3, 2), ("golden_apple", 2, 1), ("name_tag", 2, 1), ("diamond", 2, 1), ("saddle", 1, 1))
ROCKET = ("summon minecraft:firework_rocket ~ ~5 ~ {LifeTime:22,FireworksItem:{id:\"minecraft:firework_rocket\",count:1,components:{\"minecraft:fireworks\":"
          "{flight_duration:1b,explosions:[{shape:\"%s\",colors:[I;%d,%d],fade_colors:[I;%d],has_trail:1b,has_twinkle:1b}]}}}}")
# The key that names a condition or a function was "condition" or "function" up to 1.21.11 and is "type" in 26.3; each game skips the other.
RAINING = '{"condition":"minecraft:weather_check","type":"minecraft:weather_check","raining":%s}'

# What a post by the building can do: what is written on it, a sign, and the commands one after another;
# one that starts with "?" runs only if the one before it did something.
GADGETS: dict[str, tuple] = {
    "heal": ("effect.minecraft.instant_health", "\u2764", (effect("instant_health", 1, 3), effect("saturation", 2, 4))),
    "speed": ("effect.minecraft.speed", "\u00bb\u00bb\u00bb", (effect("speed", 120, 2),)),
    "jump": ("effect.minecraft.jump_boost", "\u21d1", (effect("jump_boost", 120, 3), effect("slow_falling", 120))),
    "night_eyes": ("effect.minecraft.night_vision", "\u263c", (effect("night_vision", 300),)),
    "gills": ("effect.minecraft.water_breathing", "\u2248", (effect("water_breathing", 300), effect("dolphins_grace", 300))),
    "unseen": ("effect.minecraft.invisibility", "?", (effect("invisibility", 120),)),
    "float": ("effect.minecraft.levitation", "\u2191", (effect("levitation", 5, 1), effect("slow_falling", 25))),
    "day_night": ("item.minecraft.clock", "\u2600 / \u263d", ("time add 12000", sound("block.bell.use"))),
    "weather": ("soundCategory.weather", "\u2600 / \u2602", (f"execute if predicate {RAINING % 'false'} run weather rain",
                                                          f"execute if predicate {RAINING % 'true'} run weather clear")),
    "fireworks": ("item.minecraft.firework_rocket", "\u2605", (ROCKET % ("large_ball", 16711680, 16776960, 16777215), ROCKET % ("star", 65535, 255, 16777215),
                                                               ROCKET % ("burst", 65280, 16711935, 16777215))),
    "gift": ("item.minecraft.emerald", "1 \u2192 ?", (PAY, "?" + prize(GIFTS), "?" + sound("entity.player.levelup"))),
    "music": ("soundCategory.music", "\u266b", ("stopsound @a[distance=..24] record", "playsound minecraft:music_disc.cat record @a[distance=..24] ~ ~ ~ 2")),
    "guard": ("entity.minecraft.iron_golem", "\u2694", ("execute unless entity @e[type=minecraft:iron_golem,distance=..24] run summon minecraft:iron_golem ~ ~4 ~",)),
}


# ---------------------------------------------------------------------------
# the pieces
# ---------------------------------------------------------------------------
def command(b: Build, x, y, z, text: str, facing: str = "down", chain: bool = False) -> None:
    """A block with a command; a chained one follows the block that looks at it."""
    needs, text = text.startswith("?"), text.lstrip("?")
    b.set(x, y, z, State(("chain_" if chain else "") + "command_block", (("conditional", str(needs).lower()), ("facing", facing))))
    b.data[x, y, z] = {"id": "minecraft:command_block", "Command": text, "auto": chain, "powered": False, "conditionMet": False,
                       "TrackOutput": False, "UpdateLastExecution": True}
    b.fixed.add((x, y, z))


def commands(b: Build, x, y, z, texts) -> None:
    """Commands one below another; the uppermost waits for power."""
    for i, text in enumerate(texts):
        command(b, x, y - i, z, text, "down", i > 0)


def label(b: Build, x, y, z, text: str, mark: str = "", facing: str = "", colour: str = "black") -> None:
    """A sign on a wall that looks ``facing``, or a standing one towards the south; the game puts it in the player's language."""
    wood = b.style.floor if b.style.floor in B.WOODS else "oak"
    b.set(x, y, z, State(wood + ("_wall_sign" if facing else "_sign"), (("facing", facing),) if facing else (("rotation", "0"),)))
    lines = ["", {"translate": text} if "." in text else text, mark, ""] if text else ["", mark, "", ""]
    side = lambda rows: {"messages": [json.dumps(r) for r in rows], "color": colour, "has_glowing_text": False}  # noqa: E731
    b.data[x, y, z] = {"id": "minecraft:sign", "front_text": side(lines), "back_text": side(["", "", "", ""]), "is_waxed": True}
    b.fixed.add((x, y, z))


def button(b: Build, x, y, z, face: str = "wall", facing: str = "south", stuff: str = "") -> None:
    b.set(x, y, z, State((stuff or "stone") + "_button", (("face", face), ("facing", facing), ("powered", "false"))))
    b.fixed.add((x, y, z))


def desk(b: Build, x, y, z, text: str, mark: str, texts, top: str = "") -> None:
    """A piece of a counter by a north wall: a button on it, a sign above and the commands under the floor."""
    b.set(x, y, z, top or solid(b))
    b.fixed.add((x, y, z))
    commands(b, x, y - 1, z, texts)
    button(b, x, y + 1, z, "floor", "north")
    label(b, x, y + 2, z, text, mark, "south")


def pillar(b: Build, x, y, z, text: str, mark: str, texts) -> None:
    """A stone with a button and a sign on the ground at ``y``, the commands under it."""
    commands(b, x, y, z, texts)
    b.set(x, y + 1, z, solid(b))
    b.fixed |= {(x, y + 1, z), (x, y, z + 1)}
    button(b, x, y + 1, z + 1)
    label(b, x, y + 2, z, text, mark)


def solid(b: Build) -> str:
    """A block of the biome that carries power."""
    for stuff in (b.style.trim, b.style.stone, b.style.base):
        name = B.full(stuff)
        if name in B.WITH_STAIRS or name.endswith("_planks"):
            return name
    return "stone_bricks"


# ---------------------------------------------------------------------------
# a post by any building
# ---------------------------------------------------------------------------
_LIVE = ("redstone", "piston", "observer", "comparator", "repeater", "rail", "daylight", "hopper", "dispenser", "dropper", "lever", "tripwire",
         "_plate", "target", "note_block", "command_block", "_button")
_WET = ("water", "bubble_column", "kelp", "seagrass", "lava")


def _spot(b: Build, deep: int, land: bool) -> tuple | None:
    """Where one can come to a post: solid below, air above it and in front, open to the sky if it can be."""
    x0, y0, z0, x1, y1, z1 = b.bounds()
    if y1 - min(y0, 1 - deep) >= LIMIT:
        return None
    entry = getattr(b, "entry", None)
    clear = lambda x, y, z: (n := b.get(x, y, z).name) == "air" or n in B.PLANTS or n == "snow"  # noqa: E731
    live = [p for p, s in b.cells.items() if any(w in s.name for w in _LIVE) and s.name != "tripwire_hook"]
    wet = {p for p, s in b.cells.items() if s.name in _WET}
    tops: dict[tuple, int] = {}
    for x, y, z in (p for p, s in b.cells.items() if s != B.AIR):
        tops[x, z] = max(y, tops.get((x, z), y))
    best = None
    for (x, y, z), s in b.cells.items():
        if not (B.is_full(s.name) or s.name == "dirt_path") or (x, y, z) in b.data or (x, y, z) in b.fixed or s.name in B.FALLING and (x, y - 1, z) in b.cells and b.empty(x, y - 1, z):
            continue
        if not (clear(x, y + 1, z) and clear(x, y + 2, z) and clear(x, y + 1, z + 1) and clear(x, y + 2, z + 1)):
            continue
        if z == z1 and z1 - z0 >= LIMIT - 1 or not land and y < 0:            # below that is the water
            continue
        front = b.get(x, y, z + 1).name
        if (x, y, z + 1) not in b.cells and not (land and y == 0) or (x, y, z + 1) in b.cells and not (B.is_full(front) or front in ("dirt_path", "farmland")):
            continue
        if s.name.endswith("_leaves") or front.endswith("_leaves") or any(
                (x, y - i, z) in b.cells and not B.is_full(b.get(x, y - i, z).name) or (x, y - i, z) in b.data or
                (x, y - i, z) not in b.cells and not land for i in range(1, deep)):
            continue
        if any((x + dx, y + h, z + dz) in wet for dx in (-1, 0, 1) for dz in (-1, 0, 1, 2) for h in (0, 1, 2)):
            continue
        if any(abs(p[0] - x) <= 2 and abs(p[1] - y) <= 3 and abs(p[2] - z) <= 2 for p in live) or any(e[0][0] == x and e[0][2] in (z, z + 1) for e in b.entities):
            continue
        path = entry is not None and abs(x - entry[0]) <= 1 and z >= entry[1] - 1
        cost = (6 * (tops[x, z] > y + 2) + 5 * path + abs(y) * 1.5 + (z1 - z) * .5 + abs(x - (entry[0] if entry else (x0 + x1) / 2)) * .4
                + 2 * (s.name == "dirt_path"))
        if best is None or cost < best[0]:
            best = cost, (x, y, z)
    if best:
        return best[1]
    if land and z1 - z0 < LIMIT - 2:       # no room: a step of its own in front
        x = entry[0] + 2 if entry and entry[0] + 2 <= x1 else (x0 + x1) // 2
        b.set(x, 0, z1 + 2, b.style.path if B.is_full(b.style.path) else b.style.ground)
        return x, 0, z1 + 1
    return None


def post(b: Build, what: str, land: bool) -> bool:
    """Puts a post with the gadget by the building; tells whether there was room."""
    text, mark, texts = GADGETS[what]
    spot = _spot(b, len(texts), land)
    if spot is None:
        return False
    x, y, z = spot
    for dz in (0, 1):                      # tall plants go as a whole
        for dy in (1, 2, 3):
            if dy < 3 or b.get(x, y + dy, z + dz).name in B.PLANTS:
                b.set(x, y + dy, z + dz, "air")
    pillar(b, x, y, z, text, mark, texts)
    return True
