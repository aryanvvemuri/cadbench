"""Draw docs/useless_but_passed.png from the published STL files. Red marks the only connection.

Run: uv run python tools/make_figure.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "results" / "useless_but_passed"
BASE, WEAK = np.array([0.62, 0.70, 0.80]), np.array([0.86, 0.16, 0.14])

# folder, body, view direction (towards the camera), weak region (min, max), caption
PANELS = [
    ("motor_bracket__claude-opus-5-6__r1", "part", (0.55, 1.0, 0.55),
     [((20.6, -1, 33.3), (30.9, 3.2, 36.7)), ((-30.9, -1, 33.3), (-20.6, 3.2, 36.7))],
     "Motor bracket\nThe motor plate hangs on two 3.1 mm bars,\nso a push on the motor twists it"),
    ("sliding_lid_box__claude-opus-5-6__r0", "box", (1.0, 0.75, 0.42),
     [((37.2, 22.5, 7.9), (39.0, 24.3, 9.3))],
     "Box with a sliding lid (lid not shown)\nThe walls are cut through all the way round;\none 1.6 mm pin holds the top half on"),
    ("port_manifold__claude-opus-5-6__r0", "part", (-0.35, -1.0, 0.95),
     [((-13.95, -7.6, -0.1), (-6.0, -4.4, 3.1))],
     "Three-port manifold\nThe bolt clamps a loose boss, joined to\nthe manifold by one 3 mm strut"),
]


def render(mesh: trimesh.Trimesh, view, weak, width=900, height=700, paint=None, fit=None) -> np.ndarray:
    """Orthographic ray cast with soft shading, dark outlines and the weak region in red.

    paint: a colour for each face. fit: (centre point, mm per pixel) instead of filling the picture.
    """
    n = np.array(view, float) / np.linalg.norm(view)
    right = np.cross((0, 0, 1), n)
    right /= np.linalg.norm(right)
    up = np.cross(n, right)
    v = mesh.vertices
    u0, u1 = (v @ right).min(), (v @ right).max()
    w0, w1 = (v @ up).min(), (v @ up).max()
    px = max((u1 - u0) / width, (w1 - w0) / height) * 1.06
    middle_u, middle_w = (u0 + u1) / 2, (w0 + w1) / 2
    if fit:
        middle_u, middle_w, px = np.dot(fit[0], right), np.dot(fit[0], up), fit[1]
    us = middle_u + (np.arange(width) - width / 2) * px
    ws = middle_w - (np.arange(height) - height / 2) * px
    U, W = np.meshgrid(us, ws)
    far = (v @ n).max() + 10
    origins = U.ravel()[:, None] * right + W.ravel()[:, None] * up + far * n
    face = mesh.ray.intersects_first(origins, np.tile(-n, (len(origins), 1)))
    hit = face >= 0
    normal = np.zeros((len(face), 3))
    normal[hit] = mesh.face_normals[face[hit]]
    depth = np.full(len(face), np.nan)
    corner = mesh.triangles[face[hit], 0]
    depth[hit] = np.einsum("ij,ij->i", origins[hit] - corner, normal[hit]) / (normal[hit] @ n)
    points = origins - np.nan_to_num(depth)[:, None] * n

    light = 0.75 * n + 0.5 * up + 0.35 * -right
    light /= np.linalg.norm(light)
    shade = 0.42 + 0.58 * np.clip(normal @ light, 0, 1)
    colour = np.tile(BASE, (len(face), 1))
    if paint is not None:
        colour[hit] = paint[face[hit]]
    for lo, hi in weak:
        colour[hit & np.all((points >= lo) & (points <= hi), axis=1)] = WEAK
    image = np.ones((len(face), 3))
    image[hit] = colour[hit] * shade[hit, None]
    image = image.reshape(height, width, 3)

    # Outline wherever the surface direction or depth jumps between neighbouring pixels.
    N, D = normal.reshape(height, width, 3), np.nan_to_num(depth, nan=1e3).reshape(height, width)
    edge = np.zeros((height, width), bool)
    for axis in (0, 1):
        turn = np.linalg.norm(np.diff(N, axis=axis), axis=2) > 0.35
        jump = np.abs(np.diff(D, axis=axis)) > 1.0
        edge |= np.pad(turn | jump, [(0, 1), (0, 0)] if axis == 0 else [(0, 0), (0, 1)])
    image[edge] *= 0.35
    return image


def main() -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.9), dpi=130)
    for ax, (folder, body, view, weak, caption) in zip(axes, PANELS):
        ax.imshow(render(trimesh.load_mesh(PARTS / folder / f"{body}.stl"), view, weak),
                  interpolation="antialiased")
        ax.set_title(caption, fontsize=12.5, linespacing=1.4)
        ax.axis("off")
    fig.tight_layout()
    (ROOT / "docs").mkdir(exist_ok=True)
    fig.savefig(ROOT / "docs" / "useless_but_passed.png", facecolor="white", bbox_inches="tight", pad_inches=0.15)


if __name__ == "__main__":
    main()
