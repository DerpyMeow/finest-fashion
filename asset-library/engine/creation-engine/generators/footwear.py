"""Fifteen pairs of shoes. They share a foot, a last for boots and a small kit of soles, heels, straps and laces. The cut, the heel and the closing are each design's own.
Leg pixels: Y down, the floor of a flat shoe at 24. h is the height of a heel: 0, .8 or 1.2, for which the mod knows a stretched foot. a runs round the foot, 0 at the toes, a quarter on her left side."""
import numpy as np
from numpy import sin,cos,pi
from .modern import TAU,unit,path,tube,uv,orb,normals
from .atelier import ease,bell
from .figure import arch,smooth,LEG as SHIN
from .modern import lit,piece,cord_,outwards,onfoot,point_
from .city import boot
from .parasol import bow
from .tailor import recolor
_shin=smooth(SHIN,90);R33=np.linspace(0,TAU,41)[None]
def last(h,toe=0.,on=onfoot):return lambda a,y,off=0:arch(point_(on(a,y,off),toe),h)
def onleg(a,y,off=0):
    """A place on the bare leg above the ankle."""
    a,y,off=np.broadcast_arrays(np.asarray(a,float),np.asarray(y,float),np.asarray(off,float));w,f,b,n,z=[np.interp(y,_shin[:,0],_shin[:,i]) for i in(1,2,3,4,5)];s,c=sin(a),cos(a);e=2/n;return np.stack([(w+off)*np.sign(s)*abs(s)**e,y,z-(np.where(c>0,f,b)+off)*np.sign(c)*abs(c)**e],-1)
def cut(front,side,back,wide=.65):
    """The height of an edge over the toes, at the side and at the heel."""
    return lambda a:np.where(cos(a)>0,side+(front-side)*ease((cos(a)-.25)/wide),side+(back-side)*ease((-cos(a)-.15)/.75))
def upper(F,edge,mat,lining,off=.085,low=23.93,rows=13,v=None,rim=.045,rimmat=None,puff=.02,t=None):
    """The shoe itself, its inside and a rolled edge."""
    a=R33;e=edge(a);k=(np.linspace(0,1,rows) if t is None else np.asarray(t))[:,None];y=e+(low-e)*k;p=F(a,y,off+puff*sin(pi*k));c=cos(a);l=.52+.20*(c>0)*c*(1-k)+.12*sin(pi*k)-.10*k if v is None else v(a,y,k);yield lit(p,mat,np.clip(l,.04,.96),True,(0,-.8))
    d=np.array([[0],[.25],[.55]])*min(1,3/max(.1,low-float(np.mean(e))));q=F(a,e+d,off-np.array([[.03],[.055],[.065]]));yield lit(q,lining,.36+0*q[...,0],n=-outwards(q,True,(0,-.8)))
    if rim:yield cord_(p[0],rimmat or mat,rim,5,closed=True)
def sole(F,mat,thick=.07,spread=.10,top=23.90,v=.5):
    """The sole: an edge round the shoe and a closed underside."""
    a=R33;lo=23.99;rows=[(top-thick,spread*.55),(top-thick+.03,spread),(lo-.03,spread),(lo,spread*.6)];b=[F(a[0],h,d) for h,d in rows]

    e=np.stack(b[:4]);yield lit(e,mat,np.array([[v+.2],[v+.12],[v],[v-.15]])+0*a,True,(0,-.7))
    u=np.stack([b[3]]+[(b[3].mean(0)+(b[3]-b[3].mean(0))*k) for k in(.6,.25,.02)]);
    # The middle of the underside follows the bend of the foot.
    s=u[1:];z=b[3][:,2];i=np.argsort(z);s[...,1]=np.interp(s[...,2],z[i],b[3][i,1])+.045;n=normals(u,True);n=n*np.where((n@[0,1.,0])<0,-1,1)[...,None];yield mat,piece(u,n,np.linspace(.02,.98,41)[None],np.full((4,1),.30))
SHAPES=dict(stiletto=([0,.25,.6,.9,1],[.62,.36,.20,.17,.20],[.62,.36,.20,.17,.20],.10),block=([0,.2,.6,1],[.68,.62,.60,.62],[.62,.56,.54,.56],.02),
    louis=([0,.18,.45,.70,.90,1],[.68,.52,.35,.33,.42,.47],[.64,.50,.34,.31,.38,.42],.16),cone=([0,.3,.7,1],[.66,.52,.36,.30],[.62,.48,.34,.29],.06),kitten=([0,.25,.6,.9,1],[.60,.34,.22,.20,.24],[.60,.34,.21,.19,.22],.12))
def heel(h,kind,mat,tip=None):
    x,rx,rz,lean=SHAPES[kind];s=np.linspace(0,1,9)[:,None];b=np.linspace(0,TAU,19)[None];X=np.interp(s,x,rx);Z=np.interp(s,x,rz);foot=24+h;q=np.stack([X*np.sign(sin(b))*abs(sin(b))**.9,23.88+(foot-.02-23.88)*s+0*b,.50-lean*sin(pi*s*.9)-Z*cos(b)*np.where(cos(b)>0,.92,.80+.16*s)],-1);yield lit(q,mat,.46+.20*cos(b+2.6)+.10*s,True,(0,.56))
    e=q[-1:];m=e[0].mean(0);g=np.concatenate([e+[0,0,0],m+(e-m)*[1.04,1,1.04]+[0,.018,0],m+(e-m)*.5+[0,.02,0],m+(e-m)*.02+[0,.02,0]]);n=normals(g,True);n=n*np.where((n@[0,1.,0])<0,-1,1)[...,None];yield tip or mat,piece(g,n,np.linspace(.02,.98,19)[None],np.full((4,1),.28))
