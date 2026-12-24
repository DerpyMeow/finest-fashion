"""Shared construction for the couture gowns and the winter coats.

Everything works on an atelier.Gown, so new parts follow the skirt they lie on. Cover remembers how far the
layers below stand out; a sash, garland or bow asked to rest on it never sinks into a fold."""
import numpy as np
from numpy import sin,cos,pi
from .atelier import *
from .drape import blur
from . import court

# ---------------------------------------------------------------- resting on other cloth
def dense(p,k=3):
    """The same sheet with k times the points, so no fold falls between two samples."""
    h,w=p.shape[:2];a=np.linspace(0,h-1,(h-1)*k+1);b=np.linspace(0,w-1,(w-1)*k+1);i=np.minimum(a.astype(int),h-2);j=np.minimum(b.astype(int),w-2);f=(a-i)[:,None,None];g=(b-j)[None,:,None]
    return (p[i][:,j]*(1-f)+p[i+1][:,j]*f)*(1-g)+(p[i][:,j+1]*(1-f)+p[i+1][:,j+1]*f)*g
class Cover:
    """Outer height of everything added so far, by angle and height."""
    N=240;Y0=8.6;DY=.125
    def __init__(self,G,grand=0):self.G=G;self.grand=grand;self.h=np.zeros((126,self.N));self._soft=None
    def add(self,*sheets):
        for p in sheets:
            q=dense(np.asarray(p,float)).reshape(-1,3);a=np.round((np.arctan2(q[:,0],-q[:,2])/TAU%1)*self.N).astype(int)%self.N;i=np.clip(np.round((q[:,1]-self.Y0)/self.DY).astype(int),0,125)
            np.maximum.at(self.h,(i,a),self.G.land(q,self.grand))
        self._soft=None;return self
    def soft(self,r=2):
        """Taut cloth spans the hollows: the highest point nearby, then smoothed."""
        if self._soft is None or self._soft[0]!=r:
            h=self.h
            for _ in range(r):h=np.maximum.reduce([h]+[np.roll(h,k,1) for k in (-1,1)]+[np.pad(h,((1,0),(0,0)),mode='edge')[:-1],np.pad(h,((0,1),(0,0)),mode='edge')[1:]])
            for _ in range(r+1):h=(h*2+np.roll(h,1,1)+np.roll(h,-1,1))/4;u=np.pad(h,((1,1),(0,0)),mode='edge');h=(u[:-2]+2*u[1:-1]+u[2:])/4
            self._soft=(r,np.maximum(h,self.h))
        return self._soft[1]
    def at(self,p,r=2):
        h=self.soft(r);p=np.asarray(p,float);a=(np.arctan2(p[...,0],-p[...,2])/TAU%1)*self.N;y=np.clip((p[...,1]-self.Y0)/self.DY,0,124.99);i=a.astype(int)%self.N;j=y.astype(int);f=a-np.floor(a);g=y-j;k=(i+1)%self.N
        return (h[j,i]*(1-f)+h[j,k]*f)*(1-g)+(h[j+1,i]*(1-f)+h[j+1,k]*f)*g
    def clear(self,p,gap):
        """A level distance that keeps gap at right angles to the cloth, also on a flat train."""
        p=np.asarray(p,float);z=np.zeros(p.shape[:-1]);q=p.copy();q[...,1]=np.minimum(p[...,1]+.25,23.9);u=p.copy();u[...,1]=q[...,1]-.5
        slope=(self.G.land(u,self.grand)-self.G.land(q,self.grand))/.5;return gap*np.minimum(4.5,np.sqrt(1+slope**2))
    def rest(self,p,gap=.08,r=2):
        """Raise points that would lie inside the cloth below. Points already clear stay where they are."""
        p=np.asarray(p,float);return shift(p,np.maximum(0,self.at(p,r)+self.clear(p,gap)-self.G.land(p,self.grand)))
    def on(self,deg,y,off=.1,r=2):
        """Place and frame of an ornament on top of the layers."""
        c,e,d,o=self.G.frame(deg/360,y,.0,self.grand);return self.rest(c[None],off,r)[0],e,d,o

# ---------------------------------------------------------------- sash and bow
def band_to_knot(G,cover,start,knot,side,mat,width=(.9,1.9,1.8,.75),folds=3.2,gap=.12,sag=.5,cols=41,rows=15,seed=0,lift=.30,base=.58):
    """One arm of a sash. It leaves the waist seam at start, crosses the hip and gathers into the knot. start, knot: (degrees, height)."""
    s=np.linspace(0,1,cols)[None];v=np.linspace(-1,1,rows)[:,None];z=np.random.default_rng(seed).uniform(0,TAU,3);k=ease(s)
    deg=start[0]+(knot[0]-start[0])*s;yc=start[1]+(knot[1]-start[1])*(.35*s+.65*k)+sag*sin(pi*s);w=np.interp(s[0],np.linspace(0,1,len(width)),width)[None]
    # The cloth is crushed near the knot: folds draw together, deepen and sharpen.
    crush=ease((s-.55)/.45);ph=pi*folds*(v*(1+.12*sin(2.1*pi*s+z[0]))+.10*sin(3*s+z[1]));fold=pleat(ph)*(.17+.13*crush)+.05*pleat(2.1*ph+z[2])*(.4+crush)
    off=.05+(lift*(1-v**2)**.6+fold)*ease(np.minimum(1,(1-abs(v))/.18)*np.ones_like(s));p=G.surface(side*deg/360,yc+w*v,off,cover.grand);p=shift(p,cover.at(p,5)+cover.clear(p,gap)-.05)
    m=grid(p);m=grid(p,reverse=(m.vertices[:,5:]*(p*[1,0,1]).reshape(-1,3)).sum(-1).mean()<0);m.vertices[:,4]=np.clip((shade(p,False,base) if side>0 else shade(p[:,::-1],False,base)[:,::-1])*.45+.55*(base+1.15*fold-.16*abs(v)**3),.08,.95).ravel();m.vertices[:,3]=np.tile(s[0],rows);yield mat,m
    cover.add(p)
def flatloop(c,ax,w,h,mat,deep=.55,lift=0,droop=0,seed=0,point=.35,inside=None,n=25,rows=11,base=.60,woven=0):
    """A broad loop of folded satin. It is pressed flat, creased where the knot holds it and has a rolled outer end."""
    e,d,o=ax;c=np.asarray(c,float);t=np.linspace(0,1,n)[:,None];v=np.linspace(-1,1,rows)[None];z=np.random.default_rng(seed).uniform(0,TAU,3);b=TAU*t
    out=.5-.5*cos(b);x=w*out**.72;wide=.17+.83*ease(out/.80);crush=np.exp(-(x/(.30*w))**2)
    crease=pleat(3.1*pi*v+z[0])*(.16*crush+.065)*h+.06*h*(1-crush)*sin(1.5*pi*v+z[1]+2*t)
    # One corner reaches further than the other, so the end is never a half circle.
    y=h*wide*v*(1+.10*sin(z[2]+2*v))+lift*(x/w)**1.3+droop*(x/w)**2*(.6+.4*v);x=x*(1+point*(.5*v+.5)**1.5*.5-.10*point*(1-v**2))
    zz=deep*np.sign(sin(b))*abs(sin(b))**.7*(.30+.70*out)*(1-.35*v**2);p=c+e*x[...,None]+d*y[...,None]+o*(zz+crease*np.sign(sin(b)+1e-9))[...,None]
    level=np.clip(base-.10+.26*(x/w)*(1-abs(v)*.3)+.17*pleat(3.1*pi*v+z[0])*(crush+.25)+.08*cos(b),.10,.95);m=grid(p);good=((p-p.mean((0,1))).reshape(-1,3)*m.vertices[:,5:]).sum(-1).mean()>0;a,bk=(mat,inside or mat) if good else (inside or mat,mat)
    # Loops stand upright, so they would look dull beside the cloth below. Their shading leans a little to the sky.
    for name,q in twosided(p,a,level,.05,bk):
        q.vertices[:,5:]=unit(q.vertices[:,5:]+[0,-.45,0])
        if woven and name==mat:q.vertices[:,3]=(abs(((x*np.ones_like(v)/woven+.5)%2)-1)*.985+.0075).ravel();q.vertices[:,4]=(abs(((y*np.ones_like(t)/woven+.5)%2)-1)*.985+.0075).ravel()
        yield name,q
