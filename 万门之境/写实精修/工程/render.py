import bpy,sys,time,json
from pathlib import Path
s=bpy.context.scene;R=Path(bpy.data.filepath).resolve().parent.parent
if sys.platform=='darwin':
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='METAL';pref.refresh_devices()
 for d in pref.devices:d.use=d.type=='METAL'
 if any(d.use for d in pref.devices):s.cycles.device='GPU'
assert s.frame_end==120 and s.camera.name.startswith('C') and all(i.packed_file for i in bpy.data.images if i.type=='IMAGE' and i.source=='FILE')
s.render.use_persistent_data=True;s.render.image_settings.compression=10
print(s.name,s.camera.name,s.cycles.device,flush=True)
out=R/'缓存/晴';out.mkdir(exist_ok=True,parents=True)
critical=[1,16,23,45,63,74,86,87,90,100,120]
for f in critical+[f for f in range(1,121) if f not in critical]:
 p=out/f'{f:03}.png'
 if p.is_file() and p.stat().st_size>250000:continue
 s.frame_set(f);s.render.filepath=str(p);s.cycles.samples=14 if f<=33 or f in [86,87,88,89] else 9
 t=time.monotonic();bpy.ops.render.render(write_still=True)
 print('SHOT',f,round(time.monotonic()-t,3),flush=True)
print('RESULT',json.dumps({'film':120,'format':'1280x630'}))
