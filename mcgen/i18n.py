"""Words of the window in Polish and English; names follow the game where it has them."""

from __future__ import annotations

LANGUAGES = {"pl": "Polski", "en": "English"}

# key: (Polish, English)
WORDS = {
    "app_title": ("mcgen — generator struktur do Minecrafta", "mcgen — structure generator for Minecraft"),
    "subtitle": ("Struktury do Minecrafta", "Structures for Minecraft"),
    "random": ("Losowo", "Random"),
    "building": ("Budowla", "Building"), "spawners": ("Przyzywacz potworów", "Monster spawner"),
    "biome": ("Biom", "Biome"), "options": ("Opcje", "Options"),
    "size": ("Wielkość", "Size"), "small": ("Mała", "Small"), "medium": ("Średnia", "Medium"), "large": ("Duża", "Large"),
    "wear": ("Stan", "Condition"), "new": ("Nowa", "New"), "overgrown": ("Zarośnięta", "Overgrown"),
    "ruined": ("Ruina", "Ruined"),
    "loot": ("Łup", "Loot"), "cellar": ("Piwnica", "Cellar"),
    "yes": ("Tak", "Yes"), "no": ("Nie", "No"),
    "generate": ("Generuj", "Generate"), "save": ("Zapisz", "Save"), "world": ("Świat", "World"),
    "name": ("Nazwa", "Name"), "other_folder": ("Inny folder…", "Another folder…"),
    "no_world": ("Wybierz folder", "Choose a folder"),
    "turn_left": ("Obróć w lewo", "Turn left"), "turn_right": ("Obróć w prawo", "Turn right"),
    "reset_view": ("Widok początkowy", "Reset view"), "layer": ("Warstwa", "Layer"),
    "empty_preview": ("Wybierz i naciśnij Generuj", "Choose and press Generate"),
    "working": ("Buduję…", "Building…"), "ready": ("Gotowe", "Ready"),
    "blocks": ("Bloki", "Blocks"), "error": ("Błąd", "Error"),
    "no_game": ("Nie znaleziono Minecrafta: podgląd w prostych kolorach", "Minecraft not found: preview in plain colours"),
    "bad_name": ("Wpisz nazwę: litery, cyfry, _ i -", "Type a name: letters, digits, _ and -"),
    "overwrite": ("Taka struktura już jest. Zastąpić ją?", "There is such a structure already. Replace it?"),
    "saved": ("Zapisano", "Saved"),
    "how_to": ("W grze (tryb kreatywny, włączone komendy):\n1. Wklej komendę na czacie.\n"
               "2. Postaw otrzymany blok struktur na ziemi.\n3. Kliknij go i naciśnij WCZYTAJ.",
               "In the game (creative mode, commands on):\n1. Paste the command into the chat.\n"
               "2. Put the structure block you get on the ground.\n3. Click it and press LOAD."),
    "by_hand": ("Ręcznie: nazwa {name}, położenie względne {place}", "By hand: name {name}, relative position {place}"),
    "copy": ("Kopiuj komendę", "Copy command"), "copied": ("Skopiowano", "Copied"), "close": ("Zamknij", "Close"),
    "sound_on": ("Dźwięk włączony", "Sound on"), "sound_off": ("Dźwięk wyciszony", "Sound off"),
    "language": ("Język", "Language"),
}

