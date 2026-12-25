"""Frames, buttons, icons and ornaments of the salon. Painted large with soft edges, drawn smaller by the game."""
import numpy as np
from .armory import noise,blur
from .salon_paint import rgb,ease,Canvas,TAU
W,H=2048,1024
def grid(w,h):y,x=np.mgrid[0:h,0:w];return x+.5,y+.5
def cover(d,w=1.4):return np.clip(.5-d/w,0,1)
def box(x,y,w,h,r,inset=0):
    a=np.abs(x-w/2)-(w/2-inset-r);b=np.abs(y-h/2)-(h/2-inset-r);return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
def over(img,color,a):
    """Lays a color over an image with alpha."""
    a=np.clip(a,0,1);c=np.broadcast_to(color,img.shape[:2]+(3,));k=a+img[...,3]*(1-a);img[...,:3]=np.where(k[...,None]>1e-6,(c*a[...,None]+img[...,:3]*(img[...,3]*(1-a))[...,None])/np.maximum(k,1e-6)[...,None],img[...,:3]);img[...,3]=k
GOLD=(rgb('#7a5524'),rgb('#c49a4e'),rgb('#f3dfa2'))
def gold(x,y,w,h):
    t=np.clip(.5+.5*np.sin((x*.8+y)*.021+.6)+.10*np.sin((x-y)*.09),0,1)[...,None];return GOLD[0]*.25+GOLD[1]*(.75-.45*t)+GOLD[2]*(.45*t)+.10*(1-y/h)[...,None]
def bead(img,d,width,x,y,w,h):
    """A raised gold wire along the line d=0."""
    k=np.clip(1-np.abs(d)/(width/2),0,1);s=np.gradient(d);lit=np.clip(.62+.55*(-(s[1]*.6+s[0]*.8))*np.sign(d)*(1-k)+.35*k,0,1.25)[...,None];over(img,rgb('#4a3018'),cover(np.abs(d)-width/2-1.2)*.55);over(img,np.clip(gold(x,y,w,h)*lit*1.1,0,1),cover(np.abs(d)-width/2))
def parchment(w,h,seed,tone='#f4ead6',dark='#dcc6a0',vig=.55):
    n=noise(512,7,seed)[:h,:w] if h<=512 and w<=512 else noise(1024,7,seed)[:h,:w];f=noise(512,90,seed+1)[:h,:w];x,y=grid(w,h);e=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y));v=np.exp(-e/22)*vig
    return rgb(tone)+(rgb(dark)-rgb(tone))*np.clip(v+.28*n*n+.10*(f-.5),0,1)[...,None]
class Atlas:
    def __init__(s):s.i=np.zeros((H,W,4));s.names=[];s.x=s.y=2;s.row=0
    def put(s,name,img,edge=0):
        h,w=img.shape[:2]
        if s.x+w+2>W:s.x=2;s.y+=s.row+4;s.row=0
        assert s.y+h+2<=H,name;s.i[s.y:s.y+h,s.x:s.x+w]=img;s.names.append(f'{name} {s.x} {s.y} {w} {h} {edge}');s.x+=w+4;s.row=max(s.row,h)

def panel():
    w=h=288;x,y=grid(w,h);img=np.zeros((h,w,4));d=box(x,y,w,h,20,14);sh=np.exp(-np.clip(box(x,y-4,w,h,20,16),0,99)/6.)*.42;img[...,:3]=rgb('#2a180c');img[...,3]=sh
    over(img,parchment(w,h,201),cover(d));bead(img,d+3,7,x,y,w,h);bead(img,d+15,2.4,x,y,w,h)
    # A small rose with leaves in every corner.
    c=Canvas(img[...,:3]);a=Canvas(np.repeat(img[...,3:],3,2))
    for cx,cy,t in ((34,34,.25),(w-34,34,.75),(w-34,h-34,1.25),(34,h-34,1.75)):
        for o in (-.62,.62):c.leaf(cx,cy,30,np.pi*t+o,'#8d9a74')
        for o in (-1,1):q=np.linspace(0,1,12);ang=np.pi*t+o*np.pi/4;c.line(np.stack((cx+np.cos(ang)*q*46,cy+np.sin(ang)*q*46),1)+np.stack((np.cos(np.pi*t)*np.sin(q*np.pi)*7,np.sin(np.pi*t)*np.sin(q*np.pi)*7),1),1.5,'#a87f3c')
        c.rose(cx,cy,15,'#cf8f8d',int(t*4))
    img[...,:3]=c.i;return img
