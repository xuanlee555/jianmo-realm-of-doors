col('10   Light  |  风口')
s.world.color=(.018,.036,.084)
lamp('云中散光',(-7,-3,19),(0,9,3),(.28,.493,1),.59,.44,'SUN')
lamp('云隙 | 逆光',(12,80,42),(0,12,6),(.258,.5,1),.92,.28,'SUN')
lamp('界外 | 北看台反光',(-2,-2,4),(0,8,6),(.281,.49,1),68,5)
lamp('近岸 | 席下漏光',(-31,44,9),(-9,31,6),(.453,.776,1),12800,4.2,'POINT')
lamp('东看台 | 轮廓',(25,43,16),(10,25,11),(.303,.62,1),3140,3.6,'POINT')
# Source and truss for the west bank, fixtures just below the door field.
g=Mesh()
flood=shader('西侧 | 金卤灯',(.342,.706,1),.25,0,23)
for sign in [-1,1]:
 x=-37.49 if sign<0 else 34.5;y=48.5
 g.rod((x,y,0),(x,y,9.21),.136,steel,12,.082)
 for j in range(5):
  for k in range(3):
   X=x+(j-2)*.531;Z=8.77+k*.429
   g.box((X,y,Z),(.49,.27,.396),blue)
   g.rod((X,y-.13,Z),(X,y-.179,Z),.171,flood if sign<0 else hall,12)
g.out('西侧灯架')
lamp('跑道西侧 | 近光',(-37.49,47.38,9),(0,67,0),(.386,.72,1),10632,3.5,'POINT')
lamp('看台 | 低位反光',(-37,86,8),(-17,110,3),(.395,.7,1),6618,6.1,'AREA')
lamp('后街 | 钨丝',(-68,114,3),(-70,120,4),(1,.49,.184),1563,1.21,'POINT')
lamp('草尖 | 冷光',(-4.52,6.9,1.62),(-1,4,0),(.425,.728,1),496,3.46,'AREA')
# Local scatter only. Gates beyond the pitch have their own distance veil.
def scatter(name,centre,r,density):
 m=bpy.data.materials.new(name);nt=m.node_tree;nt.nodes.clear()
 v=node(nt,'VolumeScatter',-90);v.inputs['Color'].default_value=(.423,.748,1,1);v.inputs['Anisotropy'].default_value=.31
 out=node(nt,'OutputMaterial',180);nt.links.new(v.outputs[0],out.inputs['Volume'])
 q=node(nt,'VectorMath',-711,operation='DISTANCE');q.inputs[1].default_value=(.5,.5,.5)
 into(nt,node(nt,'TexCoord',-933).outputs[0],q.inputs[0]);into(nt,rngmap(nt,-434,172,q.outputs['Value'],.068,.486,density,0),v.inputs['Density'])
 g=Mesh();g.box(centre,r,m);o=g.out(name);o.display_type='WIRE'
scatter('薄雾 | 西侧灯束',(-37,48,9),(23,19,17),.0053)
scatter('薄雾 | 席上',(-20,88,9),(101,29,29),.0011)
tree=bpy.data.node_groups.new('光晕 | 凝露','CompositorNodeTree')
s.compositing_node_group=tree;tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=tree.nodes.new('CompositorNodeRLayers');rl.location=(-450,0)
source=rl.outputs['Image']
for j,(typ,strength,sz) in enumerate([('Streaks',.072,.25),('Bloom',.302,.67)]):
 n=tree.nodes.new('CompositorNodeGlare');n.location=(-121+j*296,0)
 for k,v in [('Type',typ),('Quality','High'),('Strength',strength),('Threshold',1.27),('Size',sz),('Streaks',6),('Streaks Angle',.37),('Fade',.85),('Iterations',3),('Color Modulation',.039)]:
  n.inputs[k].default_value=v
 tree.links.new(source,n.inputs[0]);source=n.outputs[0]
grade=tree.nodes.new("CompositorNodeHueSat");grade.location=(461,0)
grade.inputs['Saturation'].default_value=.898
tree.links.new(source,grade.inputs['Image'])
o=tree.nodes.new('NodeGroupOutput');o.location=(736,0);tree.links.new(grade.outputs[0],o.inputs[0])
lamp("东天 | 门底反照",(14,34,4),(0,27,14),(.316,.634,1),1524,4.86)
lamp("露水 | 漫反射",(1.63,6.29,1.43),(.04,4.23,.09),(.51,.748,1),146,3.02)
lamp("西岸 | 镜框边缘",(-7.71,4.23,3.24),(-3.8,7.24,4.6),(.347,.567,1),47,2.91)
lamp('顶棚 | 轮廓',(-18,98,9.1),(1,106,9.07),(.37,.684,1),785,4.1)
