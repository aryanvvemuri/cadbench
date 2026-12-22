"""Shield-shaped face plate with a lofted spine behind it and round bolt pads."""
from build123d import *

# face plate: outline drawn in XZ, extruded towards +y
P = 5.6
pl = Plane.XZ  # normal is -y
with BuildSketch(pl) as ps:
    with BuildLine():
        l1 = Line((-13, 1.0), (13, 1.0))
        l2 = ThreePointArc((13, 1.0), (15.5, 20), (21.5, 33))
        l3 = ThreePointArc((21.5, 33), (17, 42.5), (9, 45))
        l4 = ThreePointArc((9, 45), (0, 47), (-9, 45))
        l5 = ThreePointArc((-9, 45), (-17, 42.5), (-21.5, 33))
        l6 = ThreePointArc((-21.5, 33), (-15.5, 20), (-13, 1.0))
    make_face()
plate = extrude(ps.sketch, amount=-P)

# foot: two round pads joined to a central tongue by tangent-hull outlines
with BuildSketch() as fs:
    for sx in (-1, 1):
        with BuildSketch(mode=Mode.PRIVATE) as arm:
            with Locations((sx * 25, 25)):
                Circle(8.4)
            with Locations((sx * 6, 7)):
                Circle(6.5)
            make_hull()
        add(arm.sketch)
    with Locations((0, 17)):
        RectangleRounded(20, 32, 5)
foot = extrude(fs.sketch, amount=6.2)

# spine: loft from a long footprint on the foot to a short one high on the plate
s0 = Pos(0, 17, 5.0) * RectangleRounded(12, 25, 4)
s1 = Pos(0, 10.5, 16) * RectangleRounded(9, 14, 3.5)
s2 = Pos(0, 6.5, 26.5) * RectangleRounded(7, 5, 2.2)
spine = loft([s0.face(), s1.face(), s2.face()])

body = plate + foot + spine
body = body.clean()


def cyl_y(x, z, r, y0, y1):
    return Solid.make_cylinder(r, y1 - y0, Plane(origin=(x, y0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))


body -= cyl_y(0, 35, 8.0, -1, 46)
for sx in (-1, 1):
    body -= cyl_y(sx * 15, 35, 2.3, -1, 20)
    body -= Pos(sx * 25, 25, 3) * Cylinder(2.8, 14)
    body -= Solid.make_cone(2.8, 3.3, 0.5, Plane(origin=(sx * 25, 25, 5.7)))

result = body.solids()[0]
