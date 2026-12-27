"""Five structured handbags. They belong to no outfit: one file and one atlas of their own, worn with anything.

Every bag has its own space. The origin is the middle of its upper edge, x runs across, y down and the front looks towards -z,
all in pixels of the figure. A strap is a straight mesh along y; the game bends it along the way it really hangs.
The houses are invented, and so are their emblems."""
import struct
import numpy as np
from numpy import sin,cos,pi
from .core import Mesh,join,orb,tube,unit
from .needle import levels
from .materials import rgb
from .atelier import grainy,ramp,ease,bell,shared,TAU
from .modern import piece,lit,cord_
from .atelier import uv
from .figure import fold

# ---------------------------------------------------------------- textures
def _band(res,rng,lo,hi):
    """Noise of one grain size that repeats without a seam."""
    f=np.fft.fftfreq(res)*res;r=np.hypot(*np.meshgrid(f,f));w=np.exp(-((r-(lo+hi)/2)/((hi-lo)/2))**2);n=np.fft.ifft2(np.fft.fft2(rng.normal(0,1,(res,res)))*w).real;return n/n.std()
class Beadwork:
    """Paints lit beads on a picture. Places run from 0 to 1. wide: how much wider a unit is across than down, so that beads stay round."""
    def __init__(self,img,wide=1.,wrap=True):self.img=img;self.res=img.shape[0];self.wide=wide;self.wrap=wrap
    def bead(self,x,y,r,color,light='#ffffff',facet=0,ring=False,shade=.42,stretch=1.,turn=0.):
        n=self.res;R=r*n;rx=R/self.wide*max(1,stretch)+2;ry=R*max(1,stretch)+2;cx,cy=x*n,y*n;i=np.arange(int(cx-rx),int(cx+rx)+2);j=np.arange(int(cy-ry),int(cy+ry)+2)
        if not self.wrap:i=i[(i>=0)&(i<n)];j=j[(j>=0)&(j<n)]
        if not len(i) or not len(j):return
        X,Y=np.meshgrid((i+.5-cx)*self.wide/R,(j+.5-cy)/R)
        if stretch!=1.:X,Y=(X*cos(turn)+Y*sin(turn))/stretch,-X*sin(turn)+Y*cos(turn)
        d=np.hypot(X,Y);cover=np.clip((1-d)*R+.5,0,1);h=np.sqrt(np.clip(1-d*d,0,1))
        if facet:a=np.arctan2(Y,X);h=np.where(d<.48,1,.55+.45*(np.floor((a/TAU+.5)*facet+.2)%2));glow=bell(d-.0,.30)*.55+bell(np.hypot(X+.42,Y+.46),.24)
        else:glow=bell(np.hypot(X+.34,Y+.38),.22)*1.0
        c=rgb(color)*(1-shade+shade*1.35*np.clip(.62*h+.30*(-X*.5-Y*.6)+.30,0,1.25))[...,None];c=c+(rgb(light)-c)*np.clip(glow,0,.95)[...,None]
        if ring:hole=bell(d,.30);c=c*(1-.6*hole)[...,None]
        q=np.ix_(j%n,i%n);self.img[q]=self.img[q]*(1-cover[...,None])+c*cover[...,None]
    def line(self,pts,r,color,light='#ffffff',gap=1.9,**k):
        p=np.asarray(pts,float);L=np.r_[0,np.hypot(np.diff(p[:,0])*self.wide,np.diff(p[:,1])).cumsum()]
        for s in np.linspace(0,L[-1],max(2,int(L[-1]/(r*gap)))):self.bead(np.interp(s,L,p[:,0]),np.interp(s,L,p[:,1]),r,color,light,**k)
def crystals(res,color,deep,lit_,rows,rng,wide=1.):
    """Close crystals of several sizes in shifted rows, set edge to edge."""
    img=np.empty((res,res,3));img[:]=rgb(deep)*.78;b=Beadwork(img,wide);r=.5/rows;cols=int(round(rows*wide*1.02));tones=[color,color,lit_,color,deep]
    for j in range(rows):
        for i in range(cols):
            t=rng.random();b.bead((i+.5*(j%2)+.5+rng.uniform(-.07,.07))/cols,(j+.5+rng.uniform(-.07,.07))/rows,r*rng.uniform(.92,1.12),tones[int(t*5)],'#ffffff',facet=8,shade=.34)
    return img
def wings():
    """Outlines of a butterfly's upper and lower wing at her left, smooth and closed."""
    t=np.linspace(0,1,33)
    for q in ([[.05,-.12],[.22,-.62],[.70,-1.02],[1.06,-.92],[1.0,-.45],[.55,-.08]],[[.06,.02],[.52,.04],[.86,.30],[.80,.66],[.52,.90],[.22,.52]]):
        q=np.array(q);n=len(q);i=np.floor(t*n).astype(int)%n;f=(t*n%1)[:,None];a,b,c,d=(q[(i+k)%n] for k in (-1,0,1,2));yield .5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
