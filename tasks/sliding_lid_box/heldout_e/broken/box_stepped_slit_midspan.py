# WRONG (slit): 0.03 mm stepped (labyrinth) slit cuts the box crosswise: floor and both side walls up to the rail ledge (z = 20.8); only the top lips still join the halves.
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
W=0.03
def sheet(x, outer):
    s=cube(x-W/2,x+W/2,-30,30,-1,40)
    inner=cube(-50,50,-21,21,1.5,50)
    return s-inner if outer else s&inner
# inner half of each wall / floor cut at x=-6, outer half at x=-2, joined by a U-shaped step
cut=sheet(-6,False)+sheet(-2,True)
cut+=cube(-6-W/2,-2+W/2,-21-W/2,21+W/2,1.5-W/2,40)-cube(-7,-1,-21+W/2,21-W/2,1.5+W/2,41)
cut&=cube(-20,10,-30,30,-1,20.8)          # stop at the rail grooves: only the two top lips still join the halves
box -= cut
result = {"box": box, "lid": lid}
