"""Soft surfaces, the body and its hands."""
import numpy as np
from numpy import sin,cos,pi
from ..core import Mesh,grid,tube,join,unit,TAU
from . import measures as M
def ease(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def bell(x,w):return np.exp(-(np.asarray(x)/w)**2)
def curve(points,n,closed=False):
    """A round curve through points of any dimension, spaced by length (centripetal Catmull and Rom)."""
    p=np.asarray(points,float);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);out=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3];t=[0.];
        for u,v in((a,b),(b,c),(c,d)):t.append(t[-1]+max(1e-6,np.linalg.norm(v-u)**.5))
        s=np.linspace(t[1],t[2],24,endpoint=i==len(q)-3)[:,None];A=(t[1]-s)/(t[1]-t[0])*a+(s-t[0])/(t[1]-t[0])*b;B=(t[2]-s)/(t[2]-t[1])*b+(s-t[1])/(t[2]-t[1])*c;C=(t[3]-s)/(t[3]-t[2])*c+(s-t[2])/(t[3]-t[2])*d
        P=(t[2]-s)/(t[2]-t[0])*A+(s-t[0])/(t[2]-t[0])*B;Q=(t[3]-s)/(t[3]-t[1])*B+(s-t[1])/(t[3]-t[1])*C;out.append((t[2]-s)/(t[2]-t[1])*P+(s-t[1])/(t[2]-t[1])*Q)
    w=np.vstack(out);l=np.r_[0,np.linalg.norm(np.diff(w,axis=0),axis=1).cumsum()];k=np.linspace(0,l[-1],n);return np.stack([np.interp(k,l,w[:,i]) for i in range(w.shape[1])],1)
def table(rows,y,smooth=True):
    """Columns of a table of heights, read at y by monotone steps."""
    r=np.asarray(rows,float);x=r[:,0];y=np.asarray(y,float);h=np.diff(x);d=np.diff(r[:,1:],axis=0)/h[:,None];m=np.zeros_like(r[:,1:]);m[0],m[-1]=d[0],d[-1];s=d[:-1]*d[1:];m[1:-1]=np.where(s<=0,0,2*s/np.where(s<=0,1,d[:-1]+d[1:]))
    q=np.clip(y,x[0],x[-1]);i=np.clip(np.searchsorted(x,q,'right')-1,0,len(h)-1);f=((q-x[i])/h[i])[...,None];H=h[i][...,None];v=r[:,1:];g=1-f
    return np.moveaxis(v[i]*(1+2*f)*g*g+m[i]*H*f*g*g+v[i+1]*f*f*(3-2*f)-m[i+1]*H*f*f*g,-1,0)
def normals(p,closed=False,toward=None):
    p=np.asarray(p,float);a=np.gradient(p,axis=0);b=np.gradient(p,axis=1)
    if closed:b[:,0]=b[:,-1]=(p[:,1]-p[:,-2])*.5
    n=np.cross(a,b);l=np.linalg.norm(n,axis=-1);bad=l<1e-9
    if bad.any():
        for _ in range(3):n=np.where(bad[...,None],np.roll(n,1,0)+np.roll(n,-1,0),n);bad=np.linalg.norm(n,axis=-1)<1e-9
    n=unit(n);c=p.mean((0,1)) if toward is None else np.asarray(toward,float)
    return n if ((p-c)*n).sum()>0 else -n
def sheet(p,v=.5,u=None,n=None,closed=False,toward=None):
    """Points as rows and columns to a mesh whose faces look where the normals do. v, u: places in the texture."""
    p=np.asarray(p,float);h,w=p.shape[:2];n=normals(p,closed,toward) if n is None else np.broadcast_to(n,p.shape);u=np.linspace(.02,.98,w)[None] if u is None else u
    m=np.concatenate([p,np.clip(np.broadcast_to(u,(h,w)),.01,.99)[...,None],np.clip(np.broadcast_to(v,(h,w)),.01,.99)[...,None],unit(n)],-1).reshape(-1,8);a=np.arange(h*w).reshape(h,w)[:-1,:-1].ravel();q=np.stack((a,a+w,a+w+1,a+1),1);f=m[q];g=np.cross(f[:,2,:3]-f[:,0,:3],f[:,3,:3]-f[:,1,:3])
    if (g*f[:,:,5:].sum(1)).sum()<0:q=q[:,::-1]
    return Mesh(m,q[np.linalg.norm(g,axis=1)>2e-9])
