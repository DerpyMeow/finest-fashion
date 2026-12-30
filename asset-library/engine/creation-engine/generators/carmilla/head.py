"""Her head: one skin from the crown to the throat, shaped in centimeters, and the painting that lies on it.

She is drawn as the other ladies of the house are. The shape is calm: a long oval that tapers to a small chin, a flat broad front, a fine nose, a little relief at
cheek and lips. Eyes, brows, lashes, lips and shadows are painted, with crisp lines and few clear tones, and lie on the front as one sees it from before her.
X to her left, Y down from the crown, Z forward from the middle of the skull. The first cloth is the open face, the second the same face with closed eyes."""
import numpy as np
from numpy import sin,cos,pi
from ..core import Mesh,join,unit,TAU
from ..materials import rgb
from . import measures as M
from .form import ease,bell,curve,table,sheet,rod
# height, half width, front, back, squareness.
SKULL=[(0.0,.2,.2,.2,2.),(.12,1.7,1.9,2.0,2.),(.5,3.4,3.8,4.1,2.),(1.3,5.1,5.7,6.4,2.05),(2.6,6.35,7.3,8.3,2.1),(4.4,7.1,8.35,9.6,2.2),(6.6,7.40,8.85,10.0,2.3),(8.8,7.32,9.00,9.8,2.4),(10.6,7.10,8.95,9.2,2.5),(12.6,6.86,8.85,8.2,2.5),
       (14.4,6.50,8.72,7.2,2.38),(16.2,6.12,8.55,6.2,2.2),(18.0,5.74,8.40,5.4,2.08),(19.4,5.32,8.30,5.0,1.96),(20.6,4.86,8.22,4.7,1.84),(21.6,4.36,8.02,4.5,1.72),(22.2,3.94,7.62,4.3,1.64),(22.5,3.50,7.05,4.1,1.60)]
def line(points,x):p=curve(points,120);o=np.argsort(p[:,0]);return np.interp(x,p[o,0],p[o,1])
def features(x,Y):
    """How far the front of the face stands out."""
    ax=abs(x);d=np.zeros(np.broadcast(x,Y).shape)
    d+=.14*bell(Y-9.6,1.0)*bell(ax-2.9,2.5);d-=.34*np.exp(-((ax-3.3)/2.2)**2-((Y-11.9)/1.5)**2)
    # A straight narrow nose with a small pointed tip.
    h=np.interp(Y,[8.8,10.2,11.6,13.0,14.4,15.4,15.95,16.25,16.5,16.9],[0,.18,.42,.74,1.16,1.54,1.66,1.40,.55,0]);w=np.interp(Y,[9,11.4,13.6,15.4,16.4],[1.1,.62,.60,.74,.80]);d+=h*np.exp(-(ax/w)**1.7)
    d+=.36*np.exp(-((ax-4.7)/1.5)**2-((Y-13.9)/1.15)**2);d-=.34*np.exp(-((ax-4.0)/1.4)**2-((Y-17.0)/1.7)**2)
    d+=.26*np.exp(-(ax/2.0)**2-((Y-18.6)/1.3)**2);side=ease((1.95-ax)/.7);d+=side*(.20*bell(Y-18.22,.34)+.24*bell(Y-18.98,.40)-.10*bell(Y-18.56,.12));d-=.22*bell(ax,1.4)*bell(Y-19.95,.45);d+=.34*np.exp(-(ax/1.3)**2-((Y-21.35)/.85)**2)
    return d
