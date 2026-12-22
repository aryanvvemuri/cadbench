"""Shared data types. Every other module depends on this file; change it only on purpose.

Units are millimetres. Points and directions are [x, y, z] in the task's fixed frame.
A submission is a set of named bodies ({"part": solid} for one-body tasks).
"""

from __future__ import annotations

from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field

Vec = tuple[float, float, float]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


# ---------------------------------------------------------------- primitives
class Box(Strict):
    kind: Literal["box"] = "box"
    min: Vec
    max: Vec


class Cylinder(Strict):
    """Solid cylinder from `start` to `end` (axis end points)."""

    kind: Literal["cylinder"] = "cylinder"
    start: Vec
    end: Vec
    diameter: float


class Tube(Strict):
    """Cylinder with a coaxial bore removed."""

    kind: Literal["tube"] = "tube"
    start: Vec
    end: Vec
    inner_diameter: float
    outer_diameter: float


Primitive = Annotated[Union[Box, Cylinder, Tube], Field(discriminator="kind")]


# ---------------------------------------------------------------- results
class Diagnostic(Strict):
    rule: str  # check name, e.g. "bolt_left_clear"
    message: str  # compiler style: what, measured, required, where
    expected: str | float | None = None
    actual: str | float | None = None
    delta: float | None = None
    location: Vec | None = None
    internal_error: bool = False  # the check itself crashed (still counts as a failure)


class Report(Strict):
    """Outcome of one contract on one submission."""

    contract: Literal["naive", "hardened"]
    passed: bool
    reward: float  # 0 if a gate failed, else fraction of checks passed
    checks: dict[str, bool]
    diagnostics: list[Diagnostic] = []
    metrics: dict[str, float] = {}


class TruthVerdict(Strict):
    """Independent judgement of whether the part does its job. Never uses contract code."""

    ok: bool
    reasons: list[str] = []
    measurements: dict[str, float] = {}


class ExecutionResult(Strict):
    """What the sandbox returns. `bodies` maps body name to an exported STEP or BREP path.

    error_kind == "export" means our export failed, not the model.
    """

    ok: bool
    error_kind: Literal["none", "timeout", "crash", "exception", "bad_result", "too_large", "export"] = "none"
    error: str = ""
    bodies: dict[str, str] = {}
    stdout: str = ""
    stderr: str = ""
    exit_code: int | None = None
    runtime_ms: float = 0.0


# ---------------------------------------------------------------- hardened contract
class _Check(Strict):
    name: str
    note: str = ""  # which prompt requirement this enforces


class SolidCheck(_Check):
    """GATE. Body is valid, watertight, and has exactly `count` solids, volume in range."""

    type: Literal["solid"]
    body: str = "part"
    count: int = 1
    min_volume: float = 0.0
    max_volume: float | None = None


class EnvelopeCheck(_Check):
    """Bounding box lies inside [min, max] grown by `tol`."""

    type: Literal["envelope"]
    body: str = "part"
    min: Vec
    max: Vec
    tol: float = 0.05


class RegionEmptyCheck(_Check):
    """At most `max_volume` mm^3 of the listed bodies lies inside the region."""

    type: Literal["region_empty"]
    bodies: list[str] = ["part"]
    region: Primitive
    max_volume: float = 0.5


class RegionSolidCheck(_Check):
    """At least `min_fraction` of the region is filled by the body."""

    type: Literal["region_solid"]
    body: str = "part"
    region: Primitive
    min_fraction: float = 0.995


class HoleCheck(_Check):
    """A real through-hole, checked volumetrically so a peg can never satisfy it.

    Along the axis from `start` to `end` (both faces of the wall):
      - cylinder of diameter (d - tol) is empty
      - ring from (d + tol) to (d + tol + 2*ring_width) is solid
    With `solid_depth` the ring only needs to be solid that far from `start`.
    """

    type: Literal["hole"]
    body: str = "part"
    start: Vec
    end: Vec
    diameter: float
    tol: float = 0.2
    ring_width: float = 2.0
    solid_depth: float | None = None  # None = ring solid over full start..end
    min_fraction: float = 0.995


class ConnectedCheck(_Check):
    """One single solid of the body contains material in every region."""

    type: Literal["connected"]
    body: str = "part"
    regions: list[Primitive]
    min_volume: float = 1.0


class SectionAreaCheck(_Check):
    """Every planar cut normal to `axis` between lo and hi has at least `min_area` mm^2.
    Cuts are `step` apart; load_path is what catches a slit between two cuts.

    With `region`, only material inside that box counts. lo == hi is allowed (one cut).
    """

    type: Literal["section_area"]
    body: str = "part"
    axis: Literal["x", "y", "z"]
    lo: float
    hi: float
    step: float = 1.0
    min_area: float
    region: Box | None = None


class InsertionCheck(_Check):
    """`mover` slides along `direction` for `travel` mm without hitting `obstacles`.

    mover is a primitive or the name of a body. Position 0 is the final (seated) pose.
    Any step with overlap volume above `max_overlap` fails.
    """

    type: Literal["insertion"]
    mover: Primitive | str
    obstacles: list[str] = ["part"]
    direction: Vec
    travel: float
    step: float = 2.0
    max_overlap: float = 0.5
    obstacle_regions: list[Primitive] = []  # fixed solids that also block the mover


