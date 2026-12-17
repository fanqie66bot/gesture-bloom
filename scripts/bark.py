import numpy as np
from PIL import Image,ImageFilter
from pathlib import Path
a=np.array(Image.open("outputs/01_枯木建模参考.png").convert('RGB')).astype(float)
m=(a[:,:,1]<205)&(a[:,:,2]<170)
L,R=np.where(m.any(axis=0))[0][[0,-1]]
R-=max(1,round((R-L)*.0075))
if R-L<300 or not m[:,L:R].any(0).all():raise ValueError('需要连续单枝白底侧视图')
print(L,R)
top=m.argmax(0)[L:R]
bot=len(a)-1-m[::-1].argmax(0)[L:R]
print(top.min(),bot.max(),top[::100],bot[::100])
n=R-L
def smooth(x,w):
 h=int(3*w)
 y=np.exp(-.5*(np.arange(-h,h+1)/w)**2)
 return np.convolve(np.pad(x,h,mode='edge'),y/y.sum(),'valid')
mid=(top+bot)*.5
rad=(bot-top)*.5
np.savez('work/profile.npz',z=(top.min()+bot.max())*.5-smooth(mid,3),r=np.maximum(smooth(rad,2.5),3))
u=np.linspace(0,1,2048)[None,:]
t=np.pi*np.linspace(1,-1,768)[:,None]
back=np.clip((-np.cos(t)+.15)/.9,0,1)
back=back**2*(3-2*back)
ix=(n-1)*(u+.042*np.sin(10*u+np.sin(t)*2)*back*np.sin(np.pi*u))
ix=np.clip(ix,3,n-2).astype(int)
v=.9*(2/np.pi)*np.arcsin(np.sin(t+.12*np.sin(19*u+2*t)+.05*np.cos(42*u-t)))+back*(.05*np.cos(18*u)+.02*np.sin(43*u))
iy=mid[ix]-np.maximum(rad[ix]-3,0)*v
ii=np.clip(iy.astype(int),0,len(a)-2)
frac=(iy-ii)[:,:,None]
tex=a[ii,ix+L]*(1-frac)+a[ii+1,ix+L]*frac
for j in range(5):
 k=(tex[:,:,2]>165)&(tex[:,:,1]>195)
 tex[k]=np.roll(tex,4,axis=1)[k]
def blur(im,r):
 return np.array(Image.fromarray(np.uint8(np.clip(im,0,255))).filter(ImageFilter.GaussianBlur(r))).astype(float)
lum=tex@np.array([.3,.56,.14])
delta=lum-blur(lum,13)
height=np.clip(130+delta*1.65+(blur(lum,3)-blur(lum,30))*.8,5,250)
color=tex*.67+lum[:,:,None]*.33
color=color*np.array([.84,.93,1.02])+np.array([10,12,13])-(blur(lum,36)[:,:,None]-100)*.57
color=11+color*.87
for name,ar in [('Bark',color),('Relief',height)]:
 Image.fromarray(np.uint8(np.clip(ar,0,255))).save('work/'+name+'.png')
# irregular end grain
y,x=np.mgrid[-1:1:768j,-1:1:768j]
x+=.10
y-=.12
theta=np.arctan2(y,x)
r=np.hypot(x,y)
rng=np.random.default_rng(23)
q=r*(1+.04*np.sin(theta*5)+.016*np.cos(theta*9))+.015*np.sin(y*14+x*5)+.008*np.sin(13*x-18*y)
g=2*np.pi*(q*18+.36*np.sin(q*14)+.18*np.cos(q*23))
w=3*np.cos(g)-22*np.maximum(np.sin(g),0)**7+rng.normal(size=q.shape)*9
for i in range(38):
 ang=rng.uniform(-np.pi,np.pi)
 dist=(theta-ang+.012*np.sin(14*r+i)+.004*np.sin(35*r-i)+np.pi)%(2*np.pi)-np.pi
 w-=rng.uniform(36,95)*np.exp(-(dist*r/rng.uniform(.001,.009))**2)*np.clip((r-rng.uniform(.14,.94))*12,0,1)
w-=40*np.clip((q-.77)*5,0,1)
im=[142,101,69]+w[:,:,None]*[1,.89,.71]
Image.fromarray(np.uint8(np.clip(im,2,255))).save('work/Grain.png')

