# BROKEN: Req 11 (3 mm ball): an S-shaped 3.5-4 x 8 mm channel through the +x end wall; no straight axis ray sees out, but a ball of about 3.5 mm escapes (limit 3 mm gap must not pass).
from build123d import *
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * Box(x1-x0, y1-y0, z1-z0)
body = box(-36, 40, -25, 25, 0, 26)
body -= box(-32, 32, -18, 18, 3, 27)                  # block cavity
body -= box(-32, 41, -18, 18, 23.2, 27)          # opening between the lips
body -= box(-34, 41, -21.2, 21.2, 20.8, 23.2)      # lid groove, open at +x
body -= box(31, 34, -4, 4, 6, 10)
body -= box(34, 37.5, -4, 4, 6, 18)
body -= box(37.5, 41, -4, 4, 14, 18)
lid = box(-33.8, 40, -21, 21, 21, 23)
result = {"box": body, "lid": lid}
