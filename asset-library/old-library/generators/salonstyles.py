"""Hair of the 2.1 collection. Crowns, fringes, knots and lengths are those of the approved characters; this file only cuts, sets and colors them anew.

What makes those styles hold: every lock starts at a parting and lies over its neighbour, the fringe ends in points low on the brow, close hair on the skull
closes every gap, and lengths share one wave. Nothing here stands off the head or repeats one curl in a row."""
import numpy as np
from numpy import sin,cos,pi
from .core import TAU,Mesh,path,unit
from .penelope import lock
from .atelier import onhead,fringe,ringlet
from .empress import ease
from .accused import strand
from .tailor import lean,waved
from . import sapphire,coiffure,celestial
W,B='wine','berry'

def crown():
    """Smooth hair from the crown to the nape under loose lengths."""
    yield from lean(sapphire.crown())
def curtain(part=.30):
    """A long fringe that opens over the brow and joins the lengths at the temples."""
    tips=[(-3.96,-1.9,-.30,1.05),(-3.48,-2.75,-.52,1.08),(-2.92,-3.55,-.66,1.04),(-2.28,-4.2,-.72,1.0),(-1.62,-4.75,-.70,.96),(-.92,-5.15,-.52,.90),(-.22,-5.45,-.22,.74),(.80,-5.40,.26,.76),(1.46,-5.05,.56,.90),(2.10,-4.6,.70,.96),(2.72,-3.95,.72,1.0),(3.28,-3.2,.60,1.06),(3.92,-2.1,.32,1.05)]
    yield from fringe(part,tips,((-3.4,-4.4),(-2.3,-5.0),(-1.0,-5.6),(.4,-5.8),(1.5,-5.5),(2.6,-5.0),(3.5,-4.4)))
def sideswept(part=-1.45,low=0.):
    """The fringe falls from one side over the other. Its longest pieces end at the cheekbone."""
    tips=[(-3.95,-2.2+low,-.36,.98),(-3.35,-3.5,-.46,.94),(-2.62,-4.45,-.42,.90),(-1.90,-5.10,-.20,.80),(-.75,-5.35,.30,.92),(.05,-5.05,.52,1.0),(.88,-4.65,.66,1.04),(1.66,-4.15,.74,1.06),(2.40,-3.65,.76,1.08),(3.06,-3.05,.68,1.08),(3.58,-2.5+low,.52,1.06),(3.98,-1.8+low,.32,1.04)]
    yield from fringe(part,tips,((-3.4,-4.4),(-2.4,-5.2),(-1.2,-5.8),(.1,-5.7),(1.4,-5.3),(2.6,-4.9),(3.5,-4.4)))

def loose():
    """Long soft waves over the back, and two lengths at each side that come forward over the collarbone."""
    yield from lengths((10.6,8.6),.25,1.0,7.0,.0,2)
def forelocks(long=1.):
    for s in (-1,1):
        for q,w,m,k in (([[3.55,-7.1,-3.0],[4.12,-5.2,-3.05],[4.42,-3.1,-2.75],[4.40,-1.1,-3.0],[4.35,1.0,-3.45],[3.95,3.2,-3.7],[3.65,5.3+.7*s,-3.75]],.66,B,.4),([[3.85,-6.5,-2.1],[4.45,-4.5,-2.0],[4.78,-2.3,-1.7],[4.85,-.3,-2.2],[4.75,1.6,-2.9],[4.40,3.6-.5*s,-3.3]],.62,W,2.0),([[3.5,-6.8,-3.35],[4.0,-4.9,-3.5],[4.10,-3.0,-3.35],[3.92,-1.2,-3.5],[4.05,.5-.4*s,-3.7]],.24,B,3.1)):
            q=np.array(q);q[:,1]=np.where(q[:,1]>-1,-1+(q[:,1]+1)*long,q[:,1]);yield from waved(q*[s,1,1],w,m,.36,2.0,k+s,40,.44,8,(0,0,1))

def cut(q,end,width,mat,turn=0.,n=26,axis=(0,0,1),twist=.4,flat=.42):
    """A long lock, cut at a height. The tip closes to a point and turns outwards or under."""
    p=path(np.asarray(q,float),90);k=max(8,int(np.argmax(p[:,1]>end)) if (p[:,1]>end).any() else 90);p=p[:k];c=19 if end>4 else 13;p=p[np.linspace(0,k-1,c).astype(int)];t=np.linspace(0,1,c)[:,None]
    o=unit(p[-1]*[1,0,1]-[0,0,.25]);tip=ease((t-.58)/.42);p=p+o*turn*tip**1.3;p[:,1]-=(max(0.,turn)*.75*tip**2.5)[:,0]
    return mat,lock(p,np.interp(t[:,0],np.linspace(0,1,13),[.24,.66,.98,1.06,1.10,1.12,1.12,1.12,1.10,1.06,.96,.74,.06])*width,n if end<4 else n+16,axis,flat,twist,8)
