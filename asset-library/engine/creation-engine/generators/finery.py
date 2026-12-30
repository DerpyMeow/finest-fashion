"""The finishing room of the 3.1 collection, added with 3.4: cut stones in settings, pearls with lustre, petals with rolled rims, leaves with a midrib,
raised embroidery that runs along a sheet, twisted cord, picots and stitches. season.py takes its ornaments from here, so all seventeen outfits share them."""
import numpy as np
from numpy import sin,cos,pi
from .modern import *
from .atelier import twosided,frame
from .tailor import orbat
from .finish import onbody

__all__='onway lustre facets PEARLS GEMS shared merged stone jewel pear chandelier pearlstring rings leaf flower rose pad cable even picots stitches gimp Patch rinceau onb spray flossing laced buttoned cluster'.split()

# ---------------------------------------------------------------- light on small things
# One straight way through the picture of a gem on which it grows evenly from its deepest tone to its highlight, see at_gem in atelier.py.
DEEP,HIGH=np.array([.326,.9347]),np.array([.304,.739])
LIGHT=unit(np.array([.38,-.72,-.58]))
def onway(v):return DEEP+(HIGH-DEEP)*np.clip(v,0,1)[...,None]
def lustre(m):
    """A pearl: round normals, a soft body and one small highlight."""
    v=m.vertices.copy();_,i=np.unique(np.round(v[:,:3],3),axis=0,return_inverse=True);i=i.ravel();n=np.zeros((i.max()+1,3));np.add.at(n,i,v[:,5:]);n=unit(n)[i];l=np.clip(n@LIGHT,0,1);v[:,5:]=n;v[:,3:5]=onway(.34+.26*l+.55*l**7+.10*np.clip(-(n@LIGHT),0,1));return Mesh(v,m.faces)
def facets(m):
    """A cut stone: every face is flat and has a tone of its own."""
    v=m.vertices[m.faces].copy();n=np.cross(v[:,2,:3]-v[:,0,:3],v[:,3,:3]-v[:,1,:3]);k=np.linalg.norm(n,axis=1)>1e-9;v=v[k];n=unit(n[k]);n=n*np.where((n*v[:,:,5:].sum(1)).sum(1)<0,-1,1)[:,None]
    t=.36+.30*np.clip(n@LIGHT,-.5,1)+.30*cos(9*n[:,0]+3)*cos(11*n[:,1]+5*n[:,2]);v[:,:,3:5]=onway(np.clip(t,.03,1))[:,None]+[[0,0],[0,.004],[.001,.004],[.001,0]];v[:,:,5:]=n[:,None];return Mesh(v.reshape(-1,8),np.arange(len(v)*4).reshape(-1,4))
PEARLS=('pearl',)
GEMS=('ruby','sapphire','crystal','jet','emerald','gem','garnet','stone','amethyst','topaz','rosegem','ice')
def shared(parts,table,plain=()):
    """tailor.shared, but pearls and stones get their light first. plain: names that keep the picture as it is."""
    from .tailor import shared as old
    def lit_(f):
        def run(**k):
            for mat,m in f(**k):yield mat,(m if mat in plain else lustre(m) if mat in PEARLS else facets(m) if mat in GEMS else m)
        return run
    return old({k:lit_(f) for k,f in parts.items()},table)
def _many(ms):
    v=[];f=[];k=0
    for m in ms:v.append(m.vertices);f.append(m.faces+k);k+=len(m.vertices)
    return Mesh(np.concatenate(v),np.concatenate(f))
def merged(parts):
    d={}
    for n,m in parts:
        v=m.vertices[m.faces];c=np.cross(v[:,2,:3]-v[:,0,:3],v[:,3,:3]-v[:,1,:3]);m=m if (c*v[...,5:].sum(1)).sum()>=0 else Mesh(m.vertices,m.faces[:,::-1]);d.setdefault(n,[]).append(m)
    for n,ms in d.items():yield n,ms[0] if len(ms)==1 else _many(ms)

# ---------------------------------------------------------------- jewels
def _flat(q):
    q=np.asarray(q,float);n=unit(np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]));return np.concatenate([q,0*q[...,:2],np.broadcast_to(n[:,None],q.shape)],-1).reshape(-1,8)
