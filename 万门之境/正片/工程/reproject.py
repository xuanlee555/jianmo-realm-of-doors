"""Re-project door occluders and sample an updated C camera from a saved shot. Does not save scene edits."""
import bpy,numpy as np
from mathutils import Vector
from pathlib import Path
R=ROOT=Path(__file__).resolve().parent.parent
s=bpy.context.scene
cam=s.camera
hero=next(o for o in s.objects if o.name.startswith('147   |'))
doors=[o for o in s.objects if o.type=='MESH' and (o.name.startswith('D ') or o==hero)]
assert len(doors)==1393 and s.frame_end==432
def interp(t,points):
 x=[p[0] for p in points];y=[p[1] for p in points]
 if t<=x[0]:return y[0]
 if t>=x[-1]:return y[-1]
 j=next(j for j in range(len(x)-1) if x[j]<=t<x[j+1])
 def slope(i):
  if i<=0 or i>=len(x)-1:return 0
  a=(y[i]-y[i-1])/(x[i]-x[i-1]);b=(y[i+1]-y[i])/(x[i+1]-x[i])
  return 0 if a*b<=0 else 2*a*b/(a+b)
 dt=x[j+1]-x[j];p=(t-x[j])/dt
 return y[j]+(y[j+1]-y[j])*(3-2*p)*p*p+dt*p*(1-p)*(slope(j)*(1-p)-slope(j+1)*p)

burst=[(1,0),(14,0),(17,.045),(20,.067),(23,.012),(34,0),(70,0),(77,.022),(82,.082),(85,.13),(86,.43),(87,1),(88,.67),(89,.39),(91,.25),(94,.14),(97,.05),(103,.018),(110,.003),(120,0)]

def metadata():
 rec=[]
 for j in range(1,433):
  s.frame_set(j)
  v=cam.matrix_world.inverted()
  rec.append([j,cam.data.lens,cam.data.dof.focus_distance,cam.data.dof.aperture_fstop,interp(j,burst),*list(cam.location),*list(hero.matrix_world.translation),*list(hero.matrix_world.to_3x3()@Vector((0,-1,0))),*[n for row in v for n in row]])
 (ROOT/'工程/镜头轨迹.txt').write_text(''.join(' '.join(map(str,row))+'\n' for row in rec))
 s.frame_set(1)
metadata()

import json
if True:
 # Project world-space door hulls for depth sorting the post rain.
 stats=[]
 with (R/'工程/门面遮挡.bin').open('wb') as out:
  local=np.array([[-.49,-.062,-1.073,1],[.49,-.062,-1.073,1],[.49,-.062,1.073,1],[-.49,-.062,1.073,1]],dtype=float)
  out.write(np.array([len(doors),432],dtype='<i4').tobytes())
  for f in range(1,433):
   s.frame_set(f)
   view=np.array(cam.matrix_world.inverted())
   matrices=np.asarray([list(map(tuple,o.matrix_world)) for o in doors],dtype=float)
   v=(view@matrices@local.T).transpose(0,2,1)
   d=np.maximum(-v[:,:,2],.007);foc=cam.data.lens*1280/36
   screen=np.stack([640+foc*v[:,:,0]/d,315-foc*v[:,:,1]/d,1/d],axis=2)
   out.write(screen.astype('<f4').tobytes())
   stats.append([f,*list(cam.location),*list(cam.rotation_euler),cam.data.lens,cam.data.dof.focus_distance])
 (R/'审片/相机.json').write_text(json.dumps(stats))
 s.frame_set(1)

print("RESULT",len(stats))
