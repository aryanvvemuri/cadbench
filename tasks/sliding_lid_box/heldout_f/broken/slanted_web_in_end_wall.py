# WRONG (wall): two hollows under the box in the -x end wall leave a 0.9 mm web slanted 11 deg in plan, about 6.7 x 19 mm.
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

box=cube(-40,36,-24,24,0,26)-cube(-32,32,-18,18,3,40)
box-=cube(-34,45,-20.2,20.2,20.8,40)
lid=cube(-33.8,35,-20,20,21,24)
for s in (-1,1):
    box-=Pos((-34+45)/2,s*20,22.5)*Cylinder(1.7,45-(-34),rotation=(0,90,0))
    lid+=Pos(0.6,s*20,22.5)*Cylinder(1.5,68.8,rotation=(0,90,0))
for y in (-8,8):
    lid+=cube(-28,28,y-1,y+1,23.9,25)                     # grip ribs
def xL(y): return -36+y*4.6/24-0.458
def plan(pts):
    f=make_face(Polyline(*[(x,y,-1) for x,y in pts],close=True))
    return extrude(f,amount=20,dir=(0,0,1))             # hollows stop at z = 19
box-=plan([(-38.3,-3.35),(xL(-3.35),-3.35),(xL(12),12),(-38.3,12)])
box-=plan([(xL(-12)+0.916,-12),(-33.7,-12),(-33.7,3.35),(xL(3.35)+0.916,3.35)])

result = {"box": box, "lid": lid}