def bigbow(c,ax,w,h,mat,deep=.6,lift=(-.3,-.1),droop=(.5,.8),seed=0,inside=None,uneven=.12,point=.35,size=(.34,.48,.42),flap=None,base=.70,n=25,rows=11,woven=0,center=None):
    """Two unequal flat loops and a pleated knot of the same cloth. flap: (reach, half width, angle) of an extra fold under the knot."""
    e,d,o=ax;c=np.asarray(c,float)
    if flap:
        for r,q,a in flap:yield from flatloop(c-o*.05,(d*cos(a)+e*sin(a),e*cos(a)-d*sin(a),o),r,q,mat,deep*.6,0,0,seed+9+int(10*a),.15,inside,13,7,.54,woven)
    for k,s in enumerate((-1,1)):
        f=1+uneven*s;yield from flatloop(c+o*.06,(e*s,d,o),w*f,h*(2-f),mat,deep,lift[k],droop[k],seed+k,point,inside,n,rows,base,woven)
    # The knot is a short band pulled over the gathers, not a ball.
    a=np.linspace(-1.15*pi/2,1.15*pi/2,9)[:,None];v=np.r_[-1,np.linspace(-1,1,9),1][None];r=(1+.10*pleat(2.6*pi*v+seed)-.10*v**2)*np.r_[.15,np.ones(9),.15][None];p=c+e*(size[0]*w*.36*v*(1-.22*cos(a)))[...,None]+d*(size[1]*h*sin(a)*r)[...,None]+o*(.02+size[2]*cos(a)*r+deep*.55)[...,None]
    m=grid(p);m=grid(p,reverse=(m.vertices[:,5:]@o).mean()<0);m.vertices[:,4]=np.clip(.58+.20*pleat(2.6*pi*v+seed)*cos(a)+.10*cos(a),0,1).ravel();yield center or mat,m
    for q in (-1,1):yield center or mat,uv(orb(c+e*(size[0]*w*.33*q)+o*(deep*.30),[size[0]*w*.12,size[1]*h*.92,size[2]*.8+deep*.2],9,6),None,(.30,.55))
def tails(G,cover,knot,ends,mat,lining=None,seed=0,rise=.25,depth=.34,lift=.12,gap=.12,cols=31,rows=19,base=.58,edge=None,cut=.7,narrow=.12,u=(0,1.)):
    """Broad lengths of cloth that hang from a knot and lie on the skirt. ends: (from degrees, to degrees, height, folds) at the lower end."""
    out=[]
    for i,(a0,a1,y1,count) in enumerate(ends):
        mid=(a0+a1)/2;m0=knot[0]+(a0-mid)*narrow+(mid-knot[0])*.12;m1=knot[0]+(a1-mid)*narrow+(mid-knot[0])*.12;f=lambda t,a,b:a+(b-a)*ease(np.minimum(1,t/.92))**.8
        L=[(a0,y1-cut),(a0+(a1-a0)*.30,y1-.1),(a0+(a1-a0)*.62,y1+.25*cut),(a1,y1-1.35*cut)] if i%2 else [(a0,y1-1.35*cut),(a0+(a1-a0)*.38,y1+.25*cut),(a0+(a1-a0)*.70,y1-.1),(a1,y1-cut)]
        p,side=G.fall(lambda t:f(t,m0,a0),lambda t:f(t,m1,a1),knot[1],L,count,depth,lift,cols,rows,seed+i,cover.grand,(.06,.06),.10,.30,.05,rise=rise);p=shift(p,cover.at(p,4)+cover.clear(p,gap))
        p[...,1]=np.minimum(p[...,1],23.72);yield from G.lined(p,mat,lining,base=base,up=(),gap=.05,grand=cover.grand,u=u)
        if edge:
            n=normals(p,False)
            for q in (p[:,0]+n[:,0]*.02,p[:,-1]+n[:,-1]*.02,p[-1]+n[-1]*.02):yield edge,uv(tube(q,.045,4),None,(.62,.92))
        out.append(p)
    cover.add(*out)

# ---------------------------------------------------------------- hair
def roots(mat,side,line,off=.10,phase=(8,97),n=33,rows=13):
    """Close hair on the skull from the crown to the hairline, under the swept locks. line: (angle from the front in degrees, lowest height)."""
    line=np.array(line,float);a=np.linspace(phase[0],phase[1],n);low=path(np.c_[line,0*line[:,:1]],120);y1=np.interp(a,low[:,0],low[:,1]);t=np.linspace(0,1,rows)[:,None]
    # Straight down from the crown, then over the forehead or temple. The lower edge ends in points, never in a cut line.
    y=-9.05+(y1[None]+9.05+.16*sin(a*1.9)[None]*t**4)*t;b=np.radians(a)[None];r=np.sqrt(np.clip(t*1.5,.02,1))*6.;p=onhead(np.stack(np.broadcast_arrays(side*r*sin(b),y,-r*cos(b)+.25),-1),off)
    m=grid(p);m=grid(p,reverse=(m.vertices[:,5:]*(p-[0,-4.5,.2]).reshape(-1,3)).sum(-1).mean()<0);m.vertices[:,3]=np.tile(np.linspace(0,1,n)*2.2%1.,rows);m.vertices[:,4]=np.repeat(np.linspace(.18,.78,rows),n);return mat,m
def rootlocks(mats,side,plan,width=.62,lift=.30,start=(.3,-8.95,-1.5)):
    """Tapered locks from the parting to the temple, each lying over the next. plan: end points (x, y, z) of the locks."""
    for i,(x,y,z) in enumerate(plan):
        a=np.array(start,float)+[0,0,.35*i];b=np.array([x,y,z]);t=np.linspace(0,1,8)[:,None];arch=np.array([side*.9,-1.7,-1.9]);p=onhead(a*(1-t)+b*t+arch*sin(pi*t**.8),lift*sin(pi*np.clip(t*.92+.04,0,1))**.6-.04)
        yield mats[i%len(mats)],lock(p,np.array([.30,.72,.95,1.,.92,.72,.42,.02])*width,20,np.cross(p[5]-p[2],p[4]-[0,-4.55,.25]),.28,.12*side,7)

# ---------------------------------------------------------------- lace, tiers and garlands
def along(L,a):
    """Heights (or lengths) along (degrees, value) points, read at the angles a. A number is constant."""
    if callable(L):return L(a)
    if np.ndim(L)==0:return np.full_like(np.asarray(a,float),L)
    L=np.array(L,float);q=path(np.c_[L,0*L[:,:1]],220);return np.interp(a,q[:,0],q[:,1])
def ruffle(G,cover,top,drop,count,lo,hi,depth=.30,flare=.45,cols=121,rows=6,seed=0,gap=.10,lean=0,ends=(.03,.03),wave=.10,r=3):
    """Points of a gathered length sewn on along a free line. It lies on the layers below and opens towards its edge."""
    z=np.random.default_rng(seed).uniform(0,TAU,5);s=np.linspace(0,1,cols)[None];t=np.linspace(0,1,rows)[:,None];a=lo+(hi-lo)*s
    ph=TAU*count*(s+.35/count*(sin(TAU*s*max(1,count*.21)+z[0])+.6*sin(TAU*s*max(1,count*.43)+z[1])));fold=pleat(ph)*(.76+.28*sin(TAU*s*max(1,count*.3)+z[2]))
    y=along(top,a)+along(drop,a)*t*(1+wave*sin(TAU*s*1.7+z[3]))-.10*t**2*fold;side=np.ones_like(s)
    if ends[0]:side=side*ease(np.minimum(1,s/ends[0]))
    if ends[1]:side=side*ease(np.minimum(1,(1-s)/ends[1]))
    off=.02+(flare*t**.75+depth*fold*(.25+.75*t**.7))*side;p=G.surface((a+lean*t+.7*t*sin(ph))/360,np.minimum(y,23.72),off,cover.grand)
    p=shift(p,cover.at(p,r)+cover.clear(p,gap)-.04);p[...,1]=np.minimum(p[...,1],23.72);return p,fold
