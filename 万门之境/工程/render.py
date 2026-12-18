"""Render an opened .blend. Modes: proof (frames 1/48/96), film, still."""
import bpy,sys,json,os,time
from pathlib import Path
s=bpy.context.scene;root=Path(bpy.data.filepath).resolve().parent.parent
task=sys.argv[sys.argv.index('--')+1]
folder=root/'临时'/'frames';folder.mkdir(exist_ok=True,parents=True)
(root/'样片').mkdir(exist_ok=True)
s.cycles.device='CPU'
if sys.platform=='darwin':
 pref=bpy.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='METAL';pref.refresh_devices()
 for d in pref.devices:d.use=d.type=='METAL'
 if any(d.use for d in pref.devices):s.cycles.device='GPU'
print('SCENE',s.name,s['门数'],len(s.objects),s.cycles.device,flush=True)
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.type=='IMAGE')
print('TEXTURES',[(i.filepath,i.packed_file.size) for i in bpy.data.images if i.packed_file],flush=True)
s.render.use_persistent_data=True
s.render.image_settings.color_mode='RGB'
if task=='still':
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('A'))
 s.frame_set(1)
 s.render.image_settings.color_depth='16';s.render.image_settings.file_format='PNG'
 s.render.filepath=str(root/'样片/万门之境_横版定帧.png')
 bpy.ops.render.render(write_still=True)
 s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='32';s.render.image_settings.exr_codec='ZIP'
 bpy.data.images['Render Result'].save_render(str(root/'工程/定帧_线性.exr'),scene=s)
else:
 s.camera=bpy.data.objects[s['移动摄影机']]
 s.render.resolution_x=1280;s.render.resolution_y=630
 s.cycles.samples=8;s.cycles.use_adaptive_sampling=False
 s.render.image_settings.compression=9
 check=[1,48,96]
 order=check+([j for j in range(1,97) if j not in check] if task=='film' else [])
 for f in order:
  p=folder/('frame_%04d.png'%f)
  if task=='film' and p.is_file() and p.stat().st_size>100000:continue
  t=time.monotonic();s.frame_set(f);s.render.filepath=str(p)
  bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.monotonic()-t,2),flush=True)
print('RESULT',json.dumps(dict(job=task,camera=s.camera.name,samples=s.cycles.samples)))