def garden(res,color,deep,lit_,accent,petal,wide=1.18):
    """The front of the garden bag, one picture for the whole panel: roses in white beads low at both sides, small flowers, berries and two butterflies."""
    rng=np.random.default_rng(77);img=crystals(res,color,deep,lit_,64,rng,wide);b=Beadwork(img,wide,False);W='#fffdfb';ruby='#b5123c'
    def arc(x,y,r,a0,a1,sq=1.):a=np.linspace(a0,a1,24);return np.stack([x+r*cos(a)/wide,y+r*sin(a)*sq],1)
    # Berries, thickest near the lower corners and along the sides.
    n=0
    while n<520:
        x,y=rng.random(2);side=abs(x-.5)*2;w=np.clip(side*1.35-.42,0,1)*(.35+.65*y)+.55*ease((y-.86)/.1)*.6
        if rng.random()>w:continue
        b.bead(x,y,rng.choice([.0065,.008,.0105]),rng.choice([ruby,petal,'#e0567f',accent,'#d32a45',W]),facet=8);n+=1
    def rose(x,y,s,seed):
        # A bed of raspberry crystals, five outer petals, three inner ones and the rolled heart.
        q=np.random.default_rng(seed);n=int(s/.0105)
        for j in range(-n,n+1):
            for i in range(-n,n+1):
                u=(i+.5*(j%2))/n;v=j/n*.9
                if np.hypot(u,v)<.93:b.bead(x+u*s/wide,y+v*s,.0072,q.choice([petal,petal,'#d85a86',ruby]),facet=8,shade=.5)
        for r,m,g,o in ((.62,5,.0112,.50),(.40,3,.0092,.27)):
            for k in range(m):
                a=TAU*k/m+seed*1.3+r*2.4;w=1.12 if m==5 else 1.25
                b.line(arc(x+cos(a)*s*o/wide,y+sin(a)*s*o,s*r*.86,a-w,a+w),g,W,shade=.16,gap=1.6)
        b.line(np.stack([x+s*np.linspace(.15,.03,24)*cos(np.linspace(0,8,24)+seed)/wide,y+s*np.linspace(.15,.03,24)*sin(np.linspace(0,8,24)+seed)],1),.0070,W,shade=.16)
    for x,y,s,k in ((.135,.755,.108,1),(.300,.735,.082,2),(.285,.900,.092,3),(.865,.715,.108,4),(.875,.545,.078,5),(.705,.895,.098,6),(.880,.900,.086,7),(.155,.575,.066,8)):rose(x,y,s,k)
    def daisy(x,y,r,c,core,m=7):
        for k in range(m):a=TAU*k/m+3*x;b.bead(x+cos(a)*r/wide,y+sin(a)*r,r*.46,c,shade=.28 if c==W else .4)
        b.bead(x,y,r*.46,core,facet=8)
    for x,y,r,c,k in ((.085,.18,.022,W,ruby),(.215,.36,.021,W,ruby),(.075,.42,.024,W,'#e0567f'),(.155,.29,.018,ruby,W),(.925,.15,.022,W,ruby),(.80,.24,.023,W,ruby),(.905,.30,.018,ruby,W),(.755,.40,.024,W,ruby),(.945,.42,.020,W,'#e0567f'),(.055,.93,.021,W,ruby),(.42,.94,.020,W,ruby),(.575,.955,.020,ruby,W),(.60,.10,.016,W,ruby),(.80,.65,.018,ruby,W),(.42,.80,.016,W,ruby)):daisy(x,y,r,c,k)
    def butterfly(x,y,s,turn,edge,fill):
        c,d=cos(turn),sin(turn)
        def at(p):p=np.asarray(p)*s;return np.stack([x+(p[:,0]*c-p[:,1]*d)/wide,y+p[:,0]*d+p[:,1]*c],1)
        for m in (-1,1):
            for q in wings():
                o=q.mean(0)
                for f,tone in ((.18,'#f6e58d'),(.42,fill),(.62,'#eef3ff'),(.80,fill)):b.line(at((o+(q-o)*f)*[m,1]),.0062,tone,facet=8,gap=1.6)
                b.line(at(q*[m,1]),.0074,edge,facet=8,gap=1.6)
        b.line(at([[0,-.5],[0,.6]]),.0085,'#7c1230');b.line(at([[0,-.5],[.22,-.95]]),.004,'#7c1230');b.line(at([[0,-.5],[-.22,-.95]]),.004,'#7c1230')
    butterfly(.440,.530,.074,-.25,'#b5164a','#9fbdf0');butterfly(.560,.745,.070,.18,'#b5164a','#c9d8f6')
    # The mark of the house, pressed in gold on a small plain field.
    word={'H':'101101111101101','E':'111100110100111','R':'110101110101101','M':'101111111101101','I':'111010010010111','N':'111111101101101'};x0=.5-.5*.112;p=.112/27
    y0=.142;j,i=np.mgrid[int((y0-.012)*res):int((y0+.036)*res),int((x0-.018)*res):int((x0+.130)*res)];img[j,i]=rgb(color)*.97
    for k,l in enumerate('HERMINE'):
        for q,on in enumerate(word[l]):
            if on=='1':X=x0+(k*4+q%3)*p;Y=y0+(q//3)*p*1.05;img[int(Y*res):int((Y+p)*res)+1,int(X*res):int((X+p)*res)+1]=rgb('#b98a3a')
    return img
def textile(kind,color='#ffffff',res=504,deep='#404040',lit='#ffffff',shadow=None,accent='#ffffff',petal='#ffffff',style='',seed=0):
    y,x=np.mgrid[:res,:res]/res;c=rgb(color);rng,grain=grainy(res,4100+seed+sum(map(ord,kind+style)))
    def out(img):return np.dstack((img,np.full((res,res),255.))).clip(0,255).astype('uint8')
    if kind=='hb_quilt':
        # Four diamonds each way. The shape has the same diamonds, so stitch and hollow meet.
        s=4*(x+y);t=4*(x-y);ds=abs(s-np.round(s));dt=abs(t-np.round(t));seam=np.minimum(ds,dt);puff=np.clip(sin(pi*s)*sin(pi*t),-1,1);puff=abs(puff)**.55;hollow=np.exp(-(seam/.060)**2)
        light=(.80+.24*puff) if style!='tweed' else .93+.10*puff
        if style=='pebble':
            n=_band(res,rng,58,92);m=_band(res,rng,30,55);crease=np.exp(-(n/.34)**2)*.8+np.exp(-(m/.20)**2)*.35;light=light*(1.05-.17*crease+.045*np.roll(crease,(2,2),(0,1)))+.012*grain;img=c*light[...,None];g=np.clip(n-1.0,0,1)*(.4+.6*puff)*.16
            img=img+(rgb(lit)-img)*g[...,None]
        elif style=='gloss':
            f=_band(res,rng,90,150);w=_band(res,rng,14,34);img=c*(light*(1+.030*f+.035*w))[...,None];g=np.clip(puff-.55,0,1)*.30*ease(.5+.5*(np.sign(sin(pi*s)*sin(pi*t))*0+cos(TAU*(s+.62))));img=img+(rgb(lit)-img)*np.clip(g,0,1)[...,None]
        else:
            # Bouclé: loops of thick and thin yarn over a loose weave, with gold thread and small sequins.
            N=42;wa=.5+.5*cos(TAU*(N*x+.10*_band(res,rng,6,14)));we=.5+.5*cos(TAU*(N*y+.10*_band(res,rng,6,14)));over=(np.floor(N*x)+np.floor(N*y))%2;yarn=np.where(over>0,wa,we)**.8;loop=_band(res,rng,34,62);fuzz=_band(res,rng,90,160)
            light=light*(.84+.20*yarn+.055*loop+.045*fuzz);img=c*light[...,None];gap=np.clip(.35-yarn,0,.35)/.35*np.clip(.6-loop,0,1);img=img+(rgb(deep)-img)*(.50*gap)[...,None]
            u=_band(res,rng,10,20);thread=np.exp(-(u/.055)**2)*(_band(res,rng,3,9)>.35)*(.4+.6*yarn);img=img+(rgb(accent)-img)*(.62*np.clip(thread,0,1))[...,None];b=Beadwork(img)
            for _ in range(300):b.bead(*rng.random(2),rng.uniform(.0035,.0068),rng.choice([accent,accent,petal]),'#fff6cf',shade=.55,facet=6)
        img=img*(1-(.16 if style=='tweed' else .40)*hollow)[...,None]
        # Two threads to a stitch, lying in the hollow.
        for d,along in ((ds,t),(dt,s)):
            on=np.exp(-(d/.020)**2)*ease(np.clip((.40-abs((along*7)%1-.5))/.10,0,1));img=img+(rgb(petal if style!='tweed' else lit)-img)*np.clip(on*(.62 if style!='tweed' else .0),0,1)[...,None]
        return out(img)
    if kind=='hb_grain':
        # Pebbled leather without quilting. y is the light of the fold.
        n=_band(res,rng,58,92);crease=np.exp(-(n/.34)**2);img=levels(y,color,deep,lit,shadow)*(1.03-.12*crease+.012*grain)[...,None];return out(img)
    if kind=='hb_medallion':
        # Sequins and tube beads, with rings of cream beads in shifted rows. The clusters in their middles are real beads.
        img=np.empty((res,res,3));img[:]=rgb(deep);b=Beadwork(img);tones=[color,color,petal,deep,lit,accent]
        for j in range(46):
            for i in range(46):
                x0=(i+.5*(j%2)+.5+rng.uniform(-.2,.2))/46;y0=(j+.5+rng.uniform(-.2,.2))/46;k=tones[int(rng.random()**1.4*6)]
                if rng.random()<.24:b.bead(x0,y0,.0062,k,'#e8ffff',stretch=2.6,turn=rng.uniform(0,pi),shade=.55)
                else:b.bead(x0,y0,.0125,k,'#d9f4f4',ring=True,shade=.5)
        for j in range(4):
            for i in range(4):
                cx=(i+.25+.5*(j%2))/4;cy=(j+.5)/4;d=np.hypot((x-cx+.5)%1-.5,(y-cy+.5)%1-.5);k=np.clip((.071-d)*res/2,0,1)[...,None];img[:]=img*(1-k)+rgb(deep)*.75*k
                for r,m,s in ((.0635,24,.0074),(.0490,19,.0068),(.0355,14,.0060)):
                    for q in range(m):a=TAU*(q+.5*(m%2))/m;b.bead(cx+r*cos(a),cy+r*sin(a),s*(1+.12*sin(3*q)),'#f1e4c9' if q%5 else '#dcc391','#ffffff',shade=.40)
        return out(img)
    if kind=='hb_lattice':
        # The border of the flap: crystals on the point between gold beads. Three rows, sixteen to a repeat.
        img=np.empty((res,res,3));img[:]=rgb(deep)*.6;b=Beadwork(img);b.wide=1.
        for j in range(4):
            for i in range(16):
                u=(i+.5*(j%2)+.25)/16;v=(j+.5)/4;du=((x-u+.5)%1-.5)*16;dv=(y-v)*4*.98;d=abs(du)*2+abs(dv)*1.0*2*.5;m=np.clip((.86-(abs(du)*1.9+abs(dv)*.98))*14,0,1);k=rgb([color,lit,petal][(i+2*j)%3]);f=.72+.30*np.clip(-du*1.2-dv*.8+.5,0,1)+.28*(np.hypot(du*1.9,dv*.98)<.34);tone=k*f[...,None];g=bell(np.hypot(du*1.9+.26,dv+.28),.15)[...,None];tone=tone+(255-tone)*g*.9;img[:]=img*(1-m[...,None])+tone*m[...,None]
        for j in range(5):
            for i in range(16):
                u=(i+.5*(j%2)+.75)/16;v=j/4
                # The picture is narrower across than down, so these are drawn in its own measure.
                du=((x-u+.5)%1-.5)*16*2.1;dv=(y-v)*4*1.05;d=np.hypot(du,dv);m=np.clip((.34-d)*18,0,1)[...,None];tone=rgb(accent)*(1.12-.9*d)[...,None]+90*bell(np.hypot(du+.10,dv+.11),.09)[...,None];img[:]=img*(1-m)+tone*m
        return out(img)
    if kind=='hb_crystal':return out(crystals(res,color,deep,lit,34,rng))
    if kind=='hb_garden':return out(garden(res,color,deep,lit,accent,petal))
    raise ValueError('Unknown bag material '+kind)

def _cl(c,d,l,s):return dict(kind='at_cloth',color=c,deep=d,lit=l,shadow=s)
def _gem(c,l='#ffffff'):return dict(kind='at_gem',color=c,lit=l)
def _metal(c,d,l):return dict(kind='at_plate',color=c,deep=d,lit=l)
def _four(*c):return dict(kind='at_sheet_vine',cells=list(c))
MATERIALS=dict(
    burgundy=dict(kind='hb_quilt',style='pebble',color='#651320',deep='#2c060d',lit='#c4626a',petal='#83303b'),
    onyx=dict(kind='hb_quilt',style='gloss',color='#1c1b1e',deep='#070708',lit='#b9bcc6',petal='#3b3a40'),
    boucle=dict(kind='hb_quilt',style='tweed',color='#f7edd4',deep='#c9b081',lit='#fffaf0',accent='#d6a743',petal='#c28d33'),
    lagoon=dict(kind='hb_medallion',color='#2f6d78',deep='#12333f',lit='#7fb9bd',accent='#c9b070',petal='#1f4f86'),
    lattice=dict(kind='hb_lattice',color='#e6909c',deep='#6b4a2a',lit='#f7e2d2',accent='#c99a4e',petal='#c9586c'),
    garden=dict(kind='hb_garden',color='#e7a5cb',deep='#b56a97',lit='#f8cfe4',accent='#f6e3ea',petal='#cf3f73'),
    crystal=dict(kind='hb_crystal',color='#e7a5cb',deep='#b56a97',lit='#f8cfe4'),
    wine=dict(kind='hb_grain',color='#6a1522',deep='#31070f',lit='#a8505a',shadow='#1c0408'),
    metals=_four(_metal('#cda45a','#6b4a1c','#ffedbb'),_metal('#aeb0b8','#4b4c55','#f4f6fb'),_metal('#d9b565','#7b581f','#fff3c9'),_metal('#7d7f88','#303138','#dfe2ea')),
    leathers=_four(_cl('#221f22','#0c0b0d','#6d6a72','#050506'),_cl('#eaa9cd','#b56f9b','#fbd9ea','#8a4d73'),_cl('#6f7681','#3a3f48','#b9c0ca','#23262c'),_cl('#3b3d42','#1b1c20','#7e828b','#0e0f11')),
    linings=_four(_cl('#7c2431','#3e0d16','#b7616b','#24060c'),_cl('#efe2c2','#b59a68','#fffaea','#8c7347'),_cl('#caa24f','#6d4d1e','#ffeab4','#4c340f'),_cl('#a08278','#5d463f','#d1b8ae','#3c2b26')),
    beads=_four(_gem('#ef8f9f','#ffe9ec'),_gem('#f6ead3'),_gem('#c4163f','#ffb6c6'),_gem('#fffdfa')),
    stones=_four(_gem('#e4ecf8'),_gem('#2a2a30','#cfd3dd'),_gem('#e58db8','#ffe6f3'),_gem('#4b7fd0','#dcebff')))
TABLE={'gold':('metals',0),'silver':('metals',1),'gilt':('metals',2),'gunmetal':('metals',3),
    'black':('leathers',0),'pink':('leathers',1),'grey':('leathers',2),'slate':('leathers',3),
    'wineline':('linings',0),'ivory':('linings',1),'goldleather':('linings',2),'taupe':('linings',3),
    'rosebead':('beads',0),'cream':('beads',1),'ruby':('beads',2),'pearl':('beads',3),
    'diamond':('stones',0),'jet':('stones',1),'rosestone':('stones',2),'azure':('stones',3)}
# How each cloth is lit, and what it is called where it can be dyed.
FABRICS=dict(burgundy='l',onyx='l',boucle='.',lagoon='g',lattice='g',garden='g',crystal='g',wine='l',metals='m',leathers='l',linings='l',beads='g',stones='g')
NAMES=dict(burgundy='quilted_leather',onyx='quilted_leather',boucle='bouclé',lagoon='beadwork',lattice='crystal_border',garden='crystal_front',crystal='crystals',wine='leather',gold='metal',silver='metal',gilt='metal',gunmetal='chain',
    black='leather',pink='leather',grey='piping',slate='chain_leather',wineline='lining',ivory='trim',goldleather='chain_leather',taupe='lining',rosebead='beads',cream='pearls',ruby='berries',pearl='pearls',diamond='crystals',jet='jet',rosestone='crystals',azure='blue_stones')

# ---------------------------------------------------------------- surfaces
def normal(f,x,y,hint,e=.012):
    """Which way a surface f(x,y) faces. hint: a direction it looks towards, or a function of the points."""
    a=f(x+e,y)-f(x-e,y);b=f(x,y+e)-f(x,y-e);n=np.cross(a,b);l=np.linalg.norm(n,axis=-1,keepdims=True);p=f(x,y);h=np.broadcast_to(hint(p) if callable(hint) else np.asarray(hint,float),p.shape);n=np.where(l>1e-9,n/np.maximum(l,1e-9),h);return n*np.where((n*h).sum(-1,keepdims=True)<0,-1,1)
def lines(a,b,step,origin=0.):
    """Grid lines at whole steps, and the two ends."""
    k=origin+step*np.arange(np.ceil((a-origin)/step-1e-6),np.floor((b-origin)/step+1e-6)+1);return np.unique(np.round(np.r_[a,k[(k>a+step*.22)&(k<b-step*.22)],b],6))
def pages(f,X,Y,mat,tx,ty,ox,oy,hint):
    """A surface with a repeating picture. tx, ty: size of one repeat, so X and Y must have lines where it ends."""
    def spans(A,t,o):
        k=np.floor((A[:-1]+A[1:])/2/t-o/t+1e-9);return [(np.r_[np.where(k==q)[0],np.where(k==q)[0][-1]+1],q) for q in np.unique(k)]
    x,y=np.meshgrid(X,Y);p=f(x,y);n=normal(f,x,y,hint)
    for i,a in spans(X,tx,ox):
        for j,b in spans(Y,ty,oy):s=np.ix_(j,i);yield mat,piece(p[s],n[s],np.clip((x[s]-ox)/tx-a,.004,.996),np.clip((y[s]-oy)/ty-b,.004,.996))
def quilted(f,x0,x1,y0,y1,mat,w,h,puff,hint,n=6,ox=None,oy=0.,fade=None):
    """Padded diamonds of size w x h. Their seams lie where the picture has its stitches."""
    ox=(x0+x1)/2 if ox is None else ox
    def g(x,y):
        s=(x-ox)/w+(y-oy)/h;t=(x-ox)/w-(y-oy)/h;d=puff*abs(sin(pi*s)*sin(pi*t))**.55
        if fade:d=d*fade(x,y)
        return f(x,y)+normal(f,x,y,hint)*d[...,None]
    yield from pages(g,lines(x0,x1,w/n,ox),lines(y0,y1,h/n,oy),mat,4*w,4*h,ox,oy,hint)
class Panel:
    """A front or back. W0, W: half width above and below. D0, D: half depth above and below. r: rounding of the lower corners. roll: how far the edge turns in."""
    def __init__(self,W0,W,H,D0,D,r=.5,roll=.2,belly=.1,side=-1,top=0.,round_top=0.):self.W0,self.W,self.H,self.D0,self.D,self.r,self.roll,self.belly,self.side,self.top,self.round_top=W0,W,H,D0,D,r,roll,belly,side,top,round_top
    def half(self,y):return self.W0+(self.W-self.W0)*np.clip((y-self.top)/(self.H-self.top),0,1)
    def wide(self,y):
        q=np.clip(y-(self.H-self.r),0,self.r);w=self.half(y)-self.r+np.sqrt(np.maximum(self.r**2-q*q,0))
        if self.round_top:q=np.clip(self.top+self.round_top-y,0,self.round_top);w=w-self.round_top+np.sqrt(np.maximum(self.round_top**2-q*q,0))
        return w
    def edge(self,x,y):
        """Distance to the outline."""
        r=self.r;qx=abs(x)-(self.half(y)-r);qy=y-(self.H-r);return r-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0))
    def deep(self,y):return self.D0+(self.D-self.D0)*np.clip((y-self.top)/(self.H-self.top),0,1)
    def __call__(self,x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));y=np.clip(y,self.top,self.H);w=self.wide(y)*.9995;x=np.clip(x,-w,w);e=np.clip(self.edge(x,y),0,self.roll);R=self.roll
        z=self.deep(y)+self.belly*(1-(x/self.half(y))**2)*np.clip(1-((y-self.top)/(self.H-self.top)*2-1.1)**2*.75,0,1)-(R-np.sqrt(np.maximum(R*R-(R-e)**2,0)));return np.stack([x,y,self.side*z],-1)
    def outline(self,n=61,y0=None,inset=0.):
        """Points round the sides and the lower edge, from her right to her left."""
        y0=self.top if y0 is None else y0;r=self.r;H=self.H;a=np.linspace(0,pi/2,9);v=np.linspace(y0,H-r,max(5,int((H-r-y0)/.28)+2));L=np.stack([-self.half(v),v],1);C=np.stack([-(self.half(H)-r)-r*cos(a),H-r+r*sin(a)],1);b=np.linspace(-(self.W-r),self.W-r,max(7,int(2*(self.W-r)/.30)))[1:-1];q=np.concatenate([L,C[1:],np.stack([b,0*b+H],1)]);R=np.concatenate([L,C[1:]])[::-1]*[-1,1];q=np.concatenate([q,R])
        t=unit(np.gradient(q,axis=0));m=np.stack([-t[:,1],t[:,0]],1);c=np.array([0,(H+y0)/2]);m*=np.where((m*(q-c)).sum(1)>0,1,-1)[:,None];return q-m*inset,m
