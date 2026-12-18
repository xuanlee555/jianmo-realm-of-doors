"""Blender 5.3. Open original 万门之境.blend before running. Author the storm variant."""
import numpy as np
import bpy,sys,bmesh,math,random,json,os
from mathutils import Matrix,Vector,Euler
from math import pi,sin,cos,radians,exp
from pathlib import Path
s=bpy.context.scene
ROOT=Path(__file__).resolve().parent.parent
mode=sys.argv[sys.argv.index('--')+1]
bpy.context.preferences.filepaths.save_version=0
assert s['门数']==1393
s.name="万门之境   |   147 · 闷雷"
s.frame_end=120;s.render.fps=24
s.render.resolution_x=1280;s.render.resolution_y=630
s.cycles.use_animated_seed=False
s.render.image_settings.color_depth='8'
s.cycles.samples=16;s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=2
s.render.filepath='//frames/bolt_'
# Reuse the mesh primitives from the base authoring file.
src=(ROOT.parent/'工程/build.py').read_text()
exec(src[src.index('def col('):src.index('def render(')])
exec(src[src.index('def node('):src.index('def patina(')])
col('11   Wet brass   |   147 · 锁与雨珠')
hero=next(o for o in s.objects if o.name.startswith('D 0000'));hero.name='147   |   风眼'
hero.animation_data_clear();hero.location=(-5.34,7.18,5.15)
me=hero.data.copy();hero.data=me
bm=bmesh.new();bm.from_mesh(me)
# Keep the door, turn its latch toward the reveal. Keep the lettering legible.
seen=set();kill=[];reflect=[]
for v in bm.verts:
 if v in seen:continue
 q=[v];seen.add(v);part=[]
 while q:
  v=q.pop();part.append(v)
  for e in v.link_edges:
   u=e.other_vert(v)
   if u not in seen:seen.add(u);q.append(u)
 c=sum((u.co for u in part),Vector((0,0,0)))/len(part)
 if -.463<c.x<-.34 and abs(c.z)<.2 and c.y<-.022:kill+=part
 elif not (abs(c.x)<.13 and .936<c.z<1.04):reflect+=part
for v in reflect:v.co.x=-v.co.x
bmesh.ops.reverse_faces(bm,faces=list(set(f for v in reflect for f in v.link_faces)))
bmesh.ops.delete(bm,geom=kill,context='VERTS')
bm.to_mesh(me);bm.free();me.update()
def key(o,prop,f,value):
 setattr(o,prop,value);o.keyframe_insert(data_path=prop,frame=f)
def child(name,g,parent=hero,loc=(0,0,0),smooth=False):
 o=g.out(name);o.parent=parent;o.location=loc
 if smooth:
  for p in o.data.polygons:p.use_smooth=True
 return o
def damp(name,c,lo,hi,scale):
 m=shader(name,c,.27,.84);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 co=node(nt,'TexCoord',-1230).outputs['Object']
 gr=noise(nt,-998,474,co,scale,5,.697,.53)
 rough=rngmap(nt,-645,616,gr,.31,.63,.145,.55)
 color=mix(nt,-363,487,rngmap(nt,-721,271,gr,.348,.57,0,1),(*lo,1),(*hi,1))
 nt.links.new(color,bs.inputs['Base Color']);nt.links.new(rough,bs.inputs['Roughness'])
 bump(nt,noise(nt,-767,-204,co,scale*9,3,.636,.22),bs,.00023,.35)
 bs.inputs['Coat Weight'].default_value=.25;bs.inputs['Coat Roughness'].default_value=.143
 return m