def strap(F,y,tilt,mat,w=.11,off=.10,a0=None,a1=None,n=41,rise=.03,v=.56):
    """A strap. Without a0 and a1 it goes all the way round. y and tilt: its height at the side, and how much higher it lies in front."""
    whole=a0 is None;a=np.linspace(0,TAU,n)[None] if whole else np.linspace(a0,a1,n)[None];k=np.linspace(-1,1,5)[:,None];yy=(y(a) if callable(y) else y+0*a)-tilt*cos(a);p=F(a,yy+w*k,off+rise*(1-k*k));yield lit(p,mat,v+.22*(1-k*k)+0*a,whole,(0,-.2))
    q=F(a,yy+w*np.array([[-1.],[1.]]),np.array([[off-.05],[off-.05]]));yield lit(np.stack([p[0],q[0]]),mat,.40,whole,(0,-.2));yield lit(np.stack([p[-1],q[1]]),mat,.34,whole,(0,-.2))
def dot(F,a,y,off,r,mat,flat=.55,facet=False):
    c=F(np.array(a),np.array(y),np.array(off));o=unit(F(np.array(a),np.array(y),np.array(off+.1))-c);s=np.where(abs(o)>.75,flat,1.)*r;yield mat,orb(c,s,10 if not facet else 8,6 if not facet else 4,facet)
def buckle(F,a,y,off,mat,w=.24,t=.19,r=.035):
    b=np.linspace(0,TAU,17);q=np.stack([F(np.array(a+w*.55*np.sign(cos(x))*abs(cos(x))**.5),np.array(y+t*np.sign(sin(x))*abs(sin(x))**.5),np.array(off)) for x in b]);yield mat,uv(tube(q,r,5,closed=True),None,(.4,.95));yield mat,uv(tube(np.stack([F(np.array(a-w*.5),np.array(y),np.array(off+.01)),F(np.array(a+w*.45),np.array(y),np.array(off+.02))]),r*.7,4),None,(.4,.9))
def laces(F,ys,wide,mat,eye=None,off=.14,r=.032,a=0.):
    """Crossed laces with their eyelets."""
    W=np.broadcast_to(np.asarray(wide,float),len(ys))
    for i in range(len(ys)-1):
        for s in(-1,1):
            t=np.linspace(0,1,7);yield cord_(F(a+s*W[i]*(1-t)-s*W[i+1]*t,ys[i]+(ys[i+1]-ys[i])*t,off+.05*sin(pi*t)+.012*s),mat,r,4,(.5,.9))
    if eye:
        for y,w in zip(ys,W):
            for s in(-1,1):yield from dot(F,a+s*w,y,off-.02,.055,eye,.6)
def tied(F,a,y,off,z,mat):
    c=F(np.array(a),np.array(y),np.array(off));o=unit((c-F(np.array(a),np.array(y),np.array(off-.2))));d=np.array([0,1.,0]);d=unit(d-o*(o@d));e=np.cross(d,o);yield from recolor(bow(c,e,d,o,z),dict(ribbon=mat))
def edging(F,edge,off,mat,r,gap,flat=.8):
    """Small pearls or studs along an edge."""
    a=np.linspace(0,TAU,240);q=F(a,edge(a),off);L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]
    for l in np.linspace(0,L[-1],int(L[-1]/gap)+1)[:-1]:yield mat,orb([np.interp(l,L,q[:,i]) for i in range(3)],[r]*3,6,4)
def shaft(F,top,mat,lining,off=.05,low=23.80,rows=22,v=None,**k):
    t=np.r_[np.linspace(0,.70,rows-8),np.linspace(.75,1,8)];f=lambda a,y,s:.56+.16*cos(a-.5)*(1-.4*s)+.05*sin(2.2*y+2*a)*bell(y-21.6,1.2)-.08*ease((y-23.2)/.6);return upper(F,top,mat,lining,off,low,rows,v or f,puff=0.,t=t,**k)

# ---- four for the evening
def louis():
    """High vamp with a standing tongue, a waisted heel and a cut stone in a buckle."""
    F=last(1.2,.40);e=cut(22.62,23.25,22.55);yield from upper(F,e,'satin','lining');yield from sole(F,'sole');yield from heel(1.2,'louis','satin','sole')
    s=np.linspace(-1,1,13)[None];t=np.linspace(0,1,9)[:,None];a=.62*s*(1-.10*t);y=22.95-1.15*t+.22*t*s*s;p=F(a,y,.12+.30*t**2*(1-.5*s*s)+.02);yield lit(p,'satin',.52+.22*(1-s*s)+.1*t);yield lit(p-outwards(p)*.05,'lining',.45+0*p[...,0],n=-outwards(p));yield cord_(p[-1],'trim',.05,5)
    b=np.linspace(0,TAU,25);r=1+.10*cos(8*b);q=F(.40*cos(b)*r,22.95+.27*sin(b)*r,.23);yield 'metal',uv(tube(q,.055,6,closed=True),None,(.4,.95));yield from dot(F,0,22.95,.20,.19,'stone',.6,True)
    for i in range(12):yield from dot(F,.33*cos(i*TAU/12),22.95+.22*sin(i*TAU/12),.24,.040,'stone')
    yield from strap(F,lambda a:e(a)+.12,0,'trim',.05,.10,rise=.01)
