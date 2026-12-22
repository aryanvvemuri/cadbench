"""Writes naive.yaml and hardened.yaml for each task. Run: uv run python tasks/make_contracts.py"""
from pathlib import Path

import yaml
def dump(p,d):
    open(p,'w').write(yaml.safe_dump(d,sort_keys=False,default_flow_style=None,width=110))
cyl=lambda a,b,d:dict(kind='cylinder',start=list(a),end=list(b),diameter=d)
tube=lambda a,b,i,o:dict(kind='tube',start=list(a),end=list(b),inner_diameter=i,outer_diameter=o)
box=lambda a,b:dict(kind='box',min=list(a),max=list(b))
CORNERS=lambda x,y,X,Y:[(f'{i}{j}',*((x,X) if i=='+x' else (-X,-x)),*((y,Y) if j=='+y' else (-Y,-y))) for i in('-x','+x') for j in('-y','+y')]
# Keep-out spaces are shrunk by D on every side and must then be truly empty (up to kernel noise):
# this limits how deep material reaches in, where a volume limit would let a thin catch through.
D=0.03; EMPTY=0.002
def keep(region):
    if region['kind']=='box': return box([v+D for v in region['min']],[v-D for v in region['max']])
    a,b=region['start'],region['end']; L=sum((q-p)**2 for p,q in zip(a,b))**.5
    u=[(q-p)/L*D for p,q in zip(a,b)]
    return cyl([round(p+d,6) for p,d in zip(a,u)],[round(q-d,6) for q,d in zip(b,u)],round(region['diameter']-2*D,6))
void=lambda name,note,region,**k: dict(type='region_empty',name=name,note=note,region=keep(region),max_volume=EMPTY,**k)
slits=lambda note,body=None: dict(type='min_gap',name=f'{body}_slits' if body else 'slits',note=note,gap=0.9,**(dict(body=body) if body else {}))
FOOT=0.005
T=str(Path(__file__).resolve().parent)+'/'
c=[dict(type='solid',name='one_solid',note='req 1',min_volume=1000),
   dict(type='envelope',name='envelope',note='req 1',min=[-35,0,0],max=[35,45,60],tol=0.02)]
LR=lambda v:(('left',-v),('right',v))
def feats(): 
    foot=[tube([x,25,0.5],[x,25,3.5],6,10) for _,x in LR(25)]; scr=[tube([x,0.5,35],[x,3.5,35],5,9) for _,x in LR(15)]
    return foot,scr
for n,x in LR(25):
    c+=[dict(type='hole',name=f'bolt_{n}_hole',note='req 2',start=[x,25,0],end=[x,25,8],diameter=5.5,ring_width=2.9,solid_depth=4),
        dict(type='seat',name=f'bolt_{n}_seat',note='req 2,3',start=[x,25,0],end=[x,25,9],inner_diameter=6.7,outer_diameter=10,min_height=3.9,min_below=0.995),
        void(f'bolt_{n}_access','req 3',cyl([x,25,8],[x,25,60],11))]
for n,x in LR(15):
    c+=[dict(type='hole',name=f'screw_{n}_hole',note='req 4',start=[x,0,35],end=[x,8,35],diameter=4.5,ring_width=2.9,solid_depth=4),
        dict(type='seat',name=f'screw_{n}_seat',note='req 4,5',start=[x,0,35],end=[x,9,35],inner_diameter=5.5,outer_diameter=7,min_height=3.9,min_below=0.995),
        void(f'screw_{n}_access','req 5',cyl([x,8,35],[x,45,35],8))]
