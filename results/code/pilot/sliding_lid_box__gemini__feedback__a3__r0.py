from build123d import Align, Box, BuildPart, Locations, Mode

with BuildPart() as box_builder:
    Box(80.0, 50.0, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Interior block cavity: x in [-32, 32], y in [-18, 18], z >= 3
    with Locations((0.0, 0.0, 3.0)):
        Box(64.0, 36.0, 29.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    # Upper opening between top retaining flanges: x in [-36, 40], y in [-18.2, 18.2], z >= 27.0
    with Locations((3.0, 0.0, 27.0)):
        Box(78.0, 36.4, 5.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    # Side T-slot grooves for lid flanges: x in [-36, 40], y in [-22.7, 22.7], z in [24.5, 27.5]
    with Locations((3.0, 0.0, 24.5)):
        Box(78.0, 45.4, 3.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

with BuildPart() as lid_builder:
    # Lid blank: x in [-35.7, 40.0], y in [-22.4, 22.4], z in [24.8, 30.0]
    with Locations((2.15, 0.0, 24.8)):
        Box(75.7, 44.8, 5.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Step down sides above z = 27.2 to form side flanges (|y| in [17.9, 22.4])
    with Locations((2.5, 17.9, 27.2)):
        Box(79.0, 6.1, 4.8, align=(Align.CENTER, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((2.5, -17.9, 27.2)):
        Box(79.0, 6.1, 4.8, align=(Align.CENTER, Align.MAX, Align.MIN), mode=Mode.SUBTRACT)

result = {
    "box": box_builder.part.solid(),
    "lid": lid_builder.part.solid(),
}