ROWS=np.r_[.0,.03,.12,.3,.6,1.0,1.6,2.3,3.2,4.2,5.3,6.4,7.4,8.3,9.1,9.8,10.5,11.2,11.9,12.6,13.3,14.0,14.6,15.1,15.5,15.8,16.05,16.3,16.55,16.9,17.3,17.65,17.95,18.2,18.42,18.56,18.72,18.95,19.25,19.6,20.0,20.5,21.0,21.5,21.9,22.2,22.38,22.5]
UNDER=9
def columns():
    """Directions round the head, closest together over nose and lips."""
    t=np.r_[np.linspace(0,.15,6),np.linspace(.19,.72,13),np.linspace(.79,1.25,8),np.linspace(1.36,2.2,7),np.linspace(2.36,pi,6)];return np.r_[-t[:0:-1],t]
A=columns()
def rise(a,Y):
    """The line of the jaw climbs from the chin to the ear, and so do the rings that make it."""
    return 7.0*ease((Y-13.0)/9.0)*((1-cos(a))/2)**.86
def surface(a,Y):
    a,Y=np.broadcast_arrays(np.asarray(a,float),np.asarray(Y,float));w,f,b,p=table(SKULL,Y);Y=Y-rise(a,Y);s,c=sin(a),cos(a);e=2/p;x=np.sign(s)*abs(s)**e*w;z=np.sign(c)*abs(c)**e*np.where(c>0,f,b)
    # Flat temples, a clear cheekbone and one long line from it to the chin.
    x=x*(1-.040*bell(Y-9.4,1.6)*bell(c-.35,.45)+.022*bell(Y-13.6,1.2)*bell(c-.42,.35)-.030*bell(Y-17.0,1.6)*bell(c-.45,.35));return x,Y,z+ease((c-.10)/.55)*features(x,Y)
def under():
    """The underside of the jaw runs back into the throat."""
    x,Y,z=surface(A,np.full(A.shape,22.5));t=np.linspace(0,1,UNDER+1)[1:,None];s,c=sin(A),cos(A);nx=2.9*s;nz=np.where(c>0,2.1,3.3)*c-1.5;ny=24.6-6.4*((1-c)/2)
    k=ease(t);px=x*(1-k)+nx*k;pz=z*(1-t**1.25)+nz*t**1.25;py=Y+(ny-Y)*t**1.5;return np.stack([px,py,pz],-1)
def place(p):
    """From centimeters to model pixels. She carries her head level, a little forward of the spine."""
    p=np.asarray(p,float);return np.stack([p[...,0]*M.CM,M.CROWN+p[...,1]*M.CM,-(p[...,2]*M.CM)+.12],-1)
def rows_():return np.r_[ROWS,22.7+np.arange(UNDER)*.2]
def uv():
    """Two thirds of the picture belong to the face. Texture places follow the rows and columns, so the painting can find them again."""
    w=np.where(abs(A)<1.3,1.,.34);u=np.r_[0,(np.diff(A)*(w[1:]+w[:-1])/2).cumsum()];u=.012+.976*u/u[-1];r=rows_();g=np.where((r>7.5)&(r<22.5),1.,.45);v=np.r_[0,(np.diff(r)*(g[1:]+g[:-1])/2).cumsum()];return u,.012+.976*v/v[-1]
def skin():
    x,Y,z=surface(A[None],ROWS[:,None]);p=np.concatenate([np.stack([x,Y,z],-1),under()]);u,v=uv();q=place(p);return sheet(q,v[:,None],u[None],closed=True,toward=(0,M.CROWN+11*M.CM,0))
