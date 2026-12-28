"""Builds every kind in many ways and checks what the game would mind.

Run with ``python -m unittest`` (some minutes); with ``PART=0/4`` in the environment
only the first of four parts, so that several can run side by side.
"""

import os
import random
import unittest

from mcgen import blocks as B
from mcgen import nbt
from mcgen.aloft import HOVER, NATIVE, SOARING, STANDS
from mcgen.animals import ANIMALS
from mcgen.assets import Assets, find_jars
from mcgen.events import EVENTS, FITS
from mcgen.gadgets import GADGETS
from mcgen.generator import KINDS, SIZES, WEARS, Config, files, generate, give_command, place, suited, to_nbt
from mcgen.kinds import ERAS, ORDER, SHOWN, TABS, THEMES
from mcgen.lairs import LAIRS
from mcgen.paths import find_game_dir, structure_name
from mcgen.styles import STYLES


PART, PARTS = map(int, os.environ.get("PART", "0/1").split("/"))
SINGLE = {k: v for k, v in KINDS.items() if v.group != "cities"}           # those that fit into one structure


def part(things) -> list:
    """This part's share of them, each with its number."""
    return list(enumerate(things))[PART::PARTS]


def samples(every: int = 1):
    """One structure of every kind (and monster, and animal) in every size, biomes and wear by turns."""
    rng = random.Random(7)
    jobs = [(k, "random") for k in SINGLE if k not in ("spawner", "habitat")] + [("spawner", m) for m in LAIRS] + \
        [("habitat", m) for m in ANIMALS]
    for i, (kind, mob) in part(jobs):
        rng.seed(i)
        for j, size in enumerate(SIZES):
            for n in range(every):
                yield Config(kind=kind, mob=mob, size=size, wear=WEARS[(i + j + n) % 3],
                             biome=rng.choice(sorted(suited(Config(kind=kind, mob=mob)))), cellar=rng.choice(("yes", "no"))), rng.randrange(2 ** 32)


