"""万门之境 | Stand 07, live set. Run with Blender 5.3 --background --factory-startup -P build.py -- clay|look|master"""
import bpy,sys,os,math,random,json,time
from pathlib import Path
from math import pi,cos,sin,radians,atan,atan2,sqrt,tan
from mathutils import Vector,Matrix,Euler
import numpy as np
root=Path(__file__).resolve().parent.parent
stage=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'look'
clay=stage=='clay'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='万门之境  •  南看台'
s.render.engine='CYCLES'
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=12
s.render.resolution_percentage=100
s.render.fps=24
s.frame_start=1;s.frame_end=96
s.render.use_persistent_data=True
s.cycles.samples=16
s.cycles.use_denoising=True
s.cycles.max_bounces=2;s.cycles.transparent_max_bounces=6;s.cycles.diffuse_bounces=1
s.cycles.sample_clamp_indirect=2
s.cycles.use_animated_seed=False
s.render.resolution_x=1456;s.render.resolution_y=716
s.world=bpy.data.worlds.new('穹顶')
s.world.color=(.64,.64,.64)
bpy.context.preferences.filepaths.save_version=0
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast' 
def metal():
 pref=bpy.context.preferences.addons['cycles'].preferences
 try:
  pref.compute_device_type='METAL';pref.refresh_devices()
  for d in pref.devices:d.use=d.type=='METAL'
  if any(d.use for d in pref.devices):s.cycles.device='GPU'
 except Exception: pass
metal()
def col(name):
 global C
 C=bpy.data.collections.new(name);s.collection.children.link(C);return C
def obj(name,data,p=(0,0,0)):
 o=bpy.data.objects.new(name,data);C.objects.link(o);o.location=p;return o
def shader(name,c,rough=.55,metal=0,glow=0):
 m=bpy.data.materials.new(name)
 m.diffuse_color=(*c,1)
 b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 if glow:
  b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=glow
  m.cycles.emission_sampling='NONE'
 return m
class Mesh:
 def __init__(self):
  self.v=[];self.f=[];self.idx=[];self.mats=[]
 def add(self,v,f,m):
  if m not in self.mats:self.mats.append(m)
  n=len(self.v);self.v.extend(v);self.f.extend(tuple(n+j for j in face) for face in f);self.idx.extend([self.mats.index(m)]*len(f))
 def box(self,p,d,m,r=None):
  x,y,z=p;w,h,l=(a/2 for a in d)
  pts=[(-w,-h,-l),(w,-h,-l),(w,h,-l),(-w,h,-l),(-w,-h,l),(w,-h,l),(w,h,l),(-w,h,l)]
  if r is None:v=[(x+a,y+b,z+c) for a,b,c in pts]
  else:v=[tuple(Vector(p)+r@Vector(pt)) for pt in pts]
  self.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 def beam(self,a,b,w,h,m):
  u=Vector(b)-Vector(a);self.box(Vector(a)+u*.5,(w,h,u.length),m,u.to_track_quat('Z','Y').to_matrix())
 def rod(self,a,b,w,m,sides=8,w2=None):
  u=Vector(b)-Vector(a);R=u.to_track_quat('Z','Y').to_matrix();n=sides
  v=[tuple(Vector(p)+R@Vector((cos(i*2*pi/n)*r,sin(i*2*pi/n)*r,0))) for p,r in [(a,w),(b,w2 or w)] for i in range(n)]
  self.add(v,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
 def make(self,name):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f)
  for m in self.mats:me.materials.append(m)
  me.polygons.foreach_set("material_index",np.array(self.idx,dtype=np.int32))
  if me.validate(verbose=False):print('Corrected mesh',name)
  me.update();return me
 def out(self,name):return obj(name,self.make(name))