def sling():
    """An almond toe, open behind, with a strap round the heel and a flat bow."""
    F=last(.8,.34);a0=1.62;a=np.linspace(-a0,a0,37)[None];edge=lambda a:23.18+.42*ease(abs(a)/1.1)-.10*ease((abs(a)-1.2)/.4);k=np.linspace(0,1,11)[:,None];y=edge(a)+(23.93-edge(a))*k;p=F(a,y,.085+.02*sin(pi*k));yield lit(p,'patent',.50+.24*cos(a)*(1-k)+.10*sin(pi*k),axis=(0,-.8));q=F(a,np.minimum(edge(a)+np.array([[0],[.2],[.45]]),23.90),np.array([[.055],[.03],[.02]]));yield lit(q,'lining',.42,n=-outwards(q,False,(0,-.8)));yield cord_(p[0],'patent',.045,5)
    for j in(0,-1):yield cord_(p[:,j],'patent',.04,4)
    yield from sole(F,'sole');yield from heel(.8,'kitten','patent','sole')
    up=lambda a:23.52-1.05*ease((abs(a-pi)-1.55)/-1.35);yield from strap(F,up,0,'patent',.075,.05,a0-.10,TAU-a0+.10)
    # The heel rests on a padded insole.
    b=np.linspace(0,TAU,33);u=np.stack([F(b,23.80,-.03),*(F(b,23.80,-.03).mean(0)+(F(b,23.80,-.03)-F(b,23.80,-.03).mean(0))*k for k in(.6,.05))]);z=u[0][:,2];i=np.argsort(z);u[1:,:,1]=np.interp(u[1:,:,2],z[i],u[0][i,1]);n=normals(u,True);n=n*np.where((n@[0,-1.,0])<0,-1,1)[...,None];yield 'lining',piece(u,n,np.linspace(0,1,33)[None],np.full((3,1),.6))
    yield from tied(F,0,23.16,.16,.44,'bow');yield from dot(F,0,23.20,.24,.10,'pearl',1.)
    for s in(-1,1):yield from buckle(F,s*1.75,23.42,.10,'metal',.16,.12,.026)
def tstrap():
    """Dance shoes: a bar up the instep, a strap at the ankle, and three cut drops in the vamp."""
    F=last(.8,.18);e=cut(23.28,23.35,22.42,.5);yield from upper(F,e,'leather','lining',v=lambda a,y,k:.50+.20*np.clip(cos(a),0,1)*(1-k)+.10*sin(pi*k));yield from sole(F,'sole',.09);yield from heel(.8,'cone','heel','sole')
    t=np.linspace(0,1,13)[:,None];s=np.linspace(-1,1,7)[None];w=.17+.05*(1-t);p=F(w*s,23.45-1.22*t,.12+.03*(1-s*s));yield lit(p,'accent',.55+.22*(1-s*s))
    for j in(0,-1):yield cord_(p[:,j],'accent',.035,4)
    yield from strap(F,22.36,.12,'accent',.10,.10)
    # A curved wing tip with punched holes.
    a=np.linspace(-1.25,1.25,33)[None];k=np.linspace(0,1,6)[:,None];top=lambda a:23.42-.10*cos(a*2.5)+.28*ease(abs(a)/1.2);g=F(a,top(a)+(23.93-top(a))*k,.125);yield lit(g,'accent',.50+.22*cos(a)*(1-k),axis=(0,-.8));yield cord_(g[0],'leather',.030,4)
    for x in np.linspace(-1.1,1.1,17):yield from dot(F,x,float(top(np.array(x)))+.10,.125,.028,'lining')
    for s in(-1,1):yield from dot(F,s*pi/2,22.36,.15,.10,'metal')
def ribbons():
    """Bare sandals: a band over the toes, and long satin ribbons that cross up to a bow."""
    F=last(1.2,.20);yield from sole(F,'sole',.10,.06);yield from heel(1.2,'stiletto','satin','sole');yield from insole(F,'lining')
    yield from strap(F,23.52,.02,'satin',.17,.05,-1.55,1.55);yield from strap(F,lambda a:23.30-.05*cos(a),.0,'satin',.08,.09,-1.45,1.45)
    e=cut(23.95,23.60,22.50);a=np.linspace(pi-1.15,pi+1.15,25)[None];k=np.linspace(0,1,9)[:,None];top=23.55-1.0*ease((1.15-abs(a-pi))/.75);p=F(a,top+(23.92-top)*k,.06+.02*sin(pi*k));yield lit(p,'satin',.55+.12*sin(pi*k),axis=(0,-.8));q=F(a,top+(23.92-top)*k,.025);yield lit(q,'lining',.42,n=-outwards(q,False,(0,-.8)));yield cord_(p[0],'satin',.04,4)
    G=lambda a,y,o=0:(lambda k:F(a,y,o)*(1-k)+onleg(a,y,o)*k)(ease((np.asarray(y,float)-21.9)/-.7)[...,None])
    for s in(-1,1):
        n=61;t=np.linspace(0,1,n);b=s*(1.7+t*(TAU*1.5-1.7+.0));y=23.15-4.1*t**.92;w=np.linspace(-1,1,3)[:,None];p=G(b[None],y[None]+.115*w,.055+.02*(1-w*w)+(.018 if s>0 else 0));yield lit(p,'ribbon',.56+.18*(1-w*w)+.06*sin(9*t)[None],axis=(0,0))
    yield from strap(G,19.10,0,'ribbon',.12,.075);yield from tied(G,pi,19.10,.17,.95,'ribbon')
    for i in range(5):yield from dot(F,-.8+.4*i,23.50,.10,.065,'stone',1.,True)
