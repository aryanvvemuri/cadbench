"""Naive contract: the original cad-verify spec, kept with its loopholes as the baseline."""

from __future__ import annotations

import math

import numpy as np
import trimesh
from build123d import GeomType, Plane, Shape, Solid, Vector
from nanocct.BRepAdaptor import BRepAdaptor_Surface
from nanocct.BRepAlgoAPI import BRepAlgoAPI_Common
from nanocct.BRepCheck import BRepCheck_Analyzer
from nanocct.BRepExtrema import BRepExtrema_DistShapeShape
from nanocct.BRepGProp import BRepGProp
from nanocct.GProp import GProp_GProps
from nanocct.TopAbs import TopAbs_ShapeEnum
from nanocct.TopExp import TopExp_Explorer

from ..schemas import (
    Box,
    Cylinder,
    Diagnostic,
    NaiveBody,
    NaiveContract,
    NaiveHole,
    NaiveKeepout,
    Primitive,
    Report,
    Tube,
    Vec,
)

_HOLE_AXIS_TOL_DEG = 2.0
_WALL_DEFLECTION = 0.05
_WALL_SAMPLES = 5000
_MIN_RAY_DIST = 1e-4
_GRAZING_DOT_MIN = 0.1
_KEEPOUT_INTERSECT_VOL_TOL = 1e-6


def _unit_vector(v: Vec) -> Vector:
    vec = Vector(v)
    if vec.length <= 1e-12:
        raise ValueError(f"Zero-length direction vector: {v}")
    return vec.normalized()


def _make_primitive(p: Primitive) -> Solid:
    """Build a primitive keepout region in absolute coordinates."""
    if isinstance(p, Box):
        dx = p.max[0] - p.min[0]
        dy = p.max[1] - p.min[1]
        dz = p.max[2] - p.min[2]
        if dx <= 0 or dy <= 0 or dz <= 0:
            raise ValueError(f"Box has non-positive extent: min={p.min}, max={p.max}")
        return Solid.make_box(dx, dy, dz, plane=Plane(origin=p.min))

    if isinstance(p, Cylinder):
        start = Vector(p.start)
        axis = Vector(p.end) - start
        height = axis.length
        if height <= 0 or p.diameter <= 0:
            raise ValueError(
                f"Cylinder requires positive height and diameter: start={p.start}, end={p.end}, diameter={p.diameter}"
            )
        return Solid.make_cylinder(
            p.diameter / 2.0,
            height,
            plane=Plane(origin=start, z_dir=axis),
        )

    if isinstance(p, Tube):
        start = Vector(p.start)
        axis = Vector(p.end) - start
        height = axis.length
        if (
            height <= 0
            or p.outer_diameter <= 0
            or p.inner_diameter < 0
            or p.inner_diameter >= p.outer_diameter
        ):
            raise ValueError(
                f"Invalid Tube dimensions: start={p.start}, end={p.end}, "
                f"inner_diameter={p.inner_diameter}, outer_diameter={p.outer_diameter}"
            )
        plane = Plane(origin=start, z_dir=axis)
        outer = Solid.make_cylinder(p.outer_diameter / 2.0, height, plane=plane)
        if p.inner_diameter == 0:
            return outer
        inner = Solid.make_cylinder(p.inner_diameter / 2.0, height, plane=plane)
        cut_shape = outer.cut(inner)
        solids = cut_shape.solids()
        if len(solids) != 1:
            raise ValueError(f"Expected 1 solid for Tube, got {len(solids)}")
        return solids[0]

    raise TypeError(f"Unsupported primitive kind: {type(p)}")