def rot(x=0,y=0,z=0):return Euler(tuple(map(radians,(x,y,z)))).to_matrix()
def lamp(name,p,tgt,rgb,power,size,typ='AREA'):
 l=bpy.data.lights.new(name,typ);l.color=rgb;l.energy=power
 if typ=='AREA':l.shape='DISK';l.size=size
 if typ in ['POINT','SPOT']:l.shadow_soft_size=size
 if typ=='SUN':l.angle=size
 o=obj(name,l,p);o.rotation_euler=(Vector(tgt)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
def render(name,cam,samples,width=1456,height=716,frame=1):
 s.frame_set(frame);s.camera=cam;s.cycles.samples=samples
 s.render.resolution_x=width;s.render.resolution_y=height
 s.render.filepath=str(root/name)
 bpy.ops.render.render(write_still=True)
col('01   Lenses  |  两台横向摄影机')
F=880;T=atan(320/F);Z=.54
def camera(name):
 data=bpy.data.cameras.new(name);data.sensor_fit='HORIZONTAL';data.sensor_width=36;data.lens=36*F/1456;data.clip_end=2000;data.clip_start=.03
 return obj(name,data,(0,0,Z))
A=camera('A   /   原画机位');A.rotation_euler.x=pi/2+T
B=camera('B   /   风线推轨')
for fr,x,y,z,deg,pan in [(1,-.24,-1.35,.42,16.55,.38),(27,-.14,-.55,.405,17.42,.25),(57,.025,.28,.402,18.66,-.04),(96,.18,1.05,.44,20.055,-.22)]:
 B.location=(x,y,z);B.rotation_euler=(radians(90+deg),0,radians(-pan))
 for prop in ['location','rotation_euler']:B.keyframe_insert(prop,frame=fr)
s.camera=A
def world(u,v,dist):
 a=(408-v)/F;d=cos(T)-a*sin(T)
 return ((u-728)/F*dist/d,dist,Z+dist*(sin(T)+a*cos(T))/d)
def place():
 # fixed hero landmarks, then progressively smaller loose constellations
 rng=random.Random(182);R=rng.uniform
 data=[];test=[]
 def put(u,v,h,yaw,tilt,d,kind,hero=False):
  w=h*(.46*abs(cos(radians(yaw)))+.055)
  if not hero and any(abs(x-u)<(w+a)*.41 and abs(y-v)<(h+b)*.43 for x,y,a,b in test if min(h,b)/max(h,b)>.56):return False
  test.append((u,v,w,h))
  p=world(u,v,d);S=(world(u,v-h/2,d)[2]-world(u,v+h/2,d)[2])/2.15
  data.append((p,S,yaw,tilt,R(-4,4),kind,h));return True
 for row in [(156,210,240,6,1.2,7.12,0),(70,342,156,-48,1,11,3),(305,118,119,4,4,13,1),(289,355,154,19,1,10.1,4),(381,434,133,-15,3,12.2,6),(223,408,125,-55,5,14.2,0),(163,479,86,21,4,16.1,2),(1161,326,166,-24,-3,9.6,1),(1126,476,126,13,-3,13,5),(1397,190,222,-26,2,6.57,2),(1328,417,191,44,-3,9.25,7),(1039,414,140,-29,0,11.95,6),(1193,99,125,34,-1,14,4),(956,500,99,-14,-3,18,0),(558,105,64,35,0,24,2)]:
  put(*row,True)
 for side in [-1,1]:
  for num,h0,h1,r0,r1,v0,v1 in [(19,95,187,392,802,-60,609),(76,51,102,227,782,-45,618),(146,27,65,134,761,51,625),(165,18,43,113,555,132,625),(155,10,26,121,448,203,597),(69,25,56,2,358,-35,305),(110,11,29,4,212,143,382),(143,6,16,0,216,258,393)]:
   n=0
   for tries in range(num*10):
    h=R(h0,h1);v=R(v0,v1);x=R(r0,r1)
    if v+h*.5>R(607,640) or (v+h*.5>R(375,411) and x<h*.22+119+20*sin(v*.021)):continue
    if x<150 and 90<v<238 and rng.random()<.43:continue
    if x>535 and v<510 and h<55 and rng.random()<.7:continue
    if 390<x<515 and v<253 and rng.random()<.6:continue
    if v<225 and h<24 and x>181:continue
    if x>601 and side<0 and v>480 and rng.random()<.74:continue
    d=R(1470,2200)/h
    if put(728+x*side,v,h,R(-76,76),R(-4,4),d,rng.randrange(8)):
     n+=1
     if n==num:break
 # carve out the two backlights, break up the edge of the torrent
 kept=[]
 for j,row in enumerate(data):
  (x,d,z),sc,yaw,tilt,lean,kind,h=row
  du=cos(T)*d+sin(T)*(z-Z);u=x*F/du;v=408-F*((z-Z)*cos(T)-d*sin(T))/du
  chance=.12+.15*(v<260)+.38*math.exp(-((u+103)/130)**2-((v-140)/140)**2)+.13*(abs(u)>501)
  if j>=15 and rng.random()<chance: continue
  if j>=15 and abs(u)>230 and v<323 and h>94 and rng.random()<.45:continue
  if j>=15 and abs(u)<165 and v+h*.5>382 and h>56:continue
  if j>=15 and v>420 and h>87 and rng.random()<.15:continue
  if any((x-X)**2+(d-D)**2<(.365*(sc+S))**2 and abs(z-H)<(sc+S)*.89 for (X,D,H),S,*_ in kept):continue
  kept.append(row)
 # clear the west floodlights including the travelling camera's horizontal sight line
 final=[]
 for q in kept:
  (x,d,z),sc,yaw,tilt,lean,kind,h=q
  du=cos(T)*d+sin(T)*(z-Z);u=x*F/du+728;v=408-F*((z-Z)*cos(T)-d*sin(T))/du
  if d<49 and -40<u<110 and v+h*.56>526 and v-h*.54<589:continue
  final.append(q)
 return final
layout=place()
print('DOORS',len(layout),flush=True)
gatecol=col('02   Torii  |  巨阙')
def gate(wood,trim,cap):
 g=Mesh()
 for k in [-1,1]:
  x=k*15.45
  g.rod((k*17.3,175,0),(k*13.05,175,60),1.84,wood,48,1.49)
  for z,r,h in [(14.8,1.99,2.3),(17.1,2.08,.38),(17.54,1.87,.25),(57.73,1.68,.66),(58.37,1.84,.28)]:
   at=lambda a:(k*(17.3-4.25*a/60),175,a)
   g.rod(at(z),at(z+h),r,trim,48)
  g.box((k*13.18,175,58.27),(4.2,4.2,.45),trim)
  g.box((k*15.11,175,55.5),(1.82,2.45,.7),wood)
  g.box((k*10.97,175,55.5),(1.85,2.48,.7),wood)
 g.box((0,175,53.25),(44.8,2.02,2.87),wood)
 g.box((0,175,56.5),(2.84,1.65,4),wood)
 def roof(z0,z1,w1,w2,depth,mat):
  v=[];f=[]
  for j in range(61):
   t=j/30-1
   for w,y,z in [(w1,-depth,z0),(w1,depth,z0),(w2,depth,z1),(w2,-depth,z1)]:
    x=t*w;v.append((x,175+y,z+.19*(x/25)**2+2.22*(x/25)**6))
   if j:
    for i in range(4):
     a=4*j+i;b=4*j+(i+1)%4;f.append((a-4,b-4,b,a))
  f.extend([(3,2,1,0),(240,241,242,243)]);g.add(v,f,mat)
 roof(58.34,60.76,21.53,22.8,1.82,wood)
 roof(60.73,61.02,23.75,24.42,2.18,trim)
 roof(60.99,62.04,24.26,25.36,2.36,cap)
 return g.out('御門  |  双柱・貫・反笠木')
if clay:
 m=shader('clay',(.43,.43,.43));c=shader('graphite',(.175,.175,.175))
 gate(c,c,c)
 col('悬门')
 g=Mesh()
 for p,sc,a,b,e,k,h in layout:
  g.box(p,(.99*sc,.097*sc,2.15*sc),m,rot(e,b,a))
 g.out('分布')
 col('球场')
 g=Mesh()
 g.box((0,85,-.1),(340,260,.2),m)
 g.box((0,110,1.08),(102,8,2.16),m)
 for j in range(8):g.box((0,107+j*.76,2.31+j*.36),(102,.78,.36),m)
 g.box((0,114,6.5),(38,4,3.1),m)
 for i in range(-4,5):g.box((i*5.1,109,7),(.45,.45,5.48),m)
 for j in range(-20,20):
  h=9.48+1.12*(j/20)**6;g.box((j*1.15+.575,110,h),(1.16,11,.68),m)
 for i in [-1,1]:g.rod((i*36,50,0),(i*36,50,9),.14,m);g.box((i*36,50,9),(3,.35,1.5),m)
 g.out('看台')
 lamp('灯',(-15,6,49),(0,80,0),(1,1,1),3,.2,'SUN')
 s.world.color=(.54,.54,.54)
 render('检查/01_灰模.png',A,3)
 render('临时/推轨.png',B,2,1024,504,1)
 print('RESULT',len(layout));sys.exit(0)


import bmesh
def node(nt,typ,x,y=0,**kw):
 n=nt.nodes.new('ShaderNode'+typ);n.location=(x,y)
 for k,v in kw.items():setattr(n,k,v)
 return n
def into(nt,src,dest):
 if isinstance(src,bpy.types.NodeSocket):nt.links.new(src,dest)
 else:dest.default_value=src
def mix(nt,x,y,fac,c,d,mode='MIX'):
 n=node(nt,'MixRGB',x,y,blend_type=mode)
 for i,v in enumerate([fac,c,d]):into(nt,v,n.inputs[i])
 return n.outputs[0]
def calc(nt,x,y,op,a,b):
 n=node(nt,'Math',x,y,operation=op)
 into(nt,a,n.inputs[0]);into(nt,b,n.inputs[1]);return n.outputs[0]
def rngmap(nt,x,y,val,lo,hi,a,b):
 n=node(nt,'MapRange',x,y)
 for i,v in enumerate([val,lo,hi,a,b]):into(nt,v,n.inputs[i])
 return n.outputs[0]
def noise(nt,x,y,co,scale,detail=4,rough=.65,distort=.28):
 n=node(nt,'TexNoise',x,y);into(nt,co,n.inputs[0])
 for k,v in zip(('Scale','Detail','Roughness','Distortion'),(scale,detail,rough,distort)):n.inputs[k].default_value=v
 return n.outputs[0]
def bump(nt,h,bs,dist=.003,strength=.47):
 n=node(nt,'Bump',-288,-121);n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=dist
 nt.links.new(h,n.inputs['Height']);nt.links.new(n.outputs[0],bs.inputs['Normal'])
def patina(name,c,axis=(16,26,2.6),rough=.51,metal=0):
 m=shader(name,c,rough,metal)
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 co=node(nt,'TexCoord',-1650,230).outputs['Object']
 v=node(nt,'VectorMath',-1420,-90,operation='MULTIPLY');nt.links.new(co,v.inputs[0]);v.inputs[1].default_value=axis
 grain=noise(nt,-1160,-190,v.outputs[0],2.45,3,.6,1.27)
 gr=rngmap(nt,-945,-190,grain,.284,.728,.24,1.5)
 offset=node(nt,'VectorMath',-1580,582,operation='ADD')
 nt.links.new(co,offset.inputs[0]);into(nt,calc(nt,-1830,750,'MULTIPLY',node(nt,'ObjectInfo',-2050,755).outputs['Random'],9.62),offset.inputs[1])
 stain=noise(nt,-1340,381,offset.outputs[0],4.31,6.5,.703,.39)
 wear=rngmap(nt,-1100,500,stain,.331,.382,1,0)
 bruise=rngmap(nt,-1010,180,stain,.27,.74,.23,1.31)
 var=node(nt,'ObjectInfo',-1350,801).outputs['Random']
 gain=rngmap(nt,-1020,854,var,0,1,.58,1.6)
 paint=mix(nt,-850,434,wear,(*c,1),(.043,.028,.021,1))
 l=mix(nt,-636,491,1,paint,gr,'MULTIPLY')
 l=mix(nt,-416,533,1,l,bruise,'MULTIPLY');l=mix(nt,-201,530,1,l,gain,'MULTIPLY')
 nt.links.new(l,bs.inputs['Base Color'])
 bump(nt,mix(nt,-536,-50,.55,stain,grain),bs)
 nt.links.new(rngmap(nt,-595,-351,stain,.30,.59,min(.96,rough+.26),rough-.14),bs.inputs['Roughness'])
 return m
def mist(m,level=.047):
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 d=node(nt,'CameraData',-1110,-665).outputs['View Distance']
 v=rngmap(nt,-850,-677,d,5,135,0,level)
 v2=rngmap(nt,-850,-961,d,130,285,0,level*.57)
 bs.inputs['Emission Color'].default_value=(.236,.563,1,1);nt.links.new(calc(nt,-587,-740,'ADD',v,v2),bs.inputs['Emission Strength'])
 return m
tor=patina('神木 | 焦杉',(.019,.011,.01),(.16,.42,.071),.79)
rim=patina('神木 | 旧青铜',(.041,.041,.035),(.28,.4,.66),.64,.61)
zc=shader('神木 | 铁皮包角',(.026,.032,.04),.56,.65)
for m in (tor,rim,zc):
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.00285,.00591,.012,1);bs.inputs['Emission Strength'].default_value=1
gate(tor,rim,zc)
col('03   Weather  |  远云与地平线')
def ceiling():
 g=Mesh();uv=[];n=128
 for j in range(n+1):
  for i in range(n+1):
   u=i/n;v=j/n;uv.append((u,v))
   p=Vector((1.92*(u-.5),cos(T)-sin(T)*(v-.5)*1.152,sin(T)+cos(T)*(v-.5)*1.152))
   g.v.append(tuple(p.normalized()*975))
   if j*i:
    a=j*(n+1)+i;g.f.append((a-n-2,a-n-1,a,a-1));g.idx.append(0)
 m=shader('气旋辐亮度 | 程序烘焙',(.05,.1,.2));nt=m.node_tree;nt.nodes.clear()
 out=node(nt,'OutputMaterial',260)
 emit=node(nt,'Emission',0);im=node(nt,'TexImage',-337)
 im.image=bpy.data.images.load(str(root/'工程/雷层.png'));im.image.pack();im.image.filepath='//雷层.png'
 emit.inputs[1].default_value=1.021
 nt.links.new(im.outputs[0],emit.inputs[0]);nt.links.new(emit.outputs[0],out.inputs[0]);m.cycles.emission_sampling='NONE'
 g.mats.append(m);o=g.out('上空 975 m  |  层积云弧幕');me=o.data;layer=me.uv_layers.new(name='SkyUV')
 for loop in me.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
 o.visible_shadow=False;o.visible_diffuse=False
