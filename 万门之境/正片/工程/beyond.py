"""A second horizon, two strata of cloud rolling apart and a stair up to a distant leaf.
Executed only by film.py. Every reveal is rendered behind the physical gate and seats."""
col('17   深处   |   彼岸与倒悬岩柱')
cam.data.clip_end=2350
def late(o,frame=309):
 for f,h in [(1,True),(frame,True),(frame+1,False)]:
  key(o,'hide_render',f,h);key(o,'hide_viewport',f,h)
 o.visible_shadow=False;o.visible_diffuse=False
 return o
def plate(name,depth,centre,width,height,m,uv=((0,0),(1,0),(1,1),(0,1))):
 g=Mesh()
 g.add([(x*width+centre[0],depth,z*height+centre[1]) for x,z in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],[(0,1,2,3)],m)
 o=g.out(name);layer=o.data.uv_layers.new(name='GateUV')
 for j,pair in enumerate(uv):layer.data[j].uv=pair
 return late(o)
def mul(nt,a,b,x,y):return calc(nt,x,y,'MULTIPLY',a,b)
def add(nt,a,b,x,y):return calc(nt,x,y,'ADD',a,b)
def motion(nt,x,y,frames):
 n=node(nt,'Value',x,y)
 for f,v in frames:key(n.outputs[0],'default_value',f,v)
 return n.outputs[0]
def vec(nt,x,y,op,a,b):
 n=node(nt,'VectorMath',x,y,operation=op);into(nt,a,n.inputs[0]);into(nt,b,n.inputs[1]);return n.outputs[0]
def stack(nt,em,alpha,power,out):
 # Integrate the scatter term and transmittance independently. Avoid noisy stochastic transparency.
 em.location=(1670,270);out.location=(2150,254)
 tr=node(nt,'BsdfTransparent',1664,-41);into(nt,alpha,tr.inputs[0])
 comb=node(nt,'AddShader',1925,224);into(nt,em.outputs[0],comb.inputs[0]);into(nt,tr.outputs[0],comb.inputs[1])
 into(nt,comb.outputs[0],out.inputs[0])
 into(nt,mul(nt,power,calc(nt,1030,-11,'SUBTRACT',1,alpha),1390,417),em.inputs[1])
def breakwater(m,layer):
 nt=m.node_tree
 em=next(n for n in nt.nodes if n.type=='EMISSION')
 out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
 old=em.inputs[1].links[0].from_socket if em.inputs[1].is_linked else em.inputs[1].default_value
 uv=node(nt,'TexCoord',-2270,-240).outputs['UV']
 offset=(.5006,.363,0) if layer==0 else (.496,.38,0)
 center=vec(nt,-2020,-480,'SUBTRACT',uv,offset)
 size=(20.27,10.96,1) if layer==0 else (18.21,10.3,1)
 p=vec(nt,-1850,-480,'MULTIPLY',center,size)
 shift=node(nt,'CombineXYZ',-2060,-1043)
 for f,a in [(1,0),(310,0),(353,.39),(410,.77),(432,.829)]:
  key(shift.inputs[0],'default_value',f,a*(.37 if layer==0 else -.50))
  key(shift.inputs[1],'default_value',f,a*(.113 if layer==0 else -.173))
 pp=vec(nt,-1650,-859,'ADD',p,shift.outputs[0])
 long=vec(nt,-1470,-1276,'MULTIPLY',pp,(.82,1.895,1))
 n=noise(nt,-1220,-1322,long,2.62+layer*.463,6.4,.694,.83)
 fine=noise(nt,-1250,-795,pp,10.45+layer*6,5,.649,.47)
 d=node(nt,'VectorMath',-1440,-427,operation='LENGTH');into(nt,p,d.inputs[0])
 disp=rngmap(nt,-1010,-902,n,.224,.776,-.397,.397)
 strands=rngmap(nt,-932,-1257,fine,.247,.774,-.097,.097)
 radius=add(nt,d.outputs[1],add(nt,disp,strands,-704,-1037),-566,-609)
 # Open in stages. The lower sheet catches light, a second bank of clouds drifts across behind it.
 if layer==0:
  frames=[(1,-.78),(310,-.78),(320,-.41),(332,-.08),(346,.172),(358,.455),(378,.806),(401,1.03),(422,1.069),(432,1.087)]
 else:
  frames=[(1,-.72),(310,-.72),(325,-.235),(337,.096),(352,.438),(376,.776),(401,1.02),(432,1.146)]
 opening=motion(nt,-492,-1432,frames)
 dist=calc(nt,-251,-755,'SUBTRACT',radius,opening)
 tr=rngmap(nt,60,-472,dist,-.13,.126,1,0)
 rim=rngmap(nt,65,-791,dist,-.053,.425,1,0)
 glow=mul(nt,rim,rngmap(nt,94,-1179,n,.309,.613,2.9,1.18),367,-857)
 power=add(nt,old,glow,857,289)
 if layer==1:
  color=mix(nt,-17,-1377,rngmap(nt,-362,-1677,n,.245,.698,0,1),(.016,.051,.115,1),(.154,.337,.414,1))
  into(nt,color,em.inputs[0])
  power=mul(nt,power,rngmap(nt,241,-1647,fine,.25,.75,.268,.786),741,-1573)
 stack(nt,em,tr,power,out)
