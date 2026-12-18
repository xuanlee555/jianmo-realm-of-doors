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
def key(o,prop,f,value):
 setattr(o,prop,value);o.keyframe_insert(data_path=prop,frame=f)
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
