# WRONG (slit): a 0.3 mm slit at 45 deg cuts the whole lid (plate, skirts, lips) except a 2 mm strip of plate.
from build123d import *

def cube(x0,x1,y0,y1,z0,z1):
    return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)

def prism(pts,x0,x1):
    # cross-section in (y,z), extruded along x
    f=make_face(Polyline(*[(x0,y,z) for y,z in pts],close=True))
    return extrude(f,amount=x1-x0,dir=(1,0,0))

box=cube(-34,34,-20,20,0,22)
box=fillet(box.edges().filter_by(Axis.Z),1.5)
box-=cube(-32,32,-18,18,3,40)
for s in (-1,1):
    for x0,x1 in ((-30,-19),(19,30)):
        box+=cube(x0,x1,*sorted((s*19.9,s*23)),14,17)    # four lugs
lid=cube(-35,36.5,-24.8,24.8,22.2,24.4)
for s in (-1,1):
    lid+=cube(-35,36.5,*sorted((s*23.2,s*24.8)),11.8,22.3)
    lid+=cube(-35,34.3,*sorted((s*20.25,s*24.8)),11.8,13.8)
lid+=cube(34.2,36.5,-24.8,24.8,12,24.4)                  # front flap: -x stop
cut=Pos(0,0,23.3)*Rot(0,45,0)*Box(0.3,80,60)
cut-=cube(-40,40,8,10,0,40)
lid-=cut

result = {"box": box, "lid": lid}
