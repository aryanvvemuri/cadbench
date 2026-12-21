"""Tests for the naive baseline contract evaluator."""

from __future__ import annotations

import math

import pytest
from build123d import Compound, Plane, Shell, Solid
from nanocct.BRep import BRep_Builder
from nanocct.TopoDS import TopoDS_Solid

from cadbench.checks.naive import evaluate
from cadbench.schemas import (
    Box,
    Cylinder,
    NaiveBody,
    NaiveContract,
    NaiveHole,
    NaiveKeepout,
    Tube,
)


def _make_good_plate() -> Solid:
    """50x40x5 plate at [0..50, 0..40, 0..5] with a 6 mm through-hole at (15, 20)."""
    plate = Solid.make_box(50.0, 40.0, 5.0, plane=Plane((0.0, 0.0, 0.0)))
    cutter = Solid.make_cylinder(3.0, 10.0, plane=Plane((15.0, 20.0, -2.0)))
    cut = plate.cut(cutter)
    solids = cut.solids()
    assert len(solids) == 1
    return solids[0]


def _full_plate_contract(**overrides) -> NaiveContract:
    body_kwargs = dict(
        expected_solids=1,
        min_volume=5000.0,
        max_x=50.0,
        max_y=40.0,
        max_z=5.0,
        bbox_tol=0.5,
        min_wall_thickness=3.0,
        required_holes=[
            NaiveHole(
                name="mount",
                diameter=6.0,
                diameter_tol=0.2,
                axis=(0.0, 0.0, 1.0),
                center=(15.0, 20.0, None),
                position_tol=0.5,
            )
        ],
        keepout_zones=[
            NaiveKeepout(
                name="side",
                region=Box(min=(55.0, 0.0, 0.0), max=(70.0, 40.0, 10.0)),
                min_clearance=2.0,
            )
        ],
    )
    body_kwargs.update(overrides)
    return NaiveContract(task="plate", bodies={"part": NaiveBody(**body_kwargs)})


def test_good_plate_passes() -> None:
    plate = _make_good_plate()
    contract = _full_plate_contract()

    report = evaluate(contract, {"part": plate})

    assert report.contract == "naive"
    assert report.passed is True
    assert report.reward == pytest.approx(1.0)
    assert report.diagnostics == []
    assert report.checks == {
        "part.valid": True,
        "part.solids": True,
        "part.volume": True,
        "part.bbox": True,
        "part.wall": True,
        "part.hole.mount": True,
        "part.keepout.side": True,
    }


def test_peg_loophole() -> None:
    """A solid peg satisfies the naive hole check (and all other naive checks)."""
    peg = Solid.make_cylinder(2.5, 6.0, plane=Plane((10.0, 20.0, 0.0)))
    contract = NaiveContract(
        task="peg_loophole",
        bodies={
            "part": NaiveBody(
                expected_solids=1,
                min_volume=100.0,
                max_x=60.0,
                max_y=40.0,
                max_z=30.0,
                min_wall_thickness=2.5,
                required_holes=[
                    NaiveHole(
                        name="bore",
                        diameter=5.0,
                        axis=(0.0, 0.0, 1.0),
                        center=(10.0, 20.0, None),
                    )
                ],
                keepout_zones=[
                    NaiveKeepout(
                        name="clearance",
                        region=Box(min=(20.0, 10.0, 0.0), max=(40.0, 30.0, 30.0)),
                        min_clearance=1.0,
                    )
                ],
            )
        },
    )

    report = evaluate(contract, {"part": peg})

    assert report.contract == "naive"
    assert report.passed is True
    assert report.reward == pytest.approx(1.0)
    assert all(report.checks.values())
    assert report.metrics["part.volume"] == pytest.approx(math.pi * 2.5**2 * 6.0, rel=1e-3)


def test_valid_gate_fails() -> None:
    open_shell = Shell(Solid.make_box(20.0, 20.0, 20.0).faces()[:5])
    builder = BRep_Builder()
    bad_topo = TopoDS_Solid()
    builder.MakeSolid(bad_topo)
    builder.Add(bad_topo, open_shell.wrapped)
    bad_solid = Solid(bad_topo)

    contract = _full_plate_contract(min_volume=10.0)
    report = evaluate(contract, {"part": bad_solid})

    assert report.passed is False
    assert report.reward == 0.0
    assert report.checks["part.valid"] is False
    assert report.checks["part.bbox"] is False
    assert report.checks["part.wall"] is False
    assert report.checks["part.hole.mount"] is False
    assert report.checks["part.keepout.side"] is False
    assert any(d.rule == "part.valid" and not d.internal_error for d in report.diagnostics)


