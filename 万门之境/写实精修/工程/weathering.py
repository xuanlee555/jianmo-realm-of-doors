"""Realism / 147. Run on 雷雨版/工程/147_雷雨.blend. Motion and timings preserved."""
import bpy,sys,math,numpy as np,random,json
from math import pi,cos,sin,radians,sqrt,exp
from pathlib import Path
from mathutils import Euler,Vector,Matrix
R=Path(__file__).resolve().parent.parent
mode=sys.argv[sys.argv.index('--')+1]
s=bpy.context.scene;s.frame_set(1);cam=s.camera
bpy.context.preferences.filepaths.save_version=0
core=(R.parent/'工程/build.py').read_text()
exec(core[core.index('def col('):core.index('def render(')])
exec(core[core.index('def node('):core.index('def patina(')])
p=(R.parent/'雷雨版/工程/pressure.py').read_text()
hero=next(o for o in s.objects if o.name.startswith('147   |'))
knob=next(o for o in s.objects if '铜执手' in o.name)
wet=next(m for m in bpy.data.materials if m.name.startswith('雨水'))
col('14   Runoff  |  水道 · 积液 · 磨痕')
exec(p[p.index('def key('):p.index('def damp(')])
exec(p[p.index('def bead('):p.index('R=random.Random(461)')])
exec(p[p.index('def interp('):p.index('for f in range(1,122,2)')])
def param(nt,v,factor,x,y):
 n=node(nt,'VectorMath',x,y,operation='MULTIPLY');into(nt,v,n.inputs[0]);n.inputs[1].default_value=factor;return n.outputs[0]
def socket(nt,bs,k,v):into(nt,v,bs.inputs[k])
aged=shader('握痕  |  铜绿与抛亮带',(.37,.21,.066),.23,.91)
nt=aged.node_tree;bs=nt.nodes.get('Principled BSDF');co=node(nt,'TexCoord',-2020,246).outputs['Object']
sep=node(nt,'SeparateXYZ',-1730,629);into(nt,co,sep.inputs[0])
r=calc(nt,-1510,644,'ABSOLUTE',calc(nt,-1730,867,'ADD',sep.outputs[1],.151),0)
pit=noise(nt,-1700,160,co,65,6,.709,.345)
scratch=noise(nt,-1410,-291,param(nt,co,(36,1824,37),-1743,-343),2.99,3,.568,.49)
finger=calc(nt,-1168,635,'ADD',r,rngmap(nt,-1490,315,pit,.32,.71,-.009,.007))
polish=rngmap(nt,-879,638,finger,.0065,.035,1.,0.)
vert=rngmap(nt,-1136,151,pit,.365,.58,0,1)
oxid=mix(nt,-843,227,vert,(.028,.061,.037,1),(.272,.143,.041,1))
oxid=mix(nt,-619,279,rngmap(nt,-899,-19,pit,.314,.456,1,0),oxid,(.046,.189,.143,1))
body=mix(nt,-357,369,polish,oxid,(.638,.359,.128,1))
socket(nt,bs,'Base Color',mix(nt,-178,573,1,body,rngmap(nt,-526,41,scratch,.305,.714,.64,1.21),'MULTIPLY'))
socket(nt,bs,'Roughness',mix(nt,-350,882,polish,(.428,.428,.428,1),rngmap(nt,-650,840,scratch,.28,.72,.112,.276)))
bump(nt,mix(nt,-620,-222,.44,pit,scratch),bs,.000277,.458)
bs.inputs['Coat Weight'].default_value=.31;bs.inputs['Coat Roughness'].default_value=.106
for slot in knob.material_slots:
 if '潮铜' in slot.material.name:slot.material=aged
