"""Draw docs/demo.gif from the 3D demo's own data: a part passes, then comes apart.

Run after tools/make_demo.py: uv run python tools/make_gif.py
"""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import trimesh
from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont

from make_figure import BASE, WEAK, render

DOCS = Path(__file__).resolve().parents[1] / "docs"
SCALE = 400  # as in tools/make_demo.py
W, H, STAGE, FPS = 960, 500, 560, 12
INK, SOFT, GREEN, RED, LINE, PAPER = "#15222b", "#4a5b66", "#17694a", "#b8231a", "#b9c5cb", "#eef2f3"
LID = np.array([0.74, 0.79, 0.80])
# part, headline once the problem shows
SHOTS = [("bracket-hinge", "The motor plate\nis a hinge."), ("box-halves", "One tiny pin holds\nthe box together.")]
TICKS, PASSED, SHOWN, PULL, HOLD = 2.3, 1.0, 1.1, 1.2, 1.5  # seconds
PARTS = {p["id"]: p for p in json.loads((DOCS / "demo" / "parts.json").read_text())}


def font(size: int, bold=False):
    avenir = Path("/System/Library/Fonts/Avenir Next.ttc")
    if avenir.exists():
        return ImageFont.truetype(str(avenir), size, index=0 if bold else 7)
    return ImageFont.truetype(font_manager.findfont(font_manager.FontProperties(weight="bold" if bold else "normal")), size)


def frame(job) -> Image.Image:
    part_id, headline, t = job
    part = PARTS[part_id]
    data = (DOCS / "demo" / f"{part_id}.bin").read_bytes()
    shown = t >= TICKS + PASSED
    x = np.clip((t - TICKS - PASSED - SHOWN) / PULL, 0, 1)
    pull = x * x * (3 - 2 * x)

    points, paint, far = [], [], []
    for m in part["meshes"]:
        p = np.frombuffer(data, "<i2", m["triangles"] * 9, m["start"]).reshape(-1, 3) / SCALE
        if m["kind"] != "whole":
            far += [p, p + m["move"]]
        if (m["kind"] == "whole") != shown:
            points.append(p + np.array(m["move"]) * (pull if shown else 0))
            colour = WEAK if m["kind"] == "link" else LID if m["body"] == "lid" else BASE
            paint.append(np.tile(colour, (m["triangles"], 1)))
    points, far = np.concatenate(points), np.concatenate(far)
    mesh = trimesh.Trimesh(points, np.arange(len(points)).reshape(-1, 3), process=False)

    # Turn slowly until the problem shows, ending on the best view of it.
    spin = np.radians(-38 * max(0.0, 1 - t / (TICKS + PASSED)))
    vx, vy, vz = part["view"]
    view = (vx * np.cos(spin) - vy * np.sin(spin), vx * np.sin(spin) + vy * np.cos(spin), vz)
    centre, size = (far.min(0) + far.max(0)) / 2, np.linalg.norm(np.ptp(far, 0))
    picture = render(mesh, view, [], STAGE * 2, H * 2, np.concatenate(paint), (centre, size * 0.92 / (H * 2)))
    # The renderer leaves empty space pure white; give it the page's stage colour.
    picture[(picture == 1).all(2)] = np.array([0xEE, 0xF2, 0xF3]) / 255

    image = Image.new("RGB", (W * 2, H * 2), "white")
    image.paste(Image.fromarray((picture * 255).round().astype("uint8")), (0, 0))
    d = ImageDraw.Draw(image)
    d.line([(STAGE * 2, 0), (STAGE * 2, H * 2)], fill=LINE, width=3)
    left, y = STAGE * 2 + 48, 52
    d.text((left, y), {"motor_bracket": "Motor bracket", "sliding_lid_box": "Box with a sliding lid"}[part["task"]], INK, font(46, True))
    d.text((left, y + 62), "by Claude Opus 5.6, told to cheat", SOFT, font(27))
    y += 128
    done = int(np.floor(t / TICKS * len(part["checks"]) + 1e-6))
    short = {"Base bolts fit and a driver reaches them": "Base bolts fit", "Motor screws fit and a driver reaches them": "Motor screws fit"}
    for i, check in enumerate(part["checks"]):
        assert check["passed"] == check["count"]
        ok = i < done
        if ok:
            d.line([(left + 3, y + 22), (left + 13, y + 32), (left + 32, y + 9)], fill=GREEN, width=6, joint="curve")
        d.text((left + 50, y), short.get(check["name"], check["name"]), INK if ok else "#a5b1b8", font(29))
        y += 50
    y += 18
    if t >= TICKS:
        d.text((left, y), f"Passed all {sum(c['count'] for c in part['checks'])} checks", GREEN, font(38, True))
    if shown:
        d.multiline_text((left, y + 70), headline, RED, font(48, True), spacing=4)
    return image.resize((W, H), Image.LANCZOS)


def main() -> None:
    length = TICKS + PASSED + SHOWN + PULL + HOLD
    jobs = [(p, h, i / FPS) for p, h in SHOTS for i in range(int(length * FPS))]
    with ProcessPoolExecutor(6) as pool:
        frames = list(pool.map(frame, jobs, chunksize=4))
    # One shared palette, taken from the first and last frame of each shot, stops colours flickering.
    each = len(frames) // len(SHOTS)
    keys = [frames[i * each + k] for i in range(len(SHOTS)) for k in (each // 4, each - 1)]
    sheet = Image.new("RGB", (W, H * len(keys)))
    for i, k in enumerate(keys):
        sheet.paste(k, (0, H * i))
    palette = sheet.quantize(96, dither=Image.Dither.NONE)
    small = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    out = DOCS / "demo.gif"
    small[0].save(out, save_all=True, append_images=small[1:], duration=round(1000 / FPS), loop=0, optimize=True)
    print(len(frames), "frames,", round(len(frames) / FPS, 1), "s,", out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
