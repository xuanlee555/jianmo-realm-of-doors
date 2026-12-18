"""Render selected continuous frame ranges with safe resume. Modes: 121 432, poster 407, patch 310 348."""
import bpy,sys,json,time,os
from pathlib import Path
s=bpy.context.scene;R=Path(bpy.data.filepath).resolve().parent.parent
params=sys.argv[sys.argv.index('--')+1:]
if sys.platform=='darwin':
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='METAL';pref.refresh_devices()
 for d in pref.devices:d.use=d.type=='METAL'
 if any(d.use for d in pref.devices):s.cycles.device='GPU'
assert s.frame_end==432 and s.camera.name.startswith('C') and all(i.packed_file for i in bpy.data.images if i.type=='IMAGE' and i.source=='FILE')
s.render.use_persistent_data=True;s.render.image_settings.compression=9
out=R/'缓存/底片';out.mkdir(exist_ok=True,parents=True)
print('LOADED',s.camera.name,s.cycles.device,len(s.objects),flush=True)
if params[0]=='poster':
 s.frame_set(int(params[1]));s.cycles.samples=32;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.021
 s.render.resolution_x=3200;s.render.resolution_y=1575;s.render.image_settings.color_depth='16'
 s.render.filepath=str(R/'母版/无字主图_底片.png');bpy.ops.render.render(write_still=True)
else:
 patch=params[0]=='patch'
 if patch:params=params[1:]
 for f in range(int(params[0]),int(params[1])+1):
  p=out/f'{f:04}.png'
  if not patch and p.exists() and p.stat().st_size>160000:continue
  s.frame_set(f);s.render.filepath=str(p)
  s.cycles.samples=(14 if f<=33 or f in [86,87,88,89] else 9) if f<=120 else (10 if patch else 7)
  t=time.monotonic();bpy.ops.render.render(write_still=True)
  print('SHOT',f,round(time.monotonic()-t,3),flush=True)
print('RESULT',params)