def stone(c,out,r,mat,shape=(1,1),n=8,high=.62):
    """Table, crown and girdle of a cut stone."""
    e,d,o=frame(out);c=np.asarray(c,float);a=TAU*np.arange(n)/n+pi/n
    def ring(k,h,turn=0):return c+(e*(cos(a+turn)*r*k*shape[0])[:,None]+d*(sin(a+turn)*r*k*shape[1])[:,None])+o*h*r
    T,M,B=ring(.56,high),ring(.86,high*.62,pi/n),ring(1.,0.);q=[]
    top=c+o*high*r
    for i in range(0,n,2):q.append([top,T[i],T[(i+1)%n],T[(i+2)%n]])
    for i in range(n):j=(i+1)%n;q.append([T[i],M[i],T[j],T[j]]);q.append([T[i],M[i-1],B[i],M[i]]);q.append([M[i],B[i],B[j],B[j]])
    v=_flat(q);m=Mesh(v,np.arange(len(v)).reshape(-1,4));w=v[:,:3]-c;s=(w*v[:,5:]).sum(1).reshape(-1,4).sum(1)<0
    v[:,5:]=v[:,5:]*np.where(np.repeat(s,4),-1,1)[:,None];m.faces[s]=m.faces[s][:,::-1];return mat,m
def jewel(c,out,r,rim,stone_,shape=(1,1),halo=None):
    """A stone or pearl in its setting: a collar of metal, and from a certain size on claws. halo: material of a ring of tiny stones around it."""
    e,d,o=frame(out);c=np.asarray(c,float);big=r>=.17;n=16 if big else 10;a=np.linspace(0,TAU,n+1);at=lambda k,h,t=a:c+e*(cos(t)*r*k*shape[0])[:,None]+d*(sin(t)*r*k*shape[1])[:,None]+o*h*r
    out_=[(rim,uv(tube(at(1.10,.10),r*.17+.008,5 if big else 4,closed=True),None,(.5,.98)))]
    if stone_ in PEARLS:out_.append((stone_,orbat(c+o*r*.30,(e,d,o),(r*shape[0]*.98,r*shape[1]*.98,r*.72),9 if big else 7,5 if big else 4)))
    else:out_.append(stone(c+o*r*.16,out,r*1.04,stone_,shape,8 if big else 6))
    if big:
        for t in pi/4+pi/2*np.arange(4):
            p=at(1.12,.0,np.array([t]))[0];q=at(.80,.62,np.array([t]))[0];out_.append((rim,uv(tube(np.stack([p,(p+q)/2+o*r*.20,q]),np.array([.13,.12,.09])*r,4),None,(.6,.98))))
    if halo:
        k=max(10,int(TAU*1.42*r*(shape[0]+shape[1])/2/.115))
        for t in TAU*np.arange(k)/k:out_.append((halo,orb(at(1.42,.12,np.array([t]))[0],[.05]*3,5,3)))
    return list(merged(out_))
def pear(c,axis,l,r,mat,cap=None,n=7):
    """A cut drop that hangs from c. cap: metal of its fitting."""
    o=unit(np.asarray(axis,float));e,d,_=frame(o,(.45,-.6,.66));c=np.asarray(c,float);out=[];a=np.linspace(0,TAU,n+1)[None];t=np.array([.02,.30,.58,.80,.95,1.])[:,None];w=r*np.array([.10,.46,.90,1.,.62,.04])[:,None];p=c+o*(l*t)[...,None]+e*(w*cos(a))[...,None]+d*(w*sin(a))[...,None];out.append((mat,grid(p,True)))
    if cap:out.append((cap,uv(tube(c+o*np.array([0,.10,.24])[:,None]*l,np.array([.30,.42,.34])*r,5),None,(.5,.98))))
    return list(merged(out))
