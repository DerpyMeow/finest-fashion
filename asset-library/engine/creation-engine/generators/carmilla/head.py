"""Her head: one skin from the crown to the throat, shaped in centimeters, and the painting that lies on it.

X to her left, Y down from the crown, Z forward from the middle of the skull. The painting and the shape read the same curves, so lids, brows and lips lie where the relief is.
The first cloth is the open face, the second the same face with closed eyes. The game changes them when she blinks."""
import numpy as np
from numpy import sin,cos,pi
from ..core import Mesh,join,unit,TAU
from ..materials import rgb
from . import measures as M
from .form import ease,bell,curve,table,sheet,rod
# height, half width, front, back, squareness. The front is the face without nose, lips and sockets.
SKULL=[(0.0,.2,.2,.2,2.),(.12,1.7,1.9,2.0,2.),(.5,3.3,3.9,4.1,2.),(1.3,4.9,5.9,6.4,2.05),(2.6,6.1,7.5,8.2,2.1),(4.4,6.85,8.55,9.4,2.15),(6.6,7.12,9.05,9.75,2.2),(8.8,7.02,9.18,9.6,2.25),(10.6,6.78,8.92,9.1,2.25),(12.6,6.62,8.78,8.1,2.22),
       (14.4,6.36,8.72,7.2,2.16),(16.2,5.86,8.66,6.2,2.05),(18.0,5.34,8.62,5.4,1.90),(19.4,4.98,8.62,5.0,1.78),(20.6,4.70,8.62,4.7,1.68),(21.6,4.42,8.50,4.5,1.60),(22.2,4.20,8.12,4.3,1.56),(22.5,3.95,7.55,4.1,1.56)]
# Almond of the eye. x from the middle of the face, Y. Inner corner first.
UPPER=[(1.62,11.74),(2.10,11.44),(2.85,11.12),(3.70,10.94),(4.50,10.86),(5.10,10.86),(5.56,10.90)];LOWER=[(1.62,11.74),(2.15,11.82),(2.95,11.88),(3.80,11.80),(4.55,11.52),(5.12,11.16),(5.56,10.90)]
CREASE=[(2.02,11.02),(2.80,10.52),(3.70,10.28),(4.60,10.28),(5.35,10.50),(5.75,10.72)];BROW=[(1.30,9.62),(2.2,9.30),(3.5,8.74),(4.7,8.34),(5.6,8.30),(6.35,8.58)]
SHUT=[(1.62,11.74),(2.15,11.86),(2.95,11.92),(3.80,11.84),(4.55,11.58),(5.12,11.22),(5.56,10.92)];IRIS=(3.50,11.27,.62)
LIPTOP=[(0,17.98),(.30,17.82),(.62,17.76),(1.05,17.96),(1.65,18.28),(2.22,18.52)];LIPMID=[(0,18.52),(.5,18.50),(1.1,18.53),(1.7,18.52),(2.22,18.52)];LIPLOW=[(0,19.42),(.5,19.40),(1.05,19.18),(1.65,18.84),(2.22,18.52)]
def line(points,x):p=curve(points,120);o=np.argsort(p[:,0]);return np.interp(x,p[o,0],p[o,1])
def features(x,Y):
    """How far the front of the face stands out, for points seen from in front."""
    ax=abs(x);d=np.zeros(np.broadcast(x,Y).shape)
    # Forehead and the edge of the brow. The sockets lie deep behind it.
    d+=.16*bell(ax-2.9,2.4)*bell(Y-5.6,2.0);d+=.50*bell(Y-(9.45-.16*np.clip(ax-1,0,5)),.72)*bell(ax-2.9,2.5);d-=.30*bell(ax,.9)*bell(Y-8.6,.7)
    d-=1.28*np.exp(-((ax-3.0)/2.05)**2-((Y-11.15)/1.28)**2);d-=.58*bell(ax-1.55,.62)*bell(Y-11.0,.95)
    # Nose: a straight narrow ridge with a fine tip and small wings.
    h=np.interp(Y,[8.4,9.4,10.4,11.4,12.6,13.8,14.9,15.55,15.95,16.25,16.6,17.1],[0,.36,.84,1.22,1.58,1.94,2.28,2.44,2.24,1.36,.50,0]);w=np.interp(Y,[8.4,10.4,12.0,13.6,14.8,15.6,16.2,17],[1.3,.66,.62,.70,.82,.92,.92,.9]);k=np.interp(Y,[9,11,14,15.4],[1.7,1.55,1.6,1.9]);d+=h*np.exp(-(ax/w)**k)
    d+=.62*bell(ax-1.12,.46)*bell(Y-15.72,.52);d-=.50*bell(ax-.58,.30)*bell(Y-16.24,.17);d-=.16*bell(ax-1.66,.22)*bell(Y-15.75,.55)
    # Cheekbones high and wide, a long plane falls away below them.
    d+=.62*np.exp(-((ax-4.55)/1.45)**2-((Y-13.05+.10*(ax-4.5))/.98)**2);d-=.62*np.exp(-((ax-4.15)/1.35)**2-((Y-16.7)/1.75)**2);d+=.10*bell(ax-2.3,.9)*bell(Y-14.4,1.0)
    # Lips on the round of the teeth, the groove above and the hollow over a small firm chin.
    d+=.42*np.exp(-(ax/2.5)**2-((Y-18.4)/1.6)**2);d-=.13*bell(ax,.26)*bell(Y-17.15,.55);d+=.07*bell(ax-.42,.16)*bell(Y-17.2,.55)
    t,m,l=(line(q,np.minimum(ax,2.22)) for q in(LIPTOP,LIPMID,LIPLOW));side=ease((2.42-ax)/.7);up=np.clip((Y-t)/np.maximum(.05,m-t),-.6,1.);lo=np.clip((l-Y)/np.maximum(.05,l-m),-.5,1.)
    d+=side*np.where(Y<m,.46*ease((up+.35)/1.0)*(1-.55*ease((up-.55)/.45)),.54*ease((lo+.35)/.95)*(1-.62*ease((lo-.55)/.45)));d-=.15*side*bell(Y-m,.09);d-=.10*bell(ax-2.35,.24)*bell(Y-18.55,.30)
    d-=.40*bell(ax,1.7)*bell(Y-20.05,.52);d+=.52*np.exp(-(ax/1.35)**2-((Y-21.35)/.80)**2)
    return d
