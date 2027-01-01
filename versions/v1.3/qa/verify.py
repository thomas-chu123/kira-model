"""Run: blender -b -P qa/verify.py -- /path/to/board_step_mesh.npz"""
import numpy as np,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
P=Path(__file__).resolve().parent
def tree(v,t):return BVHTree.FromPolygons([Vector(p) for p in v],t.tolist(),all_triangles=True)
trees={}
for name in ['body','lid','button0','button1','button2']:
 d=np.load(P/(name+'.npz'));trees[name]=tree(d['v'],d['t'])
q=np.load(sys.argv[sys.argv.index('--')+1]);v=q['v'];bv=np.c_[v[:,1]-23.35,-v[:,0],v[:,2]+4.485];mask=~np.isin(q['ids'],[2,3]);ids=q['ids'][mask];bt=tree(bv,q['t'][mask])
for n,t in trees.items():
 a=t.overlap(bt);print('official rigid STEP surface intersections',n,len(a),Counter(int(ids[b]) for _,b in a).most_common(12),flush=True)
# Test board insertion from rear with buttons preinstalled at rest, unplugged reference flexible leads.
d=np.load(P/'body.npz');cv,ct=d['v'],d['t'];bad=[]
path=[(-1.4,.7,z) for z in np.arange(44,2.49,-.5)]+[(-1.4,.7,2.2)]+[(-1.4*(1-t),.7*(1-t),2.2) for t in np.linspace(0,1,9)]+[(0,0,z) for z in np.linspace(2.2,0,12)]
for shift in path:
 a=tree(cv-np.array(shift),ct).overlap(bt)
 # Check installed button interference separately; report in addition to shell.
 for bn in ['button0','button1','button2']:
  b=np.load(P/(bn+'.npz')); aa=tree(b['v']-np.array(shift),b['t']).overlap(bt)
  if aa:bad.append((bn,tuple(round(float(x),2) for x in shift),len(aa),Counter(int(ids[j]) for _,j in aa).most_common(3)))
 if a:bad.append((tuple(round(float(x),2) for x in shift),len(a),Counter(int(ids[b]) for _,b in a).most_common(3)))
print('PCB insertion path',len(path),'overlaps',len(bad),bad[:15],flush=True)
# Port access at connector envelope; verify outward rays from face to exterior.
def hit(pt,d,l=100,n='body'):return trees[n].ray_cast(Vector(pt),Vector(d),l)[0] is not None
for name,x,sgn,zc,w,h in [('USB-C',24.746,1,8.375,8.94,4.16),('Grove',-23.05,-1,8.68,12,5.2)]:
 rays=[hit((x,y,zc+z),(sgn,0,0)) for y in np.linspace(-w/2,w/2,9) for z in np.linspace(-h/2,h/2,9)]
 print(name,'blocked',sum(rays),'of',len(rays),flush=True)
for name,x,yy,z in [('USR3',-15.05,13.06,7.55),('power slider',-7.35,13.66,6.75)]:
 rays=[hit((x+dx,yy,z+dz),(0,1,0)) for dx in [-.5,0,.5] for dz in [-.5,0,.5]]
 print(name,'blocked shell rays',sum(rays),'of',len(rays),flush=True)
for f in sorted((P.parent/'stl').glob('*.stl')):
 a=np.fromfile(f,offset=84,dtype=[('n','<f4',(3,)),('v','<f4',(3,3)),('attr','<u2')]);vs=a['v'].astype(float)
 area=np.linalg.norm(np.cross(vs[:,1]-vs[:,0],vs[:,2]-vs[:,0]),axis=1)
 verts,inv=np.unique(np.round(vs.reshape(-1,3),4),axis=0,return_inverse=True);tri=inv.reshape(-1,3)
 e=np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1);_,c=np.unique(e,axis=0,return_counts=True)
 print(f.name,'faces',len(a),'degenerate',sum(area<1e-10),'nonmanifold',sum(c!=2),'min z',vs[:,:,2].min(),flush=True)
