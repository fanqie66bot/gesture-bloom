import bpy as b, math, numpy as np, bmesh
from mathutils import Vector
from pathlib import Path
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
p=Path(__file__).resolve().parent
out=p.parent/'outputs'
def group(n):
 c=b.data.collections.new(n)
 s.collection.children.link(c)
 return c
asset=group('01  枯木')
rig=group('02  预览灯光与相机')
def obj(n,d,c):
 o=b.data.objects.new(n,d)
 c.objects.link(o)
 return o
pr=np.load(p/'profile.npz')
N=400
K=112
unit=.32/(len(pr['z'])-1)
u=np.linspace(0,1,N+1)[:,None]
t=np.linspace(-np.pi,np.pi,K,endpoint=False)[None,:]
sin,cos=np.sin,np.cos
def interp(x):
 return np.interp(u,np.linspace(0,1,len(x)),x)
r=interp(pr['r'])
mid=interp(pr['z'])
yc=22*sin(7*u+.6)+7*sin(17*u)-5
imgs={}
for f in ['Bark','Relief','Grain']:
 im=b.data.images.load(str(p/(f+'.png')))
 if f=='Relief': im.colorspace_settings.name='Non-Color'
 im.pack()
 im.filepath='//textures/'+f+'.png'
 imgs[f]=im
im=imgs['Relief']
w,h=im.size
al=np.array(im.pixels[:],dtype='f').reshape(h,w,4)[:,:,0]
d=al[np.round((t/(2*np.pi)+.5)*(h-1)).astype(int),np.round(u*(w-1)).astype(int)]-.5
a=t+.18*sin(11*u)+.09*sin(28*u)
rng=np.random.default_rng(842)
noise=sum(sin(i*a+sin(u*rng.uniform(8,37))*rng.uniform(.4,1.8)+u*rng.uniform(-21,21)+rng.uniform(0,6)) for i in range(7,23))
radius=r*(1+.048*sin(3*a+u*10)+.035*cos(5*a-13*u)+.009*noise)+np.minimum(7,r*.13)*d
y=yc-radius*cos(t)*(.89+.07*cos(12*u))
z=mid+radius*sin(t)
dx=5*sin(3*t)+3*sin(7*t)+1.5*noise[-1]+6*cos(t)
x=(u-.5)*.32/unit+u**19*dx
verts=np.stack([x,y,z],axis=-1).reshape(-1,3).tolist()
F=[]
UV=[]
for i in range(N):
 for j in range(K):
  v=i*K+j
  q=i*K+(j+1)%K
  F.append((v,v+K,q+K,q))
  UV.extend([(i/N,j/K),((i+1)/N,j/K),((i+1)/N,(j+1)/K),(i/N,(j+1)/K)])
def capuv(f,j):
 th=2*np.pi*j/K
 return (.5+.47*f*math.cos(th),.5-.47*f*math.sin(th))
for end in [0,N]:
 base=end*K
 cen=np.array([x[end].mean()+(4 if end else -2),yc[end,0],mid[end,0]])
 edge=np.array(verts[base:base+K])
 prev=base
 frac=1
 for factor in ([.95,.87,.78,.69,.60,.51,.42,.33,.24,.15,.06] if end else [.66,.3]):
  cur=len(verts)
  pts=cen+(edge-cen)*factor
  if end:pts[:,0]+=rng.normal(0,1.35,K)+3*sin(t[0]*5+factor)*factor
  verts.extend(pts.tolist())
  for j in range(K):
   k=(j+1)%K
   ids=(prev+k,prev+j,cur+j,cur+k)
   coords=[capuv(frac,k),capuv(frac,j),capuv(factor,j),capuv(factor,k)]
   F.append(ids if end else ids[::-1])
   UV.extend(coords if end else coords[::-1])
  prev=cur
  frac=factor
 center=len(verts)
 verts.append(cen.tolist())
 for j in range(K):
  k=(j+1)%K
  ids=(prev+k,prev+j,center)
  coords=[capuv(frac,k),capuv(frac,j),(.5,.5)]
  F.append(ids if end else ids[::-1])
  UV.extend(coords if end else coords[::-1])
