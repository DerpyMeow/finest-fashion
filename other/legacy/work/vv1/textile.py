import numpy as np, math, random
from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
S=512;a=Image.new('RGB',(2048,2048));rng=np.random.default_rng(4482)
Y,X=np.mgrid[:S,:S]/(S-1)
def rgb(h):return np.array([(h>>16)&255,(h>>8)&255,h&255],float)
def cloth(i,base,shine=0.18,phase=0):
 # Gradient follows the warp, leaving real fold shadows to Minecraft's lighting.
 light=np.cos(2*np.pi*(X+.035*np.sin(Y*5+phase))+.3)*.54 + np.cos(4*np.pi*X-.51+phase)*.23
 gain=1+shine*light+0.065*np.sin(np.pi*Y)-.05*Y
 noise=rng.normal(0,.83,(S,S)) + .22*np.sin(X*math.pi*256)
 val=np.clip(rgb(base)*gain[...,None]+noise[...,None],0,255).astype('uint8')
 return Image.fromarray(val)
def add(img,i):a.paste(img,(i%4*S,i//4*S))
def line(d,pts,color,width=1):d.line(pts,fill=color,width=width,joint='curve' if width>1 else None)
def tint(h,v):return tuple(np.clip(rgb(h)*v,0,255).astype(int))
def floral(d,x,y,size,tilt=0):
 # Hand-placed floral sprays, backstitched with old gold and pale champagne thread.
 for j in range(5):
  theta=tilt+j*math.tau/5
  px=x+size*.4*math.cos(theta);py=y+size*.4*math.sin(theta)
  r=size*.23
  d.ellipse((px-r+1,py-r+2,px+r+1,py+r+2), fill=(96,41,48))
  d.ellipse((px-r,py-r,px+r,py+r),fill=(199,144,129),outline=(228,186,158),width=1)
  d.ellipse((px-r*.48,py-r*.55,px+r*.48,py+r*.38),fill=(247,218,183))
 r=max(1,size*.16)
 d.ellipse((x-r,y-r,x+r,y+r),fill=(249,231,191))
 d.point((x-1,y-1),fill=(255,248,234))
def spray(d,x,y,h,s=1):
 # Gentle S-curve; little leaves and clustered five-petal flowers.
 path=[(x+s*h*(.19*math.sin(t*math.pi*1.8)+.24*t),y-h*t) for t in np.linspace(0,1,41)]
 line(d,[(xx+1,yy+1) for xx,yy in path],(108,56,42),3)
 line(d,path,(194,143,102),2)
 for j in range(1,7):
  t=j/7;xx,yy=path[int(40*t)];side=(-1)**j
  dx=h*.12*side;dy=-h*.10
  d.polygon([(xx,yy),(xx+dx*.72,yy+dy*.17),(xx+dx,yy+dy),(xx+dx*.26,yy+dy*.8)],fill=(180,130,95))
  line(d,[(xx,yy),(xx+dx,yy+dy)],(231,192,131))
  if j%2==0:floral(d,xx+dx*1.1,yy+dy,h*.07*(1.15-t*.35),t)
 floral(d,*path[-1],h*.12)
skin=Image.open('../ruby422/out/assets/rudbeckia/textures/vespers.png').convert('RGB').crop((512,0,1024,512))
add(skin,1)
for i,h,k in [(0,0x5c101c,.12),(2,0x991c35,.31),(3,0xb82740,.29),(4,0x681122,.27),(5,0x302026,.16),(6,0xe2c5a5,.10),(7,0x3a1e2b,.16),(8,0xb38b57,.4),(9,0xf2dfbc,.13),(10,0xa82640,.51),(11,0xa92640,.30),(12,0x871b34,.22),(13,0xb93650,.30),(14,0x412029,.12),(15,0xa22437,.3)]:
 im=cloth(i,h,k,i*.4);d=ImageDraw.Draw(im)
 if i==2:
  # Lightweight fine silver-gold stars distributed down the bodice and red skirt.
  random.seed(22)
  for _ in range(24):
   x=random.randint(24,488);y=random.randint(16,495)
   r=random.choice([1,1,2,3]);d.ellipse((x-r,y-r,x+r,y+r),fill=(218,170,145))
  for x,y,s in [(98,195,1),(430,280,-1),(68,450,1)]:
   spray(d,x,y,100,s)
 if i==11:
  # Specific embroidered floral cluster along lower skirt panel, large stretches of blank silk.
  for x,y,h,s in [(72,485,220,1),(166,473,135,1),(39,460,135,-1),(443,483,161,-1),(397,492,98,-1)]:
   spray(d,x,y,h,s)
  random.seed(44)
  for _ in range(38):
   x=random.randrange(28,484);y=random.randrange(290,500)
   d.ellipse((x-2,y-2,x+2,y+2),fill=(221,167,145))
  line(d,[(0,503),(512,503)],(139,47,60),3)
  line(d,[(0,507),(512,507)],(195,112,111),1)
 if i==13:
  # Highlights of short ruched cap. Subtle horizontal folds, no busy stripe pattern.
  for y in (57,211,395):
   wave=[(x,y+12*math.cos(x/512*math.tau)) for x in range(0,513,4)]
   line(d,wave,(159,35,65),3)
   line(d,[(x,y-3) for x,y in wave],(205,71,91),2)
 if i==14:
  for y in [35,465]:line(d,[(0,y),(512,y)],(114,70,63),3)
 if i in (8,9,10):
  # Facet-like color without emission.
  d.polygon([(0,0),(512,0),(410,120),(100,80)],fill=tint(h,1.18))
 add(im,i)
a.save('out/assets/rudbeckia/textures/crimson.png',compress_level=7)
