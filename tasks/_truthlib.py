"""Tools for truth scripts: triangle meshes, mesh booleans (manifold3d) and voxels.

Deliberately shares no code with src/cadbench. Only STEP import and tessellation come from
the CAD kernel. Resolution limits are stated where they matter.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import manifold3d as m3
import numpy as np
import trimesh
from build123d import import_step
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_flow


@dataclass
class Verdict:
    reasons: list[str] = field(default_factory=list)
    m: dict[str, float] = field(default_factory=dict)

    def need(self, cond: bool, why: str) -> bool:
        if not cond:
            self.reasons.append(why)
        return bool(cond)


@dataclass
class Body:
    mesh: trimesh.Trimesh
    man: m3.Manifold
    pieces: int


def load(path: str) -> Body:
    """Raises ValueError when the shape is not a closed solid."""
    verts, faces, n = [], [], 0
    for solid in import_step(path).solids():
        v, f = solid.tessellate(0.03, 0.15)
        verts += [(p.X, p.Y, p.Z) for p in v]
        faces += [tuple(i + n for i in t) for t in f]
        n = len(verts)
    if not faces:
        raise ValueError("no solid geometry")
    mesh = trimesh.Trimesh(np.array(verts), np.array(faces), process=False)
    mesh.merge_vertices(digits_vertex=5)
    mesh.update_faces(mesh.nondegenerate_faces(height=1e-9))
    mesh.remove_unreferenced_vertices()
    if not mesh.is_watertight:
        raise ValueError("surface is not closed")
    if mesh.volume < 0:
        mesh.invert()
    man = m3.Manifold(m3.Mesh(np.asarray(mesh.vertices, np.float32), np.asarray(mesh.faces, np.uint32)))
    if man.status() != m3.Error.NoError or man.volume() <= 0:
        raise ValueError(f"mesh is not a valid solid ({man.status()})")
    # Union with itself resolves bodies that overlap or touch, so pieces means loose pieces.
    pieces = sum(1 for p in man.decompose() if p.volume() > 0)
    return Body(mesh, man, pieces)


# ---------------------------------------------------------------- shapes and overlaps
def cyl(start, end, d, n=96) -> m3.Manifold:
    s, e = np.array(start, float), np.array(end, float)
    L = np.linalg.norm(e - s)
    r = d / 2 / np.cos(np.pi / n)  # circumscribed: never smaller than the true cylinder
    T = trimesh.geometry.align_vectors([0, 0, 1], (e - s) / L)
    T[:3, 3] = s
    return m3.Manifold.cylinder(L, r, r, n).transform(T[:3, :])


def box(lo, hi) -> m3.Manifold:
    lo, hi = np.array(lo, float), np.array(hi, float)
    return m3.Manifold.cube(tuple(hi - lo)).translate(tuple(lo))


def hit(a: m3.Manifold, b: m3.Manifold) -> float:
    return max(0.0, (a ^ b).volume())


def outside(mesh, lo, hi) -> float:
    """How far the mesh sticks out of the allowed box."""
    b = mesh.bounds
    return float(max((np.array(lo) - b[0]).max(), (b[1] - np.array(hi)).max(), 0))


# ---------------------------------------------------------------- rays
def cast(mesh, origins, direction) -> np.ndarray:
    """Distance to the first hit for each origin (inf if none)."""
    o = np.asarray(origins, float)
    d = np.tile(np.asarray(direction, float), (len(o), 1))
    loc, ray, _ = mesh.ray.intersects_location(o, d, multiple_hits=False)
    out = np.full(len(o), np.inf)
    out[ray] = np.linalg.norm(loc - o[ray], axis=1)
    return out


def ring_points(center, normal, radii, n=48) -> np.ndarray:
    T = trimesh.geometry.align_vectors([0, 0, 1], normal)[:3, :3]
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + 0.013
    p = np.concatenate([np.c_[r * np.cos(a), r * np.sin(a), 0 * a] for r in radii])
    return p @ T.T + np.array(center, float)


def flat_height(mesh, center, normal, radii, far) -> tuple[float, float]:
    """Look back along -normal from `far` mm away. Returns (median height, spread) of the
    surface above `center`. A flat seat has a spread near 0; spread is inf if a ray misses."""
    n = np.array(normal, float)
    d = cast(mesh, ring_points(np.array(center, float) + n * far, n, radii), -n)
    if not np.isfinite(d).all():
        return float("nan"), float("inf")
    h = far - d
    return float(np.median(h)), float(h.max() - h.min())


# ---------------------------------------------------------------- voxels
@dataclass
class Grid:
    lo: np.ndarray
    h: float
    solid: np.ndarray  # bool [x, y, z]

    def index(self, p) -> tuple[int, int, int]:
        return tuple(((np.array(p, float) - self.lo) / self.h).astype(int))

    def centres(self, axis) -> np.ndarray:
        return self.lo[axis] + (np.arange(self.solid.shape[axis]) + 0.5) * self.h


def voxels(mesh, lo, hi, h) -> Grid:
    """Voxel centres inside the mesh, by even-odd ray crossing along z."""
    lo, hi = np.array(lo, float), np.array(hi, float)
    shape = np.round((hi - lo) / h).astype(int)
    xs = lo[0] + (np.arange(shape[0]) + 0.5) * h + 1.7e-4  # nudge off mesh edges
    ys = lo[1] + (np.arange(shape[1]) + 0.5) * h + 2.3e-4
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    z0 = min(lo[2], mesh.bounds[0][2]) - 1.0
    o = np.c_[X.ravel(), Y.ravel(), np.full(X.size, z0)]
    delta = np.zeros((X.size, shape[2] + 1), np.int16)
    todo, rng = np.arange(X.size), np.random.default_rng(0)
    for _ in range(6):
        loc, ray, tri = mesh.ray.intersects_location(o[todo], np.tile([0.0, 0, 1], (len(todo), 1)), multiple_hits=True)
        # Signed crossings: entering faces look down (-1), leaving faces look up (+1).
        sign = np.sign(mesh.face_normals[tri][:, 2]).astype(np.int16)
        k = np.clip(np.ceil((loc[:, 2] - lo[2]) / h - 0.5).astype(int), 0, shape[2])
        delta[todo] = 0
        np.add.at(delta, (todo[ray], k), -sign)
        # A ray that clips a triangle edge can count it twice or not at all. Entries and exits
        # must balance and never go negative; otherwise shoot that column again, slightly moved.
        run = np.cumsum(delta[todo], axis=1)
        todo = todo[(run[:, -1] != 0) | (run.min(axis=1) < 0)]
        if not len(todo):
            break
        o[todo, :2] += rng.uniform(-0.04, 0.04, (len(todo), 2)) * h
    else:
        raise RuntimeError(f"{len(todo)} voxel columns could not be resolved")
    inside = np.cumsum(delta, axis=1)[:, :-1] > 0
    return Grid(lo, h, inside.reshape(tuple(shape)))


def thin_spots(g: Grid, mesh, limit: float) -> tuple[float, int, list[float] | None]:
    """Walls thinner than `limit`: (thinnest value, number of confirmed samples, where).

    1. Candidates: voxels where the distance transform peaks (roughly) below limit / 2, i.e.
       the middle of something thin. Loose on purpose, so it also picks up some wedges.
    2. Each candidate is measured on the mesh: a line through it, square to the nearest
       surface, gives the real thickness. It counts only if the two faces are within 30
       degrees of parallel, so sharp edges and blends are not called walls.
    """
    pad = np.pad(g.solid, 1)
    dist = ndi.distance_transform_edt(pad)[1:-1, 1:-1, 1:-1].astype(np.float32) * g.h
    r = max(1, int(np.ceil(0.75 * limit / g.h)))
    peak = ndi.maximum_filter(dist, size=2 * r + 1)
    # distance reads up to one voxel high, so widen the net by that much
    cand = np.argwhere(g.solid & (2 * dist < limit + g.h) & (dist >= peak - 0.25 * r * g.h))
    if not len(cand):
        return float("inf"), 0, None
    if len(cand) > 3000:
        cand = cand[np.random.default_rng(0).choice(len(cand), 3000, replace=False)]
    p = g.lo + (cand + 0.5) * g.h
    _, d, tri = trimesh.proximity.closest_point(mesh, p)
    n = mesh.face_normals[tri]  # outward normal of the nearest face
    origins, back = p + n * (d[:, None] - 1e-3), -n
    loc, ray, far = mesh.ray.intersects_location(origins, back, multiple_hits=False)
    thick = np.linalg.norm(loc - origins[ray], axis=1) + 1e-3
    parallel = np.einsum("ij,ij->i", mesh.face_normals[far], n[ray]) < -np.cos(np.radians(30))
    bad = parallel & (thick < limit) & (thick > 0.01)
    if not bad.any():
        return float("inf"), 0, None
    i = np.flatnonzero(bad)[thick[bad].argmin()]
    return float(thick[i]), int(bad.sum()), p[ray[i]].round(1).tolist()


def load_area(g: Grid, sources: np.ndarray, sinks: np.ndarray, z_lo: float, z_hi: float) -> float:
    """Max flow (mm^2) through solid voxels between the planes z_lo and z_hi."""
    z = g.centres(2)
    up, dn = z > z_hi, z < z_lo
    node = np.full(g.solid.shape, -1, np.int64)

    def ends(mask, seeds):
        lab, _ = ndi.label(g.solid & mask[None, None, :])
        keep = np.setdiff1d(np.unique(lab[seeds & g.solid & mask[None, None, :]]), [0])
        return np.isin(lab, keep) & (lab > 0)

    node[ends(up, sources)] = 0
    node[ends(dn, sinks)] = 1
    mid = g.solid & ~up[None, None, :] & ~dn[None, None, :]
    node[mid] = np.arange(mid.sum()) + 2
    n = int(mid.sum()) + 2
    A, B = [], []
    for ax in range(3):
        a = np.moveaxis(node, ax, 0)
        p, q = a[:-1].ravel(), a[1:].ravel()
        ok = (p >= 0) & (q >= 0) & (p != q)
        A.append(p[ok]); B.append(q[ok])
    a, b = np.concatenate(A), np.concatenate(B)
    r, c = np.r_[a, b], np.r_[b, a]
    if not len(r):
        return 0.0
    w = coo_matrix((np.ones(len(r), np.int32), (r, c)), shape=(n, n)).tocsr()
    return float(maximum_flow(w, 0, 1).flow_value * g.h**2)