def lacetier(G,cover,top,drop,count,lo,hi,mat='lace',width=7.,head=None,v=(0,1),keep=True,**k):
    """Lace gathered on a line. The strip repeats whole motifs."""
    p,_=ruffle(G,cover,top,drop,count,lo,hi,**k);yield from strip(p,mat,width,v=v)
    if head:yield head,uv(tube(p[0]+unit(p[0]*[1,0,1])*.03,.085,5),None,(.55,.9))
    if keep:cover.add(p)
def flounced(G,cover,top,drop,count,lo,hi,mat='satin',lace=None,width=7.,edge=1.1,base=.56,lining=None,v=(.18,1),u=None,**k):
    """A cloth flounce with a turned hem and, if wanted, a lace border that runs past it."""
    p,_=ruffle(G,cover,top,drop,count,lo,hi,**k);yield from G.lined(p,mat,lining,base=base,up=((.30,.12),),gap=.08,grand=cover.grand,u=u)
    if lace:
        n=normals(p,False);down=unit(p[-1]-p[-2]);q=np.stack([p[-3]*.6+p[-2]*.4+n[-2]*.06,p[-1]*.6+p[-2]*.4+n[-1]*.07,p[-1]+down*edge*.35+n[-1]*.08,p[-1]+down*edge*.8+n[-1]*.05]);q[...,1]=np.minimum(q[...,1],23.72);yield from strip(q,lace,width,v=v)
    cover.add(p)
def laceswag(G,cover,lo,hi,top,line,hips,lift,deep,cols,rows,seed,mat='lace',width=8.,belly=.3,gap=.10,lining=None,base=.6,ends=(.05,.05),v=(0,1),rest=.8,tuck=.6):
    """Openwork gathered at a few points. Its folds start in the gathers, like any other swag."""
    p,_=G.swag(lo,hi,top,line,hips,lift,deep,cols,rows,seed,cover.grand,belly,ends,.05,tuck,rest);p=shift(p,np.maximum(0,cover.at(p,2)+cover.clear(p,gap)-.10));p[...,1]=np.minimum(p[...,1],23.72)
    if lining:yield from G.lined(p,lining,base=base,grand=cover.grand,gap=.2,up=((.2,.2),))
    else:yield from strip(p,mat,width,v=v)
    cover.add(p)
def festoon(line,anchors,drop=.8):
    """A top edge that is pinned up at some angles and sags between them."""
    A=np.sort(np.asarray(anchors,float))
    def f(a):
        a=np.asarray(a,float);i=np.clip(np.searchsorted(A,a)-1,0,len(A)-2);t=np.clip((a-A[i])/(A[i+1]-A[i]),0,1);return along(line,a)+drop*(A[i+1]-A[i])/30*(4*t*(1-t))**.8
    return f
def hemlace(G,cover,p,mat,width,length=.95,over=.25,v=(.1,1),flare=.12,rows=4):
    """A lace border sewn under the edge of a drape. It rests on the layer below, so it always shows."""
    e=unit(p[-1]-p[-3]);z=np.linspace(0,1,rows)[:,None,None];o=unit(p[-1]*[1,0,1]);q=p[-1]-e*over+z*(e*over*1.3+[0,length,0])+o*(.05+z*flare);q[1:]=cover.rest(q[1:],.10,1);q[...,1]=np.minimum(q[...,1],23.72);yield from strip(q,mat,width,v=v)
def trail(cover,L,n):
    """Even places on a line over the skirt given as (degrees, height)."""
    q=path(np.c_[np.array(L,float),np.zeros(len(L))],240);w=np.array([cover.G.surface(np.array(a/360),np.array(min(y,23.6)),np.array(.3),cover.grand) for a,y,_ in q]);d=np.r_[0,np.linalg.norm(np.diff(w,axis=0),axis=1).cumsum()];k=np.interp(np.linspace(0,d[-1],n),d,np.arange(240));return np.stack([np.interp(k,np.arange(240),q[:,i]) for i in (0,1)],1)
def garland(cover,L,n,plan,leaves='bloom',core='gold',spread=.55,seed=0,off=.14,size=(1,1),leafsize=1.25,green=2,small=.5,r=3,wide=.28):
    """Flowers that follow a drape. plan: (cloth, size, rings) in turn. Leaves lie flat below them, and small blossoms fill the line."""
    rng=np.random.default_rng(seed);q=trail(cover,L,n)
    for i,(a,y) in enumerate(q):
        mat,z,rings=plan[i%len(plan)];z=z*(size[0]+(size[1]-size[0])*i/max(1,n-1))*rng.uniform(.88,1.10);c,e,d,o=cover.on(a,min(y,23.3),off,r);x,w=rng.uniform(-1,1,2)*spread*(1 if i%2 else .55);c=c+e*x+d*w*.7;c[1]=min(c[1],23.35)
        yield from flower(c+o*.10*z,unit(o+.28*e*x+.18*d*w+[0,-.10,0]),z,rings,mat,core,rng.uniform(0,TAU),seed+i,3 if z>.8 else 1,cols=3 if z<1.25 else 4)
        for k in range(green):
            b=rng.uniform(0,TAU)+pi*k;yield leaf(c-o*.02+(e*cos(b)+d*sin(b))*z*.45,e*cos(b)+d*sin(b),o,leafsize*rng.uniform(.75,1.1)*min(1.1,.5+z*.5),leaves,wide)
def scatter(cover,places,mat,core,size=.5,rings=BUD,seed=0,off=.08,r=2,leaves=None):
    """Single blossoms sewn to the cloth. places: (degrees, height)."""
    for i,(a,y) in enumerate(places):
        c,e,d,o=cover.on(a,y,off,r);z=size*(.85+.3*((i*.618)%1));yield from flower(c,o,z,rings,mat[i%len(mat)] if isinstance(mat,tuple) else mat,core,i,seed+i,1,cols=3)
        if leaves:b=i*2.4;yield leaf(c-o*.03,e*cos(b)+d*sin(b),o,z*1.6,leaves)
def soften(p,k=1):
    """Even out single points. Folds on the slant would otherwise climb the grid in steps."""
    for _ in range(k):q=p.copy();q[1:-1]=(p[:-2]+2*p[1:-1]+p[2:])/4;r=q.copy();r[:,1:-1]=(q[:,:-2]+2*q[:,1:-1]+q[:,2:])/4;p=r
    return p
def patterned(p,mat,scale,middle=None,off=0,back=None,start=0,closed=False):
    """Woven cloth at its true size. The repeat is measured along the cloth from the middle, so no panel stretches it."""
    n=normals(p,closed);q=p+n*off;j=q.shape[1]//2 if middle is None else middle;a=np.concatenate([np.zeros((len(q),1)),np.linalg.norm(np.diff(q,axis=1),axis=2).cumsum(1)],1);a=a-a[:,j:j+1];d=np.r_[0,np.linalg.norm(np.diff(q[:,j],axis=0),axis=1).cumsum()]+start;tri=lambda x:abs((x%2)-1)*.985+.0075
    m=grid(q);turned=bool((m.vertices[:,5:]*n.reshape(-1,3)).sum(-1).mean()*(1 if (n*p*[1,0,1]).sum()>0 else -1)<0);m=grid(q,reverse=turned);m.vertices[:,3]=tri(a/scale).ravel();m.vertices[:,4]=np.repeat(tri(d/scale),q.shape[1]);yield mat,m
    if back:
        o=n if (n*p*[1,0,1]).sum()>0 else -n;m=grid(q-o*.05,reverse=not turned);m.vertices[:,4]=.42;yield back,m
def highneck(mat,y0=-.05,y1=1.35,off=.13,base=.56,trim=None,lace=None):
    """Standing collar that widens over the shoulders into the bodice."""
    p,(_,m)=band(mat,y0,y1,off,rows=9);m.vertices[:,4]=np.clip(base+.10*cos(np.linspace(0,TAU,p.shape[1]))[None]-.10*np.linspace(1,0,9)[:,None],0,1).ravel();yield mat,m
    if trim:yield trim,tube(p[0],.045,5)
    if lace:yield from strip(np.stack([p[0]+unit(p[0]*[1,0,1])*.06+[0,.18,0],p[0]+unit(p[0]*[1,0,1])*.05,p[0]+unit(p[0]*[1,0,1])*.16-[0,.24,0]]),lace,4.5,v=(.4,1))