def gusset(P,mat,v=.5,pleat=.0,y0=None,cols=7,over=.0):
    """The band between front and back. Its sides fold in a little towards the top."""
    q,m=P.outline(y0=y0);t=np.linspace(-1,1,cols)[:,None];d=(P.deep(q[:,1])-P.roll*.55)[None];up=ease(1-(q[:,1]-P.top)/(P.H-P.top))[None];f=pleat*(1-abs(t))*up*(abs(m[:,0])**2)[None];p=np.stack([q[None,:,0]-(f-over)*m[None,:,0],np.broadcast_to(q[None,:,1]+over*m[None,:,1],f.shape),t*d],-1)
    n=np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1));n=unit(n+1e-12);o=np.stack([m[:,0],m[:,1],0*m[:,0]],-1)[None];n=n*np.where((n*o).sum(-1,keepdims=True)<0,-1,1);yield mat,piece(p,n,np.linspace(.02,.98,len(q))[None],np.clip(v+.10*(1-abs(t))+0*p[...,0]-.10*up*(1-abs(t))*(pleat>0),.05,.95))
def piping(P,mat,r=.055,y0=None,v=(.42,.90),sides=6,out=0.):
    q,m=P.outline(y0=y0);z=P.side*(P.deep(q[:,1])-P.roll*.62);p=np.stack([q[:,0]+m[:,0]*out,q[:,1]+m[:,1]*out,z],1);yield cord_(p,mat,r,sides,v)
def stitches(q,n,mat,length=.105,gap=.055,wide=.022,off=.012,v=.80):
    """Single stitches along a line, each a flat thread on the leather."""
    q=np.asarray(q,float);n=np.broadcast_to(n,q.shape);L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];at=lambda s,a:np.stack([np.interp(s,L,a[:,i]) for i in range(3)],-1);k=max(1,int(L[-1]/(length+gap)));s=(np.arange(k)+.5)/k*L[-1];a,b=at(s-length/2,q),at(s+length/2,q);m=unit(at(s,n));t=unit(b-a+1e-9);w=np.cross(t,m)*wide;o=m*off
    P=np.stack([a-w+o,b-w+o,b+w+o,a+w+o],1);N=np.repeat(m[:,None],4,1);f=np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1]);P=np.where(((f*m).sum(1)>0)[:,None,None],P,P[:,::-1]);u=np.tile([[.2,v-.1],[.8,v-.1],[.8,v+.1],[.2,v+.1]],(k,1,1));yield mat,Mesh(np.concatenate([P,u,N],-1).reshape(-1,8),np.arange(4*k).reshape(-1,4))