me=b.data.meshes.new('枯枝 · 封闭网格')
me.from_pydata((np.array(verts)*unit).tolist(),[],F)
me.update()
o=obj('枯枝 | 梅木',me,asset)
uv=me.uv_layers.new(name='Wood UV')
uv.data.foreach_set('uv',np.array(UV,dtype='f').ravel())
for poly in me.polygons:
 poly.use_smooth=True
 if poly.index>=N*K: poly.material_index=1
for edge in me.edges:
 i,j=edge.vertices
 if i//K==j//K and i//K in (0,N):edge.use_edge_sharp=True
bm=bmesh.new()
bm.from_mesh(me)
print('Mesh check',len(bm.verts),len(bm.faces),bm.calc_volume(signed=True))
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
assert bm.calc_volume(signed=True)>0
bm.free()
vg=o.vertex_groups.new(name='Bark')
vg.add(list(range(K,N*K)),1.,'REPLACE')
def mat(name,col,relief):
 m=b.data.materials.new(name)
 m.use_nodes=True
 nodes=m.node_tree.nodes
 link=m.node_tree.links.new
 bs=nodes.get('Principled BSDF')
 bs.inputs['Roughness'].default_value=.77
 bs.inputs['Specular IOR Level'].default_value=.16
 def tex(n,y):
  a=nodes.new('ShaderNodeTexImage')
  a.image=imgs[n]
  a.location=(-800,y)
  return a.outputs[0]
 link(tex(col,350),bs.inputs[0])
 bump=nodes.new('ShaderNodeBump')
 bump.location=(-390,-30)
 bump.inputs['Strength'].default_value=.51
 bump.inputs['Distance'].default_value=.00047
 link(tex(relief,-30),bump.inputs['Height'])
 link(bump.outputs[0],bs.inputs['Normal'])
 me.materials.append(m)
mat('老树皮','Bark','Relief')
mat('断口年轮','Grain','Grain')
for poly in me.polygons:
 if poly.index>=N*K:poly.material_index=1
s.render.engine='CYCLES'
s.cycles.samples=10
s.cycles.use_denoising=True
s.cycles.max_bounces=3
s.world=b.data.worlds.new('中性环境')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.56,.62,.73,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.72
s.render.film_transparent=True
s.view_settings.exposure=-1.18
s.render.resolution_x=1700
s.render.resolution_y=550
s.render.resolution_percentage=100
s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
def point(o,loc):
 o.location=loc
 o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def light(n,l,e,size,c):
 a=b.data.lights.new(n,'AREA')
 a.energy=e
 a.shape='DISK'
 a.size=size
 a.color=c
 ob=obj(n,a,rig)
 point(ob,l)
light('主光',(-.18,-.27,.34),4.6,.33,(1,.91,.8))
light('轮廓光',(.07,.23,.20),4,.25,(1,.92,.8))
light('补光',(.31,-.14,.05),1.7,.28,(.86,.93,1))
def camera(n,l,scale):
 c=obj(n,b.data.cameras.new(n),rig)
 c.data.type='ORTHO'
 c.data.ortho_scale=scale
 c.data.clip_start=.001
 point(c,l)
 return c
front=camera('正面',(0,-.55,0),.358)
side=camera('斜侧面',(.35,-.47,.135),.355)
s.camera=front
b.context.view_layer.objects.active=o
o.select_set(True)
b.context.view_layer.update()
for screen in b.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   v=ar.spaces.active
   v.clip_start=.001
   v.overlay.show_overlays=False
   v.shading.color_type='TEXTURE'
   v.shading.light='STUDIO'
   v.region_3d.view_distance=.245
   v.region_3d.view_rotation=Vector((0,1,-.16)).to_track_quat('-Z','Y')
   v.region_3d.view_perspective='ORTHO'
s.render.filepath='//Branch_'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'02_枯枝模型.blend'),compress=True)
for nm,cam in [('front',front),('side',side)]:
 s.camera=cam
 s.render.filepath=str(p/(nm+'.png'))
 b.ops.render.render(write_still=True)

