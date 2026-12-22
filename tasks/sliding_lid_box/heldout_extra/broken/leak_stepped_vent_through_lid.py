# BROKEN req 11: a 4.5 mm vent climbs into a thick lid, runs 12 mm sideways and climbs out of the top; no straight ray sees out but a 4.5 mm ball escapes.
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
body = box(-36, 36, -25, 25, 0, 26)
body -= box(-32, 32, -18, 18, 3, 27)                  # block cavity
body -= box(-32, 37, -18, 18, 23.2, 27)          # opening between the lips
body -= box(-34, 37, -21.2, 21.2, 20.8, 23.2)      # lid groove, open at +x
lid = box(-33.8, 36, -21, 21, 21, 23)
lid += box(-31.8, 36, -17.8, 17.8, 22.5, 30)
lid -= tube([(-8, 0, 19), (-8, 0, 25.75), (4, 0, 25.75), (4, 0, 32)], 2.25)
result = {"box": body, "lid": lid}