ceiling()
# All door assets share component meshes with baked micro bevels.
palette=[(.167,.235,.149),(.091,.085,.072),(.102,.185,.195),(.112,.151,.163),(.287,.31,.293),(.162,.126,.108),(.22,.274,.289),(.064,.108,.096)]
wood=[mist(patina('旧漆 | '+n,c)) for n,c in zip(['橄榄','胡桃','孔雀','靛灰','灰白','古棕','青瓷','松绿'],palette)]
iron=mist(patina('锁片 | 铁锈',(.092,.085,.071),(4,3,6),.35,.67))
brass=mist(shader('圆柄 | 黄铜',(.48,.295,.128),.234,.8))
nickel=mist(shader('门牌 | 银镍',(.418,.456,.499),.238,.84))
gasket=mist(shader('封条 | 沥青',(.019,.021,.021),.71))
glass=shader('敲花玻璃 | 云的反射',(.065,.18,.27),.122,.21)
bs=glass.node_tree.nodes.get('Principled BSDF');bs.inputs['Transmission Weight'].default_value=.39;bs.inputs['IOR'].default_value=1.5
nt=glass.node_tree
bump(nt,noise(nt,-540,-120,node(nt,'TexCoord',-810).outputs['Object'],107,2),bs,.0016,.32)
v=rngmap(nt,-599,390,node(nt,'ObjectInfo',-880,470).outputs['Random'],.70,.99,.005,.154)
v=calc(nt,-360,420,'MULTIPLY',v,rngmap(nt,-570,719,noise(nt,-826,722,node(nt,'TexCoord',-1080,653).outputs['Object'],5,6),.285,.718,.14,1.07))
bs.inputs['Emission Color'].default_value=(.209,.488,1,1);nt.links.new(v,bs.inputs['Emission Strength'])
ink=shader('珐琅 | 章号',(.55,.70,.78),.352,.34,.20)
def door(k,lod,variant):
 # canonical slab 2.15 m high. +Y to back. Right hand and left hand furniture.
 w=wood[(k+variant*3)%len(wood)];tr=wood[(k+variant*3)%len(wood)] if k not in (3,7) else iron
 g=Mesh()
 # Joinery allowance in the frame recess prevents stacked faces at trim joints.
 def box(p,d,ma,r=None):
  x,y,z=p;w,b,l=d
  if b>.033:
   w+=.0018+(len(g.v)%13)*.000061
   l+=.0027+(len(g.v)%11)*.000071
   b+=(len(g.v)%17)*.000307
  elif b<=.033:
   b+=.0001*(len(g.v)%9)
  g.box((x,y,z),(w,b,l),ma,r)
 hnd=brass if k in (0,1,5,6) else nickel
 flip=1 if k%3 else -1
 if lod==2:
  box((0,0,0),(.971,.084,2.13),w)
  if k==2:box((0,-.048,.417),(.687,.015,.83),glass)
  return g.make('Dust %d-%d'%(k,variant))
 for sign in (-1,1):
  box((.436*sign,0,0),(.119,.095,2.148),w)
  box((.479*sign,0,0),(.042,.13,2.151),tr)
 for z,H in [(-.989,.166),(.992,.163)]:box((0,0,z),(.754,.095,H),w)
 def panel(x,z,width,height,raised=True):
  box((x,0,z),(width,.048,height),w)
  for sign in (-1,1):
   box((x+sign*(width/2-.016),0,z),(.032,.097,height),tr)
   box((x,0,z+sign*(height/2-.016)),(width-.064,.097,.032),tr)
   if lod==0:
    box((x+sign*(width/2-.042),0,z),(.019,.076,height-.064),tr)
    box((x,0,z+sign*(height/2-.042)),(width-.102,.076,.019),tr)
  if raised and width>.26:box((x,0,z),(width-.144,.072,height-.144),w)
 if k in (0,4):
  panel(0,.002,.754,1.817,True)
  if k==0:
   for sign in (-1,1):
    box((sign*.306,0,0),(.042,.097,1.689),w)
    box((0,0,sign*.821),(.61,.104,.048),w)
    for j in [-1,1]:box((sign*.305,0,j*.82),(.066,.127,.062),tr)
   box((0,-.044,-.79),(.579,.034,.026),w)
  if k==4:
   for sign in (-1,1):
    for dz in (-.264,.264):
     g.beam((0,-.045,dz),(.205*sign,-.045,0),.019,.018,tr)
 elif k==1:
  for j in [-1,1]:
   for z,ht in [(.578,.665),(.043,.405),(-.532,.737)]:panel(.188*j,z,.376,ht)
 elif k in [2,3]:
  z=.423;Ht=.975
  box((0,0,z),(.75,.021,Ht),glass)
  panel(0,-.486,.754,.84,True)
  n=3 if k==2 else 2
  for j in range(n+1):
   box(((j/n-.5)*.716,0,z),(.037,.101,Ht),tr)
   box((0,0,z+(j/n-.5)*(Ht-.038)),(.693,.089,.038),tr)
 elif k==5:
  panel(0,.63,.754,.56)
  for j in [-1,1]:panel(.188*j,-.276,.376,1.249)
 elif k==6:
  panel(0,-.52,.754,.772)
  panel(0,.387,.754,1.046)
  if lod==0:
   for sign in [-1,1]:
    for i in range(18):
     pos=lambda t:(.268*cos(t*pi/18),sign*.043,.542+.206*sin(t*pi/18))
     g.rod(pos(i),pos(i+1),.017,tr)
    for j in [-1,1]:box((j*.268,sign*.043,.29),(.033,.03,.51),tr)
    box((0,sign*.043,.038),(.565,.03,.03),tr)
 else:
  box((0,.016,0),(.75,.044,1.823),gasket)
  for j in range(24):box((0,-.018,.869-j*.0753),(.747,.067,.052),w,rot(-32))
  box((0,0,-.042),(.753,.118,.095),tr)
 x=flip*.409
 for sign in (-1,1):
  box((x,sign*.054,-.068),(.086,.019,.231),iron)
  g.rod((x,.083*sign,-.075),(x,.053*sign,-.075),.026,hnd,12)
  g.rod((x,.089*sign,-.076),(x,.082*sign,-.076),.009,gasket,8)
  g.rod((x,.045*sign,.002),(x,.128*sign,.002),.021,hnd,12)
  if k in (0,1,4):
   g.rod((x,.104*sign,.002),(x,.142*sign,.002),.032,hnd,16,.044)
   g.rod((x,.141*sign,.002),(x,.163*sign,.002),.044,hnd,16,.023)
  else:g.rod((x,.122*sign,.002),(x-flip*.155,.122*sign,.002),.019,hnd,12,.016)
  if lod==0:
   for z in [-.153,.031]:g.rod((x,.060*sign,z),(x,.068*sign,z),.006,nickel)
 for z in [-.806,.02,.771]:
  box((-.455*flip,0,z),(.099,.133,.113),iron)
  g.rod((-.509*flip,0,z-.076),(-.509*flip,0,z+.076),.023,hnd,12)
 if k in (0,6):
  box((0,-.057,.99),(.181,.028,.088),iron)
  box((0,-.073,.99),(.158,.007,.069),ink)
  for ii in range(3):
   x=-.047+ii*.047
   for jj,part in enumerate(['abcedf','bc','abged','abgcd','fgbc','afgcd','afgedc','abc','abcdefg','abfgcd'][(ii*3+k+variant+1)%10]):
    # enamel digits
    xa,za={'a':(0,.023),'b':(.013,.012),'c':(.013,-.012),'d':(0,-.023),'e':(-.013,-.012),'f':(-.013,.012),'g':(0,0)}[part]
    box((x+xa,-.079,.99+za),(.007 if xa else .031,.005,.023 if xa else .006),gasket)
 if k in (0,3,7):
  for z in (-.942,.928):
   box((0,-.055,z),(.98,.027,.049),iron)
   for x in (-.43,-.332,.332,.43):g.rod((x,-.067,z),(x,-.078,z),.011,hnd)
 me=g.make('Wood %d-%d-%d'%(k,lod,variant))
 if lod==0:
  bm=bmesh.new();bm.from_mesh(me)
  bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_length()>.09 and not (abs(e.calc_length()-.158)<.0001 and e.verts[0].co.z>.93)],offset=.005,segments=2,affect='EDGES',clamp_overlap=True)
  bm.to_mesh(me);bm.free();me.update()
 return me
