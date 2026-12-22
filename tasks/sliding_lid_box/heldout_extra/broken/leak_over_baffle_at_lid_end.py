# BROKEN req 11: the lid stops at x=34.5 and the +x wall is an inner baffle (top z=16.5) plus an outer wall; a ball of about 4 mm goes over the baffle and up past the lid's end edge.
from build123d import *
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * Box(x1-x0, y1-y0, z1-z0)
def tube(pts, r):
    """round passage along a polyline, ball joints at the turns"""
    out = None
    for p, q in zip(pts, pts[1:]):
        p, q = Vector(*p), Vector(*q)
        s = Solid.make_cylinder(r, (q-p).length, Plane(origin=p, z_dir=(q-p).normalized()))
        out = s if out is None else out + s
    for p in pts[1:-1]:
        out += Pos(*p) * Sphere(r)
    return out
body = box(-36, 40, -25, 25, 0, 26)
body -= box(-32, 32, -18, 18, 3, 27)                  # block cavity
body -= box(-32, 41, -18, 18, 23.2, 27)          # opening between the lips
body -= box(-34, 41, -21.2, 21.2, 20.8, 23.2)      # lid groove, open at +x
lid = box(-33.8, 34.5, -21, 21, 21, 23)
body -= box(32, 34, -18, 18, 16.5, 21)        # inner baffle lowered
body -= box(34, 38.5, -18, 18, 10, 21)        # trench behind it
result = {"box": body, "lid": lid}