bronze=damp('潮铜 | 氧化',(.55,.27,.081),(.029,.086,.079),(.624,.34,.126),64)
gold=damp('旧金 | 车纹',(.74,.476,.186),(.142,.089,.056),(.75,.467,.15),163)
gun=damp('锁舌 | 烟熏钢',(.106,.094,.067),(.014,.015,.016),(.162,.143,.105),91)
void=shader('锁孔',(.001,.0012,.0015),.96)
wet=shader('雨水 | 附着',(.61,.81,.97),.068,.15)
bs=wet.node_tree.nodes.get('Principled BSDF');bs.inputs['Transmission Weight'].default_value=.94;bs.inputs['IOR'].default_value=1.333;bs.inputs['Coat Weight'].default_value=.24
bs.inputs['Specular IOR Level'].default_value=.88
def spin(g,x,z,profile,m,N=72,grooves=0):
 v=[];fs=[]
 for j,(y,r) in enumerate(profile):
  for i in range(N):
   a=2*pi*i/N;rad=r*(1+grooves*cos(24*a))
   v.append((x+rad*cos(a),-y,z+rad*sin(a)))
   if j:
    k=j*N+i;b=j*N+(i+1)%N;fs.append((k-N,b-N,b,k))
 g.add(v,fs,m)
def ring(g,x,z,y,r,w,m):
 spin(g,x,z,[(y+w*sin(i*pi/6),r+w*cos(i*pi/6)) for i in range(13)],m)
g=Mesh()
g.box((.406,-.055,-.048),(.092,.016,.213),gun)
for k in [-1,1]:g.box((.406+.043*k,-.064,-.048),(.0019,.002,.214),bronze)
for z in [-.153,.057]:g.box((.406,-.064,z),(.088,.002,.002),bronze)
for x in [.372,.44]:
 for z in [-.14,.044]:
  spin(g,x,z,[(.062,.0046),(.064,.0047),(.066,.0036),(.0665,.0001)],gold,20)
  g.box((x,-.0666,z),(.0063,.00052,.0008),void,rot(0,x*257+z*731))
o=child('147 · 铆接底板',g)
be=o.modifiers.new('磨圆','BEVEL');be.width=.001;be.segments=2
g=Mesh()
spin(g,.406,0,[(.06,.04),(.065,.042),(.068,.043),(.071,.043),(.073,.037),(.074,.036),(.077,.033),(.077,.028),(.074,.026),(.076,.021),(.079,.018),(.083,.017),(.084,.015),(.109,.015),(.111,.024),(.115,.025),(.118,.02)],bronze)
for r,y,w in [(.041,.071,.0019),(.033,.077,.0015),(.019,.08,.0015),(.016,.098,.002),(.022,.112,.0015)]:ring(g,.406,0,y,r,w,gold)
for i in range(44):
 a=i*2*pi/44;spin(g,.406+.036*cos(a),.036*sin(a),[(.073,.002),(.075,.00185),(.076,.0003)],gold,10)
spin(g,.406,-.095,[(.062,.025),(.066,.027),(.069,.026),(.071,.023),(.072,.018),(.071,.0001)],bronze)
ring(g,.406,-.095,.072,.021,.0012,gold)
spin(g,.406,-.091,[(.071,.0058),(.073,.0056),(.073,.00005)],void,32)
o=child('147 · 花纹锁芯',g,smooth=True)
g=Mesh();g.box((.406,-.073,-.101),(.005,.0015,.014),void)
child('147 · 钥孔',g)
g=Mesh()
spin(g,0,0,[(.116,.015),(.117,.023),(.122,.031),(.13,.039),(.139,.045),(.148,.048),(.157,.049),(.165,.0478),(.174,.044),(.181,.039),(.186,.033),(.19,.023),(.192,.01),(.192,.00001)],bronze,144,.013)
for r,y,w in [(.047,.149,.0011),(.049,.156,.0015),(.0468,.168,.0012),(.033,.186,.0016),(.028,.19,.00084)]:
 ring(g,0,0,y,r,w,gold)
spin(g,0,0,[(.19,.023),(.192,.022),(.193,.021),(.195,.014),(.196,.001)],gun)
ring(g,0,0,.194,.017,.0009,gold)
knob=child('147 · 铜执手',g,loc=(.406,0,0),smooth=True)
g=Mesh()
for i in range(12):
 a=i*pi/6
 g.beam((.0045*cos(a),-.196,.0045*sin(a)),(.012*cos(a),-.196,.012*sin(a)),.00074,.00063,gold)
