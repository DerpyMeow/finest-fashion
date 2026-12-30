"""Hair and headpiece. Her hair is drawn up from the brow into one tall vault that leans back, like the vault of a chapel: swelling panes of hair between ribs of gold.
Behind it a long fall runs down her back, and two slim lengths lie before the shoulders."""
import numpy as np
from numpy import sin,cos,pi
from ..core import join,unit,TAU
from . import measures as M
from .form import ease,bell,curve,sheet,rod,ball,table
from .cloth import polish,facet
from .head import place,surface
RIBS=np.radians([33.,82.,132.])
def line_at(t):
    """The hairline, for a direction t: 0 in front, pi behind. A soft point over the brow, back over the temples, in front of the ears and round the nape."""
    return table(list(zip([0,.10,.26,.50,.80,1.05,1.28,1.55,1.9,2.5,pi],[5.35,5.0,4.35,4.2,5.4,7.2,8.7,9.4,11.2,14.2,14.8])),abs(np.asarray(t,float)))[0]
def root(t,off=.25):
    off=np.asarray(off)[...,None] if np.ndim(off) else off
    x,Y,z=surface(np.asarray(t,float),line_at(t));p=np.stack([x,Y,z],-1);return p+unit(np.stack([x,0*x,z],-1))*off
# Rings of the vault: height in model pixels, half width, front, back, middle in z.
VAULT=[(-3.9,1.32,1.42,1.70,.30),(-4.8,1.58,1.34,1.95,.62),(-5.8,1.82,1.18,2.05,1.25),(-6.8,1.86,1.02,1.80,2.10),(-7.7,1.58,.86,1.35,3.05),(-8.45,1.00,.60,.80,4.00),(-8.95,.42,.28,.34,4.72),(-9.2,.07,.06,.06,5.15)]
def swell(t):
    """Between two ribs the hair stands out, under a rib it is drawn in."""
    a=abs(np.asarray(t,float));e=np.r_[-RIBS[0],RIBS,2*pi-RIBS[-1]];d=np.min([abs(a-r) for r in e],0);return .80+.26*np.sqrt(np.clip(1-(1-np.clip(d/.42,0,1))**2,0,1))
rise_up=np.array([.15,-1.5])
def stream(t,off=0.,n=46,turn=.0,stop=1.):
    """One strand line from the hairline over the vault to its point."""
    t=float(t);r=root(np.array([t]))[0];p0=place(r);k=1.;P=[p0];N=unit(np.array([sin(t),-.25,-cos(t)]))
    R=np.array(VAULT)
    # The root lies flat on the head and rises with it before the hair leaves the scalp.
    x,Y,z=surface(np.array([t,t]),line_at(np.array([t,t]))+rise_up);h=place(np.stack([x,Y,z],-1));P=[h[0]-N*.02,h[1]+N*.05]
    for i,(y,w,f,b,z) in enumerate(R):
        if y>P[1][1]-.35:continue
        u=t+turn*ease(i/7);g=swell(u) if i<7 else 1.;P.append([w*g*sin(u),y,z-(f if cos(u)>0 else b)*g*cos(u)])
    q=curve(P,n*2);q=q[:max(8,int(len(q)*stop))];q=curve(q[::3],n);tan=unit(np.gradient(q,axis=0));o=unit(q-np.stack([0*q[:,0],q[:,1],np.interp(-q[:,1],-R[::-1,0][::-1],R[:,4])],1));o=unit(o-tan*(o*tan).sum(-1,keepdims=True));return q+o*off,o
def lock(q,o,w,thick=.42,light=.5,gloss=((.30,.10,.30),),seed=0,sides=9,groove=.10):
    """A lock with a vaulted back and two grooves that ends in a point. gloss: place, width and strength of its sheen."""
    q=np.asarray(q,float);n=len(q);s=np.linspace(0,1,n);t=unit(np.gradient(q,axis=0));o=np.broadcast_to(np.asarray(o,float),q.shape);o=unit(o-t*(o*t).sum(-1,keepdims=True));e=np.cross(t,o);W=np.interp(s,np.linspace(0,1,np.size(w)),np.atleast_1d(w))
    a=np.linspace(-1,1,sides);z=np.sqrt(1-abs(a)**2.4)*(1-groove*(1+cos(TAU*1.5*a+seed))*.5)-.12;z=np.r_[z,-.30,-.30,z[0]];b=np.r_[a,.62,-.62,a[0]];p=q[:,None]+W[:,None,None]*(b[None,:,None]*e[:,None]+(z*thick)[None,:,None]*o[:,None])
    v=light+.20*(z-.35)[None]*1.0+sum(k*np.exp(-((s-c+.02*sin(5*a_mean(b)+seed))/d)**2)[:,None]*np.clip(z+.2,0,1)[None] for c,d,k in gloss)-.22*(1-ease(s/.10))[:,None];u=np.tile((b+1)/2,(n,1));nn=unit(b[None,:,None]*e[:,None]*.9+(z+.25)[None,:,None]*o[:,None]);return sheet(p,v,u,n=nn,closed=True)
