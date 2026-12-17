import bpy as b, math, random, numpy as np
from math import sin,cos,pi,sqrt,exp
from mathutils import Vector
from pathlib import Path
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
root=Path(__file__).resolve().parent.parent
def group(n):
 g=b.data.collections.new(n)
 s.collection.children.link(g)
 return g
lib=group('梅花  ·  三种花期')
studio=group('预览  ·  摄像机和灯光')
def add(n,d,g=lib):
 o=b.data.objects.new(n,d)
 g.objects.link(o)
 return o
def polar(a,r,z,w=0):
 return (r*cos(a)-w*sin(a),r*sin(a)+w*cos(a),z)
def build(stage):
 rng=random.Random(83)
 rand=rng.uniform
 V=[];F=[];C=[];M=[]
 def patch(n,m,fn,id,loop=False,cap=False):
  st=len(V)
  count=m if loop else m+1
  for i in range(n+1):
   for j in range(count):
    co,col=fn(i/n,j/m)
    V.append(tuple(q/1000 for q in co))
    C.append((*col,1))
    if i<n and j<m:
     k=st+i*count+j
     l=st+i*count+(j+1)%count
     F.append((k,k+count,l+count,l))
     M.append(id)
  if cap:
   F.extend([tuple(range(st,st+m)),tuple(reversed(range(st+n*m,st+n*m+m)))])
   M.extend([id,id])
 def tube(fn,id,n=12,m=12):
  def side(t,v):
   x,y,z,r,col=fn(t)
   return (x+r*cos(v*2*pi),y+r*sin(v*2*pi),z),col
  patch(n,m,side,id,True,True)
 tube(lambda t:(.21*sin(pi*t),0,3.5*t,.56+.22*t+.94*t**5,(.12+.12*t,.068-.05*t,.024)),0)
 tube(lambda t:(0,0,2.9+2.25*t,.69+1.32*sin(pi*t)**.62,(.28+.32*t,.025+.033*t,.039)),0)
 for j in range(5):
  a=j*2*pi/5+.33
  def sepal(u,v):
   w=2*v-1
   r=1.25+u*[2.95,3.2,3.35][stage]+.52*sin(pi*u)-w*w*.45
   z=3.18+u*[4.5,2.92,1.0][stage]-u**4*.47
   return polar(a,r,z,w*(.56*(1-u)+1.44*sin(pi*u)**.64)),(.17+.16*u,.012+.033*u,.027+.051*u)
  patch(14,10,sepal,0)
 for j in range(5):
  a=j*2*pi/5-.3+rand(-.056,.056)
  size=rand(.94,1.05)
  phase=rand(0,6.28)
  tilt=rand(-.62,.62)
  def petal(u,v):
   w=v*2-1
   edge=sin(pi*u)**.49*(.65+.63*u)
   rip=.11*sin(10*w+phase)+.055*cos(20*w+phase)+.05*sin(33*w+phase)
   lip=(rip-.22*exp(-65*w*w))*u**4
   if stage==0:
    r=1.1*(1-u)+.24*u+3.95*sin(pi*u)**.73
    z=3.88+9.05*u+lip*.44
    angle=a+w*(.72+.19*sin(pi*u))+u*.4
    pos=polar(angle,r+.31*w*sin(pi*u),z+tilt*u*.24)
   else:
    half=stage==1
    r=(1.12+(6.37*u+2.25*sin(pi*u) if half else 11.3*u))*size+lip
    lateral=w*(.32+edge*(5.42 if half else 6.03))*size
    z=4.08+(9.82*u if half else 2.45*u+.94*sin(pi*u)) + tilt*u
    z+=edge*(w*w*.98+.78*w)+rip*u**2+.18*sin(4*w+phase)*u
    r-=edge*w*w*(1.82 if half else .42)
    pos=polar(a,r,z,lateral)
   h=min(1,max(0,(u**.76*.94+.06*w*w)*[.39,.86,1][stage]))
   vein=sin(33*w+phase+u*2)**8*.088+sin(58*w+phase-2*u)**8*.058
   k=(1-vein*(1-u*.6))*(1+.036*cos(phase))
   col=((.50+.54*h)*k,(.016+.45*h**1.92)*k,(.061+.46*h**1.54)*k)
   return pos,col
  patch(40,44,petal,1)
 for i in range(39):
  a=i*2.39996+rand(-.15,.15)
  f=sqrt((i+.6)/39)
  rad=f*rand(4.3,5.9)*[.28,.79,1][stage]
  length=rand(4.6,6.25)*(1-.28*f*f)*[.75,1,1][stage]
  def stamen(t):
   x,y,z=polar(a,f*.86+(rad-f*.86)*t**1.62,4.68+t*length,.23*sin(pi*t))
   return x,y,z,.073-.03*t,(.88,.24+.47*t,.19+.27*t)
  tube(stamen,2,7,6)
  x,y,z=stamen(1)[:3]
  def pollen(t,v):
   h=(t-.5)*3.06
   q=v*2*pi
   return polar(a,rad+.147*cos(q)*cos(h),z+.146*sin(h),.255*sin(q)*cos(h)),(.99,.36+.21*t,.014+.044*t)
  patch(6,9,pollen,3,True,True)
 tube(lambda t:(.32*t*t,.04*t,4.31+6.47*t,.17-.10*t,(.65,.57,.22)),2)
 tube(lambda t:(.32,.04,10.7+.32*t,.05+.145*sin(pi*t)**.5,(.94,.80,.35)),3,6,9)
 return V,F,C,M
