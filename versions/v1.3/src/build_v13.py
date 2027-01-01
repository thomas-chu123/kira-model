"""KIRA v1.3. Coordinates mm, front z=0. Official STEP rotated -90° about Z:
(x,y,z)_case = (y-23.35, -x, z+4.485). No reflection.
"""
from pathlib import Path
import cadquery as cq
import numpy as np
import argparse
ROOT=Path(__file__).resolve().parents[1]
for folder in ('stl','step','qa'): (ROOT/folder).mkdir(exist_ok=True)
parser=argparse.ArgumentParser()
parser.add_argument('--mount-dx',type=float,default=0,help='Measured common mounting-hole correction along USB direction')
parser.add_argument('--mount-dy',type=float,default=0,help='Measured common mounting-hole correction toward USR3')
parser.add_argument('--mount-spacing',type=float,default=20,help='Measured hole center spacing')
args=parser.parse_args()
L=60.; Y0=-23.6; Y1=16.9; H=40.5; BACK=38.; ZPCB=4.485
def box(x0,x1,y0,y1,z0,z1):return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
def cyl(r,z0,z1,x=0,y=0):return cq.Solid.makeCylinder(r,z1-z0,cq.Vector(x,y,z0))
def rr(cx,cy,w,h,z0,z1,r=.8):
 o=cq.Workplane('XY').workplane(offset=z0).center(cx,cy).rect(w,h).extrude(z1-z0)
 if r:o=o.edges('|Z').fillet(r)
 return o.val()
def add(a,*bs):
 for b in bs:a=a.fuse(b)
 return a
def cut(a,*bs):
 for b in bs:a=a.cut(b)
 return a
def yz(poly,x0,x1):return cq.Workplane('YZ').workplane(offset=x0).polyline(poly).close().extrude(x1-x0).val()
def xz(poly,y0,y1):return cq.Workplane('XZ').workplane(offset=-y1).polyline(poly).close().extrude(y1-y0).val()
def side_x(x0,x1,y,z,w,h,r=.7):return rr(y,z,w,h,x0,x1,r).rotate((0,0,0),(1,1,1),120)
def side_y(y0,y1,x,z,w,h,r=.7):return rr(x,z,w,h,-y1,-y0,r).rotate((0,0,0),(1,0,0),90)
# Mirror old handed layout, not the manufacturer board.
body=cut(rr(0,(Y0+Y1)/2,L,Y1-Y0,0,BACK,2.4),rr(0,(Y0+Y1)/2,52.2,Y1-Y0-4.8,2.4,BACK+.5,.45))
# Active LCD 24.91 x14.86; physical LCM 31x17.6.
body=cut(body,rr(8.65,0,25.6,15.5,-.5,5,.4),rr(7.205,0,32.1,18.7,.65,5,.5))
# front plungers: inside insertion, keeper flange, 0.25 mm clearance per side.
for y in [-7.,7.]:
 body=cut(body,cyl(2.6,-.5,5,-14.35,y),cyl(3.5,1.15,5,-14.35,y))
body=cut(body,cyl(1.65,-.5,5,-14.35,0),rr(-14.35,0,8.5,4,1.75,5,.7))
# Real holes from PCB cylindrical faces: (native +-10, 2.5), not a guessed offset.
for y in [-args.mount_spacing/2+args.mount_dy,args.mount_spacing/2+args.mount_dy]:
 x=-20.85+args.mount_dx
 body=add(body,cyl(2.45,2.15,4.36,x,y))
 body=cut(body,cyl(1.02,1.35,4.66,x,y))
for y in [-11.5,11.5]:body=add(body,rr(12.5,y,6,1.8,2.15,4.36,.45))
# Connector-specific smaller access; cable housing must enter the recess.
body=cut(body,side_x(24.5,30.5,0,8.375,13.5,8.2,1.0),
         side_x(-30.5,-23,0,8.68,14.2,8.0,.9))
