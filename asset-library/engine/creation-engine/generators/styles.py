"""Fifty hairstyles for any character. Every one has a silhouette of its own: they differ in cut, parting, volume and in how the hair is held, never only in color.

All of them share this kit. Hair grows from the parting or the hairline, lies on the rounded head and then hangs, stands or is gathered.
One cloth holds two tones side by side, so a style needs a single small picture. What lies on the scalp belongs to the head, long lengths to the hair bone.
Model pixels, Y down, -Z forward, angles in degrees round the head: 0 in front, 90 at her left, 180 behind."""
import numpy as np
from numpy import sin,cos,pi
from .core import TAU,Mesh,grid,unit,path,orb
from .materials import rgb
from .atelier import onhead,ease,bell,grainy
from .tailor import braid as plaited_
MID=np.array([0,-4.55,.25]);HALF=np.array([4.32,4.62,4.22])

# ------------------------------------------------------------------ picture
def textile(kind,color='#ffffff',res=504,deep='#404040',lit='#ffffff',shadow=None,seed=0,style='straight'):
    """Left half: the hair in the light. Right half: the same hair one tone deeper. x runs across a lock, y from root to tip."""
    h=res//2;y,x=np.mgrid[:res,:h];x=x/h;y=y/res;X=x*TAU;Y=y*TAU;_,g=grainy(res,417+seed);g=g[:,:h];C,D,L=rgb(color),rgb(deep),rgb(lit)
    def half(down):
        if style=='coil':
            # Tight coils: every strand winds, so light breaks into many small arcs.
            a=X+.55*sin(TAU*15*y+2*sin(X));f=.13*cos(6*a+2*sin(TAU*7.5*y))+.09*cos(TAU*30*y+3*a)+.05*cos(17*a);b=np.clip(.50+.24*cos(2*a)+1.5*f,0,1.15);s=.42*np.clip(cos(TAU*15*y+2*a)*cos(3*a),0,1)**2
        elif style=='rope':
            a=X+TAU*2*y;f=.05*cos(9*a)+.04*cos(21*a)+.03*cos(TAU*40*y+2*X);b=np.clip(.46+.40*cos(a)+2.2*f,0,1.15);s=.45*np.clip(cos(a-.4),0,1)**3
        else:
            a=X+.07*sin(3*Y+X);f=.050*cos(8*a+.5*sin(2*Y))+.038*cos(19*a+sin(Y))+.027*cos(37*a+.6*Y)+.014*cos(61*a);b=np.clip(.36+.60*(.5+.5*cos(2*a+.35*sin(2*Y)))+2.4*f,0,1.2)
            s=sum(w*bell(y-q-.022*sin(2*a+q*9),z) for q,z,w in((.13,.055,.85),(.37,.060,.70),(.62,.055,.6),(.84,.045,.4)))*(.30+.35*(.5+.5*cos(2*a))+.12*cos(13*a))
        c=C+(D-C)*down;i=D*(1-.25*down)+(c-D*(1-.25*down))*b[...,None];i=i+(L-i)*np.clip(s*(1-.45*down),0,.75)[...,None];return i*(1+.02*g)[...,None]
    i=np.concatenate([half(0.),half(.55)],1);return np.dstack((i,np.full((res,h*2),255))).clip(0,255).astype('uint8')

# ------------------------------------------------------------------ strands
def tone(m,t):v=m.vertices;v[:,3]=.022+.456*np.clip(v[:,3],0,1)+.5*t;v[:,4]=.01+.98*np.clip(v[:,4],0,1);return 'hair',m
def normal(p):
    """Away from the head, and below it away from the spine."""
    p=np.asarray(p,float);d=(p-MID)/HALF;h=unit(np.sign(d)*abs(d)**2.6/HALF+1e-9);f=unit(np.stack([p[...,0],0*p[...,0]-.02,p[...,2]-.3],-1)+1e-9);k=ease((p[...,1]+3.4)/2.6)[...,None];return unit(h*(1-k)+f*k)
def strand(q,w,t=0,flat=.30,sides=7,out=None,blunt=False,polish=.42,twist=0.):
    """A lock along finished points. It lies flat on whatever is under it and is closed at its end."""
    q=np.asarray(q,float);tan=unit(np.gradient(q,axis=0));o=normal(q) if out is None else np.broadcast_to(unit(np.asarray(out,float)),q.shape);o=unit(o-tan*(o*tan).sum(-1,keepdims=True));e=np.cross(tan,o)
    if twist:b=twist*ease(np.linspace(0,1,len(q)))[:,None];e,o=e*cos(b)+o*sin(b),o*cos(b)-e*sin(b)
    W=np.interp(np.linspace(0,1,len(q)),np.linspace(0,1,np.size(w)),np.atleast_1d(w))
    if blunt:q=np.vstack([q,q[-1]+tan[-1]*.05]);e=np.vstack([e,e[-1]]);o=np.vstack([o,o[-1]]);W=np.r_[W,W[-1]*.04]
    a=np.linspace(0,TAU,sides+1)[None];r=q[:,None]+W[:,None,None]*(cos(a)[...,None]*e[:,None]+flat*sin(a)[...,None]*o[:,None]);m=grid(r,True,True);v=m.vertices;d=(r-q[:,None]).reshape(-1,3)
    if (v[:,5:]*d).sum()<0:v[:,5:]*=-1;m.faces=m.faces[:,::-1]
    v[:,5:]=unit(v[:,5:]*(1-polish)+polish*unit(d+1e-9));return tone(m,t)
POINT=(.35,.80,1.,1.06,1.06,1.04,1.01,.96,.84,.56,.05);BLUNT=(.35,.80,1.,1.04,1.04,1.02,1.,.98,.96);SOFT=(.30,.75,1.,1.05,1.05,1.02,.97,.88,.70,.42,.05)
def hug(pts,w,t=0,lift=.10,n=20,shape=SOFT,flat=.28,start=0.,**k):
    """A lock that stays on the head all the way. pts: rough places, they are laid on the head."""
    q=path(np.asarray(pts,float),n);s=np.linspace(0,1,n);return strand(onhead(q,(start+lift*np.minimum(1,s*4))[:,None]),np.array(shape)*w,t,flat,**k)
def rope(q,r,t=0,turns=1.1,strands=2,deep=.24,sides=7,per=5,tip=.35,start=.7,n=None):
    """A twist or a thin plait: one cord whose surface winds. turns: windings for each pixel of length."""
    q=np.asarray(q,float);L=np.linalg.norm(np.diff(path(q,60),axis=0),axis=1).sum();n=n or int(max(12,L*turns*per));q=path(q,n);s=np.linspace(0,1,n)[:,None];tan=unit(np.gradient(q,axis=0));o=normal(q);o=unit(o-tan*(o*tan).sum(-1,keepdims=True));e=np.cross(tan,o)
    a=np.linspace(0,TAU,sides+1)[None];R=r*np.interp(s,[0,.02,.07,.9,.985,1],[.02,start,1,.9,tip,.02])*(1+deep*cos(strands*a-TAU*turns*L*s));p=q[:,None]+R[...,None]*(cos(a)[...,None]*e[:,None]+sin(a)[...,None]*o[:,None]);m=grid(p,True,True);d=(p-q[:,None]).reshape(-1,3)
    if (m.vertices[:,5:]*d).sum()<0:m.vertices[:,5:]*=-1;m.faces=m.faces[:,::-1]
    m.vertices[:,4]=np.repeat((s[:,0]*max(1,round(L/6)))%1.,sides+1)*0+np.repeat(s[:,0],sides+1);return tone(m,t)