def rod(p,r,sides=8,flat=1.,v=.55,closed=False,up=None,u=None):
    """A round or flat rod along points, closed at both ends. up: direction of its thin side."""
    p=np.asarray(p,float);t=np.gradient(p,axis=0)
    if closed:t[0]=t[-1]=p[1]-p[-2]
    t=unit(t);r=np.interp(np.linspace(0,1,len(p)),np.linspace(0,1,np.size(r)),np.atleast_1d(r))
    if up is None:
        s=np.eye(3)[np.argmin(abs(t[0]))];F=[]
        for k in t:s=unit(s-(s@k)*k);F.append(s)
        o=np.array(F)
    else:o=np.broadcast_to(np.asarray(up,float),p.shape);o=unit(o-t*(o*t).sum(-1,keepdims=True))
    e=np.cross(t,o)
    if closed and up is None:
        turn=np.arctan2((o[-1]*e[0]).sum(),(o[-1]*o[0]).sum());a=-np.linspace(0,1,len(p))[:,None]*turn;o,e=o*cos(a)-e*sin(a)*-1*0+e*sin(a),e*cos(a)-o*sin(a)
    a=np.linspace(0,TAU,sides+1);g=p[:,None]+r[:,None,None]*(cos(a)[None,:,None]*e[:,None]+flat*sin(a)[None,:,None]*o[:,None]);n=cos(a)[None,:,None]*e[:,None]*flat+sin(a)[None,:,None]*o[:,None]
    if not closed:
        g=np.concatenate([p[None,:1]*np.ones((1,sides+1,1))+(g[:1]-p[:1,None])*.02,g,p[None,-1:]*np.ones((1,sides+1,1))+(g[-1:]-p[-1:,None])*.02]);n=np.concatenate([n[:1]*.3-t[:1,None],n,n[-1:]*.3+t[-1:,None]])
    return sheet(g,np.asarray(v) if np.ndim(v)==0 else np.asarray(v)[:,None],n=unit(n),closed=True)
def ball(c,r,segments=12,rings=8,v=.5):
    a,b=np.meshgrid(np.linspace(0,TAU,segments+1),np.linspace(-pi/2+.02,pi/2-.02,rings+1));n=np.stack([cos(b)*sin(a),sin(b),-cos(b)*cos(a)],-1);return sheet(np.asarray(c)+n*np.asarray(r),v+.3*-n[...,1],n=unit(n/np.asarray(r)))
def oval(a,w,f,b,p):
    """Section of a body. a: 0 in front, a quarter at her left. p: 2 is an ellipse, more is squarer."""
    s,c=sin(a),cos(a);e=2/np.asarray(p,float);return np.sign(s)*abs(s)**e*w,-np.sign(c)*abs(c)**e*np.where(c>0,f,b)

# ---------------------------------------------------------------- trunk: height, half width, front, back, squareness, middle in z
NECK=[(-2.6,.63,.56,.74,2.0,.44),(-1.6,.62,.58,.72,2.0,.37),(-.75,.62,.60,.72,2.0,.30),(-.05,.68,.65,.78,2.0,.24),(.32,.86,.76,.92,2.0,.20),(.62,1.34,.94,1.12,2.05,.16)]
TRUNK=NECK+[(.86,2.20,1.10,1.32,2.1,.13),(1.10,2.86,1.24,1.46,2.2,.10),(1.6,2.92,1.42,1.60,2.3,.08),(2.3,2.66,1.62,1.68,2.35,.06),(3.1,2.42,1.74,1.62,2.35,.02),(3.9,2.24,1.66,1.48,2.3,-.02),(4.8,1.99,1.44,1.30,2.25,-.04),
    (5.7,1.72,1.24,1.14,2.2,-.02),(6.35,1.64,1.18,1.12,2.15,.02),(7.0,1.72,1.24,1.24,2.15,.06),(7.9,2.08,1.36,1.52,2.2,.10),(8.9,2.50,1.46,1.86,2.3,.12),(9.8,2.72,1.46,1.98,2.35,.12),(10.6,2.74,1.40,1.84,2.35,.10),(11.3,2.60,1.30,1.60,2.4,.08)]