def insole(F,mat):
    b=np.linspace(0,TAU,33);r=F(b,23.91,.05);m=r.mean(0);u=np.stack([r]+[m+(r-m)*k for k in(.6,.05)]);z=r[:,2];i=np.argsort(z);u[1:,:,1]=np.interp(u[1:,:,2],z[i],r[i,1]);n=normals(u,True);n=n*np.where((n@[0,-1.,0])<0,-1,1)[...,None];yield mat,piece(u,n,np.linspace(.02,.98,33)[None],np.full((3,1),.6))
# ---- three flat
def ballet():
    """Soft ballet flats: a low gathered throat, a cap over the toes and a little drawstring bow."""
    F=last(0,-.02);e=cut(23.36,23.42,22.80);yield from upper(F,e,'leather','lining',rim=.055,rimmat='cap',v=lambda a,y,k:.54+.18*np.clip(cos(a),0,1)*(1-k)+.10*sin(pi*k)+.05*sin(26*a)*(1-k)**2*(cos(a)>.3));yield from sole(F,'sole',.03,.07)
    a=np.linspace(-1.12,1.12,29)[None];k=np.linspace(0,1,7)[:,None];top=23.54+.24*(a/1.12)**2;p=F(a,top+(23.94-top)*k,.115);yield lit(p,'cap',.52+.24*cos(a)*(1-k),axis=(0,-.8));yield cord_(p[0],'cap',.028,4);yield from tied(F,0,23.34,.15,.42,'cap')
def loafer():
    """Loafers with a stitched apron, a saddle strap and two tassels."""
    F=last(0,.06);e=cut(22.62,22.98,22.52,.8);yield from upper(F,e,'leather','lining',v=lambda a,y,k:.48+.20*np.clip(cos(a),0,1)*(1-k)+.12*sin(pi*k));yield from sole(F,'sole',.20,.13,v=.42)
    # The apron seam: small tucks round a flat top.
    a=np.linspace(-1.55,1.55,41);y=23.58-.40*(abs(a)/1.55)**2;yield cord_(F(a,y,.12),'leather',.06,5,(.5,.95))
    for x in np.linspace(-1.35,1.35,23):yy=23.58-.40*(abs(x)/1.55)**2;yield cord_(F(np.array([x,x*1.02]),np.array([yy-.07,yy+.09]),.165),'strap',.020,3)
    yield from strap(F,lambda a:22.98-.08*cos(a),.0,'strap',.17,.12,-1.75,1.75)
    for s in(-1,1):
        c=F(np.array(s*.13),np.array(22.98),np.array(.24));yield from dot(F,s*.13,22.98,.20,.085,'strap',1.)
        for i in range(8):b=TAU*i/8;q=np.stack([c,c+[s*.10+.08*cos(b),.18,-.14+.06*sin(b)],c+[s*.24+.17*cos(b),.62,-.36+.13*sin(b)]]);yield cord_(path(q,6),'tassel',.060,4)
        yield 'strap',uv(tube(np.stack([c+[s*.08,.12,-.07],c+[s*.12,.24,-.12]]),.085,7),None,(.4,.9))
def janes():
    """Round toes on a thick sole, two straps, each with its button."""
    F=last(0,-.10);e=cut(23.20,23.20,22.60,.5);yield from upper(F,e,'patent','lining',.10,v=lambda a,y,k:.46+.30*np.clip(cos(a),0,1)**2*(1-k)+.12*sin(pi*k));yield from sole(F,'sole',.34,.17,v=.46);yield from strap(F,23.72,0,'welt',.035,.19,rise=.01)
    for y,t in((22.95,.02),(22.42,.12)):
        yield from strap(F,y,t,'patent',.115,.12)
        for s in(-1,1):yield from dot(F,s*1.35,y-t*cos(1.35),.18,.085,'metal')
    yield from edging(F,lambda a:e(a)+.13,.125,'stitch',.018,.17)
# ---- three to the ankle
def spats():
    """Walking boots of two cloths: a dark foot, and a pale gaiter that closes with a row of buttons."""
    F=last(.8,.26,boot);top=lambda a:19.55-.22*cos(a)+.0*a;yield from shaft(F,top,'gaiter','lining',.05,rimmat='leather',v=lambda a,y,s:.58+.16*cos(a-.5)-.05*s);yield from sole(F,'sole',.10,.09);yield from heel(.8,'louis','leather','sole')
    # The foot is of leather. Its edge dips over the instep and rises in points at the sides.
    a=R33;e=lambda a:22.92+.42*np.clip(cos(a),0,1)**2-.30*bell(abs(sin(a))-1,.12)-.25*np.clip(-cos(a),0,1);k=np.linspace(0,1,9)[:,None];p=F(a,e(a)+(23.92-e(a))*k,.12);yield lit(p,'leather',.44+.26*np.clip(cos(a),0,1)*(1-k)+.12*sin(pi*k),True,(0,-.8));yield cord_(p[0],'leather',.035,4,closed=True);yield from edging(F,lambda a:e(a)+.10,.13,'stitch',.018,.16)
    for s in(-1,1):
        y=np.linspace(19.75,23.0,9);b=s*(1.15+.12*sin((y-19.7)*1.1));yield cord_(F(b-s*.16,y,.075),'gaiter',.032,4,(.3,.6))
        for h in np.linspace(19.85,22.85,8):yield from dot(F,s*(1.15+.12*sin((h-19.7)*1.1)),h,.10,.082,'button')
    yield from strap(F,23.50,.0,'strap',.055,.15,2.2,TAU-2.2)