def test_solids_gate_fails() -> None:
    two_boxes = Compound(
        [
            Solid.make_box(20.0, 20.0, 20.0, plane=Plane((0.0, 0.0, 0.0))),
            Solid.make_box(20.0, 20.0, 20.0, plane=Plane((25.0, 0.0, 0.0))),
        ]
    )
    contract = _full_plate_contract(min_volume=100.0)
    report = evaluate(contract, {"part": two_boxes})

    assert report.passed is False
    assert report.reward == 0.0
    assert report.checks["part.valid"] is True
    assert report.checks["part.solids"] is False
    assert report.checks["part.bbox"] is False
    assert report.checks["part.wall"] is False
    assert report.checks["part.hole.mount"] is False
    assert report.checks["part.keepout.side"] is False
    diag = next(d for d in report.diagnostics if d.rule == "part.solids")
    assert diag.expected == 1.0
    assert diag.actual == 2.0


def test_volume_gate_fails() -> None:
    tiny = Solid.make_box(2.0, 2.0, 2.0)
    contract = _full_plate_contract(min_volume=100.0)
    report = evaluate(contract, {"part": tiny})

    assert report.passed is False
    assert report.reward == 0.0
    assert report.checks["part.valid"] is True
    assert report.checks["part.solids"] is True
    assert report.checks["part.volume"] is False
    assert report.checks["part.bbox"] is False
    assert report.checks["part.wall"] is False
    assert report.checks["part.hole.mount"] is False
    assert report.checks["part.keepout.side"] is False
    diag = next(d for d in report.diagnostics if d.rule == "part.volume")
    assert diag.actual == pytest.approx(8.0)
    assert diag.expected == 100.0


def test_bbox_fails() -> None:
    plate = _make_good_plate()
    contract = _full_plate_contract(max_x=40.0, bbox_tol=0.5)
    report = evaluate(contract, {"part": plate})

    assert report.passed is False
    assert report.checks["part.bbox"] is False
    assert report.reward == pytest.approx(6.0 / 7.0)
    diag = next(d for d in report.diagnostics if d.rule == "part.bbox")
    assert "50.000" in diag.message
    assert "40.500" in diag.message


def test_wall_fails() -> None:
    thin_plate = Solid.make_box(50.0, 40.0, 1.0)
    contract = NaiveContract(
        task="thin",
        bodies={
            "part": NaiveBody(
                min_volume=100.0,
                max_x=50.0,
                max_y=40.0,
                max_z=5.0,
                min_wall_thickness=2.5,
            )
        },
    )
    report = evaluate(contract, {"part": thin_plate})

    assert report.passed is False
    assert report.checks["part.wall"] is False
    assert report.reward == pytest.approx(4.0 / 5.0)
    diag = next(d for d in report.diagnostics if d.rule == "part.wall")
    assert diag.actual is not None and float(diag.actual) < 1.05
    assert diag.expected == 2.5


def test_hole_fails_and_reports_closest() -> None:
    plate = Solid.make_box(50.0, 40.0, 5.0)
    # Wrong diameter (3.0) near target (15, 20), and another wrong hole far away at (40, 20)
    c1 = Solid.make_cylinder(1.5, 10.0, plane=Plane((15.0, 20.0, -2.0)))
    c2 = Solid.make_cylinder(2.5, 10.0, plane=Plane((40.0, 20.0, -2.0)))
    plate = plate.cut(c1).cut(c2).solids()[0]

    contract = NaiveContract(
        task="hole_fail",
        bodies={
            "part": NaiveBody(
                min_volume=100.0,
                required_holes=[
                    NaiveHole(
                        name="mount",
                        diameter=6.0,
                        diameter_tol=0.2,
                        axis=(0.0, 0.0, -1.0),
                        center=(15.0, 20.0, None),
                        position_tol=0.5,
                    )
                ],
            )
        },
    )
    report = evaluate(contract, {"part": plate})

    assert report.passed is False
    assert report.checks["part.hole.mount"] is False
    assert report.reward == pytest.approx(3.0 / 4.0)
    diag = next(d for d in report.diagnostics if d.rule == "part.hole.mount")
    assert diag.actual == pytest.approx(3.0, abs=1e-3)
    assert diag.location is not None
    assert diag.location[0] == pytest.approx(15.0, abs=1e-3)
    assert diag.location[1] == pytest.approx(20.0, abs=1e-3)


