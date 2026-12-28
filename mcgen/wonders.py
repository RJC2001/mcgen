"""Buildings to play with: buttons, command blocks and redstone behind the walls."""

from __future__ import annotations

import json
import math

from . import blocks as B
from .build import Build
from .gadgets import GADGETS, PAY, ROCKET, button, command, desk, effect, label, pillar, prize, sound
from .kinds import kind
from .parts import cone, furnish, house, surroundings
from .shapes import shell, sign

CHANCE = 'execute if predicate {"condition":"minecraft:random_chance","type":"minecraft:random_chance","chance":%s} run '
PRANK = ("", "???", (sound("entity.witch.celebrate"), CHANCE % .3 + effect("levitation", 4, 1), CHANCE % .3 + effect("blindness", 6),
                     CHANCE % .3 + effect("slowness", 10, 3), CHANCE % .3 + "summon minecraft:chicken ~ ~6 ~", CHANCE % .3 + effect("glowing", 30)))


def _size(share: float) -> str:
    return f"attribute @p[distance=..7] minecraft:scale base set {share}"


def _bare_wall(b: Build, x0, x1, y0, y1, z) -> None:
    """No windows here, nor what hung by them."""
    for x in range(x0, x1 + 1):
        for y in range(y0 - 1, y1 + 1):
            if b.get(x, y, z - 1).name.endswith("_trapdoor"):
                b.drop(x, y, z - 1)
            if y >= y0 and not B.is_full(b.get(x, y, z).name) or b.get(x, y, z).name == b.style.glass:
                b.set(x, y, z, b.mix(b.style.wall))


