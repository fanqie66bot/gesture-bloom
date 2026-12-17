import bpy as b
from pathlib import Path
s=b.context.scene
dg=b.context.evaluated_depsgraph_get()
counts={}
for inst in dg.object_instances:
 if inst.is_instance:
  n=inst.object.name
  counts[n]=counts.get(n,0)+1
print('Instances',counts,flush=True)
assert len(counts)==3
assert all(i.packed_file for i in b.data.images if i.source=='FILE')
cams=sorted([o for o in s.objects if o.type=='CAMERA'],key=lambda o:o.name.startswith('正'),reverse=True)
for j,c in enumerate(cams):
 s.camera=c
 s.render.filepath=str(Path(__file__).resolve().parent/('bloom%d.png'%j))
 b.ops.render.render(write_still=True)