def trunk(a,y,off=0.,chest=1.):
    """A point of her neck, torso and hips, off pixels outside the skin."""
    a,y,off=np.broadcast_arrays(np.asarray(a,float),np.asarray(y,float),np.asarray(off,float));w,f,b,p,m=table(TRUNK,y);x,z=oval(a,w+off,f+off,b+off,p)
    # Shoulders slope down from the neck, collar bones, breast, spine and shoulder blades.
    front=np.clip(cos(a)*1.6,0,1);ax=abs(x);up=0
    d=chest*.74*np.exp(-((ax-1.06)/.84)**2-((y-3.10)/np.where(y<3.10,1.25,.80))**2)*front
    d+=front*(.10*bell(y-.98+.10*np.clip((ax-.4)/2,0,1),.13)*ease((ax-.30)/.3)*ease((2.6-ax)/.5)-.07*bell(y-1.24,.16)*ease((ax-.5)/.4)*ease((2.3-ax)/.6)-.13*bell(ax,.24)*bell(y-.86,.22))
    # The two strands of the throat run from behind the ears to the pit of the neck.
    d+=front*.055*bell(ax-(.50-.40*np.clip((y+1.4)/2.2,0,1)),.13)*ease((y+2.0)/.5)*ease((.75-y)/.2)
    back_=np.clip(-cos(a)*1.6,0,1);d+=back_*(.10*bell(ax-1.25,.55)*bell(y-2.4,.8)-.12*bell(ax,.26)*bell(y-4.8,3.0))
    return np.stack([x,y,z+m-d*np.where(cos(a)>0,1,-1)],-1)
def body(low=11.3):
    y=np.r_[np.linspace(-2.6,.4,16),np.linspace(.5,1.6,16)[0:],np.linspace(1.75,5,24),np.linspace(5.2,11.3,28)];y=y[y<=low+1e-6];a=np.linspace(0,TAU,81)
    p=trunk(a[None],y[:,None]);v=light(p,True)
    # The chin throws one clear shadow on the throat, deeper on her left, and the collar bones carry the light.
    k=np.clip(cos(a),0,1)[None];edge=-.62+.46*k**1.5+.10*sin(a)[None];v=v-.40*ease((edge-y[:,None])/.22+.5)-.10*(1-k)*ease((.6-y[:,None])/.8);yield 'skin',sheet(p,np.clip(v,.05,.97),closed=True)
def light(p,closed=False,base=.88,deep=2.4):
    """Skin: nearly even, with lavender where the form turns in."""
    from .cloth import fold
    return np.clip(base+deep*(fold(p,0.5,1.,closed,3)-.5),.30,.97)
def fitted(off=.05,low=11.25):
    """A plain dark suit for looking at her proportions without the gown."""
    y=np.linspace(0,1,60)[:,None];a=np.linspace(0,TAU,97)[None];top=2.15-.95*ease((abs(sin(a))-.30)/.6)-.25*(1-ease((cos(a)+.4)/.7));h=top+(low-top)*y;p=trunk(a,h,off);yield 'suit',sheet(p,.5,closed=True)

# ---------------------------------------------------------------- arms and hands
ARM=[(.55,.10),(.60,.30),(.72,.48),(.95,.62),(1.35,.68),(2.0,.66),(3.2,.575),(4.6,.52),(5.6,.485),(6.3,.47),(6.8,.485),(7.6,.50),(8.6,.445),(9.8,.35),(10.6,.292),(11.05,.282),(11.35,.30)]
def short(y):
    """Arms are drawn on a slightly longer scale than they are worn."""
    return M.SHOULDER+(y-M.SHOULDER)*M.REACH
