import bpy,numpy as np,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
Q=Path(__file__).resolve().parent
P=Q.parent/'src'
def tree(v,t):return BVHTree.FromPolygons([Vector(p) for p in v],t.tolist(),all_triangles=True)
trees={}
for n in ['body','lid']:
 d=np.load(P/(n+'_assembled.npz'));trees[n]=tree(d['v'],d['t'])
board=np.load(Q/'board_step_mesh.npz');v=board['v'];bv=np.c_[v[:,1]-23.35,v[:,0],v[:,2]+4.485];bt=tree(bv,board['t'])
for n,t in trees.items():
 a=t.overlap(bt);print('manufacturer STEP surface intersections',n,len(a),Counter(int(board['ids'][b]) for _,b in a).most_common(20),'rigid',sum(int(board['ids'][b]) not in [2,3] for _,b in a),flush=True)
def hit(p,d,l=100,board=False):
 res={}
 for n,t in list(trees.items())+([('pcb',bt)] if board else []):
  h,*_=t.ray_cast(Vector(p),Vector(d),l)
  if h is not None:res[n]=[round(k,3) for k in h]
 return res
for label,start,d,y,z,w,h in [('USB-C',24.75,1,0,8.38,14,9),('Grove',-23.06,-1,0,8.68,15.5,9)]:
 blocked=[]
 for a in np.linspace(-w/2,w/2,11):
  for b in np.linspace(-h/2,h/2,9):
   k=hit((start,y+a,z+b),(d,0,0))
   if k:blocked.append(k)
 print(label,'blocked',len(blocked),'/99',blocked[:2],flush=True)
for name,x,y,rad in [('SW2',-14.35,7,1),('SW3',-14.35,-7,1),('Mic',-14.35,0,.7)]:
 b=[hit((x+dx,y+dy,4.5),(0,0,-1)) for dx in [-rad,0,rad] for dy in [-rad,0,rad]]
 print(name,'blocked',sum(bool(i) for i in b),'/9',flush=True)
for name,x,yy,z in [('SW4',-15.05,-13.05,7.6),('SW1',-7.35,-13.65,6.6)]:
 b=[hit((x+dx,yy,z+dz),(0,-1,0)) for dx in [-.6,0,.6] for dz in [-.6,0,.6]]
 print(name,'blocked',sum(bool(i) for i in b),'/9',flush=True)
for y in [-5.82,5.9]:
 for n,x,z in [('LED',19.345,7.75),('XIAO mini button',21.568,7.68)]:
  start=np.array([x,y,z]);end=np.array([29,y,10.5]);dv=end-start
  print(n,y,'side view',hit(start,dv,np.linalg.norm(dv),True),flush=True)
# Verify mesh manifoldness / winding / min z.
for f in sorted((P/'models').glob('*.stl')):
 a=np.fromfile(f,offset=84,dtype=[('n','<f4',(3,)),('v','<f4',(3,3)),('attr','<u2')]);vs=a['v'].astype(float)
 area=np.linalg.norm(np.cross(vs[:,1]-vs[:,0],vs[:,2]-vs[:,0]),axis=1)
 verts,inv=np.unique(np.round(vs.reshape(-1,3),4),axis=0,return_inverse=True);tri=inv.reshape(-1,3)
 e=np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1);_,c=np.unique(e,axis=0,return_counts=True)
 print(f.name,'faces',len(a),'zero area',sum(area<1e-10),'nonmanifold edges',sum(c!=2),'min print z',vs[:,:,2].min(),flush=True)
d=np.load(P/'body_assembled.npz');cv,ct=d['v'],d['t']
# Shift PCB -1.4x,-1y for insertion through rail shelves. Recenter at z+2.2 before final descent.
# Treat flexible JST leads as unplugged; all rigid STEP geometry kept.
rigid=np.logical_not(np.isin(board['ids'],[2,3]))
rigid_bt=tree(bv,board['t'][rigid]);bad=[]
path=[(-1.4,-.7,z) for z in np.arange(44,2.49,-.5)]+[(-1.4,-.7,2.2)]+[(-1.4*(1-t),-.7*(1-t),2.2) for t in np.linspace(0,1,9)]+[(0,0,z) for z in np.linspace(2.2,0,12)]
for shift in path:
 t=tree(cv-np.array(shift),ct)
 a=t.overlap(rigid_bt)
 if a:bad.append((tuple(round(float(x),2) for x in shift),len(a)))
print('PCB insertion sampled path',len(path),'samples, overlaps',len(bad),bad[:15],flush=True)