C0=col('04   Threshold  |  近门 · 风摆');C1=col('05   Choir  |  中景 · 门廊');C2=col('06   Dust  |  云端 · 门海')
meshes={};rng=random.Random(281)
for i,(p,sc,a,b,e,k,h) in enumerate(layout):
 lod=0 if h>85 else (1 if h>25 else 2)
 C=[C0,C1,C2][lod]
 key=k,lod,0 if i<15 else rng.randrange(3)
 if key not in meshes:meshes[key]=door(*key)
 o=obj('D %04d  |  '%i+['橄榄','胡桃','玻璃','花窗','菱纹','古棕','拱门','百叶'][k],meshes[key],p)
 o.scale=(sc,)*3;o.rotation_euler=tuple(map(radians,(e,b,a)))
 if lod==0 or (h>49 and i%3==0):
  phase=rng.uniform(0,2*pi);period=rng.uniform(69,119);amp=(1 if i<15 else .57)*rng.uniform(.68,1.17)
  if i==0:phase=-.608;period=92;amp=1.06
  for f in range(-5,109,6):
   v=sin(phase+f*2*pi/period);w=cos(phase+.84+f*2*pi/period)
   r=rot(e+w*2.7*amp,b+v*3.3*amp,a+(v*8-w*3)*amp)
   o.rotation_euler=r.to_euler()
   o.location=Vector(p)+(rot(e,b,a)-r)@Vector((0,0,1.03*sc))+Vector((.026*v,0,.04*w))*amp
   o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