@kind("magic_hut")
def magic_hut(b: Build) -> None:
    """A wizard's counter: every button works a spell on whoever stands there."""
    w, d = b.pick((8, 7), (12, 8), (16, 10))
    room = house(b, 0, 0, w, d, 1, 4, b.rng.choice(("hip", "front")) if not b.style.flat else "flat")[0]
    spells = b.rng.sample([GADGETS[k] for k in ("heal", "speed", "jump", "night_eyes", "gills", "unseen", "float")], b.pick(3, 5, 7))
    spells.append(PRANK)
    if b.size != "small":
        spells += [("attribute.name.scale", mark, (_size(share), sound("block.beacon.power_select"))) for mark, share in
                   (("\u00d7 \u00bd", .5), ("\u00d7 1", 1), ("\u00d7 2", 2))[:3]]
    left = (w - len(spells)) // 2 + 1
    _bare_wall(b, 1, w - 1, 2, 5, 0)
    for i, (text, mark, texts) in enumerate(spells):
        desk(b, left + i, 2, 1, text, mark, texts)
    for x in range(1, w):
        room.keep(x, 1), room.keep(x, 2), room.keep(x, 3)
    furnish(room, ["brewing_stand", "enchanting_table", "shelf", "cauldron", "chest:village/village_temple", "shelf", "amethyst_block", "lectern", "shelves",
                   "ender_chest", "plant:crimson_fungus"][:b.pick(4, 7, 11)] + ["lamp"])
    b.set(w // 2, b.top + 1, d // 2, "amethyst_cluster[facing=up]") if B.is_full(b.get(w // 2, b.top, d // 2).name) else None
    surroundings(b, 2, trees=1)


@kind("weather_tower")
def weather_tower(b: Build) -> None:
    """A tower whose top room makes day, night, sun, rain and storms."""
    floors = b.pick(2, 3, 5)
    rooms = house(b, 0, 0, 8, 8, floors, 3, "hip" if not b.style.flat else "flat", stone_first=True)
    top = rooms[-1]
    _bare_wall(b, 1, 7, top.y, top.y + 2, 0)
    clock, sky = "item.minecraft.clock", "soundCategory.weather"
    for i, (text, mark, order) in enumerate(((clock, "\u2600", "time set day"), (clock, "\u263d", "time set night"), (sky, "\u2600", "weather clear"),
                                             (sky, "\u2602", "weather rain"), (sky, "\u26a1", "weather thunder"))):
        desk(b, 2 + i, top.y, 1, text, mark, (order,))
        top.keep(2 + i, 1), top.keep(2 + i, 2)
    furnish(top, ["lamp", "lectern", "chest:village/village_cartographer"])
    for room in rooms[:-1]:
        furnish(room, b.rng.sample(["shelf", "table", "barrel:village/village_plains_house", "plant", "loom", "cartography_table", "bed", "shelves"], 5) + ["lamp"])
    b.set(4, max(y for x, y, z in b.cells if (x, z) == (4, 4) and not b.empty(x, y, z)) + 1, 4, "lightning_rod[facing=up]")
    surroundings(b, 2, trees=1)


@kind("teleport_tower")
def teleport_tower(b: Build) -> None:
    """Rooms one above another without any stairs: buttons send whoever stands there up or down."""
    st = b.style
    high, deep = b.pick(9, 10, 13), 7
    wall = b.aged(st.stone)
    stops = [0, high] if b.size == "small" else [-deep, 0, high]
    if b.size != "small":
        b.fill(-4, -deep - 1, -4, 4, -1, 4, wall)
    b.fill(-4, 0, -4, 4, 0, 4, B.full(st.base))
    for y in range(6, high):               # the shaft that carries the upper room
        b.fill(-2, y, -2, 2, y, 2, wall)
        b.fill(-1, y, -1, 1, y, 1, "air")
        for x, z in ((0, 2), (0, -2), (2, 0), (-2, 0)):
            b.set(x, y, z, "purple_stained_glass")
    for y in stops:
        b.fill(-4, y - 1, -4, 4, y - 1, 4, wall, keep=y == 0) if y else None
        room = shell(b, -4, y, -4, 4, y + 5, 4, wall, B.full(st.floor), B.full(st.floor))
        if y >= 0:
            for x, z in ((-4, 0), (4, 0), *(((0, 4),) if y else ())):
                b.fill(x, y + 2, z - (x != 0), x, y + 3, z + (x != 0), st.glass)
        for x, way, mark, goal in ((-1, "gui.up", "\u2191", [s for s in stops if s > y][:1]), (1, "gui.down", "\u2193", [s for s in stops if s < y][-1:])):
            if goal:
                desk(b, x, y + 1, -3, way, mark, (f"execute as @p[distance=..3.4] at @s run tp @s ~ ~{goal[0] - y} ~", sound("entity.enderman.teleport")))
        if y >= 0:
            for x in (-4, 4):
                b.fill(x, y + 1, -4, x, y + 5, -4, b.post()), b.fill(x, y + 1, 4, x, y + 5, 4, b.post())
        b.lamp(0, y + 4, 0, hanging=True)
        for x in (-3, 3):                  # only the corners of the back are used: whoever arrives needs room
            b.set(x, y + 1, -3, "bookshelf"), b.set(x, y + 2, -3, "bookshelf")
        room.keep(0, 0)
    if stops[0] < 0:
        b.chest(-3, 1 - deep, 3, "north", "stronghold_corridor"), b.chest(3, 1 - deep, 3, "north", "simple_dungeon"), b.set(0, 1 - deep, 3, "gold_block")
    b.chest(3, high + 1, 3, "north", "end_city_treasure" if b.size == "large" else "village/village_cartographer")
    b.door(0, 1, 4)
    b.torch(-1, 3, 5, "south"), b.torch(1, 3, 5, "south")
    cone(b, 0, 0, 4, high + 6, st.roof, st.trim, 1.2 if b.size == "small" else .6)
    b.entry = (0, 5)
    surroundings(b, 2, trees=1)


WHEEL = (("diamond", 2, 2), ("emerald", 7, 3), ("golden_apple", 4, 1), ("cake", 5, 1), ("ender_pearl", 5, 3), ("experience_bottle", 6, 8), ("netherite_scrap", 1, 1),
         ("rotten_flesh", 7, 2), ("dead_bush", 7, 1), ("poisonous_potato", 6, 1), ("cooked_beef", 7, 5), ("iron_ingot", 7, 6), ("trident", 1, 1))


@kind("fortune_wheel")
def fortune_wheel(b: Build) -> None:
    """An emerald for a turn of the wheel."""
    st = b.style
    r = b.pick(4, 6, 9)
    cy, parts = r + 3, b.pick(8, 12, 16)
    dyes = ["red", "yellow", "lime", "light_blue", "purple", "orange", "white", "magenta"]
    turn = b.rng.random() * 6.28
    for x in range(-r - 1, r + 2):
        for y in range(cy - r - 1, cy + r + 2):
            far = math.hypot(x, y - cy)
            if far <= r + .3:
                part = int(((math.atan2(y - cy, x) + turn) % (2 * math.pi)) / (2 * math.pi) * parts)
                b.set(x, y, 0, "gold_block" if far < 1.2 else B.full(st.trim) if far > r - .7 else dyes[part % 8] + "_concrete")
                b.set(x, y, -1, B.full(st.floor))
    for i in range(b.pick(4, 8, 8)):       # lights on the rim
        a = i * 2 * math.pi / b.pick(4, 8, 8) + math.pi / 4
        x, y = round(math.cos(a) * r), cy + round(math.sin(a) * r)
        if (x, y, 0) in b.cells:
            b.set(x, y, 0, "ochre_froglight[axis=z]")
    for s in (-1, 1):                      # the frame behind it
        for y in range(1, cy + 1):
            b.set(s * round((cy - y) * .6), y, -2, b.post())
    b.fill(-r, 0, -3, r, 0, 4, B.full(st.base))
    b.set(0, cy, -2, b.post("z")), b.set(0, cy + r, 1, "red_concrete"), b.set(0, cy + r + 1, 1, "red_concrete"), b.set(0, cy + r + 1, 0, B.full(st.trim))
    pillar(b, 0, 0, 3, "item.minecraft.emerald", "1 \u2192 ?", (
        PAY, "?" + prize(WHEEL), "?" + sound("entity.player.levelup"), "?" + ROCKET.replace("~5", "~8") % ("star", 16711680, 16776960, 16777215)))
    for x in (-r, r):
        b.fill(x, 1, 3, x, 2, 3, b.fence()), b.lamp(x, 3, 3)
    b.entry = (0, 5)
    surroundings(b, 2)


def _fighter(name: str, tag: str, hand: str = "", table: str = "", **more) -> str:
    tags = {"Tags": ["mcgen_wave", tag], "PersistenceRequired": True, **more}
    if hand:                               # the older and the newer way to say it
        item = {"id": "minecraft:" + hand, "count": 1}
        tags |= {"HandItems": [item, {}], "equipment": {"mainhand": item}}
    if table:
        tags |= {"DeathLootTable": "minecraft:chests/" + table, "Glowing": True}
    return f"summon minecraft:{name} ~ ~2 ~ " + json.dumps(tags, separators=(",", ":"))


@kind("arena")
def arena(b: Build) -> None:
    """A ring where each button lets in fighters; the last one of a wave carries the prize."""
    st = b.style
    r = b.pick(7, 10, 13)
    wall = b.aged(st.stone if st.stone not in B.WOODS else st.base)
    b.disc(0, 0, r, 0, 0, b.aged(st.base))
    b.disc(0, 0, r - 1, 1, 6, "air")
    b.disc(0, 0, 2, 0, 0, B.full(st.accent))
    b.disc(0, 0, r, 1, 4, wall, inner=r - 1)
    b.disc(0, 0, r, 5, 5, b.fence(), inner=r - 1)
    for i in range(b.pick(6, 8, 12)):
        a = (i + .5) * 2 * math.pi / b.pick(6, 8, 12)
        x, z = round(math.sin(a) * r), round(math.cos(a) * r)
        b.fill(x, 0, z, x, 5, z, B.full(st.trim)), b.lamp(x, 6, z)
    b.fill(-1, 1, r - 1, 1, 3, r + 1, "air"), b.fill(-1, 0, r - 1, 1, 0, r + 1, B.full(st.base))
    b.fill(-2, 1, r, -2, 4, r, B.full(st.trim)), b.fill(2, 1, r, 2, 4, r, B.full(st.trim)), b.fill(-1, 4, r, 1, 4, r, B.full(st.trim))
    for x in (-1, 0, 1):
        b.set(x, 1, r, sign(st.floor + "_fence_gate", facing="south", open=False, in_wall=False))
    waves = [(-4, "options.difficulty.easy", (("husk", ""),), 3, ("husk", "iron_shovel", "simple_dungeon")),
             (4, "options.difficulty.hard", (("wither_skeleton", "stone_sword"), ("vindicator", "iron_axe")), 4, ("piglin_brute", "golden_axe", "bastion_treasure"))]
    if b.size != "small":
        waves.insert(1, (3 if b.size == "medium" else 6, "options.difficulty.normal", (("vindicator", "iron_axe"), ("pillager", "crossbow")), 3,
                         ("vindicator", "diamond_axe", "stronghold_corridor")))
        if b.size == "medium":
            waves[2] = (6, *waves[2][1:])
    front = r + 2
    for n, (x, text, who, many, boss) in enumerate(waves):
        pillar(b, x, 0, front, text, "\u2694" * (n + 1), (sound("block.bell.use", .5),))
        reach = [z for z in range(front, -r, -1) if z * z + x * x <= (r - 2.5) ** 2]
        many = min(many + b.pick(0, 1, 3), len(reach))
        spots = {reach[round(i * (len(reach) - 1) / max(1, many - 1))]: i for i in range(many)}
        for z in range(front, reach[-1] - 1, -1):                            # a chain of commands under the floor
            text = ""
            if z in spots:
                i, last = spots[z], z == reach[-1]
                name, hand = boss[:2] if last else who[i % len(who)]
                more = {"IsImmuneToZombification": True} if name == "piglin_brute" else {}
                text = f"execute unless entity @e[tag=mcgen_{n}_{i},distance=..{4 * r}] run " + _fighter(
                    name, f"mcgen_{n}_{i}", hand, boss[2] if last and b.loot else "", **more)
            command(b, x, -1, z, text, "north", True)
    b.entry = (0, r + 1)
    surroundings(b, 1)


@kind("secret_house")
def secret_house(b: Build) -> None:
    """A lever between the books opens a way to the room behind them."""
    st = b.style
    w, d = b.pick((8, 9), (10, 10), (14, 13))
    room = house(b, 0, 0, w, d, 1, 3)[0]
    k, o = b.pick(4, 4, 6), 2              # the wall of books and the way through it
    _bare_wall(b, 1, w - 1, 2, 4, 0)
    for z in range(1, k + 1):              # nobody should see it from the outside
        for x, out in ((0, -1), (w, w + 1)):
            for y in range(1, 5):
                if b.get(out, y, z).name.endswith("_trapdoor"):
                    b.drop(out, y, z)
                if y > 1 and b.get(x, y, z).name == st.glass:
                    b.set(x, y, z, b.mix(st.wall))
    b.fill(1, 2, k, w - 1, 4, k, "bookshelf")
    for y in (2, 3):
        b.set(o + 1, y, k, sign("piston_head", facing="west", type="sticky", short=False))
        b.set(o + 2, y, k, sign("sticky_piston", facing="west", extended=True))
    b.fill(o + 1, 2, k + 1, o + 2, 4, k + 1, "bookshelf"), b.fill(o + 4, 2, k + 1, w - 1, 4, k + 1, "bookshelf")
    b.set(o + 3, 3, k + 1, sign("lever", face="wall", facing="south", powered=True))
    b.set(o + 3, 4, k + 1, "bookshelf")
    for x in range(1, w):
        for z in range(1, k + 2):
            room.keep(x, z)
    room.keep(o, k + 2), room.keep(o + 3, k + 2)
    treasure = ["gold_block", ("chest", "stronghold_corridor"), "emerald_block", ("chest", "simple_dungeon"), ("chest", "buried_treasure"), "lapis_block"]
    for x, what in zip(range(w - 1, 3, -1), treasure[:b.pick(4, 5, 6)]):
        b.chest(x, 2, 1, "south", what[1]) if isinstance(what, tuple) else b.set(x, 2, 1, what)
    b.lamp(3, 4, 2, hanging=True), b.set(1, 2, 1, "enchanting_table")
    furnish(room, ["lamp", "table", "seat", "lectern", "chest:village/village_plains_house", "plant", "furnace", "bed", "seat"][:b.pick(4, 6, 9)])
    surroundings(b, 2, trees=1)


_C, _D, _E, _F, _G, _A, _H = 6, 8, 10, 11, 13, 15, 17
# Old tunes: a note above the low F sharp and how long it lasts, in steps of a repeater.
TUNES = {
    "ode": [(_E, 3), (_E, 3), (_F, 3), (_G, 3), (_G, 3), (_F, 3), (_E, 3), (_D, 3), (_C, 3), (_C, 3), (_D, 3), (_E, 3), (_E, 4), (_D, 2), (_D, 4),
            (_E, 3), (_E, 3), (_F, 3), (_G, 3), (_G, 3), (_F, 3), (_E, 3), (_D, 3), (_C, 3), (_C, 3), (_D, 3), (_E, 3), (_D, 4), (_C, 2), (_C, 4)],
    "star": [(_C, 3), (_C, 3), (_G, 3), (_G, 3), (_A, 3), (_A, 3), (_G, 4), (_F, 3), (_F, 3), (_E, 3), (_E, 3), (_D, 3), (_D, 3), (_C, 4),
             (_G, 3), (_G, 3), (_F, 3), (_F, 3), (_E, 3), (_E, 3), (_D, 4), (_G, 3), (_G, 3), (_F, 3), (_F, 3), (_E, 3), (_E, 3), (_D, 4)],
    "brother": [(_C, 3), (_D, 3), (_E, 3), (_C, 3), (_C, 3), (_D, 3), (_E, 3), (_C, 3), (_E, 3), (_F, 3), (_G, 4), (_E, 3), (_F, 3), (_G, 4),
                (_G, 2), (_A, 1), (_G, 2), (_F, 1), (_E, 3), (_C, 3), (_G, 2), (_A, 1), (_G, 2), (_F, 1), (_E, 3), (_C, 3)],
    "bells": [(_E, 2), (_E, 2), (_E, 4), (_E, 2), (_E, 2), (_E, 4), (_E, 2), (_G, 2), (_C, 3), (_D, 1), (_E, 4),
              (_F, 2), (_F, 2), (_F, 3), (_F, 1), (_F, 2), (_E, 2), (_E, 2), (_E, 1), (_E, 2), (_D, 2), (_D, 2), (_E, 2), (_D, 4), (_G, 4)]}
VOICES = {"bell": "gold_block", "flute": "clay", "chime": "packed_ice", "guitar": "white_wool", "xylophone": "bone_block[axis=y]",
          "iron_xylophone": "iron_block", "bit": "emerald_block", "banjo": "hay_block[axis=y]"}


@kind("music_box")
def music_box(b: Build) -> None:
    """Note blocks that play an old tune at the press of a button."""
    st = b.style
    tune = TUNES[b.rng.choice(sorted(TUNES))]
    if b.size == "small":
        tune = tune[:15 if tune is TUNES["ode"] else 11 if tune is TUNES["bells"] else 14]
    voice = b.rng.choice(sorted(VOICES))
    across = b.pick(4, 6, 6)
    rows = math.ceil(len(tune) / across)
    w, d = across * 2 - 2, rows * 2 - 2
    m = b.pick(1, 1, 3)
    b.fill(-m - 1, 0, -m - 1, w + m + 1, 0, d + 3, B.full(st.base)), b.fill(-m, 0, -m, w + m, 0, d + 2, B.full(st.floor))
    for x, z in ((-m - 1, -m - 1), (w + m + 1, -m - 1), (-m - 1, d + 3), (w + m + 1, d + 3)):
        b.fill(x, 1, z, x, 6, z, b.post())
    b.fill(-m - 2, 7, -m - 2, w + m + 2, 7, d + 4, b.slab(st.roof)), b.fill(-m - 1, 7, -m - 1, w + m + 1, 7, d + 3, B.full(st.trim))
    b.fill(-m, 8, -m, w + m, 8, d + 2, b.slab(st.roof)), b.fill(-m + 1, 8, -m + 1, w + m - 1, 8, d + 1, B.full(st.roof))
    for x in range(-m, w + m + 1):         # a wall at the back
        b.fill(x, 1, -m - 1, x, 6, -m - 1, b.mix(st.wall) if x % 3 else b.post())
    b.lamp(w // 2, 6, d // 2, hanging=True)
    spot = None
    for i, (note, lasts) in enumerate(tune):
        row, col = divmod(i, across)
        x, z = 2 * (col if row % 2 == 0 else across - 1 - col), d - 2 * row
        b.set(x, 1, z, VOICES[voice])
        b.set(x, 2, z, sign("note_block", instrument=voice, note=note, powered=False))
        if spot:
            (px, pz), delay = spot
            way = "west" if x > px else "east" if x < px else "south"         # a repeater looks back at what drives it
            b.set((x + px) // 2, 1, (z + pz) // 2, sign("repeater", facing=way, delay=delay, locked=False, powered=False))
        spot = (x, z), lasts
    button(b, 0, 1, d + 1)
    label(b, 1, 1, d + 2, "soundCategory.music", "\u266b")
    for x in range(across + 1, w + 1, 3):
        b.set(x, 1, d + 2, b.stair(st.floor, "south"))
    b.entry = (0, d + 4)
    surroundings(b, 2, trees=1)


@kind("shooting_range")
def shooting_range(b: Build) -> None:
    """Targets that light up and drop a prize when an arrow hits."""
    st = b.style
    n, long = b.pick(2, 3, 5), b.pick(9, 15, 22)
    w = n * 4
    wall = b.aged(st.stone if st.stone not in B.WOODS else st.base)
    b.fill(0, 0, -long - 1, w, 0, 4, B.full(st.base)), b.fill(1, 0, -long + 1, w - 1, 0, -1, st.path if B.is_full(st.path) else B.full(st.floor))
    b.fill(0, 1, -long - 1, w, 6, -long, wall)
    b.fill(0, 1, -long, 0, 2, 0, wall), b.fill(w, 1, -long, w, 2, 0, wall)
    prizes = ("emerald", "iron_ingot", "gold_ingot", "arrow", "experience_bottle", "golden_carrot", "cookie", "lapis_lazuli", "diamond")
    for i in range(n):
        x, y = 2 + i * 4, b.rng.choice((2, 3, 4))
        b.set(x, y, -long, "target[power=0]")
        b.set(x, y + 1, -long, "redstone_lamp[lit=false]")
        b.set(x, y - 1, -long, sign("dropper", facing="south", triggered=False))
        if b.loot:
            b.data[x, y - 1, -long] = {"id": "minecraft:dropper", "Items": [
                {"Slot": s, "id": "minecraft:" + b.rng.choice(prizes[:-1] if s else prizes), "count": b.rng.randint(1, 5)} for s in range(9)]}
        for dx, dy in ((-1, 0), (1, 0), (-1, 1), (1, 1), (-1, -1), (1, -1)):
            b.set(x + dx, y + dy, -long, "white_wool" if dy == 0 else "red_wool")
        b.fill(x - 1, 1, 0, x + 1, 1, 0, b.fence())
    for x in range(0, w + 1, 4):           # the stand
        b.fill(x, 1, 0, x, 4, 0, b.post()), b.fill(x, 1, 4, x, 4, 4, b.post())
    b.fill(-1, 5, -1, w + 1, 5, 5, b.slab(st.roof)), b.fill(0, 5, 0, w, 5, 4, B.full(st.trim))
    b.fill(1, 6, 1, w - 1, 6, 3, b.slab(st.roof))
    b.lamp(w // 2, 4, 2, hanging=True)
    for x in (1, w - 1):
        b.set(x, 1, 2, "barrel[facing=up]")
        b.data[x, 1, 2] = {"id": "minecraft:barrel", "Items": [{"Slot": 0, "id": "minecraft:bow", "count": 1}, *(
            {"Slot": s, "id": "minecraft:arrow", "count": 64} for s in (1, 2))]}
    b.entry = (w // 2, 5)
    surroundings(b, 2)