def plate(w,h,r,tone,dark,line,seed,wire=2.6,shadow=.32,light=.10,inset=6,press=0):
    x,y=grid(w,h);img=np.zeros((h,w,4));d=box(x,y,w,h,r,inset);img[...,:3]=rgb('#2a180c');img[...,3]=np.exp(-np.clip(box(x,y-2.5,w,h,r,inset),0,99)/3.)*shadow
    t=(y/h)[...,None];c=rgb(tone)+(rgb(dark)-rgb(tone))*np.clip(t*.8+.12*noise(512,40,seed)[:h,:w][...,None]+press*np.exp(d/5)[...,None],0,1);over(img,c,cover(d))
    if light:over(img,np.ones(3),np.exp(-((y-inset-wire-3)/3.2)**2)*cover(d+5)*light*2.4)
    if line=='gold':bead(img,d+wire/2,wire,x,y,w,h)
    elif line:over(img,rgb(line),cover(np.abs(d+wire/2)-wire/2))
    return img
def divider():
    w,h=512,40;x,y=grid(w,h);img=np.zeros((h,w,4));t=np.abs(x-w/2)/(w/2);over(img,rgb('#a87f3c'),cover(np.abs(y-h/2)-1.6*(1-t)**.4)*(t>.07)*(1-t**3))
    c=Canvas(img[...,:3]);m=np.zeros((h,w,3));k=Canvas(m)
    for o in (c,k):
        q=(lambda v:v) if o is c else (lambda v:'#ffffff')
        for s in (-1,1):o.leaf(w/2+s*12,h/2,30,0 if s>0 else np.pi,q('#8d9a74'));o.line(np.stack((w/2+s*(18+60*np.linspace(0,1,20)),h/2+np.sin(np.linspace(0,1,20)*np.pi*2)*9*(1-np.linspace(0,1,20))),1),1.3,q('#b48a45'));o.dot(w/2+s*80,h/2,4,q('#c49a4e'))
        o.rose(w/2,h/2,17,q('#cf8f8d'),5)
    img[...,:3]=c.i;img[...,3]=np.maximum(img[...,3],m.max(2)>.0);return img
def ribbon():
    """A silk banner with folded ends for the title."""
    w,h=1000,120;x,y=grid(w,h);img=np.zeros((h,w,4))
    def cloth(x0,x1,yy,a,shade):
        wave=np.sin(x*.012)*2;d=np.maximum(np.maximum(x0-x,x-x1),np.abs(y-yy-wave)-32);c=rgb('#c78988')*shade;c=c*(1+.10*np.sin(x*.05)*np.cos(x*.017)+.10*np.exp(-((y-yy+16)/9)**2))[...,None];over(img,np.clip(c,0,1),cover(d)*a)
        for s in (-1,1):over(img,gold(x,y,w,h),cover(np.maximum(np.maximum(x0+0-x,x-x1),np.abs(y-yy-wave-s*26)-1.5))*a)
    for s in (0,1):
        a,b=(34,170) if s==0 else (w-170,w-34);notch=np.where(np.abs(y-74)<32,(32-np.abs(y-74))*.55,0);edge=(x-a-notch) if s==0 else (b-notch-x);cloth(a,b,74,cover(-edge),.76)
    for s in (0,1):
        a=120 if s==0 else w-170;d=np.maximum(np.maximum(a-x,x-a-50),np.maximum(84-y,y-106+0*x));over(img,rgb('#7b4848'),cover(d))
    cloth(120,w-120,54,1,1.);img[...,3]=np.clip(img[...,3],0,1);return img
def soft(n,power):x,y=grid(n,n);r=np.hypot(x-n/2,y-n/2)/(n/2);img=np.ones((n,n,4));img[...,3]=np.clip(1-r,0,1)**power;return img
def knob():
    n=64;x,y=grid(n,n);r=np.hypot(x-32,y-32);img=np.zeros((n,n,4));img[...,3]=np.exp(-np.clip(np.hypot(x-32,y-34)-20,0,99)/3)*.4;d=r-21;over(img,gold(x*4,y*4,256,256),cover(d));over(img,GOLD[0],cover(np.abs(d+1)-1)*.7);s=np.clip(1-np.hypot(x-26,y-25)/24,0,1)[...,None];over(img,rgb('#d9b8a8')*(1-s)+rgb('#fffaf2')*s,cover(r-15));return img
