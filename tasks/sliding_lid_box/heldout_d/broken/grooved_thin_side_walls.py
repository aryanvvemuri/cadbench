# WRONG (wall thickness): four 1.5 mm wide grooves in each side wall leave only 0.9 mm (harm below 1.35).
from build123d import *

def cube(x0,x1,y0,y1,z0,z1):
    return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)

def prism(pts,x0,x1):
    # cross-section in (y,z), extruded along x
    f=make_face(Polyline(*[(x0,y,z) for y,z in pts],close=True))
    return extrude(f,amount=x1-x0,dir=(1,0,0))

box=cube(-35,34,-20,20,0,22)-cube(-33,32,-18,18,3,40)
for s in (-1,1):
    box+=cube(-35,34,*sorted((s*20,s*23)),19.5,22)      # outward flange
box+=cube(-35,-33,-20,20,22,24.5)                        # end stop
lid=cube(-32.8,36,-24.8,24.8,22.2,24.5)
for s in (-1,1):
    lid+=cube(-32.8,36,*sorted((s*23.2,s*24.8)),17,22.3)  # skirt
    lid+=cube(-32.8,36,*sorted((s*20.3,s*24.8)),17,19.3)  # hook under flange
for z in (4.5,8,11.5,15):
    for s in (-1,1):
        box-=cube(-30,30,*sorted((s*18.9,s*22)),z,z+1.5)

result = {"box": box, "lid": lid}
