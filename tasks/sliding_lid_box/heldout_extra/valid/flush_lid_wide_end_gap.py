# CORRECT: 2.3 mm open slot between the +x wall top (z=20) and the lid underside (z=22.3); lid top is coplanar with the box top (z=27) and lid end coplanar with the +x face (x=36).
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
body = box(-36, 36, -25, 25, 0, 27)
body -= box(-32, 32, -18, 18, 3, 28)                  # block cavity
body -= box(-32, 37, -18, 18, 24.8, 28)          # opening between the lips
body -= box(-34, 37, -21.2, 21.2, 22.2, 24.8)      # lid groove, open at +x
lid = box(-33.8, 36, -21, 21, 22.3, 24.6)
body -= box(32, 37, -18, 18, 20, 23)          # +x wall top at block height
lid += box(-31.8, 36, -17.8, 17.8, 24, 27)    # raised panel, flush with the rim
result = {"box": body, "lid": lid}
