"""KIRA MINI SLIDE 1.2 — Sense camera - original parametric enclosure, mm.
Screen exterior z=0, slide rearward along +X (USB side).
Board: manufacturer STEP y->x, x->y, z->z+4.485.
"""
from pathlib import Path
import cadquery as cq, numpy as np
P=Path(__file__).resolve().parent; OUT=P/'models'; OUT.mkdir(exist_ok=True)
L=62.; X0=-33.5; CX=-2.5; Y0=-16.9; Y1=23.6; H=39.5; WALL=2.4; ZPCB=4.485
def box(x0,x1,y0,y1,z0,z1):return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
def cyl(r,z0,z1,x=0,y=0):return cq.Solid.makeCylinder(r,z1-z0,cq.Vector(x,y,z0))
def rr(cx,cy,w,h,z0,z1,r=.8):
 o=cq.Workplane('XY').workplane(offset=z0).center(cx,cy).rect(w,h).extrude(z1-z0)
 if r:o=o.edges('|Z').fillet(r)
 return o.val()
def union(a,*bs):
 for b in bs:a=a.fuse(b)
 return a
def diff(a,*bs):
 for b in bs:a=a.cut(b)
 return a
def yz(poly,x0,x1):
 return cq.Workplane('YZ').workplane(offset=x0).polyline(poly).close().extrude(x1-x0).val()
def xz(poly,y0,y1):
 return cq.Workplane('XZ').workplane(offset=-y1).polyline(poly).close().extrude(y1-y0).val()
def side_x(x0,x1,y,z,w,h,r=1):return rr(y,z,w,h,x0,x1,r).rotate((0,0,0),(1,1,1),120)
def side_y(y0,y1,x,z,w,h,r=.7):return rr(x,z,w,h,-y1,-y0,r).rotate((0,0,0),(1,0,0),90)
# One-piece front/body. Round corners on exterior, square-ish interior.
body=rr(CX,(Y0+Y1)/2,L,Y1-Y0,0,H,2.4).cut(rr(CX,(Y0+Y1)/2,L-2*WALL,Y1-Y0-2*WALL,2.4,H+.2,.45))
# Screen bezel and recessed glass, two face keys, microphone
body=diff(body,rr(8.65,0,25.35,15.30,-.5,5,.4),rr(7.205,0,31.9,18.4,.65,5,.5))
for y in [-7,7]:body=diff(body,cyl(2.65,-.5,5,-14.35,y))
body=diff(body,cyl(1.65,-.5,5,-14.35,0),rr(-14.35,0,8.5,10.5,1.75,5,.8))
# PCB retention: 2 M2.5 self-tapping pilot posts plus edge pads.
for y in [-10,10]:
 body=union(body,cyl(2.35,2.15,4.36,-20.85,y))
 body=diff(body,cyl(1.02,1.35,4.65,-20.85,y))
for y in [-11.5,11.5]:body=union(body,rr(12.5,y,6,1.8,2.15,4.36,.45))
# USB and Grove ports, straight access. Module mini buttons / LEDs share USB opening.
body=diff(body,side_x(24.5,30,0,8.4,17.2,11.8,1.2),side_x(-35,-23.0,0,8.65,18.4,12,1.2))
# SW4 (third function key), SW1 power switch separately. Finger or rounded plastic probe.
body=diff(body,side_y(-20,-12.9,-15.05,7.55,6.3,6.2,.9),
          side_y(-20,-13.0,-7.35,7.0,8.5,5.5,.8))
# Reinforced integral key eye at Grove-end corner, independent of lid.
body=union(body,rr(-35.6,17.4,7.8,11,0,6,2.2),cyl(5.5,0,6,-38.0,17.4),box(-35,-31,12.6,22.4,0,6))
body=diff(body,cyl(2.8,-.2,6.2,-38,17.4))
# Side-standing battery, 50 x 5.2 x 34. End 1.1 clearance. Partition slots for leads.
part=box(-26.3,26.3,13.8,15.0,2.2,35.5)
part=diff(part,box(-27,-19,13.6,15.2,10.8,35.7),box(19,27,13.6,15.2,10.8,35.7),box(-15.2,-3.4,13.6,15.2,6.8,12.4))
body=union(body,part)
# Small low end registration pads, leave space for wires and cell swelling.
for x in [-25.7,25.7]:
 body=union(body,rr(x,18.15,1.,5.7,2.2,9,.35))
