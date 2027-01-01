"""KIRA v1.37 native Fusion 360 parametric feature builder.
Paste/run inside Fusion's Scripts and Add-ins with embedded RECIPE and TASKS,
or use MCP to supply these variables without file I/O.
All coordinates in mm; Fusion API uses cm.
"""
import adsk.core,adsk.fusion, math, json
C=adsk.core;F=adsk.fusion
P=C.Point3D.create
V=C.Vector3D.create
VAL=C.ValueInput.createByString
# _RECIPE, _EXPECTED and _TASKS are set by launcher or supplied by MCP.
def mat_identity():return [[1.,0.,0.,0.],[0.,1.,0.,0.],[0.,0.,1.,0.],[0.,0.,0.,1.]]
def mult(a,b):return [[sum(a[i][k]*b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
def translate(t):
 m=mat_identity()
 for i in range(3):m[i][3]=t[i]
 return m
def rotate(a,b,deg):
 v=[b[i]-a[i] for i in range(3)];l=math.sqrt(sum(x*x for x in v));x,y,z=[u/l for u in v];t=math.radians(deg);c=math.cos(t);s=math.sin(t);d=1-c
 m=[[c+x*x*d,x*y*d-z*s,x*z*d+y*s,0],[y*x*d+z*s,c+y*y*d,y*z*d-x*s,0],[z*x*d-y*s,z*y*d+x*s,c+z*z*d,0],[0,0,0,1]]
 return mult(translate(a),mult(m,translate([-u for u in a])))
def q(m,x,y,z):
 v=[x,y,z,1];return [sum(m[i][k]*v[k] for k in range(4)) for i in range(3)]
def vec(m):return [m[i][2] for i in range(3)]
def unwrap(n,m):
 while n['op'] in ('translate','rotate'):
  if n['op']=='translate':m=mult(m,translate(n['v']))
  else:m=mult(m,rotate(n['p1'],n['p2'],n['angle']))
  n=n['a']
 return n,m
def flatten(n,m):
 n,m=unwrap(n,m)
 if n['op'] in ('join','cut','intersect'):
  base,steps=flatten(n['a'],m)
  return base,steps+[(n['op'],n['b'],m,n['name'])]
 return (n,m),[]
def get_plane(comp,m,z):
 xyz=q(m,0,0,z);d=vec(m);axis=max(range(3),key=lambda i:abs(d[i]))
 base=[comp.yZConstructionPlane,comp.xZConstructionPlane,comp.xYConstructionPlane][axis]
 norm=base.geometry.normal; signed=xyz[axis]*[norm.x,norm.y,norm.z][axis]
 if abs(signed)<1e-7:return base
 name='PL_'+('XYZ'[axis])+'_'+str(round(xyz[axis],5)).replace('-','m').replace('.','p')
 for p in comp.constructionPlanes:
  if p.name==name:return p
 inp=comp.constructionPlanes.createInput()
 assert inp.setByOffset(base,VAL(f'{signed:.9f} mm')),name
 p=comp.constructionPlanes.add(inp);p.name=name;p.isLightBulbOn=False
 return p
def skp(sk,m,x,y,z):
 a=q(m,x,y,z);return sk.modelToSketchSpace(P(*[u/10 for u in a]))
def sketch_circle(comp,m,z,x,y,r,name):
 plane=get_plane(comp,m,z)
 sk=comp.sketches.add(plane);sk.name=f'SK{comp.sketches.count:03d}_{name}'
 sk.sketchCurves.sketchCircles.addByCenterRadius(skp(sk,m,x,y,z),r/10)
 assert sk.profiles.count==1,(sk.name,sk.profiles.count)
 return sk,plane
def sketch_profile(comp,n,m,name):
 z=n['z0']; plane=get_plane(comp,m,z)
 sk=comp.sketches.add(plane);sk.name=f'SK{comp.sketches.count:03d}_{name}'
 sk.isComputeDeferred=True
 lines=sk.sketchCurves.sketchLines;arcs=sk.sketchCurves.sketchArcs
 def pt(a):return skp(sk,m,a[0],a[1],z)
 def line(a,b):lines.addByTwoPoints(pt(a),pt(b))
 def arc(a,b,c):arcs.addByThreePoints(pt(a),pt(b),pt(c))
 if n['op']=='circle':
  sk.sketchCurves.sketchCircles.addByCenterRadius(pt((n['x'],n['y'])),n['r']/10)
 elif n['op']=='poly':
  pts=n['poly']
  for i,a in enumerate(pts):line(a,pts[(i+1)%len(pts)])
 else:
  cx,cy,w,h,r=[n[k] for k in ['cx','cy','w','h','r']]
  x0,x1=cx-w/2,cx+w/2;y0,y1=cy-h/2,cy+h/2
  if r<1e-7:
   pts=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
   for i,a in enumerate(pts):line(a,pts[(i+1)%4])
  else:
   k=math.sqrt(.5)
   a=(x0+r,y0);b=(x1-r,y0);c=(x1,y0+r);d=(x1,y1-r);e=(x1-r,y1);f=(x0+r,y1);g=(x0,y1-r);h1=(x0,y0+r)
   line(a,b);arc(b,(x1-r+r*k,y0+r-r*k),c)
   line(c,d);arc(d,(x1-r+r*k,y1-r+r*k),e)
   line(e,f);arc(f,(x0+r-r*k,y1-r+r*k),g)
   line(g,h1);arc(h1,(x0+r-r*k,y0+r-r*k),a)
 sk.isComputeDeferred=False
 assert sk.profiles.count==1,(sk.name,sk.profiles.count)
 return sk,plane
def leaf(comp,n,m):
 name=n.get('name','Profile')
 if n['op']=='cone':
  s0,p0=sketch_circle(comp,m,n['z0'],n['x'],n['y'],n['r0'],name+'_Base')
  s1,p1=sketch_circle(comp,m,n['z0']+n['h'],n['x'],n['y'],n['r1'],name+'_Top')
  fs=comp.features.loftFeatures
  li=fs.createInput(F.FeatureOperations.NewBodyFeatureOperation);li.loftSections.add(s0.profiles.item(0));li.loftSections.add(s1.profiles.item(0))
  f=fs.add(li);f.name='LOFT_'+name;s0.isVisible=False;s1.isVisible=False
 else:
  sk,plane=sketch_profile(comp,n,m,name)
  fs=comp.features.extrudeFeatures;inp=fs.createInput(sk.profiles.item(0),F.FeatureOperations.NewBodyFeatureOperation)
  norm=plane.geometry.normal;d=vec(m);dot=sum(a*b for a,b in zip(d,[norm.x,norm.y,norm.z]))
  direction=F.ExtentDirections.PositiveExtentDirection if dot>0 else F.ExtentDirections.NegativeExtentDirection
  extent=F.DistanceExtentDefinition.create(VAL(f"{n['z1']-n['z0']:.9f} mm"))
  inp.setOneSideExtent(extent,direction);f=fs.add(inp);f.name='EX_'+name;sk.isVisible=False
 assert f.bodies.count==1,(f.name,f.bodies.count)
 b=f.bodies.item(0);b.name='Tool_'+name
 return b
def combine(comp,a,b,op,name):
 col=C.ObjectCollection.create();col.add(b)
 fs=comp.features.combineFeatures;inp=fs.createInput(a,col)
 inp.operation={'join':F.FeatureOperations.JoinFeatureOperation,'cut':F.FeatureOperations.CutFeatureOperation,'intersect':F.FeatureOperations.IntersectFeatureOperation}[op]
 inp.isKeepToolBodies=False;inp.isNewComponent=False
 f=fs.add(inp);f.name=op.upper()+'_'+name
 assert f.bodies.count==1,(f.name,f.bodies.count)
 return f.bodies.item(0)
def evaluate(comp,n,m):
 n,m=unwrap(n,m);op=n['op']
 if op in ('join','cut','intersect'):
  a=evaluate(comp,n['a'],m);b=evaluate(comp,n['b'],m);return combine(comp,a,b,op,n['name'])
 return leaf(comp,n,m)
def find_child(comp,name):
 for o in comp.occurrences:
  if o.component.name==name:return o.component
 return None
def child(comp,name):
 c=find_child(comp,name)
 if c:return c
 o=comp.occurrences.addNewComponent(C.Matrix3D.create());c=o.component;c.name=name
 return c
def build_component(root,k,n,maxsteps=None):
 group='01_PRINTABLE_PARTS' if int(k[:2])<=7 else ('02_ELECTRONICS_REFERENCE' if int(k[:2])<=26 else '03_HARDWARE_REFERENCE')
 comp=child(child(root,group),k)
 base,steps=flatten(n,mat_identity());total=len(steps)+1
 attr=comp.attributes.itemByName('KIRA','build_index')
 done=int(attr.value) if attr else 0
 if done==total:
  print('Already completed',k,flush=True);return
 if done==0:
  b=evaluate(comp,*base);done=1;b.name=k
  comp.attributes.add('KIRA','build_index',str(done))
 else:
  assert comp.bRepBodies.count==1,(k,comp.bRepBodies.count)
  b=comp.bRepBodies.item(0)
 limit=min(total,done+maxsteps) if maxsteps else total
 while done<limit:
  op,t,m,label=steps[done-1]
  tool=evaluate(comp,t,m);b=combine(comp,b,tool,op,label);b.name=k;done+=1
  comp.attributes.add('KIRA','build_index',str(done))
  print(k,done,'/',total,label,flush=True)
 assert comp.bRepBodies.count==1,(k,comp.bRepBodies.count)
 if done==total:
  bv=b.volume*1000;exp=_EXPECTED[k]['volume_mm3']
  bb=b.boundingBox;bounds=[bb.minPoint.x*10,bb.maxPoint.x*10,bb.minPoint.y*10,bb.maxPoint.y*10,bb.minPoint.z*10,bb.maxPoint.z*10]
  err=max(abs(a-b) for a,b in zip(bounds,_EXPECTED[k]['bbox_mm']))
  print('CHECK',k,'volume mm3',round(bv,6),'expected',round(exp,6),'delta',round(bv-exp,6),'bbox max delta',round(err,6),'sketches',comp.sketches.count,flush=True)
  assert abs(bv-exp)<.03 and err<.01,(k,bv,exp,err)
 else:print('Partial',k,done,total,flush=True)
def run(_context):
 app=C.Application.get()
 if _START:
  doc=app.documents.add(C.DocumentTypes.FusionDesignDocumentType)
  d=F.Design.cast(app.activeProduct)
  d.designType=F.DesignTypes.ParametricDesignType
  d.rootComponent.attributes.add('KIRA','version','v1.37')
 else:
  d=F.Design.cast(app.activeProduct)
  assert d and d.rootComponent.attributes.itemByName('KIRA','version') and d.rootComponent.attributes.itemByName('KIRA','version').value=='v1.37','Activate KIRA v1.37 first'
 root=d.rootComponent
 nodes=dict(_RECIPE['printed'],**_RECIPE['references'])
 for k,limit in _TASKS:build_component(root,k,nodes[k],limit)
 app.activeViewport.fit()
 print('Timeline',d.timeline.count,'root groups',root.occurrences.count,flush=True)
