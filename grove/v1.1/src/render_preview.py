"""Render actual case mesh and nominal reference component envelopes in Blender."""
import bpy,numpy as np
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent.parent
D=np.load(P/'qa/preview_mesh.npz');v=D['v'];t=D['t'];cols=D['colors']
COL={"shell":(.83,.74,.57),"red":(.66,.035,.04),"black":(.06,.07,.08),"metal":(.58,.61,.64),"dark":(.10,.10,.11),"yellow":(.85,.68,.1),"white":(.91,.89,.82),"green":(.05,.52,.14)}
M={}
for k,c in COL.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);M[k]=m
def clear():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mesh(n,onlyshell=False):
 mask=(cols=='shell') if onlyshell else np.ones(len(cols),dtype=bool)
 ts=t[mask];ids,inv=np.unique(ts.flatten(),return_inverse=True)
 m=bpy.data.meshes.new(n);m.from_pydata(v[ids].tolist(),[],inv.reshape(-1,3).tolist());m.update()
 obj=bpy.data.objects.new(n,m);bpy.context.collection.objects.link(obj)
 pal=list(M)
 for k in pal:m.materials.append(M[k])
 m.polygons.foreach_set('material_index',np.array([pal.index(c) for c in cols[mask]],dtype=np.int32))
def camera(file,loc,target,scale,w=1100,h=850):
 bpy.ops.object.camera_add(location=loc);cam=bpy.context.object
 cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale
 s=bpy.context.scene;s.camera=cam;s.render.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=(file!="top_empty.png");sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD';s.world.color=(.10,.13,.16)
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=str(P/'preview'/file);bpy.ops.render.render(write_still=True)
clear();mesh('Shell with fitted boards');camera('assembly.png',(-135,-110,165),(33,26,10),122)
clear();mesh('Shell with fitted boards');camera('front.png',(-240,26.5,11),(33,26.5,11),80,1100,700)
clear();mesh('Shell only',True);camera('empty.png',(-120,-110,160),(33,26,10),122)
clear();mesh('Shell only',True);camera('right.png',(33,-240,15),(33,26.5,15),95,1100,700)
clear();mesh('Shell only',True);camera('top_empty.png',(33,26.67,240),(33,26.67,0),95,900,750)