def chandelier(s,plan,metal='silver',stone_='crystal',x=4.10,z=-1.95,top=-1.75,r=.13,bead=None):
    """Earring of several tiers. plan: (drop below the ear, half width, stones)."""
    out=[];side=np.array([s,0,0.]);out+=jewel([s*x,top,z],side,r,metal,stone_);last=top;bead=bead or metal
    for d,w,k in plan:
        y=top+d;L=[]
        for i in range(k):
            u=(i/(k-1)-.5)*2 if k>1 else 0;c=np.array([s*(x+.05),y-.10*(1-u*u),z+w*u]);L.append(c);out+=jewel(c,side,r*(.75 if k>1 else 1.1),metal,stone_)
            out.append((metal,tube([[s*(x+.02),last+.05,z],c-[0,r*.8,0]],.020,4)));out.append((bead,orb(c+[0,r*1.35,0],[.045]*3,5,3)))
        if k>1:q=path(np.array([L[0]-[0,.06,0],[s*(x+.03),y-.20,z],L[-1]-[0,.06,0]]),11);out.append((metal,tube(q,.026,4)))
        for i in((0,k-1) if k>1 else ()):out+=pear(L[i]+[0,r*1.3,0],[0,1.,0],.26,.055,stone_,metal,5)
        last=y
    out+=pear([s*(x+.05),last+r*1.2,z],[0,1.,0],.46,.135,stone_,metal);yield from merged(out)
def pearlstring(q,r=.10,mat='pearl',gap=2.05,closed=False):
    q=path(np.asarray(q,float),161) if len(q)<60 else np.asarray(q,float);L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];n=max(2,int(L[-1]/(gap*r)));s=np.linspace(0,L[-1],n,endpoint=not closed);yield mat,_many([orb([np.interp(t,L,q[:,i]) for i in range(3)],[r]*3,7,4) for t in s])
def rings(c,o,r,wire,mat,n=9):
    """An eyelet."""
    e,d,o=frame(o);a=np.linspace(0,TAU,n);return mat,uv(tube(np.asarray(c,float)+e*(r*cos(a))[:,None]+d*(r*sin(a))[:,None],wire,4,closed=True),None,(.5,.98))

# ---------------------------------------------------------------- flowers
def leaf(c,d,out,size,mat,wide=.30):
    """Folded along its midrib, with a pointed tip that turns away. Larger ones have a wavy edge."""
    d=unit(np.asarray(d,float));f=np.asarray(out,float);f=unit(f-d*(f@d));e=np.cross(f,d);big=size>=.62;s=np.linspace(-1,1,5 if big else 3)[None];t=np.linspace(0,1,7 if big else 5)[:,None];z=(c[0]*7.3+c[1]*3.1+c[2]*5.7)%1
    w=np.clip(sin(pi*(.05+.93*t**.88)),0,1)**.9*(1+(.10*cos(TAU*3*t) if big else 0));sag=.16*sin(pi*t*.95)-.16*t**3*(1+z);bend=(z-.5)*.34*t*t
    p=np.asarray(c,float)+d*(size*t*(1+0*s))[...,None]+e*(size*(wide*s*w+bend))[...,None]+f*(size*(sag+.13*abs(s)*w+(.03*sin(9*t+5*z)*abs(s) if big else 0)))[...,None]
    return mat,uv(grid(p),(.53,.97))
def flower(c,out,size,rings_,mat,core='metal',turn=0,seed=0,seeds=4,rows=4,cols=None):
    """Cupped petals with a rolled rim and a small cleft, each a little different. Larger flowers have stamens round the eye."""
    fine=size>=.80;cols=5 if fine else 3 if size<.42 else 4;rows=6 if fine else 4;c=np.asarray(c,float);f=unit(np.asarray(out,float));u=unit(np.cross(f,[.3,1,.2]));w=np.cross(f,u);rng=np.random.default_rng(abs(seed)+971*(seed<0));o_=[]
    for k,(count,reach,open_,width,curl) in enumerate(rings_):
        for i in range(count):
            b=turn+TAU*(i+.5*(k%2))/count+rng.uniform(-.10,.10);R=size*reach*rng.uniform(.88,1.08);d=u*cos(b)+w*sin(b);e=np.cross(f,d);s=np.linspace(-1,1,cols)[None];t=np.linspace(0,1,rows)[:,None]**.85
            wide=R*width*np.clip(sin(pi*(.10+.78*t)),0,1)**.60*(1.05-.06*t);lean=rng.uniform(-.12,.12);roll=ease((t-.70)/.30);cleft=.07*bell(s,.35)*t**4;wave=.05*sin(2.6*s*pi+rng.uniform(0,6))*t**3
            p=c+d*(R*(.06+.94*t*open_+.18*sin(pi*t)*(1-open_)+.05*roll)*(1-.12*s*s*t-cleft))[...,None]+e*(wide*s+R*lean*t*t)[...,None]+f*(R*((1-open_)*.95*t+.26*sin(pi*t)-(curl+.10)*t**3-.07*roll+.24*s*s*t*(1-.7*roll)+wave)+.05*size*k)[...,None]
            o_.append((mat,uv(grid(p),(.03,.47),(.04+.10*k/len(rings_),.98))))
    for i in range(seeds):b=2.4*i;r=size*.12*np.sqrt(i/max(1,seeds-1));o_.append((core,orb(c+u*r*cos(b)+w*r*sin(b)+f*size*(.24-.3*r/size),np.ones(3)*size*(.085 if seeds>1 else .15),5,3)))
    if fine and seeds>1:
        for i in range(7):b=TAU*i/7+.4+turn;d=u*cos(b)+w*sin(b);q=c+d*size*.20+f*size*(.40+.06*(i%2));o_.append((core,orb(q,np.ones(3)*size*.040,4,3)));o_.append((core,tube(np.stack([c+d*size*.06+f*size*.14,q]),size*.012,3)))
    yield from merged(o_)
