from build123d import Align, Box, Cylinder, Plane, Pos, Sphere, Vector


def make_tube(p1, p2, radius):
    v1 = Vector(*p1)
    v2 = Vector(*p2)
    direction = v2 - v1
    return Plane(origin=v1, z_dir=direction).location * Cylinder(
        radius=radius,
        height=direction.length,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )


# Main body: x in [-30, 30], y in [-20, 20], z in [0, 30]
result = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

port_r = 4.0  # 8.0 mm diameter ports and internal passages
bolt_r = 3.3  # 6.6 mm diameter M6 through-hole

# Port waypoints (straight for >= 10 mm from each port face)
a_out, a_elbow = (-31.0, -8.0, 10.0), (-20.0, -8.0, 10.0)
b_out, b_elbow = (31.0, 8.0, 20.0), (20.0, 8.0, 20.0)
c_out, junction = (0.0, 11.0, 31.0), (0.0, 11.0, 15.0)

# Cut three straight port bores, two connecting passages, and spherical bends/junction
for p1, p2 in (
    (a_out, a_elbow),
    (b_out, b_elbow),
    (c_out, junction),
    (a_elbow, junction),
    (b_elbow, junction),
):
    result -= make_tube(p1, p2, port_r)

for pt in (a_elbow, b_elbow, junction):
    result -= Pos(*pt) * Sphere(port_r)

# Cut M6 mounting bolt through-hole at (x=0, y=-6)
result -= make_tube((0.0, -6.0, -1.0), (0.0, -6.0, 31.0), bolt_r)