child('147 · 十二刻',g,parent=knob)
for f,a in [(1,0),(14,-1.5),(18,-22),(21,-24),(25,-2),(27,-6),(32,0),(120,0)]:key(knob,'rotation_euler',f,(0,radians(a),0))
def bead(g,p,r,w,tail=0):
 x,y,z=p;v=[];fs=[]
 for j in range(8):
  a=pi*(j+.001)/7.002
  for i in range(10):
   b=i*2*pi/10
   v.append((x+r*sin(a)*cos(b),y+r*sin(a)*sin(b)*.756,z+w*cos(a)+tail*max(0,cos(a))**5))
   if j:
    a1=j*10+i;a2=j*10+(i+1)%10;fs.append((a1-10,a1,a2,a2-10))
 g.add(v,fs,wet)
R=random.Random(461);u=R.uniform
g=Mesh()
for i in range(830):
 x=u(.17,.498);z=u(-.28,.28);r=.00035+.0022*R.random()**3
 y=.036 if x<.281 else .049 if x<.456 else .066
 if .359<x<.453 and -.154<z<.058:
  if (x-.406)**2+z*z<.044**2 or (x-.406)**2+(z+.095)**2<.028**2:continue
  y=.063
 bead(g,(x,-y,z),r,r*u(1.05,1.83),r*R.random()**4*3.4)
child('147 · 凝水',g,smooth=True)
g=Mesh()
for i in range(156):
 a=u(-pi,pi);b=u(-.66,1.47);r=u(.00032,.0016)
 bead(g,(.048*cos(a)*cos(b),-.154-.042*sin(b),.048*sin(a)*cos(b)),r,r*1.36)
child('147 · 滴珠',g,parent=knob,smooth=True)
for idx,(x,y,z,start) in enumerate([(.409,-.156,-.048,11),(.421,-.149,-.047,24),(.472,-.066,.027,18),(.31,-.052,.12,6)]):
 g=Mesh();bead(g,(0,0,0),.0033,.005,.003)
 drop=child('147 · 坠滴 %d'%idx,g,smooth=True)
 for f in [1,start-2,start,start+1,start+2,start+3,start+4,start+6,start+9,start+15]:
  t=max(0,(f-start)/24)
  key(drop,'location',f,(x+t*.072,y-t*.04,z-4.2*t*t))
  key(drop,'scale',f,(1,1,1+min(2.2,t*9)) if f>=start else (.65,.65,.68))
# Stable sway path and a late recoil from the front.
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
def track(t,rows):
 return [interp(t,[(a[0],a[k]) for a in rows]) for k in range(1,len(rows[0]))]
for f in range(1,122,2):
 ang=track(f,[(1,-1,-.41,-1.4),(25,.41,1.12,2.6),(56,-3,-2.5,-6),(88,2.6,2.3,6),(108,-1.2,-.7,-1),(121,-1.5,-2.1,-3)])
 key(hero,'rotation_euler',f,tuple(map(radians,ang)))
for o in list(s.objects):
 if o.name.startswith("D ") and o.animation_data:
  for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
   fc.modifiers.new('CYCLES').mode_after='MIRROR'
col('12   Camera   |   退潮')
cam=obj('C   /   从锁芯退至全景',bpy.data.cameras.new('退潮 | 58–21mm'))
cam.data.clip_start=.012;cam.data.clip_end=1700;cam.data.sensor_fit='HORIZONTAL';cam.data.dof.use_dof=True
s.camera=cam;s.frame_set(1)
rows=[
# frame, lateral offset, pullback, drop, yaw to left, elevation, roll, lens, f stop
(1,.248,.475,.027,22.3,2,-3.2,58,5.3),
(16,.298,.579,.048,21.95,3.3,-2.65,55,5.23),
(30,.443,.869,.143,20.5,6.76,-1.76,47,4.81),
(43,.671,1.455,.391,15.8,10.18,-1.04,37,4.1),
(54,1.043,2.259,.862,10.2,12.87,-.41,30,4.6),
(65,1.981,3.484,1.861,3.19,15.63,.26,25.3,5.6),
(77,3.169,5.034,3.243,-1.4,16.2,.41,22.8,6.2),
(91,4.335,6.552,4.409,-1.07,17.12,.2,21.72,6.3),
(104,4.723,7.148,4.71,-.31,18.19,.012,21.51,6.3),
(120,4.927,7.624,4.696,.07,19.81,0,21.38,6.3)]
for f in range(1,121):
 s.frame_set(f);anchor=hero.matrix_world@Vector((.406,-.158,0))
 x,y,z,yaw,pitch,roll,lens,stop=track(f,rows)
 force=interp(f,[(1,1),(27,1),(64,0)])
 pos=Vector((-4.846,6.987,5.15)).lerp(anchor,force)+Vector((x,-y,-z))
 if f>=96:
  shock=exp(-.234*(f-96));pitch+=.154*shock*sin((f-96)*2.15);roll+=.081*shock*cos((f-96)*1.71)
 key(cam,'location',f,pos)
 key(cam,'rotation_euler',f,(radians(90+pitch),radians(roll),radians(yaw)))
 key(cam.data,'lens',f,lens);key(cam.data.dof,'aperture_fstop',f,stop)
 focus=(pos-anchor).length-.029+interp(f,[(1,0),(38,0),(53,.23),(64,8),(79,19),(120,27)])
 key(cam.data.dof,'focus_distance',f,focus)
