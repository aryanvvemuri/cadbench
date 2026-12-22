# RIGHT: pointed V-edged lid in V grooves, undercut top rib, slanted outer walls on the box.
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

box=prism([(-24.8,0),(24.8,0),(23.6,27),(-23.6,27)],-40,36)
box&=xzprism([(-40,0),(36,0),(35,27),(-39,27)],-30,30)
box-=cube(-32,32,-18,18,3,40)
box-=prism([(-20.2,20.8),(20.2,20.8),(20.2,21),(21.7,23),(20.2,25),(20.2,30),(-20.2,30),(-20.2,25),(-21.7,23),(-20.2,21)],-34,45)
lid=prism([(-20,21),(20,21),(21.5,23),(20,25),(-20,25),(-21.5,23)],-33.8,35)
for y in (-8,8):
    lid+=prism([(y-1.6,24.9),(y+1.6,24.9),(y+2.7,27.2),(y-2.7,27.2)],-28,28)

result = {"box": box, "lid": lid}