def rose(c,out,size,mat,seed=0,back=None,whorls=((3,.36,.10),(4,.60,.34),(5,.86,.62),(6,1.10,.88)),level=0.):
    """A full rose of cloth: a rolled heart and whorls of broad petals whose lips turn outwards."""
    e,d,o=frame(out,(.1,-1,.05));rng=np.random.default_rng(abs(seed)+977*(seed<0));c=np.asarray(c,float);out_=[]
    t=np.linspace(0,1,21)[None];k=np.linspace(0,1,4)[:,None];a=TAU*1.9*t+rng.uniform(0,6);r=size*(.05+.17*t+.05*k);h=size*(.30+.38*k-.12*t);p=c+e*(r*cos(a))[...,None]+d*(r*sin(a))[...,None]+o*h[...,None];out_+=list(twosided(p,mat,np.clip(.26+.42*k-.05*t+level,.04,.96),.02,back))
    for j,(n,reach,open_) in enumerate(whorls):
        z=rng.uniform(0,TAU)
        for i in range(n):
            b=z+TAU*i/n+rng.uniform(-.13,.13);R=size*reach*rng.uniform(.92,1.09);H=pi/n*rng.uniform(1.18,1.42);s=np.linspace(-1,1,7)[None];k=np.linspace(0,1,6)[:,None]
            edge=1-.20*s**4+.05*bell(s,.2)*rng.uniform(-1,1);lip=ease((k-.72)/.28);rr=R*(.24+(.32+.44*open_)*k**(.75+.25*open_)*edge+.15*lip*open_*(1-.4*s*s));hh=size*(.42*(1-open_)+.02+(.52-.42*open_)*k*edge*(1-.12*s*s)-.11*lip*(1-.5*s*s)+.03*sin(4*s+z+i)*k*k);q=b+H*s*(1-.10*k*k)
            p=c+e*(rr*cos(q))[...,None]+d*(rr*sin(q))[...,None]+o*hh[...,None];v=np.clip(.16+.46*k+.20*lip-.10*s*s*(1-lip)+rng.uniform(-.05,.05)+.10*cos(b-4.2)+level,.04,.97);out_+=list(twosided(p,mat,np.broadcast_to(v,p.shape[:2]),.025,back))
    yield from merged(out_)
def pad(c,d,out,size,mat,wide=.34,high=.13,v=(.35,.9)):
    """One leaf in padded satin stitch, raised from the cloth."""
    d=unit(np.asarray(d,float));f=np.asarray(out,float);f=unit(f-d*(f@d));e=np.cross(f,d);s=np.linspace(-1,1,4)[None];t=np.linspace(0,1,6)[:,None];w=np.clip(sin(pi*(.03+.95*t**.8)),0,1);p=np.asarray(c,float)+d*(size*t)[...,None]+e*(size*(wide*s*w+.10*t*t))[...,None]+f*(size*high*w*(1-s*s*.95))[...,None];return mat,uv(grid(p),(.1,.4),v)

