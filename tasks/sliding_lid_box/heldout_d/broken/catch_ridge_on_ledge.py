# WRONG (lid slide): a 1.6 mm long ridge on one ledge past the closed lid's front end stands 0.2 mm into the lid's path, so the lid jams.
from build123d import *

def cube(x0,x1,y0,y1,z0,z1):
    return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)

def prism(pts,x0,x1):
    # cross-section in (y,z), extruded along x
    f=make_face(Polyline(*[(x0,y,z) for y,z in pts],close=True))
    return extrude(f,amount=x1-x0,dir=(1,0,0))

zl=20.0   # ledge the lid slides on
box=cube(-40,39,-24,24,0,28.0)
box-=cube(-32,32,-18,18,3,40)
groove=[(-21.7,zl),(21.7,zl),(21.7,zl+1.8),(19.2,zl+5),(19.2,40),(-19.2,40),(-19.2,zl+5),(-21.7,zl+1.8)]
box-=prism(groove,-34,45)
lid=prism([(-21.5,zl+.2),(21.5,zl+.2),(21.5,zl+1.8),(19,zl+5),(-19,zl+5),(-21.5,zl+1.8)],-33.8,35)
box+=cube(36.5,38.1,18.3,20.5,19.9,20.4)

result = {"box": box, "lid": lid}
