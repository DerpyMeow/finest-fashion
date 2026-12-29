"""The dressing chamber: a lady's room in an old castle, modelled in metres and lit in advance.

Y up. The figure stands at the origin on a low dais and looks towards +z. The floor lies at -0.2.
Every vertex keeps how much daylight, firelight and candlelight reaches it and how open its place is,
so the light of the room can be changed while it is shown and costs nothing at all.
"""
import struct
import numpy as np
from .core import path,tube,unit,TAU
from . import salon_paint
FLOOR,TOP=-.20,4.95
X,BACK,FRONT=6.3,-5.9,5.9
TILE={n:i for i,n in enumerate(salon_paint.NAMES)};TILE.update(rug=16,tapestry=17,garment=26);TILE.update({n:18+i for i,n in enumerate(salon_paint.WORK)})
MATTE,POLISH,GILT,MARBLE,VELVET,FLAME,PANE,EMBER,MIRROR,PETAL=range(10)
KIND=dict(oak=POLISH,walnut=POLISH,parquet=POLISH,gilt=GILT,marble=MARBLE,velvet=VELVET,cream=VELVET,window=PANE,blooms=PETAL,iron=POLISH,leather=POLISH,hatbox=VELVET)
SUN=unit(np.array([-.34,.62,-.86]))

class Room:
    def __init__(s):s.p=[];s.n=[];s.uv=[];s.m=[];s.sway=[];s.q=[];s.count=0;s.solid=[];s.group=[];s.T=None;s.prop=0
    def add(s,p,tile,scale=1.,uv=None,center=None,inside=False,kind=None,sway=0,solid=True,turn=False,normal=None):
        """One sheet of points [rows,columns,3]. center tells which way is out."""
        p=np.asarray(p,float);h,w=p.shape[:2]
        n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0))+1e-12) if normal is None else np.broadcast_to(normal,p.shape).copy()
        closed=w>3 and np.allclose(p[:,0],p[:,-1],atol=1e-6)
        if closed and normal is None:n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1])
        if center is not None and normal is None:
            c=p.mean(1,keepdims=True) if isinstance(center,str) else np.asarray(center)
            if ((n*(p-c)).sum()<0)!=inside:n=-n
        if uv is None:
            du=np.linalg.norm(np.diff(p,axis=1),axis=2).mean(0);dv=np.linalg.norm(np.diff(p,axis=0),axis=2).mean(1)
            u=np.concatenate(([0],np.cumsum(du)))/scale;v=np.concatenate(([0],np.cumsum(dv)))/scale
            if closed:u*=max(1,round(u[-1]))/max(u[-1],1e-9)
            uv=np.stack(np.broadcast_arrays(u[None],v[:,None]),2)
            if turn:uv=uv[...,::-1]
        a=np.arange(h*w).reshape(h,w)[:-1,:-1].ravel();q=np.stack((a,a+w,a+w+1,a+1),1)
        # The face goes round the way its normals say.
        flat=p.reshape(-1,3);f=np.cross(flat[q[:,2]]-flat[q[:,0]],flat[q[:,3]]-flat[q[:,1]])
        wrong=(f*n.reshape(-1,3)[q].sum(1)).sum(1)<0;q[wrong]=q[wrong][:,::-1]
        if kind is None:kind=KIND.get(tile,MATTE)
        n=n.reshape(-1,3)
        if s.T is not None:flat=s.put(flat);n=n@s.T[0].T
        s.group.append(np.full(len(q),s.prop));s.p.append(flat);s.n.append(n);s.uv.append(np.broadcast_to(uv,(h,w,2)).reshape(-1,2));s.m.append(np.full(h*w,TILE[tile]+32*kind));s.sway.append(np.broadcast_to(np.asarray(sway,float),(h,w)).ravel())
        s.q.append(q+s.count);s.solid.append(np.full(len(q),solid));s.count+=h*w

    def put(s,p):return np.asarray(p,float)@s.T[0].T+s.T[1]
    def at(s,x=None,z=0,deg=0):
        """Everything that follows is built round the origin and stands at x, z, turned by deg. Without arguments: no longer."""
        if x is None:s.T=None;return
        a=np.radians(deg);s.T=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]),np.array([x,0,z],float)
    # ------------------------------------------------------------------ simple shapes
    def box(s,lo,hi,tile,scale=1.,r=.012,cell=.35,faces='xXyYzZ',place=None,kind=None,solid=True):
        """A block with rounded edges. place moves its points, for turned furniture."""
        lo=np.minimum(lo,hi).astype(float);hi=np.maximum(lo,hi).astype(float);r=min(r,(hi-lo).min()*.49);d=hi-lo;long=int(np.argmax(d))
        def line(k):
            m=max(1,int(np.ceil((d[k]-2*r)/cell)));return np.concatenate(([lo[k],lo[k]+r*.35],np.linspace(lo[k]+r,hi[k]-r,m+1),[hi[k]-r*.35,hi[k]]))
        for f in faces:
            k='xyz'.index(f.lower());a,b=[i for i in range(3) if i!=k]
            if b!=long and a==long:a,b=b,a
            A,B=np.meshgrid(line(a),line(b));p=np.zeros(A.shape+(3,));p[...,a]=A;p[...,b]=B;p[...,k]=hi[k] if f.isupper() else lo[k]
            inner=np.clip(p,lo+r,hi-r);n=unit(p-inner+1e-15);q=inner+n*r;uv=np.stack((A,B),2)/scale+(k*.37,k*.21)
            if place is not None:q2=place(q);n=unit(place(q+n*1e-3)-q2);q=q2
            s.add(q,tile,uv=uv,normal=n,kind=kind,solid=solid)
    def lathe(s,profile,at,tile,scale=.6,seg=20,smooth=0,place=None,kind=None,square=None,solid=True,flute=0,inside=False):
        """profile: (radius, height) from the top down or the bottom up."""
        q=np.array(profile,float)
        if smooth:q=path(q,smooth)
        a=np.linspace(0,TAU,seg+1);r=np.maximum(q[:,:1],1e-4)
        if flute:r=r*(1+.035*np.cos(a*flute))
        p=np.stack((r*np.sin(a),np.broadcast_to(q[:,1:2],(len(q),seg+1)),r*np.cos(a)),2)+at
        if place is not None:p=place(p)
        c=p.mean(1,keepdims=True);n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0))+1e-12);n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1])
        if (n*(p-c)).sum()<0:n=-n
        s.add(p,tile,scale,normal=-n if inside else n,kind=kind,solid=solid)
    def rod(s,pts,r,tile='gilt',sides=8,scale=.4,n=None,kind=None,place=None,solid=True):
        pts=np.asarray(pts,float)
        if n:pts=path(pts,n)
        elif np.ndim(r)==0:
            # Light is kept at the corners, so a long bar needs some on the way.
            pts=np.concatenate([a+(b-a)*np.linspace(0,1,k,endpoint=False)[:,None] for a,b,k in zip(pts[:-1],pts[1:],np.maximum(1,np.ceil(np.linalg.norm(np.diff(pts,axis=0),axis=1)/.45)).astype(int))]+[pts[-1:]])
        if place is not None:pts=place(pts)
        v=tube(pts,r,sides).vertices;p=v[:,:3].reshape(len(pts),sides+1,3);s.add(p,tile,scale,center='ring',kind=kind,solid=solid,turn=False)
    def ball(s,c,size,tile='gilt',seg=10,rings=6,kind=None,place=None,solid=True,scale=.4):
        a,b=np.meshgrid(np.linspace(0,TAU,seg+1),np.linspace(-1.55,1.55,rings+1));d=np.stack((np.cos(b)*np.sin(a),np.sin(b),np.cos(b)*np.cos(a)),2);p=d*size+np.asarray(c);n=unit(d/np.asarray(size)*1.)
        if place is not None:q=place(p);n=unit(place(p+n*1e-3)-q);p=q
        s.add(p,tile,scale,normal=n,kind=kind,solid=solid)
    def moulding(s,line,profile,tile,scale=.6,out=None,kind=None,closed=False):
        """Sweeps a profile (off the wall, up) along a level line. out points off the wall."""
        line=np.asarray(line,float);t=np.gradient(line,axis=0);o=unit(np.cross(t,[0,1,0]))
        if out is not None and (o*(np.asarray(out)-line)).sum()<0:o=-o
        q=np.array(profile,float);p=line[None]+o[None]*q[:,None,:1]+np.array([0,1,0])*q[:,None,1:2];s.add(p,tile,scale,center=line.mean(0)-o.mean(0)*.5+[0,q[:,1].mean(),0],kind=kind)

    # ------------------------------------------------------------------ flowers and light
    def rose(s,c,r,ivory=False,axis=(0,1,0),seed=0,sway=0):
        g=np.random.default_rng(seed);ax=unit(np.array(axis,float));e=unit(np.cross(ax,[.3,.1,1.]));f=np.cross(ax,e);u,v=np.meshgrid(np.linspace(-1,1,5),np.linspace(0,1,4));o=.5 if ivory else 0
        for n,l,open_,t in ((5,1.,1.05,0),(5,.86,.62,.6),(4,.68,.30,.2),(3,.5,.08,.9)):
            for k in range(n):
                a=t+TAU*(k+g.uniform(-.1,.1))/n;w=.62*np.sin(np.pi*np.clip(v*.86+.14,0,1))**.5;ang=a+u*w*(1.1-.2*open_);rise=l*v;lean=open_*v**1.3
                rad=.10+l*np.sin(lean)*v*.95+.10*v*(1-u*u);up=rise*np.cos(lean)*.85-.10*open_*v**4
                p=np.asarray(c)+r*((rad*np.cos(ang))[...,None]*e+(rad*np.sin(ang))[...,None]*f+up[...,None]*ax)
                s.add(p,'blooms',uv=np.stack((o+.03+.44*(u*.5+.5),.03+.44*(.25+.75*v)*(.55+.45*open_)),2),center=np.asarray(c)-ax*r*.2,solid=False,sway=sway)
    def leaf(s,c,d,l,up=(0,1,0),sway=0):
        d=unit(np.array(d,float));side=unit(np.cross(d,up));n=np.cross(side,d);u,v=np.meshgrid(np.linspace(-1,1,3),np.linspace(0,1,5));w=.30*np.sin(np.pi*v**.75)
        p=np.asarray(c)+l*(v[...,None]*d+(u*w)[...,None]*side+(.10*np.abs(u)*w*3-.22*v*v)[...,None]*n);s.add(p,'blooms',uv=np.stack((.25+.22*u,.53+.44*(1-v)),2),center=np.asarray(c)-n*9,solid=False,sway=sway)
    def bouquet(s,c,size,count=9,seed=1,ivory=.4):
        g=np.random.default_rng(seed);c=np.asarray(c,float)
        for k in range(count):
            z=1-(k+.3)/count*.95;a=k*2.4;h=np.sqrt(1-z*z);d=np.array([h*np.cos(a),z*.9+.1,h*np.sin(a)]);q=c+d*size*[1,.85,1]*g.uniform(.86,1.05);s.rod([c-[0,size*.5,0],c+d*size*.3,q],.004,'blooms',5,n=5,solid=False);s.rose(q,size*g.uniform(.30,.40),g.uniform()<ivory,d,seed*50+k,.25)
        for k in range(count*2):
            a=k*2.4+1;z=g.uniform(-.25,.7);h=np.sqrt(1-z*z);d=np.array([h*np.cos(a),z,h*np.sin(a)]);s.leaf(c+d*size*.45,d+[0,.2,0],size*g.uniform(.5,.75),sway=.25)
    def candle(s,c,h=.16,r=.014,lit=True):
        c=np.asarray(c,float);s.lathe([(r*1.05,0),(r,h*.5),(r*1.02,h-.004),(r*.5,h),(0,h-.004)],c,'blooms',seg=8,kind=MATTE,solid=False);s.uv[-1]=.55+.4*np.clip(s.uv[-1]%1,0,1)
        if lit:s.flame(c+[0,h+.004,0],.040);s.lights.append((s.put(c+[0,h+.03,0]) if s.T is not None else c+[0,h+.03,0],1.))
    def flame(s,c,h,wide=.36,phase=0):
        """Two crossed cards. The shader bends and trims them."""
        for a in (.4,.4+np.pi/2):
            u,v=np.meshgrid(np.linspace(-1,1,3),np.linspace(0,1,5));d=np.array([np.cos(a),0,np.sin(a)]);p=np.asarray(c)+(u*wide*h)[...,None]*d+v[...,None]*np.array([0,h,0])
            s.add(p,'small',uv=np.stack((.02+.46*(u*.5+.5),.02+.46*(1-v)),2),kind=FLAME,solid=False,sway=v*.99,normal=(0,1,0))
    lights=None