# ---------------------------------------------------------------- edges
def cable(q,mat,r=.06,pitch=.62,sides=4,closed=False,mats=None):
    """Two strands laid round each other."""
    q=np.asarray(q,float);L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];turns=max(1,round(L[-1]/pitch));n=turns*6+1;s=np.linspace(0,L[-1],n);p=np.stack([np.interp(s,L,q[:,i]) for i in range(3)],-1);d=unit(np.gradient(p,axis=0));u=np.cross(d,[.31,.42,.85]);u=unit(u);w=np.cross(d,u);a=TAU*turns*s/L[-1]
    yield from merged([((mats or (mat,mat))[k],uv(tube(p+(u*cos(a+pi*k)[:,None]+w*sin(a+pi*k)[:,None])*r*.62,r*.72,sides,closed=closed),None,(.42,.96))) for k in(0,1)])
def even(q,step,a=0.,b=1.,n=None):
    """Places at a set distance on a line, with their number of px from its start."""
    q=np.asarray(q,float);L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];n=n or max(2,int(round(L[-1]*(b-a)/step))+1);s=np.linspace(a,b,n)*L[-1];return s,lambda x:np.stack([np.interp(s,L,np.asarray(x,float)[:,i]) for i in range(np.shape(x)[1])],-1)
def picots(q,out,mat,size=.20,step=.30,r=.022,bead=None):
    """A row of small thread loops along an edge. out: the way they stand off."""
    q=np.asarray(q,float);out=np.broadcast_to(np.asarray(out,float),q.shape);s,at=even(q,step);c=at(q);o=unit(at(out));d=unit(np.gradient(c,axis=0));a=np.linspace(-.85,pi+.85,6);ms=[]
    for i in range(len(c)):
        k=.88+.24*(i%2);ms.append((mat,tube(c[i]+d[i]*(size*.42*k*cos(a))[:,None]+o[i]*(size*k*(.52+.50*sin(a)))[:,None],r,3)))
        if bead and i%2==0:ms.append((bead,orb(c[i]+o[i]*size*1.12*k,[r*1.9]*3,5,3)))
    yield from merged(ms)
def stitches(q,n,mat,long=.15,gap=.11,wide=.042,lift=.012,v=.6):
    """Hand stitches in one row on the cloth."""
    q=np.asarray(q,float);n=np.broadcast_to(np.asarray(n,float),q.shape);s,at=even(q,long+gap);c=at(q);m=unit(at(n));d=unit(np.gradient(c,axis=0));e=np.cross(m,d);k=c+m*lift;h=long/2;P=np.stack([k-d*h-e*wide/2,k-d*h+e*wide/2,k+d*h+e*wide/2,k+d*h-e*wide/2],1);V=np.concatenate([P,np.broadcast_to(np.array([[.3,v],[.3,v+.05],[.6,v+.05],[.6,v]]),(len(P),4,2)),np.repeat(m[:,None],4,1)],-1);f=np.arange(len(P)*4).reshape(-1,4);w=np.cross(P[:,1]-P[:,0],P[:,3]-P[:,0]);f=f if (w*m).sum()>0 else f[:,::-1];yield mat,Mesh(V.reshape(-1,8),f)
def gimp(q,n,mat,w=.16,wave=.62,r=.032,bead=None,sides=3):
    """A flat braid: two cords that cross each other, with a bead in every eye."""
    q=np.asarray(q,float);n=np.broadcast_to(np.asarray(n,float),q.shape);L=np.linalg.norm(np.diff(q,axis=0),axis=1).sum();k=max(2,int(round(L/wave)));s,at=even(q,0,n=k*6+1);c=at(q);m=unit(at(n));d=unit(np.gradient(c,axis=0));e=np.cross(m,d);a=np.linspace(0,pi*k*1.,len(c));o=[]
    for z in(1,-1):o.append((mat,uv(tube(c+e*(z*w*sin(a))[:,None]+m*(.03+z*.022*cos(a))[:,None],r,sides),None,(.45,.95))))
    if bead:o+=[(bead,orb(c[i]+m[i]*.05,[w*.38]*3,5,3)) for i in range(3,len(c),6)]
    yield from merged(o)