mats=[]
for i,n in enumerate(['花萼与短梗','花瓣 · 桃粉渐变','花丝','花药']):
 m=b.data.materials.new(n)
 m.use_nodes=True
 nt=m.node_tree
 bs=nt.nodes.get('Principled BSDF')
 bs.inputs['Roughness'].default_value=.53
 bs.inputs['Specular IOR Level'].default_value=.28
 att=nt.nodes.new('ShaderNodeVertexColor')
 att.layer_name='Tint'
 att.location=(-550,150)
 nt.links.new(att.outputs[0],bs.inputs[0])
 if i==1:
  mix=nt.nodes.new('ShaderNodeMixShader')
  mix.location=(385,140)
  mix.inputs[0].default_value=.19
  trans=nt.nodes.new('ShaderNodeBsdfTranslucent')
  trans.location=(0,-550)
  nt.links.new(att.outputs[0],trans.inputs[0])
  nt.links.new(bs.outputs[0],mix.inputs[1])
  nt.links.new(trans.outputs[0],mix.inputs[2])
  nt.nodes.get('Material Output').location=(610,140)
  nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
 mats.append(m)
states=[build(i) for i in range(3)]
for i,n in enumerate(['01  花苞','02  半开','03  盛开']):
 vs,fs,cs,ms=states[i]
 me=b.data.meshes.new(n)
 me.from_pydata(vs,[],fs)
 me.update()
 for mat in mats:me.materials.append(mat)
 me.polygons.foreach_set('material_index',np.array(ms,dtype='i'))
 me.polygons.foreach_set('use_smooth',np.ones(len(fs),dtype=bool))
 attr=me.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
 attr.data.foreach_set('color',np.array(cs,dtype='f').ravel())
 ob=add(n,me)
 ob.location=([-.026,-.005,.021][i],0,[0,.0002,.0012][i])
 ob.rotation_euler=([.08,.43,.96][i],[.16,-.1,.05][i],0)
 if i==2:
  ob.shape_key_add(name='盛开')
  for k,kn in [(1,'半开'),(0,'花苞')]:
   sh=ob.shape_key_add(name=kn,from_mix=False)
   sh.data.foreach_set('co',np.array(states[k][0],dtype='f').ravel())
 ob.asset_mark()
s.world=b.data.worlds.new('柔光')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.84,.88,1,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.58
def aim(o,loc):
 o.location=loc
 o.rotation_euler=(Vector((0,0,.006))-o.location).to_track_quat('-Z','Y').to_euler()
for n,loc,w,c in [('主光',(-.03,-.06,.07),.21,(1,.93,.85)),('逆光',(.04,.05,.055),.29,(1,.88,.8)),('柔光',(.05,-.045,.01),.045,(.79,.9,1))]:
 a=b.data.lights.new(n,'AREA')
 a.energy=w
 a.size=.062
 a.color=c
 aim(add(n,a,studio),loc)
cam=add('花期对照',b.data.cameras.new('预览'),studio)
cam.data.type='ORTHO'
cam.data.ortho_scale=.078
cam.data.clip_start=.0001
aim(cam,(0,-.12,.051))
s.camera=cam
s.render.engine='CYCLES'
s.cycles.samples=16
s.cycles.use_denoising=True
s.cycles.max_bounces=5
s.render.film_transparent=True
s.render.resolution_x=1800
s.render.resolution_y=740
s.render.resolution_percentage=100
s.render.image_settings.color_mode='RGBA'
s.view_settings.look='AgX - Medium High Contrast'
s.render.filepath='//Plum_'
b.context.view_layer.objects.active=ob
ob.select_set(True)
for ar in b.context.screen.areas:
 if ar.type=='VIEW_3D':
  v=ar.spaces.active
  v.clip_start=.0001
  v.overlay.show_overlays=False
  v.shading.color_type='VERTEX'
  v.region_3d.view_location=(0,0,.006)
  v.region_3d.view_distance=.058
  v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
  v.region_3d.view_perspective='ORTHO'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'outputs'/'03_梅花模型.blend'),compress=True)
s.render.filepath=str(root/'work'/'petals.png')
b.ops.render.render(write_still=True)

