"""Doors of the Storm | Blender 5.3. Load the approved 147_雨幕精修.blend."""
from pathlib import Path
import bpy,sys,os,random,math,time,json
import numpy as np
from math import pi,sin,cos,radians,sqrt,exp,tan,atan2
from mathutils import Euler,Matrix,Vector
R=Path(__file__).resolve().parent.parent;P=R/'工程'
mode=sys.argv[sys.argv.index('--')+1]
s=bpy.context.scene;cam=s.camera
s.name='万门之境  |  147・回声'
s.frame_start=1;s.frame_end=432;s.frame_set(120)
bpy.context.preferences.filepaths.save_version=0
s.render.filepath='//frames/film_';s.render.use_persistent_data=True
s.cycles.samples=12;s.render.resolution_x=1280;s.render.resolution_y=630
s.cycles.use_animated_seed=False
exec((P/'mesh_tools.py').read_text())
metal()
hero=next(o for o in s.objects if o.name.startswith('147   |'))
doors=[o for o in s.objects if o.type=='MESH' and (o.name.startswith('D ') or o==hero)]
assert len(doors)==1393
rng=random.Random(919);u=rng.uniform
rows=[
# f, xyz, left-yaw, pitch, roll, lens, focus
(120,.081,-.637,.454,.07,19.81,0,21.38,37.189),
(136,-.059,-.543,.39,.12,19.42,-.08,21.35,31.4),
(157,-.816,.029,.232,.78,18.14,-.38,21.89,22),
(178,-1.824,.737,.269,2.19,18.24,-.53,22.38,14),
(198,-2.617,1.21,.399,3.43,18.68,-.41,22.77,9.32),
(223,-2.97,1.565,.665,4.24,18.85,-.245,23.1,7.71),
(249,-2.78,1.751,.803,3.92,18.81,-.183,23.28,8.35),
(279,-1.864,1.968,.752,2.326,18.53,.11,23.58,12.2),
(311,-.734,2.28,.539,.611,17.83,.153,24.14,21.04),
(343,-.056,2.966,.404,-.052,17.03,.079,25.67,36.62),
(383,.182,4.216,.342,-.154,15.813,.021,27.57,57.79),
(417,.242,4.955,.315,-.084,15.311,0,28.54,66.72),
(432,.244,5.026,.312,-.078,15.286,0,28.61,67.04)]
for f in range(121,433):
 x,y,z,yaw,pitch,roll,mm,focus=track(f,rows)
 a=sin((f-120)*.071)*.04*sin((f-120)/312*pi)
 key(cam,'location',f,(x,y,z+a*.069))
 key(cam,'rotation_euler',f,(radians(90+pitch+a),radians(roll),radians(yaw)))
 key(cam.data,'lens',f,mm);key(cam.data.dof,'focus_distance',f,focus)
col('15    147  |  门与门槛')
rig=obj('147・悬架',None,hero.location);rig.empty_display_size=.25
rig.scale=hero.scale;rig.animation_data_create();rig.animation_data.action=hero.animation_data.action
hero.animation_data_clear();hero.scale=(1,1,1)
hinge=obj('147・左合页',None,(-.509,0,0));hinge.parent=rig;hinge.empty_display_size=.18
hero.parent=hinge;hero.location=(.509,0,0);hero.rotation_euler=(0,0,0)
for f,a in [(1,0),(190,0),(196,-.68),(201,-.53),(215,-4.81),(233,-12.56),(251,-19.46),(269,-23.68),(290,-22.11),(329,-25.46),(365,-28.28),(398,-27.18),(432,-27.93)]:
 key(hinge,'rotation_euler',f,(0,0,radians(a)))
def gust(t):
 return 1.73+.46*sin(t*2.3)+1.55*exp(-((t-3.74)/.61)**2)+1.14*exp(-((t-6.73)/.827)**2)+1.46*exp(-((t-10.96)/1.47)**2)+.83*exp(-((t-14.29)/1.18)**2)