# ---------------------------------------------------------------- raised embroidery
class Patch:
    """A piece of a sheet as a flat field: at(s,v,off) with s px along it and v px across it from the middle. p, n: rows of points and their directions."""
    def __init__(self,p,n):
        self.p=np.asarray(p,float);self.n=unit(np.broadcast_to(np.asarray(n,float),self.p.shape));a=np.linalg.norm(np.diff(self.p,axis=1),axis=2).mean(0);self.s=np.r_[0,a.cumsum()];b=np.linalg.norm(np.diff(self.p,axis=0),axis=2).mean(1);v=np.r_[0,b.cumsum()];self.v=v-v[-1]/2;self.long=self.s[-1];self.wide=v[-1]
        self.hand=1 if (np.cross(self.p[0,1]-self.p[0,0],self.p[1,0]-self.p[0,0])*self.n[0,0]).sum()>0 else -1
    def _pick(self,g,s,v):
        s=np.clip(s,0,self.long);v=np.clip(v,self.v[0],self.v[-1]);j=np.clip(np.searchsorted(self.s,s)-1,0,len(self.s)-2);i=np.clip(np.searchsorted(self.v,v)-1,0,len(self.v)-2);x=((s-self.s[j])/(self.s[j+1]-self.s[j]))[...,None];y=((v-self.v[i])/(self.v[i+1]-self.v[i]))[...,None];return (g[i,j]*(1-x)+g[i,j+1]*x)*(1-y)+(g[i+1,j]*(1-x)+g[i+1,j+1]*x)*y
    def at(self,s,v,off=.05):s,v=np.broadcast_arrays(np.asarray(s,float),np.asarray(v,float));return self._pick(self.p,s,v)+unit(self._pick(self.n,s,v))*off
    def axes(self,s,v):
        """Along, across and away from the cloth."""
        o=unit(self._pick(self.n,np.array(float(s)),np.array(float(v))));e=self.at(s+.12,v,0)-self.at(max(0,s-.12),v,0);e=unit(e-o*(e@o));w=self.at(s,v+.1,0)-self.at(s,v-.1,0);w=unit(w-o*(w@o)-e*(w@e));return e,w,o
    def scroll(self,s,v,angle,length,turnby,r,mat,n=15,sides=3,off=.05,start=.45):
        """A scroll that follows the cloth. Returns its mesh and the place of its eye."""
        t=np.linspace(0,1,n);b=angle+turnby*t**1.6;st=length/(n-1)*(1.25-.80*t);x=s+np.r_[0,(st*cos(b))[:-1].cumsum()];y=v+np.r_[0,(st*sin(b))[:-1].cumsum()];q=self.at(x,y,off);return (mat,uv(tube(q,np.interp(t,[0,.25,.75,1],[r*start,r,r*.75,r*.9]),sides),None,(.45,.95))),(x[-1],y[-1])
def rinceau(P,stem,leaf_=None,eyes=(),wave=4.2,r=.050,amp=.30,seed=0,off=.045,tendrils=True,ends=(0,0),petal=None,core='gold',size=1.,leaves=2):
    """The running vine of old borders: a wavy stem, a scroll in every hollow, padded leaves at the branches. eyes: materials set in the scrolls in turn;
    a name in GEMS or PEARLS becomes a small set stone, any other a flower."""
    g=np.random.default_rng(seed);W=P.wide;L=P.long-ends[0]-ends[1];n=max(1,int(round(2*L/wave)));h=L/n;A=W*amp;o=[];s=np.linspace(0,L,n*7+1);v=A*sin(pi*s/h);o.append((stem,uv(tube(P.at(ends[0]+s,v,off),r,4),None,(.42,.95))))
    for i in range(n):
        z=1 if i%2==0 else -1;x=ends[0]+(i+.12)*h;y=z*A*sin(pi*.12);k=size*min(h,W)*g.uniform(.92,1.08);m,(a,b)=P.scroll(x,y,-z*.15+z*.55,k*1.55,-z*4.3,r*.88,stem,off=off+.01);o.append(m)
        e,w,f=P.axes(a,b);c=P.at(a,b,off+.03)
        if eyes:
            t=eyes[i%len(eyes)]
            if t in GEMS or t in PEARLS:o+=jewel(c,f,.085*k**.5*1.15,core,t)
            elif t:o+=list(flower(c,f,.20*k,((5,1.,.95,.50,.05),(5,.60,.75,.46,.0)),petal or t,core,g.uniform(0,6),i,2))
        else:o.append((stem,orb(c-f*.02,[r*1.7]*3,5,3)))
        if leaf_:
            for j in range(leaves):
                x1=x+h*(.02+.42*j);y1=z*A*sin(pi*(.14+.42*j));q=P.at(x1,y1,off);e,w,f=P.axes(x1,y1);b=(1.05+.35*j)*z;o.append(pad(q,e*cos(b)+w*sin(b),f,k*(.40-.06*j)*g.uniform(.9,1.1),leaf_))
            x1=x+h*.55;y1=z*A*sin(pi*.67);q=P.at(x1,y1,off);e,w,f=P.axes(x1,y1);b=-1.15*z;o.append(pad(q,e*cos(b)+w*sin(b),f,k*.27,leaf_))
        if tendrils:m,_=P.scroll(x+h*.62,z*A*sin(pi*.74),z*.95,k*.62,z*3.2,r*.55,stem,10,3,off);o.append(m)
    yield from merged(o)
