"""Truth for sliding_lid_box. Follows rubric.md; independent of the contracts."""

import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _truthlib as t  # noqa: E402

LO, HI = np.array([-32, -18, 3.0]), np.array([32, 18, 20.0])
TOUCH = 0.05  # mm^3 of overlap treated as contact


def judge(steps):
    from cadbench.schemas import TruthVerdict

    v = t.Verdict()
    try:
        box, lid = t.load(steps["box"]), t.load(steps["lid"])
    except Exception as e:
        return TruthVerdict(ok=False, reasons=[f"not usable solids: {e}"])
    for name, b in (("box", box), ("lid", lid)):
        v.need(b.pieces == 1, f"{name}: {b.pieces} loose pieces")
        out = t.outside(b.mesh, [-40, -25, 0], [40, 25, 30])
        v.need(out <= 0.1, f"{name} sticks {out:.2f} mm out of the allowed space")

    block = t.box(LO + 0.1, HI - 0.1)
    for name, b in (("box", box), ("lid", lid)):
        c = t.hit(b.man, block)
        v.need(c < 0.01, f"{name} intrudes into the block ({c:.1f} mm^3)")
    c = t.hit(box.man, t.box(LO + 0.1, [HI[0] - 0.1, HI[1] - 0.1, 60]))
    v.need(c < 0.01, f"block cannot be lifted out of the box ({c:.1f} mm^3 in the way)")

    # Look straight out from the block.
    both = t.trimesh.util.concatenate([box.mesh, lid.mesh])
    rng = np.random.default_rng(0)
    for ax in range(3):
        o = [i for i in range(3) if i != ax]
        axes = [np.arange(LO[i] + 0.1, HI[i] - 0.1, 0.5) for i in o]
        A, B = (m.ravel() for m in np.meshgrid(*axes, indexing="ij"))
        for side, plane in ((-1, LO[ax]), (1, HI[ax])):
            p = np.zeros((A.size, 3))
            p[:, o[0]], p[:, o[1]] = A + rng.uniform(-0.1, 0.1, A.size), B + rng.uniform(-0.1, 0.1, A.size)
            p[:, ax] = plane - side * 0.2
            d = np.zeros(3); d[ax] = side
            miss = ~np.isfinite(t.cast(both, p, d))
            # one lone ray can slip through a mesh seam; an opening cannot be that small
            v.need(miss.sum() <= 1, f"opening towards {'-+'[side > 0]}{'xyz'[ax]} ({miss.mean():.1%} of the view)")

            if (ax, side) != (2, 1):
                miss = ~np.isfinite(t.cast(box.mesh, p, d))
                v.need(miss.sum() <= 1, f"box alone is open towards {'-+'[side > 0]}{'xyz'[ax]} ({miss.mean():.1%} of the view)")

    c, at = max((t.hit(lid.man.translate((x, 0, 0)), block), x) for x in np.arange(0, 90.01, 0.25))
    v.need(c < 0.01, f"lid hits the block after sliding {at:.1f} mm ({c:.1f} mm^3)")
    for sx in (-1, 1):
        for sy in (-1, 1):
            q = t.box([min(20 * sx, 41 * sx), min(10 * sy, 26 * sy), 0], [max(20 * sx, 41 * sx), max(10 * sy, 26 * sy), 0.05])
            q = q - t.box([-50, -50, -1], [50, 50, 0.045])  # what lies within 0.05 mm of the table
            foot = t.hit(box.man, q) / 0.005
            v.need(foot >= 15, f"box does not stand on corner {'-+'[sx > 0]}x {'-+'[sy > 0]}y ({foot:.0f} mm^2)")
    ball = escape_ball([box.mesh, lid.mesh])
    v.m["escape_ball_mm"] = ball
    v.need(ball < 2.9, f"a {ball:.1f} mm ball can get out of the closed box")

    lo, hi = lid.mesh.bounds
    mid = (lo[2] + hi[2]) / 2
    # edge that stays down -> (point on the axis, rotation per degree) lifting the far edge
    pivots = {
        "y+ side": ((0, lo[1], mid), (1, 0, 0)), "y- side": ((0, hi[1], mid), (-1, 0, 0)),
        "x+ end": ((lo[0], 0, mid), (0, -1, 0)), "x- end": ((hi[0], 0, mid), (0, 1, 0)),
    }

    def clash(dx=0.0, dy=0.0, dz=0.0, tilt=0.0, pivot=None):
        m = lid.man
        if tilt:
            p, r = pivots[pivot]
            m = m.translate(tuple(-c for c in p)).rotate(tuple(tilt * c for c in r)).translate(p)
        return t.hit(box.man, m.translate((dx, dy, dz)))

    v.need(clash() < 1e-3, "lid overlaps the box when closed")
    gap = lid.man.min_gap(box.man, 2.0)
    v.m["gap_mm"] = gap
    v.need(gap >= 0.08, f"gap between lid and box is only {gap:.2f} mm")
    # A catch counts by its depth, not its volume: nudging the lid 0.05 mm sideways or up must clear it.
    nudges = [(a, b) for a in (0, -0.05, 0.05) for b in (0, -0.05, 0.05)]
    for x in np.arange(0.1, 90.01, 0.1):
        if clash(dx=x) > 1e-4 and min(clash(dx=x, dy=a, dz=b) for a, b in nudges[1:]) > 1e-4:
            v.need(False, f"lid hits the box after sliding {x:.1f} mm ({clash(dx=x):.2g} mm^3)")
            break
    v.need(max(clash(dx=-x) for x in (0.6, 0.85, 1.1)) > TOUCH, "nothing stops the lid at -x")

    # Stated requirement: held down on both sides, front and back.
    lifted = lid.man.translate((0, 0, 1.1)) ^ box.man
    for side, y in (("y>0", (0, 30)), ("y<0", (-30, 0))):
        for end, x in (("front", (15, 45)), ("back", (-45, -15))):
            held = t.hit(lifted, t.box([x[0], y[0], 0], [x[1], y[1], 40]))
            v.need(held > 0.5, f"lid not held down at the {end} of the {side} side")

    # Try to wiggle the lid off: explore every reachable shift and tilt while closed.
    for pivot in pivots:
        reach, escaped = wiggle(clash, pivot)
        if escaped:
            v.need(False, f"lid comes off without sliding (lifting its {pivot})")
            break
        for k, val in reach.items():
            v.m[f"play_{k}"] = val
    else:
        for k in ("y+", "y-", "z+", "z-"):
            v.need(v.m[f"play_{k}"] <= 1.1, f"lid rattles {v.m[f'play_{k}']:.1f} mm in {k}")

    for name, b in (("box", box), ("lid", lid)):
        lo, hi = b.mesh.bounds[0] - 0.45, b.mesh.bounds[1] + 0.45
        w, n, at = t.thin_spots(t.voxels(b.mesh, lo, hi, 0.15), b.mesh, 1.35)
        if n >= 10:
            v.m[f"{name}_thin_wall_mm"] = w
            v.need(False, f"{name}: wall about {w:.1f} mm thick near {at}")
        v.m[f"{name}_slit_mm2"] = cut = t.slit_area(b.mesh)
        v.need(cut < 400, f"{name}: nearly cut in two by a narrow slit ({cut:.0f} mm^2 of facing surface)")
    return TruthVerdict(ok=not v.reasons, reasons=v.reasons, measurements=v.m)


