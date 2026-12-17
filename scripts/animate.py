import bpy as b,numpy as np
from pathlib import Path
from mathutils import Vector
p=Path(__file__).parent
s=b.context.scene
o=next(x for x in s.objects if x.modifiers and x.modifiers[0].type=='NODES')
g=o.modifiers[0].node_group
def add(tp,x,y,lab):
 a=g.nodes.new(tp)
 a.location=x,y
 a.label=lab
 return a
def wire(a,n,i):
 if isinstance(a,(int,float)): n.inputs[i].default_value=a
 else:g.links.new(a,n.inputs[i])
def math(op,x,y,a,c,lab):
 n=add('ShaderNodeMath',x,y,lab)
 n.operation=op
 wire(a,n,0)
 wire(c,n,1)
 return n.outputs[0]
def xaxis(inp,x,y):
 a=add('ShaderNodeSeparateXYZ',x,y,'沿枝干方向')
 wire(inp,a,0)
 return a.outputs[0]
ctrl=b.data.objects.new('指尖位置  ·  X 轴',None)
s.collection.objects.link(ctrl)
ctrl.empty_display_type='SPHERE'
ctrl.empty_display_size=.018
ctrl.parent=o.parent
ctrl.show_in_front=True
info=add('GeometryNodeObjectInfo',-2210,-800,'指尖位置')
info.transform_space='RELATIVE'
info.inputs[0].default_value=ctrl
cx=xaxis(info.outputs['Location'],-1980,-810)
pos=xaxis(add('GeometryNodeInputPosition',-2200,-610,'花根位置').outputs[0],-1980,-610)
dx=math('SUBTRACT',-1780,-670,pos,cx,'位置差')
ab=math('ABSOLUTE',-1590,-670,dx,0,'与指尖的距离')
spread=add('ShaderNodeValue',-1610,-980,'左端保留开花范围')
spread.name='Grow'
dist=math('SUBTRACT',-1400,-670,ab,spread.outputs[0],'向右展开')
rnd=add('GeometryNodeInputNamedAttribute',-1810,-1160,'每朵错时')
rnd.data_type='FLOAT'
rnd.inputs['Name'].default_value='rank'
timing=math('MULTIPLY',-1500,-1150,rnd.outputs[0],.019,'细微错开')
dist=math('ADD',-1220,-670,dist,timing,'实际距离')
r=add('ShaderNodeMapRange',-1030,-660,'平滑绽放和收拢')
r.interpolation_type='SMOOTHERSTEP'
for k,q in enumerate([dist,.036,.094,1.,.00001]):wire(q,r,k)
inst=[n for n in g.nodes if n.type=='INSTANCE_ON_POINTS']
base=inst[0].inputs['Scale'].links[0].from_socket
sz=math('MULTIPLY',-790,-680,base,r.outputs[0],'花期大小')
for i in inst:wire(sz,i,'Scale')
import json
cfg=json.loads((p/'motion.json').read_text(encoding='utf-8-sig'))
s.frame_start=1
s.frame_end=cfg['frames']
fps=cfg['fps']
s.render.fps=max(1,round(fps))
s.render.fps_base=s.render.fps/fps
points=np.array(cfg['keys'],dtype=float)
assert len(points)>=2 and np.all(np.diff(points[:,0])>0)
assert 0<=points[0,0] and points[-1,0]<s.frame_end/fps+.01
assert np.max(np.abs(points[:,1]))<=2 and points[:,2].min()>=0
for i in range(s.frame_end):
 t=i/fps
 x=np.interp(t,points[:,0],points[:,1])*.15
 extra=np.interp(t,points[:,0],points[:,2])*.16
 ctrl.location.x=float(x)
 ctrl.keyframe_insert('location',index=0,frame=i+1)
 spread.outputs[0].default_value=float(extra)
 spread.outputs[0].keyframe_insert('default_value',frame=i+1)
for idx,(t,x,radius) in enumerate(points):
 s.timeline_markers.new('手势 %02d'%idx,frame=1+round(t*fps))
s.render.resolution_x=760
s.render.resolution_y=228
s.render.resolution_percentage=100
s.render.filepath='//Blossom_'
s.cycles.samples=12
cam=s.camera
cam.location=(0,-.55,.112)
cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=.38
for l in s.objects:
 if l.type=='LIGHT':
  if l.name.startswith('主光'):
   l.data.color=(1,.68,.36)
   l.data.energy=4.3
  if l.name.startswith('补光'): l.data.energy=.43
  if l.name.startswith('轮廓光'):l.data.color=(.55,.78,1)
s.view_settings.exposure=-1.32
s.frame_set(s.frame_end)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(p.parent/'outputs'/'05_手势开花.blend'),compress=True)
import bpy as b,numpy as np
from pathlib import Path
p=Path(__file__).parent
s=b.context.scene
s.cycles.samples=int(cfg.get('samples',4))
s.cycles.max_bounces=2
s.cycles.use_denoising=s.cycles.samples>=8
s.render.use_persistent_data=True
s.render.resolution_x=760
s.render.resolution_y=228
s.render.image_settings.file_format='PNG'
s.render.image_settings.compression=10
(p/'b5').mkdir(exist_ok=True)
ids={}
ref=[]
for j in range(s.frame_end):
 s.frame_set(j+1)
 x=b.data.objects['指尖位置  ·  X 轴'].location.x
 k=(round(x,4),round(spread.outputs[0].default_value,5))
 if k not in ids:ids[k]=j
 ref.append(ids[k])
np.savetxt(p/'id5.txt',ref,fmt='%d')
for j in dict.fromkeys(ref):
 s.frame_set(j+1)
 s.render.filepath=str(p/'b5'/('%03d.png'%j))
 b.ops.render.render(write_still=True)

