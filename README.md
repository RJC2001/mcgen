# MCgen

Random structure generator for **Minecraft: Java Edition 1.21.4 or newer**: buildings,
terrain, vehicles, farms and machines of up to 32×32×32 blocks, and whole cities and labyrinths made of
many such parts. They are saved as `.nbt` files that the game loads without any mods. A desktop window (Polish/English) shows the structure in 3D.

![MCgen icon](assets/icon.png)

## Installation

**[Download the installer: mcgen-setup.exe](https://github.com/RJC2001/mcgen/releases/latest/download/mcgen-setup.exe)**
and run it (Windows 10 or 11, 64-bit). Python is not needed. To update, run the
new installer again.

The installer is not signed, so Windows may show "Windows protected your PC":
choose *More info*, then *Run anyway*.

**Po polsku:** pobierz [instalator mcgen-setup.exe](https://github.com/RJC2001/mcgen/releases/latest/download/mcgen-setup.exe)
i go uruchom. Python nie jest potrzebny. Jeśli Windows pokaże okno „System
Windows ochronił ten komputer”, kliknij *Więcej informacji*, a potem *Uruchom
mimo to*. Struktury działają w Minecrafcie Java Edition od wersji 1.21.4.

## Putting a structure into a world

1. Choose, press **Generate**, choose the world and press **Save**.
2. Copy one of the two commands and paste it into the chat of the game (creative
   mode, commands allowed):
   - `/place template …` puts the structure where you stand, with no block at all;
   - `/give …` hands you a structure block that is already filled in. Put it on
     the ground, click it and press **LOAD**. The structure takes its place.
3. Ships and the like go on the surface of water, wrecks and domes on the seabed;
   the window says so.

The three small buttons beside **Generate** keep your settings: the book and quill
saves them to a file, the green book loads such a file and the arrow restores the
defaults. The program starts with the settings saved last.

A **city** is a folder of parts in `generated/minecraft/structure/<name>`. Only
`<name>/start` has to be loaded: its command blocks put all the others in their
places around you and then vanish. Command blocks must be allowed.

**Po polsku:** wybierz budowlę, naciśnij *Generuj*, wskaż świat i *Zapisz*.
Skopiuj jedną z dwóch komend i wklej ją na czacie gry (tryb kreatywny, włączone
komendy). Pierwsza stawia strukturę od razu, druga daje gotowy blok struktur:
postaw go, kliknij i naciśnij *WCZYTAJ* — struktura go zastąpi. Miasto to folder
wielu części, które rozstawia jedna, `start`.

Trzy małe przyciski obok *Generuj* pilnują ustawień: książka z piórem zapisuje
je do pliku, zielona księga wczytuje taki plik, a strzałka przywraca domyślne.
Program uruchamia się z ustawieniami zapisanymi ostatnio.

Files are written for Minecraft 1.21.4; newer versions convert them when they
load them. The newest creatures and biomes need a newer game; the window says so.

## What it builds

- 504 buildings in 32 styles, at least 15 in each: Quiet village, Sword and magic, Elven woods,
  Mountain halls, Cloud kingdom, Necropolis, Pit of hell, Orc horde, Misty
  marshes, Arabian nights, Old gods, Imperial East, Northern saga, Black flag,
  Wild West, Fairyland, House of horror, Brass and steam (steampunk), Oil and
  steel (dieselpunk), Big city, Neon night (cyberpunk), Green tomorrow
  (solarpunk), After the end and Space age.
- Eight of the styles were not built by human hands: Alien worlds, Great swarm,
  Living flesh, Abyssal whispers, Fungal wilds, Pure magic, Dreamscape and Wrath
  of elements, from a toadstool palace and a beating heart to a tripod, a house
  in a flask and stairs without end.
- Rooms are furnished, and redstone works inside: doors with buttons, lamps with
  switches, gates and footbridges moved by pistons. It can be turned off.
- 47 cities, fleets and labyrinths larger than one structure can be: on land with
  walls and gates, in the sky, on the water, under it, and below the ground. Star
  fleets and cities in the sky hang there without any support.
- The other tabs are divided into themes as well, 15 things or more in each:
  - **Vehicles** (65): City streets, Knights' road, Under sail, Magic rides, Age
    of steam and Star fleet, from a hay cart and a galley to a hut on hen's legs
    and star ships that hang in the sky.
  - **Decor** (68): Green parks, Giants' toys, Days of old, Old wonders, Dark
    secrets and Future lights.
  - **Water** (52): Ports and lakes, The deep, Sunken kingdoms, Steel and brine.
  - **Crops** (38): Golden fields, Witch garden, Future harvest.
  - **Land** (53): The wilds, Rocks and peaks, Marvels, such as islands in the sky,
    a tower that broke into floating slices or a mountain with its mirror image.
  - **Redstone** that works (29): Cogs and pistons, Games and traps, such as a code
    lock, a melon harvester, a wheel of fortune or a corridor of darts.
- 13 magic buttons, such as healing, weather or fireworks: a post by any
  building, whatever its kind. 15 events happen only where they fit: gates open,
  lights go out, walls turn to glass, raiders or guests come. A turned or mirrored
  building works the same. They need command blocks to be turned on; without your
  choice there are none.
- Homes for 44 animals, villagers and golems, which live there, and
  lairs with a spawner for 47 mobs: every spawn egg of the game but the Wither
  and the Ender Dragon, which wreck the land.
- 44 biomes, up to the ice caves of 26.4, with their own materials and plants. Each kind is offered only in
  the biomes where it makes sense.
- Nearly everything can stand on the ground, on an island in the sky, or hang in
  the air with no ground at all. Only sand, gravel and the like fall in the game,
  so islands and buildings in the air have none of these over a gap.
- Three sizes; new, overgrown or ruined; with or without loot and a cellar.
- Any choice can be left to the dice.
- Only the building and its ground are saved, so the land around stays as it is.

## The window

Turn the preview with the mouse, zoom with the wheel, and lower the layer
slider to look inside. Textures, icons, letters and mouse pointers are read
from the copy of Minecraft installed on the computer; none of them come with
MCgen. Without the game everything works too, with a preview in plain colours.

## Running from source

Python 3.11+ with Tkinter:

```powershell
python -m pip install numpy pillow
python run_gui.py
python -m mcgen --kind blacksmith --biome taiga --size large --seed 5 forge.nbt
python -m mcgen --help
python -m unittest tests.test_structures
```

The same seed and choices give the same structure in the same version of MCgen.

## Building the installer

```powershell
python -m pip install pyinstaller numpy pillow
winget install JRSoftware.InnoSetup
powershell -ExecutionPolicy Bypass -File packaging\build.ps1
```

Every change of the program on `main` makes GitHub build the installer, try it
out and put it under the download link above.

## Licence

MIT. NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH
MOJANG OR MICROSOFT.