def almond(x,Y):
    """Above 0 inside the opening of the eye, in centimeters from its nearer lid."""
    ax=np.clip(abs(x),1.62,5.56);u,l=line(UPPER,ax),line(LOWER,ax);dx=abs(x)-ax;dy=np.maximum(np.maximum(u-Y,Y-l),0);return np.where((dx==0)&(dy==0),np.minimum(Y-u,l-Y),-np.hypot(dx,dy))
ROWS=np.r_[.0,.02,.07,.16,.3,.5,.8,1.2,1.7,2.3,3.0,3.8,4.7,5.6,6.4,7.1,7.7,np.arange(8.1,10.2,.24),np.arange(10.3,12.2,.105),np.arange(12.3,15.0,.27),np.arange(15.1,17.4,.125),np.arange(17.45,19.7,.095),np.arange(19.8,22.0,.2),22.1,22.25,22.4,22.5]
def columns():
    """Directions round the head, closest together over eyes and nose."""
    t=np.r_[np.linspace(0,.16,9),np.linspace(.18,.62,24)[0:],np.linspace(.66,1.05,10),np.linspace(1.14,2.2,10),np.linspace(2.36,pi,7)];return np.r_[-t[:0:-1],t]
A=columns()
def rise(a,Y):
    """The line of the jaw climbs from the chin to the ear, and so do the rings that make it."""
    return 5.0*ease((Y-13.5)/8.5)*((1-cos(a))/2)**.85