class Structures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        jars = find_jars(find_game_dir())
        cls.assets = Assets(jars[0]) if jars else None

    def test_every_kind(self):
        seen = set()
        for config, seed in samples(2):
            with self.subTest(config=config, seed=seed):
                s = generate(config, seed)
                self.assertLessEqual(max(s.size), 32)
                self.assertTrue(all(0 <= p[i] < s.size[i] for p in s.cells for i in range(3)))
                self.assertGreater(len(s.materials()), 0 if s.config.group == "nature" else 3)
                if config.kind == "spawner":
                    spots = [p for p, b in s.cells.items() if b.name == "spawner"]
                    self.assertEqual(len(spots), 1)
                    self.assertEqual(s.data[spots[0]]["SpawnData"]["entity"]["id"], "minecraft:" + {
                        "spider_jockey": "spider", "chicken_jockey": "chicken", "baby_zombie": "zombie", "charged_creeper": "creeper"}.get(config.mob, config.mob))
                for p in s.data:
                    self.assertIn(s.cells[p].name, ("chest", "trapped_chest", "barrel", "spawner", "dispenser", "dropper", "command_block",
                                                          "chain_command_block") + ((s.cells[p].name,) if s.cells[p].name.endswith("_sign") else ()))
                if config.kind == "habitat":
                    self.assertGreater(len([e for e in s.entities if e[2]["id"] == "minecraft:" + config.mob]), 0)
                for p, _, _ in s.entities:
                    self.assertTrue(all(0 <= p[i] < s.size[i] for i in range(3)))
                loose = [(p, str(b)) for p, b in s.cells.items() if p[1] > 0 and not B.held(s.cells, p)]
                self.assertEqual(loose, [])
                seen |= set(s.cells.values())
        if self.assets:                    # every block and property is one the game knows
            for state in seen - {B.AIR}:
                with self.subTest(state=str(state)):
                    self.assertTrue(self.assets.known(state))

    def test_nothing_hangs_in_the_air(self):
        magic = (*(k for era in ("alien", "arcane", "dreams", "elements", "whispers", "spores") for k in ORDER[era]), "wizard_tower", "portal", "spawner", "ghost_ship", *HOVER, *SOARING, *NATIVE)
        for i, kind in part(k for k in SINGLE if k not in magic):
            s = generate(Config(kind=kind, size=SIZES[i % 3], wear="new", stand="ground"), i)
            self.assertEqual({s.cells[p].name for p in self._loose(s)}, set(), kind)

    def test_up_in_the_air(self):
        """An island or a building without land holds together: nothing in it would fall or run out in the game."""
        found = {"island": 0, "air": 0}
        for i, kind in part(k for k, v in SINGLE.items() if v.place == "ground"):
            how = STANDS[1 + (i + i // 8) % 2]
            s = generate(Config(kind=kind, size=SIZES[i % 3], stand=how), i)
            found[s.config.stand] += 1
            self.assertLess(s.ground, 0, kind)
            self.assertLess(place(s)[1], 49, kind)           # as far as a structure block reaches
            for (x, y, z), b in s.cells.items():
                below = s.cells.get((x, y - 1, z), B.AIR)
                if b.name in B.FALLING or b.name.endswith("_concrete_powder"):
                    self.assertNotEqual(below, B.AIR, (kind, b.name))
                if b.name in ("water", "lava") and kind != "falls_island":
                    self.assertIn((x, y - 1, z), s.cells, (kind, b.name))
        self.assertGreater(min(found.values()), 0)

    def test_nothing_holds_up_what_flies(self):
        """No mast, ladder or tube between the land and what hovers over it."""
        for i, kind in part(k for k in HOVER if k not in ("balloon", "cloud_bed", "cloud_chariot", "moon_house", "hover_bike", "star_fighter", "space_freighter")):
            s = generate(Config(kind=kind, size=SIZES[i % 3], stand="ground", wear="new", gadget="no"), i)
            self.assertGreater(len(self._loose(s)), 60, kind)

    @staticmethod
    def _loose(s) -> set:
        """What has no way to the ground through other blocks."""
        solid = {p for p, b in s.cells.items() if b != B.AIR}
        queue = [p for p in solid if p[1] <= s.ground]
        solid -= set(queue)
        while queue:
            x, y, z = queue.pop()
            near = {(x + a, y + b, z + c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)} & solid
            solid -= near
            queue += near
        return solid

    def test_rows_are_full(self):
        for keys in (*SHOWN.values(), *(keys for group, keys in ORDER.items() if group not in THEMES)):
            self.assertEqual(len(keys), len(set(keys)))
            self.assertTrue(len(keys) == 1 or (len(keys) + 1) % 8 == 0)
        for table, row in ((LAIRS, 16), (ANIMALS, 15), (STYLES, 15)):
            self.assertEqual((len(table) + 1) % row, 0)

    def test_random_kind_stays_in_its_tab(self):
        for tab, themes in THEMES.items():             # every kind of a tab has its theme
            self.assertEqual({k for theme in themes for k in SHOWN[theme]} & set(ORDER[tab]), set(ORDER[tab]))
        for group in (*TABS, *ERAS, *SHOWN):
            for seed in range(6):
                s = generate(Config(group=group, size="small"), seed)
                if group in SHOWN:
                    self.assertIn(s.config.kind, SHOWN[group])
                    continue
                self.assertIn(s.config.group, TABS.get(group, (group,)))

    def test_biomes_make_sense(self):
        for biome, kind, fits in (("deep_dark", "farm", False), ("deep_dark", "library", True), ("nether_wastes", "pond", False),
                                  ("ocean", "cottage", False), ("ocean", "coral_reef", True), ("end", "school", False)):
            self.assertEqual(biome in suited(Config(kind=kind)), fits, kind)
        with self.assertRaises(ValueError):
            generate(Config(kind="farm", biome="deep_dark"), 1)
        self.assertFalse({"wither", "ender_dragon"} & set(LAIRS))       # they would wreck the land
        for biome in STYLES:
            self.assertTrue(any(biome in kind.biomes for kind in KINDS.values()), biome)

    def test_trees_only_where_they_grow(self):
        for biome in ("deep_dark", "dripstone", "sulfur_caves", "ice_caves", "end", "basalt", "nether_wastes", "soul_valley"):
            for i, kind in part(k for k, v in SINGLE.items() if biome in v.biomes and k != "habitat_dome"):
                s = generate(Config(kind=kind, biome=biome, size=SIZES[i % 3], wear="new"), i)
                self.assertFalse([p for p, b in s.cells.items() if b.name.endswith("_leaves")], (kind, biome))

    def test_sandstone_only_by_the_sand(self):
        for i, (key, kind) in part(SINGLE.items()):
            for biome in set(kind.biomes) - {"desert", "badlands", "eroded_badlands", "beach", "ocean", "warm_ocean", "frozen_ocean"}:
                if key not in ("spawner", "habitat", "playground"):
                    s = generate(Config(kind=key, biome=biome, size="small"), i)
                    self.assertFalse([b.name for b in s.cells.values() if "sandstone" in b.name], (key, biome))

    def test_every_gadget(self):
        """A post stands by nearly any building, and its button reaches all its commands."""
        missing = 0
        kinds = [k for k, v in SINGLE.items() if v.place != "seabed"]
        for i, key in part(kinds):
            what = list(GADGETS)[i % len(GADGETS)]
            s = generate(Config(kind=key, gadget=what, size=SIZES[i % 3]), i)
            if s.config.gadget == "no":
                missing += 1
                continue
            for x, y, z in (p for p, b in s.cells.items() if b.name == "stone_button" and b.get("face") == "wall"):
                if s.cells.get((x, y - 1, z - 1), B.AIR).name == "command_block":
                    found = [s.data.get((x, y - 1 - n, z - 1), {}).get("Command") for n in range(len(GADGETS[what][2]))]
                    if found == [c.lstrip("?") for c in GADGETS[what][2]]:
                        break
            else:
                self.fail(f"{key}: no {what}")
        self.assertLess(missing, len(kinds) / 20)
        self.assertEqual(generate(Config(kind="coral_reef", gadget="heal"), 1).config.gadget, "no")

    def test_events(self):
        """What happens to a building is tied to the command blocks, never to a place in the world."""
        failed = []
        for n, what in enumerate(EVENTS):
            for i, key in part(sorted(FITS[what])[n % 4::4]):
                s = generate(Config(kind=key, gadget=what, size=SIZES[i % 3]), i)
                if s.config.gadget == "no":
                    failed.append((what, key))
                    continue
                self.assertLessEqual(max(s.size), 32)
                texts = [s.data[p]["Command"] for p, b in s.cells.items() if b.name.endswith("command_block")]
                self.assertTrue(texts, (what, key))
                for fill in (t.split() for t in texts if t.startswith("fill ")):
                    self.assertTrue(all(w.startswith("~") for w in fill[1:7]), fill)
                    r, low, high = int(fill[4][1:]), int(fill[2][1:] or 0), int(fill[5][1:] or 0)
                    self.assertEqual((fill[1], fill[3], fill[6]), (f"~-{r}", f"~-{r}", f"~{r}"))
                    self.assertLessEqual((2 * r + 1) ** 2 * (high - low + 1), 32768)
        self.assertLess(len(failed), 12, failed)
        self.assertTrue(Config(kind="cottage", gadget="gate").errors())
        self.assertEqual(generate(Config(gadget="gate"), 3).config.kind in FITS["gate"], True)

    def test_cities(self):
        """Every part fits into a structure, no place is missing, and the command blocks know them all."""
        for i, (key, kind) in part((k, v) for k, v in KINDS.items() if v.group == "cities"):
            s = generate(Config(kind=key, size="medium" if i % 6 == 0 else "small"), i)
            made = files(s, "town")
            self.assertEqual(len(made), len(s.parts) + 1)
            whole = {}
            for name, ((x0, y0, z0), p) in s.parts.items():
                self.assertLessEqual(max(p.size), 32, (key, name))
                self.assertTrue(all(0 <= c[n] < p.size[n] for c in p.cells for n in range(3)), (key, name))
                whole |= {(x + x0, y + y0 + s.ground, z + z0): b for (x, y, z), b in p.cells.items()}
            self.assertEqual({p: b for p, b in s.cells.items() if whole.get(p) != b}, {}, key)
            start = nbt.loads(made["town/start"])
            orders = [b["nbt"]["Command"] for b in start["blocks"] if "nbt" in b]
            self.assertEqual({o.split()[2] for o in orders if o.startswith("place")}, {"minecraft:" + n for n in made if n != "town/start"})
            self.assertTrue(all(w.startswith("~") for o in orders for w in o.split()[3 if o.startswith("place") else 1:][:3]), key)
            if self.assets:
                for state in set(s.cells.values()) - {B.AIR}:
                    self.assertTrue(self.assets.known(state), (key, str(state)))

    def test_place_of_the_block(self):
        """The structure block stands on a place that the structure fills, so nothing of it is left."""
        for i, (key, kind) in part((k, v) for k, v in SINGLE.items() if v.place != "surface"):
            s = generate(Config(kind=key, size="small"), i)
            to_nbt(s)
            x, y, z = (-n for n in place(s))
            if s.ground < 0:               # it hangs above the structure block
                self.assertLess(y, 0, key)
                continue
            self.assertEqual(y, s.ground + 1)
            self.assertIn((x, y, z), s.cells, key)
            self.assertIn(s.cells[x, y, z].name, ("air", "water"), key)
            self.assertLessEqual(len(give_command(structure_name(s.suggested_name()), s)), 256)

    def test_redstone(self):
        """Doors, lamps and gates that work are there, and only when wanted."""
        works = ("sticky_piston", "redstone_lamp", "iron_door", "dispenser", "dropper")
        found = {}
        for choice in ("yes", "no"):
            found[choice] = sum(any(b.name in works for b in generate(Config(kind=k, size="medium", redstone=choice), 1).cells.values())
                                for g in ERAS for k in ORDER[g][::9])
        self.assertGreater(found["yes"], 2 * found["no"])

    def test_same_seed(self):
        for config, seed in list(samples())[::9]:
            self.assertEqual(to_nbt(generate(config, seed)), to_nbt(generate(config, seed)))

    def test_file(self):
        s = generate(Config(kind="blacksmith", loot="yes"), 5)
        data = nbt.loads(to_nbt(s))
        self.assertEqual(data["size"], list(s.size))
        self.assertEqual(len(data["blocks"]), len(s.cells))
        self.assertTrue(any("LootTable" in b.get("nbt", {}) for b in data["blocks"]))

    def test_names(self):
        self.assertEqual(structure_name("Kuźnia w Tajdze.nbt"), "kuznia_w_tajdze")
        self.assertEqual(structure_name("../../zły"), "zly")


if __name__ == "__main__":
    unittest.main()
