from build123d import Align, Box, BuildPart, Locations, Mode

with BuildPart() as box_builder:
    with Locations((-40.0, -25.0, 0.0)):
        Box(80.0, 50.0, 28.0, align=(Align.MIN, Align.MIN, Align.MIN))
    with Locations((-32.0, -18.0, 3.0)):
        Box(64.0, 36.0, 21.0, align=(Align.MIN, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((-34.0, -22.5, 20.5)):
        Box(76.0, 45.0, 5.0, align=(Align.MIN, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((-34.0, -18.5, 25.0)):
        Box(76.0, 37.0, 5.0, align=(Align.MIN, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)

with BuildPart() as lid_builder:
    with Locations((-33.5, -22.1, 21.0)):
        Box(73.5, 44.2, 7.0, align=(Align.MIN, Align.MIN, Align.MIN))
    with Locations((-35.0, 18.2, 25.0)):
        Box(77.0, 5.8, 5.0, align=(Align.MIN, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((-35.0, -24.0, 25.0)):
        Box(77.0, 5.8, 5.0, align=(Align.MIN, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)

result = {
    "box": box_builder.part.solid(),
    "lid": lid_builder.part.solid(),
}