print('MESHES',len(meshes),len(C0.objects),len(C1.objects),len(C2.objects),flush=True)


concrete=shader('预制看台',(.237,.271,.287),.69)
steel=shader('镀锌骨架',(.423,.471,.473),.342,.43)
blue=shader('顶棚蓝灰',(.089,.139,.17),.475,.39)
wall=shader('熟石灰',(.51,.47,.391),.74)
hall=shader('玻璃幕墙',(.039,.077,.088),.183,.46)
black=shader('通道',(.013,.017,.024),.67)
seats=[shader('座椅 '+str(i),c,.353) for i,c in enumerate([(.286,.171,.072),(.421,.314,.152),(.28,.414,.433),(.063,.196,.237)])]
led=shader('钨丝',(.99,.64,.324),.203,0,3)
blueLED=shader('冷白路灯',(.628,.846,1),.2,0,6.8)
red=shader('落日的边线',(.998,.103,.042),.6,0,2.02)
col('07   Grandstand  |  南看台')
def stands():
 g=Mesh();box=g.box;rod=g.rod
 R=random.Random(854)
 for mid,N in [(-37.1,6),(0,10),(37.1,6)]:
  width=N*4.39
  box((mid,110,1.02),(width,7.91,2.03),black)
  for j in range(N):
   x=mid+(j-N*.5+.5)*4.39
   box((x,105.9,1.2),(4.38,.31,2.4),concrete if j%5 else wall)
   box((x,105.68,1.05),(3.52,.142,1.842),hall if j%3 else blue)
   for k in [-2,-1,0,1,2]:
    box((x+k*.859,105.561,1.08),(.063,.1,1.88),steel)
   for z in [.64,1.52,1.93]:
    box((x,105.543,z),(3.51,.118,.045),steel)
   if j in (1,4,9):
    box((x-.38,105.33,.86),(.937,.24,1.72),black)
    box((x-.38,105.21,1.79),(.943,.102,.041),steel if j!=9 else led)
   box((x+2.085,105.69,1.192),(.29,.89,2.39),wall)
   if j%2==0:
    box((x,105.275,2.117),(3.85,.026,.242),blue)
    for k in range(9):box((x-1.66+k*.238,105.25,2.127),(R.uniform(.067,.158),.022,.11),steel)
  for z in [2.25,2.396]:
   box((mid,105.563,z),(width+.07,1.06,.136),concrete)
  for j in range(8):
   y=106.27+.718*j;z=2.32+.317*j
   box((mid,y,z),(width,.728,.337),blue if j%2 else concrete)
   for b in range(N):
    x=mid+(b-N*.5)*4.39
    if b%3==0:
     for st in [0,1]:box((x+.47,y-.189+st*.371,z+.017+st*.162),(.91,.377,.155),wall)
    for n in range(2 if b%3==0 else 0,9):
     xx=x+(n+.48)*.4822
     m=seats[R.choice([0,0,1,0,1]) if not mid else (2 if mid<0 else 3)]
     box((xx,y-.02,z+.32),(.412,.408,.074),m)
     box((xx,y+.182,z+.486),(.414,.062,.33),m,rot(-9))
     box((xx,y+.197,z+.652),(.32,.064,.062),m)
  for y,z in [(105.61,2.4),(111.996,4.755)]:
   for h in [.33,.89]:rod((mid-width*.5,y,z+h),(mid+width*.5,y,z+h),.039,steel)
   for j in range(2*N+1):
    x=mid-width*.5+j*2.195;rod((x,y,z),(x,y,z+.923),.038,steel)
  for k in [-1,1]:
   x=mid+k*(width*.5-.084)
   g.beam((x,105.525,2.33),(x,112.53,5.24),.194,.225,wall)
   g.beam((x,105.525,3.31),(x,112.53,6.16),.073,.053,steel)
   for j in range(8):rod((x,105.68+j*.86,2.39+j*.345),(x,105.68+j*.86,3.39+j*.345),.036,steel)
 for x in [-22.98,22.98]:
  box((x,109.4,1.6),(2.19,6.76,3.2),black)
  for j in range(22):
   box((x,105.2+j*.317,.112+j*.218),(1.776,.341,.218),concrete)
  for k in [-1,1]:g.beam((x+.88*k,105.06,.38),(x+.88*k,112.07,5.282),.22,.48,wall)
 box((0,114.72,5.762),(36.2,4.41,2.237),black)
 for i in range(-9,10):
  x=i*1.947
  for j in range(3):box((x+(j-1)*.646,112.429,5.99),(.61,.078,1.258),R.choice([hall,black,hall,blue]) if i not in (-7,4) else (led if j==1 else hall))
  box((x+.949,112.426,5.88),(.074,.154,1.82),steel)
 box((0,112.27,6.883),(37.5,1.1,.19),steel)
 box((0,112.279,5.283),(37.56,.45,.387),concrete)
 for i in [-4,-3,-2,-1,1,2,3,4]:
  x=i*4.85
  rod((x,110.8,4.42),(x,110.8,8.15),.167,steel,12)
  g.beam((x,110.8,7.2),(x,105.15,8.56),.12,.1,steel)
 g.out('C区  |  分色座椅・栏杆・运动员通道')
 g=Mesh();box=g.box;rod=g.rod
 def at(i,dep,z):return (i*1.351,104+dep,8.562+z+.866*(i/17)**6-.019*dep)
 for i in range(-17,17):
  a=at(i,.189,.746);b=at(i+1,.189,.746);c=at(i+1,12,.746);d=at(i,12,.746)
  g.add([a,b,c,d],[(0,1,2,3)],blue)
  for dep in (0,1.37,6.15,11.12):
   for z in [0,.79]:rod(at(i,dep,z),at(i+1,dep,z),.054,steel,6)
   for i2 in (i,i+1):rod(at(i2,dep,.79),at(i+.5,dep,0),.035,steel,5)
  rod(at(i,0,.79),at(i,12,.79),.071,steel,6);rod(at(i,0,0),at(i,12,0),.056,steel,6)
  for j in range(6):
   rod(at(i,j*2,0),at(i,j*2+1,.79),.041,steel,5);rod(at(i,j*2+1,.79),at(i,j*2+2,0),.041,steel,5)
  if i%2==0:box(at(i,4,-.12),(.525,.489,.16),hall)
 g.out('风之弦  |  弧形檐口与四榀三角钢桁架')