def toggle(on):
    w,h=104,56;x,y=grid(w,h);img=plate(w,h,20,'#d08e8c' if on else '#cdbb9a','#a86463' if on else '#ab9670','gold',220+on,3.,.25,0,5,.35);k=knob();ox=w-60 if on else -4;oy=-4
    ys,xs=np.mgrid[0:64,0:64];ok=(xs+ox>=0)&(xs+ox<w)&(ys+oy>=0)&(ys+oy<h);full=np.zeros((h,w,4));full[ys[ok]+oy,xs[ok]+ox]=k[ok];over(img,full[...,:3],full[...,3]);return img

# ---------------------------------------------------------------------- icons: white masks, the game gives them their color
N=96
class Mark:
    def __init__(s):s.d=np.full((N,N),1e3);s.x,s.y=grid(N,N);s.cut=np.full((N,N),1e3)
    def line(s,pts,w=5,cut=False):
        p=np.asarray(pts,float)
        for a,b in zip(p[:-1],p[1:]):
            q=b-a;t=np.clip(((s.x-a[0])*q[0]+(s.y-a[1])*q[1])/max(1e-6,q@q),0,1);d=np.hypot(s.x-a[0]-t*q[0],s.y-a[1]-t*q[1])-w/2
            if cut:s.cut=np.minimum(s.cut,d)
            else:s.d=np.minimum(s.d,d)
        return s
    def curve(s,f,a,b,w=5,n=40,cut=False):t=np.linspace(a,b,n);x,y=f(t);return s.line(np.stack(np.broadcast_arrays(x,y),1),w,cut)
    def ring(s,x,y,r,w=5,a=0,b=TAU):return s.curve(lambda t:(x+r*np.cos(t),y+r*np.sin(t)),a,b,w)
    def disc(s,x,y,r,cut=False):
        d=np.hypot(s.x-x,s.y-y)-r
        if cut:s.cut=np.minimum(s.cut,d)
        else:s.d=np.minimum(s.d,d)
        return s
    def poly(s,pts,r=2,cut=False):
        p=np.asarray(pts,float);inside=np.zeros((N,N),bool);d=np.full((N,N),1e3)
        for a,b in zip(p,np.roll(p,-1,0)):
            q=b-a;t=np.clip(((s.x-a[0])*q[0]+(s.y-a[1])*q[1])/max(1e-6,q@q),0,1);d=np.minimum(d,np.hypot(s.x-a[0]-t*q[0],s.y-a[1]-t*q[1]))
            hit=((a[1]>s.y)!=(b[1]>s.y))&(s.x<(b[0]-a[0])*(s.y-a[1])/(b[1]-a[1]+1e-12)+a[0]);inside^=hit
        d=np.where(inside,-d,d)-r
        if cut:s.cut=np.minimum(s.cut,d)
        else:s.d=np.minimum(s.d,d)
        return s
    def img(s):i=np.ones((N,N,4));i[...,3]=np.clip(cover(s.d,1.8)-cover(s.cut,1.8),0,1);return i
