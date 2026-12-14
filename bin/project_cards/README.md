# Project cards

Pictures for the project pages that are put together from a frame and a few
drawings.

## Multi-object tracking (`_projects/Multi_object_tracking.md`)

| Path | What it is |
| --- | --- |
| `mot/frames/mot_card_<name>.png` | The card frames: titles, panels and text, with the panels to fill |
| `mot/parts/*.webp` | The pictures placed in the panels (made with GPT, except `lap_cost_matrices`) |
| `mot/parts/lap_cost_matrices.svg` | Hand-drawn source of the cost matrices picture |
| `compose_mot_cards.py` | Places each part in its panel and writes `assets/img/MOT/mot_card_<name>.webp` |

To change a picture, replace its file in `mot/parts/` (a white background works
best), then run from the repo root:

```
python3 bin/project_cards/compose_mot_cards.py
```

The panel each part goes into is set in `CARDS` at the top of the script. The
PMV-GLMB card (`assets/img/MOT/mot_card_pmv.png`) is not composed and stays as it is.