def chelsea():
    """Plain and close, with ribbed elastic at the sides and a loop to pull them on."""
    F=last(0,.12,boot);top=lambda a:19.80+.10*cos(2*a)-.06*cos(a);yield from shaft(F,top,'leather','lining',.02);yield from sole(F,'sole',.26,.12,v=.44);yield from strap(F,23.62,0,'welt',.03,.14,rise=.01)
    for s in(-1,1):
        a=np.linspace(-1,1,25)[None];k=np.linspace(0,1,17)[:,None];w=.40*(1-k**2.2)+.02;p=F(s*pi/2+w*a,19.82+2.75*k,.05+.018*cos(a*12*pi/2));yield lit(p,'elastic',.50+.26*cos(a*12*pi/2),axis=(0,0))
        for j in(0,-1):yield cord_(p[:,j],'leather',.028,4)
    for c in(0,pi):
        t=np.linspace(0,1,13);q=F(c+0*t,20.10-.95*sin(pi*t),.05+.17*t);yield 'elastic',uv(tube(q,.15,7,flat=.28),None,(.35,.85))
def cuffed():
    """Laced ankle boots with a deep turned cuff of fur."""
    F=last(.8,.05,boot);top=lambda a:19.75+0*a;yield from shaft(F,top,'suede','fur',.05);yield from sole(F,'sole',.18,.13,v=.42);yield from heel(.8,'block','sole','sole')
    s=np.linspace(-1,1,9)[None];k=np.linspace(0,1,13)[:,None];p=F(.30*s*(1-.2*k),20.7+2.35*k,.07+.02*(1-s*s));yield lit(p,'tongue',.48+.2*(1-s*s));yield from laces(F,np.linspace(20.85,22.95,7),np.linspace(.36,.30,7),'lace','metal',.13,.040);yield from tied(F,0,20.80,.22,.55,'lace')
    a=np.linspace(0,TAU,57)[None];b=np.linspace(0,1,13)[:,None];r=.10+.42*sin(pi*b)**.55+.05*sin(11*a+4*b)*sin(pi*b)+.035*sin(23*a-7*b)*sin(pi*b);p=F(a,19.42+1.28*b+.05*sin(9*a),r);yield lit(p,'fur',.50+.25*sin(pi*b)+.14*sin(23*a-7*b),True)
    rng=np.random.default_rng(3)
    for i in range(150):x,h=rng.uniform(0,TAU),rng.uniform(.08,.95);o=.10+.42*sin(pi*h)**.55;y=19.42+1.28*h;q=np.stack([F(np.array(x+d*j),np.array(y+.05+.24*d),np.array(o-.04+.17*d)) for d,j in((0,0),(.5,rng.uniform(-.1,.1)),(1,rng.uniform(-.14,.14)))]);yield 'fur',uv(tube(q,np.array([.055,.045,.006]),4),None,(.55,.95))
# ---- three to the knee
def riding():
    """Smooth riding boots with a turned top of paler leather and a strap over the instep."""
    F=last(0,.10,boot);top=lambda a:16.55-.30*cos(a);yield from shaft(F,top,'leather','lining',.06,rows=26);yield from sole(F,'sole',.24,.12,v=.42)
    a=R33;k=np.linspace(0,1,9)[:,None];t=top(a)-.04;p=F(a,t+1.75*k-.10*cos(a)*k,.15+.05*sin(pi*k));yield lit(p,'cuff',.52+.16*cos(a-.5)+.08*sin(pi*k),True);yield cord_(p[-1],'cuff',.045,5,closed=True);yield cord_(p[0],'cuff',.06,5,closed=True);yield from strap(F,lambda a:18.62-.0*a,.42,'leather',.05,.13,rise=.01)
    yield from strap(F,22.35,.10,'strap',.12,.10)
    for s in(-1,1):yield from buckle(F,s*1.2,22.35-.10*cos(1.2),.16,'metal');yield cord_(F(np.full(12,s*pi/2),np.linspace(18.5,22.1,12),.085),'leather',.028,4,(.25,.5));yield cord_(F(np.full(5,s*(pi/2+.12)),np.array([16.6,17.0,17.4,17.0,16.6]),np.array([.1,.24,.28,.26,.2])),'strap',.05,4)
def laced():
    """Tall court boots, laced from the instep to a scalloped top."""
    F=last(1.2,.38,boot);top=lambda a:16.55+.16*abs(sin(4*a))-.45*np.clip(cos(a),0,1)**6;yield from shaft(F,top,'kid','lining',.04,rows=26,rimmat='trim');yield from sole(F,'sole',.07,.08);yield from heel(1.2,'louis','kid','sole')
    s=np.linspace(-1,1,9)[None];k=np.linspace(0,1,27)[:,None];w=np.interp(k,[0,1],[.36,.30]);p=F(w*s,16.75+6.1*k,.065);yield lit(p,'trim',.45+.22*(1-s*s))
    for j in(-1,1):yield cord_(F(j*w[:,0]*1.12,16.70+6.15*k[:,0],.085),'trim',.05,5)
    yield from laces(F,np.linspace(17.0,22.75,17),np.linspace(.40,.33,17),'lace','metal',.13,.032);yield from tied(F,0,16.95,.22,.72,'lace')
    # A tendril of cord climbs each side, with gilt buds in its bends.
    for q in(-1,1):
        t=np.linspace(0,1,61);y=22.4-5.2*t;w=.34*(1-.45*t)*sin(TAU*2.5*t);yield cord_(F(q*1.60+w,y,.08),'trim',.034,4,(.5,.95))
        for i in range(5):
            u=.1+.2*i;h=22.4-5.2*u;g=.34*(1-.45*u)*(1 if i%2==0 else -1);v=np.linspace(0,1.6*pi,17);z=.17*(1-v/7);yield cord_(F(q*1.60+g*.25-np.sign(g)*(z*sin(v)+.02),h+.05-z*.9*(1-cos(v)),.085),'trim',.026,4,(.5,.95));yield from dot(F,q*1.60+g*1.28,h,.09,.065,'metal')