def a_mean(b):return 0.
def vault():
    """A dark closed body, and three depths of locks over it."""
    t=np.linspace(-pi,pi,97);Q=np.array([stream(x,-.03,40)[0] for x in t]).transpose(1,0,2);yield 'under',sheet(Q[::-1],.45+.25*np.linspace(0,1,40)[::-1,None],closed=True)
    r=np.random.default_rng(5);out=[];deep=[]
    edges=[-pi,-RIBS[2],-RIBS[1],-RIBS[0],RIBS[0],RIBS[1],RIBS[2],pi]
    for k in range(7):
        a,b=edges[k],edges[k+1];m=max(5,int(round((b-a)/.125)))
        for i in range(m):
            f=(i+.5)/m;x=a+(b-a)*(.04+.92*f);edge=1-abs(2*f-1);q,o=stream(x,.02+.05*edge+r.uniform(0,.05),44,turn=(.5-f)*.16+r.uniform(-.04,.04),stop=r.uniform(.90,1.));w=(b-a)/m*1.45*(.92+.2*r.random());sh=(.50+.04*r.normal(),.10,.30*edge+.06)
            out.append(lock(q,o,w*np.array([.30 if abs(x)<1.2 else .06,.95,1.25,1.55,1.55,1.2,.66,.16]),.34,.30+.20*edge+.04*r.normal(),(sh,(.20,.05,.12)),i))
    # A few narrow locks cross the others and break the rhythm.
    for i in range(16):
        x=r.uniform(-2.9,2.9);q,o=stream(x,.13,40,turn=r.uniform(-.35,.35),stop=r.uniform(.75,.97));out.append(lock(q,o,np.array([.03,.09,.13,.12,.08,.01]),.6,.46,((.45,.12,.28),),i,7))
    yield 'hair',join(out)
def fall():
    """The long fall: from the back of the vault out over the gap of the collar and down to the hips."""
    r=np.random.default_rng(8);out=[];deep=[];n=54
    for layer,(m,w0,back,low) in enumerate(((9,.46,.0,9.6),(10,.36,.22,8.6),(7,.24,.40,7.4))):
        for i in range(m):
            f=(i+.5)/m*2-1;j=r.uniform(-1,1);x0=1.25*f;x1=1.05*f;x2=1.62*f+.1*j;x3=1.18*f+.25*j;x4=.55*f+.35*j;end=low+2.6*(1-abs(f))+.9*j
            P=[[x0,-4.6,1.55-.55*f*f],[x0*1.08,-3.6,2.10-.70*f*f+back],[x1*1.1,-1.9,2.15-.45*f*f+back],[x1*1.05,.1,2.75-.2*f*f+back],[x2*.90,2.0,3.05-.15*f*f+back],[x2,4.3,2.65+back-.15*f*f],[x2*.98,6.4,2.55+back],[x3,(6.4+end)/2+.4,2.95+back+.2*j],[x4,end,3.0+back+.35*j]]
            q=curve(P,n);s=np.linspace(0,1,n);q[:,0]+=.15*sin(TAU*1.7*s+1.2*f+layer)*ease(s*2);q[:,2]+=.13*sin(TAU*1.3*s+layer)*s;o=unit(np.stack([.35*f+0*s,-.05+0*s,1+0*s],1));(deep if layer==0 else out).append(lock(q,o,w0*np.array([.55,1,1.1,1.05,1.1,1.08,.95,.62,.10]),.42,.42+.05*r.normal(),((.13,.04,.26),(.42,.07,.22),(.66,.05,.12)),i))
    yield 'under',join(deep);yield 'hair',join(out)
def lengths():
    """Two slim lengths that leave the vault at the temples, pass before the ears and lie on the breast."""
    out=[]
    for side in(-1,1):
        for i,(dx,w,end) in enumerate(((0,.165,4.3),(.15,.10,3.2),(-.13,.085,3.7))):
            P=[[1.12,-3.55,-.55],[1.27+.4*dx,-3.0,-.62],[1.20+.5*dx,-2.0,-.55],[1.02+dx,-.6,-.62],[1.10+dx,.7,-1.05],[1.30+dx,2.0,-1.95],[1.36+dx,3.2,-2.42],[1.22+dx*.4,end,-2.30]];q=curve(np.array(P)*[side,1,1],46);s=np.linspace(0,1,46);q[:,0]+=side*(.05+.07*s)*sin(TAU*1.7*s+i*.8);out.append(lock(q,unit(np.array([side*.45,0,-1.])),w*np.array([.5,1,1.05,1,1.05,1.1,.8,.08]),.55,.44,((.12,.05,.22),(.45,.08,.28)),i,7))
    yield 'hair',join(out)