def lengths(ends,turn=0.,bend=.8,wave=6.0,full=0.,seed=1):
    """The approved long waves of the Accused Duchess, cut short: deep layer, broad layer, narrow locks on top. ends: lowest point behind and at the sides."""
    rng=np.random.default_rng(seed)
    for layer,D,off,w in ((0,[(i-3)/3.1 for i in range(7)],-.45,1.55),(1,(-1.03,-.76,-.50,-.24,.03,.30,.54,.79,1.03),.10,1.16),(2,(-.90,-.62,-.35,-.09,.17,.43,.68,.92),.50,.68)):
        for i,d in enumerate(D):
            q,_=strand(d,off+.16*(i%2)*(layer>0),12.,.9*d+.55*sin(i*1.9)*(layer>0)+.4*layer,1.,bend,wave);swell=1+full*np.exp(-((q[:,1]+2.6)/2.6)**2);q[2:]=q[2:]*np.stack([swell,1+0*swell,swell],1)[2:]
            q[:,0]*=1-.24*ease((q[:,1]+1)/6)
            end=ends[0]+(ends[1]-ends[0])*abs(d)**2+rng.uniform(-.40,.40)-.45*(layer==0)-.20*layer*(layer==2);yield cut(q,end,w,W if layer==0 or layer==2 and i%4==1 else B,turn*(.8+.4*rng.random()),26,(1,0,-.6*d),.5*sin(i*2.1+layer))
def corners(end,turn=0.,full=0.):
    """Locks that leave the parting, roll over the temple and fall before and over the ear."""
    for s in (-1,1):
        for j in range(4):
            q=np.array([[.30+.25*j,-9.0,-2.1+.70*j],[1.95+.2*j,-8.80,-3.05+.95*j],[3.25+.15*j,-7.60,-3.45+1.05*j],[4.05+.08*j,-5.9,-3.20+1.12*j],[4.42+.05*j,-4.2,-2.95+1.12*j],[4.62+.06*j+full,-2.6,-2.85+1.10*j],[4.50+.06*j+full,-1.0,-2.95+1.12*j],[4.42+.08*j,.6,-3.05+1.12*j],[4.55,2.2,-3.1+1.1*j]])
            q[4:,0]+=.20*sin(1.9*np.arange(5)+j);yield cut(q*[s,1,1],end+.28*sin(2.1*j+s)+.10*j,(.80,.86,.88,.90)[j],B if j%2 else W if j==2 else B,turn,28,(0,0,1),.3*s)
def shortened(parts,top=-3.2,k=.5):
    """The sweeps of a crown end at the shoulder. Under a bob they end earlier."""
    for m,p in parts:
        v=p.vertices.copy()
        if m!='skin' and v[:,1].max()>.1:v[:,1]=np.where(v[:,1]>top,top+(v[:,1]-top)*k,v[:,1])
        yield m,Mesh(v,p.faces)
def bobcrown():yield from shortened(crown(),-3.2,.40)

def bob():
    """To the shoulder, full and softly waved, turned under."""
    yield from lengths((2.0,1.1),-.75,1.35,4.9,.20,3)
def bobsides():yield from corners(.9,-.45,.42)
def shortbob():
    """To the jaw, with ends that flick outwards."""
    yield from lengths((.35,-.15),.95,.30,7.4,.07,5)
def shortsides():yield from corners(-.75,.62,.10)

def setcurls():
    """Brushed curls of the fifties: they start at different heights and lie into each other."""
    rng=np.random.default_rng(11)
    for i in range(13):
        d=180+(i-6)*18.5+rng.uniform(-4,4);b=np.radians(d);o=np.array([sin(b),0,-cos(b)]);R=np.interp(d if d<180 else 360-d,[60,90,130,180],[4.60,4.70,5.10,4.72]);y0=-4.4+rng.uniform(-.9,.5);y1=-.75+rng.uniform(-.55,.45)-.35*(abs(d-180)>80);r=rng.uniform(.82,1.0)
        q=[o*(R-.55)+[0,y0-1.0,.25],o*(R+.10)+[0,y0+.4,.25],o*(R+.34)+[0,(y0+y1)/2+.5,.25],o*(R+.24)+[0,y1-.4,.25],o*(R-.15)+[0,y1+.15,.25]];yield from ringlet(q,[.30,r,r*1.08,r*.92,.16],2.5*(-1 if i%2 else 1),(B,W)[i%2],24,12,1,.36,i)
def setsides():
    for s in (-1,1):
        yield from ringlet(np.array([[3.60,-6.3,-2.75],[4.28,-5.0,-2.95],[4.62,-3.5,-2.75],[4.58,-2.0,-2.85],[4.25,-1.0,-3.0]])*[s,1,1],[.22,.62,.84,.78,.14],2.5*s,B,26,12,1,.36,s)
        yield from ringlet(np.array([[3.90,-5.9,-1.5],[4.60,-4.5,-1.55],[4.98,-3.0,-1.35],[4.90,-1.5,-1.45],[4.55,-.6,-1.6]])*[s,1,1],[.22,.66,.90,.80,.14],2.4*s,W,26,12,1,.36,1+s)
def setscalp():
    """The approved upswept back of the head, with every other ring of its many hidden locks."""
    yield from lean(sapphire.scalp())
def setcoils():
    """The approved rolled curls over the back of the head."""
    yield from sapphire.coils()

def rolltwist():
    """The court updo, lighter: two whole styles share one outfit."""
    yield from lean(celestial.scalp())
def rollsweep():yield from lean(celestial.bangs())

def blonde():
    """Drawn back from the brow, for golden lengths."""
    yield from coiffure.crown()
parts=dict(crown=crown,curtain=curtain,sideswept=sideswept,loose=loose,forelocks=forelocks,bobcrown=bobcrown,bob=bob,bobsides=bobsides,shortbob=shortbob,shortsides=shortsides,setcurls=setcurls,setsides=setsides,rolltwist=rolltwist,rollsweep=rollsweep,setcoils=setcoils,setscalp=setscalp,blonde=blonde)