sky=next(m for m in bpy.data.materials if '气旋辐亮度' in m.name)
breakwater(sky,0)
m,e=ember('卷云 | 第二层',(.051,.114,.207),[(1,.68)])
breakwater(m,1)
co=.93979342;si=.341743
def polar(x,z):
 a=co+si*z
 return (.5+x/(1.92*a),.5+(co*z-si)/(1.152*a))
plate('翻涌层  |  风口',1030,(0,206),730,693,m,[polar(x/1030,z/1030) for x,z in [(-365,-140.5),(365,-140.5),(365,552.5),(-365,552.5)]])
m,e=ember('彼岸 | 缝隙里的天光',(1,1,1),[(1,1.22),(342,1.36),(386,1.713),(414,1.318),(432,1.26)])
tex=node(m.node_tree,'TexImage',-437,0)
tex.image=bpy.data.images.load(str(P/'天渊.png'));tex.image.pack();tex.image.filepath='//天渊.png'
into(m.node_tree,tex.outputs[0],e.inputs[0]);plate('第二重地平线',1550,(0,306),840,840,m)
# Split basalt crags hang above the step well.
rocks=[]
for name,c in [('冰蚀',(.031,.073,.127)),('风脊',(.062,.148,.207)),('暗脊',(.009,.028,.046)),('岩锥',(.018,.048,.082))]:
 m=shader(name,c,.86)
 b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=.619
 rocks.append(m)
def spire(x,d,z,h,rad,sign):
 sides=rng.randint(6,10);v=[];f=[]
 sx=u(-.24,.24)*rad;sy=u(-.53,.53)*rad
 for j,(t,w) in enumerate([(0,.01),(.13,.35),(.54,.72),(.97,1),(1.24,1.1)]):
  for i in range(sides):
   a=i*2*pi/sides
   q=w*rad*u(.52,1.46)
   v.append((x+q*cos(a)+t*sx,d+.767*q*sin(a)+t*sy,z+sign*h*(t+u(-.031,.031))))
   if j:
    b=j*sides+i;c=j*sides+(i+1)%sides
    f.append((b-sides,c-sides,c,b) if sign>0 else (b,c,c-sides,b-sides))
 f.extend([tuple(reversed(range(sides))),tuple(range(4*sides,5*sides))])
 g.add(v,f,rng.choice(rocks))
g=Mesh()
for side in [-1,1]:
 for i in range(64):
  x=side*u(45,153);d=u(1095,1493)
  z=.225*d+u(3,57)+max(0,74-abs(x))
  if i%4==0:z-=30
  spire(x,d,z,u(48,147),u(3,16),1)
 for i in range(73):
  x=side*u(44,167);d=u(1117,1470)
  z=.139*d+u(-29,21)+abs(x)*.24
  spire(x,d,z,u(75,193),u(4,24),-1)