def spin(at,deg):
    a=np.radians(deg);c,s=np.cos(a),np.sin(a);m=np.array([[c,0,s],[0,1,0],[-s,0,c]]);at=np.array(at,float);return lambda p:np.asarray(p)@m.T+at
def ogive(w,spring,peak,n=17):
    """Half of a pointed arch and its mirror image, from left to right: x, y."""
    h=peak-spring;R=(w*w+h*h)/(2*w);t=np.linspace(0,np.arccos(np.clip((R-w)/R,-1,1)),n);x=R*np.cos(t)-(R-w);y=spring+R*np.sin(t);y[-1]=peak;x[-1]=0
    return np.concatenate((np.stack((-x,y),1),np.stack((x[::-1],y[::-1]),1)[1:]))

def wall(R,a,b,tile,openings,y0,y1,scale=1.,cell=.14):
    """A wall from a to b (x,z), seen from the inside, with pointed windows: (middle, half width, sill, spring, peak)."""
    a=np.array(a,float);b=np.array(b,float);l=np.hypot(*(b-a));d=(b-a)/l;inner=np.array([-d[1],d[0]])
    if inner@((a+b)/2)>0:inner=-inner
    at=lambda t,y,o=0:np.stack((a[0]+d[0]*t+inner[0]*o,y,a[1]+d[1]*t+inner[1]*o),-1);n=np.array([inner[0],0,inner[1]])
    def piece(t0,t1,low,high):
        t=np.linspace(t0,t1,max(2,int((t1-t0)/cell)+1));lo=np.broadcast_to(low(t),t.shape);hi=np.broadcast_to(high(t),t.shape);m=max(2,int((hi-lo).max()/cell)+1);v=np.linspace(0,1,m)[:,None];y=hi+(lo-hi)*v;T=np.broadcast_to(t,y.shape);R.add(at(T,y),tile,uv=np.stack((T/scale,-y/scale),2),normal=n)
    last=0
    for m,w,sill,spring,peak in openings:
        piece(last,m-w,lambda t:y0+0*t,lambda t:y1+0*t);last=m+w;c=ogive(w,spring,peak);piece(m-w,m+w,lambda t:y0+0*t,lambda t:sill+0*t)
        x=c[:,0]+m;ys=np.linspace(0,1,10)[:,None];y=y1+(c[:,1]-y1)*ys;T=np.broadcast_to(x,y.shape);R.add(at(T,y),tile,uv=np.stack((T/scale,-y/scale),2),normal=n)
    piece(last,l,lambda t:y0+0*t,lambda t:y1+0*t);return at

def window(R,at,m,w,sill,spring,peak,deep=.42):
    c=ogive(w,spring,peak);x=np.concatenate(([-w],c[:,0],[w]))+m;y=np.concatenate(([sill],c[:,1],[sill]));o=np.linspace(0,-deep,5)[:,None]
    mid=at(np.array(m),np.array((sill+spring)/2),-deep/2);k=1-.13*np.linspace(0,1,5)[:,None];X_=m+(x-m)*k;Y_=sill+(y-sill)*(1-.05*np.linspace(0,1,5)[:,None]);R.add(at(X_,Y_,np.broadcast_to(o,X_.shape)),'stone',.9,center=mid,inside=True)
    t=np.linspace(-w,w,7);O=np.linspace(.10,-deep,5)[:,None];T=np.broadcast_to(m+t,(5,7));R.add(at(T,np.full(T.shape,sill),np.broadcast_to(O,T.shape)),'marble',1.,normal=(0,1,0))
    # Glass, stone tracery and a moulded frame round the opening.
    in_=.87;g=ogive(w*in_,sill+(spring-sill)*.95,sill+(peak-sill)*.95);v=np.linspace(0,1,14)[:,None];T=np.broadcast_to(m+g[:,0],(14,len(g)));Y=sill+(g[:,1]-sill)*(1-v);R.add(at(T,Y,np.full(T.shape,-deep)),'window',uv=np.stack(((T-m)/(2*w)+.5,1-(Y-sill)/(peak-sill)),2),center=at(np.array(m),np.array(2.),-deep-5),solid=True)
    f=lambda q,off:at(m+q[:,0],q[:,1],np.full(len(q),off));z=-deep+.03;h=w*in_
    R.rod(f(np.array([[0,sill],[0,spring-.05]]),z),.026,'stone',8)
    for q in (-1,1):e=ogive(h/2,spring-.12,spring+h*.70);e[:,0]+=q*h/2;R.rod(f(e,z),.022,'stone',8)
    a=np.linspace(0,TAU,25);R.rod(f(np.stack((np.sin(a)*h*.34,spring+h*.98+np.cos(a)*h*.34),1),z),.020,'stone',8)
    for q in range(4):b=np.linspace(0,TAU,13);R.rod(f(np.stack((np.sin(TAU*q/4)*h*.15+np.sin(b)*h*.13,spring+h*.98+np.cos(TAU*q/4)*h*.15+np.cos(b)*h*.13),1),z),.010,'stone',6)
    for off,r,tile in ((.035,.050,'stone'),(.055,.018,'gilt')):e=ogive(w+.05+off*.8,spring,peak+.07+off);e=np.concatenate(([[e[0,0],sill]],e,[[e[-1,0],sill]]));R.rod(f(e,off),r,tile,10)
    R.box(at(np.array(m-w-.17),np.array(sill-.09),-.02),at(np.array(m+w+.17),np.array(sill-.005),.17),'marble',.8,.02)
    R.ball(at(np.array(m),np.array(peak+.15),.07),(.055,.08,.05),'gilt')

def drape(R,top,bottom,width,out,tile='velvet',folds=7,tie=None,side=1,depth=.055,rows=30,edge=True,seed=0,lay=None,sway=.35):
    """A hanging curtain. top: (x,y,z) of its inner end, width along x, tie: height where a cord gathers it towards the outer side."""
    n=folds*10;u,v=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,rows+1));y=top[1]+(bottom-top[1])*v;g=np.random.default_rng(seed);ph=g.uniform(0,TAU)
    if tie is None:k=1-.06*np.sin(np.pi*v)
    else:
        t=(top[1]-tie)/(top[1]-bottom);k=np.where(v<t,1-.70*np.clip(v/t,0,1)**2.1,.30+.24*np.clip((v-t)/(1-t),0,1)**.6)
    x=side*width*(1-(1-u)*k);wave=np.sin(TAU*folds*u+ph+.5*np.sin(3*v+ph))*depth*(.75+.35*v)*np.sqrt(np.clip(k,.25,1));dip=0 if tie is None else -.16*(1-u)*np.sin(np.pi*np.clip(v/t,0,1))*(v<t)
    p=np.stack((top[0]+x,y+dip,top[2]+out*(.06+wave+.02*np.sin(TAU*u*2+ph))),2)
    if lay:p=lay(p)
    swing=sway*v*(1-.6*(0 if tie is None else 1));c=p.mean((0,1));o=np.array([0,0,out]) if not lay else lay(np.array([[0,0,out*1.]]))[0]-lay(np.zeros((1,3)))[0]
    R.add(p,tile,.9,center=c-o*9,sway=swing)
    if edge:
        for col,r in ((0,.012),):R.rod(p[:,col]+o*.004,r,'gilt',6,solid=False)
        R.rod(p[-1]+[0,.02,0],.010,'gilt',6,solid=False)
    if tie is not None:
        i=int(np.argmin(np.abs(y[:,0]+0-tie)));row=p[i];a=row.min(0);b=row.max(0);m=(a+b)/2;rx=(b[0]-a[0])/2+.03;rz=(b[2]-a[2])/2+.03
        if not lay:
            q=np.linspace(0,TAU,25);R.rod(np.stack((m[0]+rx*np.sin(q),m[1]-.03*np.cos(q)*0+.02*np.sin(q)*side,m[2]+rz*np.cos(q)),1),.018,'gilt',8,solid=False)
            R.lathe([(.004,.06),(.02,.05),(.016,.03),(.026,.02),(.03,-.10),(.028,-.12),(0,-.12)],(m[0],m[1]-.09,m[2]+out*(rz+.02)),'gilt',seg=10,solid=False,flute=9)
def pelmet(R,x0,x1,y,z,out,drop=.34,swags=3,tile='velvet'):
    """Draped cloth over the rail, with a gilded rail and finials."""
    R.rod([(x0-.08,y,z+out*.13),(x1+.08,y,z+out*.13)],.022,'gilt',10)
    for x in (x0-.10,x1+.10):R.ball((x,y,z+out*.13),(.045,.045,.045))
    w=(x1-x0)/swags
    for k in range(swags):
        u,v=np.meshgrid(np.linspace(-1,1,17),np.linspace(0,1,15));sag=1-u*u;yy=y+.02-drop*(v*(.35+.65*sag)+.10*np.sin(v*np.pi*5)*0);f=.035*np.sin(v*TAU*3.2)*(.3+.7*sag);p=np.stack((x0+w*(k+.5+u*.5),yy,z+out*(.16+.05*np.sin(np.pi*v)+f)),2);R.add(p,tile,.9,center=(x0+w*(k+.5),y,z-out*5),solid=False);R.rod(p[-1],.011,'gilt',6,solid=False)
    for k in range(swags+1):
        c=(x0+w*k,y-.02,z+out*.19);R.lathe([(.012,.02),(.05,0),(.045,-.16),(.06,-.30),(.065,-.33),(0,-.33)],c,tile,seg=16,flute=6,solid=False)
def framed(R,lo,hi,z,out,tile,frame=.07,axis='x',at=0):
    """A picture in a carved gold frame on a wall across z, or across x."""
    def f(p):
        p=np.asarray(p,float);return p if axis=='x' else np.stack((p[...,2],p[...,1],p[...,0]),-1)
    (a,y0),(b,y1)=lo,hi;u,v=np.meshgrid(np.linspace(0,1,12),np.linspace(0,1,12));p=np.stack((a+(b-a)*u,y1+(y0-y1)*v,np.full(u.shape,z+out*.02)),2);u=u if out*(1 if axis=='x' else -1)>0 else 1-u
    c=f(np.array([[(a+b)/2,(y0+y1)/2,z-out*5]]))[0];R.add(f(p),tile,uv=np.stack((.004+.992*u,.004+.992*v),2),center=c)
    e=frame*.5;ring=np.array([(a-e,y0-e),(b+e,y0-e),(b+e,y1+e),(a-e,y1+e)])
    for i in range(4):
        q,w=ring[i],ring[(i+1)%4]
        for off,r,shift in ((.035,frame*.52,0),(.065,frame*.20,.0),(.045,frame*.16,-.52)):
            c=np.array([(a+b)/2,(y0+y1)/2]);q1=q+(q-c)/np.abs(q-c)*0+np.sign(c-q)*-shift*frame;w1=w+np.sign(c-w)*-shift*frame;t=np.linspace(0,1,9)[:,None];l=q1+(w1-q1)*t;R.rod(f(np.stack((l[:,0],l[:,1],np.full(9,z+out*off)),1)),r,'gilt',8)
    for q in ring:R.ball(f(np.array([[q[0],q[1],z+out*.06]]))[0],(frame*.62,)*3,'gilt',10,6)
    top=np.array([[(a+b)/2,y1+frame*1.1,z+out*.06]]);R.ball(f(top)[0],(frame*1.2,frame*.8,frame*1.2) if axis=='x' else (frame*1.2,frame*.8,frame*1.2),'gilt',12,7)