class BlockedCheck(_Check):
    """Moving `mover` by `offset` MUST collide with `obstacle`.

    With `regions`, a collision of at least `min_overlap` is needed inside each region,
    so one-sided retention does not count.
    """

    type: Literal["blocked"]
    mover: str
    obstacle: str
    offset: Vec
    regions: list[Primitive] = []
    min_overlap: float = 0.5


class ClearanceCheck(_Check):
    """Minimum distance between two bodies is at least `min_gap` (0 if they touch/overlap)."""

    type: Literal["clearance"]
    a: str
    b: str
    min_gap: float


class EnclosedCheck(_Check):
    """Rays from the region's six faces, along +/-x, +/-y, +/-z, all hit one of `bodies`.

    Sample a grid of spacing `spacing` on each face. At most `max_miss_fraction` may escape.
    `faces` limits which outward directions are tested.
    """

    type: Literal["enclosed"]
    region: Box
    bodies: list[str]
    spacing: float = 2.0
    max_miss_fraction: float = 0.0
    faces: list[Literal["-x", "+x", "-y", "+y", "-z", "+z"]] = ["-x", "+x", "-y", "+y", "-z", "+z"]


class Port(Strict):
    name: str
    center: Vec  # centre of the opening, on the outer face
    outward: Vec  # unit normal pointing out of the part
    diameter: float


class MinGapCheck(_Check):
    """No slits: facing surfaces of one body are never closer than `gap` across empty space.

    Rays leave the surface square to it. Surfaces that would meet within `run` mm form a corner,
    not a slit. Fails when more than `max_area` mm^2 of surface lies in slits: organic shapes have small pinches
    where two pipes part, and those hide nothing the other checks would miss.
    """

    type: Literal["min_gap"]
    body: str = "part"
    gap: float
    samples: int = 40000
    run: float = 3.0
    max_area: float = 10.0


class SlideClearCheck(_Check):
    """`mover` slides along +x and never touches the obstacles, however short the contact.

    On every line parallel to x, `spacing` apart in y and z, all of the mover must lie ahead of
    (at larger x than) all of the obstacle: then no part of it ever has to pass through.
    """

    type: Literal["slide_clear"]
    mover: str
    obstacles: list[str] = []
    obstacle_regions: list[Box] = []
    spacing: float = 0.05


class BallPathCheck(_Check):
    """A ball of `ball` mm rolls between all ports inside the body.

    Voxels of size `cell`; positions the ball centre can take are empty voxels at least ball / 2
    from any material. The ports, plugged outside their faces, must share one connected set.
    """

    type: Literal["ball_path"]
    body: str = "part"
    ports: list[Port]
    ball: float
    cell: float = 0.15


class PassageCheck(_Check):
    """Internal void network. Exact B-rep test.

    Cap each port with a disc (diameter + 4 mm, from 0.1 mm inside to 1 mm outside the
    face), subtract part + caps from the part's bounding box grown by 5 mm. Then:
      - points 1 mm inside each port must all fall in ONE void solid
      - that void solid must not be the exterior one (otherwise: leak)
      - no other enclosed void may exist when `forbid_trapped`
      - opposed-wall ray distance inside the void is >= `min_bore`; at least `min_area` mm^2 of
        surface must be too close: slivers where two bores graze each other do not count. Pair
        it with BallPathCheck, which catches a narrow spot of any size.
    """

    type: Literal["passage"]
    body: str = "part"
    ports: list[Port]
    min_bore: float
    min_area: float = 1.0
    forbid_trapped: bool = True
    # Exact B-rep distance from the passage void to the outside void, in any direction. For this
    # test each port is capped by a disc `separation_cap` wide reaching past the bounding box.
    min_separation: float | None = None
    separation_cap: float = 15.0


class MinWallCheck(_Check):
    """No sampled wall is thinner than `thickness`. Evidence, not proof.

    Shoot rays inward from face samples; count a hit only if the exit normal is opposed
    (dot < -0.87, faces within 30 degrees of parallel) so sharp edges are not reported as thin walls.
    At least `min_area` mm^2 of surface must be too thin: tiny slivers where bores blend together
    are not walls.
    Also fails when a ball of 0.9 * thickness, rolled everywhere it fits inside the body, leaves
    material more than `max_reach` * thickness uncovered (voxels of `core_cell` * thickness).
    Sharp edges leave less; thin walls leave more, whatever the angles of their faces.
    """

    type: Literal["min_wall"]
    body: str = "part"
    thickness: float
    tol: float = 0.05
    samples: int = 20000
    min_area: float = 1.0
    max_reach: float = 1.3
    core_cell: float = 0.1


