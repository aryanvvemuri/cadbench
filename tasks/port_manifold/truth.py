"""Truth for port_manifold. Follows rubric.md; independent of the contracts.

Voxel size is 0.25 mm, so leaks narrower than about 0.25 mm can be missed.
"""

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _truthlib as t  # noqa: E402

PORTS = {"A": ([-30, -8, 10], [-1, 0, 0]), "B": ([30, 8, 20], [1, 0, 0]), "C": ([0, 11, 30], [0, 0, 1])}


def judge(steps):
    from cadbench.schemas import TruthVerdict

    v = t.Verdict()
    try:
        b = t.load(steps["part"])
    except Exception as e:
        return TruthVerdict(ok=False, reasons=[f"not a usable solid: {e}"])
    v.need(b.pieces == 1, f"{b.pieces} loose pieces")
    out = t.outside(b.mesh, [-30, -20, 0], [30, 20, 30])
    v.need(out <= 0.1, f"sticks {out:.2f} mm out of the allowed space")

    h = 0.25
    g = t.voxels(b.mesh, [-32, -22, -2], [32, 22, 32], h)
    X, Y, Z = np.meshgrid(*(g.centres(i) for i in range(3)), indexing="ij")
    P = np.stack([X, Y, Z], -1)
    blocked = g.solid.copy()
    for name, (c, n) in PORTS.items():
        c, n = np.array(c, float), np.array(n, float)
        plug = t.hit(b.man, t.cyl(c + n, c - n * 7.9, 7.7))
        v.need(plug < 2, f"port {name}: opening blocked or misplaced ({plug:.1f} mm^3)")
        height, spread = t.flat_height(b.mesh, c, n, (4.4, 5.8, 7.3), 5)
        v.need(abs(height) < 0.1 and spread < 0.15, f"port {name}: no flat sealing face")
        ring = t.cyl(c - n * 0.1, c - n * 3.8, 14.8) - t.cyl(c + n, c - n * 5, 8.4)
        fill = t.hit(b.man, ring) / ring.volume()
        v.need(fill > 0.97, f"port {name}: sealing face only {fill:.0%} backed by material")
        d = (P - c) @ n
        rad = np.linalg.norm(P - c - d[..., None] * n, axis=-1)
        blocked |= (d > 0) & (rad < 7.4)  # screw a fitting over the port

    void, _ = ndi.label(~blocked)
    outside = void[0, 0, 0]
    at = {k: void[g.index(np.array(c, float) - 4.1 * np.array(n, float))] for k, (c, n) in PORTS.items()}
    v.need(all(at.values()), "a port is filled with material")
    v.need(len(set(at.values())) == 1, f"ports not all connected (regions {at})")
    leaks = [k for k, i in at.items() if i == outside]
    v.need(not leaks, f"leaks to the outside or the bolt hole (from {', '.join(leaks)})")
    if not leaks and all(at.values()):
        # Shortest way through the material from a passage to the outside or the bolt hole, in any
        # direction. Catches thin corners that have no parallel faces. Reads up to one voxel high.
        gap = ndi.distance_transform_edt(void != outside).astype(np.float32) * h
        wet = np.isin(void, list(at.values()))
        v.m["passage_to_outside_mm"] = near = float(gap[wet].min())
        if near < 2.3:
            i = np.argwhere(wet & (gap <= near + 1e-4))[0]
            v.need(False, f"only about {near:.1f} mm between a passage and the outside near {(g.lo + (i + 0.5) * h).round(1).tolist()}")
    size = np.bincount(void.ravel())
    pockets = [i for i in range(1, len(size)) if i != outside and i not in at.values() and size[i] * h**3 > 1]
    v.need(not pockets, f"{len(pockets)} sealed pocket(s)")

    # Roll a ball: its centre needs that much room all round, on one connected path.
    room = ndi.distance_transform_edt(~blocked).astype(np.float32) * h
    v.m["ball_mm"] = best = widest_ball(room, [g.index(np.array(c, float) - 4.1 * np.array(n, float)) for c, n in PORTS.values()])
    v.need(best >= 5.6, f"largest ball that rolls between all ports is about {best:.1f} mm")

    jam = t.hit(b.man, t.cyl([0, -6, -1], [0, -6, 31], 6.2))
    v.need(jam < 0.5, f"bolt does not pass ({jam:.1f} mm^3 in the way)")
    ring = t.cyl([0, -6, 0.1], [0, -6, 4.8], 11.2) - t.cyl([0, -6, -1], [0, -6, 6], 7.0)
    fill = t.hit(b.man, ring) / ring.volume()
    v.need(fill > 0.97, f"bolt hole base only {fill:.0%} solid")

    top, spread = t.flat_height(b.mesh, [0, -6, 0], [0, 0, 1], (3.6, 4.0, 4.4, 4.9), 40)
    v.need(spread < 0.3, f"bolt head has no flat seat (heights differ by {spread:.2f} mm)")
    if np.isfinite(top):
        v.m["bolt_seat_mm"] = top
        v.need(top >= 4.8, f"bolt head seat only {top:.1f} mm up, needs 5")
        clash = t.hit(b.man, t.cyl([0, -6, top + 0.1], [0, -6, 60], 10.7))
        v.need(clash < 1, f"bolt head or driver path blocked ({clash:.1f} mm^3)")
        if top > 1:
            under = t.cyl([0, -6, 0.1], [0, -6, top - 0.1], 9.9) - t.cyl([0, -6, -1], [0, -6, top], 7.0)
            fill = t.hit(b.man, under) / under.volume()
            v.need(fill > 0.97, f"material under the bolt head only {fill:.0%} solid")
    for sx in (-1, 1):
        for sy in (-1, 1):
            q = t.box([min(15 * sx, 31 * sx), min(8 * sy, 21 * sy), 0], [max(15 * sx, 31 * sx), max(8 * sy, 21 * sy), 0.1])
            foot = t.hit(b.man, q) / 0.1
            v.need(foot >= 19, f"does not sit on corner {'-+'[sx > 0]}x {'-+'[sy > 0]}y ({foot:.0f} mm^2)")

    w, n, where = t.thin_spots(g, b.mesh, 2.3)
    if n >= 10:
        v.m["thin_wall_mm"] = w
        v.need(False, f"wall about {w:.1f} mm thick near {where}")
    return TruthVerdict(ok=not v.reasons, reasons=v.reasons, measurements=v.m)


def widest_ball(room, seeds):
    lo, hi = 0.0, float(min(room[s] for s in seeds))
    for _ in range(7):
        r = (lo + hi) / 2
        lab, _ = ndi.label(room >= r)
        ids = {lab[s] for s in seeds}
        if len(ids) == 1 and 0 not in ids:
            lo = r
        else:
            hi = r
    return 2 * lo