# ---------------------------------------------------------------------- the workshop
# Hooks for the gowns: x, height of the shoulders, z, degrees, how they hang, and the prop they belong to.
RACKS=((-2.72,-2.95,62,1),(2.78,-3.05,-62,2),(-3.05,3.35,118,3))
FORMS=((1.62,-2.35,-28,5),(-4.55,.55,72,6),(3.05,3.60,-140,7))
def hooks():
    out=[(-2.32+.05+(k+.5)*(4.64-.1)/5,1.60,BACK+.42,0,'front',0) for k in range(5)]
    for x,z,deg,prop in RACKS:
        a=np.radians(deg);d=np.array([np.cos(a),-np.sin(a)])
        for k in range(12):t=(k-5.5)*.186;out.append((x+d[0]*t,1.60,z+d[1]*t,deg+90,'rail',prop))
    return out+[(x,1.40,z,deg,'form',prop) for x,z,deg,prop in FORMS]
def rack(R,x,z,deg,prop):
    """A rail of brass tube on iron feet with wheels, a shelf with hat boxes above and shoes below."""
    R.at(x,z,deg);R.prop=prop
    for s in (-1,1):
        R.rod([(s*1.16,FLOOR+.10,0),(s*1.16,1.96,0)],.022,'gilt',10);R.rod([(s*1.16,FLOOR+.10,-.30),(s*1.16,FLOOR+.16,-.12),(s*1.16,FLOOR+.16,.12),(s*1.16,FLOOR+.10,.30)],.020,'iron',8,n=12)
        for q in (-1,1):R.lathe([(.0,-.012),(.040,-.012),(.044,0),(.040,.012),(0,.012)],(0,0,0),'iron',seg=12,place=lambda p,s=s,q=q:np.stack((s*1.16+p[...,1],FLOOR+.045+p[...,0],q*.30+p[...,2]),-1));R.rod([(s*1.16,1.50,0),(s*1.16,1.66,q*.13),(s*1.16,1.84,q*.17)],.010,'gilt',6,n=9)
        for h in (.62,1.72):R.lathe([(.024,-.02),(.036,0),(.024,.02)],(s*1.16,h,0),'gilt',seg=12)
        R.ball((s*1.16,1.99,0),(.035,.045,.035))
    R.rod([(-1.16,1.74,0),(1.16,1.74,0)],.016,'gilt',10);R.rod([(-1.16,FLOOR+.17,0),(1.16,FLOOR+.17,0)],.016,'iron',8)
    R.box((-1.18,1.86,-.19),(1.18,1.89,.19),'walnut',.8,.008,.3);R.box((-1.12,FLOOR+.18,-.17),(1.12,FLOOR+.205,.17),'walnut',.8,.006,.3)
    g=np.random.default_rng(prop);t=-1.0
    while t<.95:
        r=g.uniform(.12,.165);h=g.uniform(.12,.20);hatboxes(R,(t+r,1.89,g.uniform(-.02,.02)),r,h);t+=2*r+g.uniform(.03,.16)
    R.at();R.prop=0
def hatboxes(R,c,r,h):
    R.lathe([(0,0),(r,0),(r,h*.70),(r*1.05,h*.70),(r*1.05,h-.01),(r*1.03,h),(0,h)],c,'hatbox',.42,26);R.lathe([(r*1.052,h*.70),(r*1.065,h*.73),(r*1.052,h*.76)],c,'gilt',seg=24)
    for s in (-1,1):R.rod([np.asarray(c)+[0,h+.004,0],np.asarray(c)+[s*.055,h+.035,.02],np.asarray(c)+[s*.075,h+.012,.0],np.asarray(c)+[0,h+.004,0]],.007,'velvet',6,n=10)
def stand(R,x,z,deg,prop):
    """Turned foot and neck of a dress form."""
    R.at(x,z,deg);R.prop=prop;R.lathe([(.05,FLOOR+.13),(.034,FLOOR+.18),(.022,FLOOR+.26),(.030,FLOOR+.34),(.020,FLOOR+.44),(.018,.9)],(0,0,0),'walnut',.5,16,26)
    for j in range(3):a=TAU*j/3+.4;R.rod([(0,FLOOR+.19,0),(.13*np.sin(a),FLOOR+.16,.13*np.cos(a)),(.27*np.sin(a),FLOOR+.03,.27*np.cos(a)),(.31*np.sin(a),FLOOR+.03,.31*np.cos(a))],.020,'walnut',8,n=14)
    R.lathe([(.10,1.35),(.088,1.40),(.070,1.44),(.066,1.50),(0,1.505)],(0,0,0),'linen',.4,20,18);R.lathe([(.070,1.505),(.074,1.515),(.05,1.53),(.016,1.545),(.022,1.575),(.028,1.60),(0,1.63)],(0,0,0),'walnut',.4,16,20);R.at();R.prop=0
MIRROR_AT=(-1.52,-2.15,24.)
def cheval(R):
    """The standing mirror. Its glass is a sheet of its own, so the room can be shown in it."""
    x,z,deg=MIRROR_AT;R.at(x,z,deg);R.prop=4;w=.43
    e=ogive(w,1.42,1.86);e=np.concatenate(([[-w,.02]],e,[[w,.02]]));v=np.linspace(0,1,10)[:,None];q=np.stack((np.broadcast_to(e[:,0],(10,len(e))),.02+(e[:,1]-.02)*v,np.zeros((10,len(e)))),2);R.add(q,'small',uv=np.stack((.75+q[...,0]*.5,.53+.21*(1-q[...,1]/1.9)),2),kind=MIRROR,normal=(0,0,1),solid=False)
    R.add(q-[0,0,.035],'walnut',.8,normal=(0,0,-1));ring=np.concatenate((e,[[0,.02]],[e[0]]))
    for k,rr,t,zz in ((1.0,.034,'walnut',-.012),(.965,.012,'gilt',.014),(1.07,.012,'gilt',.006)):R.rod(np.stack((ring[:,0]*k,(ring[:,1]-.9)*(1+(k-1)*.5)+.9,np.full(len(ring),zz)),1),rr,t,9)
    for j in range(7):a=(j-3)*.42;R.leaf((.03*j-.09,1.90,.02),(np.sin(a),np.cos(a),.12),.13);R.m[-1][:]=TILE['gilt']+32*GILT
    R.ball((0,1.91,.03),(.045,.05,.035))
    for s in (-1,1):
        R.lathe([(.034,FLOOR+.10),(.040,FLOOR+.18),(.026,FLOOR+.28),(.030,.55),(.024,.95),(.036,1.02),(.024,1.10),(.018,1.24),(.034,1.30),(.022,1.36),(0,1.42)],(s*.56,0,-.02),'walnut',.5,14,34);R.rod([(s*.56,1.0,-.02),(s*.45,1.0,-.01)],.013,'gilt',8)
        R.rod([(s*.56,FLOOR+.11,.30),(s*.56,FLOOR+.045,.25),(s*.56,FLOOR+.10,.10),(s*.56,FLOOR+.16,-.02),(s*.56,FLOOR+.10,-.14),(s*.56,FLOOR+.045,-.29),(s*.56,FLOOR+.11,-.34)],.026,'walnut',8,n=24)
    R.rod([(-.56,.30-.1,-.02),(0,.14-.1,-.02),(.56,.30-.1,-.02)],.018,'walnut',8,n=14);R.at();R.prop=0