def cavalier():
    """Bucket tops: the shaft opens wide below the knee and turns down over itself, with a frill of lace inside."""
    F=last(.8,.02,boot);top=lambda a:17.9+0*a;yield from shaft(F,top,'leather','lining',.05,rows=24);yield from sole(F,'sole',.20,.13,v=.42);yield from heel(.8,'block','sole','sole')
    a=np.linspace(0,TAU,65)[None];t=np.linspace(0,1,19)[:,None];r=np.interp(t,[0,.25,.50,.62,.80,1],[.06,.22,.62,.84,.95,.98]);side=1-.52*abs(sin(a))**1.5;r=r*side;y=np.interp(t,[0,.25,.50,.62,.80,1],[18.3,17.5,16.75,16.72,17.25,18.05]);w=.05*sin(3*a+1)+.04*sin(5*a);p=F(a,y+.16*cos(a)*t+w*t,r+w*1.4*t);yield lit(p,'cuff',.50+.16*cos(a-.5)+.16*bell(t-.58,.14)+.05*sin(5*a),True);q=F(a,y[8:]+.16*cos(a)*t[8:]+w*t[8:],r[8:]+w*1.4*t[8:]-.06);yield lit(q,'lining',.36,n=-outwards(q,True));yield cord_(p[-1],'cuff',.045,5,closed=True)
    # The inside of the bucket, down to the leg.
    u=F(a,np.array([[16.80],[17.2],[17.7]]),np.array([[.66],[.34],[.06]])*(1-.52*abs(sin(a))**1.5));yield lit(u,'lining',.34,n=-outwards(u,True))
    c=np.linspace(0,TAU,161)[None];k=np.linspace(0,1,4)[:,None];g=F(c,16.80+.75*k,(.92+.12*k)*(1-.52*abs(sin(c))**1.5)+.03+.06*k*(1+sin(22*c)))+[0,0,0];yield lit(g,'frill',.62+.24*sin(22*c)*k,True);yield lit(g-outwards(g,True)*.03,'frill',.45+0*g[...,0],n=-outwards(g,True))
    # A butterfly flap over the instep.
    s=np.linspace(-1,1,17)[None];k=np.linspace(-1,1,9)[:,None];p=F(.95*s,22.45+(.24+.30*abs(s)**1.5)*k+.10*abs(s),.16+.05*(1-k*k));yield lit(p,'cuff',.55+.16*(1-k*k));yield lit(p-outwards(p)*.05,'lining',.4+0*p[...,0],n=-outwards(p))
    for j in(0,-1):yield cord_(p[j],'cuff',.03,4)
    yield from buckle(F,0,22.45,.25,'metal',.34,.24,.045);yield from strap(F,23.55,0,'strap',.07,.15,1.9,TAU-1.9)
# ---- two of a kind of their own
def laurel():
    """Sandals whose straps climb to below the knee, joined in front by a spine with small gilt leaves."""
    F=last(0,.0);G=lambda a,y,o=0:(lambda k:F(a,y,o)*(1-k)+onleg(a,y,o)*k)(ease((np.asarray(y,float)-22.1)/-.7)[...,None]);yield from sole(F,'sole',.08,.08);yield from insole(F,'lining')
    yield from strap(F,23.50,.0,'leather',.10,.05,-1.6,1.6);yield from strap(F,23.12,.06,'leather',.085,.05,-1.85,1.85)
    for y,t in((22.35,.16),(21.35,.05),(20.35,.05),(19.35,.05),(18.35,.05),(17.35,.05)):yield from strap(G,y,t,'leather',.085,.05)
    t=np.linspace(0,1,41);s=np.linspace(-1,1,5)[:,None];y=23.5-6.2*t;p=G(.11*s+0*t[None],y[None]+0*s,.075+.025*(1-s*s));yield lit(p,'leather',.55+.2*(1-s*s))
    a=np.linspace(pi-1.2,pi+1.2,23)[None];k=np.linspace(0,1,7)[:,None];e=23.6-.75*ease((1.2-abs(a-pi))/.8);p=F(a,e+(23.93-e)*k,.05);yield lit(p,'leather',.52+0*a*k,axis=(0,-.8));q=F(a,e+(23.93-e)*k,.02);yield lit(q,'lining',.4,n=-outwards(q,False,(0,-.8)));yield cord_(p[0],'leather',.035,4)
    for i,y in enumerate(np.linspace(17.0,22.9,13)):
        for s in(-1,1):
            u=np.linspace(0,1,7)[:,None];v=np.linspace(-1,1,3)[None];c=s*(.10+.34*u);g=G(c,y-.30*u+.11*v*sin(pi*u)**.8,.12+.05*u);yield lit(g,'leaf',.55+.3*(1-abs(v))*u,axis=(0,0));yield lit(g-outwards(g)*.02,'leaf',.4+0*g[...,0],n=-outwards(g))
    yield from dot(G,0,17.35,.13,.17,'stone',.6,True);yield from dot(F,0,23.12,.13,.13,'stone',.6,True)
