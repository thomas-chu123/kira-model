import cadquery as cq,numpy as np
s=cq.importers.importStep('xiao.step').val().Solids()
v=[];f=[];ids=[]
for i,ss in enumerate(s):
 b=ss.BoundingBox()
 # export all meaningful solids only; tiny tracks not needed.
 if ss.Volume()<.01:continue
 vs,fs=ss.tessellate(.1)
 vs=np.array([p.toTuple() for p in vs]);fs=np.array(fs)
 v.append(vs);f.append(fs+sum(len(a) for a in v[:-1]));ids.extend([i]*len(fs))
np.savez('board_step_mesh.npz',v=np.concatenate(v),t=np.concatenate(f),ids=ids)
print(len(ids))
