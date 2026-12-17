import bpy as b, random, math, numpy as np, sys
from mathutils import Vector,Quaternion
from pathlib import Path
from math import cos,sin,pi
root=Path(__file__).resolve().parent.parent
out=root/'outputs'
s=b.context.scene
branch=next(o for o in s.objects if o.type=='MESH')
with b.data.libraries.load(str(out/'03_梅花模型.blend'),link=False) as (src,dst):
 dst.objects=sorted(x for x in src.objects if x[:2] in ['01','02','03'])
flowers=dst.objects
assert len(flowers)==3
lib=b.data.collections.new('04  花型库 · 原点在花梗底端')
s.collection.children.link(lib)
for f in flowers:
 lib.objects.link(f)
 f.location=(0,0,0)
 f.rotation_euler=(0,0,0)
 f.asset_clear()
b.context.view_layer.layer_collection.children[lib.name].exclude=True
coords=np.array([v.co[:] for v in branch.data.vertices[:401*112]]).reshape(401,112,3)
center=coords.mean(axis=1)
rng=random.Random(267)
R=rng.uniform
pts=[]
def plant(k,tries):
 for _ in range(tries):
  i=rng.randint(8,395)
  t=R(-1.22,2.67) if rng.random()<.78 else R(-pi,pi)
  j=round(t*112/(2*pi)+56)%112
  p=Vector(coords[i,j])
  frac=i/400
  size=R(.65,.98)*min(1,.56+frac*2.75)
  if k==0:size*=R(.89,1.16)
  if k==2 and (i<27 or t<-.93 or t>2.22):continue
  axis=Vector(center[i+4]-center[i-4]).normalized()
  normal=Vector((0,-cos(t),sin(t)))
  normal=(normal-axis*axis.dot(normal)).normalized()
  if normal.z<-.79 and p.z<-.016: continue
  aim=(normal+Vector((R(-.36,.36),R(-.58,-.1),R(-.14,.57)))).normalized()
  if aim.dot(normal)<.58:continue
  p-=normal*.00053
  head=p+aim*[.0088,.0105,.0074][k]*size
  rad=[.0048,.0078,.0123][k]*size
  # vary spacing along the wood and leave small windows of bark
  phase=cos(32*frac+1.28*sin(2*t)+.7)
  if phase<-.63 and rng.random()<.86:continue
  if any((head-h).length<(rad+r)*(.85 if phase>.15 else .99) or (p-q).length<.0045 or (k==2 and kind==2 and abs(head.y-h.y)<.027 and math.hypot(head.x-h.x,head.z-h.z)<(rad+r)*.79) for q,h,r,kind,*_ in pts):continue
  rot=(aim.to_track_quat('Z','Y')@Quaternion((0,0,1),R(-pi,pi))).to_euler()
  pts.append((p,head,rad,k,rot[:],size,rng.random()))
  return True
for kind,count in [(2,44),(1,36),(0,51)]:
 for j in range(count):
  if not plant(kind,700):break
print('Garden counts',[(k,sum(1 for p in pts if p[3]==k)) for k in range(3)])
me=b.data.meshes.new('花梗定位点')
me.from_pydata([q[0] for q in pts],[],[])
me.update()
for name,idx,kind in [('stage',3,'INT'),('angle',4,'FLOAT_VECTOR'),('size',5,'FLOAT'),('rank',6,'FLOAT')]:
 a=me.attributes.new(name,kind,'POINT')
 for m,entry in zip(a.data,pts):
  if idx==4:m.vector=entry[idx]
  else:m.value=entry[idx]
ob=b.data.objects.new('梅花分布  ·  密度和大小',me)
branch.users_collection[0].objects.link(ob)
ob.parent=branch
gn=b.data.node_groups.new('枯木逢春  ·  三种花期','GeometryNodeTree')
gn.is_modifier=True
def socket(n,io,tp='NodeSocketGeometry'):
 return gn.interface.new_socket(name=n,in_out=io,socket_type=tp)
socket('Geometry','INPUT')
socket('Geometry','OUTPUT')
for n,lo,hi in [('密度',0,1),('大小',.2,1.35)]:
 a=socket(n,'INPUT','NodeSocketFloat')
 a.default_value=1
 a.min_value=lo
 a.max_value=hi
def node(tp,x,y,label):
 n=gn.nodes.new(tp)
 n.location=(x,y)
 n.label=label
 return n
def wire(o,n,i):
 gn.links.new(o,n.inputs[i])
def attr(n,t,x,y,lab):
 a=node('GeometryNodeInputNamedAttribute',x,y,lab)
 a.data_type=t
 a.inputs['Name'].default_value=n
 return a.outputs['Attribute']
inp=node('NodeGroupInput',-1280,430,'枝上生长点')
end=node('NodeGroupOutput',780,340,'梅花')
keep=node('GeometryNodeDeleteGeometry',-710,460,'按密度疏花')
keep.domain='POINT'
wire(inp.outputs[0],keep,0)
cmp=node('ShaderNodeMath',-970,100,'筛选生长点')
cmp.operation='GREATER_THAN'
wire(attr('rank','FLOAT',-1280,110,'随机顺序'),cmp,0)
wire(inp.outputs['密度'],cmp,1)
wire(cmp.outputs[0],keep,'Selection')
mult=node('ShaderNodeMath',-720,-430,'尺寸变化')
mult.operation='MULTIPLY'
wire(attr('size','FLOAT',-990,-400,'单朵比例'),mult,0)
wire(inp.outputs['大小'],mult,1)
join=node('GeometryNodeJoinGeometry',535,345,'组合花簇')
angle=attr('angle','FLOAT_VECTOR',-680,-175,'沿枝干朝外')
stage=attr('stage','INT',-690,100,'花期编号')
for k,f in enumerate(flowers):
 y=660-k*445
 inst=node('GeometryNodeInstanceOnPoints',245,y,f.name)
 eq=node('ShaderNodeMath',-385,y,'花期 %d'%k)
 eq.operation='COMPARE'
 eq.inputs[1].default_value=k
 eq.inputs[2].default_value=.1
 wire(stage,eq,0)
 info=node('GeometryNodeObjectInfo',-85,y-38,f.name)
 info.inputs['Object'].default_value=f
 info.inputs['As Instance'].default_value=True
 wire(keep.outputs[0],inst,'Points')
 wire(eq.outputs[0],inst,'Selection')
 wire(info.outputs['Geometry'],inst,'Instance')
 wire(angle,inst,'Rotation')
 wire(mult.outputs[0],inst,'Scale')
 wire(inst.outputs[0],join,0)
wire(join.outputs[0],end,0)
mod=ob.modifiers.new('梅花  ·  花量与比例','NODES')
mod.node_group=gn
for o in b.context.selected_objects:o.select_set(False)
ob.select_set(True)
b.context.view_layer.objects.active=ob
b.context.view_layer.update()
print('Evaluated',sum(x.is_instance for x in b.context.evaluated_depsgraph_get().object_instances))
cams=sorted([o for o in s.objects if o.type=='CAMERA'],key=lambda o:o.name.startswith('正'),reverse=True)
for c in cams:c.data.ortho_scale=.37
s.camera=cams[0]
s.render.resolution_x=1620
s.render.resolution_y=555
s.render.resolution_percentage=100
s.cycles.samples=10
s.view_settings.exposure=-.9
s.render.filepath='//PlumBranch_'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'04_枯木逢春.blend'),compress=True)