def workshop(R):
    """Where the gowns are made: cutting table, cloth, the machine, plans and patterns."""
    for a in RACKS:rack(R,*a)
    for a in FORMS:stand(R,*a)
    # A wooden hanger on every hook. It stays when its gown is taken.
    for x,top,z,deg,mode,prop in hooks():
        if mode=='form':continue
        R.at(x,z,deg);R.prop=prop;R.rod([(-.205,top-.055,0),(-.10,top+.012,0),(0,top+.035,0),(.10,top+.012,0),(.205,top-.055,0)],.012,'walnut',6,n=11);R.rod([(0,top+.03,0),(0,top+.10,0),(.028,top+.13,0),(.012,top+.158,0),(-.018,top+.14,0)],.005,'gilt',5,n=10);R.at();R.prop=0
    cheval(R)
    # Shelves with rolls of cloth cover the wall beside the door.
    x0,x1=-5.35,-1.75;f=FRONT;R.box((x0,FLOOR,f-.46),(x1,FLOOR+.12,f),'walnut',.8,.02,.3);R.box((x0-.05,2.62,f-.52),(x1+.05,2.74,f),'walnut',.8,.025,.3);R.rod([(x0-.05,2.74,f-.53),(x1+.05,2.74,f-.53)],.012,'gilt',6)
    for k in range(4):
        x=x0+.03+k*(x1-x0-.06)/3;R.box((x-.03,FLOOR+.12,f-.44),(x+.03,2.62,f),'walnut',.8,.01,.3);R.lathe([(.036,-.02),(.05,0),(.036,.02)],(x,1.25,f-.44),'gilt',seg=12)
    for k in range(3):
        a=x0+.06+k*(x1-x0-.06)/3;b=a+(x1-x0-.06)/3-.06;u,v=np.meshgrid(np.linspace(0,1,14),np.linspace(0,1,20));R.add(np.stack((a+(b-a)*u,2.60-(2.60-FLOOR-.13)*v*.62,np.full(u.shape,f-.36)),2),'bolts',uv=np.stack((.996*u+.002+k*.37*0,.996*v+.002),2),normal=(0,0,-1))
        for j in range(3):
            y0=FLOOR+.14+j*.29;R.box((a+.01,y0,f-.44),(b-.01,y0+.27,f-.40),'oak',.6,.012,.25);R.ball(((a+b)/2,y0+.14,f-.455),(.022,)*3);R.box(((a+b)/2-.09,y0+.18,f-.452),((a+b)/2+.09,y0+.225,f-.44),'cream',.5,.004,.2,kind=MATTE)
    for k,(x,rr,h) in enumerate(((-5.0,.20,.22),(-4.45,.17,.17),(-3.95,.22,.26),(-3.35,.16,.18),(-2.75,.20,.20),(-2.2,.17,.24))):hatboxes(R,(x,2.74,f-.26),rr,h)
    hatboxes(R,(-3.95,3.0,f-.26),.15,.15)
    # The cutting table with a pattern pinned out, shears, tape, chalk and spools.
    R.at(-3.55,2.15+2.45,0);w,d=1.18,.52;top=.72;R.box((-w,top-.05,-d),(w,top,d),'oak',.8,.014,.2);R.box((-w+.08,top-.20,-d+.07),(w-.08,top-.05,d-.07),'walnut',.8,.012,.25)
    for sx in (-1,1):
        for sz in (-1,1):R.lathe([(.05,FLOOR),(.056,FLOOR+.05),(.032,FLOOR+.12),(.05,.12),(.036,.3),(.055,.44),(.055,.52)],(sx*(w-.13),0,sz*(d-.12)),'walnut',.5,14,26)
    for q in range(3):R.box((-.98+q*.68,top-.18,-d+.05),(-.38+q*.68,top-.07,-d+.075),'oak',.6,.006,.2);R.ball((-.68+q*.68,top-.125,-d+.035),(.018,)*3)
    u,v=np.meshgrid(np.linspace(0,1,20),np.linspace(0,1,12));cloth=lambda a,b,c,e,h,t,seed,m=None:R.add(np.stack((a+(b-a)*u,top+h+.010*np.sin(u*9+seed)*np.sin(v*6+seed)**2,c+(e-c)*v),2),t,.5,uv=m,normal=(0,1,0),solid=False)
    cloth(-.98,.30,-.40,.42,.012,'velvet',1);cloth(-.92,.10,-.34,.34,.024,'pattern',2,np.stack((u,v),2)*.996+.002);cloth(.42,.92,-.42,-.02,.014,'swatches',3,np.stack((u,v),2)*.996+.002);cloth(.50,.98,.06,.40,.014,'ledger',5,np.stack((1-u,1-v),2)*.996+.002)
    # The cloth falls over the edge.
    vv=np.linspace(0,1,12)[:,None];uu=np.linspace(0,1,40)[None];R.add(np.stack((-.98+1.28*uu+0*vv,top+.012-.52*vv+0*uu,-.40-.13*np.minimum(1,vv*3)-.028*np.sin(uu*38)*vv),2),'velvet',.5,center=(0,.4,3))
    for s in (-1,1):R.rod([(.20+s*.045,top+.035,.30),(.20+s*.05,top+.035,.22),(.20+s*.012,top+.037,.13),(.20-s*.010,top+.037,.05),(.20-s*.024,top+.034,-.12)],.0095,'iron',6,n=16);a=np.linspace(0,TAU,15);R.rod(np.stack((.20+s*.055+.032*np.cos(a),np.full(15,top+.036),.335+.045*np.sin(a)),1),.007,'gilt',6)
    t=np.linspace(0,1,60);R.rod(np.stack((.30+.55*t+.02*np.sin(t*20),top+.022+.004*np.sin(t*30),.02+.05*np.sin(t*8)),1),.0065,'cream',5,kind=MATTE,solid=False)
    for k,(x,z,t_) in enumerate(((1.05,-.30,'velvet'),(1.05,-.18,'cream'),(1.02,-.05,'leather'),(.98,.10+.35,'velvet'),(-1.08,.36,'cream'),(-1.08,.24,'velvet'))):R.lathe([(0,0),(.030,0),(.032,.008),(.020,.012),(.026,.03),(.026,.055),(.020,.072),(.032,.076),(.030,.084),(0,.084)],(x,top,z),t_,.2,14)
    R.lathe([(0,0),(.06,0),(.075,.03),(.055,.07),(0,.085)],(-1.05,top,-.25),'velvet',.3,18)
    for k in range(14):a=k*2.4;q=.045*np.sqrt((k+.5)/14);R.ball((-1.05+q*np.cos(a),top+.095-.3*q,-.25+q*np.sin(a)),(.006,)*3,'gilt',6,4,solid=False)
    R.at()
    # Two lamps on long pipes hang above it.
    for x in (-4.15,-2.95):R.rod([(x,TOP-.05,4.55),(x,2.42,4.55)],.010,'iron',7);R.lathe([(.02,.30),(.035,.26),(.05,.20),(.17,.03),(.185,0),(.170,.012),(.03,.17),(0,.18)],(x,2.14,4.55),'iron',.4,26);R.lathe([(.186,-.008),(.194,0),(.186,.008)],(x,2.14,4.55),'gilt',seg=26);R.ball((x,2.19,4.55),(.045,.055,.045),'cream',12,8,kind=MATTE,solid=False);R.lights.append((np.array([x,2.10,4.55]),2.4))
    # The sewing machine on its iron treadle.
    R.at(-5.62,3.62,90);R.box((-.52,.50,-.24),(.52,.54,.24),'walnut',.7,.012,.2)
    for s in (-1,1):
        for a,b in (((-.20,FLOOR),(.0,.49)),((.20,FLOOR),(.0,.49)),((-.20,FLOOR),(-.12,.49)),((.20,FLOOR),(.12,.49))):R.rod([(s*.42,a[1]+.02,a[0]),(s*.42,(a[1]+b[1])/2,(a[0]+b[0])/2+.05*np.sign(a[0])),(s*.42,b[1],b[0])],.012,'iron',7,n=10)
        R.rod([(s*.42,FLOOR+.02,-.24),(s*.42,FLOOR+.02,.24)],.016,'iron',7);a=np.linspace(0,TAU,17);R.rod(np.stack((np.full(17,s*.42),.18+.09*np.sin(a),.09*np.cos(a)),1),.008,'gilt',6)
    R.rod([(-.42,.02,0),(.42,.02,0)],.012,'iron',7);R.box((-.20,FLOOR+.07,-.13),(.20,FLOOR+.09,.13),'iron',.4,.006,.2);wheel(R,(.33,.13,.0),.19)
    R.box((-.24,.54,-.085),(.24,.565,.085),'iron',.5,.01,.2);R.rod([(.17,.565,0),(.17,.66,0),(.165,.76,0),(.10,.815,0),(-.05,.82,0),(-.17,.80,0),(-.185,.72,0),(-.185,.655,0)],np.interp(np.linspace(0,1,24),[0,.15,.4,.7,.9,1],[.045,.040,.042,.034,.030,.020]),'iron',12,n=24);R.rod([(-.185,.66,0),(-.185,.57,0)],.005,'gilt',5)
    wheel(R,(.255,.76,0),.075,.018);R.lathe([(0,0),(.018,0),(.020,.005),(.012,.01),(.016,.05),(.02,.055),(0,.06)],(.05,.845,0),'velvet',.2,10);R.rod([(-.02,.83,-.035),(.10,.83,-.035)],.004,'gilt',5)
    R.add(np.stack((-.50+.55*u,.572+.012*np.sin(u*14)*v,-.20+.50*v),2),'swatches',uv=np.stack((u*.33+.002,v*.4+.002),2),normal=(0,1,0),solid=False);R.at()
    P=spin((-5.0,0,3.62),0);R.lathe([(.16,FLOOR+.42),(.17,FLOOR+.44),(.165,FLOOR+.47),(0,FLOOR+.48)],P(np.zeros((1,3)))[0],'leather',.4,20);R.lathe([(.02,FLOOR+.05),(.02,FLOOR+.42)],P(np.zeros((1,3)))[0],'iron',.4,10)
    for j in range(3):a=TAU*j/3;R.rod([P(np.zeros((1,3)))[0]+[0,FLOOR+.16,0],P(np.zeros((1,3)))[0]+[.17*np.cos(a),FLOOR+.01,.17*np.sin(a)]],.012,'iron',6)
    # Boards with samples and plates on the walls.
    framed(R,(2.75-5.4,1.18),(3.85-5.4,2.28),BACK,1,'swatches',.05) if False else None
    framed(R,(2.35,1.22),(3.25,2.42),X,-1,'swatches',.06,'z');framed(R,(3.55,1.22),(4.05,2.42),X,-1,'ledger',.05,'z') if False else None
    framed(R,(2.55,1.30),(3.35,2.35),-X,1,'ledger',.05,'z')
    # The clock of the workshop over the door, with its wheels in sight.
    c=np.array([0,3.72,FRONT-.10]);a=np.linspace(0,TAU,41);R.rod(np.stack((c[0]+.36*np.cos(a),c[1]+.36*np.sin(a),np.full(41,c[2])),1),.030,'gilt',9);g,b=np.meshgrid(np.linspace(.0,.35,6),a);R.add(np.stack((c[0]+g*np.cos(b),c[1]+g*np.sin(b),np.full(g.shape,c[2]+.03)),2),'cream',.5,normal=(0,0,-1),kind=MATTE)
    for k in range(12):b=TAU*k/12;R.rod([c+[.29*np.cos(b),.29*np.sin(b),.02],c+[.325*np.cos(b),.325*np.sin(b),.02]],.007,'iron',5)
    R.rod([c+[0,0,-.0],c+[-.13,.13,0]],.010,'iron',6);R.rod([c,c+[.09,.25,-.005]],.007,'iron',6);R.ball(c,(.03,.03,.02))
    for x,y,r_ in ((.52,-.10,.16),(.70,.12,.11),(-.54,-.08,.18)):wheel(R,c+[x,y,.03],r_,.03,'z',True)
    # Brick shows where the plaster of the end wall was taken down.
    e=ogive(1.35,2.3,3.35)
def wheel(R,c,r,w=.03,axis='x',teeth=False):
    c=np.asarray(c,float);a=np.linspace(0,TAU,41 if not teeth else 61);rr=r*(1+(.07*np.sign(np.sin(a*15)) if teeth else 0));d=(lambda q,k:c+np.stack((0*k,q*np.sin(k),q*np.cos(k)),-1)) if axis=='x' else (lambda q,k:c+np.stack((q*np.cos(k),q*np.sin(k),0*k),-1))
    R.rod(d(rr,a),w*.42,'gilt' if teeth else 'iron',7);R.rod(d(r*.18,a[::5]),w*.45,'gilt',6)
    for j in range(6):k=np.full(3,TAU*j/6);R.rod(c+(d(1.,k)-c)*np.linspace(r*.18,r,3)[:,None],w*.25,'gilt' if teeth else 'iron',5)

