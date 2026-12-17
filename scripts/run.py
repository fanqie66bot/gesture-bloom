"""Run one selected stage in its own project. Do not run inside the skill."""
from pathlib import Path
import argparse,os,shutil,sys,subprocess as sp,json
from PIL import Image,ImageOps
base=Path(__file__).resolve().parent
arg=argparse.ArgumentParser(description=__doc__)
arg.add_argument('step',choices=['reference','branch','flower','scatter','motion','composite'])
arg.add_argument('project',type=Path)
arg.add_argument('--image',type=Path)
arg.add_argument('--config',type=Path)
arg.add_argument('--blender',default=os.getenv('BLENDER_BIN') or shutil.which('blender'))
a=arg.parse_args()
root=a.project.resolve()
w=root/'work'
out=root/'outputs'
for d in (w,out):d.mkdir(parents=True,exist_ok=True)
def protect(dest):
 if dest.exists():raise SystemExit(f'结果已存在，请换版本目录 {dest}')
def call(script,blend=None):
 path=w/script
 shutil.copyfile(base/script,path)
 if blend is None:cmd=[sys.executable,'-X','utf8',str(path)]
 else:
  exe=a.blender or next(Path('C:/Program Files/Blender Foundation').glob('Blender 4.2*/blender.exe'),None)
  if not exe:raise SystemExit('用 --blender 指定 Blender 4.2')
  cmd=[str(exe),'-b','--factory-startup','--disable-autoexec']
  if blend:cmd.append(str(out/blend))
  cmd+=['--python-exit-code','1','-P',str(path)]
 log=w/(script+'.log')
 with log.open('wb') as stream:r=sp.run(cmd,cwd=root,stdout=stream,stderr=sp.STDOUT)
 if r.returncode:raise SystemExit(str(log)+'\n'+log.read_text(encoding='utf8',errors='replace')[-1600:])
def preview(name,frames):
 images=[Image.open(w/f).convert('RGBA') for f in frames]
 if not all(im.getbbox() for im in images):raise RuntimeError('空白渲染')
 result=Image.new('RGB',(images[0].width,sum(im.height for im in images)),'#f3f1eb')
 y=0
 for im in images:
  result.paste(im,(0,y),im)
  y+=im.height
 result.save(out/name)
ref='01_枯木建模参考.png'
br='02_枯枝模型.blend'
fl='03_梅花模型.blend'
st='04_枯木逢春.blend'
if a.step=='reference':
 protect(out/ref)
 im=ImageOps.exif_transpose(Image.open(a.image or base.parent/'assets'/'branch.png')).convert('RGBA')
 canvas=Image.new('RGB',im.size,'white')
 canvas.paste(im,(0,0),im)
 canvas.resize((1536,round(im.height*1536/im.width)),Image.Resampling.LANCZOS).save(out/ref)
elif a.step=='branch':
 protect(out/br)
 call('bark.py')
 call('make.py','')
 preview('02_枯枝双视图.png',['front.png','side.png'])
elif a.step=='flower':
 protect(out/fl)
 call('flowers.py','')
 preview('03_梅花花期对照.png',['petals.png'])
elif a.step=='scatter':
 protect(out/st)
 call('arrange.py',br)
 call('verify4.py',st)
 preview('04_枯木逢春双视图.png',['bloom0.png','bloom1.png'])
elif a.step=='motion':
 protect(out/'05_手势开花.blend')
 if not a.config:arg.error('motion needs --config')
 conf=json.loads(a.config.read_text(encoding='utf-8-sig'))
 (w/'motion.json').write_text(json.dumps(conf),encoding='utf8')
 call('animate.py',st)
 ids=(w/'id5.txt').read_text().split()
 preview('05_动画抽帧.png',['b5/%03d.png'%int(ids[round(i*(len(ids)-1)/4)]) for i in range(5)])
elif a.step=='composite':
 protect(out/'06_实拍合成.mp4')
 if not a.config:arg.error('composite needs --config')
 sp.run([sys.executable,'-X','utf8',str(base/'composite.py'),str(root),str(a.config.resolve())],check=True)
print(a.step,out)