s.timeline_markers.clear()
for f,n in [(1,'听雨'),(18,'锁舌'),(40,'露出门边'),(63,'悬空'),(87,'闪电'),(96,'闷雷'),(120,'看台')]:s.timeline_markers.new(n,frame=f)


def frames(seq,w,h):
 s.render.resolution_x=w;s.render.resolution_y=h
 for f in seq:
  s.frame_set(f);s.render.filepath=str(ROOT/f'缓存/{mode}{f:03}.png')
  bpy.ops.render.render(write_still=True)
if mode=='block':
 s.render.engine='BLENDER_WORKBENCH'
 s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.show_cavity=True
 s.render.use_compositing=False
 frames([1,16,30,43,54,65,77,91,104,120],640,315)
 sys.exit(0)


col('13   Squall  |  云内闪与分枝先导')
def power_curve(data,arr,peak):
 for f,w in arr:key(data,'energy',f,w*peak)
# A cool reflection with one faint amber edge. The blade of light glides across the cylinder.
for name,loc,c,pow,size,h in [('雨檐',(-5.236,6.77,5.483),(.413,.797,1),2.38,.352,.053),('钨丝倒影',(-4.419,6.656,4.975),(1,.576,.301),.385,.04,.295),('冷白高窗',(-4.532,7.24,5.405),(.428,.637,1),3.83,.196,.71)]:
 l=lamp(name,loc,(-4.85,6.978,5.15),c,pow,size)
 l.data.shape='RECTANGLE';l.data.size_y=h
 power_curve(l.data,[(1,1),(10,.88),(16,1),(21,.63),(36,.76),(48,.25),(64,0)],pow)
for name in ['旧漆 | 橄榄','旧漆 | 靛灰','旧漆 | 孔雀']:
 b=bpy.data.materials[name].node_tree.nodes.get('Principled BSDF')
 b.inputs['Coat Weight'].default_value=.18;b.inputs['Coat Roughness'].default_value=.196
# lightning fragments behind the gate, in world space.
burst=[(1,0),(14,0),(17,.045),(20,.067),(23,.012),(34,0),(70,0),(77,.022),(82,.082),(85,.13),(86,.43),(87,1),(88,.67),(89,.39),(91,.25),(94,.14),(97,.05),(103,.018),(110,.003),(120,0)]
strike=[(1,0),(85,0),(86,.32),(87,1),(88,.52),(89,.19),(90,.08),(91,.03),(93,0),(120,0)]
sky=bpy.data.materials['气旋辐亮度 | 程序烘焙'];nt=sky.node_tree
bs=next(n for n in nt.nodes if n.type=='EMISSION')
for f,w in burst:key(bs.inputs[1],'default_value',f,.841+6.53*w)
for name,power,direct in [('隔云冷光',5.53,(-15,56,67)),('顶光',1.88,(26,-22,62))]:
 l=lamp(name,direct,(0,0,1),(.438,.638,1),0,.33,'SUN')
 power_curve(l.data,burst,power)
