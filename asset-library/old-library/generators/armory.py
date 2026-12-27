"""Pictures for the armor that is worn over the dresses: leather, chain links, four metals and the smithing trims.

plate.png  4 x 4 tiles of 256 pixels. The numbers are used by Armory.java.
trim.png   4 x 4 tiles of 128 pixels, one for each trim pattern of the game, pale and tinted while the game runs.
The cut of every piece is data: source/src/main/resources/assets/finest_fashion/armor/styles.json."""
import numpy as np
from numpy import sin,cos,pi
TAU=2*pi
#          0 leather, tooled leather, links, iron | iron engraved, gold, gold relief, crystal | pale steel, netherite, netherite engraved, edges | small things, enamel, brass links, feather
SURFACES='llmm'+'mmmg'+'mmmm'+'mlm.'
PATTERNS=('coast','sentry','dune','wild','ward','eye','vex','tide','snout','rib','spire','wayfinder','shaper','silence','raiser','host')

def noise(n,cells,seed,octaves=4):
    """Smooth noise that repeats at the edges, about -1 to 1."""
    r=np.random.default_rng(seed);out=np.zeros((n,n));amp=1;total=0
    cx,cy=(cells,cells) if np.isscalar(cells) else cells
    for _ in range(octaves):
        g=r.uniform(-1,1,(cy,cx));y=np.arange(n)/n*cy;x=np.arange(n)/n*cx
        i=y.astype(int);j=x.astype(int);fy=(y-i)[:,None];fx=(x-j)[None];fy=fy*fy*(3-2*fy);fx=fx*fx*(3-2*fx)
        a=g[i][:,j];b=g[i][:,(j+1)%cx];c=g[(i+1)%cy][:,j];d=g[(i+1)%cy][:,(j+1)%cx]
        out+=amp*((a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy);total+=amp;amp*=.5;cx=min(n,cx*2);cy=min(n,cy*2)
    return out/total
def blur(a,r):
    for _ in range(r):a=(a+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/5
    return a
class Ink:
    """Draws raised lines into a height map with soft shoulders. Places run from 0 to 1, y down."""
    def __init__(s,n):s.n=n;s.h=np.zeros((n,n));s.y,s.x=(np.mgrid[0:n,0:n]+.5)/n
    def line(s,p,w,k=1.):
        p=np.asarray(p,float);w=np.broadcast_to(np.asarray(w,float),len(p))
        for a,b,u,v in zip(p[:-1],p[1:],w[:-1],w[1:]):
            m=max(u,v)*1.6+.004;x0,x1=sorted((a[0],b[0]));y0,y1=sorted((a[1],b[1]))
            i=slice(max(0,int((y0-m)*s.n)),max(0,int((y1+m)*s.n)+2));j=slice(max(0,int((x0-m)*s.n)),max(0,int((x1+m)*s.n)+2))
            X,Y=s.x[i,j],s.y[i,j]
            if X.size==0:continue
            d=b-a;t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/(d@d+1e-12),0,1);r=np.hypot(X-a[0]-t*d[0],Y-a[1]-t*d[1]);f=u+(v-u)*t
            s.h[i,j]=np.maximum(s.h[i,j],k*np.clip(1.35-r/np.maximum(f,1e-4),0,1)**.8)
        return s
    def dot(s,x,y,r,k=1.):s.h=np.maximum(s.h,k*np.sqrt(np.clip(1-((s.x-x)**2+(s.y-y)**2)/r**2,0,1)));return s
    def leaf(s,x,y,a,l,w,k=1.):
        dx,dy=s.x-x,s.y-y;u=(dx*cos(a)+dy*sin(a))/l;v=(-dx*sin(a)+dy*cos(a))/w;e=np.clip(4*u*(1-u),0,1)**.75
        h=np.where((u>0)&(u<1),np.clip(1-(np.abs(v)/np.maximum(e,1e-3))**2,0,1),0)**.6*(1-.35*np.exp(-(v*5)**2));s.h=np.maximum(s.h,k*h);return s
    def curl(s,x,y,r,a,turns=1.4,w=.012,flip=1,k=1.,leaves=True):
        """An acanthus scroll: a tapering spiral with leaves on its outer side."""
        t=np.linspace(0,1,46);f=r*(1-t)**.8;b=a+flip*TAU*turns*t;p=np.stack([x+f*cos(b),y+f*sin(b)],1);s.line(p,w*(1-.6*t),k);s.dot(x,y,w*1.9,k)
        if leaves:
            for i in (5,12,19,26):
                d=b[i]+flip*.55*pi*.55;s.leaf(p[i,0],p[i,1],d,r*.62*(1-t[i]*.6),w*1.8,k*.9)
        return s
    def both(s):s.h=np.maximum(s.h,s.h[:,::-1]);return s
def relief(h,deep=1.,light=(-.55,-.8)):
    """Brightness of a height map: lit from the upper left, darker in the hollows."""
    gy,gx=np.gradient(h);k=len(h)/18.;slope=-(gx*light[0]+gy*light[1])*k*deep
    return np.clip(slope,-1,1)*.42+(h-blur(h,6))*.30*deep
def paint(level,ramp):
    """Colors along a ramp from dark to light."""
    r=np.array([[int(c[i:i+2],16) for i in (0,2,4)] for c in ramp],float);t=np.clip(level,0,1)*(len(r)-1);i=np.minimum(t.astype(int),len(r)-2);f=(t-i)[...,None]
    return r[i]*(1-f)+r[i+1]*f
def rgba(c,a=None):
    c=np.clip(np.rint(c),0,255);a=np.full(c.shape[:2],255.) if a is None else np.clip(np.rint(a*255),0,255);return np.dstack([c,a]).astype(np.uint8)

IRON=('413e40','767371','aeaba7','d9d6d1','faf9f6');GOLD=('5b3711','9c6a1e','d2a03a','f0cd70','fff3c0');STEEL=('27505b','4f8d97','8fcfd2','c9f1ee','f7ffff');NETHER=('17131a','2f2932','4a424d','6d6470','a79ca6')
N=256
def border(k,inner=.085):
    """Two lines and a row of beads round a plate."""
    for a in (.022,inner):k.line([(a,a),(1-a,a),(1-a,1-a),(a,1-a),(a,a)],.006,.9)
    m=(.022+inner)/2
    for t in np.linspace(.03,.97,25):
        for x,y in ((t,m),(t,1-m),(m,t),(1-m,t)):k.dot(x,y,.011,.8)
    return k
def scrolls(w=.012,k=1.):
    """The large engraving: a stem that rises from the middle and opens in scrolls. Mirrored left and right."""
    i=Ink(N);i.line([(.5,.92),(.5,.12)],[.012,.006],k)
    for y,r,f in ((.78,.135,1),(.52,.15,-1),(.25,.115,1)):
        i.curl(.5+.20,y,r,pi*(.95 if f>0 else 1.05),1.45,w,f,k);i.curl(.5+.385,y-.13*f,.062,pi*.8,1.2,w*.75,-f,k,False)
        i.line([(.5,y+.10),(.545,y+.07),(.5+.20-r,y)],[w,w*.9,w*.8],k)
    for y in (.12,.36,.62):i.leaf(.5,y+.07,-pi/2-.5,.10,.018,k).leaf(.5,y+.07,-pi/2,.13,.016,k)
    return border(i.both())
def metal(ramp,base,brush,engrave=None,deep=1.,hammer=0.,seed=0):
    g=noise(N,(4,96),seed+1,3)*brush+noise(N,4,seed+2,4)*.055
    if hammer:
        r=np.random.default_rng(seed+5);p=r.uniform(0,1,(150,2));y,x=(np.mgrid[0:N,0:N]+.5)/N;d=np.full((N,N),9.)
        for a,b in p:dx=np.abs(x-a);dy=np.abs(y-b);d=np.minimum(d,np.hypot(np.minimum(dx,1-dx),np.minimum(dy,1-dy)))
        h=(d/.07)**2;g=g+relief(np.clip(h,0,1.2),.35)*hammer
    level=base+g
    if engrave is not None:level=level+relief(engrave.h,deep)-.10*(engrave.h<.02)*(blur(engrave.h,8)>.03)
    return paint(level,ramp)
def leather(tool=False):
    n=noise(N,28,11,3);pores=np.clip(noise(N,90,12,2)-.25,0,1);level=.80+.10*noise(N,5,13,4)+relief(n*.09,.8)-.22*pores
    if tool:
        i=scrolls(.011,.9);level=level+relief(-i.h,.9)-.06*(i.h>.3)
        for t in np.linspace(.02,.98,34):
            for x,y in ((t,.125),(t,.875),(.125,t),(.875,t)):
                if .11<x<.89 and .11<y<.89:level=level+.0
    c=np.clip(level,0,1)[...,None]*255;return np.repeat(c,3,2)
def links(ramp,seed):
    """Four in one: every ring passes through its neighbours. Between them one sees the cloth."""
    k=8;y,x=(np.mgrid[0:N,0:N]+.5)/N*k;col=np.zeros((N,N));a=np.zeros((N,N));top=np.full((N,N),-9.)
    for row in range(2):
        for wx in (-1,0,1):
            for wy in (-1,0,1):
                u=(x-(.5 if row else 0))%1-.5+wx;v=(y-row*.5)%1-.5+wy;r=np.hypot(u,v*1.12);ring=1-np.abs(r-.41)/.125;m=ring>0
                over=(u if row else -u)*.8+ring*.25+wy*.02;z=np.where(m,over,-9);w=z>top
                shade=.42+.42*np.sqrt(np.clip(ring,0,1))+.22*(-v-u*.4)/.5*np.sign(.41-r+.02)*-1
                col=np.where(w,shade,col);a=np.where(m,1,a);top=np.maximum(top,z)
    return rgba(paint(col+.05*noise(N,16,seed,2),ramp),a)
def crystal():
    """Cut crystal: clear planes with bright edges. The facets themselves are modelled."""
    y,x=(np.mgrid[0:N,0:N]+.5)/N;r=np.random.default_rng(5);level=np.full((N,N),.52)
    for _ in range(26):
        a=r.uniform(0,TAU);c=r.uniform(0,1,2);d=(x-c[0])*cos(a)+(y-c[1])*sin(a);level+=np.where(d>0,1,-1)*r.uniform(.01,.045)+.10*np.exp(-(d*90)**2)*r.uniform(.2,1)
    return paint(level+.05*noise(N,5,6,3),('1f7f8d','35b3b8','6fe0dc','b9f7f1','ffffff'))
def quarters(four):
    out=np.zeros((N,N,4),np.uint8);h=N//2
    for i,q in enumerate(four):out[i//2*h:i//2*h+h,i%2*h:i%2*h+h]=q[:h,:h]
    return out
def rolled(ramp,base,twist=0):
    y,x=(np.mgrid[0:N,0:N]+.5)/(N//2);v=y%1;level=base+.20*cos((v-.35)*TAU)+.03*noise(N,(6,60),31,2)
    if twist:level=level+.24*sin((x*twist+v*2)*TAU)
    return rgba(paint(level,ramp))
def feather():
    y,x=(np.mgrid[0:N,0:N]+.5)/N;u=np.abs(x-.5)*2;w=np.clip(sin(pi*np.clip(y*.93+.05,0,1)),0,1)**.55*.93;barb=.5+.5*sin((y*1.0+u*.35)*TAU*26)
    a=(u<w-.10*barb*(u>.25))*1.;notch=(np.abs(((y*3.1+u*.5)%1)-.5)<.045)&(u>.45);a[notch]=0
    level=.70+.16*barb*(u>.05)+.12*(1-u)-.30*np.exp(-(u*22)**2)*(y>.1);c=np.clip(level,0,1)[...,None]*255;return rgba(np.repeat(c,3,2),a)
def plate():
    big=scrolls();fine=scrolls(.009,.9)
    tiles=[rgba(leather()),rgba(leather(True)),links(IRON,3),rgba(metal(IRON,.60,.10,seed=1)),
        rgba(metal(IRON,.60,.07,big,.62,seed=2)),rgba(metal(GOLD,.58,.05,hammer=.55,seed=3)),rgba(metal(GOLD,.56,.04,big,1.35,seed=4)),rgba(crystal()),
        rgba(metal(STEEL,.58,.07,fine,.8,seed=6)),rgba(metal(NETHER,.42,.12,hammer=.35,seed=7)),None,None,None,None,links(GOLD,8),feather()]
    n=metal(NETHER,.40,.10,big,.9,seed=9);ember=np.clip(fine.h-.25,0,1)[...,None]*.85;tiles[10]=rgba(n*(1-ember)+paint(.45+.3*relief(fine.h,1.),GOLD)*ember)
    tiles[11]=quarters([rolled(IRON,.66),rolled(GOLD,.60),rolled(STEEL,.66),rolled(('2a1d18','6b4a26','a97c38','d9b266','f6e2a8'),.52)])
    pad=np.clip(.62+.18*sin((np.mgrid[0:N,0:N][0]/N*2*7)*TAU)+.05*noise(N,30,41,2),0,1);tiles[12]=quarters([rolled(GOLD,.55),rgba(np.repeat((np.clip(.62+.2*sin(np.add(*np.mgrid[0:N,0:N])/N*2*TAU*9)+.04*noise(N,40,42,2),0,1)*255)[...,None],3,2)),
        rgba(pad[...,None]*np.array([70,58,60.])),rgba(np.ones((N,N,3))*np.array([12,10,13.]))])
    y,x=(np.mgrid[0:N,0:N]+.5)/N;c=np.clip(.84+.06*noise(N,5,51,3)+.05*noise(N,40,52,2),0,1)[...,None]*255;tiles[13]=rgba(np.repeat(c,3,2))
    return np.vstack([np.hstack(tiles[r*4:r*4+4]) for r in range(4)])

def motif(name):
    """The sixteen patterns as inlays of a plate. Each keeps the idea of the vanilla one: waves, eyes, ribs, towers, rays."""
    i=Ink(128);L=i.line;t=np.linspace(0,1,40)
    if name in ('coast','tide'):
        for y in ((.30,.52,.74) if name=='coast' else (.62,.78)):
            L(np.stack([t,y+.055*sin(t*TAU*(2 if name=='coast' else 3))],1),.020)
        if name=='tide':
            for x in (.22,.5,.78):i.curl(x,.38,.13,pi*.5,1.2,.020,1,1,False)
        else:
            for x in (.25,.75):i.dot(x,.14,.05)
    elif name=='sentry':
        for y in (.16,.84):L([(.08,y),(.92,y)],.022)
        for x in (.2,.4,.6,.8):L([(x,.28),(x,.72)],.020)
        L([(.5,.22),(.62,.5),(.5,.78),(.38,.5),(.5,.22)],.018)
    elif name=='dune':
        for k in range(4):s=.42-.10*k;L([(.5-s,.5),(.5-s*.45,.5-s),(.5+s*.45,.5-s),(.5+s,.5),(.5+s*.45,.5+s),(.5-s*.45,.5+s),(.5-s,.5)],.013)
    elif name=='wild':
        for x,y,a in ((.5,.9,-pi/2),(.5,.62,-pi/2-.7),(.5,.62,-pi/2+.7),(.5,.36,-pi/2-.8),(.5,.36,-pi/2+.8)):i.leaf(x,y,a,.34,.055)
        L([(.5,.95),(.5,.1)],.014)
    elif name=='ward':
        for s in (.42,.27):L([(.5-s,.5-s),(.5+s,.5-s),(.5+s,.5+s*.3),(.5,.5+s),(.5-s,.5+s*.3),(.5-s,.5-s)],.020)
        L([(.5,.30),(.5,.66)],.03)
    elif name=='eye':
        for y,s in ((.5,.40),):
            L(np.stack([.5-s+2*s*t,y-.22*sin(pi*t)],1),.020);L(np.stack([.5-s+2*s*t,y+.22*sin(pi*t)],1),.020)
        b=t*TAU;L(np.stack([.5+.12*cos(b),.5+.12*sin(b)],1),.018);i.dot(.5,.5,.055)
        for x in (.2,.5,.8):L([(x,.10),(x,.20)],.018);L([(x,.80),(x,.90)],.018)
    elif name=='vex':
        for f in (-1,1):
            for k in range(3):L([(.5+f*.05,.75-.12*k),(.5+f*.30,.45-.13*k),(.5+f*.42,.55-.16*k)],[.022,.018,.006])
        L([(.5,.9),(.5,.2)],.018)
    elif name=='snout':
        L([(.18,.25),(.82,.25),(.82,.75),(.18,.75),(.18,.25)],.022)
        for x in (.36,.64):i.dot(x,.5,.09)
        L([(.05,.10),(.95,.10)],.018);L([(.05,.90),(.95,.90)],.018)
    elif name=='rib':
        L([(.5,.08),(.5,.92)],.024)
        for y in (.20,.36,.52,.68):
            for f in (-1,1):L(np.stack([.5+f*.40*t,y+.12*t**2],1),.020*(1-.5*t))
    elif name=='spire':
        for x,h in ((.5,.08),(.32,.24),(.68,.24),(.15,.42),(.85,.42)):L([(x,.92),(x,h)],[.030,.005]);i.dot(x,h+.02,.020)
        L([(.05,.92),(.95,.92)],.022)
    elif name=='wayfinder':
        for k in range(8):a=k*TAU/8;L([(.5,.5),(.5+(.42 if k%2==0 else .25)*cos(a),.5+(.42 if k%2==0 else .25)*sin(a))],[.035,.004])
        b=t*TAU;L(np.stack([.5+.30*cos(b),.5+.30*sin(b)],1),.012)
    elif name=='shaper':
        for s in (.40,.24):L([(.5,.5-s),(.5+s,.5),(.5,.5+s),(.5-s,.5),(.5,.5-s)],.020)
        for x in (.12,.88):
            for y in (.12,.88):i.dot(x,y,.05)
    elif name=='silence':
        for k in range(3):b=t*pi*(1.5-.15*k)+pi*(.75+.07*k);r=.42-.13*k;L(np.stack([.5+r*cos(b),.5+r*sin(b)],1),.022)
        i.dot(.5,.5,.05)
    elif name=='raiser':
        for y in (.80,.60,.40):L([(.12,y),(.5,y-.24),(.88,y)],.022)
        i.dot(.5,.70,.045)
    else:
        for x in (.5,.24,.76):i.curl(x,.55 if x==.5 else .36,.15,pi/2,1.1,.020,1 if x>=.5 else -1,1,False)
        for y in (.12,.88):L([(.08,y),(.92,y)],.020)
    return i.h
def trim():
    out=[]
    for n in PATTERNS:
        h=motif(n);level=np.clip(.72+relief(h,1.1),0,1)[...,None]*255;a=np.clip((blur(h,1)-.10)/.18,0,1);out.append(rgba(np.repeat(level,3,2),a))
    return np.vstack([np.hstack(out[r*4:r*4+4]) for r in range(4)])
def pictures():return {'plate.png':plate(),'trim.png':trim()}