def ear(side):
    """A slim ear that ends in a point and lies close, with rim, inner ridge, hollow and lobe."""
    a=np.linspace(0,1,34)[None];rim=curve([(0,16.6),(-.55,16.3),(-1.10,15.1),(-1.75,13.5),(-2.65,11.7),(-3.70,9.55),(-2.15,10.75),(-.80,11.35),(.05,12.2),(.38,13.4),(.28,15.2),(0,16.6)],34);c=np.array([-.45,14.1])
    r=np.array([0,.34,.62,.78,.90,1.])[:,None];q=c+(rim[None]-c)*r[...,None];out=np.array([-.05,-.06,.15,.10,.32,.16])[:,None]+0*a;back=np.clip(.2-q[...,0],0,5);X=6.30+.50*back**.9+out+.10*np.clip(11.8-q[...,1],0,3);v=np.array([.18,.22,.62,.34,.90,.80])[:,None]+0*a;f=sheet(place(np.stack([side*X,q[...,1],q[...,0]-.75],-1)),v,toward=(0,M.CROWN+13.6*M.CM,0))
    w=np.array([0,.35,.8,1.4])[:,None];b=np.stack([side*(X[-1]-.02-w),c[1]+(rim[None,:,1]-c[1])*(1-.16*w),c[0]+(rim[None,:,0]-c[0])*(1-.22*w)-.75],-1);n=sheet(place(b),np.array([.8,.6,.35,.2])[:,None]+0*a,toward=(side*20,M.CROWN+13.6*M.CM,3.));return [f,n]
def line_at(t):
    """The hairline, for a direction t: 0 in front, pi behind. A soft point over the brow, back over the temples, in front of the ears and round the nape."""
    return table(list(zip([0,.10,.26,.50,.80,1.05,1.28,1.55,1.9,2.5,pi],[5.45,5.1,4.5,4.45,5.6,7.6,9.5,10.4,12.0,14.6,15.2])),abs(np.asarray(t,float)))[0]
def head():
    yield 'face',skin()
    yield 'skin',join([m for s in(-1,1) for m in ear(s)])

