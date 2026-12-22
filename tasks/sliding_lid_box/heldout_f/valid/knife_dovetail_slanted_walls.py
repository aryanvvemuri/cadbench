# RIGHT: sharp (62 deg) dovetail lid and lips, slanted outer walls, 45 deg bevelled lid end.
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

box=prism([(-24.8,0),(24.8,0),(23.8,26.5),(-23.8,26.5)],-40,35)
box&=xzprism([(-40,0),(35,0),(35,26.5),(-37,26.5)],-30,30)
box-=cube(-32,32,-18,18,3,40)
k=2.5/4.8                                              # flank slope
at=lambda z: 21.7-(z-20.2)*k
box-=prism([(-at(20),20),(at(20),20),(at(26.5),26.5),(at(26.5),30),(-at(26.5),30),(-at(26.5),26.5)],-34,45)
lid=prism([(-21.5,20.2),(21.5,20.2),(19,25),(-19,25)],-33.8,35)
lid&=xzprism([(-40,20.2),(35,20.2),(30.2,25),(-40,25)],-30,30)

result = {"box": box, "lid": lid}