def ring(c,ax,r,wire,mat,seg=20,sides=6,squash=1.,v=(.30,.95)):
    e,d,o=ax;a=np.linspace(0,TAU,seg+1);yield cord_(np.asarray(c)+(cos(a)[:,None]*e+sin(a)[:,None]*d*squash)*r,mat,wire,sides,v,True)
def disc(c,ax,r,mat,v=.5,seg=20,dome=0.,squash=1.):
    e,d,o=ax;a=np.linspace(0,TAU,seg+1);k=np.array([1,.72,.38,.02])[:,None];p=np.asarray(c)+(k*cos(a)*r)[...,None]*e+(k*sin(a)*r*squash)[...,None]*d+(dome*(1-k*k)+0*a)[...,None]*o;n=unit(np.broadcast_to(o,p.shape)+2*dome*((k*cos(a))[...,None]*e+(k*sin(a))[...,None]*d)/max(r,.01));yield mat,piece(p,n,.5+.46*k*cos(a),np.clip(v+(.30*k*sin(a) if v is None else 0*a+.16*k*cos(a-2.2)),.04,.96))
def plate(c,ax,poly,h,mat,bevel=.80,v=.72,back=False):
    """A raised shape with a bevelled edge from an outline seen from its middle."""
    e,d,o=ax;q=np.asarray(poly,float);q=np.r_[q,q[:1]] if np.linalg.norm(q[0]-q[-1])>1e-6 else q;m=q[:-1].mean(0);r=np.stack([q,q,m+(q-m)*bevel,m+(q-m)*bevel,m+(q-m)*.02]);z=np.array([0,h*.72,h,h,h])[:,None]
    p=np.asarray(c,float)+r[...,:1]*e+r[...,1:]*d+z[...,None]*o;t=np.gradient(q,axis=0);t[0]=t[-1]=q[1]-q[-2];s=unit(np.stack([t[:,1],-t[:,0]],1)+1e-12);s*=np.where((s*(q-m)).sum(1)>0,1,-1)[:,None];S=s[:,:1]*e+s[:,1:]*d;N=np.stack([S,unit(S+.35*o),unit(.55*S+o),np.broadcast_to(o,S.shape),np.broadcast_to(o,S.shape)]);u=np.linspace(0,1,len(q))[None]
    span=(q-m)/(abs(q-m).max()+1e-9);f=np.array([[.30],[.52],[.94],[v],[v]])+np.array([[0],[0],[0],[1.],[0]])*(.13*(-span[:,0]-span[:,1]))[None];yield mat,piece(p[:3],N[:3],u,np.clip(f[:3]+.10*(-S@np.array([.4,.8,.2]))[None],.04,.97));yield mat,piece(p[3:],N[3:],u,np.clip(f[3:],.04,.97))
def arcbar(c,ax,pts,r,mat,flat=.75,sides=6,lift=0.,v=(.34,.96)):
    """A cast bar along a line in the plane of the emblem. r may change along it."""
    e,d,o=ax;q=np.asarray(pts,float);p=np.asarray(c)+q[:,:1]*e+q[:,1:]*d+lift*o;yield mat,uv(tube(p,r,sides,flat),None,v)
def axes(out,down=(0,1,0)):o=unit(np.asarray(out,float));d=unit(np.asarray(down,float)-o*(o@np.asarray(down,float)));return np.cross(d,o),d,o
def rounded(w,h,r,n=5):
    """Outline of a rectangle with round corners."""
    a=np.linspace(0,pi/2,n);return np.concatenate([np.stack([sx*(w-r)+r*cos(a+b),sy*(h-r)+r*sin(a+b)],1) for sx,sy,b in ((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2))])

# ---------------------------------------------------------------- straps
LENGTH=46.
def chainstrap(metal,leather,link=.44,wide=.150,wire=.034,ribbon=.105,cord=False,sides=5,seg=10):
    """A chain with a ribbon of leather drawn through it. Straight along y, x lies flat, z looks out."""
    n=int(LENGTH/link);a=np.linspace(0,TAU,seg+1);b=np.linspace(0,TAU,sides+1);out=[]
    # The links overlap. They lie at a slant, first to one side and then to the other, as a curb chain does.
    R=link*.70
    for i in range(n):
        y=(i+.5)*link;s=1 if i%2 else -1;u=np.array([cos(.62),0,s*sin(.62)]);w=np.array([-s*sin(.62),0,cos(.62)]);t=np.array([0,1.,0]);k=np.sign(cos(a))*abs(cos(a))**.8;r=k[:,None]*t*R+sin(a)[:,None]*u*wide;d=unit(cos(a)[:,None]*t*wide+sin(a)[:,None]*u*R);N=cos(b)[:,None,None]*d[None]+sin(b)[:,None,None]*w;out.append(piece(np.array([0,y,0])+r[None]+wire*N,N,np.linspace(0,1,seg+1)[None],np.linspace(.42,.96,sides+1)[:,None]))
    yield metal,join(out)
    m=n*4+1;y=np.linspace(0,LENGTH,m);z=.062*sin(pi*y/link);q=np.stack([0*y,y,z],1);t=unit(np.gradient(q,axis=0));o=np.stack([0*y,-t[:,2],t[:,1]],1);x=np.linspace(-1,1,3)
    # Leather that dips under every second link: broad where it shows, pinched where the link holds it.
    w=ribbon*(1-.22*abs(cos(pi*y/link)))
    for g in (1,-1):
        p=q[None]+(x[:,None]*w[None])[...,None]*np.array([1,0,0])+g*(.022+.018*(1-x*x))[:,None,None]*o;N=unit(g*o[None]+.45*x[:,None,None]*np.array([1,0,0]));c=np.clip(.62+.20*abs(sin(pi*y/link))[None]-.22*abs(x)[:,None],.05,.95)
        for k in range(0,m-1,64):yield leather,piece(p[:,k:k+65],N[:,k:k+65],np.linspace(.01,.99,p[:,k:k+65].shape[1])[None],c[:,k:k+65])

# ---------------------------------------------------------------- a bag with a flap
class Flap:
    """The flap as a surface: up the back, over the top and down the front. s: the way along it."""
    def __init__(self,P,low,off,wide,r=.5,back=.55,round_=.42):
        self.P,self.low,self.off,self.r=P,low,off,r;D=P.D0+off;a=np.linspace(0,pi/2,7);q=[[back,D]]+[[round_*(1-sin(b))-off*.6*sin(b)*0-off,D-round_*(1-cos(b))] for b in a]+[[-off,0]]+[[round_*(1-sin(b))-off,-(D-round_*(1-cos(b)))] for b in a[::-1]];f=np.linspace(round_,low,14)[1:];q+=[[y,-(P.deep(y)+P.belly*np.clip(1-((y-P.top)/(P.H-P.top)*2-1.1)**2*.75,0,1)*.8+off)] for y in f];self.q=np.array(q);self.L=np.r_[0,np.hypot(*np.diff(self.q,axis=0).T).cumsum()];self.end=self.L[-1];self.wide_=wide
        self.top=np.interp(0,self.q[:,1][::-1],self.L[::-1])
    def wide(self,s):q=np.clip(s-(self.end-self.r),0,self.r);return self.wide_-self.r+np.sqrt(np.maximum(self.r**2-q*q,0))
    def edge(self,x,s):r=self.r;qx=abs(x)-(self.wide_-r);qy=s-(self.end-r);return r-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0))
    def __call__(self,x,s):
        x,s=np.broadcast_arrays(np.asarray(x,float),np.asarray(s,float));s=np.clip(s,0,self.end);w=self.wide(s)*.9995;x=np.clip(x,-w,w);y=np.interp(s,self.L,self.q[:,0]);z=np.interp(s,self.L,self.q[:,1]);e=np.clip(self.edge(x,s),0,.16);k=.10*(1-np.sqrt(np.maximum(0,1-(1-e/.16)**2)));o=self.out(s);return np.stack([x,y-k*o[...,1],z-k*o[...,2]],-1)
    def out(self,s):
        t=np.stack([np.interp(s+.03,self.L,self.q[:,i])-np.interp(s-.03,self.L,self.q[:,i]) for i in (0,1)],-1);t/=np.maximum(np.linalg.norm(t,axis=-1,keepdims=True),1e-9);return np.stack([0*t[...,0],t[...,1],-t[...,0]],-1)*1.
    def hint(self,p):y,z=p[...,1],p[...,2];return np.stack([0*y,np.where(y<.5,-.35-(.5-y)*2,0),z*.9],-1)
    def rim(self,s0=0.):
        s=np.r_[np.linspace(s0,self.end-self.r,26),self.end-self.r+self.r*sin(np.linspace(0,pi/2,8))[1:]];x=self.wide(s)
        a=np.stack([-x,s],1);b=np.linspace(-(self.wide_-self.r),self.wide_-self.r,17)[1:-1];return np.concatenate([a,np.stack([b,0*b+self.end],1),a[::-1]*[-1,1]])
