# How the README pictures are made

Everything in `../../docs/media/` is built by the scripts here. Nothing is drawn by hand, and every
line of program output in the pictures is the script's own.

| File | What it does |
|:--|:--|
| `hero.html`, `hero.js` | The 3D scene (three.js r180 in `vendor/`): the Ringmast4r top hat turning in front of a round steel vault door with a brass handwheel, CSV sheets flying in, signal rings on the floor. |
| `render_hero.py`, `type.html` | Renders the 120-frame loop in headless Chromium (Playwright), adds the stage, the floor reflections and the name, writes `hero.webp` at the best quality that stays under 5 MB. |
| `standin.py` | A stand-in for the two WiGLE API calls, on 127.0.0.1 only, serving made-up uploads. |
| `record_run.py` | Runs the real `wigle_vault.py` against the stand-in (with a guard that refuses any other address) and saves what it printed, with timings, to `data/run.json`. |
| `demo.html`, `render_demo.py` | Replays `data/run.json` in a terminal window and writes `demo.webp`. |
| `tiles.html`, `capture_tiles.py` | One tile per feature and the foot strip. The tiles quote `data/run.json` and the lines of `wigle_vault.py`, so they cannot show output the script did not print. |

## Rebuild

```sh
cd tools/readme
py -3.13 record_run.py --workdir D:\tmp\wardrive   # only if the script's output changed; the folder is printed on screen, so no personal path
py -3.13 render_demo.py                            # the recording
py -3.13 capture_tiles.py                          # tiles and foot strip
py -3.13 render_hero.py --stills 0 0.3 0.6         # only if the scene changes: look first (frames/)
py -3.13 render_hero.py --frames 120               # a few minutes, at idle priority
py -3.13 render_hero.py --encode-only              # write hero.webp again from the frames kept in frames/loop/
```

Needs Python 3.13 with Playwright (Chromium installed), Pillow, NumPy and requests. Fonts come from
Google Fonts when the pictures are made.

Tile 05 names the files of release v1.1.0 and their sizes: update `tiles.html` when a new release
changes them.