# Speaker and amplifier attach to body, never to sliding cover. Four chamfered support ledges.
def shelf(x0,x1,ywall,inner,z):
 # ywall -> inner bridge, 45 degree underneath; top is z
 d=abs(inner-ywall)+1; anchor=ywall+(-.35 if inner>ywall else .35)
 return yz([(anchor,z-d),(inner,z-1),(inner,z),(anchor,z)],x0,x1)
# 3 layers, each module supported from partition AND USB end wall.
# These ledges remain outside shifted PCB insertion path.
# Amp envelope (22 x 22 x 12) at x2.8..24.8, y-8.7..13.3.
# Speaker envelope (30 x 20 x 5.8) at x-5.2..24.8, y-6.9..13.1.
# Adhesive allowance (0.4 mm): support using thin electronics-safe foam tape
# along the rim only; no screws or protrusions near the battery.
body=union(body,shelf(3.1,18.8,13.8,12.0,14.4),
           box(23.7,26.45,-10.2,11.8,13.1,14.4),
           xz([(26.45,11.8),(23.7,13.4),(23.7,14.4),(26.45,14.4)],-10.2,-8.9),
           xz([(26.45,11.8),(23.7,13.4),(23.7,14.4),(26.45,14.4)],8.9,11.8))
body=union(body,shelf(-4.5,18.8,13.8,12.0,30.0),
           xz([(26.4,27.4),(23.7,29.0),(23.7,30.0),(26.4,30.0)],-6.4,11.8))
# LEFT CAMERA BAY: official legacy STEP rotated original x->-Y,
# y->Z, z->-X, translated (-27.421,3.6,21.65).
# Main sense PCB bottom z21.4, 0.4 mm insulating tape under its left rim.
# Support is outside the primary PCB insertion envelope.
SENSE_OFFSET=(-27.421,3.6,21.65)
SENSE_LENS=(-20.671,-5.15)
# Two sloped cantilever shelves touch only 3.5 mm of the PCB edge.
for ya,yb in [(-8.5,-3.0),(2.0,7.5)]:
 body=union(body,xz([(-31.35,16.5),(-26.7,20.2),(-26.7,21.0),(-31.35,21.0)],ya,yb))
# USB-C Sense: negative-Y wall; large pocket for molded cable to enter.
# Access is separate from the original USB, buttons, and Grove.
body=diff(body,side_y(-18,-10.0,-21.30,23.9,17.0,11.5,1.0))
# Antenna/wire bay beneath Sense; no conductive fasteners to battery.

# Dovetail grooves: 45-degree upper surface, 0.35mm nominal lateral clearance.
# Negative side cross section; mirror about y=3.75 for positive side.
groove=[(-14.05,36.35),(-14.5,36.35),(-15.7,37.55),(-15.7,38.30),(-14.5,39.5),(-14.05,39.5)]
mirror=lambda poly:[(6.7-y,z) for y,z in poly]
body=diff(body,yz(groove,-31.1,29.2),yz(mirror(groove),-31.1,29.2))
# Open the insertion end across the width of lid, keeping lateral rail structure.
body=diff(body,box(26.0,29,-14.48,21.18,36.40,40))
# Detent recess on USB end wall, accessed by lifting integral cantilever tab.
body=diff(body,box(26.85,28.20,-1.7,7.7,35.8,36.6))
body=body.clean()
# Lid: rail profile continuous, same x extent and seated against left end wall.
# Plate is deliberately flat; both outer faces printed on build plate.
lid=box(-30.80,28.3,-14.15,20.85,37.10,H)
tongue=[(-14.0,36.85),(-14.4,36.85),(-15.3,37.75),(-15.3,38.10),(-14.15,39.25),(-14.0,39.25)]
lid=union(lid,yz(tongue,-30.8,28.3),yz(mirror(tongue),-30.8,28.3))
# Cantilever spring tongue, root at x=13.5, tip at +X, width 9.0.
for y in [-1.4,7.4]:lid=diff(lid,rr(21.1,y,15.3,.8,36.7,40,.39))
# ramp bump on underside, projects .32 beyond end wall height; detent recess receives it.
lid=union(lid,xz([(26.65,37.2),(27.05,36.08),(27.85,36.08),(28.10,37.2)],-.7,6.7))
# Fingernail notch at free end, plus recess on rear surface for grip.
lid=diff(lid,rr(28.7,3,2.6,5.6,36.8,40,.75))
# Speaker grille / amp ventilation in lid, maintain battery compartment unperforated.
for x in [0,3,6,9,12]:
 lid=diff(lid,rr(x,3.1,1.5,15,36.7,40,.70))
