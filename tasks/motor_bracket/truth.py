"""Truth for motor_bracket. Follows rubric.md; independent of the contracts."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _truthlib as t  # noqa: E402

BOLTS = {"left": (-25, 25), "right": (25, 25)}
SCREWS = {"left": (-15, 35), "right": (15, 35)}


def judge(steps):
    from cadbench.schemas import TruthVerdict

    v = t.Verdict()
    try:
        b = t.load(steps["part"])
    except Exception as e:
        return TruthVerdict(ok=False, reasons=[f"not a usable solid: {e}"])
    v.need(b.pieces == 1, f"{b.pieces} loose pieces")
    out = t.outside(b.mesh, [-35, 0, 0], [35, 45, 60])
    v.need(out <= 0.1, f"sticks {out:.2f} mm out of the allowed space")

    for name, (x, y) in BOLTS.items():
        fastener(v, b, f"bolt {name}", [x, y, 0], [0, 0, 1], shank=5.2, driver=10.8, far=60, r_wall=(3.2, 4.2, 5.5), r_head=(3.7, 4.3, 4.9))
    for name, (x, z) in SCREWS.items():
        fastener(v, b, f"screw {name}", [x, 0, z], [0, 1, 0], shank=4.2, driver=7.8, far=45, r_wall=(2.7, 3.7, 5.0), r_head=(2.9, 3.2, 3.45))

    rub = t.hit(b.man, t.cyl([0, 0, 35], [0, 45, 35], 13.8))
    v.need(rub < 0.02, f"material in the shaft space ({rub:.1f} mm^3)")

    g = t.voxels(b.mesh, [-36, -1, -1], [36, 46, 61], 0.5)
    X, Y, Z = np.meshgrid(*(g.centres(i) for i in range(3)), indexing="ij")
    src = np.zeros_like(g.solid)
    for x, z in SCREWS.values():
        src |= (np.hypot(X - x, Z - z) < 4.7) & (Y < 4)
    snk = np.zeros_like(g.solid)
    for x, y in BOLTS.values():
        snk |= (np.hypot(X - x, Y - y) < 5.2) & (Z < 4)
    area = t.load_area(g, t.crossings(g, b.mesh), src, snk, 8, 28)
    v.m["load_area_mm2"] = area
    v.need(area >= 105, f"only {area:.0f} mm^2 carries load between screws and foot")

    if v.reasons:
        v.m["stiffness_checked"] = 0.0  # already wrong; skip the slow solve
    else:
        push = deflection(b, 1.0)
        if push > 0.5:  # 1 mm voxels read up to five times too soft; only a stiff result counts
            push = deflection(b, 0.75)
        v.m["deflection_mm"] = push
        v.need(push < 1.2, f"not rigid: 20 N on a screw hole moves it {push:.1f} mm")

    g = t.voxels(b.mesh, [-35.5, -0.5, -0.5], [35.5, 45.5, 60.5], 0.25)
    w, n, at = t.thin_spots(g, b.mesh, 2.7)
    if n >= 10:
        v.m["thin_wall_mm"] = w
        v.need(False, f"wall about {w:.1f} mm thick near {at}")
    return TruthVerdict(ok=not v.reasons, reasons=v.reasons, measurements=v.m)


def deflection(b, h) -> float:
    g = t.voxels(b.mesh, [-36, -1.5, -1.5], [36, 46.5, 61.5], h)
    # Open every slit narrower than a voxel, on both sides, so that nothing stays hinged across it.
    g.solid &= ~t.touching(g.solid, t.crossings(g, b.mesh))

    def clamp(p):
        return (np.min([np.hypot(p[:, 0] - x, p[:, 1] - y) for x, y in BOLTS.values()], axis=0) <= 5) & (p[:, 2] <= 4.01)

    def patch(x, z):
        return lambda p: (np.hypot(p[:, 0] - x, p[:, 2] - z) <= 4.5) & (p[:, 1] <= 4.01)

    return max(t.deflections(g, clamp, {k: patch(*c) for k, c in SCREWS.items()}, 20, 2000, 0.35).values())


def fastener(v, b, name, c, n, shank, driver, far, r_wall, r_head):
    c, n = np.array(c, float), np.array(n, float)
    jam = t.hit(b.man, t.cyl(c - n, c + n * far, shank))
    v.need(jam < 0.02, f"{name}: does not pass ({jam:.1f} mm^3 in the way)")
    # Drop 0.05 mm below the surface: every ray looking out of the part must be inside material.
    under, spread = t.flat_height(b.mesh, c, -n, r_wall, 5)
    v.need(abs(under) < 0.1 and spread < 0.15, f"{name}: no flat contact face around the hole")
    # Wall height over the ring, seen from the driver side.
    top, spread = t.flat_height(b.mesh, c, n, r_head, far)
    v.need(spread < 0.3, f"{name}: head has no flat seat (heights differ by {spread:.2f} mm)")
    v.need(3.7 <= top <= 8.2, f"{name}: seat height {top:.2f} mm, needs 4 to 8")
    if np.isfinite(top):
        v.m[f"{name} seat_mm"] = top
        clash = t.hit(b.man, t.cyl(c + n * 8.1, c + n * far, driver))
        v.need(clash < 0.02, f"{name}: driver path blocked ({clash:.1f} mm^3)")
    # Solid all the way through the first 4 mm: no hidden gaps under the seat.
    ring = t.cyl(c + n * 0.1, c + n * 3.8, 2 * r_wall[-1]) - t.cyl(c - n, c + n * 5, 2 * r_wall[0])
    fill = t.hit(b.man, ring) / ring.volume()
    v.need(fill > 0.97, f"{name}: material around the hole only {fill:.0%} solid")