def build():
    R=Room();R.lights=[]
    # ------------------------------------------------------------------ shell
    m=np.linspace(-X,X,118);k=np.linspace(BACK,FRONT,110);A,B=np.meshgrid(m,k);R.add(np.stack((A,np.full(A.shape,FLOOR),B),2),'parquet',uv=np.stack((A,B),2)/1.5,normal=(0,1,0))
    A,B=np.meshgrid(np.linspace(-X,X,40),np.linspace(BACK,FRONT,38));R.add(np.stack((A,np.full(A.shape,TOP),B),2),'plaster',uv=np.stack((A,B),2)/2,normal=(0,-1,0))
    rail=.92;W=(.80,1.00,2.85,3.92);mid=4.05
    at=wall(R,(-X,BACK),(X,BACK),'damask',[(X-mid,)+W,(X+mid,)+W],rail,TOP,1.25)
    for s in (-1,1):window(R,at,X+s*mid,*W)
    wall(R,(-X,FRONT),(-X,BACK),'damask',[],rail,TOP,1.25);wall(R,(X,BACK),(X,FRONT),'damask',[],rail,TOP,1.25);wall(R,(X,FRONT),(-X,FRONT),'brick',[],rail,TOP,1.1)
    corners=np.array([(-X,BACK),(X,BACK),(X,FRONT),(-X,FRONT),(-X,BACK)])
    for i in range(4):
        a,b=corners[i],corners[i+1];d=(b-a)/np.hypot(*(b-a));n=-np.array([-d[1],d[0]])*np.sign(np.array([-d[1],d[0]])@((a+b)/2));l=np.hypot(*(b-a));line=lambda y:np.stack((np.linspace(a[0],b[0],30),np.full(30,y),np.linspace(a[1],b[1],30)),1)
        # Panelling in ivory with gold beads.
        R.moulding(line(0),[(.02,FLOOR+.16),(.02,rail)],'oak',.9,(0,0,0));R.moulding(line(0),[(.02,rail-.04),(.055,rail-.02),(.075,rail+.01),(.075,rail+.03),(.03,rail+.05),(0,rail+.05)],'walnut',.8,(0,0,0));R.moulding(line(0),[(.05,FLOOR),(.05,FLOOR+.13),(.035,FLOOR+.16),(.02,FLOOR+.17)],'walnut',.8,(0,0,0))
        R.moulding(line(0),[(0,TOP-.42),(.05,TOP-.40),(.06,TOP-.34),(.03,TOP-.31),(.06,TOP-.24),(.16,TOP-.12),(.24,TOP-.08),(.25,TOP-.01),(.25,TOP)],'walnut',.8,(0,0,0));R.rod(line(TOP-.37)+[n[0]*.062,0,n[1]*.062],.014,'gilt',8);R.rod(line(rail-.06)+[n[0]*.045,0,n[1]*.045],.009,'gilt',6)
        c=int(l/.72);w=l/c
        for j in range(c):
            q=lambda t,y,o:np.stack((a[0]+d[0]*t+n[0]*o,np.broadcast_to(y,np.shape(t)),a[1]+d[1]*t+n[1]*o),-1);t0,t1=w*j+.09,w*(j+1)-.09;y0,y1=FLOOR+.27,rail-.15;t=np.array([t0,t0+.02,t1-.02,t1]);P=np.zeros((4,4,3));lev=np.array([y0,y0+.02,y1-.02,y1])
            for r_ in range(4):P[r_]=q(t,lev[r_],np.where((r_ in(1,2))&np.isin(np.arange(4),(1,2)),.045,.022))
            R.add(P,'oak',.7,center=(a[0]*0-n[0]*20,0,-n[1]*20));e=np.array([(t0,y0),(t1,y0),(t1,y1),(t0,y1),(t0,y0)])
            R.rod(np.concatenate([q(np.linspace(e[z][0],e[z+1][0],4),np.linspace(e[z][1],e[z+1][1],4),.028) for z in range(4)]),.008,'gilt',5)
    # Cast iron carries the roof: slim fluted columns, brackets with rings in them, riveted girders.
    zs=(-4.15,-1.75,1.95,4.25);cap=3.62
    for z in zs:
        for o in (-.10,.10):R.box((-X,TOP-.30,z+o-.012),(X,TOP-.02,z+o+.012),'iron',.9,.004,.45)
        for y in (TOP-.30,TOP-.05):R.box((-X,y-.018,z-.135),(X,y+.018,z+.135),'iron',.9,.006,.45)
        for j in range(34):
            x=-X+.2+j*(2*X-.4)/33
            for o in (-.128,.128):R.ball((x,TOP-.255,z+o*.92),(.016,.016,.012),'iron',6,4,solid=False)
        for s in (-1,1):
            x=s*(X-.13);R.lathe([(.17,FLOOR),(.17,FLOOR+.10),(.14,FLOOR+.13),(.155,FLOOR+.18),(.11,FLOOR+.24),(.082,FLOOR+.30),(.078,1.6),(.070,cap-.44),(.085,cap-.42),(.085,cap-.38),(.070,cap-.36),(.10,cap-.24),(.15,cap-.12),(.165,cap-.06),(.165,cap),(0,cap)],(x,0,z),'iron',.7,20,flute=10)
            for h in (cap-.40,FLOOR+.17,1.02):R.lathe([(.082,-.020),(.100,0),(.082,.020)],(x,h,z),'gilt',seg=18)
            for j in range(8):a=TAU*j/8;R.leaf((x+.075*np.cos(a),cap-.35,z+.075*np.sin(a)),(np.cos(a)*.42,1,np.sin(a)*.42),.20);R.m[-1][:]=TILE['gilt']+32*GILT
            t=np.linspace(0,np.pi/2,14);c=np.stack((s*(X-.13-1.15*(1-np.cos(t))),cap+(TOP-.32-cap)*np.sin(t),np.full(14,z)),1);R.rod(c,.030,'iron',8,.8);R.rod([(s*(X-.13),cap,z),(s*(X-.13),TOP-.3,z)],.055,'iron',10,.8)
            for k,(u,v,q) in enumerate(((.30,.74,.20),(.66,.86,.115),(.12,.42,.085))):a=np.linspace(0,TAU,21);R.rod(np.stack((s*(X-.13-1.15*u)+q*np.cos(a),cap+(TOP-.32-cap)*v+q*np.sin(a)*.98,np.full(21,z)),1),.013,'gilt' if k==1 else 'iron',6)
    for x in (-4.4,-2.2,0,2.2,4.4):R.box((x-.07,TOP-.13,BACK),(x+.07,TOP+.02,FRONT),'walnut',.9,.02,.35)
    # A line shaft from the days when belts drove the machines. Now lamps hang from it.
    R.rod([(-4.75,TOP-.58,-3.9),(-4.75,TOP-.58,4.1)],.028,'iron',10)
    for z in (-3.0,-.3,2.9):R.box((-4.80,TOP-.60,z-.03),(-4.70,TOP-.28,z+.03),'iron',.6,.01,.2);R.lathe([(.045,-.05),(.055,0),(.045,.05)],(-4.75,TOP-.58,z),'gilt',seg=14,place=lambda q,z=z:np.stack((-4.75+(q[...,1]-TOP+.58)*0+(q[...,0]+4.75),TOP-.58+(q[...,2]-z),z+(q[...,1]-TOP+.58)),-1))
    def wheel(c,r,axis,spokes=6,w=.035):
        c=np.asarray(c,float);a=np.linspace(0,TAU,33);d=lambda q,k:c+(np.stack((q*np.cos(k),q*np.sin(k),0*k),-1) if axis=='z' else np.stack((0*k,q*np.sin(k),q*np.cos(k)),-1));R.rod(d(r,a),w*.55,'iron',8);R.rod(d(r*.16,a[::4]),w*.6,'gilt',6)
        for j in range(spokes):k=np.full(4,TAU*j/spokes);R.rod(c+(d(1.,k)-c)*np.linspace(r*.16,r,4)[:,None],w*.32,'iron',6)
    for z,r_ in ((-1.6,.26),(3.6,.34),(1.6,.20)):wheel((-4.75,TOP-.58,z),r_,'z')
    # ------------------------------------------------------------------ dais and rug
    R.lathe([(1.86,FLOOR),(1.86,FLOOR+.07),(1.83,FLOOR+.095),(1.62,FLOOR+.10),(1.62,-.028),(1.60,-.004),(1.56,0),(1.2,0),(.8,0),(.4,0),(.02,0)],(0,0,0),'walnut',.9,72)
    for r,y in ((1.865,FLOOR+.055),(1.625,-.045)):a=np.linspace(0,TAU,73);R.rod(np.stack((r*np.sin(a),np.full(73,y),r*np.cos(a)),1),.012,'gilt',6)
    r,a=np.meshgrid(np.linspace(.02,1.46,20),np.linspace(0,TAU,73));p=np.stack((r*np.sin(a),np.full(r.shape,.012),r*np.cos(a)),2);R.add(p,'rug',uv=np.stack((.5+p[...,0]/1.46*.487,.5+p[...,2]/1.46*.487),2),normal=(0,1,0),kind=VELVET)
    for j in range(150):a=TAU*j/150;d=np.array([np.sin(a),0,np.cos(a)]);R.rod([d*1.45+[0,.014,0],d*1.52+[0,.006,0]],.006,'cream',4,solid=False)
    # ------------------------------------------------------------------ back wall
    vase=[(.05,0),(.075,.01),(.05,.035),(.06,.06),(.11,.14),(.12,.20),(.09,.27),(.05,.32),(.055,.36),(.075,.39),(.068,.392),(.03,.33)]
    def stick(c,h=.26):
        c=np.asarray(c,float);R.lathe([(.055,0),(.06,.012),(.025,.03),(.014,.06),(.024,.10),(.013,.14),(.016,h-.05),(.032,h-.02),(.034,h),(0,h)],c,'gilt',.3,14,26);R.candle(c+[0,h,0],.15)
    framed(R,(-.80,2.98),(.80,4.40),BACK,1,'tapestry',.09)
    for s in (-1,1):
        for q in (-1,1):drape(R,(s*mid+q*.05,4.12,BACK+.10),FLOOR+.03,q*1.30,1,folds=9,tie=1.35,side=1,seed=int(3+s+q))
        pelmet(R,s*mid-1.34,s*mid+1.34,4.22,BACK+.02,1,.40,4)
    # The gallery of gowns: an open cabinet with five arches, a brass rail and lamps of its own.
    gz=BACK+.86;gw=2.32
    R.box((-gw,FLOOR,BACK),(gw,FLOOR+.13,gz),'walnut',.9,.02,.25);R.box((-gw-.04,2.52,BACK),(gw+.04,2.64,gz+.05),'walnut',.9,.03,.25);R.box((-gw-.10,2.64,BACK),(gw+.10,2.70,gz+.11),'walnut',.9,.02,.25);R.rod([(-gw-.06,2.66,gz+.115),(gw+.06,2.66,gz+.115)],.014,'gilt',6)
    u,v=np.meshgrid(np.linspace(-gw,gw,34),np.linspace(FLOOR+.13,2.52,18));R.add(np.stack((u,v,np.full(u.shape,BACK+.06)),2),'cream',.9,normal=(0,0,1))
    for k in range(6):
        x=-gw+.05+k*(2*gw-.1)/5;R.lathe([(.05,FLOOR+.13),(.055,FLOOR+.22),(.034,FLOOR+.30),(.036,1.1),(.030,2.05),(.05,2.14),(.055,2.22),(.055,2.52)],(x,0,gz-.05),'walnut',.6,14,24)
        for h in (1.1,2.08):R.lathe([(.036,-.018),(.050,0),(.036,.018)],(x,h,gz-.05),'gilt',seg=14)
        R.box((x-.02,FLOOR+.13,BACK+.05),(x+.02,2.52,gz-.09),'oak',.8,.008,.3)
    for k in range(5):
        x=-gw+.05+(k+.5)*(2*gw-.1)/5;e=ogive(.40,2.08,2.40);R.rod(np.stack((x+e[:,0],e[:,1],np.full(len(e),gz-.05)),1),.018,'gilt',7);R.ball((x,2.45,gz-.03),(.045,.045,.03),'gilt',12,6);R.box((x-.30,FLOOR+.03,gz-.01),(x+.30,FLOOR+.10,gz+.012),'oak',.6,.008,.2);R.ball((x,FLOOR+.065,gz+.02),(.018,)*3)
        R.lathe([(.05,.02),(.06,0),(.02,-.05),(0,-.05)],(x,2.50,BACK+.45),'gilt',seg=12);R.lights.append((np.array([x,2.38,BACK+.55]),1.6))
    R.rod([(-gw+.06,1.74,BACK+.42),(gw-.06,1.74,BACK+.42)],.014,'gilt',8)
    # A carved sideboard with flowers, candles and two hats on their stands.
    B0=-.33;R.at(X-.42,-3.55,-90)
    # A carved sideboard below the tapestry, flowers and candles on it.
    R.box((-1.15,FLOOR+.12,B0+.05),(1.15,.76,B0+.58),'walnut',.8,.02,.25);R.box((-1.23,.76,B0+.02),(1.23,.82,B0+.65),'marble',1.,.02,.2);R.box((-1.2,FLOOR,B0+.03),(1.2,FLOOR+.13,B0+.62),'walnut',.8,.02,.25)
    for j in range(4):
        x0=-1.08+j*.54;z=B0+.585;R.box((x0+.03,FLOOR+.22,z-.02),(x0+.51,.68,z+.012),'oak',.6,.012,.2)
        e=ogive(.17,.38,.58);e=np.concatenate((e,[[e[-1,0],.02],[e[0,0],.02],e[0]]));R.rod(np.stack((x0+.27+e[:,0],e[:,1],np.full(len(e),z+.018)),1),.010,'gilt',6);R.ball((x0+.27,.26,z+.02),(.05,.05,.02),'gilt',12,6)
        for q in range(6):a=TAU*q/6;R.ball((x0+.27+.055*np.sin(a),.26+.055*np.cos(a),z+.018),(.026,.026,.014),'gilt',8,5)
    for x in (-1.12,-.54,0,.54,1.12):R.lathe([(.035,.1),(.045,.14),(.03,.2),(.028,.55),(.045,.62),(.03,.68),(.05,.75)],(x,0,B0+.60),'gilt',.5,12,24)
    for x,sd in ((-.62,3),(.62,8)):R.lathe(vase,(x,.82,B0+.33),'marble',.6,22,30);R.lathe([(.121,.18),(.127,.20),(.121,.22)],(x,.82,B0+.33),'gilt',seg=22);R.bouquet((x,1.30,B0+.33),.21,13,sd)
    for x in (-1.02,-.30,.30,1.02):stick((x,.82,B0+.30),.30 if abs(x)<.5 else .22)
    for x,t1,t2 in ((-.20,'velvet','cream'),(.24,'walnut','velvet')):
        R.lathe([(.055,0),(.06,.012),(.012,.03),(.012,.22),(.06,.25),(.07,.31),(0,.36)],(x,.82,B0+.34),'gilt',.3,14,22);R.lathe([(.19,.262),(.20,.268),(.115,.282),(.10,.30),(.098,.37),(.07,.40),(0,.405)],(x,.82,B0+.34),t1,.4,26,30);R.lathe([(.102,.292),(.108,.31),(.100,.33)],(x,.82,B0+.34),t2,.3,24);R.rose((x+.09,1.15,B0+.41),.05,x>0,(.5,.6,.6),seed=int(40+x*9))
    R.at()
    # ------------------------------------------------------------------ chandelier
    c=np.array([0,3.62,-1.55]);a=np.linspace(0,TAU,49);R.rod(np.stack((c[0]+.62*np.sin(a),np.full(49,c[1]),c[2]+.62*np.cos(a)),1),.022,'gilt',10);R.lathe([(0,-.20),(.03,-.19),(.045,-.15),(.02,-.10),(.07,-.02),(.09,.05),(.04,.13),(.025,.30),(.04,.40),(.02,.46),(.012,1.0)],c,'gilt',.4,14,40)
    for j in range(8):
        a=TAU*j/8;d=np.array([np.sin(a),0,np.cos(a)]);R.rod([c+[0,-.02,0],c+d*.25+[0,-.13,0],c+d*.50+[0,-.08,0],c+d*.62],.013,'gilt',7,n=14);R.lathe([(.012,0),(.05,.03),(.055,.045),(.02,.045),(.018,.08),(0,.08)],c+d*.62,'gilt',seg=12);R.candle(c+d*.62+[0,.06,0],.13);R.rod([c+d*.62,c+d*.30+[0,.34,0],c+[0,.62,0]],.006,'gilt',5,n=10);R.ball(c+d*.62+[0,-.05,0],(.014,.028,.014))
    # ------------------------------------------------------------------ right wall: fireplace
    fz=.1;fx=X
    R.box((fx-.62,FLOOR,fz-1.12),(fx,1.30,fz-.72),'stone',.9,.025,.16);R.box((fx-.62,FLOOR,fz+.72),(fx,1.30,fz+1.12),'stone',.9,.025,.16);R.box((fx-.72,1.30,fz-1.22),(fx,1.50,fz+1.22),'marble',1.,.03,.16);R.box((fx-.80,1.50,fz-1.30),(fx,1.57,fz+1.30),'stone',.9,.025,.16);R.box((fx-1.05,FLOOR,fz-1.25),(fx,FLOOR+.07,fz+1.25),'marble',1.,.02,.14)
    v,u=np.meshgrid(np.linspace(0,1,18),np.linspace(-1,1,24),indexing='ij');w=1.18-.42*v**.8;dep=.70-.32*v**.7
    R.add(np.stack((fx-dep,1.57+(TOP-1.57)*v,fz+u*w),2),'plaster',1.4,center=(fx+3,2.5,fz))
    for s in (-1,1):o,v_=np.meshgrid(np.linspace(0,1,5),np.linspace(0,1,14));w_=1.18-.42*v_**.8;R.add(np.stack((fx-o*(.70-.32*v_**.7),1.57+(TOP-1.57)*v_,fz+s*w_),2),'plaster',1.4,center=(fx,2.5,fz))
    # Firebox.
    dark=dict(uv=None);z=np.linspace(fz-.72,fz+.72,12);yy=np.linspace(FLOOR+.07,1.30,10);Z,Y=np.meshgrid(z,yy);iron=lambda p:.52+.44*(np.abs(p)*1.7%1)
    R.add(np.stack((np.full(Z.shape,fx-.05),Y,Z),2),'small',uv=np.stack((.02+.44*((Z-fz)/1.44+.5),.52+.44*((Y-FLOOR)/1.5)),2),normal=(-1,0,0),kind=MATTE)
    e=ogive(.70,.72,1.24);e=np.concatenate(([[-.70,FLOOR+.07]],e,[[.70,FLOOR+.07]]));top=np.full(len(e),1.30);vv=np.linspace(0,1,5)[:,None];R.add(np.stack((np.full((5,len(e)),fx-.60),e[:,1]*(1-vv)+np.maximum(top,0)*vv,fz+np.broadcast_to(e[:,0],(5,len(e)))),2),'stone',.9,normal=(-1,0,0))
    for o,r,t in ((.63,.04,'stone'),(.67,.015,'gilt')):R.rod(np.stack((np.full(len(e),fx-o),e[:,1],fz+e[:,0]*1.03),1),r,t,8)
    for s in (-1,1):R.lathe([(.10,FLOOR+.07),(.10,FLOOR+.17),(.07,FLOOR+.21),(.062,.6),(.058,1.02),(.075,1.04),(.09,1.14),(.11,1.24),(.11,1.30)],(fx-.70,0,fz+s*.93),'marble',.7,18);R.lathe([(.075,-.015),(.09,0),(.075,.015)],(fx-.70,1.03,fz+s*.93),'gilt',seg=18)
    for j in range(5):q=(-.24+.12*j);R.rod([(fx-.45+.05*(j%2),FLOOR+.17+.10*(j%2)+.02*j,fz-.38+.05*j),(fx-.28-.04*(j%2),FLOOR+.18+.11*(j%2),fz+.36-.04*j)],.052,'walnut',9);
    R.ball((fx-.36,FLOOR+.10,fz),(.24,.07,.44),'small',18,6,kind=EMBER,solid=False);R.uv[-1]=.52*np.array([1,0])+np.array([.44,.44])*(np.abs(R.uv[-1]*1.7)%1)+np.array([0,.02])
    g=np.random.default_rng(2)
    for j in range(15):R.flame((fx-.36+g.uniform(-.10,.10),FLOOR+.14+g.uniform(0,.08),fz+g.uniform(-.32,.32)),g.uniform(.24,.50),.30)
    for s in (-1,1):R.lathe([(.05,0),(.02,.03),(.018,.25),(.035,.28),(.02,.31),(.03,.36),(0,.40)],(fx-.62,FLOOR+.07,fz+s*.42),'gilt',.3,12,20)
    framed(R,(fz-.52,1.92),(fz+.52,2.86),fx-.62,-1,'painting',.075,'z')
    for z in (-1.05,-.72,.72,1.05):stick((fx-.45,1.57,fz+z),.24)
    R.lathe(vase,(fx-.42,1.57,fz+.42),'marble',.6,18,24);R.bouquet((fx-.42,2.03,fz+.42),.15,8,21,.8)
    # ------------------------------------------------------------------ furniture
    def chair(at_,deg,tile='velvet'):
        P=spin(at_,deg);b=lambda lo,hi,t,r=.05,c=.12:R.box(lo,hi,t,.7,r,c,place=P)
        b((-.33,FLOOR+.36,-.30),(.33,FLOOR+.52,.32),tile,.07);b((-.35,FLOOR+.28,-.32),(.35,FLOOR+.36,.32),'walnut',.02)
        lean=lambda p:P(np.asarray(p)-np.stack((np.zeros(np.shape(p)[:-1]),np.zeros(np.shape(p)[:-1]),.20*np.clip(np.asarray(p)[...,1]-FLOOR-.45,0,2)),-1));R.box((-.31,FLOOR+.46,-.36),(.31,FLOOR+1.22,-.24),tile,.7,.055,.12,place=lean)
        e=ogive(.35,FLOOR+1.12,FLOOR+1.42);e=np.concatenate(([[-.35,FLOOR+.3]],e,[[.35,FLOOR+.3]]));R.rod(np.stack((e[:,0],e[:,1],np.full(len(e),-.30)),1),.030,'walnut',9,place=lean);R.ball((0,FLOOR+1.44,-.30),(.05,.06,.04),place=lean)
        for s in (-1,1):
            R.rod([(s*.36,FLOOR+.74,-.36),(s*.38,FLOOR+.76,-.05),(s*.37,FLOOR+.72,.26),(s*.36,FLOOR+.66,.30)],.032,'walnut',9,n=12,place=P);b((s*.36-.05,FLOOR+.76,-.24),(s*.36+.05,FLOOR+.82,.16),tile,.028)
            for z in (-.29,.29):R.lathe([(.035,0),(.042,.03),(.022,.08),(.034,.16),(.028,.30)]+([(.03,.34),(.022,.5),(.032,.66)] if z>0 else []),(s*.32,FLOOR,z),'walnut',.5,12,22,place=P)
        b((-.24,FLOOR+.52,-.24),(.24,FLOOR+.86,-.10),'linen',.065,.09)
    chair((4.35,0,-1.25),-52);chair((4.45,0,1.55),-125)
    def table(at_,r=.34,h=.62,cloth=True):
        R.lathe([(.20,FLOOR),(.20,FLOOR+.03),(.06,FLOOR+.08),(.035,FLOOR+.2),(.06,FLOOR+.32),(.03,FLOOR+.42),(.08,FLOOR+h-.03)],at_,'walnut',.5,16,30);R.lathe([(0,FLOOR+h-.03),(r,FLOOR+h-.03),(r+.02,FLOOR+h-.01),(r,FLOOR+h+.01),(r*.5,FLOOR+h+.012),(0,FLOOR+h+.012)],at_,'marble',.8,36);return FLOOR+h+.012
    h=table((5.15,0,-1.62),.28);R.lathe(vase,(5.15,h,-1.62),'gilt',.4,18,24);R.bouquet((5.15,h+.46,-1.62),.17,9,31,.2)
    # Dressing table with a gilded mirror, left at the back.
    P=spin((-5.45,0,-3.05),62);b=lambda lo,hi,t,r=.015,c=.2,sc=.7:R.box(lo,hi,t,sc,r,c,place=P);b((-.68,FLOOR+.68,-.26),(.68,FLOOR+.74,.28),'marble',.02);b((-.62,FLOOR+.52,-.22),(.62,FLOOR+.68,.24),'walnut')
    for j in range(3):b((-.58+.40*j,FLOOR+.55,.235),(-.22+.40*j,FLOOR+.65,.25),'oak',.006);R.ball((-.40+.40*j,FLOOR+.60,.262),(.018,)*3,place=P)
    for sx in (-1,1):
        for z in (-.17,.19):R.lathe([(.03,0),(.036,.03),(.02,.07),(.034,.2),(.02,.32),(.036,.46),(.03,.54)],(sx*.56,FLOOR,z),'walnut',.5,12,26,place=P)
    e=ogive(.36,FLOOR+1.28,FLOOR+1.72);e=np.concatenate(([[-.36,FLOOR+.80]],e,[[.36,FLOOR+.80]]));v=np.linspace(0,1,8)[:,None];q=np.stack((np.broadcast_to(e[:,0],(8,len(e))),FLOOR+.80+(e[:,1]-FLOOR-.80)*v,np.full((8,len(e)),-.18)),2);R.add(P(q),'small',uv=np.stack((.75+q[...,0]*.55,.53+.42*(1-(q[...,1]-FLOOR-.8))*.9),2),kind=MIRROR,center=P(np.array([[0,1,-9.]]))[0])
    ring=np.concatenate((e,[e[0]]));R.rod(P(np.stack((ring[:,0],ring[:,1],np.full(len(ring),-.17)),1)),.030,'gilt',9);R.rod(P(np.stack((ring[:,0]*1.13,ring[:,1]+(ring[:,1]-1)*.05,np.full(len(ring),-.185)),1)),.016,'gilt',7);R.ball((0,FLOOR+1.80,-.17),(.07,.06,.03),place=P)
    for sx in (-1,1):q=P(np.array([[sx*.53,FLOOR+.74,-.08]]))[0];stick(q,.24);
    R.lathe([(.05,0),(.055,.01),(.05,.05),(.03,.07),(.012,.09),(.016,.11),(0,.12)],P(np.array([[.26,FLOOR+.74,.10]]))[0],'gilt',.3,14,20);R.lathe([(.035,0),(.04,.05),(.02,.09),(.012,.12),(.02,.14),(0,.17)],P(np.array([[-.28,FLOOR+.74,.12]]))[0],'velvet',.3,14,20);b((.02,FLOOR+.74,.04),(.20,FLOOR+.80,.17),'velvet',.012,.1)
    q=P(np.array([[-.10,FLOOR+.745,.13]]))[0]
    for j in range(16):a=TAU*j/16;R.ball(q+[.05*np.cos(a),.008,.035*np.sin(a)],(.009,)*3,'cream',6,4,kind=MARBLE,solid=False)
    P2=spin((-4.82,0,-2.67),62);R.box((-.26,FLOOR+.36,-.19),(.26,FLOOR+.48,.19),'velvet',.6,.055,.1,place=P2);R.box((-.27,FLOOR+.30,-.20),(.27,FLOOR+.36,.20),'walnut',.6,.015,.2,place=P2)
    for sx in (-1,1):
        for z in (-.15,.15):R.lathe([(.028,0),(.032,.03),(.016,.08),(.028,.18),(.022,.31)],(sx*.22,FLOOR,z),'walnut',.5,10,18,place=P2)
    # The great wardrobe, carved and gilded, on the left.
    x0,z0,z1=-X,-.95,1.05;R.box((x0,FLOOR+.14,z0),(x0+.72,2.42,z1),'walnut',.9,.02,.2);R.box((x0,FLOOR,z0-.05),(x0+.78,FLOOR+.14,z1+.05),'walnut',.9,.02,.2);R.box((x0,2.42,z0-.09),(x0+.84,2.56,z1+.09),'walnut',.9,.03,.2);R.box((x0,2.56,z0-.13),(x0+.90,2.62,z1+.13),'oak',.9,.02,.2)
    t=np.linspace(-1,1,33);u,v=np.meshgrid(t,np.linspace(0,1,6));crest=.36*np.cos(u*np.pi/2)**1.4+.03;R.add(np.stack((np.full(u.shape,x0+.80),2.62+crest*v,.05+u*1.05),2),'walnut',.8,normal=(1,0,0));R.rod(np.stack((np.full(33,x0+.81),2.63+crest[0],.05+t*1.05),1),.026,'gilt',8);R.bouquet
    for q in range(-2,3):
        R.ball((x0+.83,2.70+.17*np.cos(q*.6),.05+q*.17),(.03,.055,.055),'gilt',10,6)
        for w in range(5):a=TAU*w/5;R.ball((x0+.82,2.70+.17*np.cos(q*.6)+.06*np.cos(a),.05+q*.17+.06*np.sin(a)),(.02,.034,.034),'gilt',7,4)
    for d in range(2):
        a=z0+.06+d*.965;b_=a+.915;R.box((x0+.70,FLOOR+.20,a),(x0+.745,2.36,b_),'oak',.9,.012,.2);c=(a+b_)/2
        for lo,hi,w in ((.95,2.0,.33),):
            e=ogive(w,lo+.75,hi+.16);e=np.concatenate((e,[[w,lo-.0],[-w,lo-.0],e[0]]));R.rod(np.stack((np.full(len(e),x0+.755),e[:,1],c+e[:,0]),1),.022,'gilt',8);uu,vv=np.meshgrid(ogive(w,lo+.75,hi+.16)[:,0],np.linspace(0,1,8));yy=lo+(ogive(w,lo+.75,hi+.16)[:,1]-lo)*vv;R.add(np.stack((np.full(uu.shape,x0+.75),yy,c+uu),2),'linen',.8,normal=(1,0,0))
        e=np.array([(a+.12,.05),(b_-.12,.05),(b_-.12,.78),(a+.12,.78),(a+.12,.05)]);R.rod(np.concatenate([np.stack((np.full(4,x0+.75),np.linspace(e[i][1],e[i+1][1],4),np.linspace(e[i][0],e[i+1][0],4)),1) for i in range(4)]),.014,'gilt',6)
        for w in range(6):A_=TAU*w/6;R.ball((x0+.755,.42+.10*np.cos(A_),c+.10*np.sin(A_)),(.016,.055,.055),'gilt',9,5)
        R.ball((x0+.76,.42,c),(.03,.05,.05),'gilt',10,6);R.ball((x0+.775,.98,b_-.05 if d==0 else a+.05),(.022,.03,.022))
    for z in (z0+.02,.05,z1-.02):R.lathe([(.04,FLOOR+.14),(.05,FLOOR+.2),(.032,FLOOR+.3),(.036,1.2),(.03,2.2),(.05,2.3),(.055,2.42)],(x0+.75,0,z),'walnut',.6,14);R.lathe([(.034,-.02),(.048,0),(.034,.02)],(x0+.75,1.2,z),'gilt',seg=14)
    # Folding screen covered with embroidered silk.
    pts=[(-5.95,1.75),(-5.35,2.02),(-5.02,1.50),(-4.42,1.78)]
    for (ax,az),(bx,bz) in zip(pts[:-1],pts[1:]):
        w=np.hypot(bx-ax,bz-az);dirx=np.array([(bx-ax)/w,0,(bz-az)/w]);e=ogive(w/2-.02,1.55,1.86);u=e[:,0]+w/2;v=np.linspace(0,1,12)[:,None];Y=FLOOR+.10+(e[:,1]-FLOOR-.10)*v;base=np.array([ax,0,az])
        n=np.array([-dirx[2],0,dirx[0]])
        for s in (-1,1):R.add(base+u[None,:,None]*dirx+Y[...,None]*np.array([0,1,0])+n*s*.012,'linen',.85,normal=n*s)
        f=np.concatenate((e,[[e[-1,0],FLOOR+.10],[e[0,0],FLOOR+.10],e[0]]));R.rod(base+(f[:,0]+w/2)[:,None]*dirx+f[:,1:2]*np.array([0,1,0]),.026,'gilt',8)
        for q in (0,w):R.lathe([(.02,FLOOR),(.03,FLOOR+.03),(.018,FLOOR+.1)],(ax+dirx[0]*q,0,az+dirx[2]*q),'gilt',seg=8)
    # A chest and folded gowns beside it.
    P=spin((-4.05,0,-4.75),14);R.box((-.55,FLOOR+.06,-.27),(.55,FLOOR+.42,.27),'walnut',.7,.02,.2,place=P);u,v=np.meshgrid(np.linspace(-.56,.56,8),np.linspace(0,np.pi,14));R.add(P(np.stack((u,FLOOR+.42+.15*np.sin(v),.28*np.cos(v)),2)),'oak',.7,center=P(np.array([[0,FLOOR+.3,0]]))[0])
    for x in (-.42,0,.42):t=np.linspace(0,np.pi,12);R.rod(P(np.concatenate(([[x,FLOOR+.08,.285]],np.stack((np.full(12,x),FLOOR+.42+.16*np.sin(t),.29*np.cos(t)),1)))),.016,'gilt',6)
    R.box((-.32,FLOOR+.56,-.18),(.30,FLOOR+.64,.18),'velvet',.6,.035,.08,place=P);R.box((-.26,FLOOR+.64,-.16),(.26,FLOOR+.70,.15),'linen',.6,.028,.08,place=P)
    # ------------------------------------------------------------------ front wall: door, books, bed
    e=ogive(.80,1.75,2.62);e=np.concatenate(([[-.80,FLOOR]],e,[[.80,FLOOR]]));fzz=FRONT
    for s in (-1,1):
        q=ogive(.76,1.75,2.55);q=q[q[:,0]*s>=-1e-9];v=np.linspace(0,1,10)[:,None];Y=FLOOR+(q[:,1]-FLOOR)*v;R.add(np.stack((np.broadcast_to(q[:,0],Y.shape),Y,np.full(Y.shape,fzz-.05)),2),'oak',.8,normal=(0,0,-1))
        for y in (.15,.95,1.65):R.rod([(s*.74,y,fzz-.07),(s*.45,y,fzz-.075),(s*.25,y+.06,fzz-.075),(s*.18,y,fzz-.075),(s*.25,y-.06,fzz-.075)],.016,'gilt',6,n=16)
        for x in (.19,.38,.57):R.rod([(s*x,FLOOR+.02,fzz-.052),(s*x,2.1-.45*x,fzz-.052)],.010,'walnut',5)
        R.rod(np.stack((s*.10+.045*np.sin(np.linspace(0,TAU,17)),.86+.045*np.cos(np.linspace(0,TAU,17)),np.full(17,fzz-.10)),1),.010,'gilt',6)
    for o,r,t in ((.06,.075,'stone'),(.11,.022,'gilt')):R.rod(np.stack((e[:,0]*(1+.02),e[:,1]+.02,np.full(len(e),fzz-o)),1),r,t,10)
    for s in (-1,1):drape(R,(s*.55,2.95,fzz-.14),FLOOR+.03,s*.85,-1,folds=6,tie=1.2,side=1,seed=11+s)
    pelmet(R,-1.35,1.35,3.0,fzz-.05,-1,.30,4)
    bx=4.9;R.box((bx-1.0,FLOOR,fzz-.42),(bx+1.0,FLOOR+.12,fzz),'walnut',.8,.02,.25);R.box((bx-1.06,2.55,fzz-.48),(bx+1.06,2.67,fzz),'walnut',.8,.025,.25)
    for x in (-1.0,0,1.0):R.box((bx+x-.04,FLOOR+.12,fzz-.40),(bx+x+.04,2.55,fzz),'walnut',.8,.01,.25);R.lathe([(.04,FLOOR+.12),(.045,FLOOR+.2),(.028,FLOOR+.3),(.028,2.3),(.045,2.45),(.045,2.55)],(bx+x,0,fzz-.41),'walnut',.5,12)
    for j in range(5):
        y=FLOOR+.12+j*.50;R.box((bx-1.0,y,fzz-.38),(bx+1.0,y+.035,fzz),'walnut',.8,.008,.25)
        for s in (0,1):u,v=np.meshgrid(np.linspace(0,1,9),np.linspace(0,1,4));x=bx-.96+s*1.0+.92*u;R.add(np.stack((x,y+.40-.365*v,np.full(u.shape,fzz-.30+.02*(j%2))),2),'books',uv=np.stack((.02+.96*u,.5*((j+s)%2)+.03+.455*v),2),normal=(0,0,-1))
    workshop(R)
    # Sconces between the windows and the corners.
    for x,z,dx,dz in ((-X,-1.75,1,0),(X,-1.75,-1,0),(-X,4.25,1,0),(X,4.25,-1,0)):
        base=np.array([x+dx*.21,1.95,z+dz*.2]);R.ball(base,(.03,.09,.06) if dx else (.06,.09,.03))
        for s in (-1,1):q=base+[dx*.16,.10,s*.15];R.rod([base,base+[dx*.10,-.06,s*.08],base+[dx*.16,-.02,s*.15],q],.011,'gilt',7,n=12);R.lathe([(.012,0),(.04,.02),(.042,.032),(0,.032)],q,'gilt',seg=10);R.candle(q+[0,.03,0],.12)
    return R