# Camera looks through the rear cover. Lens stays below lid underside,
# so sliding the cover does not drag against the lens.
lid=diff(lid,cyl(7.9,36.7,40,*SENSE_LENS))
for y in [5,9,13]:lid=diff(lid,rr(-17.5,y,12,1.35,36.7,40,.65))
lid=lid.clean()
def mesh(s,name):
 v,t=s.tessellate(.035,.1);np.savez(P/(name+'.npz'),v=np.array([p.toTuple() for p in v]),t=np.array(t))
def export(s,n,flip=False):
 if flip:s=s.rotate((0,0,0),(1,0,0),180).translate((0,0,H))
 cq.exporters.export(s,str(OUT/(n+'.stl')),tolerance=.03,angularTolerance=.1)
 cq.exporters.export(s,str(OUT/(n+'.step')))
 b=s.BoundingBox()
 print(n,'valid',s.isValid(),'solids',len(s.Solids()),'volume',round(s.Volume(),2),'bbox',tuple(round(getattr(b,k),3) for k in ['xlen','ylen','zlen']),flush=True)
mesh(body,'body_assembled');mesh(lid,'lid_assembled')
export(body,'01_Kira_Mini_body');export(lid,'02_Kira_Mini_slide_lid',True)
A=cq.Assembly(name='Kira_Mini_slide');A.add(body,name='body',color=cq.Color(.83,.74,.57));A.add(lid,name='lid',color=cq.Color(.15,.16,.18));A.save(str(OUT/'Kira_Mini_assembly.step'))
print('body dimensions excluding key eye',L,Y1-Y0,H)
print('camera hole diameter',15.8,'center',SENSE_LENS)
print('closed body-lid overlap' ,body.intersect(lid).Volume(),flush=True)
for x in [1,2,5,10,20,30,40,50,55]:
 print('lid slide',x,'overlap (detent flex expected only near 0)',round(body.intersect(lid.translate((x,0,0))).Volume(),4),flush=True)
for nm,s in [
 ('battery',box(-25,25,15.55,20.75,2.7,36.7)),
 ('speaker',box(-5.2,24.8,-6.9,13.1,30.4,36.2)),
 ('amplifier',box(2.8,24.8,-8.7,13.3,14.8,26.8)),
 ('PCB',box(-23.35,23.35,-12.5,12.5,4.485,5.995)),
 ('Sense nominal 15mm height',box(-30.2,-12.42,-8.7,12.6,21.4,36.4)),
 ('LCD',box(-8.295,22.705,-8.8,8.8,.8,4.4))]:
 print(nm,'overlap',round(body.intersect(s).Volume(),5),round(lid.intersect(s).Volume(),5),flush=True)

amp=box(2.8,24.8,-8.7,13.3,14.8,26.8)
sp=box(-5.2,24.8,-6.9,13.1,30.4,36.2)
for name,shape,path in [
 ('amp',amp,[(-1.4,-1.5,z) for z in np.arange(29,0,-.5)]+[(-1.4,-1.5,.1)]+[(-1.4*(1-t),-1.5*(1-t),.1) for t in np.linspace(0,1,8)]+[(0,0,0)]),
 ('speaker',sp,[(0,0,z) for z in np.arange(15,-.01,-.5)])]:
 bad=[]
 for shift in path:
  vol=body.intersect(shape.translate(shift)).Volume()
  if vol>1e-5:bad.append((shift,round(vol,3)))
 print(name,'insertion samples',len(path),'collisions',len(bad),bad[:5],flush=True)
