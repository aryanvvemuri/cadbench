# RIGHT: dovetail box with fins, grooves, a ring groove and pockets; every gap is 1.25 mm or more, so there is no slit.
from build123d import *

def cube(x0,x1,y0,y1,z0,z1):
    return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)

def prism(pts,x0,x1):
    # cross-section in (y,z), extruded along x
    f=make_face(Polyline(*[(x0,y,z) for y,z in pts],close=True))
    return extrude(f,amount=x1-x0,dir=(1,0,0))

zl=20.0   # ledge the lid slides on
box=cube(-40,35,-24.8,24.8,0,28.0)
box-=cube(-32,32,-18,18,3,40)
groove=[(-21.7,zl),(21.7,zl),(21.7,zl+1.8),(19.2,zl+5),(19.2,40),(-19.2,40),(-19.2,zl+5),(-21.7,zl+1.8)]
box-=prism(groove,-34,45)
lid=prism([(-21.5,zl+.2),(21.5,zl+.2),(21.5,zl+1.8),(19,zl+5),(-19,zl+5),(-21.5,zl+1.8)],-33.8,35)

for k in range(-10,11):                                   # upright grooves outside the side walls
    for s in (-1,1):
        box-=cube(k*3-0.65,k*3+0.65,*sorted((s*21.8,s*26)),3,17.5)
for x in (-9,-3,3,9):                                     # grooves under the floor
    box-=cube(x-0.65,x+0.65,-20,20,-1,1.2)
for k in range(-6,7):                                     # comb of deep pockets in the thick -x wall
    box-=cube(-38.3,-35.7,k*2.9-0.65,k*2.9+0.65,3,40)
ring=Pos(35,0,10)*Rot(0,90,0)*(Cylinder(7.3,2.6)-Cylinder(6,2.6))
box-=ring                                                 # round groove, 1.3 wide and 1.3 deep, on the +x face
for k in range(-6,7):                                     # cooling fins on the lid
    lid+=cube(-30,32,k*2.9-0.8,k*2.9+0.8,24.9,27.8)
for x in range(-28,30,4):                                 # pockets under the lid
    lid-=cube(x-0.65,x+0.65,-15,15,19,22.7)

result = {"box": box, "lid": lid}