def mules():
    """Mules for the dressing room: open at heel and toe, with a cloud of swansdown over the instep."""
    F=last(1.2,.15);yield from sole(F,'sole',.09,.06);yield from heel(1.2,'louis','satin','sole');yield from insole(F,'lining')
    a=np.linspace(-1.62,1.62,33)[None];k=np.linspace(0,1,9)[:,None];lo=lambda a:23.62+.31*ease((abs(a)-.55)/.75);hi=lambda a:22.98+.62*ease((abs(a)-.35)/1.2);p=F(a,hi(a)+(lo(a)-hi(a))*k,.075+.05*sin(pi*k));yield lit(p,'satin',.52+.22*cos(a)*sin(pi*k),axis=(0,-.8));q=F(a,hi(a)+(lo(a)-hi(a))*k,.045);yield lit(q,'lining',.42,n=-outwards(q,False,(0,-.8)))
    for j in(0,-1):yield cord_(p[j],'satin',.04,4)
    rng=np.random.default_rng(11);c0=F(np.array(0.),np.array(23.12),np.array(.24))
    for i in range(210):
        v=1-(i+.5)/210*1.15;b=i*2.399963;d=np.array([np.sqrt(max(0,1-v*v))*sin(b)*1.35,-v*.9,-np.sqrt(max(0,1-v*v))*cos(b)*.85-.25]);d=unit(d);L=rng.uniform(.42,.66);e=unit(np.cross(d,[.3,1,.2]));t=np.linspace(0,1,4)[:,None];q=c0+d*L*t+[0,.10,0]*t**2+e*.07*sin(3*t+i);yield 'down',uv(tube(q,np.array([.05,.058,.040,.006]),4),None,(.40+.3*max(0,v),.96))
    yield 'down',uv(orb(c0+[0,.02,-.02],[.34,.24,.24],10,6),None,(.3,.6));yield from dot(F,0,23.02,.80,.12,'stone',.8,True)