l=lamp('门后的白夜',(9,158,46),(0,109,5),(.325,.641,1),0,12,'POINT');power_curve(l.data,burst,110000)
l=lamp('光从背后越过草地',(-14,28,17),(0,10,0),(.398,.609,1),0,4.73,'POINT');power_curve(l.data,burst,27883)
for name,base in [('云中散光',.59),('云隙 | 逆光',.92)]:
 l=bpy.data.lights.get(name)
 if l:power_curve(l,[(1,.87),(49,.92),(67,.78),(81,.57),(89,1),(102,.72),(120,.805)],base)
for f,ev in [(1,-.49),(24,-.36),(45,-.09),(62,.03),(91,0),(120,.045)]:key(s.view_settings,'exposure',f,ev)
# Leader forks, progressively thinner at their tips. One pulse, no rapid strobe.
R=random.Random(618)
def forkpath(a,b,t,rounds):
 if rounds==0:return [a,b]
 mid=(a+b)*.5+Vector((R.uniform(-t*1.35,t*1.35),R.uniform(-t*.31,t*.31),R.uniform(-t*.36,t*.36)))
 return forkpath(a,mid,t*.58,rounds-1)[:-1]+forkpath(mid,b,t*.58,rounds-1)
mats=[]
for i in range(3):
 m=shader('离子弧 '+str(i),(.584,.748,1),.42,0,.02)
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(0,0,0,1)
 for f,w in strike:key(b.inputs['Emission Strength'],'default_value',f,w*[19,10,4][i])
 mats.append(m)
g=Mesh()
def discharge(pts,r,i):
 for j,(a,b) in enumerate(zip(pts,pts[1:])):
  fac=(1-j/len(pts)*.875) if i else (.95+.15*R.random())
  g.rod(a,b,r*fac,mats[i],5)
  if i<2 and j>2 and R.random() < [.078,.06][i]:
   side=R.choice((-1,1));dist=R.uniform(12,36)*(.4 if i else 1)
   discharge(forkpath(a,a+Vector((dist*side*.816,1,-dist)),dist*.196,4 if not i else 3),r*.66,i+1)
spine=[(-41,379,234),(-20,381,199),(-32,384,184),(-12,384,157),(-19,387,146),(4,389,123),(-3,389,111),(21,390,86),(14,391,78),(29,392,62),(20,393,46),(27,394,26)]
path=[]
for a,b in zip(spine,spine[1:]):path.extend(forkpath(Vector(a),Vector(b),4.53,4)[:-1])
discharge(path,.337,0)
bolt=g.out('云后   |   先导与回击');bolt.visible_shadow=False
for f,hide in [(1,True),(85,True),(86,False),(92,False),(93,True),(120,True)]:
 key(bolt,'hide_render',f,hide);key(bolt,'hide_viewport',f,hide)
# Independent aperture/focus and per-frame camera transforms for the 3D weather pass.
def metadata():
 rec=[]
 for j in range(1,121):
  s.frame_set(j)
  v=cam.matrix_world.inverted()
  rec.append([j,cam.data.lens,cam.data.dof.focus_distance,cam.data.dof.aperture_fstop,interp(j,burst),*list(cam.location),*list(hero.matrix_world.translation),*list(hero.matrix_world.to_3x3()@Vector((0,-1,0))),*[n for row in v for n in row]])
 (ROOT/'工程/镜头轨迹.txt').write_text(''.join(' '.join(map(str,row))+'\n' for row in rec))
 s.frame_set(1)
metadata()
pref=bpy.context.preferences.addons['cycles'].preferences
if sys.platform=='darwin':
 pref.compute_device_type='METAL';pref.refresh_devices()
 for d in pref.devices:d.use=d.type=='METAL'
 if any(d.use for d in pref.devices):s.cycles.device='GPU'
s.render.use_persistent_data=True
if mode=='proof':
 s.cycles.samples=7
 frames([1,23,44,64,87,120],992,488)
if mode=='save':
 txt=bpy.data.texts.new('147 | 雷雨工作流')
 txt.write("第1到120帧，一镜到底。C机为雷雨版。金属和门上水珠、三维闪电及现场灯光在场景内。空气中的雨丝与声音在后期合成，方法见雷雨版说明。")
 s['移动摄影机']=cam.name
 s['门数']=1393
 bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'工程/147_雷雨.blend'),compress=True,relative_remap=False)
print('RESULT',mode,len(s.objects))