stands()
col('08   Earth  |  地平线')
def skyline():
 R=random.Random(563);u=R.uniform;g=Mesh()
 leaf=shader('风暴前 | 叶',(.023,.043,.033),.84);bark=shader('树皮',(.035,.031,.023))
 for i in range(215):
  x=u(-170,170);d=u(128,158);z=u(2.68,6.30)+min(abs(x)*.02,1.59)
  g.rod((x,d,0),(x+u(-.21,.21),d,z),.112,bark,6,.052)
  for j in range(8):
   X=x+u(-2.31,2.31);Y=d+u(-2,2);H=z+u(-1.98,1.73)
   g.rod((x,d,z*.51),(X,Y,H),.042,bark,5,.016)
   for k in range(4):
    q=X+u(-1,1);r=Y+u(-.9,.9);a=H+u(-.87,.95)
    radius=u(.32,.826)
    pts=[(q+u(-.2,.2),r,a+radius),(q,r,a-radius)]+[(q+radius*cos(w*pi/3),r+radius*sin(w*pi/3),a+u(-.35,.35)) for w in range(6)]
    fs=[]
    for w in range(6):fs+=[(0,2+w,2+(w+1)%6),(1,2+(w+1)%6,2+w)]
    g.add(pts,fs,leaf)
    for a1 in range(9):
     ang=u(0,2*pi);rr=radius*u(.71,1.57)
     X1=q+cos(ang)*rr;Z1=a+sin(ang)*rr
     g.add([(X1-.13,r,Z1-.06),(X1+.14,r+.2,Z1-.13),(X1+.08,r-.15,Z1+u(.09,.26))],[(0,1,2)],leaf)
 for j in range(230):
  x=u(-213,213);z=u(3,12.25);y=u(198,250)
  g.box((x,y,z/2),(u(2,11),u(6,10),z),black)
  if j%3==0:
   g.box((x,y,z+.1),(u(.75,4.3),.14,.081),red)
   for k in range(4):g.box((x+u(-1.6,1.6),y-5.2,z-u(1,4)),(.22,.16,.19),led)
 for x in [-65,-58,74,78,89]:
  g.box((x,202,12.41),(u(4,15),.6,.11),red)
 for x in [-90,-73,-53,-33,52,85,102]:
  g.rod((x,122,0),(x,122,5),.062,steel)
  g.box((x,122,5),(.342,.211,.132),blueLED)
 for x in (-36,-29,31,39):
  g.rod((x,107,0),(x,107,12.8),.065,steel,8,.045)
 for k in (-1,1):
  for i in range(2):
   x=k*(43+i*5);d=63+i*16
   for sign in (-1,1):
    g.rod((x+sign*3.66,d,0),(x+sign*3.66,d,2.44),.063,wall)
    g.rod((x+sign*3.66,d+1.67,0),(x+sign*3.66,d,2.44),.046,steel)
   g.rod((x-3.66,d,2.44),(x+3.66,d,2.44),.066,wall)
   for j in range(39):
    xx=x-3.6+j*.188;g.rod((xx,d+1.67,.03),(xx,d+.051,2.43),.008,steel,4)
   for j in range(14):
    y=d+1.67-j*.115;g.rod((x-3.65,y,.17*j),(x+3.65,y,.17*j),.008,steel,4)
 g.out('林线  |  球门・旗杆・远楼')