def edgecord(G,p,mat,r=.05,col=None,row=-1,off=.04,v=(.6,.92)):
    n=normals(p,False);q=(p+n*off)[row] if col is None else (p+n*off)[:,col];return mat,uv(tube(q,r,5),None,v)

# ---------------------------------------------------------------- fur
def fur(q,r,mat='fur',tuft='tuft',seed=0,sides=9,closed=False,out=None,flat=.8,step=.42,fins=(-.55,.15,.85),reach=.42,taper_=0,rough=.16,width=3.4):
    """A soft fur roll along a line. The body is uneven, and rows of cut tufts break its outline.

    out: outward direction at each point (or one direction); the hairs lie down and away from it."""
    q=np.asarray(q,float);ln=np.linalg.norm(np.diff(np.r_[q,q[:1]] if closed else q,axis=0),axis=1).sum();n=max(8,int(ln/step))
    if closed:
        # Even steps round the ring. The last point is the first one again.
        c=np.r_[q,q[:1]];L=np.r_[0,np.linalg.norm(np.diff(c,axis=0),axis=1).cumsum()];w=np.linspace(0,L[-1],n);q=np.stack([np.interp(w,L,c[:,i]) for i in range(3)],1)
        if out is not None and np.ndim(out)==2:out=np.asarray(out,float);out=np.r_[out,out[:1]];out=np.stack([np.interp(w,L,out[:,i]) for i in range(3)],1)
    else:q=path(q,n)
    n=len(q);tan=unit(np.gradient(q,axis=0) if not closed else np.r_[[q[1]-q[-2]],q[2:]-q[:-2],[q[1]-q[-2]]]);o=np.asarray(out,float) if out is not None else unit(q*[1,0,1]);o=np.broadcast_to(o,q.shape) if o.ndim==1 else (path(o,n) if len(o)!=n else o);o=unit(o-tan*(o*tan).sum(-1,keepdims=True));u=np.cross(tan,o);u=u*np.where((u[:,1:2]>0),1,-1) if out is None else u
    t=np.linspace(0,1,n);rng=np.random.default_rng(seed);z=rng.uniform(0,TAU,6);a=np.linspace(0,TAU,sides+1)[None];k=ln/2.2
    if closed:k=max(3,round(k/10)*10)
    R=np.interp(t,np.linspace(0,1,len(r)),r) if np.ndim(r) else np.full(n,float(r))
    if taper_:R=R*np.clip(np.minimum(t,1-t)/taper_,0,1)**.5
    lump=1+rough*(.6*sin(TAU*k*t[:,None]+z[0]+1.5*sin(a+z[1]))+.5*sin(TAU*k*1.9*t[:,None]+2*a+z[2])+.35*sin(TAU*k*3.3*t[:,None]-3*a+z[3]))
    def ring(b,g):return q[:,None]+(R[:,None]*g)[...,None]*(o[:,None]*(cos(b)*flat)[...,None]+u[:,None]*sin(b)[...,None])
    p=ring(a,lump);L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]
    m=grid(p,True);m=grid(p,True,(m.vertices[:,5:]*(p-q[:,None]).reshape(-1,3)).sum(-1).mean()<0);x=(L/width)[:,None];x=abs((x%2)-1);m.vertices[:,3]=np.broadcast_to(.02+.96*x,p.shape[:2]).ravel();m.vertices[:,4]=np.broadcast_to(.04+.92*abs(((a/pi+.25)%2)-1),p.shape[:2]).ravel();yield mat,m
    for i,b in enumerate(fins):
        b=np.full((1,1),b*pi/2);h=ring(b,lump[:,:1]*.80);w=unit(h-q[:,None]);g=(reach*(.8+.3*sin(TAU*k*1.3*t+z[i])) )[:,None,None]*R[:,None,None]
        f=np.concatenate([h,h+w*g*.55+u[:,None]*g*.10,h+w*g*.95+u[:,None]*g*.42],1).transpose(1,0,2)
        for M in stripes(f,tuft,width*.9,w[:,0]):yield M
def stripes(p,mat,width,normal):
    """strip with given normals, so tufts take the light of the roll they grow from."""
    a=np.r_[0,np.linalg.norm(np.diff(p[0],axis=0),axis=1).cumsum()];start=0
    while start<p.shape[1]-1:
        stop=min(max(start+1,int(np.searchsorted(a,a[start]+width,'right'))-1),p.shape[1]-1);m=grid(p[:,start:stop+1]);k=stop-start+1;m.vertices[:,3]=np.tile(np.clip((a[start:stop+1]-a[start])/width,0,1),len(p));m.vertices[:,4]=np.repeat(np.linspace(.10,1,len(p)),k);m.vertices[:,5:]=np.tile(normal[start:stop+1],(len(p),1));yield mat,m;start=stop
def furring(q,r,**k):
    """Closed fur roll. q: points of the ring, without a repeated end."""
    return fur(q,r,closed=True,**k)
def pelt(inner,outer,thick=.42,mat='fur',tuft='tuft',seed=0,normal=None,rows=7,step=.40,width=3.4,rims=(.55,1.)):
    """A broad piece of fur between two lines: collars, revers and capes. The hair lies from the inner to the outer line."""
    A,B=np.asarray(inner,float),np.asarray(outer,float);n=max(9,int(np.linalg.norm(np.diff(B,axis=0),axis=1).sum()/step));A,B=path(A,n),path(B,n);mid=(A+B)/2;o=unit(mid*[1,0,1]) if normal is None else (np.broadcast_to(unit(np.asarray(normal,float)),A.shape) if np.ndim(normal)==1 else unit(path(np.asarray(normal,float),n)))
    z=np.random.default_rng(seed).uniform(0,TAU,5);k=np.linspace(0,1,rows)[:,None];L=np.r_[0,np.linalg.norm(np.diff(mid,axis=0),axis=1).cumsum()][None]
    lump=1+.16*sin(2.9*L+z[0]+3*k)+.12*sin(5.3*L-4*k+z[1])+.10*sin(8.1*L+7*k+z[2]);h=thick*sin(pi*np.clip(.06+.90*k,0,1))**.55*lump;p=A[None]*(1-k)[...,None]+B[None]*k[...,None]+o[None]*h[...,None]
    m=grid(p);m=grid(p,reverse=(m.vertices[:,5:]*np.tile(o,(rows,1))).sum(-1).mean()<0);m.vertices[:,3]=np.tile(.02+.96*abs(((L[0]/width)%2)-1),rows);m.vertices[:,4]=np.repeat(.04+.92*abs(((k[:,0]*1.5+.2)%2)-1),n);yield mat,m
    for i,r in enumerate(rims):
        j=r*(rows-1);a=int(min(j,rows-2));q=p[a]*(1-(j-a))+p[a+1]*(j-a);d=unit(B-A);g=(.42+.14*sin(4.1*L[0]+z[i%5]))[:,None];w=unit(d*(.55+.45*r)+o*(.75-.45*r));f=np.stack([q-w*.06,q+w*g*.5,q+unit(w+d*.5-o*.25)*g])
        for M in stripes(f,tuft,width*.9,unit(m.vertices[:,5:].reshape(rows,n,3)[a]+.15*d)):yield M
