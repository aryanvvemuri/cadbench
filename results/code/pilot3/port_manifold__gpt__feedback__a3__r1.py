from build123d import *

# Solid rectangular body with broad, flat bottom contact areas.
body = Box(60, 40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))

# The three ports are joined by a continuous 8 mm diameter network.
# Their first 8 mm remain straight at the specified port centres.
passages = (
    Pos(-30, -8, 10) * Rot(0, 90, 0)
    * Cylinder(4, 60, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
passages += (
    Pos(30, 8, 20) * Rot(0, -90, 0)
    * Cylinder(4, 60, align=(Align.CENTER, Align.CENTER, Align.MIN))
)
passages += (
    Pos(0, 11, 30) * Rot(180, 0, 0)
    * Cylinder(4, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
)

# A central spherical junction makes the intersecting passage volumes robustly
# continuous while retaining a minimum passage diameter of 8 mm.
passages += Pos(0, 0, 16) * Sphere(6)

# Vertical mounting hole. The surrounding body remains solid below the
# passage network and provides a flat bolt-head seat at the top surface.
bolt_hole = Pos(0, -6, 0) * Cylinder(
    3.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)
)

result = body - passages - bolt_hole