def flapbag(W,H,D0,D,low,quilt,plain,edge,metal,w,h,puff,thread,tab=(.60,.66),pleat=.30,belly=.12,r=.42,n=6,tabcloth=None,cells=None,round_=.46):
    """Body, flap, tab and eyelets. low: how far the flap comes down. Returns the pieces and the frame of the clasp."""
    F=Panel(W*.985,W,H,D0,D,r,.20,belly);B=Panel(W*.985,W,H,D0,D,r,.20,belly*.6,1);L=Flap(F,low,.10,W+.045,round_);out=[];fade=lambda P:lambda x,y:np.clip(P.edge(np.clip(x,-P.wide(y),P.wide(y)),y)/.26,0,1)**.6
    def sheet(f,x0,x1,y0,y1,hint,oy,fd):
        if cells:return cells(f,x0,x1,y0,y1,hint,oy)
        return quilted(f,x0,x1,y0,y1,quilt,w,h,puff,hint,n,0.,oy,fd)
    out+=sheet(F,-W,W,low-.85,H,(0,0,-1.),L_off(L,low,h),fade(F));out+=sheet(B,-W,W,.12,H,(0,0,1.),0.,fade(B));out+=sheet(L,-L.wide_,L.wide_,0,L.end,L.hint,0.,lambda x,s:np.clip(L.edge(np.clip(x,-L.wide(s),L.wide(s)),s)/.24,0,1)**.6)
    out+=gusset(F,plain,.50,pleat);out+=piping(F,edge,.050);out+=piping(B,edge,.050)
    q=L.rim();p=L(q[:,0]*1.0,q[:,1]);o=unit(L.out(q[:,1])*np.sign((L.out(q[:,1])*L.hint(p)).sum(-1,keepdims=True)+1e-9));out.append(cord_(p-o*.035,edge,.052,6,(.40,.90)))
    if thread:
        k=q.copy();k[:,0]=np.clip(k[:,0],-(L.wide_-.17),L.wide_-.17);k[:,1]=np.minimum(k[:,1],L.end-.17-np.maximum(0,abs(k[:,0])-(L.wide_-.17-.30))**2*1.3);g=L(k[:,0],k[:,1]);m=normal(L,k[:,0],k[:,1],L.hint);out+=stitches(g+m*puff*.25,m,thread)
    # A lid closes the bag under the flap, for anyone who looks in from the side.
    x=np.linspace(-W+.02,W-.02,3);out.append((plain,piece(np.stack([np.stack([x,0*x+.10,0*x-D0+.03],-1),np.stack([x,0*x+.10,0*x+D0-.03],-1)]),np.array([0,-1.,0]),np.linspace(.1,.9,3)[None],np.full((2,1),.18))))
    # The round tab under the flap carries the clasp.
    tw,tl=tab;y0=low-.30;zf=lambda y:-(np.interp(y,L.q[-14:,0],-L.q[-14:,1])+.03) if False else None
    front=lambda x,y:F(x,y)[...,2]-.135
    T=Panel(tw,tw,low+tl,0,0,tw*.92,.09,0,-1,y0);tabf=lambda x,y:np.stack([T(x,y)[...,0],T(x,y)[...,1],T(x,y)[...,2]+front(T(x,y)[...,0]*.6,np.clip(T(x,y)[...,1],0,H-.05))-.03],-1)
    X=np.linspace(-tw,tw,15);Y=np.linspace(y0,low+tl,15)
    if tabcloth:out+=tabcloth(tabf,X,Y)
    else:x,y=np.meshgrid(X,Y);out.append((plain,piece(tabf(x,y),normal(tabf,x,y,(0,0,-1.)),np.linspace(.02,.98,15)[None],.60-.10*(np.linspace(-1,1,15)[None]*.6+.4*np.linspace(-1,1,15)[:,None]))))
    q,m=T.outline();p=tabf(q[:,0],q[:,1]);out.append(cord_(p+[0,0,.02],edge,.045,6,(.42,.92)))
    if thread:p=tabf(q[:,0]-m[:,0]*.115,q[:,1]-m[:,1]*.115);out+=stitches(p,(0,0,-1.),thread,.08,.045,.018)
    c=np.array([0,low+tl*.36,tabf(np.zeros(1),np.array([low+tl*.36]))[0,2]])
    # Eyelets for the strap on the upper back edge.
    for s in (-1,1):
        e=L(np.array([s*(W-.62)]),np.array([L.top-D0*.42]))[0];o=normal(L,np.array([s*(W-.62)]),np.array([L.top-D0*.42]),L.hint)[0];A=axes(o,(0,0,1.));out+=ring(e+o*.03,A,.175,.052,metal);out+=disc(e+o*.022,A,.15,'jet',.12,12)
    return out,c
def L_off(L,low,h):
    """Lets the diamonds of the body go on where the flap ends."""
    return low-(L.end%h)
FRONT=(np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,-1.]))

# ---------------------------------------------------------------- 1 · Chandelle
def crescent(s,r,a=1.25,n=17):t=np.linspace(-a,a,n);return np.stack([s*r*cos(t),r*sin(t)],1)
def candle_mark(c,size,metal,stone=None):
    """A flame between two moons."""
    c=np.asarray(c,float)
    for s in (-1,1):q=crescent(s,size*1.02,1.30);yield from arcbar(c,FRONT,q,size*np.interp(np.linspace(0,1,len(q)),[0,.5,1],[.05,.25,.05]),metal,.62,7,.055)
    t=np.linspace(0,TAU,25)[:-1];f=np.stack([.36*sin(t)*(1-.55*np.clip(-cos(t),0,1)**1.0)*(1+0*t),-.62*np.where(cos(t)>0,cos(t)*1.0,cos(t)*.52)],1);f[:,0]+=.06*np.clip(cos(t),0,1)**2;yield from plate(c+[0,-size*.12,-.05],FRONT,f*size,.085*size/.4,metal,.72)
    yield from plate(c+[0,size*.52,-.05],FRONT,rounded(size*.13,size*.27,size*.05,3),.075*size/.4,metal,.72)
def chandelle():
    b,c=flapbag(2.8,3.55,.52,.74,2.12,'burgundy','wine','wine','gold',.80,.92,.105,'wineline');return b+list(candle_mark(c+[0,.03,-.05],.42,'gold'))
# ---------------------------------------------------------------- 2 · Coquelle
def shell_mark(c,size,metal):
    """A scallop shell on a round lock."""
    c=np.asarray(c,float);t=np.linspace(-1.20,1.20,46);R=1.20+.055*abs(cos(t/.265*pi/1.0))-.10*t*t;f=np.stack([sin(t)*R,.60-cos(t)*R],1);yield from plate(c,FRONT,np.concatenate([f,[[.20,.74],[-.20,.74]]])*size,.075,metal,.94,.42)
    foot=np.array([0,size*.60])
    for k in range(-4,5):
        a=k*.265;L=size*(1.30-.030*k*k);q=foot+np.stack([sin(a)*L*np.linspace(.12,1,9),-cos(a)*L*np.linspace(.12,1,9)],1);yield from arcbar(c,FRONT,q,size*np.interp(np.linspace(0,1,9),[0,.8,1],[.035,.125,.085]),metal,.75,6,.075+.03*(1-(k/4)**2))
    yield from plate(c+[0,size*.62,-.05],FRONT,rounded(size*.30,size*.12,size*.08,4),.07,metal,.7);yield metal,orb(c+[0,size*.52,-.11],[size*.13]*3,8,6)
def coquelle():
    W,H=2.6,3.45;tx=2.2;low=1.98
    def cells(f,x0,x1,y0,y1,hint,oy):
        q=tx/12;return pages(f,lines(x0,x1,q,0.),lines(y0,y1,q,oy%tx-tx),'lagoon',tx,tx,0.,oy%tx-tx,hint)
    def tab(f,X,Y):
        x,y=np.meshgrid(X,Y);yield 'lagoon',piece(f(x,y),normal(f,x,y,(0,0,-1.)),.4375+.27*((x-X[0])/(X[-1]-X[0])-.5),.375+.29*((y-Y[0])/(Y[-1]-Y[0])-.60))
    b,c=flapbag(W,H,.58,.74,low,None,'grey','grey','gunmetal',.8,.9,0,None,(.58,.68),.26,.10,.40,cells=cells,round_=.24,tabcloth=tab)
    F=Panel(W*.985,W,H,.58,.74,.40,.20,.10);L=Flap(F,low,.10,W+.045,.24);out=list(b)
    # The border: crystals on the point along both sides and the lower edge of the flap.
    s=np.linspace(L.top+.18,L.end-.30,25);w=.36
    for g in (-1,1):
        p=np.stack([L(np.broadcast_to(g*(L.wide_-.07-w*k),s.shape),s) for k in np.linspace(0,1,4)]);n=np.stack([normal(L,np.broadcast_to(g*(L.wide_-.07-w*k),s.shape),s,L.hint) for k in np.linspace(0,1,4)]);m=(s-s[0])/2.55;out+=strips('lattice',p+n*.045,n,m,np.linspace(.02,.98,4))
    x=np.linspace(-(L.wide_-.10),L.wide_-.10,41);p=np.stack([L(np.clip(x,-L.wide(L.end-.06-w*k)+.04,L.wide(L.end-.06-w*k)-.04),np.full_like(x,L.end-.06-w*k)) for k in np.linspace(0,1,4)]);n=np.stack([normal(L,np.clip(x,-L.wide_+.3,L.wide_-.3),np.full_like(x,L.end-.10-w*k),L.hint) for k in np.linspace(0,1,4)]);out+=strips('lattice',p+n*.050,n,(x-x[0])/2.55,np.linspace(.02,.98,4));p=np.stack([L(x,np.full_like(x,L.top+.02+w*k)) for k in np.linspace(0,1,4)]);n=np.stack([normal(L,np.clip(x,-L.wide_+.3,L.wide_-.3),np.full_like(x,L.top+.02+w*k),L.hint) for k in np.linspace(0,1,4)]);out+=strips('lattice',p+n*.050,n,(x-x[0])/2.55,np.linspace(.02,.98,4))
    # Pink beads stand in the middle of every ring that shows.
    rng=np.random.default_rng(5);one=orb([0,0,0],[1,1,1],5,3);A=[];B=[]
    def clusters(f,hint,inside,oy,y0,y1):
        v0=oy%tx-tx
        for j in range(-1,12):
            for i in range(-10,11):
                x=(i+.25+.5*(j%2))*tx/4;y=v0+(j+.5)*tx/4
                if not y0<y<y1 or not inside(x,y):continue
                X,Y=np.array([x]),np.array([y]);c=f(X,Y)[0];o=normal(f,X,Y,hint)[0];e=unit(np.cross(o,[0,1,.1]));d=np.cross(e,o)
                for k in range(5):
                    a=TAU*k/4+.6*i+j;r=0 if k==4 else .062;q=c+o*(.045+(.03 if k==4 else 0))+(e*cos(a)+d*sin(a))*r;v=one.vertices.copy();v[:,:3]=v[:,:3]*(.052+.008*rng.random())+q;(B if k==4 and (i+j)%3==0 else A).append(Mesh(v,one.faces))
    clusters(L,L.hint,lambda x,s:abs(x)<L.wide_-.50 and s<L.end-.50 and not L.top-.10<s<L.top+.48,0.,.2,L.end);clusters(F,(0,0,-1.),lambda x,y:F.edge(np.array(x),np.array(y))>.07 and not(abs(x)<.66 and y<low+.76),L_off(L,low,.9),low+.13,H)
    out.append(('rosebead',join(A)));out.append(('ruby',join(B)));return out+list(shell_mark(c+[0,.02,-.05],.43,'silver'))