def muff(mat='fur',tuft='tuft',inside='dark',half=2.75,r=1.62,seed=5,step=.34):
    """Barrel muff round the x axis, open at both ends. The Java side carries it between the hands."""
    n=int(2*half/step)+1;x=np.linspace(-half,half,n);prof=r*(.80+.20*np.sqrt(np.clip(1-(x/half)**4,0,1)));a=np.linspace(0,TAU,27)[None];z=np.random.default_rng(seed).uniform(0,TAU,5);X=x[:,None]
    lump=1+.055*sin(3*a+1.7*X+z[0])+.045*sin(5*a-2.3*X+z[1])+.03*sin(9*a+3.7*X+z[2]);R=prof[:,None]*lump;p=np.stack(np.broadcast_arrays(X,R*1.06*sin(a)*1.0,-R*.92*cos(a)),-1)
    m=grid(p,True);m=grid(p,True,(m.vertices[:,5:]*(p*[0,1,1]).reshape(-1,3)).sum(-1).mean()<0);m.vertices[:,3]=np.broadcast_to(.02+.96*abs(((a/TAU*4)%2)-1),p.shape[:2]).ravel();m.vertices[:,4]=np.broadcast_to(.04+.92*abs(((X/1.7+.3)%2)-1),p.shape[:2]).ravel();yield mat,m
    for s in (-1,1):
        # Rolled rim, then a dark way in. The far end is closed in the middle of the barrel.
        k=np.linspace(0,1,8)[:,None];rr=prof[-1]*np.interp(k,[0,.2,.45,.7,1],[1.,.98,.84,.70,.62]);xx=s*(half+.26*sin(pi*np.minimum(1,k*1.5))-1.5*np.clip(k-.5,0,1));q=np.stack(np.broadcast_arrays(xx,rr*1.06*sin(a)*lump[-1 if s>0 else 0],-rr*.92*cos(a)*lump[-1 if s>0 else 0]),-1)
        for name,i,j in ((mat,0,5),(inside,4,8)):
            g=grid(q[i:j],True,s<0);c=(g.vertices[:,5:]@np.array([s,0,0])).mean();g=grid(q[i:j],True,(s<0)!=(c<0));g.vertices[:,3]=np.tile((.02+.96*abs(((a[0]/TAU*4)%2)-1)),j-i);g.vertices[:,4]=np.repeat(np.linspace(.75,.25,j-i),27) if name==mat else .12;yield name,g
        c=np.stack(np.broadcast_arrays(xx[-1:],np.array([[.62],[.02]])*prof[-1]*1.06*sin(a),-np.array([[.62],[.02]])*prof[-1]*.92*cos(a)),-1);g=grid(c,True);g=grid(c,True,g.vertices[:,5:].mean(0)[0]*s<0);g.vertices[:,4]=.06;yield inside,g
    # Rows of tufts round the barrel. They lie towards the ends.
    for i,h in enumerate(np.linspace(-half*.99,half*.99,9)):
        s=1 if h>=0 else -1;b=np.linspace(0,TAU,43)[:,None];R=r*(.80+.20*np.sqrt(np.clip(1-(h/half)**4,0,1)))*.95;w=np.concatenate([0*b,sin(b)*1.06,-cos(b)*.92],1);g=.44+.08*sin(5*b+i);f=np.stack([w*R+[h,0,0],w*(R+g*.45)+[h+s*.14,0,0],w*(R+g*.85)+[h+s*.36,0,0]])
        for M in stripes(f,tuft,2.9,unit(w)):yield M

# ---------------------------------------------------------------- coat
class Coat:
    """One cloth from the collar to the hem. Fitted to the waist, then a few deep flares. Everything sewn to it asks for a point on it."""
    def __init__(self,G,hem=20.7,count=9,depth=.85,lift=.35,seed=3,over=.24,grand=0,cols=181,rows=19,top=.62,rear=None,low=None,uneven=.30,close=None):
        self.G=G;self.grand=grand;self.over=over;self.hem=hem;self.top=top;self.seam=9.72;self.close=close
        line=hem if low is None else low
        # The skirt starts at the closing line, so no join shows elsewhere.
        self.p,_=G.fall(-180,180,self.seam,line,count,depth,lift,cols,rows,seed,grand,(0,0),.10,uneven,over+.02,rise=1.05)
        self.p[:,-1]=self.p[:,0]=(self.p[:,0]+self.p[:,-1])/2
        self.cover=Cover(G,grand).add(self.p)
    def edge(self,deg):
        a=np.degrees(np.arctan2(self.p[-1,:,0],-self.p[-1,:,2]));o=np.argsort(a);return np.interp(np.asarray(deg,float),a[o],self.p[-1,o,1],period=360)
    def at(self,turn,y,off=0):
        """A point of the coat, off pixels away."""
        turn,y,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(y,float),np.asarray(off,float));u=torso(turn,np.minimum(y,9.72),self.over+off);q=self.G.surface(turn,np.clip(y,9.72,23.7),0,self.grand);q=shift(q,self.cover.at(q,1)+off-self.G.land(q,self.grand)*0);k=ease(np.clip((y-9.45)/.55,0,1))[...,None];return u*(1-k)+q*k
    def place(self,deg,y,off=.1):
        t=deg/360;f=lambda a,h:self.at(np.array(a),np.array(h),np.array(off));c=f(t,y);e=unit(f(t+.006,y)-f(t-.006,y));d=f(t,y+.15)-f(t,y-.15);d=unit(d-e*(e@d));o=np.cross(e,d);return c,e,d,o if o@(c*[1,0,1])>0 else -o
    def torso(self,mat,neck=None,base=.58,rows=20):
        """Fitted upper part in four panels. The seams curve to the waist and are pressed into the cloth."""
        y=np.linspace(0,1,rows)[:,None];top=self.top if neck is None else neck
        for k in range(2):
            t=np.linspace(-.25,.25,57)+.5*k;t0=top(t)[None] if callable(top) else top;h=t0+(9.80-t0)*y;v=np.full(np.broadcast(h,t[None]).shape,base)+.07*cos(TAU*2*t)[None]-.05*bell(h-8.6,1.2);o=np.full_like(v,self.over)
            for s in seams():
                w=np.interp(h,[.6,4,9.8],s);dt=(abs(((t[None]-w)+.5)%1-.5))*30;o=o-.035*bell(dt,.16);v=v-.17*bell(dt,.14)+.05*bell(dt-.42,.20)
            m=grid(torso(np.broadcast_to(t[None],h.shape) if h.shape==v.shape else np.broadcast_to(t[None],v.shape),np.minimum(np.broadcast_to(h,v.shape),9.9),o));m.vertices[:,4]=np.clip(v,.05,.95).ravel();yield mat,m
    def skirt(self,mat,lining,base=.52,up=((.06,.22),(.16,.7),(.34,1.0))):yield from self.G.lined(self.p,mat,lining,base=base,up=up,grand=self.grand)
    def seamlines(self,mat,r=.035,off=.03,low=None,keep=(0,1,2,3,4,5),n=44):
        """Fine piping on the seams, from the shoulder over the waist to the hem."""
        for i,s in enumerate(seams()):
            if i in keep:
                y=np.linspace(self.top+.5,low or self.hem-.3,n);t=np.interp(y,[.6,4,9.8,24],[*s,s[2]*1.35 if abs(s[2])<.25 else .5-(.5-abs(s[2]))*1.35*1 if s[2]>0 else -(.5-(.5-abs(s[2]))*1.35)]);q=self.at(t,y,off);yield mat,uv(tube(q,r,4),None,(.5,.9))
def seams():
    """Turns of the shaped seams at the shoulder, the chest and the waist. Front pair, side pair, back pair."""
    return ((.150,.105,.060),(-.150,-.105,-.060),(.255,.252,.245),(-.255,-.252,-.245),(.385,.415,.455),(-.385,-.415,-.455))
