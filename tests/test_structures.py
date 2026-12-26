"""Builds every kind in many ways and checks what the game would mind.

Run with ``python -m unittest`` (a minute or so).
"""

import random
import unittest

from mcgen import blocks as B
from mcgen import nbt
from mcgen.animals import ANIMALS
from mcgen.assets import Assets, find_jars
from mcgen.events import EVENTS, FITS
from mcgen.gadgets import GADGETS
from mcgen.generator import KINDS, SIZES, WEARS, Config, generate, suited, to_nbt
from mcgen.kinds import ERAS, ORDER, TABS
from mcgen.lairs import LAIRS
from mcgen.paths import find_game_dir, structure_name
from mcgen.styles import STYLES


def samples(every: int = 1):
    """One structure of every kind (and monster, and animal) in every size, biomes and wear by turns."""
    rng = random.Random(7)
    jobs = [(k, "random") for k in KINDS if k not in ("spawner", "habitat")] + [("spawner", m) for m in LAIRS] + \
        [("habitat", m) for m in ANIMALS]
    for i, (kind, mob) in enumerate(jobs):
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
                        "spider_jockey": "spider", "chicken_jockey": "chicken"}.get(config.mob, config.mob))
                for p in s.data:
                    self.assertIn(s.cells[p].name, ("chest", "barrel", "spawner", "dispenser", "dropper", "command_block",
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
        magic = ("balloon", "wizard_tower", "portal", "spawner", "floating_island", "ufo", "hover_house")
        for i, kind in enumerate(k for k in KINDS if k not in magic):
            s = generate(Config(kind=kind, size=SIZES[i % 3], wear="new"), i)
            solid = {p for p, b in s.cells.items() if b != B.AIR}
            queue = [p for p in solid if p[1] <= s.ground]
            solid -= set(queue)
            while queue:
                x, y, z = queue.pop()
                near = {(x + a, y + b, z + c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)} & solid
                solid -= near
                queue += near
            self.assertEqual({s.cells[p].name for p in solid}, set(), kind)

    def test_rows_are_full(self):
        for keys in ORDER.values():
            self.assertTrue(len(keys) == 1 or (len(keys) + 1) % 8 == 0)
        for table, row in ((LAIRS, 15), (ANIMALS, 15), (STYLES, 14)):
            self.assertEqual((len(table) + 1) % row, 0)

    def test_random_kind_stays_in_its_tab(self):
        for group in (*TABS, *ERAS):
            for seed in range(6):
                s = generate(Config(group=group, size="small"), seed)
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
        for biome in ("deep_dark", "dripstone", "sulfur_caves", "end", "basalt", "nether_wastes", "soul_valley"):
            for i, kind in enumerate(k for k, v in KINDS.items() if biome in v.biomes and k != "habitat_dome"):
                s = generate(Config(kind=kind, biome=biome, size=SIZES[i % 3], wear="new"), i)
                self.assertFalse([p for p, b in s.cells.items() if b.name.endswith("_leaves")], (kind, biome))

    def test_sandstone_only_by_the_sand(self):
        for i, (key, kind) in enumerate(KINDS.items()):
            for biome in set(kind.biomes) - {"desert", "badlands", "beach", "ocean", "warm_ocean", "frozen_ocean"}:
                if key not in ("spawner", "habitat", "playground"):
                    s = generate(Config(kind=key, biome=biome, size="small"), i)
                    self.assertFalse([b.name for b in s.cells.values() if "sandstone" in b.name], (key, biome))

    def test_every_gadget(self):
        """A post stands by nearly any building, and its button reaches all its commands."""
        missing = 0
        kinds = [k for k, v in KINDS.items() if v.place != "seabed"]
        for i, key in enumerate(kinds):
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
            for i, key in enumerate(sorted(FITS[what])[n % 4::4]):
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
