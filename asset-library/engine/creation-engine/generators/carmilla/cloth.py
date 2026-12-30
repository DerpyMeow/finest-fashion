"""Her materials. In most of them x follows the thread and y is the light: 0 the bottom of a fold, 1 its crest. So folds stay readable without any shader."""
import numpy as np
from numpy import sin,cos,pi
from ..core import TAU
from ..materials import rgb
from .form import ease,bell,normals
def ramp(v,stops):k=np.linspace(0,1,len(stops));c=np.array([rgb(s) for s in stops]);return np.stack([np.interp(v,k,c[:,i]) for i in range(3)],-1)
def noise(res,seed,soft=1):
    n=np.random.default_rng(seed).normal(0,1,(res,res))
    for _ in range(soft):n=(n+np.roll(n,1,0)+np.roll(n,1,1)+np.roll(n,(1,1),(0,1)))/4*1.9
    return n
CLOTHS=dict(
    velvet=('velvet','#0b0709','#150d11','#21151b','#33222b','#5a404c'),      # near black with a breath of wine
    crimson=('satin','#140206','#2c060d','#4b0a15','#69131f','#97333d'),
    lining=('satin','#0c0204','#1d0409','#360811','#4f0e19','#742530'),
    night=('satin','#08060a','#120c12','#1e151d','#2f222d','#5b4858'),
    gold=('metal','#1f1408','#4a3216','#8a6731','#c39d55','#f3dfa8'),
    garnet=('gem','#1c0207','#5a0713','#a51226','#e0485a','#ffd9d6'),
    pearl=('gem','#6f6274','#b5a7b8','#e3d9e2','#f6eff4','#ffffff'),
    skin=('skin','#8a749f','#ab95bd','#cdb9d5','#e9dbe6','#f7edf0'),
    nail=('gem','#1a0306','#3a0610','#6a0d1b','#a32a3a','#f0a0a8'),
    leather=('satin','#070507','#100b0e','#1d1418','#31222a','#6d5560'))
def texture(name,res=512):
    kind,*stops=CLOTHS[name];y,x=(np.mgrid[:res,:res]+.5)/res;n=noise(res,sum(map(ord,name)))
    if kind=='velvet':g=1+.030*n+.025*sin(TAU*(3*x+2*y))*sin(TAU*5*x);v=y
    elif kind=='satin':g=1+.012*n+.020*cos(TAU*128*x)+.014*sin(TAU*(2*x+y));v=y
    elif kind=='metal':g=1+.020*n+.018*sin(TAU*60*y+3*sin(TAU*2*x));v=y
    elif kind=='skin':g=1+.006*n;v=y
    elif kind=='gem':g=1+.05*sin(TAU*3*x)*sin(TAU*4*y);v=y
    else:
        # Strands of unequal depth and width run from the root to the tip along y of the lock, so here x lies across it.
        s=np.zeros_like(x);r=np.random.default_rng(11)
        for k,w in((9,.055),(17,.050),(31,.045),(58,.040),(97,.032)):s+=w*cos(TAU*k*x+r.uniform(0,TAU)+.5*sin(TAU*y+r.uniform(0,TAU)))
        g=1+.02*n;v=np.clip(y+s*(.55+.9*y),0,1)
    return np.dstack([ramp(v,stops)*np.asarray(g)[...,None],np.full_like(x,255)]).clip(0,255).astype('uint8')
FABRICS='.svthmpgkfuolc'
KIND=dict(velvet='v',satin='s',metal='m',gem='g',hair='h',skin='k')
def fabric(name):
    """Number of the fabric in the shader of the mod."""
    return FABRICS.index('f' if name=='face' else KIND[CLOTHS[name][0]] if name in CLOTHS else 'h' if name in('hair','locks') else 'm' if name in('border','emblem','stomacher') else '.')
def fold(p,base=.50,deep=.9,closed=False,wide=5):
    """The light of a sheet from its own relief: crests catch it, valleys keep the dark."""
    p=np.asarray(p,float);n=normals(p,closed);h=np.zeros(p.shape[:2]);C=p.shape[1]
    for w in range(1,wide+1):
        if closed:q=p[:,:-1];a=np.roll(q,w,1);b=np.roll(q,-w,1);m=(a+b)/2;m=np.concatenate([m,m[:,:1]],1)
        else:i=np.arange(C);m=(p[:,np.maximum(i-w,0)]+p[:,np.minimum(i+w,C-1)])/2;m=np.where(((i<w)|(i>=C-w))[None,:,None],p,m)
        h+=((p-m)*n).sum(-1)
    return np.clip(base+deep*h/wide,.05,.95)
def polish(m,seed=0.):
    """Metal: bands of light and dark that follow the turn of the surface, as a room would lie in it."""
    n=m.vertices[:,5:];t=n[:,1]*-1.;s=n[:,0]*.55-n[:,2]*.45;m.vertices[:,4]=np.clip(.40+.30*sin(3.3*t+1.1*s+.5+seed)+.24*np.maximum(0,t*.7+s*.6)**2+.16*bell(t-.55,.14),.04,.98);return m
def facet(m):
    n=m.vertices[:,5:];m.vertices[:,4]=np.clip(.42+.30*sin(7*n[:,0]+4*n[:,1])*cos(6*n[:,2]-3*n[:,1])+.25*np.maximum(0,-n[:,1])+.28*bell(n[:,1]+.55,.15)*bell(n[:,0]+.35,.2),.03,.98);return m
