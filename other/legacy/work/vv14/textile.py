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
 if i==0:
  # wide pools of reflected light and fine velvet nap
  gain=.94+.145*np.sin(math.tau*(2*Y+.15*np.cos(math.tau*X)))+.10*np.cos(4*math.tau*X+.72*np.sin(5*Y))+.055*np.sin(10*math.pi*Y+5*X)
 if i in (2,3,11,12,15):
  fold=(X-.58+.091*np.sin(6*Y))**2
  gain+=.129*np.exp(-fold/.007)-.085*np.exp(-((Y-.91)/.064)**2)+.041*np.sin(Y*16+X*2)
 if i==5:
  gain+=.086*np.cos(12*X+.8*np.sin(7*Y))+.043*np.sin(20*Y+2*X)
 if i==6:
  gain=.94-.29*np.cos(math.tau*X*16)-.15*np.cos(math.tau*Y)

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
# Fine textile motifs: deep tonal jacquard, delicate champagne stitching and very small crystals.
def tone_flower(d,x,y,r,c,highlight):
 for j in range(5):
  theta=j*math.tau/5+.5
  px=x+r*.61*math.cos(theta);py=y+r*.61*math.sin(theta)
  rad=r*.43
  d.ellipse((px-rad,py-rad,px+rad,py+rad),fill=c,outline=highlight,width=1)
 d.ellipse((x-r*.20,y-r*.20,x+r*.20,y+r*.20),fill=highlight)
def vine(d,x,y,h,s,c,hi,w=2):
 path=[(x+s*h*(.17*math.sin(t*math.pi*2.15)+.13*t),y-h*t) for t in np.linspace(0,1,81)]
 line(d,path,c,w)
 for i in range(2,12):
  t=i/12;xx,yy=path[int(80*t)]
  side=(-1)**i
  dx=h*.12*side;dy=-h*.06
  d.polygon([(xx,yy),(xx+dx*.55,yy+dy*.13),(xx+dx,yy+dy),(xx+dx*.29,yy+dy*.91)],fill=c)
  line(d,[(xx,yy),(xx+dx,yy+dy)],hi)
  if i%3==0:tone_flower(d,xx+dx,yy+dy,h*.042,c,hi)
 tone_flower(d,*path[-1],h*.055,c,hi)
def stitch(d,lo,hi,c):
 line(d,[(0,lo),(511,lo)],c,2)
 line(d,[(0,hi),(511,hi)],c,1)
 for x in range(5,510,12):
  line(d,[(x,lo+2),(x+4,hi-1)],c)
def crystals(d,count,y0,y1,seed):
 r=random.Random(seed)
 for _ in range(count):
  x=r.randrange(12,500);y=r.randrange(y0,y1)
  rad=r.choices([1,2,3,4],[8,4,2,1])[0]
  d.polygon([(x,y-rad),(x+rad,y),(x,y+rad),(x-rad,y)],fill=(195,154,149))
  d.point((x,y-1),fill=(245,222,198))
# Marquise stones with a dark seat, warm bevel, garnet and ice-white facets.
def cut(d,x,y,r,ratio=1.32):
 def shape(x,y,r):
  return [(x,y-r*ratio),(x+r,y),(x,y+r*ratio),(x-r,y)]
 d.polygon(shape(x,y+2,r+1),fill=(82,26,43))
 d.polygon(shape(x,y,r),fill=(195,136,119))
 d.polygon([(x,y-r*ratio),(x+r,y),(x,y+.4*r),(x-.65*r,y)],fill=(253,227,197))
 d.polygon([(x,y+.4*r),(x,y-r*ratio),(x-r,y)],fill=(223,174,162))
 d.line([(x-.35*r,y-.24*r),(x,y-r*ratio),(x+.45*r,y-.32*r)],fill=(255,251,238),width=2)
def star(d,x,y,r,ratio):
 for j in range(8):
  a=j*math.pi/4
  h=r*(1 if j%2==0 else .64)
  pts=[]
  for l,b in [(.18,-.24),(.93,0),(.18,.24)]:
   pts.append((x+h*(l*math.cos(a)-b*math.sin(a)),y+h*(l*math.sin(a)+b*math.cos(a))*ratio))
  d.polygon(pts,fill=(217,166,137) if j%2 else (243,205,179))
 cut(d,x,y,r*.32,ratio)
def medley(d,x,y,size,ratio,seed):
 r=random.Random(seed)
 for j in range(28):
  a=r.random()*math.tau;q=size*(.56+1.25*r.random())
  cut(d,x+q*math.cos(a),y+q*math.sin(a)*ratio,r.uniform(.043,.103)*size,ratio)
 star(d,x,y,size,ratio)
def rosette(d,x,y,r):
 for j in range(8):
  a=j*math.pi/4
  pts=[]
  for t in np.linspace(0,math.tau,22):
   b=.52+.48*math.cos(t)
   c=.29*math.sin(t)*(.37+b)
   pts.append((x+r*(b*math.cos(a)-c*math.sin(a)),y+.58*r*(b*math.sin(a)+c*math.cos(a))))
  d.polygon(pts,fill=(69,18,38),outline=(128,48,67),width=2)
 d.ellipse((x-r*.21,y-r*.12,x+r*.21,y+r*.12),fill=(120,45,62),outline=(73,21,42),width=3)