# The cut edge under the knuckle holds dark tarnish.
m=next(m for m in bpy.data.materials if m.name.startswith('旧金'))
bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Coat Weight'].default_value=.39
# The face next to the latch: worn lacquer with narrow grain and channels of water.
paint=shader('147  |  雨浸青漆',(.127,.169,.132),.392,.052)
nt=paint.node_tree;bs=nt.nodes.get('Principled BSDF')
co=node(nt,'TexCoord',-2040,140).outputs['Object']
stain=noise(nt,-1731,441,param(nt,co,(4.1,4.5,1.81),-2040,492),4.38,6,.732,.253)
fib=noise(nt,-1567,-131,param(nt,co,(240,155,9.28),-1818,-81),1.7,4,.72,1.27)
run=noise(nt,-1337,-561,param(nt,co,(76,84,4.7),-1681,-548),1.428,3.7,.545,.219)
wetmask=rngmap(nt,-1081,-445,run,.425,.671,0,1)
raw=mix(nt,-1270,377,rngmap(nt,-1508,494,stain,.321,.432,1,0),(.115,.164,.124,1),(.033,.024,.0166,1))
grain=mix(nt,-868,353,1,raw,rngmap(nt,-1074,97,fib,.325,.681,.216,1.49),'MULTIPLY')
socket(nt,bs,'Base Color',mix(nt,-487,428,wetmask,grain,(.35,.46,.45,1),'MULTIPLY'))
socket(nt,bs,'Coat Weight',rngmap(nt,-820,-422,run,.455,.694,.038,.836))
socket(nt,bs,'Coat Roughness',rngmap(nt,-560,-463,run,.365,.69,.454,.084))
bump(nt,mix(nt,-630,-155,.32,fib,run),bs,.00134,.487)
for slot in hero.material_slots:
 if '橄榄' in slot.material.name:slot.material=paint
for o in list(s.objects):
 if o.name.startswith('147 ·') and any(label in o.name for label in ['滴珠','坠滴','凝水']):
  bpy.data.objects.remove(o,do_unlink=True)
bs=wet.node_tree.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.062;bs.inputs['Coat Weight'].default_value=.45;bs.inputs['Roughness'].default_value=.033;bs.inputs['Metallic'].default_value=.145;bs.inputs['Specular IOR Level'].default_value=1.0
rnd=random.Random(701);u=rnd.uniform
g=Mesh()
for j in range(1750):
 x=u(-.14,.488);z=u(-.48,.504)
 if .297<x<.324 or .336<x<.346 or .443<x<.46:continue
 if rnd.random()>.6+.33*sin(x*64+5*sin(z*8+2*x)):continue
 y=.0378 if x<.285 else .0506 if x<.452 else .0668
 if .358<x<.452 and -.154<z<.059:
  if (x-.406)**2+z*z<.044**2 or (x-.406)**2+(z+.095)**2<.028**2:continue
  y=.0643
 r=.00041+.00215*rnd.random()**2.65
 bead(g,(x,-y-.11*r,z),r,r*u(.98,1.76),r*rnd.random()**4*2.4)
child('积液 | 毛细水珠',g,smooth=True)
# Droplets on brass obey the revolved profile instead of hovering in a sphere.
profile=[(.119,.026),(.122,.031),(.13,.039),(.139,.045),(.148,.048),(.157,.049),(.165,.0478),(.174,.044),(.181,.039),(.186,.033),(.19,.023),(.192,.01)]
g=Mesh()
for i in range(322):
 a=u(-pi,pi);d=u(.122,.1918)
 if .143<d<.166 and rnd.random()<.63:continue
 radius=interp(d,profile)*(1+.013*cos(24*a))
 r=.00026+.0014*rnd.random()**2.7
 bead(g,(radius*cos(a),-d,radius*sin(a)),r,r*(1+max(0,-sin(a))*.31),r*.25)
child('积液 | 铜面凝珠',g,parent=knob,smooth=True)
def wetdrop(name,path,width,tail=.002):
 g=Mesh();bead(g,(0,0,0),width,width*1.284,tail)
 o=child(name,g,smooth=True)
 for f,x,y,z,kx,kz in path:
  key(o,'location',f,(x,y,z));key(o,'scale',f,(kx,kx,kz))
 return o
# Surface beads coalesce on the lower lip, then detach on a ballistic arc.
for b,start in enumerate([9,22,34,49]):
 d=.154+u(-.007,.007);r=interp(d,profile);trackpath=[]
 for j in range(-16,11):
  t=j/24
  if j<=0:
   a=max(-pi/2,-pi/2+t*t*2.75);sh=1-max(0,-j)*.053
   x=.406+r*cos(a)*(1 if b%2 else -1);z=r*sin(a)-.0021*sh
   trackpath.append((start+j,x,-d,z,sh,sh*(1.01+.88*exp(-j*j*.4))))
  else:
   trackpath.append((start+j,.406+.042*t,-d-.011*t,-r-.0021-4.2*t*t,.875,1.75+min(2.,9*t)))
 wetdrop('檐下 | 汇流坠滴',trackpath,.00387)