# ---------------------------------------------------------------------- light
CELL=.05
def voxels(R,p,q,solid):
    lo=np.array([-X-.7,FLOOR-.15,BACK-.7]);dim=np.ceil((np.array([X+.7,TOP+.15,FRONT+.7])-lo)/CELL).astype(int);return lo,dim
def _gather(a):
    grid,light,lo,dim,p,n,dirs,far=a;flat=light.reshape(-1,light.shape[-1]);out=np.zeros((len(p),light.shape[-1]));opened=np.zeros(len(p));total=np.zeros(len(p));o=(p+n*CELL*1.35-lo)/CELL
    for d in dirs:
        w=n@d;act=np.nonzero(w>.06)[0]
        if not len(act):continue
        total[act]+=w[act];opened[act]+=w[act];x=o[act].copy();x+=d*.4
        for k in range(1,far):
            i=x.astype(np.int32);ok=((i>=0)&(i<dim)).all(1)
            if not ok.all():act=act[ok];x=x[ok];i=i[ok]
            if not len(act):break
            j=(i[:,0]*dim[1]+i[:,1])*dim[2]+i[:,2];hit=grid[j]
            if hit.any():
                h=act[hit];out[h]+=w[h,None]*flat[j[hit]]
                if k<26:opened[h]-=w[h]*(1-k/26)
                keep=~hit;act=act[keep];x=x[keep]
                if not len(act):break
            x+=d*(1. if k<40 else 1.6)
    return out/np.maximum(total,1e-6)[:,None],opened/np.maximum(total,1e-6)