def _min_wall_thickness(
    shape: Shape,
    deflection: float = _WALL_DEFLECTION,
    samples: int = _WALL_SAMPLES,
) -> tuple[float, Vec | None]:
    """Tessellate shape and shoot inward rays from surface samples to estimate min wall."""
    verts, tris = shape.tessellate(deflection)
    if not verts or not tris:
        raise ValueError("Shape tessellation produced an empty mesh")

    v_arr = np.array([(v.X, v.Y, v.Z) for v in verts], dtype=np.float64)
    f_arr = np.array(tris, dtype=np.int64)
    mesh = trimesh.Trimesh(vertices=v_arr, faces=f_arr, process=True, validate=False)
    mesh.update_faces(mesh.nondegenerate_faces())
    if mesh.is_empty or len(mesh.faces) == 0:
        raise ValueError("Tessellated mesh has no non-degenerate faces")
    if mesh.is_watertight and mesh.volume < 0.0:
        mesh.invert()

    points, face_indices = mesh.sample(samples, return_index=True, seed=0)
    start_normals = mesh.face_normals[face_indices]
    norms = np.linalg.norm(start_normals, axis=1)
    keep = norms > 1e-12
    if not np.any(keep):
        raise ValueError("No valid surface normals sampled for wall thickness")

    points = points[keep]
    ray_dirs = -start_normals[keep] / norms[keep, None]
    origins = points + ray_dirs * 1e-5

    locations, index_ray, index_tri = mesh.ray.intersects_location(
        origins, ray_dirs, multiple_hits=True
    )
    if len(locations) == 0:
        raise ValueError("Wall thickness ray casting produced no intersections")

    vecs = locations - points[index_ray]
    dists = np.linalg.norm(vecs, axis=1)
    hit_normals = mesh.face_normals[index_tri]
    dots = np.einsum("ij,ij->i", ray_dirs[index_ray], hit_normals)

    valid_hits = (dists > _MIN_RAY_DIST) & (dots > _GRAZING_DOT_MIN)
    if not np.any(valid_hits):
        raise ValueError("No non-grazing wall thickness hits above 1e-4 mm")

    valid_dists = dists[valid_hits]
    valid_rays = index_ray[valid_hits]
    min_idx = int(np.argmin(valid_dists))
    min_wall = float(valid_dists[min_idx])
    pt = points[valid_rays[min_idx]]
    return min_wall, (float(pt[0]), float(pt[1]), float(pt[2]))


def _cylindrical_faces_info(shape: Shape) -> list[tuple[float, Vector, Vector]]:
    """Return (diameter, unit_axis, axis_center) for ALL cylindrical faces (convex or concave)."""
    candidates: list[tuple[float, Vector, Vector]] = []
    for face in shape.faces():
        if face.geom_type != GeomType.CYLINDER:
            continue
        adaptor = BRepAdaptor_Surface(face.wrapped)
        cyl = adaptor.Cylinder()
        diameter = 2.0 * float(cyl.Radius())
        ax = cyl.Axis()
        ax_loc = Vector(ax.Location())
        ax_dir = Vector(ax.Direction()).normalized()
        mid_pt = face.bounding_box().center()
        center = ax_loc + ax_dir * (mid_pt - ax_loc).dot(ax_dir)
        candidates.append((diameter, ax_dir, center))
    return candidates


def _check_hole(
    rule: str,
    hole: NaiveHole,
    candidates: list[tuple[float, Vector, Vector]],
) -> tuple[bool, Diagnostic | None]:
    """Check one NaiveHole against all cylindrical faces (ignoring convexity)."""
    req_dir = _unit_vector(hole.axis)
    if not candidates:
        return False, Diagnostic(
            rule=rule,
            message=(
                f"{rule}: no cylindrical faces found "
                f"(required diameter={hole.diameter:.3f}±{hole.diameter_tol:.3f} mm, "
                f"axis={hole.axis}, center={hole.center})"
            ),
            expected=float(hole.diameter),
            actual=None,
        )

    best_score = math.inf
    best_info: tuple[float, Vector, Vector, float, float, float] | None = None

    for cand_diam, cand_dir, cand_center in candidates:
        diam_err = abs(cand_diam - hole.diameter)
        dot_abs = min(1.0, abs(cand_dir.dot(req_dir)))
        axis_angle = math.degrees(math.acos(dot_abs))
        cand_coords = (cand_center.X, cand_center.Y, cand_center.Z)
        pos_diffs = [
            cand_coords[i] - hole.center[i]
            for i in range(3)
            if hole.center[i] is not None
        ]
        pos_err = math.sqrt(sum(d * d for d in pos_diffs))

        if (
            diam_err <= hole.diameter_tol
            and axis_angle <= _HOLE_AXIS_TOL_DEG
            and pos_err <= hole.position_tol
        ):
            return True, None

        score = (
            (pos_err / max(hole.position_tol, 1e-6)) ** 2
            + (diam_err / max(hole.diameter_tol, 1e-6)) ** 2
            + (axis_angle / 5.0) ** 2
        )
        if score < best_score:
            best_score = score
            best_info = (cand_diam, cand_dir, cand_center, diam_err, axis_angle, pos_err)

    assert best_info is not None
    cand_diam, cand_dir, cand_center, _, axis_angle, pos_err = best_info
    return False, Diagnostic(
        rule=rule,
        message=(
            f"{rule}: no matching cylindrical face; closest candidate has "
            f"diameter={cand_diam:.3f} mm (required {hole.diameter:.3f}±{hole.diameter_tol:.3f}), "
            f"axis=({cand_dir.X:.3f}, {cand_dir.Y:.3f}, {cand_dir.Z:.3f}) "
            f"(required {hole.axis}, angle={axis_angle:.2f} deg), "
            f"center=({cand_center.X:.3f}, {cand_center.Y:.3f}, {cand_center.Z:.3f}) "
            f"(required {hole.center}, pos_err={pos_err:.3f} <= {hole.position_tol:.3f} mm)"
        ),
        expected=float(hole.diameter),
        actual=float(cand_diam),
        delta=float(cand_diam - hole.diameter),
        location=(float(cand_center.X), float(cand_center.Y), float(cand_center.Z)),
    )


