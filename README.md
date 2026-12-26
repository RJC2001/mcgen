# mcgen

Random structure generator for **Minecraft: Java Edition**: small buildings of
up to 32×32×32 blocks, saved as `.nbt` files that a structure block loads
without any mods. A desktop window (Polish/English) shows the structure in 3D.

![mcgen icon](assets/icon.png)

## Installation

**[Download the installer: mcgen-setup.exe](https://github.com/RJC2001/mcgen/releases/latest/download/mcgen-setup.exe)**
and run it (Windows 10 or 11, 64-bit). Python is not needed. To update, run the
new installer again.

The installer is not signed, so Windows may show "Windows protected your PC":
choose *More info*, then *Run anyway*.

**Po polsku:** pobierz [instalator mcgen-setup.exe](https://github.com/RJC2001/mcgen/releases/latest/download/mcgen-setup.exe)
i go uruchom. Python nie jest potrzebny. Jeśli Windows pokaże okno „System
Windows ochronił ten komputer”, kliknij *Więcej informacji*, a potem *Uruchom
mimo to*.

## Putting a structure into a world

1. Choose, press **Generate**, choose the world and press **Save**.
2. Press **Copy command** and paste it into the chat of the game (creative
   mode, commands allowed). You get a structure block that is already filled in.
3. Put it on the ground, click it and press **LOAD**.

**Po polsku:** wybierz budowlę, naciśnij *Generuj*, wskaż świat i *Zapisz*.
Potem *Kopiuj komendę*, wklej ją na czacie gry (tryb kreatywny, włączone
komendy), postaw otrzymany blok struktur na ziemi, kliknij go i naciśnij
*WCZYTAJ*.

Files are written for Minecraft 1.21.4; newer versions convert them when they
load them.

## What it builds

- 40 kinds of buildings: a cottage, blacksmith, alchemist, library, tavern,
  bakery, windmill, church, castle, prison, wizard's tower, lighthouse, tree
  house, pagoda, pyramid, ship, balloon, graveyard, maze and more.
- Lairs with a monster spawner for 24 mobs, each in a place that suits it.
- 26 biomes, from plains to the End, with their own materials, plants and trees.
- Three sizes; new, overgrown or ruined; with or without loot and a cellar.
- Any choice can be left to the dice.
- Only the building and its ground are saved, so the land around stays as it is.

## The window

Turn the preview with the mouse, zoom with the wheel, and lower the layer
slider to look inside. Textures, icons, letters and mouse pointers are read
from the copy of Minecraft installed on the computer; none of them come with
mcgen. Without the game everything works too, with a preview in plain colours.

## Running from source

Python 3.11+ with Tkinter:

```powershell
python -m pip install numpy pillow
python run_gui.py
python -m mcgen --kind blacksmith --biome taiga --size large --seed 5 forge.nbt
python -m mcgen --help
python -m unittest tests.test_structures
```

The same seed and choices give the same structure in the same version of mcgen.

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
