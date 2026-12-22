# BREAKS req 12 (>= 20 mm^2 on z = 0 in each corner area |x|>20, |y|>10): the underside of the (+x, +y)
# corner is relieved 0.8 mm except a 3 x 3 mm pad = 9 mm^2 (55% under).
from build123d import *

def box3(x0, x1, y0, y1, z0, z1):
    return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * Box(x1-x0, y1-y0, z1-z0)

LZ = 20.3          # lid underside
TOP = LZ + 2.8   # lid top
CEIL = TOP + 0.3 # underside of the retaining lips
HI = 26          # top of the lips

def make():
    body = box3(-39, 36, -25, 25, 0, 20) - box3(-32, 32, -18, 18, 3, 40)
    for s in (-1, 1):
        a, b = sorted((21.3*s, 25*s))
        body += box3(-39, 36, a, b, 19, HI)
        a, b = sorted((19*s, 25*s))
        body += box3(-39, 36, a, b, CEIL, HI)
        if LZ > 20.3:  # raised ledges under the lid edges
            a, b = sorted((18.5*s, 22*s))
            body += box3(-35.3, 36, a, b, 19, LZ - 0.3)
    body += box3(-39, -35.3, -25, 25, 19, HI)
    lid = box3(-35, 36, -21, 21, LZ, TOP)
    return body, lid

body, lid = make()
body -= box3(19, 40, 9, 30, -1, 0.8) - box3(28, 31, 17, 20, -2, 2)

result = {"box": body.solids()[0] if len(body.solids()) == 1 else body,
          "lid": lid.solids()[0] if len(lid.solids()) == 1 else lid}
