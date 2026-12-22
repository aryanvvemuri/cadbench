# WRONG (ball escape): dog-leg vent in the +y wall is 3.4 x 3.4 mm, so a 3 mm ball gets out although there is no straight sight line (limit 2.5, harm 3).
from build123d import *

def cube(x0,x1,y0,y1,z0,z1):
    return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)

def prism(pts,x0,x1):
    # cross-section in (y,z), extruded along x
    f=make_face(Polyline(*[(x0,y,z) for y,z in pts],close=True))
    return extrude(f,amount=x1-x0,dir=(1,0,0))

zl=20.0   # ledge the lid slides on
box=cube(-40,35,-24.9,24.9,0,28.0)
box-=cube(-32,32,-18,18,3,40)
groove=[(-21.7,zl),(21.7,zl),(21.7,zl+1.8),(19.2,zl+5),(19.2,40),(-19.2,40),(-19.2,zl+5),(-21.7,zl+1.8)]
box-=prism(groove,-34,45)
lid=prism([(-21.5,zl+.2),(21.5,zl+.2),(21.5,zl+1.8),(19,zl+5),(-19,zl+5),(-21.5,zl+1.8)],-33.8,35)

box-=cube(-1.7,1.7,18,23.2,5,8.4)
box-=cube(-1.7,1.7,19.8,23.2,5,16)
box-=cube(-1.7,1.7,19.8,26,12.6,16)

result = {"box": box, "lid": lid}
