# ViceCityGoPros

**A GoPro for your helmet and your car, for GTA VI on PC.** By DatSavageCactus.

This is version 1.0.0, for offline story mode.

## What it does

- **On your helmet:** a HERO camera on top, on the left or on the right. It comes on with any of the game's helmets and goes when the helmet goes, for Jason and Lucia.
- **On your car:** a suction cup on the side, a pole on the rear window or a long pole at the back. Stop the car and the mod finds a place on its body. It stays on when you get out. Cars only, no bikes or quads.
- **Move it where you want it.** Sliders for each mount, kept for each kind of helmet and each car.

The cameras are there for the look: you can't see or record through them. Everything is free.

## Requirements

- GTA VI 1.0.2.1. Other versions aren't supported.
- **VISE 1.0.1:** [download](https://github.com/letilav0/VISE/releases/download/v1.0.1/VISE-Runner-Bundle-1.0.1-windows-x64.zip). The mod needs `vise-luau.asi` and `vise-vfs.asi` in `plugins`, and VISE's `scripts\lib` files.
- 64-bit Windows 10 or 11, or Linux with Python 3.

**Two other mods give you the controls.** Neither is required, but without both the camera just sits on top of your helmet:

| You want to | You need |
|---|---|
| Use the car mounts, and move the camera with sliders | [BikeLifeVice](https://github.com/DatSavageCactus/BikeLifeVice) 1.4.1, in its F1 menu under GoPro |
| Pick the helmet mount in the wardrobe | [ViceCityHelmets](https://github.com/DatSavageCactus/ViceCityHelmets), under Accessories > Helmets > GoPros |

It has only been played on Linux with VODKA 0.9.2, and the setup hasn't been tried on a Windows PC yet.

## Install

1. Close the game and back up your saves.
2. Download the zip from [Releases](https://github.com/DatSavageCactus/ViceCityGoPros/releases) and extract it into the folder that holds `vodka.exe`, so its `scripts` folder merges with yours.
3. **Run the setup once.** Open the new `GoProSetup` folder.
   - Windows: double-click `Setup.cmd`.
   - Linux: run `sh setup.sh` in that folder.

   If it asks for your GTA VI folder, paste the one with `game_scarlett_master.exe` and `levels.rpf` in it. At the end it says `IT WORKED` or what went wrong. You can run it again any time.
4. Start the game. `vise.log` should say `GoPro: 1.0.0 ready`.

## Why there is a setup

The camera and the mounts are our own shapes, but they borrow their materials from a small camera in the game. We can't share the game's files, so the setup makes the models on your PC from your own copy. It only reads the game's files. The models go into `mods\stream\addon`. If you have no `vise-vfs.ini`, it adds one that turns on `mods\stream` only.

On Windows it downloads Python (14 MB) from nuget.org for that one run, checks it, and deletes it afterwards. Nothing gets installed.

**Without the setup** the helmet camera still works, with the game's own small camera as its model. The car page then says "Not set up".

## Using it

- **Helmet:** put on a helmet. Pick the mount in the wardrobe, or in F1 > GoPro.
- **Car:** get in, stop, and open F1 > GoPro. Switch **Set up** to Car, then pick a mount.

## Removing it

Delete `scripts\GoPro.luau`, `scripts\lib\gopro_wear.luau`, `scripts\lib\gopro_car.luau`, `mods\stream\addon\bikelife_gopro_*` and the `GoProSetup` folder.

## Known issues, to be fixed later

- The GoPro floats while the wardrobe menu is open. Pick your mount and leave the menu, and it sits right.

## If something is wrong

- **The setup says it's not the file of GTA VI 1.0.2.1:** your game is another version, or its files were changed.
- **"Not set up" after the setup worked:** check that `plugins\vise-vfs.asi` is there and that `vise-vfs.ini` has `enable_stream_overrides = true`.
- **No GoPro row in F1:** update BikeLifeVice to 1.4.1.
- **A mount sits badly on your car:** move it with the sliders. It's kept for that car.

## Credits and license

MIT License, see [LICENSE](LICENSE). The setup uses the model tool from [VISE](https://github.com/letilav0/VISE) (MIT) and [vicerpf](https://github.com/0x000NULL/vicerpf) by Ethan Aldrich (MIT), with their licenses next to them. Thank you.

This is a fan project. It isn't made or endorsed by Rockstar Games, Take-Two or GoPro.
