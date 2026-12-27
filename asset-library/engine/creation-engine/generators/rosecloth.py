"""Cut and settle the satin of the Rose Couturiere. Run from engine/creation-engine after changing a pattern:

python -m generators.rosecloth [piece ...]

Results go to outfits/rc1/satin.npz. The recipe reads that file, so a build never runs the solver."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys,time
import numpy as np
from numpy import sin,cos,pi
from .core import TAU,path
from .drape import Body,settle,blur,normals
from .empress import ease,ARM
from . import couturiere as rc
STORE=Path(__file__).resolve().parents[1]/'outfits/rc1/satin.npz'

def gown():
    """Radius of the plain gown in every direction."""
    b=Body(lambda a,y:0*a*y+1,8.6,23.8);t=np.linspace(0,1,1201)
    for i,y in enumerate(np.linspace(b.y0,b.y1,b.rows)):
        p=rc.envelope(t,y);a=np.arctan2(p[:,0],-p[:,2])/TAU%1;a[-1]=1;a[0]=0
        b.r[i]=np.interp(np.arange(b.turns)/b.turns,a,np.hypot(p[:,0],p[:,2]))
    return b
def noise(rng,s,t,count=7,low=1.5,high=7):
    """Smooth uneven waves, so that no fold starts at an equal distance from the next."""
    a=0
    for _ in range(count):
        f=rng.uniform(low,high);a=a+sin(TAU*(f*s+rng.uniform(-.6,.6)*t+rng.random()))/f**.5
    return a/count**.5

def cowl(body,seed,left,right,length,wide,cols,rows,out=.2,spread=1.5,steps=280,swell=.4):
    """Cloth hung between two gathered corners. Its rows are longer than the gap, so they sag one below the other.

    left and right: (degrees, height, second height) of the two gathers. length: longest row."""
    rng=np.random.default_rng(seed);s=np.linspace(0,1,cols)[None];t=np.linspace(0,1,rows)[:,None]
    a=left[0]+(right[0]-left[0])*s+0*t
    y=(left[1]+(left[2]-left[1])*t)*(1-s)+(right[1]+(right[2]-right[1])*t)*s+4*s*(1-s)*(.5+spread*t)
    arc=np.linalg.norm(np.diff(rc.envelope(a/360,y),axis=1),axis=2).sum(1)
    row=arc*(1.03+(length/arc.max()-1.03)*ease(t[:,0]))
    r=body.at(a/360,y)+out+.35+.2*noise(rng,s,t);q=a/360*TAU
    p=np.stack([r*sin(q),y,-r*cos(q)],-1);pins={}
    for k in range(rows):
        u=k/(rows-1)
        for c,(deg,h0,h1),d in ((0,left,1),(cols-1,right,-1)):
            for extra in (0,1):
                h=h0+(h1-h0)*u;b=(deg+d*(extra*1.6+.8*sin(2.4*k+seed)))/360;rr=float(body.at(np.array(b),np.array(h)))+.08+.16*(1+cos(1.9*k+seed))
                pins[k,c+d*extra]=(rr*sin(b*TAU),h,-rr*cos(b*TAU))
    n=np.stack([sin(q),0*q,-cos(q)],-1)*(.008*swell*4*s*(1-s))[...,None]
    return settle(p,row[:,None]/(cols-1),wide/(rows-1),pins,body,out*(4*s*(1-s))**.5+.05,steps,gravity=.022,pull=n,floor=23.6,seed=seed,bend=.10,stiff=(5,.26))

def sag(p,count,lean=.25):
    """Sag lines run from corner to corner of a hung sheet. They are deepest where the cloth is caught."""
    h,w=p.shape[:2];u=np.linspace(0,1,w)[None];t=np.linspace(0,1,h)[:,None];ph=count*t+.35*sin(TAU*u*.8+1)+lean*u;d=ph-np.floor(ph)
    ridge=np.where(d<.24,sin(pi/2*d/.24)**2,cos(pi/2*(d-.24)/.76)**1.5);end=abs(2*u-1)
    return p+normals(p,False)*(ridge*(.34+.50*end**1.5)*np.clip((1-end)/.30,0,1)**.8*np.minimum(1,t/.1)*np.clip((1.02-t)/.12,.25,1))[...,None]

def dense(p,k=8):
    """Fill the gaps of a coarse sheet, so that covering a body leaves no holes."""
    for axis in (0,1):
        n=p.shape[axis];q=np.linspace(0,n-1.001,n*k);i=q.astype(int);f=(q-i)[:,None,None] if axis==0 else (q-i)[None,:,None];p=p.take(i,axis)*(1-f)+p.take(i+1,axis)*f
    return p
def layers():
    """The back swag settles over the finished lower skirt."""
    b=gown();b.cover(dense(rc.sweepskirt()),.24)
    return dict(rear=sag(blur(cowl(b,22,(120,11.0,13.4),(238,11.2,13.6),30,8.6,60,24,.40,1.6),1,False),4.3))
PIECES=dict(layers=layers,)
def cut(name):
    t=time.time();q=PIECES[name]();print(name,{k:v.shape for k,v in q.items()},'%.1fs'%(time.time()-t),flush=True);return q
if __name__=='__main__':
    names=sys.argv[1:] or list(PIECES);store={k:v for k,v in np.load(STORE).items() if k in ('rear',)} if STORE.exists() else {}
    with ProcessPoolExecutor(4) as pool:
        for q in pool.map(cut,names):store.update({k:v.astype('float32') for k,v in q.items()})
    np.savez_compressed(STORE,**store)