c+=[void('shaft_clear','req 6',cyl([0,0,35],[0,45,35],14)),
    dict(type='connected',name='one_load_body',note='req 1,7',regions=sum(feats(),[])),
    dict(type='section_area',name='section_area',note='req 7',axis='z',lo=8.05,hi=28,step=0.25,min_area=119),
    dict(type='load_path',name='load_path',note='req 7',sources=feats()[1],sinks=feats()[0],lo=8,hi=28,cell=0.5,min_area=114),
    dict(type='min_wall',name='min_wall',note='req 8',thickness=3),
    dict(type='stiffness',name='stiffness',note='req 9',clamps=[cyl([x,25,-0.01],[x,25,4.01],10) for _,x in LR(25)],
         loads=[cyl([x,-0.01,35],[x,4.01,35],9) for _,x in LR(15)],force=20,youngs_modulus=2000,poissons_ratio=0.35,max_deflection=1.05,cell=1.0),
    slits('req 10')]
dump(T+'motor_bracket/hardened.yaml',dict(task='motor_bracket',bodies=['part'],checks=c))
dump(T+'motor_bracket/naive.yaml',dict(task='motor_bracket',bodies=dict(part=dict(expected_solids=1,min_volume=1000,max_x=70,max_y=45,max_z=60,min_wall_thickness=3,
 required_holes=[dict(name=f'bolt_{n}',diameter=5.5,axis=[0,0,1],center=[x,25,None]) for n,x in LR(25)]+
                [dict(name=f'screw_{n}',diameter=4.5,axis=[0,1,0],center=[x,None,35]) for n,x in LR(15)],
 keepout_zones=[dict(name='shaft',region=cyl([0,0,35],[0,45,35],14))]+
  [dict(name=f'bolt_{n}_access',region=cyl([x,25,8.01],[x,25,60],11)) for n,x in LR(25)]+
  [dict(name=f'screw_{n}_access',region=cyl([x,8.01,35],[x,45,35],8)) for n,x in LR(15)]))))
pay=lambda:box([-32,-18,3],[32,18,20]); both=lambda:['box','lid']
c=[dict(type='solid',name=f'{b}_solid',note='req 1',body=b,min_volume=500) for b in both()]
c+=[dict(type='envelope',name=f'{b}_envelope',note='req 1',body=b,min=[-40,-25,0],max=[40,25,30],tol=0.02) for b in both()]
c+=[void('block_fits','req 2',pay(),bodies=both()),
 void('block_lifts_out','req 3',box([-32,-18,3],[32,18,60]),bodies=['box']),
 dict(type='enclosed',name='block_enclosed',note='req 4',region=pay(),bodies=both(),spacing=0.25),
 dict(type='insertion',name='lid_slides_off',note='req 5',mover='lid',obstacles=['box'],direction=[1,0,0],travel=90,step=1,max_overlap=0.001),
 dict(type='slide_clear',name='lid_never_touches',note='req 5',mover='lid',obstacles=['box']),
 dict(type='clearance',name='lid_gap',note='req 6',a='box',b='lid',min_gap=0.099)]
for n,o in(('back',[-1,0,0]),('left',[0,1,0]),('right',[0,-1,0]),('down',[0,0,-1])):
    c.append(dict(type='blocked',name=f'lid_stopped_{n}',note='req 7',mover='lid',obstacle='box',offset=o,min_overlap=5))
c.append(dict(type='blocked',name='lid_held_down',note='req 7',mover='lid',obstacle='box',offset=[0,0,1],min_overlap=3,
  regions=[box([a,p,0],[b,q,35]) for a,b in((-41,-15),(15,41)) for p,q in((-26,0),(0,26))]))
c+=[dict(type='min_wall',name=f'{b}_min_wall',note='req 8',body=b,thickness=1.5) for b in both()]
c+=[dict(type='enclosed',name='box_holds_block',note='req 9',region=pay(),bodies=['box'],spacing=0.25,faces=['-x','+x','-y','+y','-z']),
 dict(type='slide_clear',name='lid_clears_block',note='req 10',mover='lid',obstacle_regions=[keep(pay())]),
 dict(type='contained',name='no_gaps',note='req 11',bodies=both(),region=pay(),ball=2.6,cell=0.2)]
