# BROKEN req 11: a 4 mm round hole goes into the +y wall, runs 10 mm along x inside it and comes out; a ball of about 4 mm escapes (3 mm must not).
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
body -= tube([(-5, 17, 9), (-5, 21.5, 9), (5, 21.5, 9), (5, 26, 9)], 2)
result = {"box": body, "lid": lid}
