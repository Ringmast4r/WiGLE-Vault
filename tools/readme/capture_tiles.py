"""Screenshot every feature tile in tiles.html at 2x into ../../docs/media/tile-<id>.webp and the
foot strip into foot.webp.

  py -3.13 capture_tiles.py

The page is handed data/run.json (the recorded run) and the lines of ../../wigle_vault.py, and builds
each tile's picture from them, so the tiles cannot show output the script did not print. Transparent
page background, so the rounded corners stay rounded on GitHub's light theme too. Served through
Playwright routing (no local server); fonts come from Google Fonts at build time.
"""
import io
import json
import mimetypes
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "docs" / "media"
ORIGIN = "https://wigle-vault-tiles.invalid"

run = json.loads((HERE / "data" / "run.json").read_text("utf-8"))
src = (ROOT / "wigle_vault.py").read_text("utf-8").split("\n")
if src[-1] == "":
    src.pop()

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1300, "height": 900}, device_scale_factor=2)

    def serve(route):
        rel = route.request.url[len(ORIGIN):].split("?")[0].lstrip("/") or "tiles.html"
        f = (HERE / rel).resolve()
        if HERE not in f.parents or not f.is_file():
            return route.fulfill(status=404, body="")
        route.fulfill(status=200, body=f.read_bytes(),
                      headers={"content-type": mimetypes.guess_type(f.name)[0] or "application/octet-stream"})

    pg.route(ORIGIN + "/**", serve)
    pg.add_init_script(f"window.RUN = {json.dumps(run)}; window.SRC = {json.dumps(src)};")
    pg.goto(ORIGIN + "/tiles.html")
    pg.add_style_tag(content="body{background:transparent!important}")
    pg.wait_for_function("document.body.dataset.ready === '1' || !!document.body.dataset.error", timeout=90000)
    err = pg.evaluate("document.body.dataset.error || ''")
    if err:
        raise SystemExit("page error: " + err)
    pg.wait_for_function("document.fonts.check('800 40px \"Big Shoulders Display\"') && document.fonts.check('500 12px \"DM Mono\"')", timeout=60000)
    pg.wait_for_timeout(500)
    OUT.mkdir(parents=True, exist_ok=True)
    ids = pg.evaluate("FEATURES.map(f => f.id)")
    for i in ids:
        png = pg.locator(f'[id="tile-{i}"]').screenshot(omit_background=True)
        Image.open(io.BytesIO(png)).save(OUT / f"tile-{i}.webp", quality=90, method=6)
    for f in OUT.glob("tile-*.webp"):
        if f.stem[5:] not in ids:
            f.unlink()
    png = pg.locator("#foot").screenshot(omit_background=True)
    Image.open(io.BytesIO(png)).save(OUT / "foot.webp", quality=90, method=6)
    print(f"{len(ids)} tiles, foot.webp")
    b.close()