def _direct(a):
    grid,lo,dim,p,n,job=a;o=p+n*CELL*1.35;res=np.zeros(len(p))
    for kind,q,power in job:
        q=np.asarray(q)
        if kind=='sun':d=np.broadcast_to(q,p.shape);far=np.full(len(p),14.);w=np.maximum(n@q,0)*power
        else:d=q-o;far=np.linalg.norm(d,axis=1);d=d/np.maximum(far,1e-6)[:,None];w=np.maximum((n*d).sum(1)*.92+.08,0)*power/(far*far+.10)
        act=np.nonzero(w>1e-4)[0];x=(o[act]-lo)/CELL;v=d[act];left=far[act]/CELL-2.2
        for k in range(300):
            if not len(act):break
            i=x.astype(np.int32);outside=((i<0)|(i>=dim)).any(1);done=outside|(left<=k)
            if done.any():
                if kind=='sun':res[act[outside]]+=w[act[outside]]
                else:res[act[done]]+=w[act[done]]
                act=act[~done];x=x[~done];v=v[~done];left=left[~done];i=i[~done]
                if not len(act):break
            hit=grid[(i[:,0]*dim[1]+i[:,1])*dim[2]+i[:,2]]
            if hit.any():keep=~hit;act=act[keep];x=x[keep];v=v[keep];left=left[keep]
            x=x+v
    return res
