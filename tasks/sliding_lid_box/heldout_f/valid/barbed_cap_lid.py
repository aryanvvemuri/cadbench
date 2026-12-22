# RIGHT: cap lid with 45 deg knife lips under four 50 deg barb lugs; box -x end wall slanted.
from build123d import *

def cube(x0,x1,y0,y1,z0,z1):
    return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)

def prism(pts,x0,x1):
    # cross-section in (y,z), extruded along x
    f=make_face(Polyline(*[(x0,y,z) for y,z in pts],close=True))
    return extrude(f,amount=x1-x0,dir=(1,0,0))

def xzprism(pts,y0,y1):
    # cross-section in (x,z), extruded along y
    f=make_face(Polyline(*[(x,y0,z) for x,z in pts],close=True))
    return extrude(f,amount=y1-y0,dir=(0,1,0))

box=xzprism([(-37,0),(34,0),(34,22),(-34,22)],-20,20)
box-=cube(-32,32,-18,18,3,40)
for s in (-1,1):
    for x0,x1 in ((-30,-19),(19,30)):
        box+=prism([(s*19.9,14),(s*22.9,14),(s*19.9,17.6)],x0,x1)
lid=cube(-35,36.5,-24.9,24.9,22.2,24.4)
for s in (-1,1):
    lid+=cube(-35,36.5,*sorted((s*23.1,s*24.9)),10.8,22.3)
    lid+=prism([(s*20.25,13.8),(s*23.2,13.8),(s*23.2,10.8)],-35,34.3)
lid+=cube(34.2,36.5,-24.9,24.9,12,24.4)

result = {"box": box, "lid": lid}