def onb(deg,y,off=.17):
    """A place on the torso, as Cover.on gives it for a skirt: point, along, down, away."""
    t=deg/360;f=lambda a,b,c:onbody(np.array(float(a)),np.array(float(b)),np.array(float(c)));c=f(t,y,off);o=unit(f(t,y,off+.5)-c);e=f(t+.006,y,off)-c;e=unit(e-o*(e@o));d=np.cross(e,o);d=d if d[1]>0 else -d;return c,e,d,o
def spray(on,d0,y0,angle,length,bend,stem,leaf_,bloom=None,core='gold',size=.5,seed=0,r=.034,n=6,off=.07,rings_=((6,1.,.95,.46,.05),(5,.60,.76,.44,.0)),tip=True,scale=None):
    """One embroidered branch: it grows from a place on the cloth, bends, and carries leaves in pairs, buds and a flower at its end. on(degrees, y, off) gives the cloth."""
    g=np.random.default_rng(abs(seed)+971*(seed<0));c=on(d0,y0,off)[0];R=scale or max(2.2,float(np.hypot(c[0],c[2])));t=np.linspace(0,1,n*3+1);b=angle+bend*t+.30*sin(TAU*t*1.1+g.uniform(-.6,.6))*(1 if seed%2 else -1);x=np.r_[0,(cos(b)*length/(n*3))[:-1].cumsum()];y=np.r_[0,(sin(b)*length/(n*3))[:-1].cumsum()];pts=[on(d0+np.degrees(u/R),y0+w,off) for u,w in zip(x,y)];o=[(stem,uv(tube(np.stack([q[0] for q in pts]),np.linspace(r,r*.6,len(pts)),4),None,(.42,.95)))]
    for i in range(1,n+(0 if bloom and tip else 1)):
        q,e,d,f=pts[i*3];a=b[i*3]
        for s in(-1,1):
            if g.random()<.86:w=a+s*g.uniform(.65,1.05);o.append(leaf(q,e*cos(w)+d*sin(w),f,size*g.uniform(.62,1.)*(1-.35*i/n),leaf_,.34))
        if bloom and i%2==0:w=a+(1 if i%4 else -1)*1.4;p=q+(e*cos(w)+d*sin(w))*size*.75+f*.03;o.append((stem,tube(np.stack([q,p]),r*.6,3)));o+=list(flower(p,f,size*.42,((5,1.,.80,.50,.02),(3,.55,.45,.5,.0)),bloom,core,i,seed+i,1))
    if bloom and tip:q,e,d,f=pts[-1];o+=list(flower(q+f*.04,f,size*1.05,rings_,bloom,core,g.uniform(0,6),seed,3))
    yield from merged(o)
def flossing(on,places_,mat,size=.34,r=.022):
    """Small fans of silk worked over the ends of the bones. places_: (degrees, y, up or down)."""
    o=[]
    for d0,y0,z in places_:
        c,e,d,f=on(d0,y0,.19)
        for a in(-.62,-.31,0,.31,.62):o.append((mat,tube(np.stack([c,c+(e*sin(a)+d*z*cos(a))*size*.55+f*.03,c+(e*sin(a*1.25)+d*z*cos(a*1.25))*size]),r,3)))
        o.append((mat,orb(c,[r*2]*3,5,3)))
    yield from merged(o)