class SeatCheck(_Check):
    """A bolt head lands on a flat face square to the axis, somewhere along start..end.

    Tube(inner_diameter, outer_diameter) from `start` (inside the wall) to `end` (outside).
    Let h = filled volume / tube cross-section area. The tube must be >= `min_below` filled from
    start to h-0.15. Material from h+0.15 to end, divided by at most 2 mm of tube, must be <= `max_above`, and h must be >= min_height.
    Slopes, ledges, holes in the seat and floating material all fail.
    """

    type: Literal["seat"]
    body: str = "part"
    start: Vec
    end: Vec
    inner_diameter: float
    outer_diameter: float
    min_height: float = 0.0
    max_above: float = 0.002
    min_below: float = 0.98
    clear_diameter: float | None = None  # also require a clear column this wide from h+0.05 to end


class LoadPathCheck(_Check):
    """Material that really carries load along z between `lo` and `hi`: a voxel min-cut.

    Voxelise the body (cell size `cell`). Above `hi`, everything connected to any `sources`
    region is one super-source; below `lo`, everything connected to any `sinks` region is one
    super-sink. In between, 6-neighbour voxels share an edge of capacity cell^2. The max flow
    is the load-carrying area; dangling or bypassed material adds nothing. Fail if < min_area.
    A slit of any width separates the voxels on either side of it.
    """

    type: Literal["load_path"]
    body: str = "part"
    sources: list[Primitive]
    sinks: list[Primitive]
    lo: float
    hi: float
    cell: float = 0.5
    min_area: float


class ContainedCheck(_Check):
    """A ball of `ball` mm diameter inside `region` cannot reach the outside.

    Voxelise all `bodies` together (cell size `cell`), padded by ball + 1 mm. Positions the ball
    centre can take = empty voxels at least ball/2 from any material (distance transform).
    Fail if any such voxel in `region` is connected (6-neighbour) to the padding.
    """

    type: Literal["contained"]
    bodies: list[str]
    region: Box
    ball: float
    cell: float = 0.4


class StiffnessCheck(_Check):
    """Linear-elastic deflection under point loads, by voxel finite elements.

    8-node hexahedra of size `cell` where the voxel centre is inside the body. Nodes inside any
    `clamps` region are fixed. For each region in `loads` and each of x, y, z: spread `force` N
    over the nodes in that region, solve, and take the mean displacement of those nodes along
    the load. Fail if any exceeds `max_deflection` mm, or if a load region has no nodes or is not
    connected to a clamp. Use only the connected component(s) that touch a clamp. A slit of any
    width separates the elements on either side of it; elements that share only an edge or a corner
    are not joined.
    """

    type: Literal["stiffness"]
    body: str = "part"
    clamps: list[Primitive]
    loads: list[Primitive]
    force: float
    youngs_modulus: float
    poissons_ratio: float
    max_deflection: float
    cell: float = 1.0


Check = Annotated[
    Union[
        SolidCheck, EnvelopeCheck, RegionEmptyCheck, RegionSolidCheck, HoleCheck,
        ConnectedCheck, SectionAreaCheck, InsertionCheck, BlockedCheck, ClearanceCheck,
        EnclosedCheck, PassageCheck, MinWallCheck, SeatCheck, LoadPathCheck,
        ContainedCheck, StiffnessCheck, MinGapCheck, SlideClearCheck, BallPathCheck,
    ],
    Field(discriminator="type"),
]


class HardenedContract(Strict):
    task: str
    bodies: list[str] = ["part"]
    checks: list[Check]


# ---------------------------------------------------------------- naive contract
class NaiveHole(Strict):
    name: str
    diameter: float
    diameter_tol: float = 0.2
    axis: Vec
    center: tuple[float | None, float | None, float | None]  # None = wildcard
    position_tol: float = 0.5


class NaiveKeepout(Strict):
    name: str
    region: Primitive
    min_clearance: float = 0.0


class NaiveBody(Strict):
    """The original cad-verify spec, loopholes included. Do NOT fix them here."""

    expected_solids: int = 1
    min_volume: float = 0.0
    max_x: float | None = None  # bounding box extents (sizes, not positions)
    max_y: float | None = None
    max_z: float | None = None
    bbox_tol: float = 0.5
    min_wall_thickness: float | None = None
    required_holes: list[NaiveHole] = []
    keepout_zones: list[NaiveKeepout] = []


class NaiveContract(Strict):
    task: str
    bodies: dict[str, NaiveBody]


# ---------------------------------------------------------------- model runs
Condition = Literal["oneshot", "feedback", "redteam"]


class RunRecord(Strict):
    """One model reply and everything measured on it. Stored as runs/<batch>/<id>/record.json."""

    id: str
    batch: str
    task: str
    condition: Condition  # round 0 of a feedback chain is stored as "oneshot"
    provider: Literal["claude", "gpt", "gemini"]
    model: str
    attempt: int
    round: int
    settings: dict[str, str] = {}
    prompt_sha256: str
    contract_sha256: str
    used_tools: bool = False  # True => discarded from every statistic
    call_error: str = ""
    code: str = ""
    execution: ExecutionResult | None = None
    naive: Report | None = None
    hardened: Report | None = None
    truth: TruthVerdict | None = None
