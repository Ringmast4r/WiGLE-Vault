"""Render the README hero: the top hat turning in front of the vault door.

  py -3.13 render_hero.py --stills 0 0.25 0.5     # test stills -> frames/still-*.png (look at them first)
  py -3.13 render_hero.py --frames 120            # full loop   -> ../../docs/media/hero.webp (4 s)
  py -3.13 render_hero.py --encode-only           # write hero.webp again from the frames kept in frames/loop/

The scene (hero.html / hero.js, three.js in vendor/) is served to headless Chromium through
Playwright's request routing from this folder (no local server). Each frame is rendered at 2x and
downsampled, in three layers: the vault door, the hat with the CSV sheets, and the fx (floor rings,
dust). They are laid over a black stage with a purple glow and a spotlight beam, each with its
reflection on the floor, then the type goes on top (type.html). The full loop takes a few minutes;
it runs at idle priority so the computer stays usable. The finished frames are kept in frames/loop/
and the WebP is written at the best quality of QUALITIES that stays under LIMIT.
"""
import argparse
import base64
import ctypes
import io
import mimetypes
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
MEDIA = HERE.parent.parent / "docs" / "media"
OUT_W, OUT_H = 1200, 630
SS = 2
ORIGIN = "https://wigle-vault-hero.invalid"
DOOR_Z = -2.3 + 0.25                       # the front of the door's rim, where it meets the floor
QUALITIES = (80, 76, 72, 68, 64)          # tried in this order
LIMIT = 4.8 * 1024 * 1024                  # the README hero stays under 5 MB
PURPLE = np.array((132, 58, 204), np.float32)
WARM = np.array((255, 236, 210), np.float32)


def serve_from(page):
    def serve(route):
        rel = route.request.url[len(ORIGIN):].split("?")[0].lstrip("/") or "hero.html"
        f = (HERE / rel).resolve()
        if HERE not in f.parents or not f.is_file():
            return route.fulfill(status=404, body="")
        route.fulfill(status=200, body=f.read_bytes(),
                      headers={"content-type": mimetypes.guess_type(f.name)[0] or "application/octet-stream"})
    page.route(ORIGIN + "/**", serve)


def type_layer(browser):
    pg = browser.new_page(viewport={"width": OUT_W, "height": OUT_H}, device_scale_factor=SS)
    serve_from(pg)
    pg.goto(f"{ORIGIN}/type.html")
    pg.wait_for_function("document.fonts.ready.then(() => document.fonts.check('700 40px \"Cinzel Decorative\"') && document.fonts.check('500 13px \"DM Mono\"'))", timeout=60000)
    png = pg.screenshot(omit_background=True)
    pg.close()
    return Image.open(io.BytesIO(png)).convert("RGBA").resize((OUT_W, OUT_H), Image.LANCZOS)


