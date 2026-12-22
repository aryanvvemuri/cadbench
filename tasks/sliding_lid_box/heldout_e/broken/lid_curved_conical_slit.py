# WRONG (slit): 0.5 mm curved slit (45 deg conical surface, arc in plan) across the lid, except a 2 mm bridge at y = 13..15.
from build123d import *

def cube(x0,x1,y0,y1,z0,z1):
    return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)

def prism(pts,x0,x1):
    # cross-section in (y,z), extruded along x
    f=make_face(Polyline(*[(x0,y,z) for y,z in pts],close=True))
    return extrude(f,amount=x1-x0,dir=(1,0,0))

box=cube(-40,36,-24,24,0,26)-cube(-32,32,-18,18,3,40)
box-=cube(-34,45,-20.2,20.2,20.8,40)
lid=cube(-33.8,35,-20,20,21,24)
for s in (-1,1):
    box-=Pos((-34+45)/2,s*20,22.5)*Cylinder(1.7,45-(-34),rotation=(0,90,0))
    lid+=Pos(0.6,s*20,22.5)*Cylinder(1.5,68.8,rotation=(0,90,0))
for y in (-8,8):
    lid+=cube(-28,28,y-1,y+1,23.9,25)                     # grip ribs
def cone(r):
    # apex-up cone, 45 deg, radius r at z = 22.5, axis through x = 40, y = 0
    return Pos(40,0,22.5)*Cone(r+8, r-8, 16)
dr=0.5*2**0.5/2
cut=cone(45+dr)-cone(45-dr)
cut&=cube(-33.8,20,-30,30,14,31)
cut-=cube(-40,30,13,15,0,40)
lid -= cut
result = {"box": box, "lid": lid}
