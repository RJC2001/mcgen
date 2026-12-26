"""Builds every kind in many ways and checks what the game would mind.

Run with ``python -m unittest`` (a minute or so).
"""

import random
import unittest

from mcgen import blocks as B
from mcgen import nbt
from mcgen.assets import Assets, find_jars
from mcgen.generator import KINDS, SIZES, WEARS, Config, generate, to_nbt
from mcgen.lairs import LAIRS
from mcgen.paths import find_game_dir, structure_name
from mcgen.styles import STYLES


def samples(every: int = 1):
    """One structure of every kind (and monster) in every size, biomes and wear by turns."""
    rng = random.Random(7)
    jobs = [(k, "random") for k in KINDS if k != "spawner"] + [("spawner", m) for m in LAIRS]
    for i, (kind, mob) in enumerate(jobs):
        for j, size in enumerate(SIZES):
            for n in range(every):
                yield Config(kind=kind, mob=mob, size=size, wear=WEARS[(i + j + n) % 3],
                             biome=rng.choice(list(STYLES)), cellar=rng.choice(("yes", "no"))), rng.randrange(2 ** 32)


class Structures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        jars = find_jars(find_game_dir())
        cls.assets = Assets(jars[0]) if jars else None

    def test_every_kind(self):
        seen = set()
        for config, seed in samples(3):
            with self.subTest(config=config, seed=seed):
                s = generate(config, seed)
                self.assertLessEqual(max(s.size), 32)
                self.assertTrue(all(0 <= p[i] < s.size[i] for p in s.cells for i in range(3)))
                self.assertGreater(len(s.materials()), 3)
                if config.kind == "spawner":
                    spots = [p for p, b in s.cells.items() if b.name == "spawner"]
                    self.assertEqual(len(spots), 1)
                    self.assertEqual(s.data[spots[0]]["SpawnData"]["entity"]["id"], "minecraft:" + config.mob)
                for p in s.data:
                    self.assertIn(s.cells[p].name, ("chest", "barrel", "spawner"))
                loose = [(p, str(b)) for p, b in s.cells.items() if p[1] > 0 and not B.held(s.cells, p)]
                self.assertEqual(loose, [])
                seen |= set(s.cells.values())
        if self.assets:                    # every block and property is one the game knows
            for state in seen - {B.AIR}:
                with self.subTest(state=str(state)):
                    self.assertTrue(self.assets.known(state))

    def test_nothing_hangs_in_the_air(self):
        magic = ("balloon", "wizard_tower", "portal", "spawner")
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