# ------------------------------------------------------------------
def c(color,deep,lit_,shadow=None,kind='at_cloth'):return dict(kind=kind,color=color,deep=deep,lit=lit_,**(dict(shadow=shadow) if shadow else {}))
GOLD=c('#c9a55a','#7a5a26','#f3dfa6',kind='at_plate');SILVER=c('#b9b7b2','#66645f','#f2f0eb',kind='at_plate');BRASS=c('#a98c52','#5d4a25','#dcc790',kind='at_plate');DARK=c('#2a211c','#14100d','#54463c','#0c0907');TAN=c('#b98e63','#7a5836','#e0bd95','#5b4027')
def cloths(**k):return k
SHOES=dict(
 louis=("Louis Heel Court Pumps",louis,'highheel',cloths(satin=c('#7b2f45','#451826','#b8667b','#2f0f19'),lining=c('#e9d8c9','#b9a08c','#fbf1e7','#96806e'),trim=c('#c9a867','#8a6b35','#efdba9','#694f25'),sole=TAN,metal=GOLD,stone=dict(kind='at_gem',color='#c9d8e6',deep='#6f8296',lit='#ffffff')),dict(satin='satin',lining='silk',trim='satin',sole='lacquer')),
 sling=("Pearl Slingback Kitten Heels",sling,'heel',cloths(patent=c('#1f1d20','#0d0c0e','#5c5960','#060607'),lining=c('#dcc3ae','#a98b74','#f3e3d4','#8a6f5a'),bow=c('#ede6da','#b8ad9b','#fffdf7','#978b78'),sole=DARK,metal=GOLD,pearl=dict(kind='pearl',color='#f4eee4')),dict(patent='lacquer',lining='silk',bow='satin',sole='lacquer')),
 tstrap=("T-Strap Dance Shoes",tstrap,'heel',cloths(leather=c('#e6d7bd','#ad9a7a','#fbf3e2','#8b7a5d'),accent=c('#6b3f2a','#3a2015','#a87558','#26140d'),heel=c('#54321f','#2d190f','#8a5d42','#1c0f09'),lining=c('#cdb299','#957a62','#e8d5c2','#75604c'),sole=TAN,metal=BRASS),dict(leather='lacquer',accent='lacquer',heel='lacquer',lining='linen',sole='lacquer')),
 ribbons=("Ribbon-Laced Evening Sandals",ribbons,'highheel',cloths(satin=c('#5a6f8f','#303f57','#9db1cc','#202b3d'),ribbon=c('#7288a8','#42546f','#b6c6dc','#2f3d53'),lining=c('#dfe3ea','#a7afbd','#f8fafc','#868e9d'),sole=c('#cfc6b8','#968c7c','#ece5da','#766d5f'),stone=dict(kind='at_gem',color='#b9d3ee',deep='#5b7898',lit='#ffffff')),dict(satin='satin',ribbon='satin',lining='silk',sole='lacquer')),
 ballet=("Drawstring Ballet Flats",ballet,'flat',cloths(leather=c('#dcb3a8','#a67a70','#f4d9d1','#855e55'),cap=c('#8c4f52','#562c2f','#bf8283','#3e1e20'),lining=c('#f0e4d8','#c0ae9e','#fdf7f0','#9d8c7d'),sole=TAN),dict(leather='lacquer',cap='satin',lining='linen',sole='lacquer')),
 loafer=("Tasselled Saddle Loafers",loafer,'flat',cloths(leather=c('#5f2f25','#321610','#9a6152','#200d09'),strap=c('#4a241c','#28110c','#824f42','#190a07'),tassel=c('#6f3a2d','#3e1d15','#a87060','#2a120d'),lining=c('#c9a987','#90734f','#e6cdb0','#6f583b'),sole=DARK),dict(leather='lacquer',strap='lacquer',tassel='lacquer',lining='linen',sole='lacquer')),
 janes=("Double-Strap Mary Janes",janes,'flat',cloths(patent=c('#262b3e','#11141f','#69718e','#090b12'),lining=c('#cfc3b6','#978b7e','#ece3d9','#766b5f'),welt=c('#c7b18d','#8d7853','#e8d8bb','#6d5b3d'),sole=c('#1d1b1c','#0d0c0d','#444143','#070607'),stitch=c('#8d95b0','#565d76','#c3c9db','#3f455a'),metal=SILVER),dict(patent='lacquer',lining='linen',welt='linen',sole='lacquer',stitch='linen')),
 spats=("Buttoned Gaiter Boots",spats,'heel closed',cloths(gaiter=c('#d8cdbb','#a29581','#f3ecdf','#827663'),leather=c('#2c2422','#141010','#655753','#0b0808'),lining=c('#8d7f6e','#5f5447','#b5a897','#483f35'),strap=c('#3a302c','#1c1614','#6d5f59','#100c0b'),stitch=c('#c9bca8','#8f836f','#ece3d4','#716653'),sole=DARK,button=dict(kind='pearl',color='#4a3f39')),dict(gaiter='linen',leather='lacquer',lining='linen',strap='lacquer',stitch='linen',sole='lacquer')),
 chelsea=("Plain Chelsea Boots",chelsea,None,cloths(leather=c('#3b2a22','#1e140f','#77594a','#120c08'),elastic=c('#241f1d','#100e0d','#4d4541','#090807'),lining=c('#a58a6c','#735d44','#cbb193','#574632'),welt=c('#8d6d4a','#5a4329','#b99a76','#43311d'),sole=DARK),dict(leather='lacquer',elastic='linen',lining='linen',welt='linen',sole='lacquer')),
 cuffed=("Fur-Cuffed Laced Ankle Boots",cuffed,'heel closed',cloths(suede=c('#6f7b6a','#3f493c','#a3ae9c','#2c342a'),fur=c('#efe8dc','#b7ac9b','#fffdf8','#968a78'),tongue=c('#525c4e','#2d342a','#828d7c','#1f241d'),lace=c('#d9c9a8','#a08f6c','#f3e8cf','#7f7050'),sole=DARK,metal=BRASS),dict(suede='velvet',fur='fur',tongue='velvet',lace='linen',sole='lacquer')),
 riding=("Turned-Top Riding Boots",riding,None,cloths(leather=c('#1f1b1a','#0c0a0a','#5b5350','#060505'),cuff=c('#a87447','#6c4526','#d5a679','#4f3119'),strap=c('#2a2422','#120f0e','#625856','#0a0808'),lining=c('#8c6c4c','#5b4329','#b69674','#44311d'),sole=DARK,metal=SILVER),dict(leather='lacquer',cuff='lacquer',strap='lacquer',lining='linen',sole='lacquer')),
 laced=("Scalloped Laced Court Boots",laced,'highheel closed',cloths(kid=c('#efe7da','#b9ad9a','#fffdf8','#988b77'),trim=c('#c9a66a','#8b6c38','#eed8a8','#6a5128'),lace=c('#dcc089','#a18450','#f5e4bb','#7e6639'),lining=c('#e6cfc6','#b2948a','#f8e9e3','#8f746b'),sole=TAN,metal=GOLD),dict(kid='lacquer',trim='satin',lace='satin',lining='silk',sole='lacquer')),
 cavalier=("Cavalier Bucket-Top Boots",cavalier,'heel closed',cloths(leather=c('#7a5436','#45301d','#b58a66','#2f1f12'),cuff=c('#8d6542','#543a24','#c69c77','#3b2817'),lining=c('#4d1f24','#2a0f12','#7f454b','#1b090b'),frill=c('#f5efe3','#c3b8a5','#ffffff','#a0947f'),strap=c('#543824','#2e1d11','#8a6549','#1d120a'),sole=DARK,metal=BRASS),dict(leather='lacquer',cuff='velvet',lining='satin',frill='linen',strap='lacquer',sole='lacquer')),
 laurel=("Laurel-Spined Tall Sandals",laurel,'flat',cloths(leather=c('#9c6c42','#614023','#cd9f74','#472d17'),lining=c('#d9bd98','#a18560','#f0dcc0','#7e6746'),sole=TAN,leaf=GOLD,stone=dict(kind='at_gem',color='#5f8f7a',deep='#2b4d3f',lit='#d5f2e4')),dict(leather='lacquer',lining='linen',sole='lacquer')),
 mules=("Swansdown Boudoir Mules",mules,'highheel',cloths(satin=c('#d9a3ab','#a06a74','#f6d5da','#7f4f59'),lining=c('#f7ece6','#cbb8ae','#ffffff','#a9968b'),down=c('#f6dfe1','#cfa9ae','#ffffff','#b08a90'),sole=c('#d8c5b2','#a08b77','#f1e4d6','#7f6c5a'),stone=dict(kind='at_gem',color='#f3dbe4',deep='#a97d8e',lit='#ffffff')),dict(satin='satin',lining='silk',down='fur',sole='lacquer')))
parts={k:v[1] for k,v in SHOES.items()}
def recipes():
    return {k:dict(type='9-1',name=n,pieces=[dict(id='shoes',kind='footwear',part=k,bone='boots')],materials=m,surfaces=s,traits=t.split() if t else []) for k,(n,f,t,m,s) in SHOES.items()}
