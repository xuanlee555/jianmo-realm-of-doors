"""Inspect the open project without editing the saved file. Produces a camera and geometry log."""
from pathlib import Path
import bpy,json,numpy as np,sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
root=Path(bpy.data.filepath).resolve().parent.parent
view=bpy.context.view_layer
A=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('A'))
B=bpy.data.objects[s['移动摄影机']]
assert len([o for o in s.objects if o.type=='CAMERA'])==2
protos={}
for o in s.objects:
 if o.type=='MESH':
  assert o.matrix_world.determinant()>0 and len(o.data.polygons)>0
  if o.data not in protos:protos[o.data]=o
def inspect(me):
 a=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',a)
 assert np.isfinite(a).all()
 assert all(m and all(l.is_valid for l in m.node_tree.links) for m in me.materials)
 return len(me.vertices),len(me.polygons)
geometry=[inspect(me) for me in protos]
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.type=='IMAGE')
counts={c.name:len(c.objects) for c in s.collection.children}
doors=[o for o in s.objects if o.type=='MESH' and o.name.startswith('D ')]
assert len(doors)==s['门数']
stats=dict(blender=bpy.app.version_string,engine=s.render.engine,objects=len(s.objects),meshes=len(protos),master_verts=sum(a for a,b in geometry),master_faces=sum(b for a,b in geometry),doors=len(doors),animated_doors=sum(o.animation_data is not None for o in doors),door_meshes=len({o.data for o in doors}),collections=counts,images=[i.filepath for i in bpy.data.images if i.packed_file],A_frame_1={},B={})
def project(cam,v,w,h):
 p=world_to_camera_view(s,cam,Vector(v))
 return [round(p.x*w,2),round((1-p.y)*h,2)]
s.frame_set(1);view.update()
for label,p in {'horizon':(0,100000,0),'torii_top_left':(-25.36,175,64.67),'torii_top_mid':(0,175,62.04),'roof_mid':(0,104,9.35),'field':(0,105.3,0),'flood':(-37.49,48.5,9.19)}.items():
 stats['A_frame_1'][label]=project(A,p,1456,716)
near=next(o for o in doors if o.name.startswith('D 0000'))
grass=next(o for o in s.objects if o.name.startswith('风场'))
for f in (1,13,25,37,48,72,96):
 s.frame_set(f);view.update()
 stats['B'][f]={'camera_m':[round(a,4) for a in B.location],'near_center':project(B,near.matrix_world.translation,1280,630),'near_bottom':project(B,near.matrix_world@Vector((0,0,-1.074)),1280,630),'torii_top_mid':project(B,(0,175,62.04),1280,630),'wind':[round(k.value,3) for k in grass.data.shape_keys.key_blocks[1:]]}
assert abs(stats['B'][1]['near_center'][0]-stats['B'][96]['near_center'][0])>70
assert abs(stats['B'][1]['torii_top_mid'][0]-stats['B'][96]['torii_top_mid'][0])<15
print('RESULT',json.dumps(stats,ensure_ascii=False))
(root/'检查/工程核对.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False))