def ss(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def wind(f):return gust((f-1)/24)-1.73
for f in range(124,438,4):
 t=(f-120)/24;a=ss(t/.584);w=wind(f-4)
 ax=-1.51+a*(1.952*sin(t*1.416)+w*.436)
 ay=-2.1+a*(2.18+2.25*sin(t*1.94-.82)+w*1.29)
 az=-3.06+a*(2.6+4.97*sin(t*1.482-1.52)+2.66*w)
 key(rig,'rotation_euler',f,tuple(map(radians,(ax,ay,az))))
 key(rig,'location',f,(-5.34+a*(.065*w+.044*sin(t*1.9)),7.18+a*.045*sin(t*1.27),5.15+.064*a*sin(t*1.879)-interp(f,[(120,0),(136,.104),(158,.76),(184,1.47),(212,1.812),(249,1.903),(293,1.623),(339,1.414),(432,1.648)])))
for o in doors:
 if o==hero:continue
 x,d,z=o.location
 if d>71:continue
 ph=u(0,6.28);amp=u(.54,1.4);lag=u(0,.24)+d*.0054;direction=u(-3.84,4.12)
 old=tuple(o.delta_rotation_euler);off=tuple(o.delta_location)
 for f in range(121,442,10):
  t=f/24-lag;w=gust(t)-1.73;a=ss((f-121)/15)
  v=(.82*sin(1.69*t+ph)+.391*w,-1.416*w+1.023*sin(2.13*t+ph),2.86*sin(t*1.16+ph)+direction*w)
  key(o,'delta_rotation_euler',f,tuple(old[j]*(1-a)+a*radians(v[j]*amp) for j in range(3)))
  key(o,'delta_location',f,(off[0]*(1-a)+a*w*.042,off[1],off[2]+a*.027*sin(t*1.878+ph)))
grass=next(o for o in s.objects if o.name.startswith('风场'))
for j,k in enumerate(grass.data.shape_keys.key_blocks[1:]):
 initial=k.value
 for f in range(120,437,3):
  t=(f-120)/24;phase=111*.252+j*pi/2+t*5.41+.12*sin(1.62*t)
  key(k,'value',f,initial*(1-ss(t/.343))+ss(t/.343)*sin(phase)*(.83+.16*min(wind(f)+.23,1.06)))
for o in list(s.objects):
 if o.name.startswith(('檐下 |','导流 |')):
  key(o,'scale',120,tuple(o.scale));key(o,'scale',133,(.0002,)*3)
frame=bpy.data.materials['147  |  雨浸青漆'];edge=bpy.data.materials['锁片 | 铁锈'];bronze=bpy.data.materials['旧金 | 车纹']
g=Mesh()
for sign in [-1,1]:
 g.box((sign*.51,.084,0),(.044,.129,2.174),frame)
 g.box((sign*.518,.016,0),(.034,.032,2.178),edge)
 g.box((sign*.489,.07,0),(.015,.035,2.144),bronze)
 g.box((0,.079,sign*1.084),(1.055,.119,.044),frame)
 g.box((0,.014,sign*1.09),(1.061,.033,.025),edge)
for z in [-.8,.02,.775]:
 g.rod((-.509,0,z-.086),(-.509,0,z+.083),.025,bronze,16)
 g.box((-.522,.028,z),(.03,.057,.128),edge)
surround=g.out('147・门楣及止口');surround.parent=rig
for f,size in [(1,.0001),(120,.0001),(121,.0001),(150,.8),(168,1)]:key(surround,'scale',f,(size,size,size))
def ember(name,col,curve):
 m=bpy.data.materials.new(name);nt=m.node_tree;nt.nodes.clear()
 out=node(nt,'OutputMaterial',344);em=node(nt,'Emission',0)
 em.inputs[0].default_value=(*col,1);nt.links.new(em.outputs[0],out.inputs[0])
 m.cycles.emission_sampling='NONE'
 for f,w in curve:key(em.inputs[1],'default_value',f,w)
 return m,em
curve=[(1,0),(191,0),(198,.182),(207,.927),(217,2.03),(229,1.41),(246,1.252),(274,.791),(310,.63),(358,.41),(432,.23)]
gold,em=ember('147・狭缝里的日光',(1,.383,.109),curve)
nt=gold.node_tree;co=node(nt,'TexCoord',-1340).outputs['Object']
texture=noise(nt,-1050,142,co,3.42,5.75,.671,.37)
sep=node(nt,'SeparateXYZ',-986,673);nt.links.new(co,sep.inputs[0])
gain=rngmap(nt,-760,581,sep.outputs[0],-.24,.492,.031,1.1)
mottle=rngmap(nt,-702,170,texture,.293,.692,.15,1.01)
v=mix(nt,-497,379,gain,(.131,.019,.002,1),(1,.499,.159,1))
nt.links.new(mix(nt,-218,361,1,v,mottle,'MULTIPLY'),em.inputs[0])
g=Mesh();g.box((0,.075,0),(.986,.014,2.129),gold)
ret=g.out('147・门背光井');ret.parent=rig;ret.visible_shadow=False
for f,h in [(1,True),(178,True),(179,False)]:key(ret,'hide_render',f,h);key(ret,'hide_viewport',f,h)
for name,p,tgt,pow,w,h in [('内缘',(.445,-.092,.036),(.537,-.053,.05),.405,.107,1.978),('余烬',(.62,-.437,.03),(.266,-.21,-.16),.542,.071,1.79)]:
 l=lamp('147・'+name,p,tgt,(1,.338,.082),0,w)
 l.parent=rig;l.data.shape='RECTANGLE';l.data.size_y=h
 for f,b in curve:key(l.data,'energy',f,pow*b*ss((f-200)/13))

col('16   Answer   |   微光的回音')
groups=[]
for j in range(17):
 start=229+j*5
 arr=[(1,0),(start,0),(start+8,.12),(start+17,1.08),(start+26,.68),(start+51,.43),(start+78,.328),(417,.169),(432,.13)]
 m,e=ember('回音 %02d'%j,(1,u(.28,.52),u(.053,.153)),arr)
 groups.append(m)
answers=[]
for o in doors:
 x,d,z=o.location
 if o==hero or d<9.1 or d>158 or z/d>1.02:continue
 chance=.24 if d<26 else (.317 if d<76 else .377)
 if rng.random()>chance:continue
 latency=math.hypot((x/d+.434)*.7,(z/d-.586)*.97)*7.81+math.log(d/9)*2.37
 j=int(min(16,max(0,latency+u(-2.59,2.63))))
 if d<17 and x<0:j=rng.randrange(3)
 g=Mesh();sg=rng.choice([-1,1]);r=u(.008,.023)*(1 if d<44 else 1.66)
 m=groups[j]
 g.box((sg*.491,0,u(-.044,.044)),(r,.151,u(1.073,2.047)),m)
 if rng.random()<.38:g.box((sg*.176,-.051,-1.055),(.616,.034,r*.688),m)
 slit=g.out('回声 %02d  |  '%j+o.name);slit.parent=o;slit.visible_shadow=False
 for f,h in [(1,True),(229+j*5,True),(230+j*5,False)]:key(slit,'hide_render',f,h);key(slit,'hide_viewport',f,h)
 answers.append((o,j,sg))
print('RESPONDERS',len(answers),flush=True)
if (P/'beyond.py').exists():exec((P/'beyond.py').read_text())
for f,title in [(121,'余雷・侧移'),(191,'止口松动'),(216,'第一线光'),(244,'门阵呼应'),(310,'天穹松动'),(368,'彼方'),(414,'余音')]:s.timeline_markers.new(title,frame=f)
s.frame_set(120)
if mode=='save':
 s.frame_set(1);s['回响数量']=len(answers)
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'万门之境_正片.blend'),compress=True,relative_remap=False)
elif mode=='block':
 s.render.engine='BLENDER_WORKBENCH';s.render.use_compositing=False
 s.display.shading.color_type='MATERIAL';s.display.shading.light='STUDIO'
 for o in s.objects:
  if '薄雾' in o.name:o.hide_render=True
 for f in [120,157,191,213,247,284,320,368,398,432]:
  s.frame_set(f);s.render.resolution_x=640;s.render.resolution_y=315
  s.render.filepath=str(R/f'缓存/block{f}.png');bpy.ops.render.render(write_still=True)
elif mode.startswith('proof'):
 for f in [int(i) for i in mode[5:].split('_')]:
  s.frame_set(f);s.cycles.samples=6;s.render.resolution_x=1000;s.render.resolution_y=492
  s.render.filepath=str(R/f'缓存/试{f}.png');bpy.ops.render.render(write_still=True)
print('RESULT',mode)