def eyeball(ax,Y):return np.sqrt(np.maximum(.2,1.72**2-(ax-3.55)**2*.62-(Y-11.38)**2))+6.62
def surface(a,Y):
    a,Y=np.broadcast_arrays(np.asarray(a,float),np.asarray(Y,float));w,f,b,p=table(SKULL,Y);Y=Y-rise(a,Y);s,c=sin(a),cos(a);e=2/p;x=np.sign(s)*abs(s)**e*w;z=np.sign(c)*abs(c)**e*np.where(c>0,f,b)
    # Temples are flat, the angle of the jaw is drawn, and the face narrows below the cheekbones.
    ax=abs(x);face=ease((c-.10)/.55);x=x*(1-.055*bell(Y-9.6,1.5)*bell(c-.35,.45)+.030*bell(Y-13.0,1.1)*bell(c-.42,.35)-.045*bell(Y-16.6,1.5)*bell(c-.45,.35)+.045*bell(Y-18.6,1.1)*bell(c-.05,.40))
    z=z+face*features(x,Y)
    # The eye is a ball of its own behind the lids. Lids lie on it and have a thickness.
    d=almond(x,Y);ball=eyeball(ax,Y);q=np.clip(ax,1.62,5.56);inside=ease((d+.05)/.10);lid=ball+.15+.10*bell(Y-line(UPPER,q)+.12,.16)*ease((ax-1.4)/.5)*ease((6.-ax)/.6)
    over=ease(1+np.minimum(0,d)/.95)*ease((c-.1)/.2);z=z*(1-over)+np.maximum(lid,z*.35+lid*.65)*over;z=z*(1-inside*(c>0))+ball*inside*(c>0);q=line(CREASE,np.clip(ax,2.02,5.75));z=z-.13*bell(Y-q,.12)*ease((ax-1.9)/.6)*ease((6.0-ax)/.6)*(c>0)
    return x,Y,z
def under():
    """The underside of the jaw runs back into the throat."""
    x,Y,z=surface(A,np.full(A.shape,22.5));t=np.linspace(0,1,12)[1:,None];s,c=sin(A),cos(A);nx=3.75*s;nz=np.where(c>0,2.9,4.0)*c-1.4;ny=24.3-5.6*((1-c)/2)
    k=ease(t);px=x*(1-k)+nx*k;pz=z*(1-t**1.25)+nz*t**1.25;py=Y+(ny-Y)*t**1.5;return np.stack([px,py,pz],-1)
def place(p):
    """From centimeters to model pixels. She carries her head level, a little forward of the spine."""
    p=np.asarray(p,float);return np.stack([p[...,0]*M.CM,M.CROWN+p[...,1]*M.CM,-(p[...,2]*M.CM)+.12],-1)
def uv():
    """Half of the picture belongs to the face. Texture places follow the rows and columns, so the painting can find them again."""
    w=np.gradient(A)**.72;u=np.r_[0,((w[1:]+w[:-1])/2).cumsum()];u=.012+.976*u/u[-1];r=np.r_[ROWS,22.7+np.arange(11)*.2];g=np.gradient(r)**.72;v=np.r_[0,((g[1:]+g[:-1])/2).cumsum()];return u,.012+.976*v/v[-1]
def skin():
    x,Y,z=surface(A[None],ROWS[:,None]);p=np.concatenate([np.stack([x,Y,z],-1),under()]);u,v=uv();q=place(p);return sheet(q,v[:,None],u[None],closed=True,toward=(0,-3,0))
def ear(side):
    """A long ear that ends in a point and lies close, with rim, inner ridge, hollow and lobe."""
    s=np.linspace(0,1,27);k=np.linspace(0,1,9)[:,None];rim=curve([(0,16.0),(-.55,15.75),(-1.15,14.6),(-1.85,12.9),(-2.75,11.0),(-3.75,8.75),(-2.25,9.85),(-.85,10.45),(.05,11.35),(.42,12.7),(.30,14.6),(0,16.0)],60);c=np.array([-.45,13.4])
    a=np.linspace(0,1,60)[None];r=np.array([0,.25,.46,.62,.74,.84,.92,.98,1.])[:,None];q=c+(rim[None]-c)*r[...,None];out=np.array([-.05,-.10,-.02,.16,.14,.10,.30,.34,.16])[:,None]+0*a;back=np.clip(.2-q[...,0],0,5);X=6.22+.52*back**.9+out+.10*np.clip(11.-q[...,1],0,3);f=sheet(place(np.stack([side*X,q[...,1],q[...,0]-.75],-1)),.5,toward=(0,M.CROWN+13*M.CM,0))
    w=np.array([0,.35,.8,1.4])[:,None];b=np.stack([side*(X[-1]-.02-w),c[1]+(rim[None,:,1]-c[1])*(1-.16*w),c[0]+(rim[None,:,0]-c[0])*(1-.22*w)-.75],-1);n=sheet(place(b),.5,toward=(side*20,M.CROWN+13*M.CM,3.));return [f,n]