def strips(mat,p,n,u,v):
    """A band whose picture repeats along it. u: repeats along, rising."""
    a=np.floor(u+1e-9);k=np.arange(np.ceil(u[0]+1e-6),np.floor(u[-1]-1e-6)+1);U=np.unique(np.round(np.r_[u,k],7));at=lambda q:np.stack([np.stack([np.interp(U,u,q[i,:,m]) for m in range(3)],-1) for i in range(len(q))]);P,N=at(p),at(n);c=np.floor((U[:-1]+U[1:])/2)
    for q in np.unique(c):i=np.where(c==q)[0];i=np.r_[i,i[-1]+1];yield mat,piece(P[:,i],N[:,i],np.clip(U[i]-q,.004,.996)[None],np.asarray(v)[:,None])
# ---------------------------------------------------------------- 3 · Channoir
def cat_mark(c,size,metal):
    """The head of a cat with crystal eyes."""
    c=np.asarray(c,float);h=np.array([[0,-.52],[.26,-.55],[.47,-.98],[.72,-.42],[.80,.02],[.66,.40],[.34,.66],[0,.74]]);h=np.concatenate([h,h[-2:0:-1]*[-1,1]])
    yield from plate(c,FRONT,h*size,.10,metal,.80,.66)
    for s in (-1,1):
        yield from plate(c+np.array([s*.33*size,-.04*size,-.09]),axes((0,0,-1.),(s*.35,1,0)),np.stack([.17*cos(np.linspace(0,TAU,11)[:-1]),.09*sin(np.linspace(0,TAU,11)[:-1])],1)*size*1.25,.035,'jet',.5,.5)
        for k in (-1,0,1):yield from arcbar(c,FRONT,np.array([[s*.22,.30+.05*k],[s*.62,.26+.13*k],[s*1.08,.20+.24*k]])*size,.017,metal,1.,4,.105)
    yield from plate(c+[0,.24*size,-.095],FRONT,np.array([[-.11,-.05],[.11,-.05],[0,.09]])*size,.035,'jet',.5,.5)
class Bow:
    """A soft bow: two padded wings that are drawn together in the middle. a: round it, from the front down."""
    def __init__(self):self.W=2.9
    def tall(self,x):q=abs(x)/self.W;return (1.02+.62*ease((q-.12)/.55)-.10*ease((q-.72)/.28))*np.sqrt(np.clip(1-.50*np.clip((q-.84)/.16,0,1)**2.4,.05,1))
    def deep(self,x):q=abs(x)/self.W;return (.46+.34*ease((q-.10)/.36)-.20*ease((q-.60)/.40))*np.sqrt(np.clip(1-.62*np.clip((q-.84)/.16,0,1)**2.4,.05,1))
    def fold(self,x,a):
        """Folds run out of the band, some long and some short, and lose themselves in the padding."""
        q=abs(x)/self.W;t=TAU*a;g=np.sign(x);u=4.5*t/pi+.35*g+.22*sin(2*t+g);i=np.floor(u);long=.34+.30*abs(sin(i*2.4+g*1.1));k=ease((q-.09)/.10)*(1-ease((q-.30)/(long+.10)));return .30*k*(abs(sin(pi*u))**.62-.62)
    def __call__(self,x,a):
        x,a=np.broadcast_arrays(np.asarray(x,float),np.asarray(a,float));x=np.clip(x,-self.W,self.W);t=TAU*a;s,c=sin(t),cos(t);f=self.fold(x,a)
        return np.stack([x,1.72+np.sign(s)*abs(s)**.74*(self.tall(x)+f*.7),-np.sign(c)*abs(c)**.80*(self.deep(x)+f)],-1)
def channoir():
    B=Bow();hint=lambda p:np.stack([.12*p[...,0],(p[...,1]-1.75)*.9,p[...,2]*1.6],-1);out=[]
    w,h=.84,1/12
    for s in (-1,1):
        x0,x1=(.42,B.W) if s>0 else (-B.W,-.42);fade=lambda x,a:ease((abs(x)-1.25)/.8)*np.clip((B.W-abs(x))/.3,0,1)**.6;out+=quilted(B,x0,x1,0.,1.,'onyx',w,h*2,.095,hint,10,0.,0.,fade)
        # The end of the wing is a narrow gusset with a piped edge.
        a=np.linspace(0,1,49);r=B(np.full(49,s*B.W),a);m=r[:-1].mean(0);k=np.array([1,.6,.04])[:,None,None];p=m+(r[None]-m)*k+np.array([.07*s,0,0])*(1-k);out.append(('black',piece(p,np.array([s*1.,0,0]),np.linspace(0,1,49)[None],np.array([.34,.55,.60])[:,None])));out.append(cord_(r,'black',.055,6,(.45,.96),True))
        # Chain rings at the upper corners.
        c=np.array([s*(B.W-.12),B(np.array([s*(B.W-.12)]),np.array([.75]))[0,1]-.10,0]);out+=ring(c,(np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,1.])),.13,.036,'gold',14)
    # The band in the middle: quilted as well, and a little proud of the folds.
    def G(x,a):
        x,a=np.broadcast_arrays(np.asarray(x,float),np.asarray(a,float));t=TAU*a;s,c=sin(t),cos(t);e=1-(np.clip(abs(x)/.56,0,1))**6*.09;return np.stack([x,1.72+np.sign(s)*abs(s)**.62*1.07*e,-np.sign(c)*abs(c)**.70*.62*e],-1)
    out+=quilted(G,-.56,.56,0.,1.,'onyx',.56,1/6,.055,hint,6,0.,0.,lambda x,a:np.clip((.56-abs(x))/.16,0,1)**.6)
    for s in (-1,1):a=np.linspace(0,1,49);out.append(cord_(G(np.full(49,s*.56),a),'black',.050,6,(.42,.95),True));out+=stitches(G(np.full(49,s*.46),a)+0,normal(G,np.full(49,s*.46),a,hint),'black',.085,.05,.018,.075,.90)
    out+=cat_mark((0,1.72,-.70),.40,'gold');return out
def channoir_handle():
    """Two short loops of leather to put the hand through."""
    out=[]
    for z in (-.20,.20):
        t=np.linspace(0,1,27);x=.78*cos(pi*(1-t));y=.80-2.05*sin(pi*t)**.62;q=np.stack([x,y,z*(1-.35*sin(pi*t))+0*t],1);T=unit(np.gradient(q,axis=0));o=unit(np.cross(T,[0,0,1.]));k=np.linspace(-1,1,5)
        for g in (1,-1):p=q[None]+(k*.15)[:,None,None]*np.array([0,0,1.])+g*(.045+.02*(1-k*k))[:,None,None]*o[None];out.append(('black',piece(p,unit(g*o[None]+.3*k[:,None,None]*np.array([0,0,1.])),np.linspace(0,1,27)[None],np.clip(.62-.16*abs(k)[:,None]+.18*sin(pi*t)[None],.05,.95))))
        for g in (-1,1):out.append(cord_(q+np.array([0,0,g*.15]),'black',.046,5,(.45,.9)))
        out+=stitches(q-o*.0+np.array([0,0,0])+o*np.where((o*(q-[0,0,0])).sum(1)>0,1,1)[:,None]*.07,o,'black',.09,.05,.016,.004,.86)
    return out
# ---------------------------------------------------------------- 4 · Chenille
def moth_mark(c,size,metal):
    """A butterfly of bent gold wire over its own small caterpillar body."""
    c=np.asarray(c,float);yield from disc(c+[0,0,-.01],FRONT,size*.55,'gilt',.35,18,.015)
    for s in (-1,1):
        for cx,cy,rx,ry,t in ((.52,-.32,.50,.40,-.45),(.42,.36,.36,.34,.5)):
            a=np.linspace(0,TAU,25);u=rx*cos(a);w=ry*sin(a);q=np.stack([s*(cx+u*cos(t)-w*sin(t)),cy+u*sin(t)+w*cos(t)],1)*size;yield metal,uv(tube(np.asarray(c)+q[:,:1]*FRONT[0]+q[:,1:]*FRONT[1]+.075*FRONT[2],size*.105,6,.8,closed=True),None,(.35,.96))
        q=np.array([[0,-.50],[.10,-.80],[.30,-.98]])*[s,1]*size;yield from arcbar(c,FRONT,q,size*.045,metal,1.,5,.08);yield metal,orb(c+[q[-1,0],q[-1,1],-.08],[size*.075]*3,6,4)
    for k in range(4):yield metal,orb(c+[0,size*(-.42+.29*k),-.10],[size*(.17-.015*abs(k-1)),size*.17,size*.16],8,6)
