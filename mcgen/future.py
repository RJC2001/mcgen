"""Buildings of times to come: domes, reactors, rockets and machines that walk."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .modern import entrance
from .parts import Room, furnish, surroundings
from .shapes import blob, concrete, dress, line, shell, sign

LAB = "end_city_treasure"
_SPACE = ("end", "mountains", "snowy", "basalt", "desert", "badlands")


def tomorrow(b: Build) -> tuple[str, str]:
    """White shells with light in them.  Tells the glowing block and its glass."""
    glow, pane = b.rng.choice((("sea_lantern", "light_blue"), ("sea_lantern", "cyan"), ("ochre_froglight[axis=y]", "orange"),
                               ("verdant_froglight[axis=y]", "lime"), ("pearlescent_froglight[axis=y]", "magenta")))
    dress(b, wall="white_concrete", base="smooth_quartz", trim="light_gray_concrete", roof="smooth_quartz", stone="smooth_quartz",
          accent="polished_deepslate", floor="birch" if not b.style.hot else "warped", dye=pane, dye2="white",
          glass=pane + "_stained_glass_pane", light="end_rod", flat=True, path="light_gray_concrete")
    return glow, pane + "_stained_glass"


def pad(b: Build, cx, cz, r, glow: str) -> None:
    """A round landing place with lights."""
    b.disc(cx, cz, r, 0, 0, "gray_concrete")
    b.disc(cx, cz, r, 0, 0, "smooth_quartz", inner=r - 1)
    for i in range(8):
        a = i * math.pi / 4
        b.set(round(cx + math.cos(a) * (r - .4)), 0, round(cz + math.sin(a) * (r - .4)), glow)


@kind("capsule_house")
def capsule_house(b: Build) -> None:
    glow, glass = tomorrow(b)
    n, long = b.pick(1, 2, 3), b.pick(4, 5, 6)
    for i in range(n):                     # lying drums joined by a corridor
        cx = i * 9
        for z in range(-long, long + 1):
            for x in range(-4, 5):
                for y in range(-1, 8):
                    d = math.hypot(x, y - 3)
                    if d <= 4.3:
                        ring_ = z % 4 == 0
                        end = abs(z) == long
                        if d > 3.3 or end or y == 0 or y < 0:
                            what = "smooth_quartz" if ring_ and d > 3.3 else glass if (d > 3.3 and y > 4) or (end and 1 < y < 6 and d < 3.3) \
                                else "white_concrete"
                            b.set(cx + x, y, z, "smooth_quartz" if y <= 0 else what)
                        else:
                            b.set(cx + x, y, z, "air")
        room = Room(b, cx - 2, -long + 1, cx + 2, long - 1, 1, 4)
        for z in range(-1, 2):
            for x in (-2, 2):
                room.keep(cx + x, z)
        room.keep(cx, long - 1)
        furnish(room, [["bed:light_blue", "bed:light_blue", "chest:" + LAB, "plant"], ["counter", "furnace", "crafting_table", "tank", "plant"],
                       ["brewing_stand", "enchanting_table", "shelf", "chest:" + LAB]][i])
        b.set(cx, 0, 0, glow), b.set(cx, 0, -long + 2, glow)
        if i:
            b.fill(cx - 6, 0, -1, cx - 3, 4, 1, "white_concrete")
            b.fill(cx - 7, 1, 0, cx - 2, 3, 0, "air")
            b.set(cx - 5, 4, 0, glow)
    b.fill(-1, 1, long, 1, 3, long, "white_concrete")
    entrance(b, 0, 1, long)
    b.set(0, 0, long + 1, "smooth_quartz")
    b.entry = (0, long + 1)
    surroundings(b, 2)


@kind("hover_house")
def hover_house(b: Build) -> None:
    """A home that floats over a beam of light."""
    glow, glass = tomorrow(b)
    r, y = b.pick(5, 6, 8), b.pick(6, 8, 10)
    b.disc(0, 0, 3, 0, 0, "smooth_quartz")
    b.disc(0, 0, 2, 0, 0, glow)
    b.fill(0, 1, 0, 0, y, 0, "light_gray_concrete")
    for yy in range(1, y + 1):
        b.set(0, yy, 1, "ladder[facing=south]")
    for i in range(4):                     # rings of light get wider on the way up
        yy = 1 + i * max(1, (y - 2) // 4)
        b.disc(0, 0, 1.6 + i * .6, yy, yy, glass, inner=1 + i * .6)
    b.disc(0, 0, r - 2, y - 1, y - 1, "light_gray_concrete"), b.disc(0, 0, 2, y - 1, y - 1, glow, inner=1)
    b.disc(0, 0, r, y, y, "smooth_quartz")
    b.disc(0, 0, r, y + 1, y + 4, "air")
    b.disc(0, 0, r, y + 1, y + 4, glass, inner=r - .8)
    for i in range(6):
        a = i * math.pi / 3 + .3
        b.fill(round(math.cos(a) * (r - .2)), y + 1, round(math.sin(a) * (r - .2)), round(math.cos(a) * (r - .2)), y + 4,
               round(math.sin(a) * (r - .2)), "white_concrete")
    b.disc(0, 0, r + 1, y + 5, y + 5, "smooth_quartz")
    b.disc(0, 0, r - 1, y + 6, y + 6, "white_concrete")
    b.disc(0, 0, r - 3, y + 7, y + 7, glass)
    b.fill(0, y - 1, 1, 0, y, 1, "ladder[facing=south]")
    b.fill(0, y - 1, 0, 0, y, 0, "light_gray_concrete")
    k = int(r * .62)
    room = Room(b, -k, -k, k, k, y + 1, 4)
    for x in (-1, 0, 1):
        for z in (0, 1, 2):
            room.keep(x, z)
    furnish(room, ["bed:light_blue", "chest:" + LAB, "counter", "crafting_table", "plant", "shelf", "bed:white", "brewing_stand", "plant"])
    b.set(0, y + 4, -2, glow)
    b.entry = (0, 4)
    surroundings(b, 2)


@kind("neon_tower")
def neon_tower(b: Build) -> None:
    glow, glass = tomorrow(b)
    r, tall = b.pick(3, 4, 5), b.pick(19, 25, 29)
    dark, other = "black_concrete", b.rng.choice(("magenta", "lime", "yellow", "cyan"))
    for y in range(0, tall + 1):           # a tower that twists
        a = y / tall * math.pi / 2
        for x in range(-r - 3, r + 4):
            for z in range(-r - 3, r + 4):
                u, v = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
                far = max(abs(u), abs(v))
                if far <= r + .4:
                    edge = far > r - .7
                    corner = min(abs(u), abs(v)) > r - .9
                    floor = y % 5 == 0
                    b.set(x, y, z, glow if corner else dark if edge and floor else glass if edge and y % 5 != 4 else
                          other + "_concrete" if edge else "gray_concrete" if floor else "air")
    b.fill(0, 1, 0, 0, tall - 1, 0, dark)
    for y in range(1, tall + 1):
        b.set(0, y, 1, "ladder[facing=south]")
    for y in range(0, tall - 4, 5):
        room = Room(b, -r + 2, -r + 2, r - 2, r - 2, y + 1, 4)
        for x in (-1, 0, 1):
            room.keep(x, 0), room.keep(x, 1), room.keep(x, 2)
        furnish(room, b.rng.sample(["bed:magenta", "chest:" + LAB, "plant", "jukebox", "brewing_stand", "enchanting_table", "bookshelf"], 3))
    b.fill(-1, 1, r, 1, 3, r, dark)
    entrance(b, 0, 1, r)
    b.fill(0, tall, 0, 0, tall + 1, 0, glow)
    b.set(0, tall + 2, 0, "end_rod[facing=up]")
    b.entry = (0, r + 1)
    surroundings(b, 3)


@kind("rover", _SPACE)
def rover(b: Build) -> None:
    """A laboratory on six wheels."""
    glow, glass = tomorrow(b)
    k, long = b.pick((2, 5), (3, 7), (4, 10))
    y = b.pick(2, 3, 4)
    for z in (-long + 1, 0, long - 1):     # wheels
        for s in (-1, 1):
            for dy in range(-2, 3):
                for dz in range(-2, 3):
                    q = b.pick(1, 1.6, 2)
                    if math.hypot(dy, dz) <= q + .3:
                        for t in (1, 2) if b.size != "small" else (1,):
                            b.set(s * (k + t), round(q) + 1 + dy, z + dz, "light_gray_concrete" if math.hypot(dy, dz) < .8 else "black_concrete")
        b.fill(-k, round(b.pick(1, 1.6, 2)) + 1, z, k, round(b.pick(1, 1.6, 2)) + 1, z, "polished_deepslate")
    room = shell(b, -k, y, -long, k, y + 5, long, "white_concrete", "light_gray_concrete", "smooth_quartz")
    b.ring(-k, -long, k, long, y + 1, y + 1, concrete(b.style.dye))
    b.fill(-k + 1, y + 2, long, k - 1, y + 4, long, glass)
    for z in range(-long + 2, long - 1):
        if z % 3:
            b.set(-k, y + 3, z, glass), b.set(k, y + 3, z, glass)
    for x in (-k, k):
        b.set(x, y + 2, long, glow), b.set(x, y + 5, long, "polished_deepslate"), b.set(x, y + 5, -long, "polished_deepslate")
    b.set(0, y + 5, 0, glow), b.fill(-1, y + 1, -long, 1, y + 3, -long, "white_concrete"), b.door(0, y + 1, -long, "south", wood="iron")
    b.set(1, y + 2, -long - 1, "stone_button[face=wall,facing=north]"), b.set(1, y + 2, -long + 1, "stone_button[face=wall,facing=south]")
    for i in range(y + 1):                 # a ramp behind
        b.set(0, y - i, -long - 1 - i, b.stair("smooth_quartz", "south")) if y - i > 0 else None
        b.fill(0, 0, -long - 1 - i, 0, y - i - 1, -long - 1 - i, "smooth_quartz") if y - i > 0 else None
    for z in range(-long + 1, long):
        room.keep(0, z)
    b.set(0, y + 1, long - 2, "smooth_quartz_stairs[facing=north]"), b.set(0, y + 1, long - 1, "smooth_quartz")
    furnish(room, ["chest:" + LAB, "brewing_stand", "bed:white", "blast_furnace", "crafting_table", "tank", "enchanting_table", "chest:" + LAB, "plant"][:b.pick(4, 6, 9)])
    b.fill(-k + 1, y + 6, -long + 1, k - 1, y + 6, -1, "daylight_detector"), b.fill(k - 1, y + 6, 1, k - 1, y + 8, 1, "iron_bars"), b.set(k - 1, y + 9, 1, "lightning_rod[facing=up]")
    for x in range(-1, 2):                 # a dish on the roof
        for z in range(1, 4):
            b.set(x - (k > 2), y + 7 if x or z != 2 else y + 6, z, "smooth_quartz")
    line(b, (-k + 1, y, long + 1), (-k + 1, 1, long + 4), "polished_deepslate"), b.set(-k + 1, 0, long + 4, "iron_block")
    b.entry = None
    surroundings(b, 2, lamps=0)


@kind("habitat_dome")
def habitat_dome(b: Build) -> None:
    """A garden under glass, for places where nothing grows."""
    glow, glass = tomorrow(b)
    r = b.pick(7, 10, 13)
    b.disc(0, 0, r, 0, 0, "grass_block")
    blob(b, 0, 0, 0, r, r * .85, r, glass, hollow=.8)
    for x in range(-r - 1, r + 2):         # ribs, and nothing below the ground
        for z in range(-r - 1, r + 2):
            for y in range(-r - 1, r + 2):
                if y < 0:
                    b.drop(x, y, z)
                elif (x, y, z) in b.cells and b.get(x, y, z).name == glass.split("[")[0] and (x == 0 or z == 0 or abs(x) == abs(z)):
                    b.set(x, y, z, "white_concrete")
    b.disc(0, 0, r - .5, 0, 0, "grass_block")
    b.disc(0, 0, r + 1, 0, 0, "smooth_quartz", inner=r - .6)
    b.disc(0, 0, 2, 0, 0, "water"), b.disc(0, 0, 3, 0, 0, "smooth_quartz", inner=2.2)
    b.disc(0, 0, 3, -1, -1, "smooth_quartz")
    crops = ["wheat[age=7]", "carrots[age=7]", "potatoes[age=7]", "beetroots[age=3]"]
    for x in range(-r + 2, r - 1):
        for z in range(-r + 2, r - 1):
            far = math.hypot(x, z)
            if 3.6 < far < r - 1.4 and min(abs(x), abs(z)) > 1:
                q = (x > 0) + 2 * (z > 0)
                if far < r - 3:
                    b.set(x, 0, z, "farmland[moisture=7]"), b.set(x, 1, z, crops[q])
                elif b.chance(.3):
                    b.set(x, 1, z, b.rng.choice(("cornflower", "oxeye_daisy", "allium", "short_grass")))
            elif 3.3 < far and min(abs(x), abs(z)) <= 1 and far < r - .5:
                b.set(x, 0, z, "light_gray_concrete")
    k = int(r * .5)
    for x, z in ((-k, 0), (k, 0), (0, -k)):  # trees in the paths' ends
        b.set(x, 0, z, "grass_block")
        for y in range(1, 4):
            b.set(x, y, z, "birch_log[axis=y]")
        blob(b, x, 4, z, 1.3, 1, 1.3, "flowering_azalea_leaves", keep=True)
    for x, z in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        b.set(x, 1, z, "end_rod[facing=up]")
    b.fill(-1, 1, r - 1, 1, 3, r + 3, "white_concrete")
    b.fill(0, 1, r - 2, 0, 2, r + 2, "air")
    b.fill(-1, 0, r, 1, 0, r + 3, "smooth_quartz")
    entrance(b, 0, 1, r + 3)
    b.set(0, 3, r + 1, glow)
    b.chest(-1, 1, r - 2, "north", "village/village_plains_house")
    b.entry = (0, r + 4)
    surroundings(b, 1, lamps=0)


@kind("moon_base", _SPACE)
def moon_base(b: Build) -> None:
    glow, glass = tomorrow(b)
    r = b.pick(4, 5, 6)
    spots = [(0, 0, r)] + [(r * 2 + 2, 0, r - 1), (0, -r * 2 - 2, r - 1)][:b.pick(1, 2, 2)]
    uses = [["counter", "crafting_table", "plant", "lectern", "chest:" + LAB], ["bed:white", "bed:white", "chest:" + LAB, "plant"],
            ["brewing_stand", "blast_furnace", "tank", "enchanting_table", "chest:" + LAB]]
    for i, (cx, cz, q) in enumerate(spots):
        for y in range(0, q + 1):
            w = math.sqrt(max(0, q * q - (y * 1.05) ** 2))
            b.disc(cx, cz, w, y, y, "smooth_quartz" if y == 0 else "air")
            b.disc(cx, cz, w, y, y, "white_concrete" if y % 3 else "light_gray_concrete", inner=max(-1, w - 1.2 if y < q - 1 else -1))
        for a in range(8):                 # round windows
            x, z = round(cx + math.cos(a * math.pi / 4) * (q - .3)), round(cz + math.sin(a * math.pi / 4) * (q - .3))
            for y in (2, 3):
                if b.get(x, y, z).name.endswith("_concrete"):
                    b.set(x, y, z, glass)
        k = int(q * .6)
        room = Room(b, cx - k, cz - k, cx + k, cz + k, 1, 3)
        for t in range(-k, k + 1):
            room.keep(cx + t, cz), room.keep(cx, cz + t)
        furnish(room, uses[i])
        b.set(cx, 0, cz, glow)
        if i:                              # a tunnel to the middle dome
            dx, dz = (1, 0) if cx else (0, -1)
            for t in range(r - 1, r * 2 + 2 - q + 2):
                for w in (-1, 0, 1):
                    for y in (0, 1, 2, 3):
                        x, z = dx * t + abs(dz) * w, dz * t + abs(dx) * w
                        hole = w == 0 and y in (1, 2)
                        outside = r - 1 < t < r * 2 + 2 - q + 1
                        if hole:
                            b.set(x, y, z, "air")
                        elif outside:
                            b.set(x, y, z, "light_gray_concrete" if y == 0 else "white_concrete", keep=True)
    b.fill(-1, 0, r - 1, 1, 3, r + 2, "white_concrete")
    b.fill(0, 1, r - 2, 0, 2, r + 1, "air")
    entrance(b, 0, 1, r + 2)
    x0 = -r - 6                            # sun panels and an aerial
    for z in range(-r, r, 4):
        b.fill(x0 + 1, 1, z + 1, x0 + 1, 1, z + 1, "iron_block")
        b.fill(x0, 2, z, x0 + 2, 2, z + 2, "daylight_detector")
    b.fill(-r - 1, 1, r, -r - 1, 5, r, "iron_bars"), b.set(-r - 1, 6, r, "lightning_rod[facing=up]")
    b.entry = (0, r + 3)
    surroundings(b, 1)


@kind("laboratory")
def laboratory(b: Build) -> None:
    glow, glass = tomorrow(b)
    w, d, floors = b.pick((11, 8, 1), (15, 10, 2), (21, 12, 3))
    rooms = []
    for i in range(floors):
        y, cut = i * 5, i * 2
        rooms.append(shell(b, cut, y, 0, w - cut, y + 5, d - cut, "white_concrete", "light_gray_concrete", "white_concrete"))
        for x in range(cut, w - cut + 1):
            for z in (0, d - cut):
                if x % 4 and cut < x < w - cut:
                    b.fill(x, y + 2, z, x, y + 3, z, glass)
        for z in range(1, d - cut):
            if z % 4:
                b.set(cut, y + 3, z, glass), b.set(w - cut, y + 3, z, glass)
        b.ring(cut, 0, w - cut, d - cut, y + 5, y + 5, "smooth_quartz")
        for x in range(cut + 2, w - cut - 1, 4):
            b.set(x, y + 5, d // 2 - cut // 2, glow)
    m = w // 2
    for low, up in zip(rooms, rooms[1:]):
        x = up.x0
        for y in range(low.y, up.y):
            b.set(x, y, 1, "ladder[facing=south]")
        low.keep(x, 1, 1), up.keep(x, 1, 1)
    for i, room in enumerate(rooms):       # tanks with things that float in them
        for x in range(room.x0 + 3, room.x1 - 2, 4):
            z = 2
            b.set(x, room.y, z, glow)
            what = b.rng.choice(("slime_block", "honey_block", "amethyst_block", "sculk", "dragon_egg" if b.chance(.1) else "bone_block"))
            b.fill(x, room.y + 1, z, x, room.y + 2, z, glass)
            b.set(x, room.y + 1, z, what)
            for dx, _, dz in B.SIDES.values():
                b.set(x + dx, room.y + 1, z + dz, glass, keep=True)
                room.keep(x + dx, z + dz)
            b.set(x, room.y + 2, z, glass), b.set(x, room.y + 3, z, "smooth_quartz")
        if i == 0:
            room.keep(m, room.z1), room.keep(m, room.z1 - 1)
        furnish(room, ["brewing_stand", "enchanting_table", "chest:" + LAB, "tank", "lectern", "blast_furnace", "brewing_stand", "bookshelf",
                       "chest:ancient_city", "plant"])
    b.fill(m - 1, 1, d, m + 1, 3, d, "white_concrete")
    entrance(b, m, 1, d)
    b.disc(m, d // 2 - 1, 2, floors * 5 + 1, floors * 5 + 1, "smooth_quartz")
    blob(b, m, floors * 5 + 3, d // 2 - 1, 1.6, 1.6, 1.6, glass)
    b.set(m, floors * 5 + 3, d // 2 - 1, glow)
    b.entry = (m, d + 1)
    surroundings(b, 2)


@kind("reactor")
def reactor(b: Build) -> None:
    glow, glass = tomorrow(b)
    r, h = b.pick(5, 7, 9), b.pick(8, 11, 14)
    b.disc(0, 0, r + 1, 0, 0, "polished_deepslate")
    b.disc(0, 0, r, 1, h, "air")
    b.disc(0, 0, r, 1, 2, "polished_deepslate", inner=r - .9)
    b.disc(0, 0, r, 3, h, glass, inner=r - .9)
    for y in (3, h):
        b.disc(0, 0, r, y, y, "yellow_concrete" if y == 3 else "light_gray_concrete", inner=r - .9)
    for i in range(8):
        a = i * math.pi / 4
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        b.fill(x, 1, z, x, h, z, "light_gray_concrete")
    b.disc(0, 0, r, h + 1, h + 1, "smooth_quartz"), b.disc(0, 0, r - 2, h + 2, h + 2, "light_gray_concrete")
    b.disc(0, 0, 1.4, h + 2, h + 3, "polished_deepslate")
    cy = h // 2 + 1                        # the core hangs between two magnets
    q = b.pick(1.4, 2, 2.6)
    blob(b, 0, cy, 0, q, q, q, glow)
    b.fill(0, 1, 0, 0, max(1, cy - math.ceil(q) - 1), 0, "waxed_copper_block"), b.fill(0, cy + math.ceil(q) + 1, 0, 0, h, 0, "waxed_copper_block")
    b.disc(0, 0, 1, 1, 1, "waxed_cut_copper"), b.disc(0, 0, 1, h, h, "waxed_cut_copper")
    for i in range(24):                    # a ring around it
        a = i * math.pi / 12
        b.set(round(math.cos(a) * (q + 1.5)), cy, round(math.sin(a) * (q + 1.5)), "waxed_cut_copper" if i % 4 else "waxed_copper_block")
    for x in (-1, 1):
        line(b, (x * round(q + 1.5), cy, 0), (x * r, cy, 0), "chain[axis=x]", keep=True)
    b.fill(-1, 1, r, 1, 3, r, "polished_deepslate")
    entrance(b, 0, 1, r)
    n = b.pick(1, 2, 2)                    # cooling towers
    for i in range(n):
        cx, cz, tall = r + 5, -4 + i * 9, b.pick(9, 12, 15)
        for y in range(0, tall):
            w = 3.2 - 1.2 * math.sin(math.pi * min(1, y / tall * .95 + .05) ** 1.2) + (.4 if y > tall - 3 else 0)
            b.disc(cx, cz, w, y, y, "light_gray_concrete" if y % 5 else "white_concrete", inner=w - 1.1)
        b.set(cx, 0, cz, "hay_block"), b.set(cx, 1, cz, "campfire[lit=true,signal_fire=true]")
        b.fill(r, 1, cz, cx - 3, 1, cz, "waxed_oxidized_copper", keep=True)
    k = int(r * .62)
    room = Room(b, -k, -k, k, k, 1, 4)
    room.keep(0, 0, 2)
    for z in range(0, r):
        room.keep(0, z)
    furnish(room, ["chest:" + LAB, "lectern", "chest:" + LAB])
    b.entry = (0, r + 1)
    surroundings(b, 1)


@kind("energy_tower")
def energy_tower(b: Build) -> None:
    """A tower that gathers sun and lightning."""
    glow, glass = tomorrow(b)
    tall = b.pick(16, 21, 26)
    b.disc(0, 0, 4, 0, 0, "smooth_quartz"), b.disc(0, 0, 3, 1, 1, "polished_deepslate")
    for y in range(1, tall):
        w = 1.4 if y > 4 else 2.3 - y * .2
        b.disc(0, 0, w, y, y, "white_concrete" if y % 4 else glow)
    n = b.pick(2, 3, 4)
    for i in range(n):                     # leaves of sun panels
        y, reach = tall - 2 - i * 4, b.pick(4, 5, 6) + i
        turn = i * math.pi / 5
        for k in range(5):
            a = turn + k * 2 * math.pi / 5
            for t in range(2, reach + 1):
                x, z = math.cos(a) * t, math.sin(a) * t
                yy = y + round((t / reach) ** 2 * 2)
                side = 1 if 2 < t < reach else 0
                for s in range(-side, side + 1):
                    px, pz = round(x - math.sin(a) * s), round(z + math.cos(a) * s)
                    b.set(px, yy, pz, "smooth_quartz" if s == 0 else glass, keep=True)
                    if t > 2 and b.empty(px, yy + 1, pz):
                        b.set(px, yy + 1, pz, "daylight_detector")
    blob(b, 0, tall + 1, 0, 1.6, 1.6, 1.6, glow)
    b.set(0, tall + 3, 0, "waxed_copper_block"), b.set(0, tall + 4, 0, "lightning_rod[facing=up]")
    b.fill(0, 1, 2, 0, 2, 3, "air")
    b.entry = (0, 5)
    surroundings(b, 3)


@kind("observatory", _SPACE + ("plains", "taiga", "savanna"))
def observatory(b: Build) -> None:
    glow, glass = tomorrow(b)
    r, h = b.pick(5, 6, 8), b.pick(4, 5, 6)
    b.disc(0, 0, r + 1, 0, 0, "polished_deepslate"), b.disc(0, 0, r, 0, 0, "smooth_quartz")
    b.disc(0, 0, r, 1, h, "air"), b.disc(0, 0, r, 1, h, "white_concrete", inner=r - .9)
    b.disc(0, 0, r, h, h, "light_gray_concrete", inner=r - .9)
    for i in range(12):
        a = i * math.pi / 6 + .26
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        b.fill(x, 2, z, x, h - 1, z, glass)
    for y in range(0, r + 1):              # the dome, with a slit towards the south
        w = math.sqrt(max(0, (r + .2) ** 2 - y * y))
        for x in range(-r - 1, r + 2):
            for z in range(-r - 1, r + 2):
                d = math.hypot(x, z)
                if d <= w + .2:
                    skin = d > w - 1.1 or y >= r - 1
                    slit = abs(x) <= 1 and z >= -1
                    b.set(x, h + 1 + y, z, "air" if slit or not skin else "waxed_exposed_cut_copper" if b.style.family != "snowy" else "smooth_quartz")
    # the telescope looks out
    p, q = (0, h - 1, -1), (0, h + r + 1, r - 1)
    line(b, p, q, "gray_concrete", r=.9)
    line(b, (0, h - 2, -2), (0, h, 0), "waxed_copper_block", r=.6)
    b.set(q[0], q[1], q[2] + 1, glass), b.set(q[0], q[1] + 1, q[2] + 1, glass)
    b.fill(-1, 0, -2, 1, 0, 0, "polished_deepslate"), b.fill(0, 1, -2, 0, h - 2, -1, "polished_deepslate")
    k = int(r * .62)
    room = Room(b, -k, -k, k, k, 1, 3)
    room.keep(0, -1, 2)
    for z in range(0, r + 1):
        room.keep(0, z)
    furnish(room, ["cartography_table", "lectern", "chest:" + LAB, "bookshelf", "bookshelf", "enchanting_table", "plant", "chest:stronghold_library"])
    for x, z in ((-k, 0), (k, 0)):
        b.set(x, 0, z, glow)
    b.fill(-1, 1, r, 1, 3, r, "white_concrete")
    entrance(b, 0, 1, r)
    b.entry = (0, r + 1)
    surroundings(b, 3)


@kind("teleporter")
def teleporter(b: Build) -> None:
    glow, glass = tomorrow(b)
    r = b.pick(4, 6, 8)
    pad(b, 0, 0, r + 1, glow)
    cy = r + 1
    for i in range(r * 16):                # a standing ring
        a = i * 2 * math.pi / (r * 16)
        x, y = round(math.cos(a) * r), cy + round(math.sin(a) * r)
        mark = i % 32 < 3
        b.set(x, y, 0, glow if mark else "polished_deepslate")
        for z in (-1, 1):
            b.set(x, y, z, "smooth_quartz" if not mark else "waxed_copper_block")
    for x in range(-r, r + 1):             # what shimmers inside
        for y in range(1, 2 * r + 1):
            if math.hypot(x, y - cy) <= r - .6 and b.empty(x, y, 0):
                b.set(x, y, 0, glass if (x + y) % 2 or b.chance(.5) else b.style.dye2 + "_stained_glass")
    b.fill(-1, 1, 0, 1, 2, 0, "air")
    for side in (-1, 1):
        for z in (-3, 3):
            x = side * (r - 1)
            b.fill(x, 1, z, x, b.pick(2, 3, 4), z, "polished_deepslate"), b.set(x, b.pick(3, 4, 5), z, "end_rod[facing=up]")
    b.set(-2, 1, 3, "polished_deepslate"), b.set(-2, 2, 3, sign("lever", face="floor", facing="north"))
    b.chest(2, 1, 3, "south", LAB)
    b.entry = (0, r + 3)
    surroundings(b, 2)


@kind("hangar")
def hangar(b: Build) -> None:
    glow, glass = tomorrow(b)
    r, long = b.pick(6, 8, 11), b.pick(10, 14, 18)
    b.fill(-r, 0, 0, r, 0, long, "gray_concrete")
    for z in range(0, long + 1):           # a vault
        for x in range(-r - 1, r + 2):
            for y in range(1, r + 2):
                d = math.hypot(x, y * 1.15)
                if d <= r + .4:
                    if d > r - .6 or z == 0:
                        b.set(x, y, z, "smooth_quartz" if z % 4 == 0 else glass if abs(x) < r * .3 else "white_concrete")
                    else:
                        b.set(x, y, z, "air")
    for z in range(2, long, 3):
        b.set(0, 0, z, "yellow_concrete")
        for x in (-r + 1, r - 1):
            b.set(x, 0, z, glow)
    # a ship waits inside
    m, k = long // 2, b.pick(3, 4, 5)
    accent = concrete(b.style.dye)
    for z in range(m - k, m + k + 1):
        t = (z - m) / k
        w = 1 if t > .5 else 1.6
        for x in range(-2, 3):
            if abs(x) <= w * (1 - max(0, t) * .8):
                b.set(x, 2, z, "white_concrete"), b.set(x, 3, z, glass if 0 < t < .7 and abs(x) <= 1 else "light_gray_concrete")
    for x in range(-r + 2, r - 1):         # its wings
        if abs(x) > 1:
            for z in range(m - k, m - k + 1 + max(1, k - abs(x) // 2)):
                b.set(x, 2, z, accent if abs(x) == r - 2 else "white_concrete")
    for x in (-1, 1):
        b.set(x, 2, m - k - 1, "sea_lantern")
        b.set(x, 1, m - k + 1, "iron_block")
    b.set(0, 1, m + k - 1, "iron_block"), b.set(0, 3, m - k, accent), b.set(0, 4, m - k, accent)
    room = Room(b, -r + 2, 1, r - 2, long - 1, 1, 3)
    furnish(room, ["chest:" + LAB, "smithing_table", "blast_furnace", "chest:village/village_toolsmith", "crafting_table", "anvil"])
    b.entry = (0, long + 1)
    surroundings(b, 1)


@kind("rocket")
def rocket(b: Build) -> None:
    glow, glass = tomorrow(b)
    tall, r = b.pick(17, 23, 29), b.pick(1.6, 2.4, 3.2)
    R = math.ceil(r)
    pad(b, 0, 0, R + 4, glow)
    accent = concrete("red" if b.style.dye != "orange" else "orange")
    nose = round(tall * .72)
    for y in range(3, tall):
        w = r if y <= nose else r * math.sqrt(max(0, 1 - ((y - nose) / (tall - nose)) ** 2))
        band = y in (4, 5, nose - 1, nose) or y > nose + (tall - nose) * .5
        b.disc(0, 0, w, y, y, accent if band else "white_concrete")
        if w > 1.7 and 4 < y < nose and y % 5:
            b.disc(0, 0, w - 1.1, y, y, "air")
        elif w > 1.7 and y % 5 == 0 and y < nose:
            b.disc(0, 0, w - 1.1, y, y, "light_gray_concrete")
    b.set(0, tall, 0, "lightning_rod[facing=up]")
    for y in range(6, nose - 1):           # windows
        if y % 5 in (2, 3):
            for x, z in ((0, R), (R, 0), (-R, 0)):
                b.set(x, y, z, glass)
    for dx, _, dz in B.SIDES.values():     # fins and engines
        for y in range(1, 8):
            out = 3 if y < 4 else 2 if y < 6 else 1
            for t in range(R, R + out):
                b.set(dx * t + dx, y, dz * t + dz, accent)
    b.disc(0, 0, max(1, r - .8), 2, 2, "polished_deepslate"), b.disc(0, 0, max(.5, r - 1.4), 1, 1, "magma_block")
    if r > 2:                              # cabins with a ladder between them
        for y in range(6, nose):
            b.set(0, y, -R + 1, "ladder[facing=south]")
        for y in range(6, nose - 3, 5):
            room = Room(b, -R + 2, -R + 2, R - 2, R - 2, y, 3)
            for s in range(-2, 3):
                room.keep(0, s)
            furnish(room, b.rng.sample(["chest:" + LAB, "brewing_stand", "furnace", "plant", "lectern", "barrel:" + LAB], 2))
        b.fill(0, 6, R, 0, 7, R, "air")
    side = R + 4                           # the tower beside it
    for y in range(0, nose + 1):
        for x in (side, side + 2):
            for z in (-1, 1):
                b.set(x, y, z, "polished_deepslate" if y % 4 == 0 else "iron_bars")
        if y % 4 == 0:
            b.fill(side, y, -1, side + 2, y, 1, "polished_deepslate")
        b.set(side + 1, y, -1, "polished_deepslate"), b.set(side + 1, y, 0, "ladder[facing=south]")
    b.fill(R + 1, 5, 0, side, 5, 0, "yellow_concrete", keep=True)
    b.fill(R + 1, nose, 0, side, nose, 0, "yellow_concrete", keep=True)
    b.entry = None
    surroundings(b, 1)


@kind("ufo", ("plains", "desert", "savanna", "badlands", "forest", "snowy"))
def ufo(b: Build) -> None:
    glow, glass = tomorrow(b)
    r, y = b.pick(6, 9, 12), b.pick(6, 8, 10)
    metal = [("light_gray_concrete", 3), ("iron_block", 1)]
    for dy, w in ((-2, r * .45), (-1, r * .75), (0, r), (1, r * .85), (2, r * .55)):
        b.disc(0, 0, w, y + dy, y + dy, metal if dy else "polished_deepslate")
        if dy in (0, 1) and w > 3:
            b.disc(0, 0, r * .55, y + dy, y + dy, "air")
    b.disc(0, 0, r * .55, y - 1, y - 1, "light_gray_concrete")
    for i in range(round(r * 1.6)):
        a = i * 2 * math.pi / round(r * 1.6)
        b.set(round(math.cos(a) * r), y, round(math.sin(a) * r), glow)
    q = max(2, r * .42)
    b.disc(0, 0, q, y + 2, y + 2, "air")
    dome = [w for w in (math.sqrt(max(0, q * q - (dy / .8) ** 2)) for dy in range(0, 12)) if w >= 1]
    for dy, w in enumerate(dome):
        b.disc(0, 0, w, y + 2 + dy, y + 2 + dy, glass, inner=min(w - 1.1, dome[dy + 1]) if dy + 1 < len(dome) else -1)
    for yy in range(1, y - 1):             # the beam, and what it takes along
        w = 1.2 + (y - yy) * .28
        b.disc(0, 0, w, yy, yy, glass, inner=w - .8)
    b.fill(0, 1, 0, 0, y - 3, 0, "air"), b.entity(0, 2, 0, "cow", turn=45, NoGravity=True)
    b.disc(0, 0, 1.2, y - 2, y - 1, "air"), b.disc(0, 0, 2, y - 2, y - 2, glow, inner=1.3)
    for z in (-1, 1):
        b.set(0, y - 1, z, glass)
    k = int(r * .4)
    room = Room(b, -k, -k, k, k, y, 2)
    room.keep(0, 0, 1)
    furnish(room, ["chest:" + LAB, "brewing_stand", "enchanting_table", "chest:" + LAB])
    for i in range(3):                     # legs
        a = i * 2 * math.pi / 3 + .5
        line(b, (math.cos(a) * r * .65, y - 1, math.sin(a) * r * .65), (math.cos(a) * r * .85, 1, math.sin(a) * r * .85), "iron_block")
        b.set(round(math.cos(a) * r * .85), 0, round(math.sin(a) * r * .85), "polished_deepslate")
    b.entry = None
    surroundings(b, 1)


@kind("space_station", ("end",) + _SPACE)
def space_station(b: Build) -> None:
    """A wheel on an axle, held up by a mast."""
    glow, glass = tomorrow(b)
    r, y = b.pick(8, 11, 14), b.pick(7, 9, 11)
    for i in range(r * 16):                # the wheel is a tunnel
        a = i * 2 * math.pi / (r * 16)
        for dr in (-1, 0, 1):
            for dy in range(0, 5):
                x, z = round(math.cos(a) * (r + dr)), round(math.sin(a) * (r + dr))
                hollow = dr == 0 and 0 < dy < 4
                if hollow:
                    b.set(x, y + dy, z, "air")
                else:
                    b.set(x, y + dy, z, "smooth_quartz" if dy in (0, 4) else glass if dy == 2 and int(a * 12 / math.pi) % 3 else "white_concrete", keep=True)
    for i in range(r * 16):
        a = i * 2 * math.pi / (r * 16)
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        for dy in (1, 2, 3):
            b.set(x, y + dy, z, "air")
        b.set(x, y, z, glow if i % 24 == 0 else "light_gray_concrete")
    b.disc(0, 0, 3, y - 1, y + 5, "white_concrete"), b.disc(0, 0, 2, y + 1, y + 4, "air")
    b.disc(0, 0, 2, y, y, "light_gray_concrete"), b.disc(0, 0, 3, y + 6, y + 6, glass)
    for dx, _, dz in B.SIDES.values():     # spokes one can walk through
        for t in range(2, r):
            for w in (-1, 0, 1):
                for dy in range(0, 4):
                    x, z = dx * t + dz * w, dz * t + dx * w
                    if w == 0 and dy in (1, 2):
                        b.set(x, y + dy, z, "air")
                    elif 3 < t < r - 1:
                        b.set(x, y + dy, z, "white_concrete" if dy != 3 else glass, keep=True)
    b.disc(0, 0, 1, 0, y - 2, "polished_deepslate"), b.disc(0, 0, 3, 0, 0, "polished_deepslate")
    b.fill(0, 1, 1, 0, y, 1, "ladder[facing=south]")
    b.fill(0, 1, 0, 0, y, 0, "polished_deepslate")
    b.fill(0, y + 7, 0, 0, y + 9, 0, "iron_bars"), b.set(0, y + 10, 0, "lightning_rod[facing=up]")
    room = Room(b, -1, -1, 1, 1, y + 1, 3)
    for x, z in ((0, 1), (0, 0), (1, 0), (-1, 0), (0, -1)):
        room.keep(x, z)
    furnish(room, ["chest:" + LAB, "chest:" + LAB])
    b.entry = None
    surroundings(b, 0)


@kind("mech")
def mech(b: Build) -> None:
    """A robot taller than a house, with a cabin in its chest."""
    glow, glass = tomorrow(b)
    k = b.pick(1, 1, 2)
    accent = concrete(b.rng.choice(("red", "blue", "orange", "lime")))
    metal, dark = [("light_gray_concrete", 5), ("iron_block", 1)], "polished_deepslate"

    def box(x0, y0, z0, x1, y1, z1, what):
        lo = [min(p, q) for p, q in ((x0, x1), (y0, y1), (z0, z1))]
        hi = [max(p, q) for p, q in ((x0, x1), (y0, y1), (z0, z1))]
        b.fill(lo[0] * k, 1 + lo[1] * k, lo[2] * k, hi[0] * k + k - 1, 1 + hi[1] * k + k - 1, hi[2] * k + k - 1, what)
    big = b.size != "small"
    leg = 4 if big else 3
    for s in (-1, 1):
        x = 2 * s
        box(x - (s < 0), 0, -1, x + (s > 0), 0, 2, dark)                    # feet
        box(x, 1, 0, x, leg, 0, metal), box(x - (s < 0), leg // 2, 0, x + (s > 0), leg // 2, 1, accent)
    y = leg + 1
    box(-2, y, -1, 2, y, 1, dark)
    box(-3, y + 1, -1, 3, y + 5, 2, metal)                                  # the chest
    box(-3, y + 5, -1, 3, y + 5, 2, accent), box(-1, y + 1, 2, 1, y + 1, 2, accent)
    b.fill(-2 * k, 1 + (y + 2) * k, 0, 3 * k - 1, (y + 5) * k, 2 * k - 1, "air")    # the cabin
    box(-1, y + 2, 2, 1, y + 4, 2, glass)
    b.set(0, 1 + (y + 2) * k, 0, "smooth_quartz_stairs[facing=north]")
    b.set(-2 * k, 1 + (y + 2) * k, 0, "smooth_quartz"), b.set(-2 * k, 2 + (y + 2) * k, 0, sign("lever", face="floor", facing="north"))
    b.chest(2 * k, 1 + (y + 2) * k, 0, "west", LAB)
    for s in (-1, 1):                      # arms: one with a drill, one with a gun
        x = 4 * s
        box(x, y + 4, -1, x + s, y + 5, 1, accent)
        box(x + (s if big else 0), y + 1, 0, x + (s if big else 0), y + 3, 0, metal)
        box(x + (s if big else 0), y, 0, x + (s if big else 0), y + 1, 3, dark)
        box(x + (s if big else 0), y, 4, x + (s if big else 0), y, 4, "sea_lantern" if s > 0 else "iron_block")
    box(-1, y + 6, 0, 1, y + 8, 1, metal), box(-1, y + 7, 1, 1, y + 7, 1, glow)
    box(0, y + 6, 1, 0, y + 6, 1, dark)
    for s in (-1, 1):
        box(2 * s, y + 7, 0, 2 * s, y + 7, 0, accent)
        b.set(2 * k * s + (k - 1), 1 + (y + 8) * k, 0, "lightning_rod[facing=up]")
        box(s, y + 2, -2, s, y + 4, -2, dark), box(s, y + 1, -2, s, y + 1, -2, "magma_block")
    b.disc(0, 0, 6 * k, 0, 0, [("gray_concrete", 5), ("cracked_stone_bricks", 1)])
    b.entry = None
    surroundings(b, 1)


@kind("neon_tower")
def neon_tower(b: Build) -> None:
    glow, glass = tomorrow(b)
    r, tall = b.pick(3, 4, 5), b.pick(19, 25, 29)
    dark, other = "black_concrete", b.rng.choice(("magenta", "lime", "yellow", "cyan"))
    for y in range(0, tall + 1):           # a tower that twists
        a = y / tall * math.pi / 2
        for x in range(-r - 3, r + 4):
            for z in range(-r - 3, r + 4):
                u, v = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
                far = max(abs(u), abs(v))
                if far <= r + .4:
                    edge = far > r - .7
                    corner = min(abs(u), abs(v)) > r - .9
                    floor = y % 5 == 0
                    b.set(x, y, z, glow if corner else dark if edge and floor else glass if edge and y % 5 != 4 else
                          other + "_concrete" if edge else "gray_concrete" if floor else "air")
    b.fill(0, 1, 0, 0, tall - 1, 0, dark)
    for y in range(1, tall + 1):
        b.set(0, y, 1, "ladder[facing=south]")
    for y in range(0, tall - 4, 5):
        room = Room(b, -r + 2, -r + 2, r - 2, r - 2, y + 1, 4)
        for x in (-1, 0, 1):
            room.keep(x, 0), room.keep(x, 1), room.keep(x, 2)
        furnish(room, b.rng.sample(["bed:magenta", "chest:" + LAB, "plant", "jukebox", "brewing_stand", "enchanting_table", "bookshelf"], 3))
    b.fill(-1, 1, r, 1, 3, r, dark)
    entrance(b, 0, 1, r)
    b.fill(0, tall, 0, 0, tall + 1, 0, glow)
    b.set(0, tall + 2, 0, "end_rod[facing=up]")
    b.entry = (0, r + 1)
    surroundings(b, 3)