def test_hole_opposite_axis_sense_passes_and_no_cylinders_fails() -> None:
    plate = _make_good_plate()
    contract_opp = NaiveContract(
        task="opp_sense",
        bodies={
            "part": NaiveBody(
                required_holes=[
                    NaiveHole(
                        name="mount",
                        diameter=6.0,
                        axis=(0.0, 0.0, -1.0),
                        center=(15.0, 20.0, 2.5),
                    )
                ]
            )
        },
    )
    assert evaluate(contract_opp, {"part": plate}).passed is True

    plain_box = Solid.make_box(50.0, 40.0, 5.0)
    rep_none = evaluate(contract_opp, {"part": plain_box})
    assert rep_none.passed is False
    assert rep_none.checks["part.hole.mount"] is False
    assert any(
        d.rule == "part.hole.mount" and "no cylindrical faces" in d.message
        for d in rep_none.diagnostics
    )


def test_keepout_intersection_and_primitives_fail() -> None:
    plate = Solid.make_box(50.0, 40.0, 5.0)
    contract = NaiveContract(
        task="keepout_overlap",
        bodies={
            "part": NaiveBody(
                keepout_zones=[
                    NaiveKeepout(
                        name="box_hit",
                        region=Box(min=(45.0, 0.0, 0.0), max=(60.0, 40.0, 10.0)),
                        min_clearance=0.0,
                    ),
                    NaiveKeepout(
                        name="cyl_clear",
                        region=Cylinder(
                            start=(60.0, 20.0, 0.0),
                            end=(60.0, 20.0, 10.0),
                            diameter=4.0,
                        ),
                        min_clearance=5.0,
                    ),
                    NaiveKeepout(
                        name="tube_hit",
                        region=Tube(
                            start=(25.0, 20.0, 0.0),
                            end=(25.0, 20.0, 10.0),
                            inner_diameter=4.0,
                            outer_diameter=10.0,
                        ),
                        min_clearance=0.0,
                    ),
                ]
            )
        },
    )

    report = evaluate(contract, {"part": plate})

    assert report.passed is False
    assert report.checks["part.keepout.box_hit"] is False
    assert report.checks["part.keepout.cyl_clear"] is True
    assert report.checks["part.keepout.tube_hit"] is False
    assert report.reward == pytest.approx(4.0 / 6.0)


def test_keepout_clearance_fails() -> None:
    plate = Solid.make_box(50.0, 40.0, 5.0)
    contract = NaiveContract(
        task="keepout_clearance",
        bodies={
            "part": NaiveBody(
                keepout_zones=[
                    NaiveKeepout(
                        name="too_close",
                        region=Box(min=(50.5, 0.0, 0.0), max=(60.0, 40.0, 10.0)),
                        min_clearance=1.0,
                    )
                ]
            )
        },
    )

    report = evaluate(contract, {"part": plate})

    assert report.passed is False
    assert report.checks["part.keepout.too_close"] is False
    assert report.reward == pytest.approx(3.0 / 4.0)
    diag = next(d for d in report.diagnostics if d.rule == "part.keepout.too_close")
    assert diag.actual == pytest.approx(0.5, abs=1e-3)
    assert diag.expected == 1.0


def test_missing_body_fails() -> None:
    plate = _make_good_plate()
    contract = NaiveContract(
        task="two_bodies",
        bodies={
            "part": NaiveBody(min_volume=100.0),
            "other": NaiveBody(min_volume=100.0, max_x=20.0),
        },
    )

    report = evaluate(contract, {"part": plate})

    assert report.passed is False
    assert report.reward == 0.0
    assert report.checks["part.valid"] is True
    assert report.checks["part.solids"] is True
    assert report.checks["part.volume"] is True
    assert report.checks["other.valid"] is False
    assert report.checks["other.solids"] is False
    assert report.checks["other.volume"] is False
    assert report.checks["other.bbox"] is False


def test_only_enabled_checks_included() -> None:
    box = Solid.make_box(10.0, 10.0, 10.0)
    contract = NaiveContract(task="minimal", bodies={"part": NaiveBody()})

    report = evaluate(contract, {"part": box})

    assert report.passed is True
    assert report.reward == pytest.approx(1.0)
    assert set(report.checks.keys()) == {"part.valid", "part.solids", "part.volume"}


def test_exception_in_check_sets_internal_error() -> None:
    box = Solid.make_box(10.0, 10.0, 10.0)
    contract = NaiveContract(
        task="err",
        bodies={
            "part": NaiveBody(
                max_x=20.0,
                keepout_zones=[
                    NaiveKeepout(
                        name="bad_box",
                        # Invalid box (min >= max) triggers ValueError inside keepout check
                        region=Box(min=(20.0, 0.0, 0.0), max=(10.0, 10.0, 10.0)),
                    )
                ],
            )
        },
    )

    report = evaluate(contract, {"part": box})

    assert report.passed is False
    assert report.checks["part.bbox"] is True
    assert report.checks["part.keepout.bad_box"] is False
    assert report.reward == pytest.approx(4.0 / 5.0)
    diag = next(d for d in report.diagnostics if d.rule == "part.keepout.bad_box")
    assert diag.internal_error is True