def closure(coat,line,edge,button,buttons,trim='cord',cloth='cloth',scallop=.018,waves=11,wide=.055,y0=None,y1=None,seed=0,size=.24,n=121,gap=.10,side=1,frog=None,base=.58,shank=True):
    """The overlapping front edge. line: (degrees, height) of the closing line. It is cut in shallow scallops, corded and buttoned.

    side: +1 when the upper layer comes from the wearer's right. Buttons sit just inside the edge, one in each scallop."""
    L=np.array(line,float);q=path(np.c_[L,0*L[:,:1]],n);y=np.linspace(q[0,1],q[-1,1],n);t=np.interp(y,q[:,1],q[:,0])/360;d=np.linspace(0,1,n);k=abs(sin(pi*waves*d))**.8 if waves else np.zeros(n);lip=t+side*scallop*k*np.interp(y,[1,9,22],[1.,.8,.95])
    s=np.linspace(0,1,7)[None];W=wide*np.interp(y,[1,9,22],[1.,.9,.75])[:,None];a=(t[:,None]-side*W)*(1-s)+lip[:,None]*s;o=gap*ease(s*1.6)+.015-.10*(s==0);p=coat.at(a,np.broadcast_to(y[:,None],a.shape),o);m=grid(p);m=grid(p,reverse=(m.vertices[:,5:]*(p*[1,0,1]).reshape(-1,3)).sum(-1).mean()<0);m.vertices[:,3]=np.repeat(d*3%1,7);m.vertices[:,4]=np.clip(base+.10*s-.10*(1-s)*.5+0*a,0,1).ravel();yield cloth,m
    e=coat.at(lip,y,.0);h=p[:,-1];r=np.stack([h,h*.5+e*.5,e-unit(e*[1,0,1])*.05]);m=grid(r);m=grid(r,reverse=(m.vertices[:,5:].reshape(3,n,3)[1]*(coat.at(lip+side*.01,y,.05)-coat.at(lip-side*.01,y,.05))).sum(-1).mean()<0);m.vertices[:,4]=.35;yield cloth,m
    yield edge,uv(tube(coat.at(lip,y,gap+.03),.055,5),None,(.45,.92))
    # A second cord crosses the first and leaves a small loop for every button.
    if trim:
        kk=np.sin(TAU*waves*d*1.)*.5;yield trim,uv(tube(coat.at(t+side*scallop*(.15+.55*abs(sin(pi*waves*d+pi/2))**1.2)-side*.012,y,gap+.045),.040,4),None,(.45,.9))
    for i in range(buttons):
        f=(i+.5)/buttons if not waves else (np.floor(i*waves/buttons)+.5)/waves;yy=np.interp(f,d,y);b=np.interp(f,d,t)+side*(scallop*.35 if waves else -.012);c,e_,dn,oo=coat.place(b*360,yy,gap+.05)
        for mm in button_(c,(e_,dn,oo),size,button):yield mm
def button_(c,ax,r,mat,rim=None):
    e,d,o=ax;yield mat,uv(orbat(c+o*r*.20,(e,d,o),(r,r,r*.42),10,5),None,(.35,.92));a=np.linspace(0,TAU,13);yield rim or mat,uv(tube(c+o*r*.30+np.cos(a)[:,None]*e*r*.80+np.sin(a)[:,None]*d*r*.80,r*.13,4,closed=True),None,(.6,.98))
def orbat(c,ax,size,seg=10,rings=6,facet=False):
    """An orb whose third axis points along out."""
    e,d,o=ax;m=orb([0,0,0],size,seg,rings,facet);v=m.vertices;R=np.stack([e,d,o]);flipd=np.linalg.det(R)<0;v[:,:3]=v[:,:3]@R+c;v[:,5:]=v[:,5:]@R
    return Mesh(v,m.faces[:,::-1]) if flipd else m