def _check_keepout(
    rule: str,
    shape: Shape,
    keepout: NaiveKeepout,
) -> tuple[bool, Diagnostic | None]:
    """Check one NaiveKeepout via boolean intersection volume and BRepExtrema distance."""
    region_solid = _make_primitive(keepout.region)

    common = BRepAlgoAPI_Common(shape.wrapped, region_solid.wrapped)
    common.Build()
    if common.HasErrors():
        raise RuntimeError(f"Boolean intersection failed: {common.DumpErrors()}")

    inter_shape = common.Shape()
    inter_vol = 0.0
    explorer = TopExp_Explorer(inter_shape, TopAbs_ShapeEnum.TopAbs_SOLID)
    while explorer.More():
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(explorer.Current(), props)
        inter_vol += float(props.Mass())
        explorer.Next()

    if inter_vol > _KEEPOUT_INTERSECT_VOL_TOL:
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(inter_shape, props)
        com = props.CentreOfMass()
        return False, Diagnostic(
            rule=rule,
            message=(
                f"{rule}: intersection volume {inter_vol:.6f} mm^3 > {_KEEPOUT_INTERSECT_VOL_TOL:.1e} mm^3 "
                f"(required clear with min_clearance={keepout.min_clearance:.3f} mm)"
            ),
            expected=0.0,
            actual=float(inter_vol),
            delta=float(inter_vol),
            location=(float(com.X()), float(com.Y()), float(com.Z())),
        )

    dist_calc = BRepExtrema_DistShapeShape(shape.wrapped, region_solid.wrapped)
    if not dist_calc.IsDone():
        raise RuntimeError("BRepExtrema_DistShapeShape failed")

    dist = 0.0 if dist_calc.InnerSolution() else float(dist_calc.Value())
    if dist < keepout.min_clearance - 1e-9:
        loc: Vec | None = None
        if dist_calc.NbSolution() >= 1:
            pt = dist_calc.PointOnShape1(1)
            loc = (float(pt.X()), float(pt.Y()), float(pt.Z()))
        return False, Diagnostic(
            rule=rule,
            message=(
                f"{rule}: measured clearance {dist:.3f} mm < "
                f"required min_clearance {keepout.min_clearance:.3f} mm"
            ),
            expected=float(keepout.min_clearance),
            actual=float(dist),
            delta=float(dist - keepout.min_clearance),
            location=loc,
        )

    return True, None


def _enabled_non_gate_checks(body_name: str, spec: NaiveBody) -> list[str]:
    names: list[str] = []
    if any(v is not None for v in (spec.max_x, spec.max_y, spec.max_z)):
        names.append(f"{body_name}.bbox")
    if spec.min_wall_thickness is not None:
        names.append(f"{body_name}.wall")
    for hole in spec.required_holes:
        names.append(f"{body_name}.hole.{hole.name}")
    for ko in spec.keepout_zones:
        names.append(f"{body_name}.keepout.{ko.name}")
    return names


