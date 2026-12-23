from build123d import *


def bore(p, q, r):
    """Flat-ended cylinder of radius r running from p to q."""
    p, q = Vector(*p), Vector(*q)
    d = q - p
    return Plane(origin=p, z_dir=d.normalized()) * Cylinder(
        r, d.length, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )


# Main block: x -30..30, y -20..20, z 0..30
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# All passages are axis-aligned cylinders. Each one ends strictly inside a
# larger one, so there are no tangent or coincident surfaces.
passages = [
    # Port A, going in along +x
    bore((-31, -8, 10), (-13, -8, 10), 4.0),
    # Cross passage from port A to the gallery, along +y
    bore((-17, -8, 10), (-17, 11, 10), 3.5),
    # Main gallery along x, passing under port C
    bore((-21.5, 11, 10), (15, 11, 10), 4.5),
    # Port C, going down into the gallery
    bore((0, 11, 31), (0, 11, 10), 4.0),
    # Vertical chamber linking port B's level to the gallery
    bore((15, 9.5, 4.5), (15, 9.5, 25.5), 6.5),
    # Port B, going in along -x into the vertical chamber
    bore((31, 8, 20), (15, 8, 20), 4.0),
]
for p in passages:
    body = body - p

# M6 bolt: through hole and counterbore with its flat seat at z = 24
body = body - bore((0, -6, -1), (0, -6, 31), 3.3)
body = body - bore((0, -6, 24), (0, -6, 31), 6.0)

result = body.solid()