# two separated USB-end inspection holes retained above the cable opening
for y in [-6.3,6.3]:body=cut(body,side_x(26,30.5,y,13.8,2.4,2.4,.9))
# USR3 active at +Y. Through bore and internal flange pocket, axis toward -Y.
def side_cyl(r,t0,t1,x,z):
 # front profile starts at y=16.9; t is inward depth.
 return cyl(r,t0,t1).rotate((0,0,0),(1,0,0),90).translate((x,Y1,z))
body=cut(body,side_cyl(2.6,-.5,5,-15.05,7.55),side_cyl(3.5,1.15,5,-15.05,7.55),
         side_y(12.7,17.4,-7.35,6.75,7.8,4.2,.7))
# Integral loop mirrored to battery side. 
body=add(body,rr(-30.6,-17.4,7.8,11,0,6,2.2),cyl(5.5,0,6,-33,-17.4),box(-30,-26,-22.4,-12.6,0,6))
body=cut(body,cyl(2.8,-.2,6.2,-33,-17.4))
# Side battery bay now at negative Y. Enlarged clearance around 50x34x5.2 cell.
part=box(-26.3,26.3,-15.0,-13.8,2.2,35.5)
part=cut(part,box(-27,-19,-15.2,-13.6,10.8,35.7),box(19,27,-15.2,-13.6,10.8,35.7),box(-15.2,-3.4,-15.2,-13.6,6.8,12.4))
body=add(body,part)
for x in [-25.7,25.7]:body=add(body,rr(x,-18.15,1.,5.7,2.2,9,.35))
# Mirrored v1.1 support ledges; leave button side unobstructed.
def shelf(x0,x1,ywall,inner,z):
 d=abs(inner-ywall)+1;anchor=ywall+(-.35 if inner>ywall else .35)
 return yz([(anchor,z-d),(inner,z-1),(inner,z),(anchor,z)],x0,x1)
body=add(body,shelf(3.1,18.8,-13.8,-12.,14.4),
 box(23.7,26.45,-11.8,10.2,13.1,14.4),
 xz([(26.45,11.8),(23.7,13.4),(23.7,14.4),(26.45,14.4)],8.9,10.2),
 xz([(26.45,11.8),(23.7,13.4),(23.7,14.4),(26.45,14.4)],-11.8,-8.9),
 shelf(-4.5,18.8,-13.8,-12,30.0),
 xz([(26.4,27.4),(23.7,29),(23.7,30),(26.4,30)],-11.8,6.4))
# Four M2.5 x 6 plastic self-tapping screws. Integral blind bosses.
cover_screws=[(x,y) for x in [-27.4,27.4] for y in [-9.,9.]]
for x,y in cover_screws:
 body=add(body,cyl(2.45,31.8,BACK,x,y))
 body=cut(body,cyl(1.02,32.8,BACK+.3,x,y))
body=body.clean()
# Full screw lid, no sliding rails. Registration tongues away from battery.
lid=rr(0,(Y0+Y1)/2,L-.3,Y1-Y0-.3,BACK,H,2.25)
for x,y in cover_screws:lid=cut(lid,cyl(1.5,BACK-.1,H+.3,x,y))
for x in [-20,20]:lid=add(lid,rr(x,13.2,6,2,37.1,BACK+.15,.45))
for x in [0,3,6,9,12]:lid=cut(lid,rr(x,-3.1,1.5,15,BACK-.1,H+.3,.7))
for y in [-9,-5,-1,3,7]:lid=cut(lid,rr(-16.5,y,12,1.35,BACK-.1,H+.3,.65))
lid=lid.clean()
# Cap at rest: outer tip projects 0.65; captive flange stops outward travel.
# Inward tip ends 0.20 mm before official actuator face at nominal fit.
def cap(depth):
 # head/guide diameter 4.6, flange 6.3 (chamfered), contact tip diameter 2.1
 s=add(cyl(2.3,-.65,1.5),cq.Solid.makeCone(2.3,3.15,.45,cq.Vector(0,0,1.15)),
       cyl(3.15,1.6,2.1),cyl(1.05,2.05,depth))
 return s.clean()