def bake(R,sheet,pool):
    p=np.concatenate(R.p);n=np.concatenate(R.n);m=np.concatenate(R.m);q=np.concatenate(R.q);solid=np.concatenate(R.solid);uv=np.concatenate(R.uv);kind=m//32;tile=m%32
    small=sheet.astype(float)/255;small=small**2;alb=np.full((32,3),.3)
    for k in range(16):alb[k]=small[k//4*512:k//4*512+512,k%4*512:k%4*512+512].mean((0,1))
    alb[16]=small[:1024,2048:3072].mean((0,1));alb[17]=small[1024:,2048:3072].mean((0,1));
    for k in range(8):alb[18+k]=small[k//2*512:k//2*512+512,3072+k%2*512:3584+k%2*512].mean((0,1))
    grey=alb@[.3,.59,.11]
    lo,dim=voxels(R,p,q,solid);total=int(np.prod(dim))
    # Every face is sampled finely enough to leave no hole.
    f=q[solid];c=p[f];size=np.maximum(np.linalg.norm(c[:,1]-c[:,0],axis=1),np.linalg.norm(c[:,2]-c[:,1],axis=1));size=np.maximum(size,np.maximum(np.linalg.norm(c[:,3]-c[:,2],axis=1),np.linalg.norm(c[:,0]-c[:,3],axis=1)))
    cells=[];faces=[];spots=[]
    for steps in (1,2,4,8,16,32,64):
        pick=np.nonzero((size/CELL<=steps*.9)&(size/CELL>(steps*.45 if steps>1 else -1)))[0]
        if not len(pick):continue
        t=(np.arange(steps+1))/steps if steps>1 else np.array([.25,.75]);a,b=np.meshgrid(t,t);w=np.stack(((1-a)*(1-b),(1-a)*b,a*b,a*(1-b)),2).reshape(-1,4)
        pts=np.einsum('kj,fjc->fkc',w,c[pick]);i=((pts-lo)/CELL).astype(int);cells.append(((i[...,0]*dim[1]+i[...,1])*dim[2]+i[...,2]).ravel());faces.append(np.repeat(pick,len(w)));spots.append(np.tile(w,(len(pick),1)))
    assert size.max()/CELL<=64*.9,size.max()
    cells=np.concatenate(cells);faces=np.concatenate(faces);spots=np.concatenate(spots)
    pane=kind[f[:,0]]==PANE;grid=np.zeros(total,bool);grid[cells]=True;clear=np.zeros(total,bool);clear[cells[~pane[faces]]]=True
    # The hole in the wall behind the glass must not be closed for the sun.
    g=np.random.default_rng(1);suns=[('sun',unit(SUN+g.normal(size=3)*.022),1/10) for _ in range(10)]
    fire=[('lamp',(X-.42+g.uniform(-.1,.1),FLOOR+.35+g.uniform(-.1,.25),.1+g.uniform(-.28,.28)),1/8) for _ in range(8)]
    chandelier=[l for l,_ in R.lights if abs(l[1]-3.84)<.12 and abs(l[2]+1.55)<.8];rest=[l for l,_ in R.lights if not any(l is c_ for c_ in chandelier)]
    candles=[('lamp',l,.34) for l in chandelier[::2]]+[('lamp',l,.10) for l in rest]
    parts=np.array_split(np.arange(len(p)),pool._max_workers*3);jobs=[(clear if job is suns else grid,lo,dim,p[i],n[i],job) for job in (suns,fire,candles) for i in parts]
    got=list(pool.map(_direct,jobs));k=len(parts);direct=np.stack([np.concatenate(got[j*k:(j+1)*k]) for j in range(3)],1)
    # Light that falls on a surface goes on from there, twice.
    emit=np.zeros((len(p),3));emit[kind==PANE,0]=1.15
    a=(np.arange(96)+.5);z=1-2*a/96;ang=a*2.399963;dirs=np.stack((np.sqrt(1-z*z)*np.cos(ang),z,np.sqrt(1-z*z)*np.sin(ang)),1);bounce=np.zeros_like(direct)
    weight=np.bincount(cells,minlength=total)
    for turn in range(2):
        surface=np.where((kind==PANE)[:,None],emit,(direct*np.array([3.2,1,1])+bounce)*grey[tile][:,None]);value=(surface[f[faces]]*spots[...,None]).sum(1);light=np.stack([np.bincount(cells,value[:,j],total)/np.maximum(weight,1) for j in range(3)],1)
        got=list(pool.map(_gather,[(grid,light,lo,dim,p[i],n[i],dirs[turn::2] if turn==0 else dirs,230) for i in parts]));bounce=np.concatenate([b for b,_ in got]);opened=np.concatenate([o for _,o in got])
    return p,n,uv,m,np.concatenate(R.sway),q,direct*np.array([3.2,1,1])+bounce,opened

def pack(sheet):
    """salon.bin: counts, then vertices of 28 bytes and quads."""
    from concurrent.futures import ProcessPoolExecutor
    import os
    from . import racks
    R=build();spans=[]
    # Plain gowns on every hook take part in the light. What reaches them is given to the real ones later.
    for x,top,z,deg,mode,prop in hooks():
        P,N,T,Q=racks.shape(racks.generic(),mode);R.at(x,z,deg);R.prop=90;spans.append((R.count,len(P)));P=R.put(P+[0,top,0]);N=N@R.T[0].T;R.at()
        R.p.append(P);R.n.append(N);R.uv.append(T*.4+.3);R.m.append(np.full(len(P),TILE['velvet']+32*VELVET));R.sway.append(np.zeros(len(P)));R.q.append(Q+R.count);R.solid.append(np.ones(len(Q),bool));R.group.append(np.full(len(Q),90));R.count+=len(P);R.prop=0
    with ProcessPoolExecutor(min(10,os.cpu_count() or 4)) as pool:p,n,uv,m,sway,q,light,opened=bake(R,sheet,pool)
    v=np.zeros(len(p),np.dtype([('p','<f4',3),('c','u1',4),('t','<f4',2),('m','<i2',2),('n','i1',4)]));v['p']=p;v['t']=uv;v['m'][:,0]=m;v['m'][:,1]=np.rint(np.clip(sway,0,1)*255);v['n'][:,:3]=np.rint(n*127)
    v['c'][:,:3]=np.rint(np.sqrt(np.clip(light/4,0,1))*255);v['c'][:,3]=np.rint(np.clip(opened,0,1)*255);assert v.itemsize==32
    fall=np.stack([v['c'][a:a+b] for a,b in spans]) if len({b for _,b in spans})==1 else [v['c'][a:a+b] for a,b in spans]
    # The gowns were only there for the light. Everything else is kept in the order of its props, flames at the end.
    g=np.concatenate(R.group);g=np.where(m[q[:,0]]//32==FLAME,80,np.where(m[q[:,0]]//32==MIRROR,np.where(g==4,70,g),g));keep=g!=90;end=min(a for a,_ in spans);assert q[keep].max()<end;q=q[keep];g=g[keep];o=np.argsort(g,kind='stable');q=q[o];g=g[o];v=v[:end]
    head=[]
    for k in np.unique(g):i=np.nonzero(g==k)[0];c=p[q[i].ravel()];head.append((int(k),int(i[0]),len(i),*((c.min(0)+c.max(0))/2),float(np.linalg.norm(c[:,[0,2]]-(c.min(0)+c.max(0))[[0,2]]/2,axis=1).max())))
    x,z,deg=MIRROR_AT
    return struct.pack('<4siii3f',b'FFS2',len(v),len(q),len(head),x,z,deg)+b''.join(struct.pack('<iii4f',*h) for h in head)+v.tobytes()+q.astype('<i4').tobytes(),np.stack([np.resize(f,(fall_size(spans),4)) for f in fall])
def fall_size(spans):return max(b for _,b in spans)
