# BROKEN: Req 8: only 0.8 mm of wall behind the lid groove at the -x end (limit 1.5 mm, 47% thin).
from build123d import *
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * Box(x1-x0, y1-y0, z1-z0)
body = box(-34.8, 36, -25, 25, 0, 26)
body -= box(-32, 32, -18, 18, 3, 27)                  # block cavity
body -= box(-32, 37, -18, 18, 23.2, 27)          # opening between the lips
body -= box(-34, 37, -21.2, 21.2, 20.8, 23.2)      # lid groove, open at +x
lid = box(-33.8, 36, -21, 21, 21, 23)
result = {"box": body, "lid": lid}