def arm(side,off=0.,top=.55,low=11.35,n=44,columns=24):
    y=np.linspace(top,low,n)[:,None];a=np.linspace(0,TAU,columns+1)[None];r=table(ARM,y)[0]+off
    # The forearm is broad from the side at the elbow and flat at the wrist.
    f=ease((y-7)/3.6);return np.stack([side*(M.AXIS+(r*(1-.16*f))*sin(a)),short(y)+0*a,-r*(1+.10*f)*cos(a)],-1)
FINGERS=dict(fore=(12.42,-.33,1.46,.128,-.05),middle=(12.50,-.10,1.62,.133,-.012),ring=(12.45,.125,1.50,.126,.03),little=(12.30,.325,1.18,.108,.085))
REST=dict(fore=(.10,.16,.10),middle=(.20,.28,.16),ring=(.26,.36,.20),little=(.22,.34,.18))
def finger(start,length,bend,spread,side,r,n=26,sides=12,parts=(.45,.31,.24)):
    """Three joints with soft knuckles that taper to a narrow tip."""
    p=[np.array(start,float)];g=0
    for part,b in zip(parts,bend):g+=b;p.append(p[-1]+length*part*np.array([-side*sin(g),cos(g)*cos(spread),cos(g)*sin(spread)]))
    q=curve(p,n);t=np.linspace(0,1,n);w=r*(1-.40*t**1.25)*(1+.075*bell(t-.45,.045)+.06*bell(t-.76,.035)-.05*bell(t-.24,.10)-.04*bell(t-.61,.06))*np.sqrt(np.clip(1-((t-.93)/.075).clip(0,1)**2*.97,0,1));return q,w
def hand(side,rest=REST):
    """Palm, four fingers and a thumb. The nails are long almonds."""
    cx=side*M.AXIS;out=[];nails=[];y=np.linspace(11.0,12.62,20)[:,None];a=np.linspace(0,TAU,29)[None]
    w,t,mid=table([(11.0,.300,.250,0),(11.25,.300,.225,0),(11.6,.355,.205,-.005),(12.0,.435,.195,-.01),(12.35,.455,.165,0),(12.55,.425,.13,.01),(12.62,.36,.06,.01)],y);s,c=sin(a),cos(a);back=ease(s*1.5+.5)
    x=np.sign(s)*abs(s)**.85*t;z=-np.sign(c)*abs(c)**.9*w+mid
    for h,k,_,_,_ in FINGERS.values():x=x+.055*bell(y-h+.05,.12)*bell(z-k,.085)*back+.020*bell(z-k*.9,.05)*back*ease((y-11.5)/.5)*ease((12.4-y)/.3)
    x=x-(.05*bell(y-12.0,.3)*bell(z,.2)-.06*bell(y-11.75,.35)*bell(z+.26,.18))*(1-back);q=np.stack([cx+side*x,y+0*a,z],-1);out.append(sheet(q,light(q,True),closed=True))
    for k,(h,z0,l,r,spread) in FINGERS.items():
        q,w=finger((cx,h-.20,z0),l+.2,rest[k],spread,side,r);out.append(rod(q,w,10,.92,.88-.16*np.r_[0,bell(np.linspace(0,1,26)-.45,.03)+bell(np.linspace(0,1,26)-.76,.025),0]));nails.append(nail(q,w,side))
    q=curve([(cx-side*.02,11.45,-.20),(cx-side*.10,11.85,-.46),(cx-side*.20,12.34,-.60),(cx-side*.27,12.86,-.61)],26);t=np.linspace(0,1,26);w=(.185-.075*t)*(1+.10*bell(t-.62,.06)-.05*bell(t-.8,.06))*np.sqrt(np.clip(1-((t-.93)/.075).clip(0,1)**2*.97,0,1));out.append(rod(q,w,10,.92,.88));nails.append(nail(q,w,side,thumb=True))
    for n,m in(('skin',join(out)),('nail',join(nails))):m.vertices[:,1]=short(m.vertices[:,1]);yield n,m