def coil(q,r,w,turns,t=0,n=None,sides=5,grow=(.5,1,1,.7),phase=0.,flat=.75):
    """A curl that winds like a spring round its path."""
    n=n or int(turns*9+4);q=path(np.asarray(q,float),n);s=np.linspace(0,1,n);tan=unit(np.gradient(q,axis=0));o=normal(q);o=unit(o-tan*(o*tan).sum(-1,keepdims=True));e=np.cross(tan,o);b=TAU*turns*s+phase;R=r*np.interp(s,np.linspace(0,1,len(grow)),grow);c=q+(R*cos(b))[:,None]*e+(R*sin(b))[:,None]*o
    return strand(c,np.interp(s,[0,.08,.8,1],[.5,1,.9,.08])*w,t,flat,sides,out=None if turns<1 else (c-q)[len(q)//2]+1e-6)
def spring(q,r,w,turns,t=0,phase=0.,sides=5,start=.0,grow=None,n=None):
    """A ringlet: a flat lock wound round an axis, always facing outwards."""
    n=n or int(turns*12+8);q=path(np.asarray(q,float),n);s=np.linspace(0,1,n);tan=unit(np.gradient(q,axis=0));o=normal(q);o=unit(o-tan*(o*tan).sum(-1,keepdims=True));e=np.cross(tan,o);b=TAU*turns*np.clip((s-start)/(1-start),0,1)+phase;k=ease((s-start)/.18);R=r*k*(np.interp(s,np.linspace(0,1,len(grow)),grow) if grow is not None else 1-.45*ease((s-.8)/.2))
    f=(cos(b))[:,None]*e+(sin(b))[:,None]*o;c=q+R[:,None]*f;ax=unit(f*k[:,None]+o*(1-k)[:,None]+1e-6);tan=unit(np.gradient(c,axis=0));ax=unit(ax-tan*(ax*tan).sum(-1,keepdims=True));h=np.cross(tan,ax);W=np.interp(s,[0,.08,.82,.95,1],[.5,1,1,.6,.04])*w;a=np.linspace(0,TAU,sides+1)[None]
    p=c[:,None]+W[:,None,None]*(cos(a)[...,None]*h[:,None]+.42*sin(a)[...,None]*ax[:,None]);m=grid(p,True,True);d=(p-c[:,None]).reshape(-1,3)
    if (m.vertices[:,5:]*d).sum()<0:m.vertices[:,5:]*=-1;m.faces=m.faces[:,::-1]
    m.vertices[:,5:]=unit(m.vertices[:,5:]*.6+.4*unit(d+1e-9));return tone(m,t)
def plait(q,w,t=(0,1,0),count=6,out=None,n=60,sides=6,ends=(.6,.35),flat=.62):
    if out is not None and np.ndim(out)==2 and len(out)!=n:out=path(np.asarray(out,float),n)
    for m,p in plaited_(np.asarray(q,float),w,[str(i) for i in t],count,out,n,sides,flat,ends):yield tone(p,int(m))
def ball(c,size,t=1,seg=12,rings=8):return tone(orb(c,size,seg,rings),t)
def tie(c,o,r,w=.16):
    """Hair wound round the place where a tail begins."""
    o=unit(np.asarray(o,float));e=unit(np.cross(o,[.3,1.,.2]));d=np.cross(o,e);a=np.linspace(0,TAU,17)
    for k in(-1,0,1):yield strand(np.asarray(c)+o*(k*w*1.25)+r*(cos(a)[:,None]*e+sin(a)[:,None]*d),[w],1,.8,5,out=None)

# ------------------------------------------------------------------ on the head
def line(a):
    """The hairline."""
    t=abs(((np.asarray(a,float)+180)%360)-180);return np.interp(t,[0,25,43,58,70,81,93,106,126,155,180],[-7.05,-6.85,-6.3,-5.5,-4.6,-3.9,-3.45,-2.2,-1.1,-.65,-.55])
def at(a,y):
    """A rough place beside the head at an angle."""
    b=np.radians(a);return np.stack(np.broadcast_arrays(4.6*sin(b),np.asarray(y,float),.25-4.5*cos(b)),-1)
def cap(t=1,off=-.10,low=0.,rows=13,cols=60,bump=0.,brow=.30):
    """The ground: a closed layer of combed hair over the whole scalp. Whatever lies above it, no gap ever shows skin."""
    a=np.linspace(0,360,cols+1);k=np.linspace(0,1,rows)[:,None];b=np.radians(a);l=line(a)+low+brow*ease((cos(b)-.15)/.45);y=l+(-9.17-l)*k**.8;r=np.sqrt(np.clip(1-ease((k-.55)/.45)**1.2,0,1))*np.ones_like(l)
    p=onhead(np.stack([4.32*sin(b)*np.maximum(r,.004),y,.25-4.22*cos(b)*np.maximum(r,.004)],-1),(off+bump*sin(b*24)*(1-k))[...,None]+0.);m=grid(p,True);v=m.vertices
    if (v[:,5:]*normal(v[:,:3])).sum()<0:v[:,5:]*=-1;m.faces=m.faces[:,::-1]
    v[:,3]=np.tile(abs((np.linspace(0,14,cols+1)%2)-1),rows);v[:,4]=1-v[:,4];return tone(m,t)
def hang(root,a,y1,w,t=0,lay=0,vol=0.,wave=0.,length=6.,phase=0.,end='',tip=None,n=26,curl=0.,turn=3.,sides=7,flat=.30,lift=.10,narrow=0.,front=None,free=-3.9,lean_=0.,bow=1.,seat=0.):
    """A lock from its root over the head, down past the ear and on to y1, in one sweep.
    vol: how far it stands off, wave and length: soft waves, curl and turn: a spiral, end: 'in' or 'out'. front: whether it falls before the shoulder."""
    s=1 if a>=0 else -1;b=abs(a);front=b<86 if front is None else front;root=np.asarray(root,float);W=at(a,free);h=np.linspace(0,1,9)[:,None];g=root*(1-h)+W*h
    # Over the top it follows the head, however low its way starts.
    mid=np.linalg.norm((g-MID)/HALF,axis=1,keepdims=True);g=g+np.array([0,-1.,0])*np.clip(.55-mid,0,1)*6;H=onhead(g,(lift+.17*lay)*np.minimum(1,h*3)**.7+vol*bow*.6*sin(pi*np.clip(h*.62,0,1)))
    if y1>free+.4:
        y=np.linspace(free,y1,10)[1:];k=ease((y+2.0)/3.0)*(1 if not front else ease((y1+.9)/1.4));x0,z0=H[-1,0],H[-1,2];f=np.clip((y-free)/max(1e-6,y1-free),0,1)
        if front:x1=s*(3.55+.75*(b-55)/35);z1=-3.95-.25*(b<70)
        else:x1=np.clip(abs(x0)*1.06,0,4.75+.5*vol)*np.sign(x0)*(1-narrow);z1=.35+4.75*np.sqrt(1-min(.80,(x1/5.3)**2))
        X=x0+(x1-x0)*k;Z=z0+(z1-z0)*k+(0 if front else .55*ease((y-1)/8));r=1+((vol*.24)*bell(y+1.2-1.8*(y1>3),4.5)+.05*lay)*ease((y-free+.4)/3.4);F=np.stack([X*r+lean_*ease(f),y,.3+(Z-.3)*r],1);q=np.vstack([H,F])
    else:
        q=H.copy();q[:,1]+=(y1-free)*ease(np.linspace(0,1,9))
        q[:]=onhead(q,((lift+.17*lay)*np.minimum(1,h*3)**.7+vol*.6*sin(pi*np.clip(h*.62,0,1))+vol*.35*h))
    c=path(q,max(n,12));y=c[:,1];o=normal(c);tan=unit(np.gradient(c,axis=0));e=np.cross(tan,o);u=np.linspace(0,1,len(c));top=max(-6.8,min(-4.,y1-6))
    if wave:g=wave*ease((y-top)/3.6);B=TAU*(y-top)/length+phase;c=c+e*(g*sin(B))[:,None]+o*(.45*g*cos(B))[:,None]
    if end:
        z=ease((u-.80)/.20)**1.3;m=(1. if end=='out' else -.85)*(.95+.35*w);c=c+o*(m*z)[:,None]+np.array([0,-1.,0])*(.45*abs(m)*z**2)[:,None]
    W=np.array(tip if tip is not None else POINT)*w
    if curl:
        st=float(np.interp(-4.4+seat,np.maximum.accumulate(y),u));return spring(c,curl,w,turn,t,phase,sides=sides,start=min(st,.8))
    return strand(c,W,t,flat,sides,blunt=tip is BLUNT)
def rooted(p,z):return np.array([p,-9.2,z])
def curtain(p,ends,w,lay=0,t=0,z=(-3.2,3.2),jitter=None,seed=0,**k):
    """Locks from the whole length of a parting to a list of (angle, end). They fan out from it without crossing."""
    r=np.random.default_rng(seed)
    # Hair that is not cut blunt ends a little unevenly.
    if jitter is None:jitter=0. if k.get('tip') is BLUNT or max(e for _,e in ends)<1 else .42
    for i,(a,y1) in enumerate(ends):
        f=abs(a)/180;zz=z[0]+(z[1]-z[0])*np.clip((f-.28)/.72,0,1)**.9;s=1 if a>=0 else -1
        kk=dict(k)
        for x in('phase','turn'):
            if callable(kk.get(x)):kk[x]=kk[x](i)
        yield hang(rooted(p+s*.10*(f<.95),zz),a,y1+jitter*r.uniform(-1,1),w*(1+.10*r.uniform(-1,1)),(t+i)%2 if t<2 else t-2,lay,**kk)
def spreads(lo,hi,n,f):return [(a,float(f(abs(a)))) for a in np.linspace(lo,hi,n)]
def both(lo,hi,n,f):return spreads(-hi,-lo,n,f)+spreads(lo,hi,n,f)
def blunt(y=-4.45,n=9,w=.62,wide=3.55,arch=.25,t=0,lay=0,root=-1.6,part=0.):
    """A straight fringe, cut level above the brows."""
    for k in(1,0):
        X=np.linspace(-wide,wide,n+k)
        for i,x in enumerate(X):
            e=y+arch*(abs(x)/wide)**2.5-.10*k;q=np.array([[part+x*.30,-9.2,root],[part*.6+x*.62,-9.1,-2.6],[x*.88,-8.1,-3.9],[x*.98,-6.6,-4.2],[x,e,-4.2-.0*k]]);q=onhead(path(q,18),(.05+.13*(1-k)+.10*lay)*np.minimum(1,np.linspace(0,1,18)*3)[:,None]);yield strand(q,np.array(BLUNT)*w*(1.08 if k else 1),(i+k+t)%2,.26,6,blunt=True)
def sweep(p,x1,y1,n=6,w=.70,t=0,lift=.16,drop=1.1,z0=-3.0,point=True,start=0.):
    """Hair laid from a parting at p across the brow to the temple at x1. Each lock lies a little lower than the one before."""
    s=1 if x1>p else -1
    for i in range(n):
        f=i/max(1,n-1);q=np.array([[p+.05*s,-9.15,z0+2.4*f],[p+(x1-p)*(.30+.04*f),-8.75+.05*f,-3.35+1.5*f],[p+(x1-p)*(.62+.10*f),-7.55-.9*f,-4.1+1.3*f],[p+(x1-p)*(.90+.05*f),-6.2-.9*f,-4.0+1.7*f],[x1,y1-drop*f,-3.4+2.0*f],[x1+.12*s,y1+.9-drop*f,-2.7+2.1*f]]);yield hug(q,w*(1-.05*f),(i+t)%2,lift+.10*(1-f),22,SOFT if point else BLUNT,start=start)
def gather(T,rows=((0,.0),),w=.72,n=15,lift=.12,lay=0,t=0,lo=0,hi=180,bend=0.,over=-9.3,low=0.,end=.55):
    """Hair drawn from the hairline on all sides to one place at the back or on top."""
    T=np.asarray(T,float)
    for k in(1,0):
        for i,a in enumerate(np.linspace(lo,hi,n+k)):
            for s in((1,) if a in(0,180) else(-1,1)):
                A=at(s*a,line(a)+.12+low);h=np.linspace(0,1,7)[:,None];q=A*(1-h)+T*h;c=ease((70-a)/40)
                # Over the brow the way leads across the crown.
                q=q+c*np.array([0,1.,0])*(np.minimum(0,over-q[:,1:2]))*sin(pi*h)**.8*ease((T[1]+9.3)/2.5);m=np.linalg.norm((q-MID)/HALF,axis=1,keepdims=True);q=q+unit(A-MID)*np.clip(.6-m,0,1)*5
                q[:,1]+=bend*sin(pi*h[:,0])*(a>60);u=np.linspace(0,1,20)[:,None];yield strand(onhead(path(q,20),(.02+(lift+.13*(1-k)+.10*lay)*np.minimum(1,u*4)*(1-.3*u))),np.array([.30,.72,.98,1.02,.96,.80,end])*w*(1.1 if k else 1),(i+k+t)%2,.26,6)
def bun(c,o,R=1.7,turns=2.6,w=None,t=0,high=.85,core=True):
    """A coil of hair wound to a dome."""
    o=unit(np.asarray(o,float));e=unit(np.cross(o,[.2,1.,.3]) if abs(o[1])<.9 else np.cross(o,[1.,0,.2]));d=np.cross(o,e);c=np.asarray(c,float);w=w or R*.36;n=int(turns*18);s=np.linspace(0,1,n);b=TAU*turns*s;r=(R-w*.7)*(1-s)**.75+.05;h=high*R*(.12+.88*s**.8)
    if core:yield ball(c+o*R*.25,[R*.86]*3,1,14,8)
    q=c+(r*cos(b))[:,None]*e+(r*sin(b))[:,None]*d+h[:,None]*o;yield strand(q,np.interp(s,[0,.06,.8,1],[.3,1,.95,.35])*w,t,.72,8,out=None if False else o)
def tail(T,o,y1,n=12,R=.55,w=.62,out_=2.2,spread=1.6,wave=0.,length=6.,end='',tip=None,curl=0.,turn=3.,lean_=0.,back=5.6,seed=0,phase=.8,rise=.6,x1=0.,sides=7,m=26):
    """A tail of locks: it leaves the head along o, bends over and falls."""
    T=np.asarray(T,float);o=unit(np.asarray(o,float));e=unit(np.cross(o,[0,1.,.01]) if abs(o[1])<.95 else np.array([1.,0,0]));d=np.cross(o,e);r=np.random.default_rng(seed)
    for lay in(1,0):
        for i in range(n-3*lay):
            b=TAU*(i+.5*lay)/(n-3*lay);k=(.55 if lay else 1.);P=T+(e*cos(b)+d*sin(b))*R*k*.8;up=o*out_*(1+.12*sin(b*2))+np.array([0,-1.,0])*rise*(1+.5*sin(b)*(1 if d[1]<0 else -1));X=x1+cos(b)*spread*k*(1 if e[0]>0 else -1);Z=back+sin(b)*.62*spread*k*(1 if d[2]>0 else -1)*.8;e1=y1+r.uniform(-.7,.7)-.5*lay
            f=np.linspace(0,1,8)[1:];y0=min((P+up)[1]+1.2,e1-1.5);q=np.vstack([P,P+up*.55,P+up+np.array([0,.25,0]),np.stack([(P+up)[0]+(X-(P+up)[0])*ease(f*1.3)+lean_*f,y0+(e1-y0)*f,(P+up)[2]+(Z-(P+up)[2])*ease(f*1.4)],1)]);c=path(q,m);u=np.linspace(0,1,m)
            if wave:g=wave*ease((u-.12)/.3);B=TAU*(c[:,1])/length+phase;c=c+np.stack([g*sin(B),0*u,.4*g*cos(B)],1)
            ox=unit(c-np.stack([0*u+x1*u+T[0]*(1-u)+lean_*u,c[:,1],np.interp(u,[0,.3,1],[T[2],back,back])-.8],1)+1e-6)
            if curl:yield spring(c,curl,w,turn,(i+lay)%2,TAU*r.random(),sides=sides,start=.12)
            else:
                if end:z=ease((u-.80)/.20);c=c+ox*(z*(1. if end=='out' else -.9))[:,None]+[0,-.4,0]*(z**2)[:,None]
                yield strand(c,np.array(tip if tip is not None else (.45,.9,1.05,1.1,1.1,1.05,1.,.9,.72,.42,.03))*w,(i+lay)%2,.36,sides,out=ox,blunt=tip is BLUNT)
def strandout(q,w,t,o,**k):return strand(q,w,t,out=o,**k)
def cloud(size,count=250,seed=0,r=.42,w=.17,turns=1.7,face=-6.35,low=-.9,center=(0,-5.0,.55),t=0,power=2.4,skip=None,reach=.95,sides=4,squash=0.):
    """Coiled hair that stands free of the head in a rounded mass. size: half widths. The ground below the curls is closed."""
    c=np.asarray(center,float);S=np.asarray(size,float);rng=np.random.default_rng(seed);i=np.arange(count*2)+.5;v=1-2*i/(count*2);b=i*2.399963;D=np.stack([np.sqrt(1-v*v)*sin(b),v,-np.sqrt(1-v*v)*cos(b)],1)
    def place(D,off=0.):
        k=(abs(D/(S+(off[...,None] if np.ndim(off) else off)))**power).sum(-1,keepdims=True)**(-1/power);return c+D*k
    def free(p):
        # The face and what lies under the jaw stay open.
        f=(p[...,2]<-2.2)&(p[...,1]>face)&(abs(p[...,0])<4.15);return ~(f|(p[...,1]>low+.9*(p[...,2]>2.5)))&(True if skip is None else ~skip(p))
    a=np.linspace(0,TAU,57);h=np.linspace(0,1,17)[:,None];deg=np.degrees(a);lo=np.where(abs(((deg+180)%360)-180)<52,face-.15,np.interp(abs(((deg+180)%360)-180),[52,70,95,180],[face+.9,low-1.9,low-.35,low-.1]));ang=np.linspace(0,1,17)
    e=np.clip((lo-c[1])/S[1],-.97,.97);ph=np.arcsin(e)[None]+(-pi/2+.02-np.arcsin(e)[None])*h;g=np.stack([cos(ph)*sin(a),sin(ph),-cos(ph)*cos(a)],-1);u=np.sin(9*a+7*ph)*np.cos(11*ph-4*a);p=place(g,-.42+.10*u);inner=onhead(p[:1]*[.98,1,.98],-.25);p=np.concatenate([inner,p]);m=grid(p,True)
    if (m.vertices[:,5:]*(m.vertices[:,:3]-c)).sum()<0:m.vertices[:,5:]*=-1;m.faces=m.faces[:,::-1]
    m.vertices[:,3]=np.tile(abs((np.linspace(0,10,57)%2)-1),18);m.vertices[:,4]=abs((m.vertices[:,4]*4%2)-1);yield tone(m,1)
    P=place(D);ok=free(P);n=0
    for d,p in zip(D[ok],P[ok]):
        o=unit((p-c)/S**2);e=unit(np.cross(o,[.1,1.,.2]));f=np.cross(o,e);j=rng.uniform(-1,1,4);ax=unit(e*j[0]+f*j[1]+o*.55*reach);b0=p-o*.55-ax*r*.9;L=r*(2.0+.6*j[2]);s=np.linspace(0,1,int(turns*7)+3);B=TAU*turns*s+j[3]*3;x=unit(np.cross(ax,[.3,.2,1.]));y=np.cross(ax,x);rr=r*(1+.22*j[2])*(1-.35*s)
        q=b0+ax*(L*s)[:,None]+x*(rr*cos(B))[:,None]+y*(rr*sin(B))[:,None];yield strand(q,np.interp(s,[0,.15,.8,1],[.5,1,.9,.10])*w*(1+.15*j[0]),(n+t)%2 if n%3 else 0,.70,sides,out=o);n+=1

# ------------------------------------------------------------------ the fifty
STYLES={}
def style(key,name,color,deep,lit,tex='straight'):
    def wrap(f):STYLES[key]=dict(name=name,color=color,deep=deep,lit=lit,tex=tex,make=f);return f
    return wrap
def chain(*g):
    for x in g:
        if isinstance(x,tuple):yield x
        else:yield from x
def wisp(pts,w,t=0,**k):q=path(np.asarray(pts,float),16);return strand(q,np.array(POINT)*w,t,.35,6,**k)
def mirrored(parts):
    for m,p in parts:v=p.vertices.copy();v[:,[0,5]]*=-1;yield m,Mesh(v,p.faces[:,::-1].copy())
def slick(p=0.,a0=30,a1=180,n=11,y=-4.2,w=.80,lay=0,lift=.0,t=0,z=(-3.4,3.3)):
    """Combed flat from the parting down to the ears and the nape, for hair that goes on elsewhere."""
    yield from curtain(p,both(a0,a1-3,n,lambda a:max(y,line(a)+.0)),w,lay,t,z,lift=lift,tip=SOFT,n=16)

# ---- fifteen that hang long and loose
@style('hime','Court Lady Straight Cut','#2a2224','#120d0f','#6a5a5e')
def _():
    f=lambda a:9.8
    return dict(head=lambda:chain(cap(),blunt(-4.55,10,.60),slick(0,40,180,9,-4.6)),fringe=lambda:(hang((s*1.4,-9.1,-1.8+.8*i),s*(60+9*i),-.75,.62,i%2,1,front=True,tip=BLUNT,narrow=0) for s in(-1,1) for i in range(3)),hair=lambda:chain(curtain(0,both(90,180,8,f),.98,0,1,tip=BLUNT),curtain(0,both(96,176,7,f),.95,1,0,tip=BLUNT)))
@style('glass','Long Centre-Parted Sheen','#4b3022','#23140d','#9a6c4e')
def _():
    f=lambda a:12.6-2.2*((180-a)/90)**2
    return dict(head=lambda:chain(cap(),slick(0,48,180,10,-3.6,.85)),fringe=lambda:curtain(0,both(74,92,2,lambda a:-3.3),.7,1,0,tip=SOFT),hair=lambda:chain(curtain(0,both(92,180,8,f),1.0,0,1,n=30),curtain(0,both(98,177,8,lambda a:f(a)-.8),.95,1,0,n=30),curtain(0,both(120,165,3,lambda a:f(a)-2.),.6,2,1,n=30)))
@style('oneside','Screen Waves over One Shoulder','#c79a5b','#7d5527','#f3dcaa')
def _():
    def over():
        # Everything is brought round the nape to her left and falls before the shoulder.
        for i in range(9):
            f=i/8;yield strand(onpath([[-1.9,-9.2,-1.5+4*f],[-3.6,-8.0,.2+3*f],[-3.4,-5.0,2.2+1.8*f],[-1.2,-2.4+.3*f,4.4+.2*f],[2.6,-1.3+.4*f,3.9],[4.9,.2,1.2+.4*f],[4.8-.2*f,2.6,-2.6-.5*f],[4.3-1.1*f,5.4,-3.9],[3.9-1.0*f,8.0-1.2*abs(f-.5),-3.95]],40,.5,3.6),np.array(POINT)*.92,i%2,.34)
    return dict(head=lambda:chain(cap(),slick(-1.9,38,180,10,-3.9,.85),sweep(-1.9,4.15,-4.4,7,.80,lift=.35,drop=.6)),fringe=lambda:(hang((-1.7,-9.2,-3.0+.8*i),a,y,.95,i%2,i%2,vol=.9,wave=.62,length=4.6,phase=.9,front=True,n=34) for i,(a,y) in enumerate(((62,6.6),(70,7.8),(78,7.4),(85,6.2),(74,5.0),(66,4.0)))),hair=over)
def onpath(pts,n=34,wave=.0,length=5.,phase=0.,hold=.42):
    """Rough points, laid on the head for the first part of the way and free after it."""
    q=path(np.asarray(pts,float),n);u=np.linspace(0,1,n);k=ease((u-hold)/.14)[:,None];h=onhead(q,.16);d=np.linalg.norm((q-MID)/HALF,axis=1,keepdims=True);c=h*(1-k)+q*k
    if wave:o=normal(c);tan=unit(np.gradient(c,axis=0));e=np.cross(tan,o);L=np.r_[0,np.linalg.norm(np.diff(c,axis=0),axis=1).cumsum()];g=wave*ease((u-.62)/.2);B=TAU*L/length+phase;c=c+e*(g*sin(B))[:,None]+o*(.5*g*cos(B))[:,None]
    return c
@style('feather','Feathered Layers with a Curtain Fringe','#a9713f','#5d3718','#e5b97f')
def _():
    fr=lambda:(hug([[s*.1,-9.2,-2.6],[s*1.5,-8.3,-4.2],[s*2.7,-6.6,-4.3],[s*3.7,-5.0,-4.0],[s*(4.5+.1*i),-3.7+.5*i,-3.0],[s*(5.1+.15*i),-3.0+.6*i,-2.0]],.62-.05*i,i%2,.22+.12*i,22,POINT) for s in(-1,1) for i in range(3))
    return dict(head=lambda:chain(cap(),slick(0,50,180,9,-4.2),fr()),fringe=lambda:chain(curtain(0,both(66,84,3,lambda a:1.2),.72,1,0,vol=.7,end='out',front=True),curtain(0,both(72,84,2,lambda a:-1.0),.62,2,1,vol=.9,end='out')),hair=lambda:chain(curtain(0,both(90,180,8,lambda a:8.6),.95,0,1,vol=.3,end='out'),curtain(0,both(94,176,7,lambda a:5.2),.85,1,0,vol=.7,end='out'),curtain(0,both(92,168,6,lambda a:1.6),.75,2,1,vol=.9,end='out')))
@style('siren','Siren Waves','#8e4a2c','#4a1f10','#d98d60')
def _():
    f=lambda a:12.4-2.5*((180-a)/90)**2;w=dict(wave=.62,length=5.6)
    return dict(head=lambda:chain(cap(),slick(.7,50,180,9,-4.2)),fringe=lambda:curtain(.7,both(60,84,4,lambda a:7.6-.10*(84-a)),.72,1,0,vol=.35,front=True,phase=lambda i:.5,n=36,**w),hair=lambda:chain(curtain(.7,both(90,180,9,f),1.05,0,1,vol=.35,n=38,**w),curtain(.7,both(93,176,8,lambda a:f(a)-1.4),.92,1,0,vol=.55,n=38,phase=lambda i:.9,**w),curtain(.7,both(100,160,4,lambda a:f(a)-3.6),.60,2,1,vol=.7,n=34,phase=lambda i:2.2,**w)))
@style('ringlets','Long Ringlet Fall','#6b4128','#34190c','#b98258')
def _():
    return dict(head=lambda:chain(cap(),slick(0,45,180,10,-4.4)),fringe=lambda:curtain(0,both(62,84,3,lambda a:3.0-(84-a)*.05),.72,1,0,curl=.46,turn=2.9,front=True,phase=lambda i:1.3*i,sides=7),hair=lambda:chain(curtain(0,both(90,180,8,lambda a:7.4),.86,0,1,curl=.52,turn=3.7,phase=lambda i:1.9*i,vol=.3,sides=7),curtain(0,both(96,174,7,lambda a:5.6),.82,1,0,curl=.54,turn=3.3,phase=lambda i:2.4*i,vol=.6,sides=7)))
@style('mane','Lioness Coils','#3a241a','#170c08','#7c5540','coil')
def _():
    def side(front):
        r=np.random.default_rng(5)
        for lay,(n,y,w) in enumerate(((10,3.4,.72),(9,2.0,.68),(8,.2,.64),(7,-1.8,.60))):
            for s in(-1,1):
                for i,a in enumerate(np.linspace(66,178,n)):
                    if (a<88)!=front:continue
                    k=.35+.9*np.sin(np.radians(a*.9));yield hang((s*.3,-9.2,-3+6*a/180),s*a,y+r.uniform(-.5,.5),w,(i+lay)%2,lay,vol=.6+.30*lay,curl=.46,turn=3.6+r.uniform(0,1.6),phase=r.uniform(0,6),front=front,sides=5,n=30,seat=-1.4,flat=.6)
    return dict(head=lambda:chain(cap(),cloud((5.5,5.2,5.1),120,3,.44,.20,face=-6.1,low=-2.4,center=(0,-5.0,.55))),fringe=lambda:side(True),hair=lambda:side(False))
@style('boxbraids','Long Box Braids','#2b1d18','#100907','#6d4e40','rope')
def _():
    def b(lo,hi,front):
        r=np.random.default_rng(2)
        for lay,n in((0,9),(1,9)):
            for s in(-1,1):
                for i,a in enumerate(np.linspace(lo,hi,n if not front else 3)):
                    yield roped(rooted(-1.2+s*.15,-3.0+6*a/180),s*(a+5.3*lay),9.0-1.4*lay+r.uniform(-.8,.5)-(2.5 if front else 0),.36,(i+lay)%2,lay,front)
    return dict(head=lambda:chain(cap(),slick(-1.2,50,180,9,-4.4,lift=.0),(rope(onhead(path(np.array([[-1.2+.2*s,-9.2,-3.2+.9*i],[-1.2+s*(1.4+.2*i),-8.6,-3.8+.9*i],[s*(3.0+.2*i),-6.8,-3.7+.9*i],[s*4.2,-4.9+.1*i,-2.7+.8*i]]),16),.20),.32,i%2,.9) for s in(-1,1) for i in range(3))),fringe=lambda:b(66,84,True),hair=lambda:b(92,178,False))
def roped(root,a,y1,r,t,lay,front,turns=.9,strands=3,deep=.20,vol=.25,sides=6,tip=.55):
    """A plait that starts at the parting and hangs like a lock."""
    m,p=hang(root,a,y1,.2,0,lay,vol=vol,front=front,n=24,sides=3);v=p.vertices[:,:3].reshape(-1,4,3);return rope(v[:,:3].mean(1),r,t,turns,strands,deep,sides,4.2,tip)
@style('locs','Half-Tied Long Locs','#4a3124','#20120c','#8d684f','rope')
def _():
    def b(lo,hi,front):
        r=np.random.default_rng(8)
        for lay,n in((0,8),(1,7)):
            for s in(-1,1):
                for i,a in enumerate(np.linspace(lo,hi,n if not front else 2)):yield roped(rooted(s*.3,-3.0+6*a/180),s*(a+4*lay),8.2-1.5*lay+r.uniform(-1.3,.6)-(3 if front else 0),.43,(i+lay)%2,lay,front,.42,2,.13,.35,6,.8)
    T=(0,-6.6,4.75)
    def top():
        for i,a in enumerate(np.linspace(8,96,7)):
            for s in(-1,1):A=at(s*a,line(a)+.1);yield rope(onhead(path(np.array([A,A*[.95,1,.6]+[0,-1.9,.0],[A[0]*.7,-9.0,1.4],[s*.8,-7.8,3.9],[s*.25,-6.7,4.6]]),18),.26+.10*(i%2)),.42,i%2,.42,2,.13,6)
    return dict(head=lambda:chain(cap(),slick(0,95,180,6,-4.4),top(),tie(T,(0,-.2,1),.62,.2)),fringe=lambda:b(76,84,True),hair=lambda:chain(b(92,178,False),(rope(np.array([[0,-6.6,4.8],[x*.5,-6.7,6.0],[x,-5.2,6.5+.2*abs(x)],[x*1.25,-1.5,6.2],[x*1.35,2.2,6.1],[x*1.3,5.2-.6*abs(x),6.0]]),.42,i%2,.42,2,.13,6,tip=.8) for i,x in enumerate((-1.7,-1.0,-.35,.35,1.0,1.7)))))
@style('twistcrown','Rope-Twist Crown with Loose Waves','#b5803f','#6a4117','#ecc78a')
def _():
    def crown_():
        for s in(-1,1):t=np.linspace(0,1,9);b=np.radians(28+150*t);yield rope(onhead(np.stack([s*4.4*sin(b),-7.4+1.5*t-.4*sin(pi*t),.25-4.4*cos(b)],1),.42),.60,0,.42,2,.26,8,start=.3,tip=.8)
    f=lambda a:8.8-1.6*((180-a)/90)**2;w=dict(wave=.55,length=5.0)
    return dict(head=lambda:chain(cap(),slick(0,28,180,12,-4.2),crown_()),fringe=lambda:curtain(0,both(72,84,2,lambda a:2.6),.52,1,0,vol=.3,front=True,phase=lambda i:1.,**w),hair=lambda:chain(curtain(0,both(90,180,8,f),1.,0,1,vol=.25,n=34,**w),curtain(0,both(95,175,7,lambda a:f(a)-1.6),.88,1,0,vol=.45,n=34,phase=lambda i:.8,**w)))
@style('halfknot','Half-Up Top Knot','#d8b27a','#8d6433','#fbe9c4')
def _():
    T=(0,-9.35,1.2)
    return dict(head=lambda:chain(cap(),gather(T,w=.72,n=10,hi=112,over=-9.4),slick(0,100,180,7,-4.2),bun((0,-9.6,1.2),(0,-1,.12),1.75,2.4)),fringe=lambda:(wisp([[s*3.9,-6.3,-3.3],[s*4.4,-5.0,-3.5],[s*4.5,-3.0,-3.5],[s*4.3,-.8,-3.7],[s*4.1,.8,-3.9]],.34,i) for i,s in enumerate((-1,1))),hair=lambda:chain(curtain(0,both(88,180,8,lambda a:7.2),1.,0,1,end='in'),curtain(0,both(94,176,7,lambda a:6.4),.9,1,0,end='in')))
@style('wetback','Slicked-Back Long Hair','#1f1c22','#0a090c','#6e6b7a')
def _():
    def back_():
        for k in(1,0):
            for i,x in enumerate(np.linspace(-3.4,3.4,9+k)):yield hug([[x,line(np.degrees(np.arctan2(x,4)))-.0,-4.1],[x*1.02,-8.7,-2.6],[x*1.05,-9.4,.2],[x*1.05,-8.4,3.2],[x*1.0,-5.6,4.6],[x*.96,-4.0,4.6]],.66,(i+k)%2,.10+.10*(1-k),24,(.3,.9,1,1,1,1,1,1,.9))
    return dict(head=lambda:chain(cap(),back_(),(hug([at(s*a,line(a)),at(s*(a+18),line(a)-.9),at(s*(a+48),-4.6),at(s*(a+66),-3.6)],.62,i%2,.16) for i,a in enumerate((56,68,80,92)) for s in(-1,1))),fringe=lambda:iter(()),hair=lambda:chain(curtain(0,both(108,180,7,lambda a:11.0),.95,0,1,narrow=.28,n=30),curtain(0,both(114,177,6,lambda a:10.2),.85,1,0,narrow=.28,n=30)))
@style('shag','Long Wolf Shag','#574238','#2a1c16','#9d8070')
def _():
    r=np.random.default_rng(4);j=[float(x) for x in r.uniform(-.7,.7,40)]
    fr=lambda:(hug([[x*.25,-9.2,-1.8],[x*.6,-9.0,-3.2],[x*.92,-7.6,-4.2],[x*1.02,-6.0,-4.3],[x*1.08+.2*j[i],-4.45+.5*j[i]+.5*(abs(x)/3.6)**2,-4.1]],.46,i%2,.22+.10*(i%2),18,POINT) for i,x in enumerate(np.linspace(-3.7,3.7,11)))
    return dict(head=lambda:chain(cap(),slick(0,45,180,9,-4.4),fr(),curtain(0,both(60,175,8,lambda a:-3.0),.62,2,0,vol=.9,jitter=.5,n=20)),fringe=lambda:curtain(0,both(62,84,4,lambda a:.6),.42,1,1,vol=.6,jitter=1.3,seed=3,front=True,end='out'),hair=lambda:chain(curtain(0,both(90,180,9,lambda a:8.4),.62,0,1,vol=.3,jitter=1.6,seed=1,wave=.25,length=4.4),curtain(0,both(92,176,9,lambda a:3.8),.55,1,0,vol=.7,jitter=1.6,seed=2,end='out'),curtain(0,both(90,170,8,lambda a:-.4),.50,2,1,vol=1.,jitter=1.,seed=5,end='out')))
@style('pinned','Pinned-Side Spiral Curls','#7a2f2a','#3a100f','#c96f60')
def _():
    rows_=lambda:(rope(onhead(path(np.array([at(38+15*i,line(38+15*i)+.2)+[0,0,0],[4.0-.1*i,-7.3+1.1*i,-1.0+.5*i],[3.8,-6.6+1.1*i,1.8],[2.6,-5.9+1.0*i,3.8]]),18),.20),.44,i%2,.85,3,.2,7) for i in range(4))
    vol=lambda front:(hang(rooted(2.4,-3.0+6*a/180),-a,y-(a<88)*1.5,.50,(i+l)%2,l,vol=.8+.45*l,curl=.58,turn=4.4+.6*l,phase=1.7*i+l,front=front,sides=6,n=44) for l,(y,n) in enumerate(((6.8,11),(4.8,10),(2.4,8))) for i,a in enumerate(np.linspace(58,186,n)) if (a<88)==front)
    return dict(head=lambda:chain(cap(),rows_(),(hug([[2.4,-9.2,z],[1.0,-9.5,z-.2],[-1.8,-9.2,z-.4],[-4.0,-7.0,z-.2],[-4.5,-4.9,z+.2]],.8,i%2,.42,20) for i,z in enumerate(np.linspace(-3.0,3.2,7))),sweep(2.4,-4.2,-4.7,5,.7,lift=.4)),fringe=lambda:vol(True),hair=lambda:chain(vol(False),(hang(rooted(2.4,3.),a,y,.50,i%2,i%2,vol=.4,curl=.55,turn=4.4,phase=2.1*i,front=False,sides=6,n=40) for i,(a,y) in enumerate(((165,6.4),(150,5.8),(136,5.0),(158,4.0))))))
@style('blowout','Rolled Butterfly Blow-Out','#caa06a','#80582a','#f7dfb4')
def _():
    fl=lambda s,a,y,w,t,l,v:hang(rooted(.2*s,-2.6),s*a,y,w,t,l,vol=v,end='out',front=a<88,n=28)
    return dict(head=lambda:chain(cap(),slick(0,48,180,9,-4.2),(hug([[s*.1,-9.3,-2.2],[s*1.4,-9.2,-3.8],[s*3.2,-7.7,-4.1],[s*4.4,-5.8,-3.5],[s*5.2,-4.4,-2.6],[s*5.7,-4.0,-1.4]],.85,i,.55+.3*i,22,(.4,.9,1.1,1.1,1.,.8,.05)) for s in(-1,1) for i in(0,1))),fringe=lambda:(fl(s,a,y,.85,i%2,l,1.2) for s in(-1,1) for i,(a,y,l) in enumerate(((66,-1.4,2),(74,.8,1),(82,2.6,1),(80,4.4,0)))),hair=lambda:chain(curtain(0,both(90,180,8,lambda a:9.4),1.1,0,1,vol=.7,end='in',wave=.35,length=7.),curtain(0,both(92,176,7,lambda a:6.2),1.0,1,0,vol=1.1,end='out',wave=.3,length=7.),curtain(0,both(92,170,6,lambda a:2.6),.95,2,1,vol=1.3,end='out')))

# ---- ten of medium length
@style('lob','Collarbone Blunt Cut','#3b2a26','#1a100e','#84675c')
def _():return dict(head=lambda:chain(cap(),slick(0,48,180,10,-4.2)),fringe=lambda:curtain(0,both(62,85,4,lambda a:.9),.80,1,0,tip=BLUNT,front=True),hair=lambda:chain(curtain(0,both(88,180,9,lambda a:.7),.95,0,1,tip=BLUNT),curtain(0,both(92,177,8,lambda a:.6),.9,1,0,tip=BLUNT)))
@style('pageboy','Page-Boy with a Full Fringe','#d9b987','#95703f','#fdf0d2')
def _():return dict(head=lambda:chain(cap(),blunt(-4.35,9,.68,arch=.5),slick(0,46,180,10,-4.2,.9,1)),fringe=lambda:curtain(0,both(60,85,4,lambda a:-1.0),.85,1,0,vol=.55,end='in'),hair=lambda:chain(curtain(0,both(88,180,8,lambda a:-.4),1.05,0,1,vol=.45,end='in'),curtain(0,both(92,176,8,lambda a:-.6),1.0,1,0,vol=.7,end='in')))
@style('sidewave','Deep-Parted Shoulder Waves','#6e4a33','#362014','#b98d6a')
def _():
    w=dict(wave=.55,length=3.8,n=30)
    return dict(head=lambda:chain(cap(),slick(2.3,45,180,10,-4.2),sweep(2.3,-4.25,-4.3,7,.78,lift=.45,drop=.9)),fringe=lambda:chain((hang(rooted(2.3,-3.0),-a,y,.82,i%2,1,vol=.8,front=True,phase=.6,**w) for i,(a,y) in enumerate(((60,.4),(68,1.4),(76,1.8),(84,1.6)))),(hang(rooted(2.4,-2.6),a,.6,.7,i,1,vol=.2,front=True,**w) for i,a in enumerate((74,84)))),hair=lambda:chain(curtain(2.3,both(88,180,8,lambda a:2.2),1.0,0,1,vol=.4,**w),curtain(2.3,both(92,175,8,lambda a:1.0),.9,1,0,vol=.7,phase=lambda i:.8,**w)))
@style('curlshag','Curly Shag with Curled Fringe','#8f5b34','#4a2a13','#d6a06b')
def _():
    r=np.random.default_rng(9);R=[r.uniform(0,6) for _ in range(60)]
    fr=lambda:(hang((x*.4,-9.2,-1.8),float(np.degrees(np.arctan2(x,4.1))),-4.7+.4*(abs(x)/3)**2+.3*sin(3*i),.40,i%2,1,vol=.55,curl=.40,turn=2.6,phase=R[i],n=26,sides=6,free=-4.9,seat=-2.6) for i,x in enumerate(np.linspace(-3.5,3.5,9)))
    lay=lambda front:(hang(rooted(s*.2,-3+6*a/180),s*a,y+.4*sin(5*i),.44,(i+l)%2,l,vol=.6+.5*l,curl=.52,turn=3.8,phase=R[(i*3+7*l)%60],front=front,sides=6,n=38,seat=-1.4) for l,(y,n) in enumerate(((2.6,10),(.6,9),(-1.8,8))) for i,a in enumerate(np.linspace(62,178,n)) for s in(-1,1) if (a<88)==front)
    return dict(head=lambda:chain(cap(),slick(0,20,180,11,-5.4,.8),fr()),fringe=lambda:lay(True),hair=lambda:lay(False))
@style('twistout','Shoulder Twist-Out','#2d1c15','#100806','#6b4837','coil')
def _():
    r=np.random.default_rng(3)
    P=[(s,l,i,a,y+r.uniform(-.6,.6),r.uniform(0,6)) for l,(y,n) in enumerate(((1.0,10),(-.4,10),(-2.0,9),(-3.8,8))) for i,a in enumerate(np.linspace(60,177,n)) for s in(-1,1)]
    def b(front):
        for s,l,i,a,y,p in P:
            if (a<88)==front:
                m,q=hang(rooted(-1.0+s*.2,-3+6*a/180),s*a,y,.2,0,l,vol=.6+.55*l,front=front,n=18,sides=3);v=q.vertices[:,:3].reshape(-1,4,3)[:,:3].mean(1);yield rope(v,.50,(i+l)%2,.42,2,.30,7,6.5,.4)
    return dict(head=lambda:chain(cap(),slick(-1.0,40,180,10,-4.6),(rope(onhead(path(np.array([[-1.0+.2*s,-9.2,-3+1.3*i],[-1+s*1.6,-9.1,-3.3+1.3*i],[-1*(s<0)*.4+s*(3.1),-7.9,-3.2+1.3*i],[s*4.5,-6.0+.2*i,-2.6+1.3*i]]),16),.50+.2*(i%2)),.50,i%2,.42,2,.3,7) for i in range(5) for s in(-1,1))),fringe=lambda:b(True),hair=lambda:b(False))
@style('bouffant','Bouffant Flip','#a34a2a','#561d0c','#e69a72')
def _():
    top=lambda:(hug([[x*.9,-7.1,-4.0],[x,-9.0,-3.4],[x*1.05,-10.6,-.6],[x*1.02,-10.2,2.6],[x*.95,-7.2,4.9],[x*.95,-4.6,4.9]],.74,(i+k)%2,.75+.12*(1-k)-.45*(abs(x)/3.8)**2,26,(.4,.9,1.05,1.05,1,.9,.6,.05)) for k in(1,0) for i,x in enumerate(np.linspace(-3.6,3.6,9+k)))
    return dict(head=lambda:chain(cap(),slick(0,56,180,9,-4.2),top()),fringe=lambda:curtain(0,both(66,85,3,lambda a:-.9),.80,1,0,vol=.6,end='out'),hair=lambda:chain(curtain(0,both(88,180,8,lambda a:.2),1.0,0,1,vol=.45,end='out'),curtain(0,both(92,176,7,lambda a:-.4),.95,1,0,vol=.75,end='out')))
@style('roundafro','Rounded Cloud Afro','#33211a','#130a07','#765242','coil')
def _():return dict(head=lambda:chain(cap(),cloud((7.5,6.6,6.7),260,1,.56,.25,face=-6.2,low=-.6,center=(0,-6.1,.9),reach=1.1)),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('winged','Winged Mid-Length Sweep','#7b5a45','#3e2a1d','#c7a386')
def _():
    wing=lambda:(hug([[s*.1,-9.3,-3.0+1.0*i],[s*2.0,-9.4,-3.6+1.0*i],[s*4.0,-7.6,-3.3+1.0*i],[s*5.0,-5.6+.5*i,-2.0+1.0*i],[s*5.0,-4.6+.7*i,.0+.9*i],[s*4.5,-4.4+.8*i,2.0+.7*i]],.80,i%2,.62-.08*i,24,(.4,1,1.1,1.1,1,.8,.05)) for i in range(4) for s in(-1,1))
    return dict(head=lambda:chain(cap(),slick(0,48,180,10,-4.2),wing()),fringe=lambda:iter(()),hair=lambda:chain(curtain(0,both(92,180,8,lambda a:3.0),.95,0,1,vol=.3,end='out'),curtain(0,both(95,176,7,lambda a:1.4),.85,1,0,vol=.6,end='out')))
@style('twotwists','Twin-Twist Half-Up Waves','#e0b9a0','#a1705a','#fff0e2')
def _():
    tw=lambda:(rope(onhead(path(np.array([[s*1.2,-8.3,-3.9],[s*2.8,-8.5,-2.6],[s*4.0,-7.6,.0],[s*3.4,-6.9,2.9],[s*.9,-6.3,4.6]]),16),.42-.12*i)+np.array([0,.75*i,0]),.46,i,.6,2,.28,8) for s in(-1,1) for i in(0,1))
    w=dict(wave=.48,length=4.2)
    return dict(head=lambda:chain(cap(),slick(0,30,180,11,-4.2),tw(),tie((0,-6.0,4.8),(0,0,1),.45,.14)),fringe=lambda:curtain(0,both(66,82,2,lambda a:-.6),.40,1,0,vol=.3,front=True,**w),hair=lambda:chain(curtain(0,both(88,180,8,lambda a:4.0),1.0,0,1,vol=.25,**w),curtain(0,both(94,175,7,lambda a:2.8),.86,1,0,vol=.45,phase=lambda i:.9,**w),(hang((x,-6.0,4.7),180-18*x,2.8-.5*abs(x),.55,i%2,2,wave=.4,length=4.2,phase=i) for i,x in enumerate((-.6,0,.6)))))
@style('shortlocs','Shoulder Locs Swept Aside','#5c4030','#2b1a11','#a07c60','rope')
def _():
    r=np.random.default_rng(12);P=[(s,l,i,a,(1.2,.0,-1.6)[l]+r.uniform(-.7,.5)) for l,n in enumerate((9,8,7)) for i,a in enumerate(np.linspace(60,177,n)) for s in(-1,1) if not(s>0 and a<80)]
    b=lambda front:(roped(rooted(1.9+s*.15,-3+6*a/180),s*a,y,.44,(i+l)%2,l,front,.42,2,.13,.35+.35*l,6,.8) for s,l,i,a,y in P if (a<88)==front)
    sw=lambda:(rope(onhead(path(np.array([[1.9,-9.2,-3.0+.9*i],[.2,-9.2,-3.8+.8*i],[-2.2,-8.0,-4.1+.7*i],[-3.9,-6.0-.1*i,-3.6+.7*i],[-4.6,-4.1+.4*i,-2.9+.7*i]]),18),.34+.15*(i%2)),.43,i%2,.42,2,.13,6,tip=.8) for i in range(6))
    return dict(head=lambda:chain(cap(),slick(1.9,48,180,10,-4.4),sw()),fringe=lambda:b(True),hair=lambda:b(False))

# ---- ten short ones
@style('sidepixie','Long-Fringed Pixie','#b98a55','#6d4a22','#f0d3a2')
def _():return dict(head=lambda:chain(cap(),slick(2.0,52,180,12,-3.3,.62,1,.12),slick(2.0,60,178,11,-4.6,.55,2,.16,1),sweep(2.0,-4.1,-3.9,8,.66,lift=.30,drop=1.0),(wisp([[s*4.2,-4.6,-1.9],[s*4.45,-3.6,-2.1],[s*4.4,-2.6,-2.4]],.30,1) for s in(-1,1))),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('spiky','Tousled Crop','#5a4a45','#29201d','#a5928a')
def _():
    r=np.random.default_rng(21)
    def tufts():
        for i in range(170):
            v=(i+.5)/170;b=i*2.39996;y=-9.0+4.6*v;p=at(np.degrees(b),0)*0+np.array([4.3*sin(b)*np.sqrt(min(1,.08+v*1.5)),y,.25-4.2*cos(b)*np.sqrt(min(1,.08+v*1.5))])
            if p[1]>line(np.degrees(b))-.2:continue
            q0=onhead(p[None],.0)[0];o=normal(q0);d=unit(np.array([.55*sin(3*b)+r.uniform(-.5,.5),.75*v-.35,-.55+r.uniform(-.5,.4)]));d=unit(d-o*(d@o)*.9);L=r.uniform(1.5,2.3);u=np.linspace(0,1,8)[:,None];q=q0+d*L*u+o*(.55*sin(pi*u*.62)+.55*u**2);yield strand(q,np.array([.4,.9,1.,.8,.45,.03])*.42,i%2,.34,6,out=o)
    return dict(head=lambda:chain(cap(),slick(0,50,180,12,-3.4,.6,0,.05),tufts()),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('frenchbob','Paris Bob','#241d1f','#0d090a','#6c5d62')
def _():return dict(head=lambda:chain(cap(),blunt(-4.25,10,.60,arch=.35),slick(0,46,180,11,-4.2,.8)),fringe=lambda:curtain(0,both(58,86,5,lambda a:-1.95),.70,1,0,vol=.45,tip=BLUNT,end='in'),hair=lambda:chain(curtain(0,both(88,180,9,lambda a:-1.7),.85,0,1,vol=.35,tip=BLUNT,end='in'),curtain(0,both(91,177,9,lambda a:-1.8),.8,1,0,vol=.5,tip=BLUNT,end='in')))
@style('aline','Swept A-Line Bob','#c9c2c4','#7f7a86','#ffffff')
def _():
    f=lambda a:.9-3.2*np.clip((a-60)/120,0,1)
    return dict(head=lambda:chain(cap(),slick(-1.3,46,180,11,-4.2),sweep(-1.3,4.15,-4.5,5,.7,lift=.25,drop=.7)),fringe=lambda:curtain(-1.3,both(58,86,5,f),.72,1,0,vol=.25,tip=BLUNT,front=True),hair=lambda:chain(curtain(-1.3,both(88,180,9,f),.85,0,1,vol=.45,tip=BLUNT,free=-4.3),curtain(-1.3,both(91,177,9,lambda a:f(a)-.2),.8,1,0,vol=.65,tip=BLUNT,free=-4.3)))
@style('fingerwave','Finger-Waved Crop','#3a2320','#180c0a','#94655c')
def _():
    def fw():
        # Flat waves lie across the head like water. Each ridge is one lock.
        for s,p in((1,1.9),(-1,1.9)):
            for i in range(9):
                z=-3.3+.86*i;x=np.linspace(0,1,24);side=s*4.4;q=np.stack([p+(side-p)*np.minimum(1,x*1.5),-9.2+(6.0+.35*min(i,6))*np.clip(x-.28,0,1)/.72,z+0*x],1);q[:,2]+=.55*sin(TAU*2.6*x+.6)*ease(x/.15)+.8*x*(i<4)-.2*x;h=onhead(q,(.16+.16*abs(sin(TAU*1.3*x+.3)))[:,None]);yield strand(h,np.array([.4,.9,1.,1.,1.,1.,.9,.6,.1])*.66,i%2,.42,7)
    kiss=lambda:(coil([at(s*70,-3.9)+[0,0,0],at(s*66,-3.3),at(s*62,-3.0)],.36,.22,1.3,0,20,6,(1,1,.7,.2)) for s in(-1,1))
    return dict(head=lambda:chain(cap(),slick(1.9,52,180,12,-3.0,.66,0,.05),fw(),kiss()),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('twa','Tapered Short Coils','#2a1a14','#0e0705','#684a3b','coil')
def _():return dict(head=lambda:chain(cap(off=-.02,bump=.03),cloud((4.75,5.25,4.7),230,6,.28,.17,1.4,-6.5,-1.0,(0,-5.0,.35),reach=.7,skip=lambda p:(p[...,1]>-4.2)&(abs(p[...,0])>3.4)&(p[...,2]<.6))),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('curlbob','Round Curled Bob','#9c3f2f','#52190f','#e08a70')
def _():
    r=np.random.default_rng(14);R=[r.uniform(0,6) for _ in range(80)]
    lay=lambda front:(hang(rooted(-1.4+s*.2,-3+6*a/180),s*a,y,.66,(i+l)%2,l,vol=.5+.22*l,curl=.50,turn=2.6,phase=R[(i*5+11*l)%80],front=False,sides=6,n=34,seat=-1.6) for l,(y,n) in enumerate(((-.9,11),(-2.0,10),(-3.3,9),(-4.8,8))) for i,a in enumerate(np.linspace(56,177,n)) for s in(-1,1) if (a<88)==front)
    return dict(head=lambda:chain(cap(),slick(-1.4,36,180,11,-5.0),(hang(rooted(-1.4,-2.6+.5*i),20+13*i,-5.6+.5*i,.52,i%2,1,vol=.45,curl=.40,turn=2.0,phase=1.3*i,n=26,sides=6,free=-5.6,seat=-3) for i in range(5))),fringe=lambda:lay(True),hair=lambda:lay(False))
@style('asym','Asymmetric Tucked Bob','#5b3a5c','#2a162b','#a87fa9')
def _():
    f=lambda a:-3.3 if a>0 else -.2
    L=lambda lo,hi,n,l,t,v:((a,l,(i+t)%2,v) for i,a in enumerate(np.linspace(lo,hi,n)))
    return dict(head=lambda:chain(cap(),slick(2.2,48,180,11,-3.6,.75),sweep(2.2,-4.15,-3.9,7,.74,lift=.35,drop=.7),(hug([at(48+9*i,line(48+9*i)+.1),at(72+9*i,-5.0+.25*i),at(100+6*i,-3.9+.25*i),at(120+5*i,-3.0+.2*i)],.55,i%2,.18,18) for i in range(5))),fringe=lambda:(hang(rooted(2.2,-3),-a,1.1-.03*(86-a),.78,t,l,vol=.4,tip=BLUNT,front=True) for a,l,t,v in L(58,86,5,1,0,0)),hair=lambda:chain((hang(rooted(2.2,3.*(a/180)),-a,-.4-1.9*(a-88)/92,.9,t,l,vol=v,tip=BLUNT,front=False,end='in') for a,l,t,v in(*L(88,180,8,0,1,.3),*L(92,176,8,1,0,.5))),(hang(rooted(2.2,3.*(a/180)),a,-2.2,.8,t,l,vol=v,tip=BLUNT,front=False,end='in') for a,l,t,v in(*L(118,178,5,0,1,.15),*L(122,174,5,1,0,.3)))))
@style('softmullet','Soft Nape-Length Cut','#8d7a6a','#4b3c30','#d8c7b5')
def _():
    r=np.random.default_rng(6);j=[float(x) for x in r.uniform(-.5,.5,30)]
    fr=lambda:(hug([[x*.3,-9.2,-1.4],[x*.7,-9.0,-3.2],[x,-7.6,-4.2],[x*1.04+.3*j[i],-5.3+.5*j[i],-4.2]],.50,i%2,.24+.10*(i%2),16,POINT) for i,x in enumerate(np.linspace(-3.5,3.5,9)))
    return dict(head=lambda:chain(cap(),slick(0,48,180,11,-4.0,.7),fr(),curtain(0,both(56,170,9,lambda a:-4.0),.72,2,0,vol=.35,jitter=.5,n=18)),fringe=lambda:curtain(0,both(64,84,3,lambda a:-2.4),.42,1,1,vol=.3,jitter=.5),hair=lambda:chain(curtain(0,both(112,180,7,lambda a:2.4),.50,0,1,narrow=.15,jitter=1.,seed=3,end='out'),curtain(0,both(100,176,8,lambda a:-1.2),.52,1,0,vol=.3,jitter=.6,seed=4,end='out')))
@style('garconne','Slicked Side-Parted Crop','#1d1a1c','#080708','#7a747c')
def _():return dict(head=lambda:chain(cap(off=.0),slick(2.4,50,180,13,-3.2,.60,0,.08),(hug([[2.4,-9.3,-3.2+.72*i],[.6,-9.6,-3.6+.8*i],[-2.0,-9.1,-3.0+.8*i],[-4.1,-7.0,-2.2+.75*i],[-4.4,-5.0,-1.2+.7*i],[-4.2,-3.8,-.2+.6*i]],.62,i%2,.26+.08*(i%2),22) for i in range(9)),(hug([at(-(52+9*i),line(52+9*i)+.05),at(-(74+8*i),-4.7+.3*i),at(-(98+6*i),-3.6+.3*i)],.42,i%2,.10,14) for i in range(4))),fringe=lambda:iter(()),hair=lambda:iter(()))

# ---- ten that are gathered up
@style('ballet','High Ballet Bun','#4a3328','#22140d','#967562')
def _():
    T=(0,-8.9,2.9);o=(0,-.80,.60);c=np.array([0,-9.25,3.2])
    return dict(head=lambda:chain(cap(),gather(T,w=.70,n=14,lift=.08),bun(c,o,2.15,3.0),tie(c-np.array([0,-.8,.6])*.1,o,1.75,.14)),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('frenchtwist','French Twist','#c08a5a','#744824','#f2cfa3')
def _():
    def roll():
        # One long cone of hair, widest a third of the way up, wound once so that its edge runs up the back a little left of the middle.
        n=15;m=33;t=np.linspace(0,1,n)[:,None];a=np.linspace(0,TAU*1.18,m)[None];R=np.interp(t,[0,.10,.32,.70,.92,1],[.35,1.05,1.42,1.18,.72,.25])*(1-.13*a/TAU)*(1+.030*cos(9*a+5*t));x=.15-.55*t+R*cos(a+.75)*1.0;z=4.55-1.35*ease((t-.62)/.38)+R*sin(a+.75)*.80;y=-1.35-7.55*t+.0*a;p=np.stack([x,y,z],-1);g=grid(p,False,True);c=np.stack([.15-.55*t+0*a,y,4.5-1.35*ease((t-.62)/.38)+0*a],-1)
        if (g.vertices[:,5:]*(p-c).reshape(-1,3)).sum()<0:g.vertices[:,5:]*=-1;g.faces=g.faces[:,::-1]
        # The strands run round the roll, not up it.
        u=g.vertices[:,3].copy();g.vertices[:,3]=abs((np.repeat(t[:,0],m)*9)%2-1);g.vertices[:,4]=np.tile(np.linspace(0,1,m),n);yield tone(g,0)
        e=np.stack([x[:,-1],y[:,-1],z[:,-1]],1);yield strand(e,np.array([.3,.9,1,1,.9,.3])*.24,1,.8,6,out=(-.3,0,1));yield ball((.0,-1.55,4.65),(.55,.42,.42),0);yield ball((-.42,-8.85,3.1),(.55,.40,.55),0)
    side=lambda:(hug([at(s*a,line(a)+.1),at(s*(a+(172-a)*.45),-5.0-1.9*(1-(a-40)/125)+1.6*max(0,(a-110)/60)),[s*1.2-.1,-7.4+5.4*(a-40)/125,4.4],[s*.2-.1,-7.7+5.6*(a-40)/125,4.6]],.80,(i+k)%2,.12+.10*(1-k),22,(.4,.8,1,1,1,1,.9,.8)) for s in(-1,1) for k in(1,0) for i,a in enumerate(np.linspace(46+5*k,166,9)))
    return dict(head=lambda:chain(cap(),gather((-.2,-8.0,4.3),w=.74,n=6,hi=52,over=-9.8,lift=.14,end=.3),side(),roll()),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('gibson','Gibson Pouf','#7d5334','#3f2413','#c99a70')
def _():
    def pouf():
        for k in(1,0):
            for i,a in enumerate(np.linspace(-172,172,25+k)):
                b=np.radians(a);y0=line(a)+.15;q=np.stack([[4.2*sin(b),y0,.25-4.1*cos(b)],[5.3*sin(b),y0-.6,.3-5.1*cos(b)],[5.9*sin(b),y0-2.0-.3*cos(b),.4-5.7*cos(b)],[5.2*sin(b),-9.3-.5*cos(b),.6-5.0*cos(b)],[3.2*sin(b),-10.7,.7-3.0*cos(b)],[1.3*sin(b),-10.75,.8-1.2*cos(b)]]);c=path(q,24)-np.array([0,.0,0])*k;c=(c-[0,-6,.5])*(1-.05*k)+[0,-6,.5];o=unit(c-[0,-6.6,.5]);yield strand(c,np.array([.5,.9,1.05,1.1,1.,.75,.4])*.95,(i+k)%2,.30,7,out=o)
    core=lambda:[ball((0,-7.4,.6),(4.75,3.05,4.55),1,28,12)]
    return dict(head=lambda:chain(cap(),core(),pouf(),bun((0,-10.7,.8),(0,-1,.05),1.65,2.4)),fringe=lambda:(wisp([[s*3.9,-5.9,-3.4],[s*4.35,-4.8,-3.6],[s*4.35,-3.4,-3.6],[s*4.5,-2.4,-3.5]],.22,i) for i,s in enumerate((-1,1))),hair=lambda:iter(()))
@style('victory','Victory Rolls','#8c2f22','#44100a','#dd7b63')
def _():
    def rolls():
        # Two hollow scrolls lie along the head. From the front one sees into their spirals.
        for s in(-1,1):
            n=44;t=np.linspace(0,1,n);b=TAU*1.6*t;r=1.78*(1-.76*t);c=np.array([s*2.35,-9.0,-1.35]);u=np.array([s*.62,-.78,0]);v=np.array([-s*.78,-.62,0])
            for k in range(6):
                z=(k-2.5)*.66;q=c+(r*cos(b+pi))[:,None]*u+(r*sin(b+pi))[:,None]*v+np.array([0,.035*z*z,z]);o=unit(q-(c+np.array([0,0,z]))+1e-6);yield strand(q,np.interp(t,[0,.05,.9,1],[.6,1,.95,.3])*.46,k%2,.56,7,out=o)
    up_=lambda:(hug([at(s*a,line(a)+.1),at(s*a,-7.2)+[0,0,0],[s*(3.4-.1*i),-8.9,-2.6+.55*i],[s*(2.4),-9.3,-2.4+.5*i]],.70,i%2,.16,18) for s in(-1,1) for i,a in enumerate((8,24,40,54,68,82)))
    def under_():
        for i in range(8):
            t=np.linspace(0,1,37);a=np.radians(96+168*t);h=sin(pi*t)**.45;r=.98*h;b=TAU*i/8;y=-1.75+.35*h+r*sin(b);R=.25*(1-h)+r*cos(b);q=np.stack([(4.55+R)*sin(a),y,.25-(4.6+R)*cos(a)],1);yield strand(q,np.array([.2,.8,1,1,1,1,.8,.2])*.56,i%2,.55,7,out=unit(np.stack([sin(a)*cos(b),0*t+sin(b)+.01,-cos(a)*cos(b)],1)))
    return dict(head=lambda:chain(cap(),slick(0,92,180,9,-1.6),up_(),rolls(),under_()),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('highpony','High Straight Ponytail','#2c2120','#120b0b','#7c6462')
def _():
    T=(0,-9.0,3.0);o=(0,-.75,.66)
    return dict(head=lambda:chain(cap(),gather(T,w=.70,n=14,lift=.08),tie(np.array(T)+np.array(o)*.45,o,.72,.20)),fringe=lambda:iter(()),hair=lambda:tail(np.array(T)+np.array(o)*.5,o,6.8,13,.62,.66,1.9,1.35,tip=BLUNT,back=6.3))
@style('lowpony','Low Ribbon-Wrapped Tail','#b77d4c','#6b421f','#eec494')
def _():
    T=np.array([.0,-2.2,4.7]);o=(0,.25,1)
    return dict(head=lambda:chain(cap(),slick(1.6,30,120,8,-3.8,.8),sweep(1.6,-4.3,-4.2,6,.74,lift=.28,drop=.8),gather(T,w=.72,n=9,lo=84,lift=.10),tie(T+[0,.15,.45],o,.62,.26)),fringe=lambda:(wisp([[4.1,-5.6,-3.0],[4.45,-4.2,-3.2],[4.35,-2.6,-3.4],[4.2,-1.2,-3.6]],.30,0),),hair=lambda:tail(T+[0,.2,.5],o,8.6,11,.55,.62,.9,1.25,wave=.5,length=4.6,back=5.7,rise=.0))
@style('spacebuns','Twin Buns with a Fringe','#e4a7b4','#a4606f','#ffe6ea')
def _():
    def half(s):
        T=np.array([s*3.0,-8.7,.9]);o=np.array([s*.62,-.78,.12])
        for k in(1,0):
            for i,a in enumerate(np.linspace(44,176,10+k)):A=at(s*a,line(a)+.1);h=np.linspace(0,1,6)[:,None];q=A*(1-h)+T*h;yield strand(onhead(path(q,18),(.04+(.10+.12*(1-k))*np.minimum(1,np.linspace(0,4,18)))[:,None]),np.array([.3,.75,1,1,.9,.6])*.74,(i+k)%2,.27,6)
        for i,z in enumerate(np.linspace(-2.6,3.6,5)):yield hug([[s*.1,-9.3,z],[s*1.4,-9.4,z*.8+.2],T],.72,i%2,.12,12)
        yield from bun(T+o*.35,o,1.80,2.5,t=s>0)
    return dict(head=lambda:chain(cap(),blunt(-4.5,9,.60,arch=.4),half(1),half(-1)),fringe=lambda:(hang((s*2.,-9.,-2.),s*(60+8*i),-1.2,.46,i,1,front=True) for s in(-1,1) for i in(0,1)),hair=lambda:iter(()))
@style('regency','Regency Curls','#a87447','#5e3a1b','#e7bd8c')
def _():
    r=np.random.default_rng(17);T=np.array([0,-7.9,4.1])
    casc=lambda:(spring(np.array([T+[x*.4,y0,0],T+[x*.8,y0-.5,1.0],T+[x,y0+.6,1.7],T+[x*1.05,y0+2.4+l,1.5],T+[x*1.0,y0+3.6+l,1.2]]),.44,.42,3.2,i%2,r.uniform(0,6),6,.1) for i,(x,y0,l) in enumerate(((-1.9,.5,.0),(-1.1,.3,.9),(-.35,.2,1.5),(.4,.2,1.3),(1.1,.3,.8),(1.9,.5,.2),(-1.5,-.4,-.9),(-.7,-.6,-.5),(.1,-.7,-.3),(.8,-.6,-.6),(1.5,-.4,-1.))))
    temple=lambda:(hang((s*.6,-9.2,-2.8),s*(50+8*i),-3.6+.7*i+.2*s,.36,i%2,1,vol=.35,curl=.38,turn=3.6,phase=1.4*i,n=34,sides=6,free=-5.2,seat=-1.9,front=True) for s in(-1,1) for i in range(4))
    band_=lambda:[plait(onhead(np.stack([4.5*sin(np.radians(a)),-8.0+.2*cos(np.radians(a)),.25-4.3*cos(np.radians(a))],1),.26),.50,(0,1,0),11,None,96) for a in(np.linspace(-150,150,17),)][0]
    return dict(head=lambda:chain(cap(),gather(T,w=.74,n=12,lift=.12),[ball(T+[0,0,.3],(1.9,1.5,1.1))],band_(),casc()),fringe=temple,hair=lambda:iter(()))
@style('pineapple','High Curly Puff','#4b2d20','#1e0f09','#916450','coil')
def _():
    T=(0,-9.0,1.4)
    return dict(head=lambda:chain(cap(),gather(T,w=.70,n=14,lift=.07),tie(np.array(T)+[0,-.25,0],(0,-1,.08),2.0,.18),puffball((0,-11.6,1.3),(4.3,3.0,4.0),230,4)),fringe=lambda:(coil([at(s*56,-6.0),at(s*60,-5.3),at(s*66,-4.7)],.22,.14,1.6,0,18,5) for s in(-1,1)),hair=lambda:iter(()))
def puffball(c,size,count,seed=0,r=.46,w=.18):
    """A free ball of coils."""
    c=np.asarray(c,float);S=np.asarray(size,float);rng=np.random.default_rng(seed);a=np.linspace(0,TAU,33);b=np.linspace(-pi/2+.02,pi/2-.02,17)[:,None];g=np.stack([cos(b)*sin(a),sin(b)+0*a,-cos(b)*cos(a)],-1);p=c+g*(S-.45+.12*(sin(8*a)*cos(7*b))[...,None]);m=grid(p,True)
    if (m.vertices[:,5:]*(m.vertices[:,:3]-c)).sum()<0:m.vertices[:,5:]*=-1;m.faces=m.faces[:,::-1]
    yield tone(m,1)
    for i in range(count):
        v=1-2*(i+.5)/count;B=i*2.399963;d=np.array([np.sqrt(1-v*v)*sin(B),v,-np.sqrt(1-v*v)*cos(B)]);p=c+d*S;o=unit(d/S);e=unit(np.cross(o,[.1,1.,.2]));f=np.cross(o,e);j=rng.uniform(-1,1,4);ax=unit(e*j[0]+f*j[1]+o);L=r*(2.2+.6*j[2]);s=np.linspace(0,1,15);q=p-o*.6-ax*r*.9+ax*(L*s)[:,None];x=unit(np.cross(ax,[.3,.2,1.]));y=np.cross(ax,x);k=TAU*1.8*s+3*j[3];rr=r*(1-.35*s);yield strand(q+x*(rr*cos(k))[:,None]+y*(rr*sin(k))[:,None],np.array([.5,1,1,.9,.1])*w,i%2 if i%3 else 0,.7,4,out=o)
@style('pompadour','Powdered Rococo Pompadour','#e9e3da','#a89e96','#ffffff')
def _():
    def tower():
        for k in(1,0):
            for i,a in enumerate(np.linspace(-180,166,25+k)):
                b=np.radians(a);c=cos(b);y0=line(a)+.1;q=np.stack([[4.2*sin(b),y0,.25-4.1*c],[4.9*sin(b),y0-1.6,.3-4.8*c],[5.0*sin(b),-10.0,.6-4.9*c],[4.5*sin(b),-12.6,1.2-4.2*c],[3.0*sin(b),-14.2,1.6-2.8*c],[1.0*sin(b),-14.5,1.8-.9*c]]);u=path(q,26);u=(u-[0,-9,1])*(1-.045*k)+[0,-9,1];yield strand(u,np.array([.5,.95,1.05,1.05,1.,.8,.35])*.98,(i+k)%2,.28,7,out=unit(u-np.stack([0*u[:,0],np.clip(u[:,1],-11,-5),0*u[:,0]+.9],1)))
    side=lambda:(sausage(np.array([[s*(4.6+.1*j),-6.3+1.55*j,.1-.0*j],[s*(5.2+.1*j),-6.3+1.55*j,2.6]]),.72,j%2) for s in(-1,1) for j in range(3))
    fall=lambda:(hang((x*.5,-6,4.4),180-16*x,4.6-.5*abs(x),.55,i%2,i%2,curl=.56,turn=4.6,phase=2.2*i,front=False,sides=6,n=40) for i,x in enumerate((-2.4,-1.2,0,1.2,2.4)))
    return dict(head=lambda:chain(cap(),[ball((0,-10.2,1.0),(4.35,3.95,4.15),1,28,14)],gather((0,-6.2,4.6),w=.75,n=5,lo=120,lift=.12),(hug([at(s*a,line(a)+.1),at(s*(a+18),-6.5),[s*2.4,-8.4,4.2],[s*1.6,-9.6,4.2]],.8,i%2,.3,18) for s in(-1,1) for i,a in enumerate((104,122,140,158))),tower(),side()),fringe=lambda:iter(()),hair=fall)
def sausage(q,r,t=0,turns=1.6):
    """A horizontal roll, wound like a scroll and open at its ends."""
    q=path(np.asarray(q,float),13);n=len(q);a=np.linspace(0,TAU,17)[None];d=unit(q[-1]-q[0]);e=unit(np.cross(d,[0,1.,0]));f=np.cross(d,e);s=np.linspace(0,1,n)[:,None];R=r*np.interp(s,[0,.02,.10,.5,.90,.98,1],[.25,.72,1,1.03,1,.72,.25])*(1+.05*cos(3*a-TAU*turns*s));p=q[:,None]+R[...,None]*(cos(a)[...,None]*e+sin(a)[...,None]*f);m=grid(p,True,True)
    if (m.vertices[:,5:]*(p-q[:,None]).reshape(-1,3)).sum()<0:m.vertices[:,5:]*=-1;m.faces=m.faces[:,::-1]
    v=m.vertices[:,3].copy();m.vertices[:,3]=abs((m.vertices[:,4]*4%2)-1);m.vertices[:,4]=v;return tone(m,t)

# ---- five braided ones
@style('sidebraid','Heavy Braid over the Shoulder','#c49356','#76501f','#f5d9a5')
def _():
    def dutch():
        t=np.linspace(.16,1,11);q=onhead(np.stack([-2.2+5.4*t**1.3-1.2*sin(pi*t)*0,-8.3+5.5*t**1.2-.9*sin(pi*t),-3.6+8.2*np.sin(t*2.1)*.98],1),.14);yield from plait(q,.90,(0,1,0),8,normal(q),70,6,(.25,.9))
    fall=lambda:plait(np.array([[3.0,-2.6,4.0],[4.4,-1.6,3.1],[5.2,-.3,1.0],[5.0,1.0,-1.6],[4.4,2.6,-3.6],[4.0,5.0,-4.2],[3.8,7.6,-4.2]]),1.20,(0,1,0),6,np.array([[.3,0,1],[.8,-.3,.6],[1,-.4,0],[.8,-.3,-.7],[.4,0,-1],[.2,0,-1],[.2,0,-1]]),70,7,(.9,.55))
    end=lambda:chain(tie((3.8,7.5,-4.2),(0,1,0),.55,.14),(wisp([[3.8+x*.3,7.5,-4.2],[3.8+x*.9,8.3,-4.3],[3.8+x*.7,9.6,-4.2]],.36,i%2,out=(0,0,-1)) for i,x in enumerate((-.6,0,.6))))
    return dict(head=lambda:chain(cap(),slick(-2.0,34,180,12,-3.4,.8),dutch(),(hug([at(-a,line(a)+.1),at(-(a+32),-4.4),[-1.2,-3.6,4.6],[1.8,-3.1,4.3]],.8,i%2,.16,20) for i,a in enumerate((70,90,112,136,158)))),fringe=lambda:chain(fall(),end()),hair=lambda:iter(()))
@style('twinbraids','Twin Plaits','#5f3a26','#2d180d','#ad7c5b')
def _():
    def pair():
        for s in(-1,1):
            yield from plait(np.array([[s*3.6,-2.9,2.6],[s*4.7,-1.7,1.9],[s*5.1,-.4,.2],[s*4.7,1.2,-2.4],[s*4.2,3.2,-3.9],[s*4.0,6.6,-4.1]]),.95,(0,1,0),7,np.array([[s,0,.6],[s,-.2,.3],[s,-.4,-.1],[s*.7,-.3,-.8],[s*.4,0,-1],[s*.3,0,-1]]),64,6,(.8,.5))
            yield from tie((s*4.0,6.6,-4.1),(0,1,0),.46,.12)
            for i,x in enumerate((-.5,.1,.5)):yield wisp([[s*4.0+x*.3,6.6,-4.1],[s*4.0+x*.8,7.3,-4.2],[s*4.0+x*.6,8.3,-4.1]],.30,i%2,out=(0,0,-1))
    return dict(head=lambda:chain(cap(),slick(0,30,104,8,-3.6,.8),(hug([[s*.1,-9.2+1.45*i,3.2+.35*i],[s*1.6,-7.6+1.0*i,4.3],[s*3.0,-5.0+.4*i,4.0],[s*3.7,-3.1,2.9]],.82,i%2,.16,20) for s in(-1,1) for i in range(5)),(hug([at(s*a,line(a)),at(s*(a-12),-2.0),at(s*(a-28),-2.6)],.6,i%2,.14,14) for s in(-1,1) for i,a in enumerate((170,154,138)))),fringe=pair,hair=lambda:iter(()))
@style('halo','Halo Braid','#e2c08c','#9d7440','#fff2d2')
def _():
    b=np.radians(np.linspace(0,360,33));q=lambda:onhead(np.stack([4.4*sin(b),-8.0+1.5*(1-cos(b))/2,.25-4.3*cos(b)],1),.16)
    return dict(head=lambda:chain(cap(),gather((0,-8.6,1.0),w=.74,n=13,lift=.10,hi=180),slick(0,20,180,10,-7.4,.8),plait(q(),.86,(0,1,0),19,normal(q()),170,7,(1,1))),fringe=lambda:(wisp([[s*3.9,-6.0,-3.2],[s*4.4,-4.8,-3.3],[s*4.45,-3.2,-3.1],[s*4.3,-2.0,-3.3]],.24,i) for i,s in enumerate((-1,1))),hair=lambda:iter(()))
@style('cornrows','Cornrows to a Low Knot','#3a251c','#140a07','#8a644e','rope')
def _():
    T=np.array([0,-2.5,4.6])
    def rows_():
        for i,x in enumerate(np.linspace(-3.5,3.5,9)):
            k=abs(x)/3.5;y=line(np.degrees(np.arctan2(abs(x),3.6)));yield rope(onhead(path(np.array([[x,y-.0,-4.0],[x*1.06,-8.6+1.0*k,-2.4],[x*1.12,-9.3+1.8*k,.4],[x*1.05,-7.8+1.2*k,3.4],[x*.70,-5.0+.5*k,4.5],[x*.22,-2.9,4.6]]),30),.17),.40,i%2,.95,3,.22,7)
        for s in(-1,1):
            for i,a in enumerate((56,70,84,99)):yield rope(onhead(path(np.array([at(s*a,line(a)-.1),at(s*(a+24),-5.4+.75*i),at(s*(a+54),-4.4+.55*i),T+[s*.5,0,0]]),22),.17),.38,i%2,.95,3,.22,7)
    return dict(head=lambda:chain(cap(off=.0),rows_(),bun(T+[0,0,.2],(0,.15,1),1.65,2.6,w=.52)),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('loops','Looped Court Braids','#93451f','#4a1c08','#dd8d5a')
def _():
    lp=lambda:(x for s in(-1,1) for x in plait(np.stack([s*(4.75+.45*sin(np.linspace(0,TAU,17)/2)),-3.6+2.25*(1-cos(np.linspace(0,TAU,17))),1.1+1.25*sin(np.linspace(0,TAU,17))],1),.62,(0,1,0),11,(s,0,.05),96,6,(.8,.8)))
    kn=lambda:(x for s in(-1,1) for x in bun((s*4.3,-3.9,1.1),(s,-.05,.1),.95,2.,w=.36))
    return dict(head=lambda:chain(cap(),slick(0,30,100,8,-4.0,.8),(hug([[s*.1,-9.2+1.35*i,3.2+.3*i],[s*1.9,-7.6+.9*i,4.2],[s*3.6,-5.4+.35*i,3.0],[s*4.3,-4.1,1.5]],.80,i%2,.15,20) for s in(-1,1) for i in range(5)),(hug([at(s*a,line(a)),at(s*(a-22),-2.2),at(s*(a-50),-3.2)],.6,i%2,.14,14) for s in(-1,1) for i,a in enumerate((172,158,144))),kn()),fringe=lp,hair=lambda:iter(()))

MOVES=dict(fringe='sidecurl',hair='loose')
def _piece(key,bone):
    def f():yield from STYLES[key]['make']()[bone]()
    return f
parts={f'{k}_{b}':_piece(k,b) for k in STYLES for b in('head','fringe','hair')}
def recipes():
    """One entry for the recipe of every style. Empty parts are left out, spans follow the real length."""
    out={}
    for k,s in STYLES.items():
        P=[];made=s['make']()
        for b in('head','fringe','hair'):
            low=[p.vertices[:,1].max() for _,p in made[b]()]
            if not low:continue
            e=dict(id=dict(head='crown',fringe='framing',hair='lengths')[b],kind='styles',part=f'{k}_{b}',bone=b)
            if b!='head':e.update(motion=MOVES[b],span=[-2.6,round(float(max(max(low),-.6)),1)])
            P.append(e)
        out[k]=dict(type='1-3',name=s['name'],pieces=P,material=dict(kind='st_hair',color=s['color'],deep=s['deep'],lit=s['lit'],**({} if s['tex']=='straight' else dict(style=s['tex']))))
    return out