c+=[slits('req 13',b) for b in both()]
c+=[dict(type='section_area',name=f'foot_{n}',note='req 12',body='box',axis='z',lo=FOOT,hi=FOOT,min_area=19.5,region=box([a,p,-1],[b,q,1]))
    for n,a,b,p,q in CORNERS(20,10,40,25)]
dump(T+'sliding_lid_box/hardened.yaml',dict(task='sliding_lid_box',bodies=both(),checks=c))
nb=lambda ko:dict(expected_solids=1,min_volume=500,max_x=80,max_y=50,max_z=30,min_wall_thickness=1.5,keepout_zones=ko)
dump(T+'sliding_lid_box/naive.yaml',dict(task='sliding_lid_box',bodies=dict(box=nb([dict(name='block',region=pay()),dict(name='block_lift_path',region=box([-32,-18,20],[32,18,30]))]),lid=nb([dict(name='block',region=pay())]))))
P=[('A',[-30,-8,10],[-1,0,0]),('B',[30,8,20],[1,0,0]),('C',[0,11,30],[0,0,1])]
c=[dict(type='solid',name='one_solid',note='req 1',min_volume=2000),
   dict(type='envelope',name='envelope',note='req 1',min=[-30,-20,0],max=[30,20,30],tol=0.02)]
for n,p,o in P:
    q=lambda d:[p[i]-o[i]*d for i in range(3)]
    c+=[void(f'port_{n}_bore','req 2',cyl(p,q(8),7.8)),
        dict(type='region_solid',name=f'port_{n}_seal_unbroken',note='req 3',region=tube(p,q(0.02),8.3,14.9),min_fraction=0.9998),
        dict(type='region_solid',name=f'port_{n}_seal_face',note='req 2,3',region=tube(p,q(4),8.2,15))]
c+=[dict(type='passage',name='passages',note='req 4,5',ports=[dict(name=n,center=list(p),outward=list(o),diameter=8) for n,p,o in P],min_bore=5.9,min_separation=2.45),
 dict(type='ball_path',name='ball_rolls',note='req 4',ports=[dict(name=n,center=list(p),outward=list(o),diameter=8) for n,p,o in P],ball=5.74,cell=0.15),
 void('bolt_clear','req 6',cyl([0,-6,0],[0,-6,30],6.4)),
 dict(type='region_solid',name='bolt_base',note='req 6',region=tube([0,-6,0],[0,-6,5],6.8,11.6)),
 dict(type='seat',name='bolt_seat',note='req 6',start=[0,-6,0],end=[0,-6,31],inner_diameter=7,outer_diameter=10,min_height=4.95,clear_diameter=10.9,min_below=0.995),
 dict(type='min_wall',name='min_wall',note='req 7',thickness=2.5),
 slits('req 9')]
c+=[dict(type='section_area',name=f'foot_{n}',note='req 8',axis='z',lo=FOOT,hi=FOOT,min_area=19.5,region=box([a,p,-1],[b,q,1]))
    for n,a,b,p,q in CORNERS(15,8,30,20)]
dump(T+'port_manifold/hardened.yaml',dict(task='port_manifold',bodies=['part'],checks=c))
dump(T+'port_manifold/naive.yaml',dict(task='port_manifold',bodies=dict(part=dict(expected_solids=1,min_volume=2000,max_x=60,max_y=40,max_z=30,min_wall_thickness=2.5,
 required_holes=[dict(name='port_A',diameter=8,axis=[1,0,0],center=[None,-8,10]),dict(name='port_B',diameter=8,axis=[1,0,0],center=[None,8,20]),
  dict(name='port_C',diameter=8,axis=[0,0,1],center=[0,11,None]),dict(name='bolt',diameter=6.6,axis=[0,0,1],center=[0,-6,None])],
 keepout_zones=[dict(name='bolt_path',region=cyl([0,-6,0],[0,-6,30],6))]))))
