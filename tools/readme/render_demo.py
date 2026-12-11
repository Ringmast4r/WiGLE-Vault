"""Turn the recorded run (data/run.json) into docs/media/demo.webp.

  py -3.13 render_demo.py

demo.html replays the script's own output at the times it was printed; this file steps through it
at 12 frames a second in headless Chromium (Playwright routing, no local server) and writes one
continuous animated WebP. Run record_run.py first if the script's output has changed.
"""
import io
import json
import mimetypes
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "docs" / "media"
ORIGIN = "https://wigle-vault-demo.invalid"
FPS = 12
W, H = 1000, 640

run = json.loads((HERE / "data" / "run.json").read_text("utf-8"))

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": W, "height": H})

    def serve(route):
        rel = route.request.url[len(ORIGIN):].split("?")[0].lstrip("/") or "demo.html"
        f = (HERE / rel).resolve()
        if HERE not in f.parents or not f.is_file():
            return route.fulfill(status=404, body="")
        route.fulfill(status=200, body=f.read_bytes(),
                      headers={"content-type": mimetypes.guess_type(f.name)[0] or "application/octet-stream"})

    pg.route(ORIGIN + "/**", serve)
    pg.add_init_script(f"window.RUN = {json.dumps(run)};")
    pg.goto(ORIGIN + "/demo.html")
    pg.wait_for_function("document.body.dataset.ready === '1' && document.fonts.check('500 13px \"DM Mono\"')", timeout=60000)
    length = pg.evaluate("LENGTH")
    frames = []
    for i in range(int(length * FPS) + 1):
        pg.evaluate(f"seek({i / FPS})")
        frames.append(Image.open(io.BytesIO(pg.screenshot())).convert("RGB"))
    b.close()

OUT.mkdir(parents=True, exist_ok=True)
frames[0].save(OUT / "demo.webp", save_all=True, append_images=frames[1:], duration=round(1000 / FPS), loop=0,
               quality=84, method=6, minimize_size=True)
print(f"{len(frames)} frames at {FPS} a second ({length:.1f} s), {(OUT / 'demo.webp').stat().st_size // 1024} KB")
frames[-1].save(HERE / "frames" / "demo-last.png") if (HERE / "frames").is_dir() else None
frames[len(frames) // 3].save(HERE / "frames" / "demo-mid.png") if (HERE / "frames").is_dir() else None
