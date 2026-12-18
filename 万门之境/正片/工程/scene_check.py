"""Update embedded index and verify linked motion and packed media."""
from pathlib import Path
import bpy,sys,json,math
from mathutils import Vector
R=Path(bpy.data.filepath).resolve().parent.parent
s=bpy.context.scene
assert s.frame_end==432
assert len([o for o in s.objects if o.type=='MESH' and (o.name.startswith('D ') or o.name.startswith('147   |'))])==1393
assert all(i.packed_file for i in bpy.data.images if i.type=='IMAGE' and i.source=='FILE')
assert all(all(k.is_valid for k in m.node_tree.links) for m in bpy.data.materials if m.node_tree)
rig=bpy.data.objects['147・悬架'];pin=bpy.data.objects['147・左合页']
o=next(o for o in s.objects if o.name.startswith('147   |'))
report={'物体':len(s.objects),'贴图':[(i.name,i.packed_file.size) for i in bpy.data.images if i.packed_file],'接力门':int(s['回响数量']),'合页':[]}
for f in [1,87,120,121,170,190,215,233,251,269,308,345,385,416,432]:
 s.frame_set(f)
 drift=((o.matrix_world@Vector((-.509,0,0)))-pin.matrix_world.translation).length
 assert drift<.00001
 report['合页'].append(dict(frame=f,angle_deg=round(math.degrees(pin.rotation_euler.z),4),drift_m=drift))
s.frame_set(1)
if 'publish_index' in sys.argv:
 bpy.context.preferences.filepaths.save_version=0
 for t in list(bpy.data.texts):
  if t.name in ('开场 | 使用说明','147 | 雷雨工作流'):bpy.data.texts.remove(t)
 t=bpy.data.texts.get('00  |  正片复现说明') or bpy.data.texts.new('00  |  正片复现说明')
 t.clear();t.write((R/'制作说明.md').read_text())
 bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True,relative_remap=False)
(R/'审片/场景核验.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
print('RESULT',len(s.objects),report['贴图'],report['接力门'],max(i['drift_m'] for i in report['合页']))
