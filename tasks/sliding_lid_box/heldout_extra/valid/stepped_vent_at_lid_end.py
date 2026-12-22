# CORRECT: vent over a baffle and up past the lid's end edge, 2.4 mm high and 2.5 mm wide; widest escaping ball about 2.5 mm (< 3).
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
body -= box(32, 34, -18, 18, 18.6, 21)        # inner baffle: 2.4 mm under the lid
body -= box(34, 37, -18, 18, 14, 21)          # trench; 2.5 mm shows past the lid
result = {"box": body, "lid": lid}