def laced(neck,cord,y1=9.3,eyelet='metal',n=9,half=.030,bow_=True,placket=None):
    """Lacing down the back: cords that cross over and under, eyelets with rims, and a small bow with two ends at the waist."""
    on=lambda t,y,o:onbody(np.asarray(t,float),np.asarray(y,float),np.asarray(o,float));h=np.linspace(float(neck(.5))+.25,y1,n);o=[]
    for i,(a,b) in enumerate(zip(h,h[1:])):
        for s in(-1,1):t=np.linspace(-1,1,9);over=s*(1 if i%2 else -1);q=on(.5+s*half*t,a+(b-a)*(t+1)/2,.19+.045*over*bell(t,.35)+.035*(1-t*t));o.append((cord,uv(tube(q,.038,4),None,(.45,.95))))
    for a in h:
        for s in(-1,1):c=on(.5+s*half,a,.165);o.append(rings(c,unit(on(.5+s*half,a,.6)-c),.078,.026,eyelet,8))
    for s in(-1,1):
        if placket:o.append((placket,uv(tube(on(.5+s*(half+.013)+0*h,h,.16),.035,4),None,(.5,.9))))
    if bow_:
        c=on(.5,h[-1]+.02,.27);
        for s in(-1,1):
            a=np.linspace(0,1,13);q=c+np.stack([s*1.05*sin(pi*a)**.9*(1-.25*a),-.34*sin(TAU*a)+.10*a,.20*sin(pi*a)],-1);o.append((cord,uv(tube(q,.040,4),None,(.45,.95))));a=np.linspace(0,1,9);q=c+np.stack([s*(.12+.30*a+.10*sin(5*a)),1.25*a,.06*sin(pi*a)+.28*a],-1);o.append((cord,uv(tube(q,.036,4),None,(.45,.95))));o.append((eyelet,uv(tube(np.stack([q[-1],q[-1]+[0,.17,.01]]),.055,5),None,(.5,.98))))
        o.append((cord,orb(c,[.10,.09,.09],6,4)))
    yield from merged(o)
def buttoned(neck,mat,y1=9.2,n=12,r=.10,loop=None):
    """Small covered buttons down the back, each with its loop."""
    o=[]
    for y in np.linspace(float(neck(.5))+.3,y1,n):
        c=onbody(np.array(.5),np.array(float(y)),np.array(.19));e,d,f=frame([0,0,1.]);o.append((mat,uv(orbat(c,(e,d,f),(r,r,r*.62),8,4),None,(.35,.95))));o.append(rings(c+[0,0,-.01],[0,0,1.],r*1.05,.018,loop or mat,9));a=np.linspace(0,1,7);o.append((loop or mat,tube(c+np.stack([-r*3.0*(1-a),-r*.9*sin(pi*a),0*a-.02],-1),.018,3)))
    yield from merged(o)
def cluster(c,e,o,size,metal='metal',pearl='pearl',stone_=None,s=1):
    """A clasp: gilt leaves and a scroll under a bunch of small pearls."""
    e=unit(np.asarray(e,float)-o*(np.asarray(e,float)@o));d=np.cross(o,e)
    for a,z in((.55,1.),(-.60,.95),(2.55,.8),(-2.5,.72)):yield leaf(c-o*.02,(e*cos(a)+d*sin(a))*s,o,size*1.25*z,metal,.40)
    a=np.linspace(0,1,11);b=-.3+4.6*a**1.5;x=(size*.24*cos(b)*(1.2-.7*a)).cumsum()*.9;y=(size*.24*sin(b)*(1.2-.7*a)).cumsum()*.9;yield metal,tube(c+(e*s)*x[:,None]+d*(y-size*.1)[:,None]+o*.03,size*.055,3)
    for x,y,r in((0,0,.27),(.40,.20,.21),(.30,-.30,.20),(-.32,.26,.19),(-.36,-.18,.17)):yield pearl,orb(c+(e*x*s+d*y)*size+o*(.10+r*.4)*size,[r*size]*3,6,4)
    yield rings(c+o*.05*size,o,.33*size,.035*size+.008,metal,9)
    if stone_:yield stone(c+o*.30*size,o,.18*size,stone_,n=6)
