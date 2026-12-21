"""Geometry helpers for contract checks. Interfaces are fixed; see docstrings.

NOT used by tasks/*/truth.py, which must stay independent.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import trimesh
from build123d import Shape, Solid

from .schemas import Primitive, Vec


def load_step(path: str | Path) -> Shape:
    """Import a STEP file. Raises ValueError if it is unreadable or holds no solid."""
    raise NotImplementedError


def make_primitive(p: Primitive) -> Solid:
    """Build the primitive in absolute coordinates (cylinders/tubes work on any axis)."""
    raise NotImplementedError


def primitive_volume(p: Primitive) -> float:
    """Analytic volume."""
    raise NotImplementedError


def validity_errors(shape: Shape) -> list[str]:
    """[] if BRepCheck passes, all shells are closed, every solid has positive volume,
    and solids do not overlap each other. Otherwise human-readable reasons."""
    raise NotImplementedError


def overlap(a: Shape, b: Shape) -> tuple[float, Vec | None]:
    """(volume of a∩b in mm^3, centroid of it or None). Robust to empty results, to
    boolean results that are lists/compounds, and to touching-only contact (0 volume).
    Must raise GeometryError, never return 0, when the kernel boolean fails."""
    raise NotImplementedError


class GeometryError(RuntimeError):
    """The kernel could not answer. Callers must treat this as a failed check."""


def min_distance(a: Shape, b: Shape) -> tuple[float, Vec | None]:
    """BRepExtrema distance and nearest point on a. 0.0 when they overlap or one contains the other."""
    raise NotImplementedError


def section_area(shape: Shape, axis: str, value: float) -> float:
    """Area of the planar cut normal to axis at coordinate value."""
    raise NotImplementedError


def translated(shape: Shape, offset: Vec) -> Shape:
    raise NotImplementedError


def to_mesh(shape: Shape, linear: float = 0.05, angular: float = 0.2) -> trimesh.Trimesh:
    """Watertight, outward-oriented triangle mesh with merged vertices."""
    raise NotImplementedError


def thinnest_wall(mesh: trimesh.Trimesh, samples: int, seed: int = 0) -> tuple[float, Vec | None]:
    """Smallest opposed-wall ray distance (see MinWallCheck) and its location.

    Samples are area-weighted PLUS at least one per triangle group so small thin features are
    not missed. Deterministic for a given seed. Returns (inf, None) if nothing qualifies."""
    raise NotImplementedError


def rays_hit(meshes: list[trimesh.Trimesh], origins: np.ndarray, directions: np.ndarray) -> np.ndarray:
    """Boolean per ray: hits any mesh."""
    raise NotImplementedError