def escape_ball(meshes, h=0.2) -> float:
    """Largest ball that can travel from the block's space to the outside, closed."""
    lo, hi = np.array([-46.0, -31, -6]), np.array([46.0, 31, 36])
    # One mesh at a time: rays lose a crossing where box and lid touch.
    grids = [t.voxels(m, lo, hi, h) for m in meshes]
    g = grids[0]
    # Voxel centres put the nearest wall 0 to 0.5 voxel too far away; 0.25 is the middle.
    # Checked on a 3.5 mm channel: reads within 0.1 mm.
    room = 2 * (t.ndi.distance_transform_edt(~np.any([x.solid for x in grids], axis=0)) - 0.25) * h
    a, b = g.index(LO), g.index(HI)
    small, big = 0.0, 8.0
    while big - small > 0.1:
        d = (small + big) / 2
        lab, _ = t.ndi.label(room >= d)
        inner = np.unique(lab[a[0]:b[0], a[1]:b[1], a[2]:b[2]])
        if lab[0, 0, 0] and lab[0, 0, 0] in inner:
            small = d
        else:
            big = d
    return small


def wiggle(clash, pivot, step=0.15, deg=0.5, limit=3.0, max_tilt=8.0):
    """Search over (y shift, z shift, tilt) while the lid is closed in x.

    Tilt turns the lid about one of its edges (`pivot`) so the opposite edge lifts. Moves may
    combine all three at once. The lid escapes if a shift reaches `limit` mm or the tilt
    reaches `max_tilt` degrees. Shift reach is reported at zero tilt.
    """
    start = (0, 0, 0)
    seen, todo = {start}, deque([start])
    reach = {"y+": 0.0, "y-": 0.0, "z+": 0.0, "z-": 0.0}
    moves = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if a or b or c]
    while todo:
        cur = todo.popleft()
        for mv in moves:
            s = tuple(p + q for p, q in zip(cur, mv))
            if s in seen or s[2] < 0:
                continue
            seen.add(s)
            if clash(dy=s[0] * step, dz=s[1] * step, tilt=s[2] * deg, pivot=pivot) > TOUCH:
                continue
            if max(abs(s[0]), abs(s[1])) * step >= limit or s[2] * deg >= max_tilt:
                return reach, True
            if s[2] == 0:
                reach["y+"] = max(reach["y+"], s[0] * step)
                reach["y-"] = max(reach["y-"], -s[0] * step)
                reach["z+"] = max(reach["z+"], s[1] * step)
                reach["z-"] = max(reach["z-"], -s[1] * step)
            todo.append(s)
    return reach, False
