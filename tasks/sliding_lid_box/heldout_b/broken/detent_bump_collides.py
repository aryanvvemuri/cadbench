# BREAKS req 5 (lid slides out without touching the box): a small "detent" on the +y guide wall sits in a
# notch of the lid when closed, but sticks 0.6 mm into the path of the lid edge for the rest of the travel.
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
body += box3(-21.6, -19.8, 20.4, 21.5, 21, 22.6)
lid -= box3(-21.9, -19.5, 20.1, 22, 19, 26)

result = {"box": body.solids()[0] if len(body.solids()) == 1 else body,
          "lid": lid.solids()[0] if len(lid.solids()) == 1 else lid}
