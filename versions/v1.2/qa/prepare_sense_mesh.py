"""Use the manufacturer 2023 Sense STEP downloaded separately; no redistribution."""
import cadquery as cq,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent
s=cq.importers.importStep(str(P/'Seeed Studio XIAO-ESP32-S3-Sense.step')).val()
vs=[];ts=[];ids=[];n=0
for i,sol in enumerate(s.Solids()):
    v,t=sol.tessellate(.025,.1)
    vs.extend([p.toTuple() for p in v]);ts.extend([[j+n for j in k] for k in t]);ids.extend([i]*len(t));n+=len(v)
np.savez(P/'sense_mesh.npz',v=np.array(vs),t=np.array(ts),ids=np.array(ids))
print('Sense mesh',len(vs),len(ts))