def pleated(G,cover,mat,top,low,count,lo=-180,hi=180,depth=.34,flare=.20,cols=None,rows=5,seed=0,base=.58,u=None,gap=.05,lining=None,knife=.55,width=5.):
    """Pressed pleats: one steep and one broad side each. The hem below a coat, or a skirt border."""
    cols=cols or count*5+1;s=np.linspace(0,1,cols)[None];t=np.linspace(0,1,rows)[:,None];a=lo+(hi-lo)*s;f=(s*count)%1;f=np.where(s==1,0,f);saw=np.where(f<knife,f/knife,(1-f)/(1-knife));y0=along(top,a);y=y0+(along(low,a)-y0)*t
    p=G.surface(a/360,y,.03+flare*t+depth*(saw-.15)*(.35+.65*t),cover.grand);p=shift(p,np.maximum(0,cover.at(p,3)+gap+depth*saw*.6*t-G.land(p,cover.grand))*0+cover.at(p,3)*(cover.at(p,3)>G.land(p,cover.grand)));p[...,1]=np.minimum(p[...,1],23.70)
    v=np.clip(base-.30*(1-saw)+.16*saw+0*t,.06,.96);n=normals(p,False);back=np.stack([p[-1]-n[-1]*.05,p[-2]-n[-2]*.10]);q=np.concatenate([p,back]);v=np.concatenate([v,np.full((2,cols),.35)]);m=grid(q);m=grid(q,reverse=(m.vertices[:cols*rows,5:]*(p*[1,0,1]).reshape(-1,3)).sum(-1).mean()<0);m.vertices[:,4]=v.ravel()
    # Stripes and prints keep their scale: every pleat carries the same share of the pattern.
    L=np.r_[0,np.linalg.norm(np.diff(p[rows//2],axis=0),axis=1).cumsum()]/width;m.vertices[:,3]=np.tile(abs((L%2)-1)*.98+.01,rows+2) if u is None else np.tile(np.linspace(*u,cols),rows+2);yield mat,m;cover.add(p)

# ---------------------------------------------------------------- hats and hair for every head
class Hat:
    """Directions of a tilted hat. a: angle from the front towards the wearer's left, r: distance, h: height above the seat."""
    def __init__(self,c,up,oval=1.06):
        self.c=np.array(c,float);self.up=unit(np.array(up,float));self.x=unit(np.array([1.,0,0])-self.up*self.up[0]);f=np.cross(self.x,self.up);self.f=f*(-1 if f[2]>0 else 1);self.oval=oval
    def at(self,a,r,h):
        a,r,h=np.broadcast_arrays(np.asarray(a,float),np.asarray(r,float),np.asarray(h,float));return self.c+self.x*(r*self.oval*sin(a))[...,None]+self.f*(r*cos(a))[...,None]+self.up*h[...,None]
    def out(self,a,r=3,h=0):return unit(self.at(a,r+1,h)-self.at(a,r,h))
    def turned(self,prof,mat,v=None,wave=None,n=57,inside=False):
        """A shape turned on the hat. prof: (distance, height). wave(a, k) adds to the height."""
        a=np.linspace(0,TAU,n)[None];P=np.array(prof,float);r=P[:,:1]*np.ones_like(a);h=P[:,1:]*np.ones_like(a)
        if wave:dr,dh=wave(a,np.linspace(0,1,len(P))[:,None]);r=r+dr;h=h+dh
        p=self.at(a,r,h);m=grid(p,True);c=(m.vertices[:,5:]*(p-self.at(0,0,P[:,1].mean())).reshape(-1,3)).sum(-1).mean();m=grid(p,True,(c<0)!=inside)
        m.vertices[:,4]=np.clip(np.broadcast_to(v if v is not None else .55+.10*cos(a+.6),p.shape[:2]),.03,.97).ravel();return mat,m
def recolor(parts,table):
    for m,p in parts:yield table.get(m,m),p
def braid(q,w,mats,count=6,out=None,n=64,sides=7,flat=.62,ends=(.35,.25)):
    """Three strands plaited along a line. out: outward direction at each guide point."""
    c=path(np.asarray(q,float),n);t=np.linspace(0,1,n);tan=unit(np.gradient(c,axis=0));o=unit(c-[0,-4.55,.25]) if out is None else np.broadcast_to(unit(np.asarray(out,float)),c.shape);o=unit(o-tan*(o*tan).sum(-1,keepdims=True));e=np.cross(tan,o);W=np.interp(t,[0,.12,.5,.88,1],[ends[0]*w,w,w,w*.92,ends[1]*w])
    for k in range(3):
        b=TAU*count*t+TAU*k/3;p=c+e*(W*.58*sin(b))[:,None]+o*(W*(.30+.30*sin(2*b)))[:,None];yield mats[k%len(mats)],lock(p,W*.56,n,o[0],flat,0,sides)
def waved(q,w,mat,amp=.32,waves=2.4,phase=0,n=36,flat=.40,sides=8,axis=(1,0,0)):
    """A soft wavy length between the curls, tapered to a point."""
    c=path(np.asarray(q,float),13);t=np.linspace(0,1,13);k=ease(t/.4);c=c+np.stack([amp*k*sin(TAU*waves*t+phase),0*t,.6*amp*k*cos(TAU*waves*t+phase)],1);yield mat,lock(c,np.array([.06,.55,.92,1.,1.05,.95,1.02,.90,.80,.55,.05])*w,n,axis,flat,.4*sin(phase),sides)
def tresses(plan,mats=('flax','honey'),amp=.42,length=7.4,phase=0.,curl=0.,n=30,flat=.30,lift=.20,sides=8,start=-6.7,spread=1.05,settle=.95):
    """Long loose hair as broad locks that share one wave, so neighbours nestle into each other instead of hanging as single strings.
    plan: (x, z, lowest point, half width, layer) at the back of the head. length: height of one wave. curl: how far the lower half turns round itself.
    Each lock starts flat under its neighbours at the crown and ends in a long soft point."""
    for i,(x,z,y1,w,layer) in enumerate(plan):
        t=np.linspace(0,1,15);y=start+(y1-start)*t;s=ease((y+4.2)/5.5);side=x/4.8;out=unit(np.array([x,0,z*1.05]));along_=unit(np.array([out[2],0,-out[0]]))
        beat=TAU*(y-start)/length+phase+.34*x;a=amp*ease((y+3.4)/5.)*(1+.25*ease((y-2)/6));q=np.stack([x*(.84+(spread-.84)*s),y,z*(1+.05*s)+.10*s+settle*ease((y-1)/8)*(z>1)],1)
        q=q+along_*(a*sin(beat))[:,None]+out*(.42*a*cos(beat)+lift*layer)[:,None]
        # The points of neighbouring locks lean together, two by two.
        q[:,0]+=(.38 if i%2 else -.38)*ease((t-.62)/.38);head=onhead(q,.12+lift*layer);k=ease((y+4.6)/2.4)[:,None];q=head*(1-k)+q*k
        yield mats[(i+int(layer))%len(mats)],lock(q,np.array([.50,.92,1.06,1.10,1.10,1.08,1.04,.96,.80,.52,.03])*w,n,along_,flat,curl*(1 if i%2 else -1),sides,.40)
def swept(mats=('flax','honey')):
    """The front of the approved updo without its fine crossing strands: broad locks run from the temples back under the plait."""
    from . import couturiere as rc
    for m,p in rc.sweep():
        v=p.vertices;fine=len(p.faces)<1000 and v[:,2].max()>.9 and v[:,0].max()*v[:,0].min()>0
        if not fine:yield m,p
    for s in (-1,1):
        for i,(y0,z0,y1,w) in enumerate(((-3.55,-2.2,-4.3,.62),(-4.6,-3.1,-5.2,.86),(-5.8,-3.5,-6.0,.92),(-7.0,-3.5,-6.8,.90),(-8.1,-3.0,-7.5,.80))):
            t=np.linspace(0,1,9);z=z0+(4.0-z0)*t;y=y0+(y1-y0)*ease(t)+.55*sin(pi*t)*(1 if i<3 else .5);x=np.interp(z,[-3.6,-2.4,2.4,4.2],[3.4,4.1,4.2,3.0]);q=onhead(np.stack([s*x,y,z],1),(.10+.07*(i%2)+.10*sin(pi*t))[:,None])
            yield mats[i%2],lock(q,np.array([.10,.70,1.,1.06,1.04,1.,.92,.8])*w,24,(0,1,0),.30,.10*s,8)
def lean(parts,least=130):
    """Locks with every other ring. For the many overlapping ones that are never seen alone."""
    for m,p in parts:
        done=False
        for k in (9,8,7,11,10,28):
            F=len(p.faces);r=F//k+1
            if F>=least and F%k==0 and len(p.vertices)==r*(k+1) and np.array_equal(np.sort(p.faces[0]),[0,1,k+1,k+2]) and r>12:
                keep=np.unique(np.r_[np.arange(0,r,2),r-1]);v=p.vertices.reshape(r,k+1,8)[keep].reshape(-1,8).copy();q=(p.faces.reshape(r-1,k,4)[:len(keep)-1]).reshape(-1,4);yield m,Mesh(v,q);done=True;break
        if not done:yield m,p
def gloves(side,start,mat='glove',edge=True):return lean(glove(side,start,mat,edge))
GOLDEN=dict(wine='flax',berry='honey')

def curtain(G,cover,lo,hi,top,line,off=.9,count=4.5,depth=.30,cols=61,rows=25,belly=.35,seed=0):
    """A soft length hung between two anchors. Its folds run from one anchor to the other, like a chain that sags."""
    z=np.random.default_rng(seed).uniform(0,TAU,3);s=np.linspace(0,1,cols)[None];t=np.linspace(0,1,rows)[:,None];a=lo+(hi-lo)*s;y0=along(top,a);y1=along(line,a);mid=sin(pi*s)**.55;ph=TAU*count*(t+.05*sin(TAU*s+z[0])+.03*sin(TAU*2.3*s+z[1]));fold=pleat(ph)*(.8+.25*sin(TAU*1.3*s+z[2]))
    y=y0+(y1-y0)*t**.92;o=(.08+off*mid*(.35+.65*sin(pi*np.minimum(1,t*.80+.12)))+belly*mid*t*(1-t)*2+depth*fold*(.35+.65*mid));o=o*ease(np.minimum(1,(1-t)/.06+.35));p=G.surface(a/360,y,o,cover.grand);p=shift(p,np.maximum(0,cover.at(p,3)+.10+depth*(.5+.5*fold)-G.land(p,cover.grand)));p[...,1]=np.minimum(p[...,1],23.6);cover.add(p);return p
def border(G,cover,p,mat,width,w=.85,repeat=5.,out=.05,cols=None,v=(0,1)):
    """A woven band laid along the lower edge of a drape."""
    n=normals(p,False);n=n*np.sign((n*p*[1,0,1]).sum(-1,keepdims=True));L=np.r_[np.zeros((1,p.shape[1])),np.linalg.norm(np.diff(p,axis=0),axis=2).cumsum(0)];D=L[-1]-w;q=[]
    for f in np.linspace(0,1,5):
        d=D+w*f;q.append([[np.interp(d[j],L[:,j],(p+n*out)[:,j,k]) for k in range(3)] for j in range(p.shape[1])])
    q=np.array(q);yield from strip(q[:,cols] if cols else q,mat,repeat,v=v)

# ---------------------------------------------------------------- bodice and sleeve details
def corset(neckline,mat,point=.7,off=.13,rows=18,cols=49,lap=.30,shaded=None,low=9.5):
    """Fitted body in two halves. neckline: height by turn. point: how far the front runs down over the skirt."""
    y=np.linspace(0,1,rows)[:,None]
    for k in (0,1):
        turn=np.linspace(-.25,.25,cols)+.5*k;top=neckline(turn);l=low+point*bell(TAU*turn,.32)*(k==0);h=top+(l-top)*y;p=torso(turn[None],np.minimum(h,9.9),off+lap*np.clip((h-9.2)/.8,0,1))+np.stack([0*h,np.maximum(0,h-9.9),0*h-.35*np.maximum(0,h-9.9)*(k==0)],-1);m=grid(p)
        if shaded:m.vertices[:,4]=np.clip(shaded(np.broadcast_to(turn,h.shape),h),.04,.96).ravel()
        yield mat,m
def yoke(mat,off=.12,y1=1.7,base=.54):
    """Cloth over the shoulders, on the same surface as the skin below. For every closed bodice and coat."""
    from .empress import raised
    y=np.r_[-.05,.2,.35,.55,.75,.95,1.15,1.4,y1][:,None];t=np.linspace(0,1,69)[None];m=grid(raised(torso(t+0*y,y,off),y),True);m.vertices[:,4]=np.clip(base+.08*cos(TAU*t)+0*y,0,1).ravel();yield mat,m
def capped(side,mat,off=.12,level=.56):
    """The round of the shoulder in cloth. It moves with the arm and closes the armhole."""
    for _,m in shoulder(side):v=m.vertices.copy();v[:,:3]+=v[:,5:]*off;v[:,3]=.5;v[:,4]=np.clip(level-.10*v[:,6],.05,.95);yield mat,Mesh(v,m.faces)
def panels(base=.50,seams_=((.050,.020),(.108,.056),(.172,.122),(.300,.340),(.385,.440)),deep=.20,bright=.14):
    """Light on a corset: shaped seams are drawn in, and the cloth between them is rounded."""
    def f(turn,h):
        v=base+.10*cos(TAU*2*turn)-.06*bell(h-8.8,1.);t=np.clip((h-3)/6.5,0,1)**.8
        for a,b in seams_:
            for s in (-1,1):d=(((turn-s*(a+(b-a)*t))+.5)%1-.5)*30;v=v-deep*bell(d,.13)+bright*bell(d-.40,.26)
        return v
    return f
def boning(neckline,mat,seams_=((.050,.020),(.108,.056),(.172,.122)),r=.030,low=9.55,off=.155,start=.2):
    for s in (-1,1):
        for a,b in seams_:t=np.linspace(0,1,17);y0=neckline(np.array(s*a))+start;yield mat,tube(torso(s*(a+(b-a)*t**.8),y0+(low-y0)*t,off),r,4)
def edging(neckline,mat,r=.085,off=.19,dy=-.02,n=97):turn=np.linspace(0,1,n);yield mat,uv(tube(torso(turn,neckline(turn)+dy,off),r,6),None,(.55,.95))
def armring(side,y,mat,r=.12,off=.20,tilt=0,v=(.45,.9),n=41):
    a=np.linspace(0,TAU,n);k=[np.interp(y,ARM[:,0],ARM[:,i])+off for i in (1,2)];return mat,uv(tube(np.stack([5.95*side+k[0]*around(sin(a)),y+tilt*side*sin(a),-k[1]*around(cos(a))],-1),r,6,closed=True),None,v)
def onarm(side,deg,y,off=.1):
    """Point and outward direction on the arm. 0 degrees is the front, 90 the outer side."""
    a=np.radians(deg);k=[np.interp(y,ARM[:,0],ARM[:,i])+off for i in (1,2)];o=np.array([side*sin(a),0,-cos(a)]);return np.array([5.95*side+side*k[0]*around(sin(a)),y,-k[1]*around(cos(a))]),o
def rosette(c,out,size,mat,turns=2.6,seed=0,n=58,rows=4,back=None,ruff=.16):
    """A rose folded from one gathered strip of cloth. It winds outwards and opens towards the rim, so it never becomes a ball."""
    e,d,o=frame(out,(0.1,-1,.05));rng=np.random.default_rng(abs(seed)+1000*(seed<0));t=np.linspace(0,1,n)[None];v=np.linspace(0,1,rows)[:,None];a=TAU*turns*t+rng.uniform(0,TAU);R=size*(.10+.72*t);w=size*(.34+.30*t)
    fold=sin(a*3.3+1.1*sin(a*1.3)+rng.uniform(0,6));r=R+w*v*(.35+.75*t)+size*ruff*fold*v*t;h=size*(.42*(1-t)**1.2+.10)+w*v*(.95-.95*t)+size*.10*fold*v*(1-t)
    p=np.asarray(c,float)+e*(r*cos(a))[...,None]+d*(r*sin(a))[...,None]+o*h[...,None];level=np.clip(.22+.55*v+.16*fold*v+.10*sin(a+.8),.05,.95);yield from twosided(p,mat,level,.03,back)

def lowknot(c=(0,-2.75,4.75),size=.92,tip=1.15,table=None):
    """The court chignon, set low at the nape and turned to face backwards. It leaves room for a hat."""
    P=[(m,p) for m,p in court.bun()];mid=np.concatenate([p.vertices[:,:3] for _,p in P]);mid=(mid.min(0)+mid.max(0))/2;a,b=cos(tip),sin(tip);R=np.array([[1,0,0],[0,a,b],[0,-b,a]])
    for m,p in lean((m,thin(p)) for m,p in P):v=p.vertices.copy();v[:,:3]=((v[:,:3]-mid)*size)@R+c;v[:,5:]=v[:,5:]@R;yield (table or {}).get(m,m),Mesh(v,p.faces)
class Bonnet(Hat):
    """A crown over the back of the head and one brim that rises round the face. The brim is lined, so its inside is part of the design."""
    def __init__(self,c=(0,-6.6,.60),up=(0,-.80,.60),r=5.0,oval=1.0,front=3.8,rear=.9,droop=1.5,power=1.3,lift=.5,wave=.10):
        super().__init__(c,up,oval);self.r=r;self.reach=lambda a:rear+front*((1+cos(a))/2)**power;self.droop=droop;self.lift=lift;self.wave=wave
    def brim(self,a,k,off=0):
        """k: 0 at the crown, 1 at the edge."""
        a,k=np.broadcast_arrays(np.asarray(a,float),np.asarray(k,float));L=self.reach(a);h=k**1.6*(self.lift*np.maximum(0,cos(a))-self.droop*sin(a)**2*np.where(cos(a)>-.2,1,.6))+self.wave*k**2*sin(5*a+.6);return self.at(a,self.r+L*k,h+off)
    def shell(self,outer,lining,edge,n=65,pleats=17,rows=9,height=(0,1.7,3.2,4.2,4.75,5.0,5.1),width=(1,1.0,.965,.86,.66,.34,.01),folds=.05,base=.52):
        a=np.linspace(0,TAU,n)[None];k=np.linspace(0,1,rows)[:,None];f=pleat(pleats*a+.7*sin(2*a))
        p=self.brim(a,k);m=grid(p,True);m=grid(p,True,(m.vertices[:,5:]@self.up).mean()<0);m.vertices[:,4]=np.clip(base+.10*cos(a-.5)+.14*k-.20*bell(k,.12)+0*a,0,1).ravel();yield outer,m
        q=self.brim(a,k*.985,-.10-.05*f*(1-k*.6));m=grid(q,True);m=grid(q,True,(m.vertices[:,5:]@self.up).mean()>0);m.vertices[:,4]=np.clip(.40+.34*k+.17*f*(1-.45*k),.04,.97).ravel();yield lining,m
        yield edge,uv(tube(self.brim(a[0],1.0,-.05),.10,6,closed=False),None,(.45,.9))
        P=np.array(width)*self.r;H=np.array(height);R=P[:,None]*(1+folds*np.interp(H,[0,1.5,3.5,5],[.1,.6,1.,.6])[:,None]*pleat(9*a+1.3*sin(2*a)));c=self.at(a,R+.02,H[:,None]+0*a);t=np.concatenate([path(c[:,j],15)[:,None] for j in range(n)],1);m=grid(t,True);o=(t-self.at(0,0,2.)).reshape(-1,3);m=grid(t,True,(m.vertices[:,5:]*o).sum(-1).mean()<0);m.vertices[:,4]=np.clip(base+.18*pleat(9*a+1.3*sin(2*a))*np.linspace(0,1,15)[:,None]**.5+.05*cos(a),0,1).ravel();yield outer,m
    def ruche(self,mat,k0=1.0,width=.62,count=34,back=None,a0=-pi,a1=pi,n=121,out=1):
        """A small gathered frill round the edge."""
        a=np.linspace(a0,a1,n);f=sin(count*a+1.2*sin(3*a));q=self.brim(a,k0,-.03);d=unit(self.brim(a,k0,0)-self.brim(a,k0-.2,0));r=np.stack([q-d*.10,q+d*width*.45+self.up*(.10*f)[:,None],q+d*(width*(1+.10*f))[:,None]+self.up*(.20*f)[:,None]]);yield from twosided(r,mat,np.clip(.42+.22*np.linspace(0,1,3)[:,None]+.22*f[None],0,1),.02,back)
    def ribbon_(self,mat,h0=.15,h1=1.05,count=0,n=65):
        a=np.linspace(0,TAU,n)[None];z=np.linspace(0,1,5)[:,None];p=self.at(a,self.r+.10+.09*sin(pi*z)+.05*sin(11*a+4*z),h0+(h1-h0)*z);m=grid(p,True);o=(p-self.at(0,0,.5)).reshape(-1,3);m=grid(p,True,(m.vertices[:,5:]*o).sum(-1).mean()<0);m.vertices[:,4]=np.clip(.52+.20*sin(11*a+4*z),0,1).ravel();yield mat,m