def chenille():
    b,c=flapbag(2.62,3.5,.62,.88,2.02,'boucle','ivory','ivory','gold',.88,1.0,.120,None,(.60,.64),.10,.20,.50,tabcloth=lambda f,X,Y:[('boucle',piece(f(*np.meshgrid(X,Y)),normal(f,*np.meshgrid(X,Y),(0,0,-1.)),np.linspace(.13,.46,len(X))[None],np.linspace(.29,.62,len(Y))[:,None]))])
    # A loose fringe of the cloth along the edge of the flap, as tweed is finished.
    F=Panel(2.62*.985,2.62,3.5,.62,.88,.50,.20,.20);L=Flap(F,2.02,.10,2.665,.46);q=L.rim(.4);p=L(q[:,0],q[:,1]);o=normal(L,q[:,0],q[:,1],L.hint);t=unit(np.gradient(p,axis=0));m=np.cross(t,o);s=np.arange(len(p));a=.030*sin(2.4*s);b.append(cord_(p+o*.03+m*a[:,None],'goldleather',.030,5,(.4,.95)));b.append(cord_(p+o*.03-m*a[:,None],'ivory',.040,5,(.5,.95)))
    return b+list(moth_mark(c+[0,.04,-.04],.36,'gold'))
# ---------------------------------------------------------------- 5 · Birdkin Jardin
TOTE=Panel(2.62,2.90,4.55,.62,1.32,.26,.13,.05);TOTEBACK=Panel(2.62,2.90,4.55,.62,1.32,.26,.13,.05,1)
def bird_mark(c,ax,size,metal):
    """A small bird on a twig."""
    e,d,o=ax;c=np.asarray(c,float);q=lambda x,y,z=0:c+e*x*size+d*y*size+o*z
    b=np.array([[-.62,-.30],[-.52,-.52],[-.30,-.58],[-.10,-.40],[.22,-.20],[.60,.12],[.95,.42],[.50,.36],[.18,.42],[-.22,.32],[-.46,.02]]);yield from plate(q(0,0),ax,b*size,.05,metal,.74,.80)
    yield from plate(q(-.70,-.40),ax,np.array([[.12,-.10],[.12,.08],[-.20,.02]])*size,.03,metal,.7);yield metal,orb(q(-.40,-.40,.055),[size*.075]*3,5,4)
    yield from arcbar(c,ax,np.array([[-.75,.56],[-.1,.50],[.7,.62]])*size,size*.055,metal,1.,5,.02)
def birdkin():
    P,B=TOTE,TOTEBACK;out=[];X=np.linspace(-P.W,P.W,33);f=lambda x,y:P(x,y);x,y=np.meshgrid(X,np.linspace(.06,P.H,25));out.append(('garden',piece(f(x,y),normal(f,x,y,(0,0,-1.)),np.clip(.5+x/(2*P.W)*.985,.005,.995),np.clip(.004+.992*y/P.H,.005,.995))))
    out+=pages(B,lines(-P.W,P.W,.36,0.),lines(.0,P.H,.36,0.),'crystal',2.88,2.88,0.,0.,(0,0,1.))
    out+=gusset(P,'pink',.55,.42);out+=piping(P,'pink',.060);out+=piping(B,'pink',.060)
    # Under the flap the top is closed. Its lining is taupe.
    t=np.linspace(-1,1,5)[:,None];xx=np.linspace(-P.W0+.05,P.W0-.05,9)[None];p=np.stack(np.broadcast_arrays(xx,.10+.16*(1-t*t),t*(P.D0-.08)),-1);out.append(('taupe',piece(p,np.array([0,-1.,0]),np.linspace(0,1,9)[None],np.clip(.30+.12*t,0,1))))
    # The flap comes over from the back and lies on the upper front, cut out for the handles.
    L=Flap(P,.98,.075,P.W0+.03,.10,.30,.26)
    for a,b_ in ((-P.W0-.03,-1.20),(-.72,.72),(1.20,P.W0+.03)):out+=pages(L,lines(a,b_,.24,0.),lines(0,L.end,.24,0.),'crystal',2.88,2.88,0.,0.,L.hint)
    for a,b_ in ((-1.20,-.72),(.72,1.20)):out+=pages(L,lines(a,b_,.24,0.),lines(0,L.top+P.D0+.25,.24,0.),'crystal',2.88,2.88,0.,0.,L.hint);v=np.linspace(L.top+P.D0+.25,L.end,9);[out.append(cord_(L(np.full(9,k),v),'pink',.032,5,(.45,.9))) for k in (a,b_)]
    for a,b_ in ((-P.W0-.03,-1.20),(-.72,.72),(1.20,P.W0+.03)):v=np.linspace(a,b_,13);out.append(cord_(L(v,np.full(13,L.end)),'pink',.040,5,(.45,.92)))
    for s in (-1,1):v=np.linspace(0,L.end,22);out.append(cord_(L(np.full(22,s*(P.W0+.03)),v),'pink',.040,5,(.45,.92)))
    # The belt: two straps with gold plates meet at the turning lock.
    z=lambda x,y,o=0.:P(np.asarray(x,float),np.asarray(y,float))[...,2]-.10-o
    for s in (-1,1):
        k=np.linspace(0,1,17);u=s*(2.50-k*1.98);y0=1.30;h=np.linspace(-1,1,5)[:,None]*.155;q=np.stack(np.broadcast_arrays(u[None],y0+h,z(np.broadcast_to(u,(5,17)),np.broadcast_to(y0+h,(5,17)),.03+.018*(1-(h/.155)**2))),-1);out.append(('pink',piece(q,np.array([0,0,-1.]),k[None],np.clip(.66-.10*h/.155,0,1))))
        for g in (-1,1):e=np.stack([u,0*u+y0+g*.155,z(u,0*u+y0,.02)],1);out.append(cord_(e,'pink',.026,5,(.4,.9)));out+=stitches(np.stack([u,0*u+y0+g*.105,z(u,0*u+y0,.045)],1),(0,0,-1.),'ivory',.085,.055,.013,.004,.8)
        # A plate with a slot, a sliding loop and its four pins.
        c=np.array([s*.80,y0,float(z(np.array(s*.80),np.array(y0),.055))]);out+=frameplate(c,.335,.185,.17,.058,'gold')
        for px in (-.27,.27):
            for py in (-.12,.12):out.append(('gilt',orb(c+[px,py,-.055],[.022]*3,5,3)))
        c=np.array([s*1.98,y0,float(z(np.array(s*1.98),np.array(y0),.02))]);out+=plate(c,FRONT,rounded(.060,.225,.03,3),.075,'gold',.7)
    c=np.array([0,1.32,float(z(np.array(0.),np.array(1.32),.01))]);out+=plate(c,FRONT,rounded(.215,.275,.05,4),.055,'gold',.90,.60);out+=plate(c+[0,0,-.055],FRONT,rounded(.060,.17,.055,4),.085,'gilt',.70)
    for px in (-.16,.16):
        for py in (-.215,.215):out.append(('gilt',orb(c+[px,py,-.055],[.024]*3,5,3)))
    out+=bird_mark(c+[0,.0,-.14],FRONT,.13,'gold')
    # Beads that stand up from the picture: pearls on the roses, berries, and the wings of the butterflies.
    rng=np.random.default_rng(9);one=orb([0,0,0],[1,1,1],5,3);lots={m:[] for m in ('pearl','ruby','rosestone')}
    def bead(u,v,r,m):x=np.array([(u-.5)*2*P.W/.985]);y=np.array([v*P.H]);c=P(x,y)[0];q=one.vertices.copy();q[:,:3]=q[:,:3]*r+c+[0,0,-r*.35];lots[m].append(Mesh(q,one.faces))
    for x,y,s,k in ((.135,.755,.108,1),(.300,.735,.082,2),(.285,.900,.092,3),(.865,.715,.108,4),(.875,.545,.078,5),(.705,.895,.098,6),(.880,.900,.086,7),(.155,.575,.066,8)):
        for m in range(5):
            a=TAU*m/5+k*1.3+.62*2.4
            for b_ in (-1.0,-.5,0,.5,1.0):bead(x+(cos(a)*s*.50+s*.533*cos(a+b_))/1.18,y+sin(a)*s*.50+s*.533*sin(a+b_),.040,'pearl')
        bead(x,y,.044,'pearl')
    for _ in range(120):
        u,v=rng.random(2)
        if abs(u-.5)<.26+.2*(1-v) or v<.42 or not .03<u<.97 or v>.97:continue
        bead(u,v,rng.uniform(.028,.050),rng.choice(['ruby','rosestone']))
    out+=[(m,join(v)) for m,v in lots.items() if v]
    for (u,v,s,t) in ((.440,.530,.337,-.25),(.560,.745,.318,.18)):
        c=P(np.array([(u-.5)*2*P.W/.985]),np.array([v*P.H]))[0]+[0,0,-.03];A=axes((0,0,-1.),(-sin(t),cos(t),0))
        for g in (-1,1):
            for w in wings():
                q=w[::2]*[g,1]*s;lift=np.array([.02+.10*abs(q[:,0])/s])[0];pt=c+q[:,:1]*A[0]+q[:,1:]*A[1]+lift[:,None]*A[2];out.append(cord_(pt,'ruby',.024,5,(.4,.95),True))
        out.append(('ruby',uv(tube(c+np.array([[0,-.5,0],[0,0,0],[0,.6,0]])@np.stack([A[0],A[1],A[2]])*s+A[2]*.03,[.02,.035,.018],6),None,(.4,.95))))
    # Four gold feet.
    for sx in (-1,1):
        for sz in (-1,1):out.append(('gold',orb([sx*2.35,P.H+.05,sz*.85],[.13,.09,.13],10,5)))
    return out