def heart(t):return 48+30*np.sin(t)**3,45-(26*np.cos(t)-10*np.cos(2*t)-4*np.cos(3*t)-2*np.cos(4*t))*.95
def shape(f,n=60):x,y=f(np.linspace(0,TAU,n,endpoint=False));return np.stack(np.broadcast_arrays(x,y),1)
def icons():
    M=Mark;o={}
    o['heart']=M().line(np.concatenate((shape(heart),shape(heart)[:1])),5);o['heart_on']=M().poly(shape(heart),2)
    def turn(s):
        m=M().curve(lambda t:(48+s*27*np.cos(t),52+27*np.sin(t)),-np.pi*.86,np.pi*.62,6);a=-np.pi*.86;x,y=48+s*27*np.cos(a),52+27*np.sin(a);return m.poly([(x-s*13,y+1),(x+s*11,y+7),(x+s*2,y-17)],1.5)
    o['undo']=turn(1);o['redo']=turn(-1)
    o['reset']=M().ring(48,48,28,6,-1.1,4.2).poly([(66,12),(68,36),(46,26)],2).disc(48,48,6)
    o['close']=M().line([(28,28),(68,68)],7).line([(68,28),(28,68)],7);o['check']=M().line([(24,50),(41,67),(73,29)],8)
    o['left']=M().line([(58,22),(34,48),(58,74)],7);o['right']=M().line([(38,22),(62,48),(38,74)],7);o['down']=M().line([(22,38),(48,62),(74,38)],7);o['up']=M().line([(22,60),(48,36),(74,60)],7)
    o['plus']=M().line([(48,24),(48,72)],7).line([(24,48),(72,48)],7);o['minus']=M().line([(24,48),(72,48)],7)
    o['search']=M().ring(42,42,19,6).line([(56,56),(74,74)],8)
    o['save']=M().poly([(30,16),(66,16),(66,80),(48,64),(30,80)],3).poly([(37,24),(59,24),(59,30),(37,30)],1,True)
    o['trash']=M().line([(24,30),(72,30)],6).line([(40,29),(42,20),(54,20),(56,29)],5).line([(30,34),(34,76),(62,76),(66,34)],6).line([(42,42),(43,66)],4).line([(54,42),(53,66)],4)
    o['copy']=M().line([(36,60),(24,60),(24,20),(60,20),(60,32)],6).line([(38,36),(74,36),(74,78),(38,78),(38,36)],6)
    o['export']=M().line([(48,60),(48,18)],7).line([(33,32),(48,17),(63,32)],7).line([(22,52),(22,76),(74,76),(74,52)],6);o['import']=M().line([(48,16),(48,58)],7).line([(33,44),(48,59),(63,44)],7).line([(22,52),(22,76),(74,76),(74,52)],6)
    m=M().ring(48,48,20,9)
    for k in range(8):a=TAU*k/8;m.line([(48+24*np.cos(a),48+24*np.sin(a)),(48+33*np.cos(a),48+33*np.sin(a))],10)
    o['gear']=m
    m=M().disc(48,48,14)
    for k in range(8):a=TAU*k/8;m.line([(48+22*np.cos(a),48+22*np.sin(a)),(48+34*np.cos(a),48+34*np.sin(a))],5.5)
    o['sun']=m
    o['candle']=M().poly([(39,46),(57,46),(57,80),(39,80)],2).poly([(48,12),(57,28),(54,38),(48,41),(42,38),(39,28)],2).line([(28,82),(68,82)],5)
    m=M().disc(48,46,7)
    for k in range(5):a=TAU*k/5-np.pi/2;m.ring(48+15*np.cos(a),46+15*np.sin(a),11,5)
    o['rose']=m.line([(48,70),(48,88)],4)
    o['neutral']=M().ring(48,48,28,6).poly([(48+26*np.sin(t),48-26*np.cos(t)) for t in np.linspace(0,np.pi,20)],1)
    o['music']=M().line([(38,68),(38,24),(70,18),(70,60)],6).disc(30,69,10).disc(62,61,10)
    dress=[(40,16),(44,24),(52,24),(56,16),(62,20),(57,38),(76,80),(20,80),(39,38),(34,20)]
    o['gown']=M().poly(dress,2).line([(39,39),(57,39)],3.5,True).line([(44,46),(36,74)],2.6,True).line([(52,46),(60,74)],2.6,True)
    o['hair']=M().ring(48,40,18,6,-np.pi,0).curve(lambda t:(30-6*np.sin(t*5),40+t*42),0,1,7).curve(lambda t:(66+6*np.sin(t*5),40+t*42),0,1,7).curve(lambda t:(40-5*np.sin(t*5),30+t*8),0,1,4).curve(lambda t:(22-5*np.sin(t*5+1),48+t*30),0,1,5).curve(lambda t:(74+5*np.sin(t*5+1),48+t*30),0,1,5)
    o['face']=M().ring(48,48,29,5.5).disc(38,43,4).disc(58,43,4).ring(48,49,13,4.5,.5,np.pi-.5)
    o['hat']=M().curve(lambda t:(48+36*np.cos(t),62+10*np.sin(t)),0,TAU,6).poly([(28,58),(32,30),(48,24),(64,30),(68,58),(48,64)],2).line([(30,50),(48,54),(66,50)],4,True)
    o['jewel']=M().line([(30,34),(48,16),(66,34),(48,78),(30,34)],5).line([(30,34),(66,34)],4).line([(42,34),(48,74),(54,34),(48,18),(42,34)],3)
    o['fan']=M().ring(48,74,50,5,-np.pi*.88,-np.pi*.12).ring(48,74,30,4,-np.pi*.88,-np.pi*.12);[o['fan'].line([(48,76),(48+50*np.cos(a),74+50*np.sin(a))],4) for a in np.linspace(-np.pi*.88,-np.pi*.12,6)]
    o['glove']=M().poly([(34,84),(33,58),(22,46),(27,41),(37,48),(36,20),(42,19),(45,40),(47,14),(53,14),(54,40),(59,19),(65,21),(62,44),(68,32),(73,35),(64,60),(62,84)],1.5).line([(35,72),(62,72)],3.5,True)
    o['shoe']=M().poly([(18,38),(30,34),(48,56),(72,62),(82,70),(80,76),(40,76),(28,60),(26,78),(20,78)],2)
    o['armor']=M().poly([(48,14),(76,24),(74,52),(48,84),(22,52),(20,24)],3).poly([(48,24),(67,31),(65,50),(48,71),(31,50),(29,31)],1,True).line([(48,24),(48,70)],4).line([(31,40),(65,40)],4)
    o['walk']=M().poly([(36,20),(46,22),(47,42),(36,46),(30,34)],3).disc(38,56,8).poly([(56,42),(66,44),(66,64),(55,66),(50,54)],3).disc(58,76,8)
    o['stole']=M().curve(lambda t:(48+30*np.cos(t),20+34*np.sin(t)),0,np.pi,12).line([(20,26),(24,78)],12).line([(76,26),(72,78)],12)
    o['fit']=M().line([(18,60),(60,18),(78,36),(36,78),(18,60)],5);[o['fit'].line([(26+k*9,52-k*9),(32+k*9+(k%2)*4,58-k*9+(k%2)*4)],3.5) for k in range(5)]
    o['eye']=M().curve(lambda t:(48+34*np.cos(t),48+19*np.sin(t)*np.abs(np.sin(t))**.2),0,TAU,5.5).disc(48,48,10);o['eye_off']=M().curve(lambda t:(48+34*np.cos(t),44+17*np.sin(t)),0,np.pi,6);[o['eye_off'].line([(48+32*np.cos(a),46+17*np.sin(a)),(48+41*np.cos(a),48+27*np.sin(a))],5) for a in (.5,1.1,np.pi/2,np.pi-1.1,np.pi-.5)]
    o['front']=M().disc(48,24,11).poly([(38,38),(58,38),(72,80),(24,80)],3);o['back']=M().disc(48,24,11).poly([(38,38),(58,38),(72,80),(24,80)],3).line([(48,42),(48,64)],3,True).line([(42,46),(54,50),(42,54),(54,58)],2.5,True)
    o['shoe']=M().poly([(17,28),(26,24),(38,45),(56,60),(80,66),(82,74),(54,74),(34,58),(28,52),(26,76),(20,76),(19,50)],2.2).line([(36,34),(47,42)],3.5).disc(47,42,4)
    o['bag']=M().poly([(18,46),(78,46),(84,82),(12,82)],4).curve(lambda t:(48+20*np.cos(t),44+27*np.sin(t)),-np.pi,0,5.5).line([(17,59),(79,59)],3.5,True).disc(48,62,5.5,True)
    o['camera']=M().poly([(16,32),(33,32),(39,22),(57,22),(63,32),(80,32),(80,72),(16,72)],4).curve(lambda t:(48+13*np.cos(t),51+13*np.sin(t)),0,TAU,5,40,True).disc(71,40,2.6,True)
    o['portrait']=M().ring(48,38,16,5.5).curve(lambda t:(48+28*np.cos(t),84+26*np.sin(t)),-np.pi,0,6);o['full']=M().line([(22,34),(22,18),(38,18)],6).line([(74,34),(74,18),(58,18)],6).line([(22,62),(22,78),(38,78)],6).line([(74,62),(74,78),(58,78)],6).disc(48,48,7)
    o['run']=M().disc(56,20,9).poly([(46,32),(58,34),(54,54),(82,72),(22,80),(40,54)],3);o['leap']=M().disc(48,20,9).poly([(42,32),(54,32),(56,48),(74,66),(22,66),(40,48)],3).line([(30,82),(66,82)],4)
    o['sword']=M().line([(72,18),(36,60)],7).line([(26,50),(46,70)],6).line([(34,62),(22,76)],7);o['curtsy']=M().disc(44,28,9).poly([(38,40),(52,40),(56,54),(82,80),(14,80),(34,54)],3)
    o['pause']=M().line([(36,26),(36,70)],9).line([(60,26),(60,70)],9);o['play']=M().poly([(34,24),(72,48),(34,72)],3);o['turn']=M().curve(lambda t:(48+32*np.cos(t),52+12*np.sin(t)),-.3,TAU-1.3,6).poly([(76,28),(84,46),(64,46)],2)
    o['loop']=M().line([(24,44),(24,30),(68,30)],6).poly([(66,18),(80,30),(66,42)],2).line([(72,52),(72,66),(28,66)],6).poly([(30,54),(16,66),(30,78)],2)
    o['lock']=M().poly([(26,44),(70,44),(70,80),(26,80)],3).ring(48,42,14,6,-np.pi,0).disc(48,60,5,True).line([(48,60),(48,70)],4,True);o['person']=M().disc(48,30,14).curve(lambda t:(48+28*np.cos(t),82+30*np.sin(t)),-np.pi,0,8).poly([(22,80),(30,60),(48,54),(66,60),(74,80)],2)
    o['pin']=M().poly([(30,18),(66,18),(66,78),(48,62),(30,78)],3);o['edit']=M().line([(28,68),(66,30)],11).poly([(18,80),(22,64),(33,75)],1)
    o['drop']=M().poly([(48,14),(68,48),(66,64),(48,76),(30,64),(28,48)],4)
    return {k:v.img() for k,v in o.items()}