def nail(q,w,side,thumb=False):
    """An almond on the back of the last joint, a little longer than the finger."""
    n=len(q);i=int(n*.83);d=unit(q[-1]-q[-5]);o=np.array([side*1.,0,-.0]) if not thumb else np.array([side*.55,0,-.85]);o=unit(o-d*(o@d));e=np.cross(d,o);r=w[i];c=q[i]+o*r*.80;t=np.linspace(0,1,10)[:,None,None];k=np.linspace(-1,1,7)[None,:,None];L=(np.linalg.norm(q[-1]-q[i])+.20);wide=r*.86*np.interp(t,[0,.15,.55,.85,1],[.72,.98,.92,.52,.05])
    p=c+d*t*L+e*k*wide+o*(-.40*r*k*k*np.sqrt(np.clip(wide/r,0,1))+.05*r*sin(pi*t)-.32*r*np.maximum(0,t-.45)*1.2);a=sheet(p,.40+.5*bell(t[...,0]-.35,.2)*(1-abs(k[...,0]+.2)),n=unit(o+e*k*.6));b=sheet(p-o*.012,.2,n=-unit(o+e*k*.6)+0*p);return join([a,b])
LEGS=[(9.9,1.38),(11.2,1.36),(13.0,1.12),(15.0,.82),(16.0,.68),(16.6,.66),(17.6,.70),(18.6,.70),(20.0,.52),(21.4,.35),(22.2,.31),(22.7,.33)]
def leg(side):
    y=np.linspace(9.9,22.7,52)[:,None];a=np.linspace(0,TAU,29)[None];r=table(LEGS,y)[0];x=side*(np.interp(y,[9.9,12,16.3,22.7],[1.30,1.22,.98,.80])+r*sin(a));z=.10-r*cos(a)*np.where(cos(a)>0,1.0,1.06)+.16*bell(y-18.4,1.8)*(cos(a)<0)*r-.10*bell(y-14,2.2)-.0
    return sheet(np.stack([x,y+0*a,z],-1),.5,closed=True)
def foot(side,heel=1.15):
    """A foot standing on its toes, as in a high shoe."""
    q=curve([(0,22.55,.15),(0,22.95,-.02),(0,23.30,-.62),(0,23.72,-1.35),(0,23.82,-1.95)],20);w=np.interp(np.linspace(0,1,20),[0,.2,.45,.7,.9,1],[.33,.36,.35,.40,.30,.05]);m=[rod(q,w,12,.62,.5,up=(0,-1,-.4))];k=curve([(0,22.7,.28),(0,23.0,.36),(0,23.18,.34)],8);m.append(rod(k,[.30,.30,.16],10));g=join(m);g.vertices[:,0]+=side*.80;return g
def bend(m,side,out=.13,elbow=.30,forward=.10):
    """Arm as an idle pose holds it, for pictures. The game bends the straight arm itself."""
    v=m.vertices.copy();s=np.array([side*M.AXIS,M.SHOULDER,0.]);e=np.array([side*M.AXIS,M.ELBOW,0.]);f=ease((v[:,1]-M.ELBOW+.55)/1.1)
    def turn(p,axis,a):
        c,q=cos(a),sin(a);x,y,z=p[:,0],p[:,1],p[:,2]
        return np.stack([x,c*y-q*z,q*y+c*z],1) if axis==0 else np.stack([c*x-q*y,q*x+c*y,z],1)
    a=-np.asarray(elbow)*f;w=np.asarray(-side*0.0);q=turn(v[:,:3]-e,0,a);inward=side*.10*f;q=turn(q,2,inward);v[:,:3]=q+e;n=turn(turn(v[:,5:],0,a),2,inward)
    g=ease((v[:,1]-.4)/1.6);ang=-side*out*g;fw=-forward*g;v[:,:3]=turn(turn(v[:,:3]-s,0,fw),2,ang)+s;v[:,5:]=turn(turn(n,0,fw),2,ang);return Mesh(v,m.faces)
