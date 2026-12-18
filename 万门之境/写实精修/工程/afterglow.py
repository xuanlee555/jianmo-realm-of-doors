"""Let late lightning disappear additively into the clouds as the return stroke dies."""
import bpy
from pathlib import Path
def glow():
 for m in bpy.data.materials:
  if not m.name.startswith('离子弧'):continue
  nt=m.node_tree
  if nt.nodes.get('尾光'):continue
  output=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
  bs=nt.nodes.get('Principled BSDF')
  add=nt.nodes.new('ShaderNodeAddShader');add.name='尾光';add.location=(368,480)
  trans=nt.nodes.new('ShaderNodeBsdfTransparent');trans.location=(106,634)
  output.location=(645,382)
  nt.links.new(trans.outputs[0],add.inputs[0]);nt.links.new(bs.outputs[0],add.inputs[1]);nt.links.new(add.outputs[0],output.inputs[0])
  for f,g in [(1,0),(89,0),(90,.836),(91,.975),(92,1),(120,1)]:
   trans.inputs[0].default_value=(g,g,g,1)
   trans.inputs[0].keyframe_insert('default_value',frame=f)
glow()
if 'patch_only' in __import__('sys').argv:
 s=bpy.context.scene;s.frame_set(1)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True,relative_remap=False)
 print('RESULT','afterglow')