for i,x in enumerate([.218,.259,.337,.35,.467,.482,.119,.033]):
 path=[];g=Mesh();h=u(.138,.259);delay=u(-.64,.46)
 def trace(t):
  z=h-max(0,t-delay)**1.694*(.086+.031*sin(i*23))
  y=.0367 if x<.284 else .0498 if x<.45 else .0665
  return (x+.00055*sin(58*z+i)+.00107*sin(26*z+2*i),-y,z)
 for f in range(-1,78,2):
  t=f/24;path.append((f,*trace(t),.37+.754*min(1,max(0,t-delay)),.81+.885*min(1,max(0,t-delay))))
  if f>1 and t>delay+.022:
   a,b=trace(t-.083333),trace(t)
   if (Vector(a)-Vector(b)).length>.00005:g.rod(a,b,u(.00015,.00069),wet,7)
 wetdrop('导流 | 沿竖纹滑落',path,u(.0014,.0026),.007)
 if g.f:child('雨痕 | 漫反射边',g,smooth=True)
# Track light cue: highlights travel over the polished grip with parallax.
for o in s.objects:
 if o.type=='LIGHT' and o.name in ('雨檐','钨丝倒影','冷白高窗'):
  p0=o.location.copy()
  for frame,a in [(1,0),(16,.032),(34,.098),(54,.295)]:
   pos=p0+Vector((a,0,-a*.37));key(o,'location',frame,pos)
   key(o,'rotation_euler',frame,(Vector((-4.85,6.975,5.15))-pos).to_track_quat('-Z','Y').to_euler())
  if o.name=='雨檐':o.data.size_y=.031


# Shared lateral pulse; drift used by the weather pass is its time integral.
def gust(t):
 return 1.73+.46*sin(t*2.3)+1.55*exp(-((t-3.74)/.61)**2)
doors=[o for o in s.objects if o.type=='MESH' and (o.name.startswith('D ') or o==hero)]
for o in doors:
 if o==hero:continue
 x,y,z=o.location
 if y>18:
  o.delta_rotation_euler.z=radians(u(-14,13))
  o.delta_rotation_euler.x=radians(u(-2.6,2.6))
  o.delta_scale=(u(.79,1.154),1,u(.871,1.13))
  o.delta_location.z=u(-.273,.219)
 if y>54:continue
 spin=u(-4.3,4.52);lag=u(.037,.251);amp=u(.41,1.16)
 for f in range(1,125,6):
  t=f/24-lag;wind=(gust(t)-1.73)*amp
  key(o,'delta_rotation_euler',f,(radians(.9*wind),radians(-1.688*wind),radians(spin*wind)))
  key(o,'delta_location',f,(wind*.037,0,.018*sin(t*3.42+spin)))
# Smaller, more local return stroke. Keep the field and the sides dark.
def gain(idblock,factor):
 ad=idblock.animation_data
 if ad:
  for fc in ad.action.layers[0].strips[0].channelbags[0].fcurves:
   if fc.data_path!='energy':continue
   for pt in fc.keyframe_points:
    pt.co.y*=factor;pt.handle_left.y*=factor;pt.handle_right.y*=factor
   fc.update()
for prefix,ratio in [('隔云冷光',.296),('顶光',.23),('门后的白夜',.43),('光从背后越过草地',.183)]:
 l=next(d for d in bpy.data.lights if d.name.startswith(prefix));gain(l,ratio)
for m in bpy.data.materials:
 if m.name.startswith('薄雾'):
  for n in m.node_tree.nodes:
   if n.type=='MAP_RANGE':n.inputs[3].default_value*=.29
 if m.name.startswith('旧漆'):
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Coat Weight'].default_value=.231;bs.inputs['Coat Roughness'].default_value=.204
sky=next(m for m in bpy.data.materials if '气旋辐亮度' in m.name)
nt=sky.node_tree;em=next(n for n in nt.nodes if n.type=='EMISSION')
nt.animation_data_clear()
co=node(nt,'TexCoord',-1640,615).outputs['UV']
def lobe(x,y,w,h,h0):
 q=node(nt,'VectorMath',-1344,h0,operation='SUBTRACT')
 into(nt,co,q.inputs[0]);q.inputs[1].default_value=(x,y,0)
 r=param(nt,q.outputs[0],(1/w,1/h,1),-1120,h0)
 m=node(nt,'VectorMath',-920,h0,operation='LENGTH');into(nt,r,m.inputs[0])
 v=rngmap(nt,-716,h0,m.outputs[1],.041,1,1,0)
 return calc(nt,-530,h0,'MULTIPLY',v,v)