frontcap=cap(2.70)
sidecap=cap(3.65)
buttons=[frontcap.translate((-14.35,y,0)) for y in [-7.,7.]]
buttons.append(sidecap.rotate((0,0,0),(1,0,0),90).translate((-15.05,Y1,7.55)))
parts={'01_KIRA_v1.3_body':body,'02_KIRA_v1.3_screw_lid':lid,'03_USR1_USR2_button_print2':frontcap,'04_USR3_side_button':sidecap}
def mesh(s,n):
 v,t=s.tessellate(.035,.1);np.savez(ROOT/'qa'/(n+'.npz'),v=np.array([p.toTuple() for p in v]),t=np.array(t))
for n,s in parts.items():
 assert s.isValid() and len(s.Solids())==1,n
 if s is lid:out=s.rotate((0,0,0),(1,0,0),180).translate((0,0,H))
 elif s is frontcap or s is sidecap:out=s.translate((0,0,.65))
 else:out=s
 cq.exporters.export(out,str(ROOT/'stl'/(n+'.stl')),tolerance=.03,angularTolerance=.1)
 cq.exporters.export(out,str(ROOT/'step'/(n+'.step')))
 b=out.BoundingBox();print(n,'valid',s.isValid(),'solids',len(s.Solids()),'bbox',tuple(round(getattr(b,k),3) for k in ['xlen','ylen','zlen']),flush=True)
(ROOT/'fit_test').mkdir(exist_ok=True)
fit=body.intersect(box(-40,31,-25,18,0,12.8)).clean()
assert fit.isValid() and len(fit.Solids())==1
cq.exporters.export(fit,str(ROOT/'fit_test/00_front_fit_gauge_NOT_FINAL_BODY.stl'),tolerance=.03,angularTolerance=.1)
mesh(body,'body');mesh(lid,'lid')
for i,b in enumerate(buttons):mesh(b,'button'+str(i))
assembly=cq.Assembly(name='KIRA_v1_3');assembly.add(body,name='body',color=cq.Color(.83,.74,.57));assembly.add(lid,name='lid',color=cq.Color(.15,.16,.18))
for i,b in enumerate(buttons):assembly.add(b,name=f'button{i}',color=cq.Color(.15,.16,.18))
assembly.save(str(ROOT/'step/KIRA_v1.3_assembly.step'))
print('body/lid overlap',body.intersect(lid).Volume(),flush=True)
for i,b in enumerate(buttons):
 d=(0,0,1) if i<2 else (0,-1,0)
 for travel in [0,.2,.4,.6]:
  print('button',i,'travel',travel,'shell overlap',round(body.intersect(b.translate(tuple(travel*k for k in d))).Volume(),6),flush=True)
for nm,s in [('battery',box(-25,25,-20.75,-15.55,2.7,36.7)),('speaker',box(-5.2,24.8,-13.1,6.9,30.4,36.2)),('amp',box(2.8,24.8,-13.3,8.7,14.8,26.8))]:
 print(nm,'body/lid overlap',round(body.intersect(s).Volume(),5),round(lid.intersect(s).Volume(),5),flush=True)
 # Battery and speaker straight insertion from rear, amp insertion from offset as in v1.1.
 path=[(0,0,z) for z in np.linspace(40,0,81)] if nm!='amp' else [(-1.4,1.5,z) for z in np.linspace(40,.1,81)]+[(-1.4*(1-t),1.5*(1-t),.1) for t in np.linspace(0,1,9)]+[(0,0,0)]
 bad=[(p,round(body.intersect(s.translate(p)).Volume(),4)) for p in path if body.intersect(s.translate(p)).Volume()>1e-5]
 print(nm,'insertion overlaps',len(bad),bad[:5],flush=True)
