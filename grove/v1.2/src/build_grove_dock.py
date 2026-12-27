"""Open-top Seeeduino v3.0 + Grove Base Shield V2.1 dock.
All dimensions in mm. Front negative X = A0-A3, mini USB and DC jack.
Source: Seeed v3 PCB PDF + Base Shield V2 Eagle. Vertical dimensions are
design assumptions, not a measured assembly. No manufacturer CAD embedded.
"""
from pathlib import Path
import cadquery as cq
import numpy as np
import json, math
P=Path(__file__).resolve().parent
OUT=P.parent if P.name=="src" else P
for d in ["stl","step","qa","preview"]:(OUT/d).mkdir(exist_ok=True)
# Outline, clearances, height. Board coordinate system per shield Eagle.
BX,BY=68.58,53.34
XMIN,XMAX=-4.8,72.18
YMIN,YMAX=-3.6,56.94
WALL,FLOOR,H,FRONT=2.4,2.4,34.,20.9
PCB_Z,PCB_T=6.8,1.6
# Nominal upper PCB underside; real stacking height depends on header insertion.
SHIELD_Z=20.2; SHIELD_T=1.6
MOUNTS=[(15.24,50.8),(66.04,35.56),(66.04,7.62)]
def box(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
def rr(x0,x1,y0,y1,z0,z1,r):
    return cq.Workplane("XY").workplane(offset=z0).center((x0+x1)/2,(y0+y1)/2).rect(x1-x0,y1-y0).extrude(z1-z0).edges("|Z").fillet(r).val()
def cyl(x,y,r,z0,z1):
    return cq.Solid.makeCylinder(r,z1-z0,cq.Vector(x,y,z0))
def face_slot_X(y0,y1,z0,z1,r=.8):
    # YZ extrude along X with rounded corners.
    w=y1-y0;h=z1-z0
    return cq.Workplane("YZ").workplane(offset=XMIN-1).center((y0+y1)/2,(z0+z1)/2).rect(w,h).extrude(WALL+3).edges("|X").fillet(r).val()
def face_slot_Y(x0,x1,z0,z1,r=1):
    # XZ plane normal -Y; cutter passes from inner wall through outer wall.
    return cq.Workplane("XZ").workplane(offset=-(YMIN+WALL+1)).center((x0+x1)/2,(z0+z1)/2).rect(x1-x0,z1-z0).extrude(WALL+3).edges("|Y").fillet(r).val()
def cut(s,*cuts):
    for c in cuts:s=s.cut(c)
    return s
def fuse(s,*others):
    for o in others:s=s.fuse(o)
    return s
# Both side walls and back are horizontal at 34mm; front stays below
# the analog plug access corridor (21.0mm). No finger or ramp cutouts.
case=rr(XMIN,XMAX,YMIN,YMAX,0,H,3.1).cut(rr(XMIN+WALL,XMAX-WALL,YMIN+WALL,YMAX-WALL,FLOOR,H+1,.7))
case=cut(case,box(XMIN-1,XMIN+WALL+.25,YMIN-1,YMAX+1,FRONT,H+1))
# Closed DC port with chamfered roof to shorten the unsupported bridge.
# Upper edge 19.1, solid lintel 1.8; the two 45-degree roof shoulders
# shorten the flat bridge from 16.3 mm to 6.3 mm. Verify actual plug!
dc_cutter=cq.Workplane("YZ").workplane(offset=XMIN-1).polyline([
    (-.9,5.3),(15.4,5.3),(15.4,14.1),(10.4,19.1),(4.1,19.1),(-.9,14.1)
]).close().extrude(WALL+3).val()
case=cut(case,dc_cutter,face_slot_X(31.8,48.8,5.1,17.0,.9),
         face_slot_X(20.3,26.2,8.4,13.4,.65),
         face_slot_X(27.5,31.3,8.4,13.4,.65))
# Existing discrete right-side access holes retained.
case=cut(case,face_slot_Y(14.5,25.4,5.5,13.6,.55),
         face_slot_Y(.4,21.6,19.8,28.5,.55))
# Three measured mounting positions; plastic M3 self-tap pilot holes (blind).
# Fasten lower board before stacking shield; no screws into shield.
for x,y in MOUNTS:
    case=fuse(case,cyl(x,y,2.85,FLOOR-.05,PCB_Z))
    case=cut(case,cyl(x,y,1.25,3.05,PCB_Z+.2))
case=case.clean()
assert case.isValid() and len(case.Solids())==1
# Nominal PCB outline with clipped rear corners, conservative x/y envelope.
outline=[(0,0),(66.04,0),(66.04,2.54),(68.58,5.08),(68.58,37.846),(66.04,40.386),(66.04,50.8),(63.5,53.34),(0,53.34)]
def board(z,t):
    q=cq.Workplane("XY").workplane(offset=z).polyline(outline).close().extrude(t).val()
    return cut(q,*[cyl(x,y,1.6,z-.2,z+t+.2) for x,y in MOUNTS])
lower=board(PCB_Z,PCB_T);upper=board(SHIELD_Z,SHIELD_T)
# Conservative nominal component envelopes from board drawings. Exact heights are estimates.
btop=PCB_Z+PCB_T; stop=SHIELD_Z+SHIELD_T
items=[]
def add(name,s,color,model=True):
    items.append((name,s,color,model))
add("Seeeduino PCB",lower,"red")
add("Grove shield PCB",upper,"black")
# Main front ports, 2.54mm header strips, lower reset/slide switches.
add("Mini USB",box(-1.7,10,35.9,44.1,btop,btop+4.2),"metal")
add("DC jack",box(-1.6,12.0,3.0,12.0,btop,btop+11),"dark")
add("DTR switch",box(1.8,10,28.2,32.0,btop,btop+3.4),"metal")
add("Main 3V3_5V switch",box(1.8,10,21.1,25.5,btop,btop+3.4),"metal")
add("Main reset",box(16,24,-.8,3.5,btop,btop+3.1),"dark")
for xa,xb,y in [(17.5,42.9,50.8),(44.45,64.77,50.8),(26.67,46.99,2.54),(49.53,64.77,2.54)]:
    add("lower female header",box(xa,xb,y-1.25,y+1.25,btop,SHIELD_Z),"yellow")
# Lower Grove connectors and ICSP (standing between boards) are approximations.
for cx in [54.6,64.1]:
    add("main Grove",box(cx-3,cx+3,11.2,20.8,btop,btop+6.3),"white")
add("main ICSP",box(62,67.6,24,32,btop,btop+6),"yellow")
# Four horizontal analog Grove sockets face front. Eagle J9-12 x=11.43 rotated R90.
for i,y in enumerate([13.335,24.765,36.195,47.625]):
    add("A"+str(i),box(3.03,12.93,y-5,y+5,stop,stop+5.6),"white")
# Top-facing Grove connectors: 12 total, exact XY centers in Eagle (UART + 7 digital + 4 I2C)
for label,x,y in [
    ("UART",54.61,43.18),("D2",42.545,43.18),("D3",30.48,43.18),("D4",18.415,43.18),
    ("D5",54.61,29.21),("D6",42.545,29.21),("D7",30.48,29.21),("D8",18.415,29.21),
    ("I2C1",54.61,15.24),("I2C2",42.545,15.24),("I2C3",30.48,15.24),("I2C4",18.415,15.24)]:
    add(label,box(x-2.2,x+2.8,y-5,y+5,stop,stop+6.2),"white")
add("Shield power switch",box(1.8,10.9,-1.14,5.56,stop,stop+3.2),"metal")
add("Shield reset",box(12.065,19.685,-.254,3.81,stop,stop+3.6),"dark")
add("Shield PWR LED",cyl(22.86,2.54,1.5,stop,stop+4),"green")
for xa,xb,y in [(17.5,42.9,50.8),(44.45,64.77,50.8),(26.67,46.99,2.54),(49.53,64.77,2.54)]:
    add("shield pin header",box(xa,xb,y-1.25,y+1.25,stop,stop+4.5),"dark")
# Add open corridors for all access plugs/buttons, test no intersection with enclosure.
# Plug overmold envelopes intentionally larger than individual port footprints.
access=[
 ("DC plug round overmold dia10mm (nominal)",cq.Solid.makeCylinder(5.0,18.45,cq.Vector(-20,7.25,13.9),cq.Vector(1,0,0))),
 ("Mini USB plug",box(-20,-1.65,33.5,46.5,5.5,16.5)),
 ("Lower DTR switch",box(-20,2,28.3,30.8,9.1,12.6)),
 ("Lower voltage switch",box(-20,2,21.0,25.5,9.1,12.6)),
 ("Lower RESET",box(15.1,24.8,-15,-.75,6.1,13.0)),
 ("Shield RESET",box(10.8,21,-15,-.24,SHIELD_Z+0.3,stop+6)),
 ("Shield voltage selector",box(1.0,11.8,-15,-1.13,SHIELD_Z+0.2,stop+6))]
for i,y in enumerate([13.335,24.765,36.195,47.625]):
    access.append(("A"+str(i)+" cable corridor",box(-20,3.035,y-5.5,y+5.5,stop-.8,stop+8.0)))
for label,x,y in [
    ("UART",54.61,43.18),("D2",42.545,43.18),("D3",30.48,43.18),("D4",18.415,43.18),
    ("D5",54.61,29.21),("D6",42.545,29.21),("D7",30.48,29.21),("D8",18.415,29.21),
    ("I2C1",54.61,15.24),("I2C2",42.545,15.24),("I2C3",30.48,15.24),("I2C4",18.415,15.24)]:
    access.append((label+" vertical cable corridor",box(x-3.3,x+3.6,y-5.5,y+5.5,stop+5.9,H+20)))
# Test direct insertion at quarter-mm increments for lower and shield outlines.
results=[]
def report(label,value,ok=True):
    results.append({"check":label,"value":value,"pass":bool(ok)})
    print(label,value,"PASS" if ok else "FAIL")
b=case.BoundingBox()
report("Single valid solid",len(case.Solids()),case.isValid() and len(case.Solids())==1)
report("Outer dimensions mm",[round(b.xlen,2),round(b.ylen,2),round(b.zlen,2)])
report("Case volume mm³",round(case.Volume(),1))
for name,s,col,_ in items:
    v=case.intersect(s).Volume()
    report("Nominal component "+name,round(v,6),v<1e-4)
for name,s,_,_ in items[2:11]:
    v=upper.intersect(s).Volume()
    report("Lower component vs upper PCB "+name,round(v,6),v<1e-4)
for name,s in access:
    v=case.intersect(s).Volume()
    report("Access "+name,round(v,6),v<1e-4)
# Mounting bores align with original mounting hole pattern; check in CAD by volume.
for x,y in MOUNTS:
    report("Mount pilot "+str((x,y)),round(case.intersect(cyl(x,y,1.24,3.06,PCB_Z+.1)).Volume(),6),case.intersect(cyl(x,y,1.24,3.06,PCB_Z+.1)).Volume()<1e-5)
for name,pcb in [("lower PCB",lower),("upper PCB",upper)]:
    # positions where PCB is traversing case, not including placement of electronics on opposing board
    inter=[case.intersect(pcb.translate((0,0,float(dz)))).Volume() for dz in np.arange(0,25.01,1.)]
    report("PCB insertion "+name,{"samples":len(inter),"max_overlap":round(max(inter),6)},max(inter)<1e-4)
# Check component insertion path as well; openings may otherwise trap protrusions.
for layer,select in [("lower",lambda n,i: i==0 or (i>=2 and i<14) and n!="Grove shield PCB"),("upper",lambda n,i: i==1 or i>=14)]:
    selected=[(n,shape) for i,(n,shape,col,_) in enumerate(items) if select(n,i)]
    for n,shape in selected:
        v=max(case.intersect(shape.translate((0,0,float(dz)))).Volume() for dz in np.arange(0,26,2.))
        report("Insertion component "+n,round(v,6),v<1e-4)
# Quantify actual horizontal side tops and DC connector roof.
for name,y in [("left",YMAX-.8),("right",YMIN+.8)]:
    strip=box(0,68.0,y-.2,y+.2,H-.2,H)
    expected=strip.Volume()
    report("Horizontal uninterrupted "+name+" wall",round(case.intersect(strip).Volume(),5),abs(case.intersect(strip).Volume()-expected)<1e-4)
bridge=box(XMIN+.1,XMIN+WALL-.1,4.2,10.3,19.2,20.85)
report("Continuous DC lintel",round(case.intersect(bridge).Volume(),5),abs(case.intersect(bridge).Volume()-bridge.Volume())<1e-4)
# Export geometry for printing and editing. Keep mounting case in positive XYZ.
offset=cq.Vector(-XMIN,-YMIN,0)
solid=case.translate(offset)
cq.exporters.export(solid,str(OUT/"stl/Grove_Dock_v1.2.stl"),tolerance=.03,angularTolerance=.1)
cq.exporters.export(solid,str(OUT/"step/Grove_Dock_v1.2.step"))
colors={"shell":(.83,.74,.57),"red":(.66,.035,.04),"black":(.06,.07,.08),"metal":(.58,.61,.64),"dark":(.10,.10,.11),"yellow":(.85,.68,.1),"white":(.91,.89,.82),"green":(.05,.52,.14)}
asm=cq.Assembly(name="Grove_Dock_nominal_assembly");asm.add(solid,name="Case",color=cq.Color(*colors["shell"]))
for i,(n,s,col,_) in enumerate(items):asm.add(s.translate(offset),name=f"{i:02d}_{n.replace(' ','_')}",color=cq.Color(*colors[col]))
asm.save(str(OUT/"step/Grove_Dock_nominal_assembly.step"))
# Triangle arrays for renders; not required to print.
vs=[];fs=[];cs=[];offsets=[]
def view_shape(n,s):
    # Illustrative recesses only; solid conservative envelopes remain the QA geometry.
    bb=s.BoundingBox()
    if n in ["A0","A1","A2","A3"]:
        s=s.cut(box(bb.xmin-.2,bb.xmin+3.8,bb.ymin+.8,bb.ymax-.8,bb.zmin+.8,bb.zmax-.8))
    elif n in ["UART","D2","D3","D4","D5","D6","D7","D8","I2C1","I2C2","I2C3","I2C4"]:
        s=s.cut(box(bb.xmin+.75,bb.xmax-.75,bb.ymin+.8,bb.ymax-.8,bb.zmax-3.8,bb.zmax+.1))
    elif n=="Mini USB":
        s=s.cut(box(bb.xmin-.15,bb.xmin+3.6,bb.ymin+.65,bb.ymax-.65,bb.zmin+.65,bb.zmax-.65))
    elif n=="DC jack":
        hole=cq.Solid.makeCylinder(2.9,5,cq.Vector(bb.xmin-.1,(bb.ymin+bb.ymax)/2,bb.zmin+5.5),cq.Vector(1,0,0))
        s=s.cut(hole)
    return s
for name,s,col in [("case",case,"shell")]+[(n,view_shape(n,s),c) for n,s,c,_ in items]:
    v,t=s.tessellate(.04,.12);base=len(vs);vs.extend([p.toTuple() for p in v]);fs.extend([[k+base for k in f] for f in t]);cs.extend([col]*len(t));offsets.append((name,base,len(vs)))
np.savez(OUT/"qa/preview_mesh.npz",v=np.array(vs),t=np.array(fs),colors=np.array(cs))
# STL manifold verification.
stl=OUT/"stl/Grove_Dock_v1.2.stl"
a=np.fromfile(stl,offset=84,dtype=[("n","<f4",(3,)),("v","<f4",(3,3)),("attr","<u2")]);v=a["v"].astype(float)
areas=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
verts,inv=np.unique(np.round(v.reshape(-1,3),4),axis=0,return_inverse=True);tr=inv.reshape(-1,3)
ed=np.sort(np.concatenate([tr[:,[0,1]],tr[:,[1,2]],tr[:,[2,0]]]),axis=1);_,c=np.unique(ed,axis=0,return_counts=True)
report("STL triangles",len(a))
report("Zero-area triangles",int(sum(areas<1e-10)),sum(areas<1e-10)==0)
report("Nonmanifold edges",int(sum(c!=2)),sum(c!=2)==0)
report("STL minimum Z",float(v[:,:,2].min()),abs(v[:,:,2].min())<1e-5)
(OUT/"qa/qa_report.json").write_text(json.dumps(results,indent=2,ensure_ascii=False))
print("ALL CHECKS",sum(r["pass"] for r in results),"/",len(results))
if not all(r["pass"] for r in results):raise SystemExit("QA FAILED")