def sheet():
    a=Atlas();a.put('panel',panel(),64)
    a.put('field',plate(96,72,9,'#e6d5b3','#f1e6cd','#b89560',211,1.6,0,0,4,.55),20);a.put('button',plate(112,72,14,'#fbf3e2','#e2cfa8','gold',212,2.6),24);a.put('button_hover',plate(112,72,14,'#fff9ec','#f0dcb4','gold',213,3.4),24)
    a.put('button_on',plate(112,72,14,'#d49694','#a96664','gold',214,3.,light=.08),24);a.put('button_off',plate(112,72,14,'#e9dec8','#dccdaf','#c4b08a',215,1.6,.10,0),24)
    a.put('card',plate(120,120,10,'#f6ecd8','#dfcba6','#b89560',216,2.,.28,0),22);a.put('card_hover',plate(120,120,10,'#fdf6e7','#ead6b0','gold',217,3.,.38,0),22);a.put('card_on',plate(120,120,10,'#f3d9d0','#d9a8a2','gold',218,4.6,.42,0),22)
    a.put('chip',plate(88,56,22,'#f3e7ce','#e3d0a9','#b89560',219,1.6,.12,0,5),26);a.put('chip_on',plate(88,56,22,'#cf8d8b','#b17170','gold',221,2.,.18,0,5),26)
    a.put('toggle_off',toggle(False));a.put('toggle_on',toggle(True));a.put('knob',knob());a.put('track',plate(96,28,8,'#b59b6c','#d8c398','#94713a',222,1.4,0,0,4,.4),12);a.put('track_on',plate(96,28,8,'#cf8f8d','#b06e6d','gold',223,2.,0,0,4),12)
    a.put('note',plate(160,80,14,'#5a3a2a','#3b2418','gold',224,2.4,.4,.04),26)
    a.put('divider',divider());a.put('ribbon',ribbon());a.put('soft',soft(128,1.5));a.put('glow',soft(128,3));a.put('shadow',soft(128,.9));a.put('white',np.ones((16,16,4)),0)
    f=np.zeros((112,96,4));x,y=grid(96,112);d=box(x,y,96,112,8,7);bead(f,d,5,x,y,96,112);a.put('frame',f,20)
    s=np.zeros((64,64,4));x,y=grid(64,64);d=np.hypot(x-32,y-32)-24;s[...,:3]=1;s[...,3]=cover(d);a.put('swatch',s);t=np.zeros((64,64,4));bead(t,d+1.5,4,x,y,64,64);a.put('swatch_ring',t);t=np.zeros((64,64,4));bead(t,d-3,7,x,y,64,64);a.put('swatch_on',t)
    for k,v in icons().items():a.put('i_'+k,v)
    return (np.clip(a.i,0,1)*255+.5).astype(np.uint8),'\n'.join(a.names)+'\n'