# ---------------------------------------------------------------- the painting
SKIN='#f6ebee';SHADE='#c0a8cc';DEEP='#8f78a6'
# x from the middle of the face, Y, inner corner first. Long narrow eyes under a low lid.
UPPER=[(1.42,12.66),(1.78,12.10),(2.40,11.62),(3.15,11.38),(3.95,11.32),(4.72,11.46),(5.42,11.80)];LOWER=[(1.42,12.66),(1.95,12.86),(2.70,12.98),(3.50,12.90),(4.30,12.64),(4.95,12.24),(5.42,11.80)]
SHUT=[(1.44,12.60),(1.95,12.76),(2.70,12.86),(3.50,12.78),(4.30,12.54),(4.95,12.18),(5.42,11.82)];CREASE=[(1.95,11.62),(2.55,11.16),(3.25,10.92),(4.05,10.86),(4.85,11.02),(5.55,11.40)]
WING=(6.28,11.12);BROW=[(1.30,10.62),(2.15,10.16),(3.35,9.60),(4.50,9.22),(5.40,9.22),(6.35,9.78)];IRIS=(3.36,12.02,.86)
def paint(res=1024,shut=False):
    u,v=uv();g=(np.arange(res)+.5)/res;a=np.interp(g,u,A)[None];V=np.interp(g,v,rows_())[:,None];x,Y,_=surface(a,np.minimum(V,22.5));Y=Y+np.maximum(0,V-22.5);ax=abs(x);front=(cos(a)>.02)&(V<22.5);low=ease((V-22.35)/.35)+0*x;side=np.sign(x);G=.5*(np.abs(np.gradient(Y,axis=0)).max()+.02);G=.024
    img=np.ones((res,res,3))*rgb(SKIN)
    def mix(c,w):
        nonlocal img
        w=np.clip(w,0,1)[...,None];img=img+((rgb(c) if isinstance(c,str) else c)-img)*w
    def spot(dx,dy,w,h):return np.exp(-(dx/w)**2-(dy/h)**2)
    def cut(d,soft=1.):return np.clip(.5+d/(G*soft),0,1)
    def brush(points,width,c,opacity=1.,soft=1.,H=None,fade=(0,0)):
        """A stroke that swells and thins. width: half widths along it."""
        H=ax if H is None else H;q=curve(points,30);t=np.linspace(0,1,30);w=np.interp(t,np.linspace(0,1,len(width)),width);p=max(width)+G*soft;b=front&(H>q[:,0].min()-p)&(H<q[:,0].max()+p)&(Y>q[:,1].min()-p)&(Y<q[:,1].max()+p);P=np.stack([H[b],Y[b]],1);best=np.full(len(P),9.);at=np.zeros(len(P))
        for k in range(29):
            d=q[k+1]-q[k];f=np.clip(((P-q[k])@d)/max(1e-9,d@d),0,1);h=np.hypot(*(P-q[k]-f[:,None]*d).T)-(w[k]+(w[k+1]-w[k])*f);n=h<best;best[n]=h[n];at[n]=(t[k]+f/29)[n]
        ink=np.clip(.5-best/(G*soft),0,1)*opacity
        if fade[0]:ink=ink*ease(at/fade[0])
        if fade[1]:ink=ink*ease((1-at)/fade[1])
        L=np.zeros((res,res));L[b]=ink;mix(c,L)
    S=lambda dx,dy,w,h:front*spot(dx,dy,w,h)
    # Large tones first: cool white, a rose breath, then the shadow in few clear shapes.
    mix('#fffafa',.55*S(x+.3,Y-12.8,3.6,4.6));mix('#e9b7c4',.20*S(ax-4.3,Y-14.35,1.25,.62));mix('#e3b3c6',.10*S(ax-3.7,Y-15.1,1.5,.9))
    edge=np.interp(Y,[8,10.5,12.6,14.0,15.0,16.0,17.4,19.0,20.4,21.6,22.6],[6.75,6.42,6.30,6.02,5.45,4.80,4.55,4.25,3.70,2.9,1.9]);plane=np.where(front,ax-edge,1.);mix(SHADE,np.where(x>0,.50,.36)*ease(plane/.55+.30)*ease((Y-9.0)/3.));mix(DEEP,.18*ease((plane-.45)/1.0)*ease((Y-13.)/3.))
    hair=line_at(a);mix(SHADE,.62*(1-ease((Y-hair-.62-.16*sin(9*a))/.42)));mix(DEEP,.30*(1-ease((Y-hair-.05)/.55)));mix(SHADE,.85*low);mix(DEEP,.34*ease((V-22.9)/1.2))
    # Sockets: a cool wash between brow and lid, stronger towards the nose.
    mix(SHADE,.44*S(ax-1.75,Y-11.15,.62,.95));mix('#a78bb6',.30*S(ax-3.6,Y-10.75,1.9,.50));mix('#8c4a68',.34*S(ax-4.65,Y-11.05,1.15,.42));mix('#7a2f4c',.26*S(ax-5.55,Y-11.35,.62,.34));mix('#a06a8c',.22*S(ax-4.6,Y-12.78,1.1,.30))
    # Nose: one lit edge, one shaded side, a small clear shadow below the tip.
    mix(SHADE,.42*front*cut(np.interp(Y,[11.4,13.4,15.2,15.9],[.55,.42,.52,.66])-x,9)*cut(x-.20,9)*ease((Y-11.2)/2.4)*ease((16.05-Y)/.3));mix('#ffffff',.85*S(x+.05,Y-14.2,.13,1.35)+.9*S(x+.04,Y-15.62,.17,.20));mix('#e2a9b6',.30*S(x,Y-15.95,.62,.34))
    t=np.clip(abs(x-.05)/.86,0,1);mix('#a88cb8',.62*front*cut(16.62-.30*t*t-.05-Y,4)*cut(Y-(16.24-.06*t),3)*(t<1)*ease((1-t)/.25));brush([(-.42,16.18),(-.16,16.30),(.06,16.34),(.28,16.30),(.52,16.18)],[.006,.026,.020,.026,.006],'#7a4256',.85,1.6,x)
    # Lips: small, full in the middle, wine red with one light.
    h=1.50;s=np.clip(ax/h,0,1);seam=18.56-.05*np.cos(5.2*s)*ease((1-s)/.25)+.02-.05*s**2;bow=.40*(1-s*s)**.72*(1-.34*bell(ax,.20))+.03*bell(ax-.42,.24);tl=seam-bow;ll=seam+.62*(1-s**2.2)**.78;on=front*cut(ax*-1+h,3);mix(SHADE,.40*S(x,Y-19.55,.95,.22));mix('#d39aa9',.25*S(x,Y-18.6,1.9,.75))
    mix('#7a1426',.96*on*cut(Y-tl,2.4)*cut(seam-Y,1.6));mix('#a3233a',.96*on*cut(Y-seam,1.6)*cut(ll-Y,2.8));mix('#5b0c1c',.45*on*cut(Y-seam,1.6)*np.exp(-np.clip(Y-seam,0,9)/.14));mix('#c94a5c',.55*on*cut(Y-seam,2)*spot(x,Y-18.94,.80,.17));mix('#ffdfe2',.70*front*spot(x+.22,Y-18.90,.30,.050));mix('#c25468',.35*on*cut(seam-Y,2)*spot(x,Y-18.30,.7,.10))
    brush([(0,18.545),(.32,18.50),(.75,18.54),(1.12,18.52),(1.48,18.46)],[.045,.048,.042,.034,.008],'#2f0711',.96,1.3);mix(SHADE,.35*S(ax-1.86,Y-18.5,.16,.24))
    # Brows: a firm line that begins low, climbs far and ends in a hair.
    brush(BROW,[.10,.19,.19,.155,.095,.012],'#7d2a38',.50,4.5,None,(.26,.06));brush(BROW,[.055,.140,.145,.115,.065,.008],'#4a0f1b',.94,1.6,None,(.20,0))
    for k in range(9):
        j=.10+.075*k;p=curve(BROW,60)[int(j*59)];brush([(p[0]-.18,p[1]+.13),(p[0]+.02,p[1]-.03),(p[0]+.28,p[1]-.17+.05*k/9)],[.012,.026,.004],'#3a0a15',.60,1.2)
    lev=lambda pts:line(pts,np.clip(ax,pts[0][0],pts[-1][0]));up,lo=lev(UPPER),lev(LOWER);x0,x1=1.42,5.42;opened=front*cut(Y-up)*cut(lo-Y)*cut(ax-x0)*cut(x1-ax);depth=np.maximum(0,Y-up)
    # Lid: garnet smoke that is darkest at the lashes, closed off by the crease.
    cr=lev(CREASE);lid=front*cut(up-Y,2)*ease((Y-cr+.10)/.30)*ease((ax-1.7)/1.1)*ease((5.9-ax)/.6);mix('#8f4a66',.46*lid);mix('#4e1a30',.42*lid*np.exp(-np.maximum(0,up-Y)/.18));mix('#fbe9ee',.26*lid*spot(ax-3.4,Y-11.16,.6,.10));brush(CREASE,[.008,.034,.044,.040,.010],'#6a3148',.86,1.7)
    if shut:
        sh=lev(SHUT);k=front*cut(Y-up,4)*cut(sh-Y,2)*cut(ax-x0)*cut(x1-ax);mix('#ecdbe4',k);mix('#8f4a66',.40*k*ease((ax-2)/2.6));mix('#4e1a30',.45*k*np.exp(-np.maximum(0,sh-Y)/.25));mix('#ffffff',.30*k*spot(ax-3.2,Y-12.0,.8,.24));lash=SHUT
    else:
        white=rgb('#fbf5f8')+(rgb('#dcc6d6')-rgb('#fbf5f8'))*np.clip(.55*spot(ax-x0-.1,Y-12.6,.45,.4)+.5*bell(ax-x1+.2,.45),0,1)[...,None];white=white+(rgb('#8d7ba4')-white)*(.80*np.exp(-depth*3.2))[...,None];mix(white,opened)
        ex,ey,R=IRIS;dx=ax-ex;dy=Y-ey;r=np.hypot(dx/.95,dy)/R;th=np.arctan2(dy,dx);fib=.5+.5*cos(th*41+2.6*sin(5*th)+3*r);wide=.5+.5*cos(th*13+1.1+1.7*sin(3*th));c0,c1,c2,c3,c4=(rgb(q) for q in('#4a0412','#a50e22','#e8412f','#ffc06a','#16020a'));m=lambda p,q,k:p+(q-p)*np.clip(k,0,1)[...,None]
        i=m(c0,c1,(dy/R+.55)*1.35);i=m(i,c2,.90*ease((dy/R-.05)/.70)*(.70+.30*wide));i=m(i,c0,.32*fib*ease((r-.36)/.22)*ease((1.02-r)/.24));i=m(i,c3,.85*wide**2*fib*bell(r-.60,.20)*ease((dy/R+.10)/.40));i=m(i,c0,.50*bell(r-.42,.08));i=m(i,c4,.92*ease((r-.80)/.16));mix(i,opened*cut((1-r)*R,1.4))
        # The pupil is a tall narrow almond. That is what sets her apart from the living.
        pup=1-np.hypot(np.abs(dx)/(.215*(1-.55*np.clip(abs(dy)/.62,0,1)**2)+1e-6),dy/.64);mix(c4,opened*np.clip(.5+pup*9,0,1));mix(c3,.80*opened*bell(r-.74,.055)*ease((sin(th)-.40)/.40));mix(c4,opened*(.72*np.exp(-depth*4.2)+.22*np.exp(-depth*1.5))*cut((1-r)*R,1.4))
        q=dx*side;mix('#ffffff',opened*np.clip(.5+(1-np.hypot((q+.30)/.185,(dy+.24)/.235))*6,0,1));mix('#ffffff',.95*opened*cut(.075-np.hypot(q+.06,dy+.02),1.4));mix('#ffd9a8',.85*opened*cut(.085-np.hypot(q-.36,dy-.34),2))
        mix('#d7899b',.65*opened*spot(ax-x0-.10,Y-12.62,.14,.16));brush([(2.0,12.90),(2.7,13.00),(3.5,12.93),(4.3,12.68),(4.95,12.28),(5.40,11.86)],[.010,.022,.032,.042,.050,.030],'#5c2338',.86,1.5,None,(.30,0));mix('#ffffff',.36*front*bell(Y-lo-.13,.055)*ease((ax-2)/.6)*ease((4.6-ax)/.6))
        for z,l,w in((4.10,.26,.20),(4.46,.32,.20),(4.80,.36,.17)):y=float(line(LOWER,z));brush([(z,y),(z+.5*l,y+.5*w),(z+l,y+w)],[.024,.018,.004],'#1a0910',.72)
        lash=UPPER
    end=WING if not shut else (6.22,11.42);tail=(5.62,11.70) if not shut else (5.60,11.74);brush(lash+[tail,end],[.030,.062,.090,.105,.118,.132,.110,.006],'#5a2438',.60,3.2);brush([(p[0],p[1]-.03) for p in lash]+[tail,end],[.014,.050,.080,.096,.108,.122,.095,.004],'#14060c',1.,1.2)
    top=curve(lash,90)
    for z,dx1,dy1,w in((3.55,.05,-.20,.026),(3.95,.13,-.30,.034),(4.32,.24,-.38,.040),(4.66,.36,-.42,.044),(4.96,.48,-.42,.046),(5.24,.60,-.36,.044)):
        y=float(np.interp(z,top[:,0],top[:,1]))-.05
        if shut:dy1=.30*abs(dy1)+.10
        brush([(z,y),(z+.60*dx1,y+(.44*dy1)),(z+dx1,y+dy1)],[w,.72*w,.004],'#14060c')
    return np.dstack([img,np.full((res,res),255)]).clip(0,255).astype('uint8')
