"""Replay the same feature recipe to open neutral CAD files, preserving printed v1.36 geometry."""
from pathlib import Path
import json, math, cadquery as cq
import numpy as np
import lib3mf as l
P=Path(__file__).resolve().parents[1]
R=json.loads((P/'src/feature_recipe.json').read_text())
def evaln(n):
 op=n['op']
 if op=='rr':
  q=cq.Workplane('XY').workplane(offset=n['z0']).center(n['cx'],n['cy']).rect(n['w'],n['h']).extrude(n['z1']-n['z0'])
  if n['r']:q=q.edges('|Z').fillet(n['r'])
  return q.val()
 if op=='circle':return cq.Solid.makeCylinder(n['r'],n['z1']-n['z0'],cq.Vector(n['x'],n['y'],n['z0']))
 if op=='cone':return cq.Solid.makeCone(n['r0'],n['r1'],n['h'],cq.Vector(n['x'],n['y'],n['z0']))
 if op=='poly':return cq.Workplane('XY').workplane(offset=n['z0']).polyline(n['poly']).close().extrude(n['z1']-n['z0']).val()
 a=evaln(n['a'])
 if op=='rotate':return a.rotate(n['p1'],n['p2'],n['angle'])
 if op=='translate':return a.translate(n['v'])
 b=evaln(n['b'])
 return {'join':a.fuse,'cut':a.cut,'intersect':a.intersect}[op](b)
names={'01_Housing':'Housing','02_Back_Lid':'Back_Lid','03_USR1_Button':'USR1','04_USR2_Button':'USR2','05_USR3_Button':'USR3','06_Electronics_Carrier':'Electronics_Carrier','07_PCB_Clamp':'PCB_Third_Screw_Clamp'}
P0=Path(__file__).resolve().parents[4]/'kira-v136/versions/v1.36'
old=cq.importers.importStep(str(P0/'step/KIRA_v1.36_full_assembly.step')).val().Solids() if (P0/'step/KIRA_v1.36_full_assembly.step').exists() else cq.importers.importStep(str(P/'reference/KIRA_v1.36_full_assembly.step')).val().Solids()
print('Old reference solids:',len(old),flush=True)
shapes={}
for k,n in R['printed'].items():
 s=evaln(n).clean()
 assert s.isValid() and len(s.Solids())==1,k
 # find closest solid via exact old bbox and volume, then symmetric volume comparison
 def bb(s):
  b=s.BoundingBox();return np.array([b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax])
 t=min(old,key=lambda t:np.sum(abs(bb(t)-bb(s)))+abs(t.Volume()-s.Volume())/100)
 delta=s.cut(t).Volume()+t.cut(s).Volume()
 print('Printed exact check',k,'delta volume mm3',round(delta,9),'bbox delta',round(float(np.max(abs(bb(t)-bb(s)))),7),flush=True)
 assert delta<1e-4,(k,delta)
 shapes[k]=s
for k,n in sorted(R['references'].items()):
 s=evaln(n).clean()
 assert s.isValid() and len(s.Solids())==1,(k,len(s.Solids()))
 shapes[k]=s
 print('Reference',k,'volume',round(s.Volume(),4),flush=True)
def color(k):
 idx=int(k[:2])
 if idx in [2,3,4,5]:return (0.13,.14,.16)
 if idx<=7:return (.83,.74,.57)
 if idx==8:return (.08,.28,.19)
 if idx==9:return (.10,.11,.13)
 if idx in [10,12,13,14,15,16,17,18,19,20,21,22,23]:return (.12,.23,.37)
 if idx==24:return (.83,.74,.50)
 if idx==25:return (.16,.17,.19)
 if idx==26:return (.46,.18,.57)
 return (.67,.68,.70)
def ground(s):return s.translate((0,0,-s.BoundingBox().zmin))
def print_orient(k,s):
 idx=int(k[:2])
 if idx==2:s=s.rotate((0,0,0),(1,0,0),180)
 elif idx==5:s=s.rotate((0,0,0),(1,0,0),-90)
 elif idx==7:s=s.rotate((0,0,0),(1,0,0),180)
 return ground(s)
