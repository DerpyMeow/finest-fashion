"""Cut and settle the satin of the Rose Couturiere. Run from the library folder after changing a pattern:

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
PLAIN=gown()
def noise(rng,s,t,count=7,low=1.5,high=7):
    """Smooth uneven waves, so that no fold starts at an equal distance from the next."""
    a=0
    for _ in range(count):
        f=rng.uniform(low,high);a=a+sin(TAU*(f*s+rng.uniform(-.6,.6)*t+rng.random()))/f**.5
    return a/count**.5

def flap(seed,line,cols,rows,tilt=0,rough=.16,peak=0,curve=0,fan=(-.3,4),deep=.5,belly=.25):
    """A crisp folded loop. The cloth leaves the hip, folds over at the top, hangs, folds under and returns to the hip.

    It is drawn, not settled: taffeta holds a pressed fold that a solver would round off.
    line: (height, lift, width, degrees) at each crease, first and last on the body. tilt lowers one side.
    peak pulls the middle of the lowest fold down to a corner, curve lifts its ends.
    fan: where along the top edge the cloth is pinched, and how many creases run out from there."""
    rng=np.random.default_rng(seed);q=np.array(line,float);run=np.r_[0,np.hypot(*np.diff(q[:,:2],axis=0).T).cumsum()]
    # Few rows inside the turned ends, most on the hanging face, and a close pair at each crease.
    face=np.linspace(run[1],run[2],rows-6);t=np.r_[0,run[1]*.55,face[0],face[0]+.16,face[1:-1],face[-1]-.16,face[-1],run[2]+(run[3]-run[2])*.25,run[3]]
    y,l,w,c=(np.interp(t,run,q[:,n])[:,None] for n in range(4));u=np.clip((t-run[1])/(run[2]-run[1]),0,1)[:,None]
    x=np.linspace(-1,1,cols)[None];s=(.8*x+.2*np.sign(x)*abs(x)**.5)/2;e=abs(2*s)
    h=y+tilt*s*(.35+.65*u)+(peak*(1-e)-curve*e**2.4)*u**2+.10*noise(rng,s,0*u,4,.8,2.2)*u
    knee=PLAIN.at(q[:,3]/360,q[:,0])+.55+q[:,1];r=np.interp(t,run,knee)[:,None]
    turn=(c+s*w/r*180/pi)/360;flat=PLAIN.at(turn,h)
    # Creases spread from the pinch: a sharp ridge on one side, a long slope on the other.
    crease=0;ends=np.linspace(-.42,.44,fan[1])+rng.uniform(-.07,.07,fan[1])
    for k,end in enumerate(ends):
        start=fan[0]+(k-(fan[1]-1)/2)*.075;d=s-(start+(end-start)*u**.85);a=rng.uniform(.55,1)*(.35+.65*sin(pi*np.clip(.15+.8*u,0,1)))
        crease=crease+a*(np.where(d<0,np.exp(-(d/.045)**2),np.exp(-d/.13)))
    on=((t>=run[1])&(t<=run[2]))[:,None]
    r=r/np.maximum(.8,cos((turn-c/360)*TAU*.55))+on*(belly*sin(pi*u)+deep*(crease-.45)+rough*noise(rng,s,.6*u,8,1.2,3.5))
    wall=1-np.clip((e-.86)/.14,0,1)**2
    r=flat+.10+(np.maximum(r,flat+.12)-flat-.10)*wall;g=turn*TAU
    return np.stack([r*sin(g),np.minimum(h,23.6),-r*cos(g)],-1)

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

def skirt():
    """Satin half of the skirt, from the central fall round the wearer's right to the back. Caught up in places, it billows above the floor."""
    b=gown();rng=np.random.default_rng(11);cols,rows=116,29
    s=np.linspace(0,1,cols)[None];t=np.linspace(0,1,rows)[:,None];lo,hi=-190,-5
    a=lo+(hi-lo)*s+3*noise(rng,s,t,5,2,5)*t*(1-t)*2;y=9.9+13.6*t**.97+0*s
    d=np.clip((y-10)/13,0,1);r=b.at(a/360,y)+.25+.9*d*(.6+.5*noise(rng,s,t*.25,9,4,16));q=a/360*TAU
    p=np.stack([r*sin(q),y,-r*cos(q)],-1)
    girth=np.linalg.norm(np.diff(rc.envelope((lo+(hi-lo)*s)/360,y),axis=1),axis=2).sum(1)
    full=1.34+.50*(1-t[:,0])**2
    pins={}
    def pin(k,c,deg,h,l):
        e=deg/360;rr=float(b.at(np.array(e),np.array(h)))+l;pins[k,c]=(rr*sin(e*TAU),h,-rr*cos(e*TAU))
    for c in range(cols):
        deg=lo+(hi-lo)*c/(cols-1);w=float(noise(rng.__class__(np.random.PCG64(5)),c/(cols-1),0,6,3,11))
        pin(0,c,deg,9.9,.06+.10*(1+cos(2.0*c)))
        pin(rows-1,c,deg+.8*sin(c*1.7),23.45,-.32+.12*w)
    for k in range(1,rows-1):
        for c,deg in ((0,lo),(cols-1,hi)):pin(k,c,deg,float(y[k,0]),.05)
    for deg,h,v in ((-168,18.7,.70),(-139,19.6,.72),(-108,18.4,.69),(-79,19.5,.73),(-53,18.9,.70),(-27,20.2,.76)):
        c=int((deg-lo)/(hi-lo)*(cols-1));k=int(v*(rows-1))
        for dc in range(-2,3):pin(k+abs(dc)//2,c+dc,deg+.45*dc,h-.05*abs(dc),.02+.12*(dc%2))
    p=settle(p,(girth*full)[:,None]/(cols-1),13.6*1.17/(rows-1),pins,b,.04,300,gravity=.014,floor=23.62,seed=3,bend=.07,stiff=(4,.16))
    # Keep the hip close, so the loops above have room.
    r=np.hypot(p[...,0],p[...,2]);most=b.at(np.arctan2(p[...,0],-p[...,2])/TAU,p[...,1])+.30+3*ease(np.clip((p[...,1]-13.5)/5,0,1));k=np.minimum(1,most/r)
    p[...,0]*=k;p[...,2]*=k
    return p

def pouf():
    """Flounce at the waist. The upper half is a smooth band, the lower half a loose roll that is drawn back up inside."""
    b=gown();rng=np.random.default_rng(8);cols,rows=132,16
    s=(np.arange(cols)/cols)[None];t=np.linspace(0,1,rows)[:,None];deg=360*s-180;side=abs(sin(TAU*deg/360))**2
    drop=2.75+1.15*np.exp(-((deg-26)/24)**2)+.30*np.exp(-((deg+30)/26)**2)+.35*np.exp(-((abs(deg)-170)/26)**2)-.35*side+.10*sin(TAU*5*s+1)
    y=9.12+drop*np.clip(t/.74,0,1)-1.0*np.clip((t-.74)/.26,0,1)
    out=(.10+.55*np.clip(t/.42,0,1)+.95*np.exp(-((t-.60)/.17)**2))*(1-.42*side)*np.clip((1-t)/.14,0,1)**.6
    r=b.at(deg/360,y)+out*(1+.16*noise(rng,s,t,8,4,13));q=deg/360*TAU
    p=np.stack([r*sin(q),y,-r*cos(q)],-1);pins={}
    for c in range(cols):
        j=.27+.02*(1+cos(2.05*c));k=.08*(1+cos(1.8*c+1))
        for row,h,l in ((0,9.12,.06+j),(rows-1,float(y[-1,c]),.05+k)):
            e=float(deg[0,c])/360;rr=float(b.at(np.array(e),np.array(h)))+l;pins[row,c]=(rr*sin(e*TAU),h,-rr*cos(e*TAU))
    ring=TAU*np.hypot(p[...,0],p[...,2]).mean(1);girth=(ring*np.interp(t[:,0],[0,.35,.62,1],[1.12,1.10,1.24,1.35]))[:,None]/cols
    tall=np.linalg.norm(np.diff(p,axis=0),axis=2).mean(1)[:,None]*1.10*(drop/drop.mean())**.5
    return settle(p,girth,tall,pins,b,np.maximum(np.where(t<.2,.32,.05),out*.80),200,closed=True,seed=4,bend=.11,gravity=.016,stiff=(4,.20))

def sleeve(seed):
    """Taffeta sleeve in its own frame: x points away from the body and the arm is the axis. One tube, caught unevenly at half height."""
    rng=np.random.default_rng(seed);cols,rows=80,37
    A=lambda a:TAU*a
    def core(a,y):
        ox=np.maximum(0,sin(A(a)));fz=np.maximum(0,cos(A(a)));bz=np.maximum(0,-cos(A(a)))
        mid=5.75+.95*sin(A(a)+.9+seed)*np.maximum(0,sin(A(a)))**.5;one=np.clip(1-abs((y-(3.0+mid)/2)/((mid-3.0)/2+.1))**2.4,0,1)**.6;two=np.clip(1-abs((y-(8.55+mid)/2)/((8.55-mid)/2+.1))**2.4,0,1)**.6
        return 1.46+one*(1.95*ox**.9+1.15*fz**1.3+.85*bz**1.3)+two*(2.70*ox**.9+.80*fz**1.3+1.30*bz**1.3)+1.25*ox*np.clip(1-abs(y-5.8)/1.6,0,1)
    b=Body(core,2.6,10)
    s=(np.arange(cols)/cols)[None];t=np.linspace(0,1,rows)[:,None];twist=.10*sin(TAU*t)*(1 if seed%2 else -1)
    a=s+twist;y=3.12+5.25*t+0*s;r=b.at(a,y)+.3+.35*sin(pi*t)*noise(rng,s,t,9,3,11)
    p=np.stack([r*sin(A(a)),y,-r*cos(A(a))],-1);pins={}
    half=rows//2-1
    for c in range(cols):
        u=c/cols;e=.10*sin(2.3*c+seed);ox=max(0,sin(TAU*u))
        for row,h,rr,turn in ((0,3.12+.05*sin(c),1.47+.10*(1+cos(1.95*c)),0),(rows-1,8.37,1.24+.09*(1+cos(1.8*c)),.045*(1 if seed%2 else -1))):
            pins[row,c]=(rr*sin(TAU*(u+turn)),h,-rr*cos(TAU*(u+turn)))
        # Half height: the inner side is held to the arm. Outside, only a few gathers reach in, on a slanting line.
        slant=5.75+.95*sin(TAU*u+.9+seed)*max(0,ox)**.5+.12*sin(5*TAU*u)
        if ox<.22 or c%17 in (0,1):
            rr=1.50+1.45*ox+.10*(c%2);pins[half+(c%3==0),c]=(rr*sin(TAU*u),slant,-rr*cos(TAU*u))
    k=np.linspace(0,1,rows)[:,None];prof=.55+.45*np.maximum(sin(pi*np.clip(k/.48,0,1)),1.18*sin(pi*np.clip((k-.46)/.54,0,1)))**.7
    wide=24/cols*prof*(.70+.36*np.clip(.5+.9*sin(A(s)),0,1));edge=np.array([3,3.6,5.2,6.6,8,9.3]);room=-(5.95-(np.interp(y,edge,[4.62,4.5,4.12,3.72,3.42,3.6])+.22))
    def limit(q,free):
        g=-(5.95-(np.interp(q[:,1],edge,[4.62,4.5,4.12,3.72,3.42,3.6])+.20));q[:,0]=np.where(free>0,np.maximum(q[:,0],np.minimum(g,-1.05)),q[:,0]);return q
    out=np.stack([sin(A(a)),0*a,-cos(A(a))],-1)*.006
    return settle(p,wide,5.25*2.6/(rows-1),pins,b,.02,300,gravity=.017,closed=True,pull=out,limit=limit,seed=seed,bend=.08,stiff=(5,.15))

def layers():
    """The drapery is settled from the inside out. Every piece rests on the ones before it."""
    out={};b=gown();out['skirt']=skirt();b.cover(out['skirt'],.04)
    def lay(name,p):out[name]=p;b.cover(p,.05)
    lay('rear',sag(blur(cowl(b,22,(120,11.0,13.4),(246,11.2,13.8),30,8.6,60,24,.45,1.6),1,False),4.3))
    lay('plain',sag(blur(cowl(b,23,(-97,12.2,15.2),(-15,11.6,17.0),25,9.4,52,24,.55,1.5),1,False),4.8,-.35))
    # Loops are layered by lift alone, so no crease of one shows through the next.
    lay('back',flap(42,[(12.0,.0,3.4,-133),(11.2,.4,4.2,-133),(18.9,1.7,9.0,-121),(17.0,.0,6.4,-121)],33,20,-2.4,peak=.3,curve=1.2,fan=(.20,4),deep=.75,belly=1.0))
    lay('lower',flap(43,[(14.4,.0,4.0,-95),(13.6,.9,5.0,-95),(20.6,1.8,9.4,-83),(18.7,.0,7.0,-83)],35,20,2.0,peak=.7,curve=1.1,fan=(-.24,5),deep=.8,belly=1.0))
    lay('upper',flap(44,[(11.8,.0,3.2,-103),(11.1,.3,4.0,-103),(16.5,2.4,8.4,-91),(14.9,.1,5.8,-91)],33,18,-2.0,curve=1.0,fan=(.20,4),deep=.7,belly=1.0))
    lay('side',flap(45,[(11.8,.0,3.0,-70),(11.1,.4,3.8,-70),(17.7,2.4,7.6,-60),(15.9,.0,5.2,-60)],31,19,1.7,curve=1.1,fan=(-.22,4),deep=.7,belly=1.1))
    lay('front',flap(46,[(12.0,.0,4.4,-37),(11.1,1.0,5.6,-38),(19.5,2.9,7.4,-23),(17.4,.0,5.2,-23)],35,24,1.3,curve=1.5,fan=(-.30,4),deep=.75,belly=1.1))
    return out
PIECES=dict(layers=layers,pouf=lambda:dict(pouf=pouf()),right=lambda:dict(right=sleeve(5)),left=lambda:dict(left=sleeve(8)))
def cut(name):
    t=time.time();q=PIECES[name]();print(name,{k:v.shape for k,v in q.items()},'%.1fs'%(time.time()-t),flush=True);return q
if __name__=='__main__':
    names=sys.argv[1:] or list(PIECES);store=dict(np.load(STORE)) if STORE.exists() else {}
    with ProcessPoolExecutor(4) as pool:
        for q in pool.map(cut,names):store.update({k:v.astype('float32') for k,v in q.items()})
    np.savez_compressed(STORE,**store)