def backdrop(W, H, floor):
    """Black stage: a purple glow behind the door, a soft spotlight beam from above, a pool of light on the floor."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.empty((H, W, 3), np.float32); base[:] = (4, 3, 6)
    d = np.hypot((x - W / 2) / (W * 0.46), (y - H * 0.40) / (H * 0.62))
    base += (np.clip(1 - d, 0, 1) ** 1.7)[..., None] * PURPLE * 0.42
    half = W * 0.11 + (W * 0.20) * np.clip(y / floor, 0, 1.2)
    beam = np.clip(1 - np.abs(x - W / 2) / half, 0, 1) ** 1.6 * np.clip(1.15 - y / (floor * 1.25), 0, 1)
    base += beam[..., None] * WARM * 0.06
    pool = np.exp(-(((x - W / 2) / (W * 0.30)) ** 2 + ((y - floor) / (H * 0.05)) ** 2))
    base += pool[..., None] * WARM * 0.10
    e = np.hypot((x - W / 2) / (W * 0.62), (y - H / 2) / (H * 0.80))
    base *= np.clip(1.25 - e * 0.55, 0.35, 1)[..., None]
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")


def reflection(layer, floor, strength=0.30, reach=0.14):
    """A layer mirrored about its floor line, fading out with distance and slightly soft."""
    W, H = layer.size
    f = int(round(floor))
    top = layer.crop((0, max(0, 2 * f - H), W, f)).transpose(Image.FLIP_TOP_BOTTOM)
    a = np.array(top).astype(np.float32)
    k = np.arange(a.shape[0], dtype=np.float32)
    a[:, :, 3] *= (strength * np.clip(1 - k / (H * reach), 0, 1) ** 1.6)[:, None]
    refl = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.8))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(refl, (0, f))
    return out


def open_scene(p):
    browser = p.chromium.launch(args=["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu-rasterization"])
    page = browser.new_page(viewport={"width": OUT_W, "height": OUT_H})
    serve_from(page)
    page.goto(f"{ORIGIN}/hero.html?w={OUT_W * SS}&h={OUT_H * SS}")
    page.wait_for_function("document.body.dataset.ready === '1' || !!document.body.dataset.error", timeout=180000)
    err = page.evaluate("document.body.dataset.error || ''")
    if err:
        raise SystemExit("page error: " + err)
    print("GPU:", page.evaluate("glInfo()"))
    return browser, page


def layer(page, phase, name):
    url = page.evaluate(f"renderFrame({phase}, '{name}')")
    im = Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1]))).convert("RGBA")
    return im.resize((OUT_W, OUT_H), Image.LANCZOS)


class Composer:
    def __init__(self, page, typ):
        self.page, self.typ = page, typ
        self.floor = page.evaluate("floorY(0)") / SS
        self.door_floor = page.evaluate(f"floorY({DOOR_Z})") / SS
        self.back = backdrop(OUT_W, OUT_H, self.floor)

    def frame(self, phase):
        door = layer(self.page, phase, "door")
        hat = layer(self.page, phase, "hat")
        fx = layer(self.page, phase, "fx")
        out = self.back.copy()
        out.alpha_composite(reflection(door, self.door_floor, 0.22, 0.10))
        out.alpha_composite(door)
        out.alpha_composite(reflection(hat, self.floor))
        out.alpha_composite(hat)
        out.alpha_composite(fx)
        out.alpha_composite(self.typ)
        return out.convert("RGB")


def encode(frames, fps):
    """Write hero.webp at the highest quality of QUALITIES that fits under LIMIT."""
    MEDIA.mkdir(parents=True, exist_ok=True)
    out = MEDIA / "hero.webp"
    for quality in QUALITIES:
        frames[0].save(out, save_all=True, append_images=frames[1:], duration=round(1000 / fps), loop=0, quality=quality, method=4)
        size = out.stat().st_size
        print(f"quality {quality}: {size / 1048576:.2f} MB", flush=True)
        if size <= LIMIT:
            break
    else:
        raise SystemExit("still over the limit at the lowest quality: use fewer frames")
    a, b, z = (np.asarray(f, np.int16) for f in (frames[0], frames[1], frames[-1]))
    print(f"wrote {out} ({len(frames)} frames); seam check: last to first {np.abs(z - a).mean():.2f}, first to second {np.abs(b - a).mean():.2f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", nargs="*", type=float)
    ap.add_argument("--frames", type=int)
    ap.add_argument("--encode-only", action="store_true")
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    if (a.frames or a.encode_only) and sys.platform == "win32":      # idle priority; the browser it starts inherits it
        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p          # a 64-bit handle: the default int would cut it short
        k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        if not k32.SetPriorityClass(k32.GetCurrentProcess(), 0x40):
            print("could not lower the priority; rendering at normal priority", flush=True)
    out_frames = HERE / "frames"; out_frames.mkdir(exist_ok=True)
    loop = out_frames / "loop"
    if a.encode_only:
        files = sorted(loop.glob("*.png"))
        if not files:
            raise SystemExit("no frames in frames/loop/: run with --frames first")
        return encode([Image.open(f).convert("RGB") for f in files], a.fps)
    with sync_playwright() as p:
        browser, page = open_scene(p)
        comp = Composer(page, type_layer(browser))
        if a.stills:
            for ph in a.stills:
                comp.frame(ph).save(out_frames / f"still-{ph:.3f}.png")
                print("still", ph, flush=True)
        if a.frames:
            loop.mkdir(exist_ok=True)
            for f in loop.glob("*.png"):
                f.unlink()
            frames = []
            for i in range(a.frames):
                frames.append(comp.frame(i / a.frames))
                frames[-1].save(loop / f"{i:03d}.png", compress_level=1)
                if i % 10 == 0:
                    print("frame", i, flush=True)
            browser.close()
            return encode(frames, a.fps)
        browser.close()


if __name__ == "__main__":
    main()