KIND_NAMES = {
    "cottage": ("Chatka", "Cottage"), "blacksmith": ("Kuźnia", "Blacksmith"),
    "alchemist": ("Dom alchemika", "Alchemist's house"), "library": ("Biblioteka", "Library"),
    "tavern": ("Karczma", "Tavern"), "bakery": ("Piekarnia", "Bakery"),
    "cartographer": ("Dom kartografa", "Cartographer's house"), "mason": ("Dom kamieniarza", "Mason's house"),
    "tailor": ("Dom krawca", "Tailor's house"), "butcher": ("Dom rzeźnika", "Butcher's house"),
    "farm": ("Farma", "Farm"), "stable": ("Stajnia", "Stable"), "greenhouse": ("Szklarnia", "Greenhouse"),
    "market": ("Targ", "Market"), "warehouse": ("Magazyn", "Warehouse"), "fisher": ("Chata rybaka", "Fisher's hut"),
    "mill": ("Wiatrak", "Windmill"), "church": ("Kościół", "Church"),
    "watchtower": ("Strażnica", "Watchtower"), "castle": ("Zamek", "Castle"), "gate": ("Brama", "Gate"),
    "prison": ("Więzienie", "Prison"), "wizard_tower": ("Wieża maga", "Wizard's tower"),
    "lighthouse": ("Latarnia morska", "Lighthouse"), "tree_house": ("Domek na drzewie", "Tree house"),
    "pagoda": ("Pagoda", "Pagoda"), "pyramid": ("Piramida", "Pyramid"), "temple": ("Świątynia", "Temple"),
    "well": ("Studnia", "Well"), "fountain": ("Fontanna", "Fountain"), "statue": ("Posąg", "Statue"),
    "bridge": ("Most", "Bridge"), "ship": ("Statek", "Ship"), "balloon": ("Balon", "Balloon"),
    "camp": ("Obóz", "Camp"), "graveyard": ("Cmentarz", "Graveyard"), "portal": ("Portal", "Portal"),
    "stone_circle": ("Kamienny krąg", "Stone circle"), "maze": ("Labirynt", "Maze"),
    "great_tree": ("Wielkie drzewo", "Great tree"), "spawner": ("Przyzywacz potworów", "Monster spawner"),
}

MOB_NAMES = {
    "zombie": ("Zombie", "Zombie"), "husk": ("Posuch", "Husk"), "drowned": ("Utopiec", "Drowned"),
    "skeleton": ("Szkielet", "Skeleton"), "stray": ("Tułacz", "Stray"), "bogged": ("Bagniak", "Bogged"),
    "wither_skeleton": ("Witherowy szkielet", "Wither Skeleton"), "spider": ("Pająk", "Spider"),
    "cave_spider": ("Pająk jaskiniowy", "Cave Spider"), "creeper": ("Creeper", "Creeper"),
    "silverfish": ("Rybik cukrowy", "Silverfish"), "slime": ("Szlam", "Slime"),
    "magma_cube": ("Kostka magmy", "Magma Cube"), "blaze": ("Płomyk", "Blaze"), "ghast": ("Ghast", "Ghast"),
    "enderman": ("Enderman", "Enderman"), "witch": ("Wiedźma", "Witch"), "pillager": ("Rozbójnik", "Pillager"),
    "vindicator": ("Obrońca", "Vindicator"), "piglin": ("Piglin", "Piglin"),
    "zombified_piglin": ("Zzombifikowany piglin", "Zombified Piglin"), "hoglin": ("Hoglin", "Hoglin"),
    "guardian": ("Strażnik", "Guardian"), "breeze": ("Wichrzyk", "Breeze"),
}

BIOME_NAMES = {
    "plains": ("Równiny", "Plains"), "forest": ("Lasy", "Forest"), "birch_forest": ("Las brzozowy", "Birch Forest"),
    "dark_forest": ("Gęsty las", "Dark Forest"), "pale_garden": ("Blady ogród", "Pale Garden"),
    "cherry": ("Wiśniowy gaj", "Cherry Grove"), "taiga": ("Tajga", "Taiga"),
    "snowy": ("Śnieżne równiny", "Snowy Plains"), "mountains": ("Skaliste szczyty", "Stony Peaks"),
    "desert": ("Pustynia", "Desert"), "savanna": ("Sawanna", "Savanna"), "badlands": ("Badlandy", "Badlands"),
    "jungle": ("Dżungla", "Jungle"), "swamp": ("Bagna", "Swamp"), "mangrove": ("Las namorzynowy", "Mangrove Swamp"),
    "beach": ("Plaża", "Beach"), "mushroom": ("Pola grzybowe", "Mushroom Fields"),
    "lush_caves": ("Bujne jaskinie", "Lush Caves"), "dripstone": ("Jaskinie naciekowe", "Dripstone Caves"),
    "deep_dark": ("Mroczna głębia", "Deep Dark"), "nether_wastes": ("Netherowe pustkowia", "Nether Wastes"),
    "crimson_forest": ("Szkarłatny las", "Crimson Forest"), "warped_forest": ("Spaczony las", "Warped Forest"),
    "soul_valley": ("Dolina dusz", "Soul Sand Valley"), "basalt": ("Bazaltowe delty", "Basalt Deltas"),
    "end": ("End", "The End"),
}


def tr(language: str, key: str) -> str:
    which = 0 if language == "pl" else 1
    for table in (WORDS, KIND_NAMES, MOB_NAMES, BIOME_NAMES):
        if key in table:
            return table[key][which]
    return key
