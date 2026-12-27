"""Settle sheets of cloth over a body before baking. Folds come from gathering, tension and gravity.

This runs only when a garment is designed. The game receives the settled mesh, never the solver."""
import numpy as np

class Body:
    """What the cloth lies on: a radius for each direction and height round one vertical axis."""
    def __init__(self,radius,y0,y1,rows=150,turns=240):
        self.y0=y0;self.y1=y1;self.rows=rows;self.turns=turns
        a=np.arange(turns)/turns;y=np.linspace(y0,y1,rows)
        self.r=np.asarray(radius(a[None],y[:,None]),float)*np.ones((rows,turns))
    def at(self,turn,y):
        q=np.clip((y-self.y0)/(self.y1-self.y0),0,1)*(self.rows-1.001);i=q.astype(int);f=q-i
        w=(turn%1)*self.turns;j=w.astype(int)%self.turns;g=w-np.floor(w);k=(j+1)%self.turns;r=self.r
        return (r[i,j]*(1-g)+r[i,k]*g)*(1-f)+(r[i+1,j]*(1-g)+r[i+1,k]*g)*f
    def cover(self,p,gap=.05):
        """Add a settled layer, so the next one lies on top of it."""
        q=p.reshape(-1,3);r=np.hypot(q[:,0],q[:,2]);t=np.arctan2(q[:,0],-q[:,2])/(2*np.pi)%1
        i=np.rint((q[:,1]-self.y0)/(self.y1-self.y0)*(self.rows-1)).astype(int);ok=(i>=0)&(i<self.rows)
        top=np.zeros_like(self.r);j=(t*self.turns).astype(int)%self.turns
        np.maximum.at(top,(i[ok],j[ok]),r[ok]+gap)
        for _ in range(4):
            near=np.maximum.reduce([np.roll(top,s,1) for s in (-1,0,1)]+[np.vstack([top[1:],top[-1:]]),np.vstack([top[:1],top[:-1]])])
            top=np.where(top>0,top,near*.995)
        self.r=np.maximum(self.r,top)

def settle(start,wide,tall,pins,body,lift=.1,steps=240,passes=9,gravity=.016,bend=.05,shear=.25,closed=False,stiff=(5,.10),pull=None,damp=.95,floor=None,limit=None,seed=0):
    """start (rows, cols, 3); wide and tall: rest spacing across and down the cloth, scalar or per edge.

    pins: {(row, col): target}. Pinned points travel from the start to the target in the first third.
    lift: least distance from the body, scalar or per point. pull: extra constant force. closed joins the last column to the first."""
    p=np.array(start,float);h,w=p.shape[:2];ids=np.arange(h*w).reshape(h,w)
    p+=np.random.default_rng(seed).normal(0,.03,p.shape)
    cols=w if closed else w-1
    wide=np.broadcast_to(wide,(h,cols)).astype(float);tall=np.broadcast_to(tall,(h-1,w)).astype(float)
    free=np.ones(h*w);groups=[]
    def add(a,b,rest,k,push):
        """Split edges so that no point appears twice in a batch."""
        a=a.ravel();b=b.ravel();rest=np.asarray(rest,float).ravel()
        left=np.arange(len(a))
        while len(left):
            seen=np.zeros(h*w,bool);take=[];later=[]
            for e in left:
                if seen[a[e]] or seen[b[e]]:later.append(e)
                else:seen[a[e]]=seen[b[e]]=True;take.append(e)
            groups.append((a[take],b[take],rest[take],k,push));left=later
    right=np.roll(ids,-1,1)[:,:cols];rr=np.roll(ids,-2,1)[:,:w if closed else w-2]
    add(ids[:,:cols],right,wide,1.,.75)
    add(ids[:-1],ids[1:],tall,1.,.75)
    d=np.hypot((wide[:-1]+wide[1:])/2,tall[:,:cols])
    add(ids[:-1,:cols],right[1:],d,shear,shear);add(right[:-1],ids[1:,:cols],d,shear,shear)
    two=(wide+np.roll(wide,-1,1))[:,:rr.shape[1]]
    add(ids[:,:rr.shape[1]],rr,two,0.,bend);add(ids[:-2],ids[2:],tall[:-1]+tall[1:],0.,bend)
    # Crisp taffeta: points a few steps apart also resist folding, so creases are few and broad.
    k,s=stiff
    if s:
        far=np.roll(ids,-k,1)[:,:w if closed else w-k];span=sum(np.roll(wide,-i,1) for i in range(k))[:,:far.shape[1]]
        add(ids[:,:far.shape[1]],far,span*.93,0.,s);add(ids[:-k],ids[k:],sum(tall[i:h-k+i] for i in range(k))*.93,0.,s)
    key=np.array([r*w+c for r,c in pins],int);goal=np.array(list(pins.values()),float).reshape(-1,3)
    p=p.reshape(-1,3);home=p[key].copy();free[key]=0
    old=p.copy();lift=np.broadcast_to(lift,(h,w)).ravel()
    force=np.zeros((h*w,3));force[:,1]=gravity
    if pull is not None:force+=np.broadcast_to(pull,(h,w,3)).reshape(-1,3)
    touch=np.zeros(h*w)
    for step in range(steps):
        v=(p-old)*damp;v*=np.minimum(1,.35/np.maximum(1e-9,np.linalg.norm(v,axis=1)))[:,None];v*=(1-.55*touch)[:,None]
        old=p.copy();p=p+(v+force)*free[:,None]
        u=min(1,(step+1)/(steps*.34));u=u*u*(3-2*u);p[key]=home+(goal-home)*u
        for n in range(passes):
            for a,b,rest,k,push in groups:
                e=p[b]-p[a];l=np.sqrt((e*e).sum(1))+1e-9;s=(l-rest)/l;s*=np.where(s>0,k,push)
                fa=free[a];fb=free[b];e*=(s/np.maximum(1,fa+fb))[:,None]
                p[a]+=e*fa[:,None];p[b]-=e*fb[:,None]
            if n%3==2 or n==passes-1:
                r=np.hypot(p[:,0],p[:,2])+1e-9;least=body.at(np.arctan2(p[:,0],-p[:,2])/(2*np.pi),p[:,1])+lift
                hit=(r<least)&(free>0);g=np.where(hit,least/r,1.);p[:,0]*=g;p[:,2]*=g;touch=hit.astype(float)
                if floor is not None:p[:,1]=np.minimum(p[:,1],floor)
                if limit is not None:p=limit(p,free)
    return p.reshape(h,w,3)

def blur(a,n,closed):
    for _ in range(n):
        for axis in (0,1):
            if axis==1 and closed:up,dn=np.roll(a,1,1),np.roll(a,-1,1)
            else:
                up=np.concatenate([a.take([0],axis),a.take(range(a.shape[axis]-1),axis)],axis);dn=np.concatenate([a.take(range(1,a.shape[axis]),axis),a.take([-1],axis)],axis)
            a=(up+2*a+dn)/4
    return a
def normals(p,closed):
    dx=(np.roll(p,-1,1)-np.roll(p,1,1)) if closed else np.gradient(p,axis=1);n=np.cross(np.gradient(p,axis=0),dx)
    return n/np.maximum(1e-9,np.linalg.norm(n,axis=2,keepdims=True))
def shade(p,closed=False,base=.56,fine=1.9,deep=.36):
    """Light level of each point: raised folds catch light and hollows lose it. 0 is the deepest rose, 1 the palest."""
    n=normals(p,closed);a=0
    for k,w in ((2,fine),(9,deep)):a=a+w*((p-blur(p,k,closed))*n).sum(2)
    return np.clip(base+a,.10,.97)
