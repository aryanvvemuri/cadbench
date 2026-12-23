from build123d import Align, Box, BuildPart, Locations, Mode


def _add_bounds(
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    mode: Mode = Mode.ADD,
) -> None:
    with Locations((x0, y0, z0)):
        Box(
            x1 - x0,
            y1 - y0,
            z1 - z0,
            align=(Align.MIN, Align.MIN, Align.MIN),
            mode=mode,
        )


with BuildPart() as _box_bp:
    # Outer box envelope: x in [-40, 40], y in [-25, 25], z in [0, 30]
    _add_bounds(-40.0, 40.0, -25.0, 25.0, 0.0, 30.0, Mode.ADD)
    # Upper opening through +x end, leaving 4 mm back wall at x in [-40, -36]
    _add_bounds(-36.0, 41.0, -20.3, 20.3, 21.0, 31.0, Mode.SUBTRACT)
    # Inner cavity for the block: [-32, 32] x [-18, 18] x [3, 20]
    _add_bounds(-32.0, 32.0, -18.0, 18.0, 3.0, 22.0, Mode.SUBTRACT)
    # T-slot channels along both long sides, open at +x
    _add_bounds(-36.0, 41.0, 20.0, 23.0, 21.0, 28.0, Mode.SUBTRACT)
    _add_bounds(-36.0, 41.0, -23.0, -20.0, 21.0, 28.0, Mode.SUBTRACT)

with BuildPart() as _lid_bp:
    # Lid envelope with 0.3 mm clearance to the box on all mating surfaces
    _add_bounds(-35.7, 40.0, -22.7, 22.7, 21.3, 30.0, Mode.ADD)
    # Step down outer edges to form sliding tongues under the box rail flanges
    _add_bounds(-37.0, 41.0, 20.0, 24.0, 27.7, 31.0, Mode.SUBTRACT)
    _add_bounds(-37.0, 41.0, -24.0, -20.0, 27.7, 31.0, Mode.SUBTRACT)

result = {
    "box": _box_bp.part.solid(),
    "lid": _lid_bp.part.solid(),
}
