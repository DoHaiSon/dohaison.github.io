# Publication preview tiles

The small square pictures next to each paper on the Home and Publications pages are drawn
by the scripts in this folder. Each tile is an animated SVG (400 x 400, about 4 to 15 KB)
that loops by itself in the browser, with no JavaScript.

## Where things are

| Path | What it is |
| --- | --- |
| `assets/img/publication_preview/<BibKey>.svg` | The tiles the site shows (al-folio's preview folder). One file per paper, named after its BibTeX key. |
| `_bibliography/papers.bib` | Each entry points to its tile with `preview={<BibKey>.svg}`. |
| `bin/publication_previews/build.py` | Draws the tiles into the folder above. |
| `bin/publication_previews/papers.py` | One drawing function per paper. |
| `bin/publication_previews/lib.py` | Shapes, colours and animation helpers. |
| `bin/publication_previews/iconkit.py` | Draws the manimkit icons (below) as SVG. |
| `bin/publication_previews/manimkit/icons.py` | 112 line-art icons for tracking papers, copied unchanged from the manim-master project. |

`bin/` is excluded from the Jekyll build, so nothing here is published. Only the SVG files are.

## Redraw the tiles

Python 3 with numpy is all that is needed (no Manim).

```bash
python3 bin/publication_previews/build.py                 # every tile
python3 bin/publication_previews/build.py Son2026InfoFusion # one tile
python3 bin/publication_previews/build.py --review        # also writes _review.html, a light/dark contact sheet
```

Open `assets/img/publication_preview/_review.html` in a browser to check the tiles, then
delete it before committing.

## Add a tile for a new paper

1. Add the paper to `_bibliography/papers.bib` as usual.
2. In `papers.py`, add a function under the right topic:

   ```python
   @reg("NewKey2027", "Short description of the paper, used as the image's alt text")
   def _(s):
       s.icon("pedestrian", 120, 200, 60, PURPLE)          # a manimkit icon, 60 px tall
       s.arrow(170, 200, 230, 200, GRAY)
       s.nn(290, 200, w=80, h=110, c=BLUE)                 # a small neural network
       s.text(200, 370, "GLMB", size=24, fill=GRAY, weight=800)
   ```

3. Run `python3 bin/publication_previews/build.py NewKey2027`.
4. In the paper's entry in `papers.bib`, add `preview={NewKey2027.svg},`.

Papers on the same topic should show what is different about each one (the method, the data,
the setting), not just the topic.

## Drawing helpers (lib.py)

- Canvas is 400 x 400 with the origin at the top left. Keep drawings inside about 24 to 376.
- Colours: `BLUE GREEN ORANGE RED PURPLE TEAL PINK YELLOW INDIGO GRAY GRAY2`. They are mid-tones
  so the tile reads on both the light and the dark theme. Avoid black and white.
- Shapes: `rect circle line path poly text arrow curve_arrow arc antenna waves cube chain
  server nn lock shield bug person camera doc chart matrix robot house phone coin gear`.
- Icons: `s.icon(name, x, y, size, colour, stroke=1.0, rotate=0)` draws any icon from
  `manimkit/icons.py`, centred at (x, y), `size` px tall. `rotate` turns it counter-clockwise, in degrees
  (to point a camera at screen angle `a`, use `rotate=-a`).
- Animation (SMIL, loops forever):
  - `s.<shape>(...).anim(a_op("0;1;0", "2s"))` fades the shape drawn last;
    `a_attr(name, values, dur)` animates any attribute; `a_move`, `a_rot`, `a_spin` move or turn it.
  - `with s.g(a_rot(...)):` groups shapes and animates them together.
  - `a_path(d, dur)` makes a group follow a path; `s.dot_along(d, dur)` sends a dot along a path.
  - `a_flow(dur, length)` makes a dashed line flow.
  - `with s.scale_at(cx, cy, "1;1.2;1", "2s"):` pulses what is inside.

## The manimkit icons

`manimkit/icons.py` comes from the manim-master project (GPL-3.0), where the same icons are used
in Manim animations about multi-object tracking. They are grouped into sensor, object,
tracking, algorithm, compute and scene icons, for example `camera lidar radar pedestrian car
crowd bbox_2d bbox_3d covariance_ellipse gate measurement clutter track_trail birth death
misdetection occlusion id_switch particle_cloud gaussian_mixture cost_matrix bipartite
hypothesis_tree rfs_set bernoulli parallel_workers gpu`.

`iconkit.py` runs that file against a small stand-in for the Manim shapes it uses and turns
the result into SVG paths, so the file can be copied over again unchanged when it gets new
icons. Fills that Manim paints in the background colour are left transparent.

To see every icon with its name:

```bash
python3 -c "import sys; sys.path.insert(0, 'bin/publication_previews'); import iconkit; print(iconkit.ICON_NAMES)"
```
