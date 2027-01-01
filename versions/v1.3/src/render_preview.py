# Blender: blender -b -P src/render_preview.py -- /path/to/board_step_mesh.npz
import bpy, numpy as np, sys
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parents[1]; Q=P/'qa'; H=40.5
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
COL={'body':(.78,.67,.48),'lid':(.13,.16,.18),'button':(.12,.14,.16),'board':(.02,.24,.12),'screen':(.015,.07,.1),'metal':(.64,.66,.69),'battery':(.84,.64,.22),'amp':(.30,.09,.36),'speaker':(.18,.2,.23)}
def mesh(name,v,t,color,shift=(0,0,0)):
 v=np.array(v).copy();v[:,2]=H-v[:,2];v+=shift
 m=bpy.data.meshes.new(name);m.from_pydata(v.tolist(),[],np.array(t)[:,[0,2,1]].tolist());m.update()
 o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);o.color=(*COL[color],1);return o
def part(name,color,shift=(0,0,0)):
 d=np.load(Q/(name+'.npz'));return mesh(name,d['v'],d['t'],color,shift)
def cube(name,c,dim,color):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(c[0],c[1],H-c[2]));o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.color=(*COL[color],1);return o
def cam(loc,target,scale,out):
 sc=bpy.context.scene
 bpy.ops.object.camera_add(location=loc);c=bpy.context.object;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=scale;sc.camera=c
 sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=1400;sc.render.resolution_y=1100;sc.render.resolution_percentage=100
 sh=sc.display.shading;sh.light='STUDIO';sh.color_type='OBJECT';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD';sc.world.color=(.15,.18,.22)
 sc.render.filepath=str(P/'preview'/out);bpy.ops.render.render(write_still=True)
body=part('body','body')
lid=part('lid','lid')
for i in range(3):part('button'+str(i),'button')
q=np.load(sys.argv[sys.argv.index('--')+1]);v=q['v'];v=np.c_[v[:,1]-23.35,-v[:,0],v[:,2]+4.485];ids=q['ids']
for name,select in [('board',~np.isin(ids,[2,3,1170,1171,1172,1018,10])),('screen',np.isin(ids,[1170,1171,1172])),('metal',np.isin(ids,[1018,10]))]:
 mesh(name,v,q['t'][select],name)
cam((-75,85,105),(0,-2,20),98,'01_front.png')
# open rear shows assembly envelopes 
lid.hide_render=True
cube('battery nominal',(0,-18.15,19.7),(50,5.2,34),'battery')
cube('amplifier nominal',(13.8,-2.3,20.8),(22,22,12),'amp')
cube('speaker nominal',(9.8,-3.1,33.3),(30,20,5.8),'speaker')
cam((62,78,-78),(0,-3,20),100,'02_rear_open.png')
lid.hide_render=False
cam((62,78,-78),(0,-3,20),100,'03_rear_closed.png')