def frameplate(c,w,h,slot,open_,mat):
    """A plate with rounded corners and a long slot."""
    a=np.linspace(0,TAU,33);o=np.stack([np.sign(cos(a))*abs(cos(a))**.35*w,np.sign(sin(a))*abs(sin(a))**.35*h],1);i=np.stack([np.sign(cos(a))*abs(cos(a))**.35*slot,np.sign(sin(a))*abs(sin(a))**.35*open_],1);R=[(o,0),(o,.045),(o*.94,.055),(i*1.10,.055),(i,.045),(i,.0)];p=np.stack([np.stack([r[:,0],r[:,1],0*a-z],1) for r,z in R])+c
    s=unit(np.stack([cos(a)/w,sin(a)/h,0*a],1));k=np.array([0,0,-1.]);N=np.stack([s,unit(s+k*.6),np.broadcast_to(k,s.shape),np.broadcast_to(k,s.shape),unit(k-s*.6),-s]);yield mat,piece(p,N,np.linspace(0,1,33)[None],np.clip(np.array([.3,.55,.80,.72,.95,.35])[:,None]+.12*cos(a-4),.05,.97))
    yield 'pink',piece(np.stack([c+[-slot,-open_,-.004],c+[slot,-open_,-.004],c+[-slot,open_,-.004],c+[slot,open_,-.004]]).reshape(2,2,3),np.array([0,0,-1.]),np.array([[0,1.]]),np.array([[.42],[.36]]))
def birdkin_handle():
    """Two rolled handles. Each ends in a pointed patch that is sewn to the bag."""
    out=[]
    for P,s in ((TOTE,-1),(TOTEBACK,1)):
        t=np.linspace(0,1,41);x=.96*cos(pi*(1-t));top=2.75;q=np.stack([np.sign(x)*abs(x)**.72*.98,-top*sin(pi*t)**.55+0*t,0*t],1);lowr=P(np.array([-.96,.96]),np.array([.9,.9]));z=lowr[0,2]+s*.13;q[:,2]=z*(1-.55*sin(pi*t))
        a=np.stack([np.full(6,-.98),np.linspace(1.02,.08,6),np.linspace(z+s*.03,z,6)],1);q=np.concatenate([a,q[1:-1],a[::-1]*[-1,1,1]]);r=np.interp(np.linspace(0,1,len(q)),[0,.10,.18,.82,.90,1],[.085,.135,.155,.155,.135,.085]);out.append(('pink',uv(tube(q,r,10),None,(.32,.92))))
        inner=q*np.array([1,1,1]);T=unit(np.gradient(q,axis=0));o=unit(np.cross(T,[0,0,1.]));o*=np.where((o*(q-[0,0,q[len(q)//2,2]])).sum(1)>0,-1,1)[:,None];out+=stitches((q+o*r[:,None])[4:-4],o[4:-4],'ivory',.10,.06,.013,.006,.8)
        for g in (-1,1):
            c=np.array([g*.98,1.30,float(P(np.array([g*.98]),np.array([1.30]))[0,2])+s*.035]);A=(np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,s*1.]));d=np.array([[-.10,-.62],[.10,-.62],[.17,-.30],[.36,.12],[.33,.26],[0,.66],[-.33,.26],[-.36,.12],[-.17,-.30]]);out+=plate(c,A,d,.045,'pink',.93,.62);k=np.r_[d,d[:1]]*.80;L=np.concatenate([np.linspace(k[i],k[i+1],5)[:-1] for i in range(len(k)-1)]);out+=stitches(c+L[:,:1]*A[0]+L[:,1:]*A[1]+A[2]*.045,A[2],'ivory',.075,.05,.012,.004,.8)
    return out
def birdkin_charm():
    """A cord with a gold padlock and a small crystal bell for its keys. It hangs from the foot of the handle at her right, at CHARM."""
    out=[]
    for m,q in _charm():
        # The bag grows deeper downwards, so everything leans outwards with it.
        v=q.vertices.copy();v[:,2]-=.17*np.maximum(v[:,1],0);v[:,:3]+=CHARM;out.append((m,Mesh(v,q.faces)))
    return out
CHARM=np.array([-.98,.36,-.86])
def _charm():
    out=[];O=np.array([0,0,-1.]);A=FRONT
    out.append(cord_(np.array([[.17,-.02,.10],[0,-.06,-.17],[-.17,-.02,.05],[0,.03,.17],[.17,-.02,.10]]),'pink',.042,6,(.4,.9)));out.append(cord_(np.array([[.02,0,-.17],[.06,.35,-.20],[.05,.9,-.18],[.03,1.35,-.16]]),'pink',.050,6,(.4,.92)))
    # The padlock leans on the cord.
    t=-.50;e=np.array([cos(t),sin(t),0]);d=np.array([-sin(t),cos(t),0]);L=(e,d,O);c=np.array([-.52,.44,-.24]);out+=plate(c,L,rounded(.31,.25,.05,4),.14,'gold',.94,.62);out+=plate(c+O*-.14*0+np.array([0,0,.14]),(e*-1,d,-O),rounded(.31,.25,.05,4),.02,'gold',.94,.5)
    for k in (-.19,-.14,.14,.19):out+=arcbar(c,L,np.array([[-.30,k],[0,k],[.30,k]]),.010,'gilt',1.,4,.14)
    a=np.linspace(0,pi,13);q=np.concatenate([[[.19,-.22]],np.stack([.19*cos(a),-.40-.19*sin(a)],1),[[-.19,-.22]]]);out+=arcbar(c+np.array([0,0,-.07]),L,q,.042,'gold',1.,7);out+=bird_mark(c+O*.145,L,.13,'gilt')
    # The bell: crystals on leather, narrow above and wide below.
    H=1.02;w=lambda y:.20+.22*ease(y/H*1.15);r=np.linspace(0,1,9)[:,None];x=np.linspace(-1,1,9)[None];y=r*H
    for g in (-1,1):p=np.stack(np.broadcast_arrays(.03+x*w(y),1.32+y+.10*(1-x*x)*(r>.99),-.16+g*(.055+.05*(1-x*x))),-1);n=unit(np.stack(np.broadcast_arrays(.5*x,0*x,g*1.),-1));out.append(('crystal',piece(p,n,.30+.22*(x+1)/2,.10+.26*r)))
    for g in (-1,1):q=np.stack([.03+g*w(r[:,0]*H),1.32+r[:,0]*H,0*r[:,0]-.16],1);out.append(cord_(q,'pink',.070,6,(.30,.80)))
    q=np.linspace(-1,1,9);out.append(cord_(np.stack([.03+q*w(H),1.32+H+.10*(1-q*q),0*q-.16],1),'pink',.070,6,(.30,.80)));out.append(('gold',orb([.03,1.34,-.16],[.13,.06,.10],8,4)));out.append(('pearl',orb([.13,2.10,-.27],[.045]*3,6,4)));return out

# ---------------------------------------------------------------- the file
def rod(b):return lambda:chainstrap(*b)
BAGS=dict(
    chandelle=dict(body=chandelle,strap=lambda:chainstrap('gold','wineline',.46,.155,.036,.100)),
    coquelle=dict(body=coquelle,strap=lambda:chainstrap('gunmetal','slate',.48,.168,.041,.108)),
    channoir=dict(body=channoir,handle=channoir_handle,strap=lambda:chainstrap('gold','black',.34,.100,.025,.060,sides=4,seg=8)),
    chenille=dict(body=chenille,strap=lambda:chainstrap('gold','goldleather',.46,.158,.038,.100)),
    birdkin=dict(body=birdkin,handle=birdkin_handle,charm=birdkin_charm))
SLOT=20
def panels():
    """Name, picture-ready mesh. One mesh for each part of a bag; its cloths share the atlas."""
    names=list(MATERIALS);side=4
    for bag,d in BAGS.items():
        for part,f in d.items():
            out=[]
            for mat,m in shared({'x':f},TABLE)['x']():
                v=m.vertices.copy();v[:,3:5]=(4.5+503*np.clip(v[:,3:5],0,1))/512 if mat not in ('metals','leathers','linings','beads','stones') else (4+504*np.clip(v[:,3:5],0,1))/512;i=names.index(mat);v[:,3]=(i%side+v[:,3])/side;v[:,4]=(i//side+v[:,4])/side;out.append(Mesh(v,m.faces))
            yield bag+'_'+part,join(out)
def sheet():
    from .atelier import textile as quarter
    n=512;p=np.zeros((4*n,4*n,4),'uint8');p[...,3]=255
    for i,s in enumerate(MATERIALS.values()):q=(textile if s['kind'].startswith('hb_') else quarter)(res=n-8,**s);p[i//4*n:i//4*n+n,i%4*n:i%4*n+n]=np.pad(q,((4,4),(4,4),(0,0)),mode='edge')
    return p
def letters():
    g=[['.']*8 for _ in range(8)]
    for i,m in enumerate(MATERIALS):
        for y in (0,1):
            for x in (0,1):g[i//4*2+y][i%4*2+x]=FABRICS[m]
    return ''.join(''.join(r) for r in g)
def encode():
    """The file of all bags and the names of its panels."""
    all=list(panels());out=[struct.pack('>4sIBBH',b'RW01',0,0,0,len(all))]
    for name,m in all:
        v=m.vertices.copy();v[:,:3]/=16;v[:,5:]=unit(v[:,5:]);step=np.array([32768.]*3+[65536.]*2+[1024.]*3);v=np.round(v*step)/step+0.;f=fold(v,m.faces);out.append(struct.pack('>BBBB7fii',SLOT,0,0,0,1,.3,.32,0,0,0,1,len(v),len(f))+v.astype('>f4').tobytes()+f.astype('>u2').tobytes())
    return b''.join(out),[n for n,_ in all]
def listing(names,tiles):
    """The lines of components.txt. tiles: what components.tiles says about the picture."""
    back={(t,q):n for n,(t,q) in TABLE.items()};order=list(MATERIALS);out=[]
    for i,_,letter,a,b in tiles:
        n=order[i] if i<100 else back[order[(i-100)//4],(i-100)%4];out.append(f't {i} {NAMES[n]} {letter} {a} {b}')
    return '\n'.join(['sheet handbags',*(f'p {i} handbag {n}' for i,n in enumerate(names)),*out])+'\n'