skyline()
col('09   Pitch  |  风过草地')
turf=[shader('草皮 '+str(j),c,.77) for j,c in enumerate([(.029,.069,.047),(.081,.166,.105),(.481,.576,.434),(.023,.058,.027)])]
for m in turf:
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');co=node(nt,'TexCoord',-1310).outputs['Object']
 t=noise(nt,-940,172,co,14.2,3,.641)
 nt.links.new(mix(nt,-431,222,1,bs.inputs[0].default_value[:],rngmap(nt,-670,304,t,.342,.719,.37,1.43),'MULTIPLY'),bs.inputs[0]);bump(nt,t,bs,.018,.729)
 bs.inputs['Specular IOR Level'].default_value=.029
 bs.inputs['Roughness'].default_value=.99
g=Mesh()
for i in range(-27,28):g.box((i*3.75,60,-.116),(3.751,162,.232),turf[i%2])
for y in [8.26,19.75,48,91.69]:g.box((0,y,.012),(108,.168,.023),turf[2])
g.box((-4.54,25.91,.016),(.14,36,.019),turf[2])
for x in [-35,35]:g.box((x,51,.003),(.159,89,.005),turf[2])
for j in range(128):
 a=(j+.5)*pi/64;g.box((9.15*cos(a),48+9.15*sin(a),.003),(.145,.46,.006),turf[2],rot(0,0,math.degrees(a)))
