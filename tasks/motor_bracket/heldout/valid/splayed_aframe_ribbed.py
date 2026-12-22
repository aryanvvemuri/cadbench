from build123d import *

def cyl(p, d, r, L):
    return Solid.make_cylinder(r, L, Plane(origin=p, z_dir=d))

def xz_prism(pts, y0, y1):
    f = Face(Wire.make_polygon([(x, y0, z) for x, z in pts], close=True))
    return Solid.extrude(f, Vector(0, y1 - y0, 0))

T = 4.2   # leg / head thickness, foot thickness

body = None
for s in (-1, 1):
    # sloping leg: seen from the front it runs from the foot up to the motor screw
    leg = xz_prism([(s * 17, 0), (s * 32, 0), (s * 23, 35), (s * 8, 35), (s * 8, 30)], 0, T)
    boss = cyl((s * 15, 0, 35), (0, 1, 0), 8.6, T)
    # foot pad running back from the leg, round ended, with the M5 hole
    pad = Solid.make_box(19, 25, T, Plane((14 if s > 0 else -33, 0, 0)))
    pad += cyl((s * 23.5, 25, 0), (0, 0, 1), 9.5, T)
    # stiffening rib on the inner edge of the leg, sloping with it
    slab = xz_prism([(s * 17, 0), (s * 20.3, 0), (s * 11.3, 30), (s * 8, 30)], 0, 40)
    with BuildSketch(Plane.YZ) as sk:
        with BuildLine():
            Line((0, 0), (31, 0))
            Line((31, 0), (31, T))
            ThreePointArc((31, T), (13, 12), (T, 30))
            Line((T, 30), (0, 30))
            Line((0, 30), (0, 0))
        make_face()
    side = extrude(sk.sketch, amount=40, both=True, dir=(1, 0, 0))
    rib = slab & side
    part = leg + boss + pad + rib
    body = part if body is None else body + part

# tie bar under the shaft and arch over it
body += xz_prism([(-13, 21.5), (13, 21.5), (11, 26.5), (-11, 26.5)], 0, T)
arch = cyl((0, 0, 35), (0, 1, 0), 17.5, T) - cyl((0, -1, 35), (0, 1, 0), 10.5, T + 2)
arch &= Solid.make_box(40, T, 25, Plane((-20, 0, 35)))
body += arch

# clear the shaft and drill
body -= cyl((0, -1, 35), (0, 1, 0), 7.5, 40)
for x in (-15, 15):
    body -= cyl((x, -1, 35), (0, 1, 0), 2.18, 12)
for x in (-25, 25):
    body -= cyl((x, 25, -1), (0, 0, 1), 2.82, 12)

result = body.solids()[0] if len(body.solids()) == 1 else body