for i,h,k in [(0,0x312325,.22),(2,0x76223c,.38),(3,0x672035,.28),(4,0x481829,.19),(5,0x291b24,.19),(6,0x68142e,.28),(7,0x632037,.28),(8,0xc7a06a,.45),(9,0xe5d2c2,.16),(10,0x991534,.51),(11,0x832943,.42),(12,0x81253e,.37),(13,0x76223b,.35),(14,0x3c202b,.18),(15,0x75233d,.38)]:
 im=cloth(i,h,k,i*.4);d=ImageDraw.Draw(im)
 if i==2:
  # Woven lace on upper and lower corset, centre remains smooth satin.
  for x,y,h,s in [(65,235,211,1),(447,235,211,-1),(132,472,164,1),(379,472,164,-1)]:
   vine(d,x,y,h,s,(121,57,72),(164,91,106),3)
  for x,y,h,s in [(160,152,108,1),(352,152,108,-1),(211,461,95,1),(301,461,95,-1)]:
   vine(d,x,y,h,s,(164,114,106),(211,169,142),2)
  medley(d,267,137,65,.55,27)
  medley(d,110,102,29,.54,31)
  medley(d,417,108,24,.55,77)
  for j in range(8):cut(d,252+42*math.sin(j*.68),193+j*18,7-j*.45,.63)
  crystals(d,22,335,496,208)
  star(d,198,399,21,.56)
  star(d,354,426,18,.62)
 if i==3:
  for x,y,s in [(90,230,1),(425,247,-1),(105,490,1),(412,490,-1)]:
   vine(d,x,y,175,s,(91,38,55),(130,65,77),3)
 if i==5:
  # Faint velvet weave; a margin of repeating dark-on-dark thread.
  for x in range(30,512,67):
   vine(d,x,505,81,1,(46,32,41),(64,44,50),1)
 if i==6:
  # silk fan panel, a branching flower spray sweeps across the pleats
  for j in range(8):
   x=j*64
   path=[(x+64*t,383-84*math.sin(t*math.pi)) for t in np.linspace(0,1,36)]
   line(d,path,(203,146,98),4)
   for k in [5,12,23,30]:
    xx,yy=path[k];sgn=1 if k>18 else -1
    d.polygon([(xx,yy),(xx+sgn*12,yy+18),(xx+sgn*13,yy+52),(xx+sgn*4,yy+33)],fill=(176,111,79))
   floral(d,x+31,316,22,j)
   floral(d,x,392,15,j)
   star(d,x+32,218,14,2.65)
   line(d,[(x+32,132),(x+32,196)],(179,116,79),3)
  for yy in [77,90,448,469]:
   line(d,[(0,yy),(511,yy)],(198,149,95),4)
  for n in range(16):
   xx=n*32+16
   cut(d,xx,111,5,2.3)
   cut(d,xx,451,5,2.1)
 if i==7:
  # Rich, brocade damask on the longer tier. Dense near its hem, fades upward.
  for x in [0,171,342,512]:
   for sign in [-1,1]:
    wave=[(x+sign*86*t,454-68*math.sin(t*math.pi)) for t in np.linspace(0,1,42)]
    line(d,wave,(65,20,36),6)
    for n in [6,14,25,32]:
     xx,yy=wave[n]
     d.polygon([(xx,yy),(xx+sign*15,yy-14),(xx+sign*38,yy-18),(xx+sign*27,yy-5)],fill=(73,20,40))
   rosette(d,x,451,59)
   rosette(d,x+85,379,45)
   vine(d,x+85,366,85,1,(70,24,42),(95,33,54),3)
  stitch(d,491,503,(63,18,35))
 if i==11:
  # Much smaller, delicate botanical bead embroidery on the upper silk layer.
  for x,y,h,s in [(60,488,161,1),(448,488,161,-1),(179,492,120,1),(331,492,120,-1)]:
   vine(d,x,y,h,s,(158,85,89),(206,147,135),2)
  for x,y,r in [(100,376,7),(168,426,6),(412,376,7),(345,426,6)]:
   tone_flower(d,x,y,r,(194,121,120),(226,174,147))
  medley(d,246,441,64,.66,159)
  star(d,347,414,25,.66)
  star(d,146,423,22,.63)
  crystals(d,29,317,491,56)
  stitch(d,499,506,(171,102,104))
 if i==12:
  stitch(d,492,502,(124,41,63))
 if i==13:
  # Long horizontal woven folds, restrained changes in brightness.
  for y in (95,253,407):
   wave=[(x,y+16*math.cos(x/512*math.tau+.6)) for x in range(0,513,4)]
   line(d,wave,(83,25,45),3)
   line(d,[(x,y-3) for x,y in wave],(145,56,77),2)
 if i==14:
  stitch(d,30,42,(116,62,67));stitch(d,463,477,(116,62,67))
  for x in [35,150,256,362,478]:
   vine(d,x,373,245,1,(88,47,55),(129,77,76),2)
 if i==15:
  # A falling skirt hem with concentrated tonal leafwork and a few sparkling threads.
  for ix,x in enumerate([31,140,256,372,481]):
   vine(d,x,503,81+(ix%2)*23,(-1)**ix,(99,39,58),(146,69,85),2)
  stitch(d,501,508,(131,57,73))
  for x in range(0,513,8):
   y=490-24*(math.cos(math.tau*x/512)+1)*.5
   if x%16==0:cut(d,x,y,4,.33)
  medley(d,256,480,47,.33,122)
  star(d,50,461,22,.34);star(d,462,461,22,.34)
  crystals(d,14,430,497,33)
 if i in (8,9,10):
  d.polygon([(0,0),(512,0),(410,120),(100,80)],fill=tint(h,1.13))
 add(im,i)
a.save('out/assets/rudbeckia/textures/crimson.png',compress_level=7)