def headpiece():
    """Ribs of gold carry the vault. They rise from one band that dips to a point on the brow and meet above it in a slender spire with a garnet."""
    out=[];gems=[]
    for s in(-1,1):
        for k,a in enumerate(RIBS):
            q,o=stream(s*a,.10,70);q,o=q[9:],o[9:];w=np.array([.085,.105,.10,.085,.06,.035])*(1.15-.12*k);out.append(rod(q,w,8,1.7,.5,up=o));e=np.cross(unit(np.gradient(q,axis=0)),o)
            for d in(-1,1):out.append(rod(q[3:-4]+e[3:-4]*d*(w.max()*1.5)-o[3:-4]*.05,[.03,.035,.02],5))
    # The band follows the hairline.
    t=np.linspace(-1.22,1.22,121);r=root(t,1.02+.35*ease((abs(t)-.55)/.5));r[:,1]+=-.18+.75*np.exp(-(t/.085)**2);b=place(r);o=unit(np.stack([sin(t),0*t-.15,-cos(t)],1));out.append(rod(b,.070,8,.75,up=o));out.append(rod(b+[0,-.16,0]-o*.02,.035,5))
    for i in range(6,115,6):
        if abs(t[i])>.13:out.append(ball(b[i]+o[i]*.035+[0,-.08,0],.045,8,5))
    p=b[60]+np.array([0,.02,-.04]);out.append(rod(curve([p,p+[0,.09,-.01],p+[0,.17,.01]],8),[.045,.03,.02],6));gems.append(drop(p+[0,.29,.02],.066,.135))
    # Spire: a narrow lancet of gold, open in the middle, that leans with the vault.
    A=np.array([0,-8.98,4.80]);u=unit(np.array([0,-.62,1.]))
    for s in(-1,1):
        k=np.linspace(0,1,26);q=A+u*(k*2.5)[:,None]+np.array([1.,0,0])*(s*.28*np.sin(pi*k)**.8*(1-.25*k))[:,None];out.append(rod(q,[.06,.075,.06,.03],7))
    out.append(rod(A+u*np.array([[2.35],[2.65],[2.95]]),[.05,.04,.008],7));out+=[ball(A+u*2.52,.085,10,6)];gems.append(drop(A+u*1.35,.13,.38,u));out.append(rod(A+u*np.array([[-.1],[.5],[.95]]),[.09,.05,.03],7));out.append(rod(A+u*np.array([[1.75],[2.1],[2.48]]),[.02,.03,.04],7))
    k=np.linspace(0,TAU,25);out.append(rod(A-u*.35+np.stack([.40*cos(k),.40*sin(k)*u[2],-.40*sin(k)*u[1]],1),.05,7,closed=True))
    yield 'gold',polish(join(out));yield 'garnet',facet(join(gems))
def drop(c,w,h,axis=(0,-1.,0)):
    """A stone cut like a drop."""
    u=unit(np.asarray(axis,float));s=np.linspace(-1,1,13);r=w*np.sqrt(np.clip(1-s**2,0,1))*np.where(s>0,1-.45*s,1);r[-1]=r[0]=.004;return rod(np.asarray(c)+u*(s*h)[:,None],r,10)
def earrings():
    """A small crescent at the lobe, a long blade below it and a garnet at its end."""
    out=[];g=[]
    for s in(-1,1):
        e=place(np.array([s*6.62,15.75,-.62]));k=np.linspace(-2.2,2.2,22);q=e+np.stack([0*k,.20+.20*cos(k)*1.0,.20*sin(k)],1);out.append(rod(q,.045*np.sqrt(np.clip(1-(k/2.3)**2,.05,1))*1.6,7));out.append(ball(e,.05,8,5));q=curve([e+[0,.40,0],e+[0,.95,0],e+[0,1.55,0]],12);out.append(rod(q,[.022,.062,.028],6,.45,up=(s*1.,0,0)));g.append(drop(e+[0,1.76,0],.075,.17));out.append(ball(e+[0,1.98,0],.028,8,5))
    yield 'gold',polish(join(out));yield 'garnet',facet(join(g))