for k in (-1,1):
 for j in range(277):
  x=k*u(34,123);d=u(1096,1430);z=.221*d+u(0,87)+max(0,69-abs(x))
  spire(x,d,z,u(22,91),u(.45,3.64),1)
  if j%4==0:
   a=u(29,94)*k;b=u(.15,.272)*d
   g.rod((a,d,b),(a-.34,d+.10,b+u(.39,2.91)),u(.16,.841),rng.choice(rocks),5)
late(g.out('倒悬山脊 · 冰蚀岩针'))
# A short ruined stair rises into the gap. Old doors float beyond it in perspective.
g=Mesh()
goldstone=shader('阶沿铜迹',(.471,.224,.081),.381,.69,.16)
wax,_=ember('灯芯 | 残火',(1,.44,.133),[(1,.901),(380,1.039),(413,.63),(432,.862)])
for i in range(34):
 k=i/33;z=99+131*k;d=1085+246*k
 w=(74-45*k)*u(.91,1.07)
 a=sin(k*6.283)*2.6
 gap=u(-.7,.7)
 g.box((a,d,z),(w,8.33,2.66),rocks[2 if i%5 else 0],rot(0,gap,0))
 g.box((a,d-4.24,z+.96),(w*.97,.541,.445),goldstone)
 for side in [-1,1]:
  if i%4==0:
   x=a+side*(w/2-1.4)
   g.box((x,d,z+3.06),(1.94,2.3,6.2),rocks[2])
   g.box((x,d,z+5.55),(2.1,2.61,1.63),wax)
   g.box((x,d,z+6.86),(2.91,2.86,1.26),rocks[2])
late(g.out('三十四级悬阶'))
g=Mesh()
for side in [-1,1]:
 for i in range(27):
  d=u(1146,1495);x=side*u(30,111);z=d*u(.144,.261)
  h=u(2.15,10)
  g.box((x,d,z),(h*.45,h*.095,h),rng.choice(rocks),rot(u(-5,5),u(-5,5),u(-62,62)))
late(g.out('尽头的寄影'))
g=Mesh()
for k in (-1,1):
 g.box((k*16.2,1334,262),(2.65,4,63),rocks[2])
 g.box((k*14.96,1331.8,262),(.597,1.06,63.1),goldstone)
g.box((0,1334,293.5),(34.8,4.6,2.7),rocks[2])
g.box((0,1333,230.5),(36,8,2.6),rocks[2])
late(g.out('门中之门 · 门框'))
g=Mesh();g.box((14.77,0,0),(29.55,2.12,60.1),rocks[2])
for x in (1.14,28.4):g.box((x,-1.241,0),(.476,.547,58.12),goldstone)
g.box((26.95,-1.641,-1.65),(1.667,1.67,1.938),wax)
for z in [-27.85,27.85]:g.box((14.79,-1.26,z),(27.6,.579,1.27),goldstone)
g.box((14.79,-1.35,0),(24.63,.452,52.5),rocks[3])
leaf=late(g.out('彼端门叶'));leaf.location=(-14.81,1333.7,262)
for f,a in [(1,-3),(366,-4),(389,-16.83),(413,-31),(432,-33)]:key(leaf,'rotation_euler',f,(0,0,radians(a)))
g=Mesh();glint,_=ember('第二门 | 灯蓝',(1,.633,.272),[(1,.295),(364,.53),(394,1.76),(412,3.4),(432,2.08)])
g.box((0,1337,262),(29.83,1,60.18),glint);late(g.out('门内回光'))
# Distant reflected beam separates the gate from the far bank.
l=lamp('余辉 · 云裂',(10,157,32),(0,56,13),(.587,.798,1),0,18,'POINT')
for f,a in [(1,0),(311,0),(357,.21),(393,.71),(409,.89),(432,.639)]:key(l.data,'energy',f,17816*a)