for folder in ['step/individual','stl/printable','stl/reference_DO_NOT_PRINT','3mf/individual_printable','3mf/individual_reference_DO_NOT_PRINT']:
 (P/folder).mkdir(parents=True,exist_ok=True)
A=cq.Assembly(name='KIRA_v1_38_component_assembly')
for k,s in shapes.items():
 A.add(s,name=k,color=cq.Color(*color(k)))
 cq.exporters.export(s,str(P/'step/individual'/(k+'.step')))
 printable=k in R['printed']
 out=print_orient(k,s) if printable else s
 folder='printable' if printable else 'reference_DO_NOT_PRINT'
 cq.exporters.export(out,str(P/'stl'/folder/(k+'.stl')),tolerance=.03,angularTolerance=.1)
A.save(str(P/'step/KIRA_v1.38_component_assembly.step'))
cq.exporters.export(cq.Compound.makeCompound(list(shapes.values())),str(P/'stl/KIRA_v1.38_component_assembly_REFERENCE_ONLY.stl'),tolerance=.03,angularTolerance=.1)
# 3MF independent objects, no slicing profile. Print plate coords consistent with validated v1.36.
def pack(path,parts,layout=None):
 w=l.Wrapper();m=w.CreateModel();m.SetUnit(l.ModelUnit.MilliMeter)
 mat=m.AddBaseMaterialGroup();count=0
 for k,s in parts.items():
  c=l.Color();c.Red,c.Green,c.Blue,c.Alpha=(*[round(255*x) for x in color(k)],255)
  idx=mat.AddMaterial(k,c)
  v,t=s.tessellate(.025,.1)
  v=np.array([p.toTuple() for p in v]);t=np.array(t)
  # Deduplicate vertices (OCC tessellation repeats faces' boundaries).
  v,inv=np.unique(np.round(v,5),axis=0,return_inverse=True)
  t=inv[t];valid=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)>1e-10
  t=t[valid]
  if layout is not None:v-=v.min(axis=0)
  vol=np.einsum('ij,ij->i',v[t[:,0]],np.cross(v[t[:,1]],v[t[:,2]])).sum()/6
  if vol<0:t=t[:,[0,2,1]]
  vs=[];ts=[]
  for xyz in v:
   obj=l.Position();obj.Coordinates[:]=xyz;vs.append(obj)
  for fi in t:
   obj=l.Triangle();obj.Indices[:]=fi;ts.append(obj)
  o=m.AddMeshObject();o.SetName(k);o.SetGeometry(vs,ts);o.SetObjectLevelProperty(mat.GetResourceID(),idx)
  assert o.IsManifoldAndOriented(),(str(path),k)
  x,y,z=layout.get(k,(0,0,0)) if layout is not None else (0,0,0)
  xf=w.GetIdentityTransform();xf.Fields[3][:]=(x,y,z);m.AddBuildItem(o,xf);count+=1
 m.QueryWriter('3mf').WriteToFile(str(path))
 q=w.CreateModel();q.QueryReader('3mf').ReadFromFile(str(path))
 it=q.GetBuildItems();c=0
 while it.MoveNext():c+=1
 assert c==count
 print('3MF',path.name,'objects',count,flush=True)
printparts={k:print_orient(k,s) for k,s in shapes.items() if k in R['printed']}
locs=[(56,80,0),(138,80,0),(105,141,0),(120,141,0),(135,141,0),(56,139,0),(151,141,0)]
pack(P/'3mf/KIRA_v1.38_P2S_PRINT_all_parts.3mf',printparts,dict(zip(printparts,locs)))
pack(P/'3mf/KIRA_v1.38_assembly_REFERENCE_ONLY_DO_NOT_PRINT.3mf',shapes)
for k,s in shapes.items():
 flag=k in printparts; folder='individual_printable' if flag else 'individual_reference_DO_NOT_PRINT'
 pack(P/'3mf'/folder/(k+'.3mf'),{k:printparts[k] if flag else s},{k:(0,0,0)} if flag else None)
print('PASS',len(shapes),'components',len(printparts),'printable',flush=True)
