# WRONG (slit): 0.12 mm slit along the slide direction, tilted 45 deg, splits the lid plate lengthwise except the last 4 mm at +x.
from build123d import *

def cube(x0,x1,y0,y1,z0,z1):
    return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)

def prism(pts,x0,x1):
    # cross-section in (y,z), extruded along x
    f=make_face(Polyline(*[(x0,y,z) for y,z in pts],close=True))
    return extrude(f,amount=x1-x0,dir=(1,0,0))

box=cube(-38,35,-24.8,24.8,0,24)-cube(-32,32,-18,18,3,40)
lid=cube(-34.8,36,-24,24,24.2,27)
for s in (-1,1):
    yr=lambda a,b: sorted((s*a,s*b))
    box-=cube(-35,45,*yr(19.6,23.2),18,21)
    box-=cube(-35,45,*yr(20.4,22.4),20.9,30)
    lid+=cube(-34.8,36,*yr(19.8,23.0),18.2,20.6)
    lid+=cube(-34.8,36,*yr(20.6,22.2),20.5,24.3)
    for x in (-15,0,15):                                  # dog-leg vents, 2.0 wide
        box-=cube(x-1,x+1,*yr(18,22),6,8)
        box-=cube(x-1,x+1,*yr(20,22),6,14)
        box-=cube(x-1,x+1,*yr(20,25),12,14)
cut=Pos(-2,-6,25.6)*Rot(45,0,0)*Box(68,0.12,10)
cut&=cube(-36,32,-30,30,23,30)
lid -= cut
result = {"box": box, "lid": lid}