l1=lobe(.521,.387,.139,.301,735);l2=lobe(.457,.702,.262,.372,1111)
energy=calc(nt,-333,1030,'ADD',l1,l2)
texture=noise(nt,-1100,210,co,32,5,.687,.374)
energy=calc(nt,-139,905,'MULTIPLY',energy,rngmap(nt,-774,214,texture,.324,.685,.495,1.578))
light=node(nt,'Value',-308,474)
for f,w in [(1,0),(14,0),(17,.045),(20,.067),(23,.012),(34,0),(70,0),(77,.026),(82,.082),(85,.13),(86,.43),(87,1),(88,.69),(89,.39),(91,.25),(94,.14),(97,.05),(103,.018),(110,.003),(120,0)]:
 key(light.outputs[0],'default_value',f,11.25*w)
em.location=(549,37)
power=calc(nt,91,644,'MULTIPLY',light.outputs[0],energy)
socket(nt,em,'Strength',calc(nt,333,309,'ADD',power,.903))
for n in nt.nodes:
 if n.type=='OUTPUT_MATERIAL':n.location=(830,48)
# Edges of the storm catch the grazing light, not the entire stadium.
for x in (-18,13):
 l=lamp('湿边 | 经由门缝',(x,40,27),(x*.62,16,12),(.343,.539,1),0,6.7)
 for frame,strength in [(1,0),(70,0),(83,.039),(86,.52),(87,1),(89,.32),(93,.12),(102,0),(120,0)]:key(l.data,'energy',frame,strength*19500)
l=lamp('水珠 | 偏振窄边',(-5.13,6.415,5.237),(-4.867,7.18,5.12),(.413,.758,1),.337,.24)
l.data.shape='RECTANGLE';l.data.size_y=.024
for frame,w in [(1,.8),(24,1.31),(46,.45),(59,0)]:key(l.data,'energy',frame,w)
print('SHADING' ,len(doors),flush=True)


if sys.platform=='darwin':
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='METAL';pref.refresh_devices()
 for d in pref.devices:d.use=d.type=='METAL'
 if any(d.use for d in pref.devices):s.cycles.device='GPU'
s.render.use_persistent_data=True
s.name='万门之境   |   147 · 雨幕精修'
if mode=='save':
 exec((R/'工程/afterglow.py').read_text())
 # Project world-space door hulls for depth sorting the post rain.
 stats=[]
 with (R/'工程/门面遮挡.bin').open('wb') as out:
  local=np.array([[-.49,-.062,-1.073,1],[.49,-.062,-1.073,1],[.49,-.062,1.073,1],[-.49,-.062,1.073,1]],dtype=float)
  out.write(np.array([len(doors),120],dtype='<i4').tobytes())
  for f in range(1,121):
   s.frame_set(f)
   view=np.array(cam.matrix_world.inverted())
   matrices=np.asarray([list(map(tuple,o.matrix_world)) for o in doors],dtype=float)
   v=(view@matrices@local.T).transpose(0,2,1)
   d=np.maximum(-v[:,:,2],.007);foc=cam.data.lens*1280/36
   screen=np.stack([640+foc*v[:,:,0]/d,315-foc*v[:,:,1]/d,1/d],axis=2)
   out.write(screen.astype('<f4').tobytes())
   stats.append([f,*list(cam.location),*list(cam.rotation_euler),cam.data.lens,cam.data.dof.focus_distance])
 (R/'检查/相机.json').write_text(json.dumps(stats))
 s.frame_set(1)
 bpy.ops.wm.save_as_mainfile(filepath=str(R/'工程/147_雨幕精修.blend'),compress=True,relative_remap=False)
elif mode=='proof':
 s.cycles.samples=8
 for f in [1,24,45,74,87,120]:
  s.frame_set(f);s.render.filepath=str(R/f'缓存/试{f:03}.png');bpy.ops.render.render(write_still=True)
print('RESULT',mode,len(s.objects))