g.box((0,97,-.074),(177,8.34,.171),concrete)
g.out('修剪纹与中线')
def wind():
 # tapered two-segment ribbons. An advancing phase offset drives two orthogonal modes.
 N=64500
 rng=np.random.default_rng(9384);R=lambda:rng.random(N)
 y=1.74+14*(R()**1.61);x=(R()-.5)*(y+1.8)*1.75
 h=(.036+.076*R()**2)*(.91+.26*np.sin(x*4-y*2)*np.cos(y*6.7+x*.11))
 h*=np.where(y<6.7,1.54,.83)
 w=.0027+.0062*R();dx=h*(R()-.23);dy=h*(R()-.57)
 t=R()*pi;wx=w*np.cos(t);wy=w*np.sin(t)
 p=np.empty((N,5,3),np.float32)
 for i,(z,sg) in enumerate([(0,1),(0,-1),(.58,-.72),(.58,.72),(1,0)]):
  p[:,i]=np.stack((x+wx*sg+z*z*dx,y+wy*sg+z*z*dy,h*z),1)
 f=np.arange(N)[:,None]*5
 faces=np.vstack((f+[0,1,2,3],f+[3,2,4,4])) # compact indexed leaves
 me=bpy.data.meshes.new('草叶')
 me.from_pydata(p.reshape(-1,3).tolist(),[],(f+[0,1,2,3]).tolist()+(f+[3,2,4]).tolist())
 for m in turf:me.materials.append(m)
 mats=np.where((np.abs(y-8.26)<.098)|((np.abs(x+4.54)<.087)&(y>8.26)),2,np.where(R()<.27,3,(np.floor((x+1.875)/3.75).astype(int)%2)))
 me.polygons.foreach_set('material_index',np.tile(mats,2).astype('int32'))
 me.validate();me.update()
 o=obj('风场  |  64,500 片草・双相弯曲',me);o.shape_key_add(name='静息')
 phase=x*2.36-y*1.04+np.sin(y*2.7+x*.7)+R()*1.08
 for k in range(2):
  key=o.shape_key_add(name=['阵风','回流'][k]);key.slider_min=-1
  wave=np.cos(phase+k*pi/2)[:,None]*h[:,None]*np.array([0,0,.284,.284,1])[None,:]
  q=p.copy();q[:,:,0]+=.58*wave;q[:,:,1]+=.15*wave;q[:,:,2]-=.138*wave
  key.data.foreach_set('co',q.ravel())
  for i in range(-5,114,4):key.value=sin(i*.252+k*pi/2);key.keyframe_insert('value',frame=i)
wind()
exec((root/'工程/light.py').read_text())

if stage=='look':
 render('临时/全景.png',A,7)
 render('临时/低机位.png',B,4,1152,566,1)
 render('临时/末端.png',B,4,1152,566,96)
if stage=='audit':
 sys.path.append(str(root.parent/'vendor/blender/scenario-blender-expert/scripts'))
 import bx_audit as qa
 s.frame_set(1)
 used=set()
 for o in [*gatecol.objects,*C0.objects,*C1.objects,*C2.objects]:
  if o.data in used:continue
  used.add(o.data)
  proto=obj('T',o.data)
  result=qa.deliverable([proto],profile='render',eps=.00001)
  bpy.data.objects.remove(proto,do_unlink=True)
  if result['errors'] or result['warnings'] or o.name.startswith('御') or o.name.startswith('D 0000'):
   print(o.name,o.data.name,result['errors'][:2],result['warnings'][:2],flush=True)
 print('RESULT',len(used),flush=True)

if stage=='master':
 s.camera=A;s.frame_set(1)
 s.render.resolution_x=2912;s.render.resolution_y=1432
 s.render.filepath='//renders/torii_';s.cycles.samples=32;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.028
 s.cycles.adaptive_min_samples=8
 for fr,txt in [(1,'风入球场'),(27,'掠过草尖'),(57,'门海显现'),(96,'中轴')]:s.timeline_markers.new(txt,frame=fr)
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    v=area.spaces.active;v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=13;v.clip_end=2010
    v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.shading.show_cavity=True
 txt=bpy.data.texts.new('开场 | 使用说明')
 txt.write("""万门之境   /   南看台
A 为横版定帧摄影机，首帧对应参考机位。B 为 24 fps 的贴地推轨，播放 1–96 帧。
相机切换方法为在场景属性的 Camera 中选 A 或 B。帧 96 以后的连锁启门还没有制作。
门资产分三级精度，共享网格。单件修改面板前请先将网格独立。04 近门集合与 09 草地包含风动动画。
云层在 975 米处的曲面天穹上，贴图为自算体积透射结果，已经打包。另有两团本地参与介质。
版本 Blender 5.3。外部 build.py 可重建工程。工程没有载入参考图。""")
 s['门数']=len(layout)
 s['参考用途']='仅以画面坐标和目视比对校准透视'
 s['移动摄影机']=B.name
 bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(root/'工程/万门之境.blend'),compress=True,relative_remap=False)
 print('RESULT',json.dumps(dict(objects=len(s.objects),doors=len(layout),masters=len(meshes),grass=64500,packed=[i.name for i in bpy.data.images if i.packed_file])))