def lashes(side,shut=False):
    """Fine dark lashes that grow longer towards the outer corner."""
    out=[]
    for i,x in enumerate(np.linspace(2.5,5.45,11)):
        k=(x-2.5)/2.95;Y=float(line(UPPER,x));p0=eye_point(x,Y-.02,.10);L=.30+.62*k**1.4;d=unit(np.array([.10+.95*k,-.34-.26*k,1.0-.55*k]));q=[p0,p0+d*L*.5+[0,.05,0],p0+d*L+[0,-.16*L,0]];w=curve(np.array(q)*[side,1,1],7);out.append(rod(place(w),np.array([.040,.032,.016,.003])*M.CM*1.1,4,.7,.3))
    return out
def eye_point(x,Y,off=0.):
    return np.array([x,Y,float(eyeball(x,Y))+.17+off])
def head():
    yield 'face',skin()
    yield 'skin',join([m for s in(-1,1) for m in ear(s)])
    yield 'lash',join([m for s in(-1,1) for m in lashes(s)])

# ---------------------------------------------------------------- the painting
SKIN='#efe6ea';SHADE='#b9a5c6';BLUSH='#d9a3b0'
def paint(res=512,shut=False):
    u,v=uv();g=(np.arange(res)+.5)/res;a=np.interp(g,u,A)[None];r=np.r_[ROWS,22.7+np.arange(11)*.2];Y=np.interp(g,v,r)[:,None];x,y_,z=surface(a,np.minimum(Y,22.5));ax=abs(x);front=ease((cos(a)-.05)/.3)*(Y<22.6);low=ease((Y-22.1)/.6)+0*x;Y=y_+np.maximum(0,Y-22.5)
    img=np.ones((res,res,3))*rgb(SKIN);px=.030
    def mix(c,w):
        nonlocal img
        w=np.clip(w,0,1)[...,None];img=img*(1-w)+(rgb(c) if isinstance(c,str) else c)*w
    # Shade in the hollows, taken from the relief itself, in lavender. Never darker than a veil.
    def soft(q,n):
        for _ in range(n):q=(np.roll(q,1,0)+np.roll(q,-1,0)+2*q)/4;q=(np.roll(q,1,1)+np.roll(q,-1,1)+2*q)/4
        return q
    deep=np.clip((soft(z,60)-z)*1.1,0,1)*front;mix(SHADE,.50*deep)
    mix('#a58db8',.42*front*np.exp(-((ax-2.6)/1.7)**2-((Y-10.75)/.62)**2));mix('#9c83ae',.30*front*bell(ax-1.55,.55)*bell(Y-10.8,.9));mix(SHADE,.34*front*np.exp(-((ax-4.5)/1.25)**2-((Y-15.6)/1.5)**2));mix(SHADE,.42*front*bell(Y-20.1,.36)*bell(ax,1.1));mix(SHADE,.50*low);mix('#a893bb',.34*front*bell(Y-16.42,.26)*bell(ax,1.2));mix(BLUSH,.13*front*np.exp(-((ax-4.7)/1.2)**2-((Y-13.5)/.9)**2))
    mix('#fdf8fa',.50*front*bell(ax,.30)*ease((Y-10.2)/1.2)*ease((15.6-Y)/.5));mix('#fdf8fa',.35*front*np.exp(-((ax-4.6)/1.0)**2-((Y-12.75)/.42)**2));mix('#fbf4f8',.30*front*bell(ax,.8)*bell(Y-21.2,.5));mix('#fbf4f8',.25*front*bell(Y-9.75,.3)*bell(ax-4,1.4))
    # Nostrils
    mix('#6b4152',.85*front*np.exp(-((ax-.60)/.26)**2-((Y-16.24)/.11)**2))
    q=np.clip(ax,1.62,5.56);up,lo,cr=line(UPPER,q),line(LOWER,q),line(CREASE,np.clip(ax,2.02,5.75));on=front*(ax>1.5)*(ax<5.8)
    # Smoke on the lid: dark garnet at the lashes, soft into the crease and out to the temple.
    lid=on*ease((up-Y)/.05)*ease((Y-cr+.42)/.55);mix('#6d3247',.62*lid*(.35+.65*ease((ax-2.2)/2.6)));mix('#2e1420',.62*on*np.exp(-np.clip(up-Y,0,9)/.20)*(Y<up+.05)*ease((ax-1.7)/1.3));mix('#4a1f30',.45*on*bell(Y-cr,.075)*ease((ax-2.1)/.6)*ease((5.9-ax)/.5));mix('#7c5068',.34*on*np.exp(-np.clip(Y-lo,0,9)/.26)*(Y>lo-.05)*ease((ax-2)/2))
    if not shut:
        d=almond(x,Y);w=front*ease((d+.02)/.05);mix('#d9cad3',w);mix('#8f7488',w*.62*np.exp(-np.clip(Y-up,0,9)/.20));mix('#b79aa8',w*.5*(bell(ax-1.75,.22)+bell(ax-5.38,.28)))
        X,Q,R=IRIS;rad=np.hypot(ax-X,Y-Q);ang=np.arctan2(Y-Q,ax-X);iris=w*ease((R-rad)/.05);t=np.clip(rad/R,0,1)[...,None];fibre=(.5+.5*cos(23*ang+3*sin(5*ang)))[...,None]
        c=rgb('#f0b45a')*(1-ease((t-.25)/.45))+rgb('#b3202c')*ease((t-.25)/.45);c=c*(.82+.28*fibre*(1-t))*(1-.62*ease((t-.80)/.18));c=c*(1-.45*np.exp(-np.clip(Y-up,0,9)/.22))[...,None]+0;img=img*(1-iris[...,None])+c*iris[...,None];mix('#120408',w*np.exp(-(((ax-X)/.17)**2+((Y-Q)/.30)**2)**3));mix('#ffffff',w*np.exp(-(np.hypot(x-np.sign(x)*X-.17,Y-Q+.20)/.115)**4))
        mix('#c98d99',w*bell(ax-1.72,.12)*.8)
        mix('#170a10',on*bell(Y-up+.035,.085*1.0)*ease((ax-1.58)/.5)*1.3);mix('#170a10',on*.8*bell(Y-up,.045));mix('#3c1c28',on*.60*bell(Y-lo-.02,.05)*ease((ax-2.6)/1.6))
    else:
        s=line(SHUT,q);skinlid=front*ease((almond(x,Y)+.05)/.08);mix('#dccbd6',skinlid);mix('#6d3247',.55*skinlid*ease((ax-2.0)/2.6));mix('#170a10',on*1.3*bell(Y-s,.085)*ease((ax-1.58)/.4))
    # The outer corner is drawn out in a fine wing.
    k=np.clip((ax-5.2)/1.15,0,1);mix('#170a10',front*(ax>5.2)*(ax<6.35)*bell(Y-(10.95-.42*k**1.1),.075*(1-.8*k))*1.2*(ax<6.3))
    # Brows of single hairs.
    b=line(BROW,np.clip(ax,1.30,6.35));k=(ax-1.30)/5.05;thick=np.interp(k,[0,.15,.55,1],[.13,.20,.17,.03]);body=front*(ax>1.1)*(ax<6.3)*np.exp(-(abs(Y-b)/thick)**2.6);hair=.72+.28*cos((ax*7.5+(Y-b)*(9-5*k))*TAU*.75);mix('#4a1019',body*hair*ease((ax-1.2)/.5)*.95)
    # Lips
    q=np.minimum(ax,2.22);t,m,l=(line(p,q) for p in(LIPTOP,LIPMID,LIPLOW));inn=front*(ax<2.24)*ease((Y-t+.03)/.07)*ease((l-Y+.04)/.09);fine=.93+.07*cos(ax*31+2*sin(ax*9));red=np.where((Y<m)[...,None],rgb('#7d1220'),rgb('#9a1a2a'))*fine[...,None];red=red+(rgb('#d8606c')-red)*(.55*np.exp(-((ax-.55)/.55)**2-((Y-18.93)/.15)**2))[...,None];mix(red,inn*.96);mix('#2c060d',front*(ax<2.3)*bell(Y-m,.055)*ease((2.36-ax)/.3)*.95);mix('#b98fa8',front*.35*bell(ax-2.42,.14)*bell(Y-18.6,.2))
    # Grain so fine that it only breaks the flatness.
    n=np.random.default_rng(7).normal(0,1,(res,res));img=img*(1+.0045*n)[...,None];return np.dstack([img,np.full((res,res),255)]).clip(0,255).astype('uint8')
