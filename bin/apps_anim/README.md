# Apps page animation

`make_digging_gif.py` draws the pixel-art loop under the app list on the Apps page:
`assets/img/apps/digging-light.gif` and `assets/img/apps/digging-dark.gif`.

## Make the GIFs

```bash
pip install Pillow
python3 bin/apps_anim/make_digging_gif.py
```

The GIFs are written next to the script, with `digging-sheet.png` and `digging-closeup.png`
for checking the frames. Copy the two GIFs into `assets/img/apps/`.

## Change the icons

Each icon pops out of the rock on its own pass, so with N icons the GIF plays N passes,
one icon each, then loops.

```bash
python3 bin/apps_anim/make_digging_gif.py --pop-icon my.png --pop-icon other.png
```

`--pop-icon` can be repeated. Images are fit to 12 x 12 pixels and should have a transparent
background. SVG icons are also supported; install CairoSVG first (`pip install CairoSVG`):

```bash
python3 bin/apps_anim/make_digging_gif.py --pop-icon assets/img/apps/claude.svg --pop-icon assets/img/apps/GPT.svg
```

To add built-in icons, edit the `POPS` list in the script.
