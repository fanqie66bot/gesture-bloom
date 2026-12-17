"""Composite tracked RGBA renders, with optional foreground mattes."""
import sys,json,subprocess as sp,math
from pathlib import Path
from PIL import Image,ImageFilter,ImageDraw
import av,imageio_ffmpeg,numpy as np
root=Path(sys.argv[1])
w=root/'work'
cfg=json.loads(Path(sys.argv[2]).read_text(encoding='utf-8-sig'))
motion=json.loads((w/'motion.json').read_text(encoding='utf8'))
indices=np.atleast_1d(np.loadtxt(w/'id5.txt',dtype=int))
assert len(indices)==motion['frames']
def local(name):
 p=Path(cfg[name]).expanduser()
 return p if p.is_absolute() else Path(sys.argv[2]).parent/p
video=local('video')
target=root/'outputs'/'06_实拍合成.mp4'
if target.exists():raise FileExistsError(target)
anchors=np.array(cfg['placement'],float)
assert anchors.ndim==2 and anchors.shape[1]==5 and np.all(np.diff(anchors[:,0])>0)
assert np.isfinite(anchors).all() and np.all(anchors[:,3]>0)
c=av.open(str(video))
s=c.streams.video[0]
s.thread_type='AUTO'
fps=motion['fps']
proc=None
temp=w/'composite.tmp.mp4'
written=0
try:
 for frame in c.decode(s):
  image=frame.to_image().convert('RGB')
  angle=cfg.get('rotation',getattr(frame,'rotation',0)) or 0
  if angle:image=image.rotate(angle,expand=True)
  width,height=image.size
  if proc is None:
   if width%2 or height%2:raise ValueError('视频宽高应为偶数')
   proc=sp.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{width}x{height}','-framerate',str(fps),'-i','-','-i',str(video),'-map','0:v:0','-map','1:a:0?','-map_metadata','-1','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-crf','16','-c:a','aac','-movflags','+faststart',str(temp)],stdin=sp.PIPE)
  if written>=len(indices):raise ValueError('视频比配置长，请核对帧数')
  t=written/fps
  cx,cy,span,deg=[np.interp(t,anchors[:,0],arr) for arr in anchors.T[1:]]
  with Image.open(w/'b5'/('%03d.png'%indices[written])) as raw:
   size=round(width*span)
   layer=raw.convert('RGBA').resize((size,round(raw.height*size/raw.width)),Image.Resampling.LANCZOS)
  if deg:layer=layer.rotate(deg,Image.Resampling.BICUBIC,expand=True)
  x=round(cx*width-layer.width/2)
  y=round(cy*height-layer.height/2)
  mask=layer.getchannel('A')
  if 'mattes' in cfg:
   with Image.open(local('mattes')/('%06d.png'%written)) as m:
    assert m.size==image.size
    mask=Image.fromarray(np.uint8(np.array(mask)*(1.-np.asarray(m.convert('L').crop((x,y,x+layer.width,y+layer.height)),dtype=float)/255)))
  if cfg.get('shadow',0):
   shade=mask.filter(ImageFilter.GaussianBlur(max(1,size*.017))).point(lambda v:v*cfg['shadow'])
   image.paste((18,10,5),(x,y+round(size*.045),x+layer.width,y+round(size*.045)+layer.height),shade)
  image.paste(layer,(x,y),mask)
  proc.stdin.write(image.tobytes())
  written+=1
finally:
 if proc:
  proc.stdin.close()
  status=proc.wait()
assert proc and not status and written==len(indices)
with av.open(str(temp)) as result:
 assert result.streams.video[0].frames==written
 assert bool(result.streams.audio)==bool(c.streams.audio)
c.close()
temp.rename(target)
print(target,written)
