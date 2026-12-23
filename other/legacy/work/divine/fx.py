import numpy as np, json,glob,zipfile,subprocess
from pathlib import Path
path=Path('effects/assets/ronova')
tex=path/'textures/entity/celestial/vesper.png'
tex.parent.mkdir(parents=True,exist_ok=True)
(path/'sounds').mkdir(exist_ok=True)
# Analytic opacity fields in UV space for four render materials.
y,x=np.mgrid[-1:1:256j,-1:1:256j]
r=np.hypot(x,y);theta=np.arctan2(y,x)
g=lambda t: np.exp(-t*t)
soft=g(r/.42)*.76+.36*g(r/.145)
star=.44*g(r/.45)+.82*g(r/.123)+g(x/(.008+.058*g(y/.21)))*g(y/.59)+g(y/(.011+.043*g(x/.19)))*g(x/.55)
ring=.71*g((r-.845)/.008)+.27*g((r-.845)/.04)+.51*g((r-.76)/.007)*np.maximum(0,np.cos(theta*6))**.6
ring+=.9*g((abs(r-.795)+.47*abs(np.sin(3*theta)))/.074)
ring+=.36*g((r-.714)/.006)*np.maximum(0,np.cos(theta*12))**.3
step=.35*g(r/.68)+.85*g((abs(x)*1.42+abs(y)*.79-.43)/.047)+.56*star
alpha=np.clip(np.hstack([star,soft,ring,step]),0,1)
rgba=np.repeat(np.full(alpha.shape+(1,),255,dtype='uint8'),4,axis=-1);rgba[:,:,3]=np.uint8(255*alpha)
subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1024x256','-i','-','-frames:v','1',str(tex)],input=rgba.tobytes(),check=True)
# A quiet glass harmonic chord, struck on three staggered notes.
t=np.arange(4*44100)/44100
audio=np.zeros_like(t)
for d,f,w in [(0,587.33,.62),(.36,880,.33),(.84,1174.66,.29),(1.39,1479.98,.18)]:
 a=np.maximum(t-d,0)
 for ratio,vol,dec in [(1,1,1.31),(2.003,.29,2.4),(3.997,.073,3.4),(1.003,.32,1.6),(5.42,.039,6)]:
  audio+=w*vol*np.sin(2*np.pi*f*ratio*a)*(1-np.exp(-a*48))*np.exp(-a*dec)
audio*=np.clip((4-t)/.65,0,1)**2
audio=audio*.68/max(abs(audio))
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','44100','-ac','1','-i','-','-c:a','libvorbis','-q:a','5',str(path/'sounds/celestial_unfold.ogg')],input=audio.astype('<f4').tobytes(),check=True)
z=zipfile.ZipFile(glob.glob('../../*1.14*.jar')[0])
p=path/'sounds.json';data=json.loads(z.read('assets/ronova/sounds.json'))
data['celestial_unfold']={'sounds':['ronova:celestial_unfold']}
p.write_text(json.dumps(data,ensure_ascii=False,indent=2))