def _check_body(
    body_name: str,
    spec: NaiveBody,
    shape: Shape | None,
    checks: dict[str, bool],
    diagnostics: list[Diagnostic],
    metrics: dict[str, float],
) -> bool:
    """Evaluate all enabled checks for one body. Returns True if any gate failed."""
    valid_rule = f"{body_name}.valid"
    solids_rule = f"{body_name}.solids"
    vol_rule = f"{body_name}.volume"
    non_gate_names = _enabled_non_gate_checks(body_name, spec)

    if shape is None:
        for rule in [valid_rule, solids_rule, vol_rule, *non_gate_names]:
            checks[rule] = False
            diagnostics.append(
                Diagnostic(
                    rule=rule,
                    message=f"{rule}: body '{body_name}' is missing from submission",
                    expected="present",
                    actual="missing",
                )
            )
        return True

    gate_failed = False

    # Gate 1: BRepCheck_Analyzer validity
    try:
        is_valid = (not shape.is_empty) and bool(BRepCheck_Analyzer(shape.wrapped).IsValid())
        checks[valid_rule] = is_valid
        if not is_valid:
            gate_failed = True
            actual_state = "empty" if shape.is_empty else "invalid"
            diagnostics.append(
                Diagnostic(
                    rule=valid_rule,
                    message=(
                        f"{valid_rule}: BRepCheck_Analyzer failed "
                        f"(measured {actual_state}, expected valid)"
                    ),
                    expected="valid",
                    actual=actual_state,
                )
            )
    except Exception as exc:
        checks[valid_rule] = False
        gate_failed = True
        diagnostics.append(
            Diagnostic(
                rule=valid_rule,
                message=f"{valid_rule}: internal error: {exc}",
                internal_error=True,
            )
        )

    # Gate 2: expected_solids
    try:
        n_solids = len(shape.solids())
        metrics[f"{body_name}.solids"] = float(n_solids)
        solids_ok = n_solids == spec.expected_solids
        checks[solids_rule] = solids_ok
        if not solids_ok:
            gate_failed = True
            diagnostics.append(
                Diagnostic(
                    rule=solids_rule,
                    message=(
                        f"{solids_rule}: measured {n_solids} solid(s), "
                        f"expected {spec.expected_solids}"
                    ),
                    expected=float(spec.expected_solids),
                    actual=float(n_solids),
                    delta=float(n_solids - spec.expected_solids),
                )
            )
    except Exception as exc:
        checks[solids_rule] = False
        gate_failed = True
        diagnostics.append(
            Diagnostic(
                rule=solids_rule,
                message=f"{solids_rule}: internal error: {exc}",
                internal_error=True,
            )
        )

    # Gate 3: min_volume
    try:
        vol = float(sum(s.volume for s in shape.solids()))
        metrics[f"{body_name}.volume"] = vol
        vol_ok = (
            vol >= spec.min_volume
            if spec.min_volume > 0
            else (vol > 0.0 or spec.expected_solids == 0)
        )
        checks[vol_rule] = vol_ok
        if not vol_ok:
            gate_failed = True
            diagnostics.append(
                Diagnostic(
                    rule=vol_rule,
                    message=(
                        f"{vol_rule}: measured volume {vol:.3f} mm^3, "
                        f"required >= {spec.min_volume:.3f} mm^3"
                    ),
                    expected=float(spec.min_volume),
                    actual=vol,
                    delta=vol - spec.min_volume,
                )
            )
    except Exception as exc:
        checks[vol_rule] = False
        gate_failed = True
        diagnostics.append(
            Diagnostic(
                rule=vol_rule,
                message=f"{vol_rule}: internal error: {exc}",
                internal_error=True,
            )
        )

    if gate_failed:
        for rule in non_gate_names:
            checks[rule] = False
        return True

    # Non-gate: bounding box extents
    if any(v is not None for v in (spec.max_x, spec.max_y, spec.max_z)):
        bbox_rule = f"{body_name}.bbox"
        try:
            bbox = shape.bounding_box()
            sx, sy, sz = float(bbox.size.X), float(bbox.size.Y), float(bbox.size.Z)
            metrics[f"{body_name}.bbox_x"] = sx
            metrics[f"{body_name}.bbox_y"] = sy
            metrics[f"{body_name}.bbox_z"] = sz

            violations: list[tuple[str, float, float]] = []
            for axis_name, measured, limit in (
                ("x", sx, spec.max_x),
                ("y", sy, spec.max_y),
                ("z", sz, spec.max_z),
            ):
                if limit is not None and measured > limit + spec.bbox_tol:
                    violations.append((axis_name, measured, limit))

            if not violations:
                checks[bbox_rule] = True
            else:
                checks[bbox_rule] = False
                worst_axis, worst_measured, worst_limit = max(
                    violations, key=lambda item: item[1] - (item[2] + spec.bbox_tol)
                )
                details = ", ".join(
                    f"{ax}: measured {m:.3f} > allowed {lim + spec.bbox_tol:.3f} (max={lim:.3f})"
                    for ax, m, lim in violations
                )
                diagnostics.append(
                    Diagnostic(
                        rule=bbox_rule,
                        message=(
                            f"{bbox_rule}: bounding box exceeded on {details} "
                            f"(bbox_tol={spec.bbox_tol:.3f} mm)"
                        ),
                        expected=float(worst_limit + spec.bbox_tol),
                        actual=float(worst_measured),
                        delta=float(worst_measured - (worst_limit + spec.bbox_tol)),
                    )
                )
        except Exception as exc:
            checks[bbox_rule] = False
            diagnostics.append(
                Diagnostic(
                    rule=bbox_rule,
                    message=f"{bbox_rule}: internal error: {exc}",
                    internal_error=True,
                )
            )

    # Non-gate: min_wall_thickness
    if spec.min_wall_thickness is not None:
        wall_rule = f"{body_name}.wall"
        try:
            min_wall, hit_loc = _min_wall_thickness(shape)
            metrics[f"{body_name}.min_wall"] = min_wall
            if min_wall >= spec.min_wall_thickness - 1e-3:  # rounding only
                checks[wall_rule] = True
            else:
                checks[wall_rule] = False
                diagnostics.append(
                    Diagnostic(
                        rule=wall_rule,
                        message=(
                            f"{wall_rule}: measured min wall thickness {min_wall:.3f} mm, "
                            f"required >= {spec.min_wall_thickness:.3f} mm"
                        ),
                        expected=float(spec.min_wall_thickness),
                        actual=float(min_wall),
                        delta=float(min_wall - spec.min_wall_thickness),
                        location=hit_loc,
                    )
                )
        except Exception as exc:
            checks[wall_rule] = False
            diagnostics.append(
                Diagnostic(
                    rule=wall_rule,
                    message=f"{wall_rule}: internal error: {exc}",
                    internal_error=True,
                )
            )

    # Non-gate: required_holes (all cylindrical faces, convex or concave)
    if spec.required_holes:
        cyl_candidates: list[tuple[float, Vector, Vector]] | None = None
        cyl_err: Exception | None = None
        try:
            cyl_candidates = _cylindrical_faces_info(shape)
        except Exception as exc:
            cyl_err = exc

        for hole in spec.required_holes:
            hole_rule = f"{body_name}.hole.{hole.name}"
            if cyl_err is not None:
                checks[hole_rule] = False
                diagnostics.append(
                    Diagnostic(
                        rule=hole_rule,
                        message=f"{hole_rule}: internal error: {cyl_err}",
                        internal_error=True,
                    )
                )
                continue
            try:
                assert cyl_candidates is not None
                ok, diag = _check_hole(hole_rule, hole, cyl_candidates)
                checks[hole_rule] = ok
                if diag is not None:
                    diagnostics.append(diag)
            except Exception as exc:
                checks[hole_rule] = False
                diagnostics.append(
                    Diagnostic(
                        rule=hole_rule,
                        message=f"{hole_rule}: internal error: {exc}",
                        internal_error=True,
                    )
                )

    # Non-gate: keepout_zones
    for keepout in spec.keepout_zones:
        ko_rule = f"{body_name}.keepout.{keepout.name}"
        try:
            ok, diag = _check_keepout(ko_rule, shape, keepout)
            checks[ko_rule] = ok
            if diag is not None:
                diagnostics.append(diag)
        except Exception as exc:
            checks[ko_rule] = False
            diagnostics.append(
                Diagnostic(
                    rule=ko_rule,
                    message=f"{ko_rule}: internal error: {exc}",
                    internal_error=True,
                )
            )

    return False


def evaluate(contract: NaiveContract, bodies: dict[str, Shape]) -> Report:
    """Evaluate a NaiveContract against named CAD bodies, preserving baseline loopholes."""
    checks: dict[str, bool] = {}
    diagnostics: list[Diagnostic] = []
    metrics: dict[str, float] = {}
    any_gate_failed = False

    for body_name, spec in contract.bodies.items():
        shape = bodies.get(body_name)
        if _check_body(body_name, spec, shape, checks, diagnostics, metrics):
            any_gate_failed = True

    total = len(checks)
    n_passed = sum(1 for ok in checks.values() if ok)
    if any_gate_failed:
        reward = 0.0
        passed = False
    elif total == 0:
        reward = 1.0
        passed = True
    else:
        reward = n_passed / total
        passed = n_passed == total

    return Report(
        contract="naive",
        passed=passed,
        reward=reward,
        checks=checks,
        diagnostics=diagnostics,
        metrics=metrics,
    )
