"""Ten pieces for the head, of 3.0. They belong to no outfit.
They are measured on hair whose crown stands 9.4 above the shoulders, 4.7 to either side of the middle at the temples. The mod lifts or lowers them on fuller or flatter hair."""
from .tailor import *
from .modern import lit,piece,both,cord_,pearls
from .modern import knotbow as _bow
from .atelier import ease,bell,ramp,grainy,cutout,flower,leaf,plume,jewel,frame,beads,ribbon,loop,knot,drop,ROSE,DAISY,MUM,PEONY,BUD
from .materials import rgb
HAIR=9.4
def knotbow(c,ax,*a,**k):return _bow(c,tuple(np.asarray(q,float) for q in ax),*a,**k)
def facing(p,mat,v,away,closed=False,gap=.05,back=None,under=None,u=None):
    """Cloth with two sides. away: a place it turns its back to."""
    n=normals(p,closed);n=n*np.sign((n*(p-np.asarray(away,float))).sum());w=np.linspace(.015,.985,p.shape[1])[None] if u is None else u;v=np.clip(np.broadcast_to(v,p.shape[:2]),.03,.97)
    yield mat,piece(p,n,w,v);yield back or mat,piece(p-n*gap,-n,w,np.clip(v*.75 if under is None else under+0*v,.03,.97))
def fold(x,n):return abs((x*n)%2-1)*.97+.015
def gathered(line,out,down,wide,count,mat,depth=.18,back=None,rows=4,level=.58,repeat=None,flare=.0,gap=.03,phase=0.):
    """A frill. line: its sewn edge, down: the way it falls, out: the way its waves stand."""
    n=len(line);t=np.linspace(0,1,n);k=np.linspace(0,1,rows)[:,None];s=sin(TAU*count*t+phase)+.3*sin(TAU*count*.37*t+1.);down=np.broadcast_to(down,line.shape);out=np.broadcast_to(out,line.shape);w=np.broadcast_to(wide,(n,))
    p=line[None]+down[None]*(w*k*(1+.05*s))[...,None]+out[None]*(depth*s*k**.8+flare*k)[...,None];m=normals(p,False);m=m*np.sign((m*out[None]).sum()+1e-9);u=fold(t,repeat)[None] if repeat else (.015+.97*t)[None];v=np.clip((.04+.92*k+0*t) if repeat else level+.22*s*k-.12*(1-k),.03,.97)
    yield mat,piece(p,m,u,v);yield back or mat,piece(p-m*gap,-m,u,np.clip(v if repeat else v-.16,.03,.97))
def arc(r=4.98,y=-4.9,h=5.05,z=-.6,t0=-76,t1=76,n=49,lean=0.):
    """From ear to ear over the hair. lean: how far the top lies behind the ends."""
    a=np.radians(np.linspace(t0,t1,n));c=abs(cos(a))**.62;return np.stack([r*np.sign(sin(a))*abs(sin(a))**.78,y-h*c,z+lean*c],-1)
def around(line):t=unit(np.gradient(line,axis=0));o=unit(line-np.array([0,-4.6,.3]));o=unit(o-t*(o*t).sum(-1,keepdims=True));return t,o,np.cross(t,o)
def padded(line,w,h,mat,pleats=0,v=.56,seg=13):
    """A stuffed roll along a line. w: half its width, h: its height."""
    t,o,s=around(line);n=len(line);a=np.linspace(0,TAU,seg)[None];e=ease(np.minimum(np.linspace(0,1,n),np.linspace(1,0,n))/.06)[:,None]*.75+.25;r=1+(.045*sin(pleats*TAU*np.linspace(0,1,n)+0)[:,None]+.02*sin(2.7*pleats*np.linspace(0,TAU,n))[:,None] if pleats else 0)
    p=line[:,None]+s[:,None]*(w*e*r*cos(a))[...,None]+o[:,None]*(h*e*r*(sin(a)+.55))[...,None];m=normals(p,False);m=m*np.sign((m*(p-line[:,None]-o[:,None]*h*.55)).sum());g=.12*sin(pleats*TAU*np.linspace(0,1,n))[:,None] if pleats else 0;return mat,piece(p,m,np.linspace(.02,.98,n)[:,None],np.clip(v+.20*sin(a)+g,.03,.97))
def spray(c,d,out,n,l,mat,seed=0,wide=.30,open_=1.3):
    c,d,out=(np.asarray(q,float) for q in(c,d,out));d=unit(d);e=unit(np.cross(out,d));r=np.random.default_rng(seed)
    for i in range(n):b=(i/(max(1,n-1))-.5)*open_;yield leaf(c,d*cos(b)+e*sin(b)+out*r.uniform(-.1,.25),out,l*(1-.25*abs(b))*r.uniform(.9,1.1),mat,wide)
# ------------------------------------------------------------------ 1 · garden cartwheel of horsehair
C1=Hat((.0,-9.05,.25),(.20,-1,-.10),1.04)
def wheel(a,k,off=0.):
    a,k=np.broadcast_arrays(np.asarray(a,float),np.asarray(k,float));L=4.35+.45*cos(a)+.25*sin(a+.6);h=.10*k+k**1.7*(.42*sin(2*a+.7)-.50*cos(a)*(cos(a)>0)+.25*sin(3*a)-.35*(1-abs(cos(a))));return C1.at(a,4.62+L*k,h+off)
def cartwheel():
    a=np.linspace(0,TAU,121)[None];top=C1.at(0,0,-4.)
    # Four bands of openwork horsehair, bound in satin, on fine wires.
    for i,(k0,k1) in enumerate(((.0,.30),(.30,.56),(.56,.80),(.80,1.))):
        k=np.linspace(k0,k1,4)[:,None];p=wheel(a,k,.02*i);n=normals(p,True);n=n*np.sign((n@C1.up).sum());u=fold(a/TAU,20+4*i);v=(k-k0)/(k1-k0)*.94+.03
        yield 'crin',piece(p,n,u,v+0*a);yield 'crin',piece(p-n*.03,-n,u,v+0*a);yield 'satin',uv(tube(wheel(a[0],k1,.02*i),.055 if i<3 else .085,6,closed=True),None,(.45,.92))
    for i in range(16):b=TAU*(i+.5)/16;yield 'wire',uv(tube(wheel(b,np.linspace(.02,1,9),-.045),.024,4),None,(.4,.9))
    # The crown is low and pleated in a spiral.
    k=np.linspace(0,1,15)[:,None];r=np.interp(k,[0,.25,.45,.62,.80,1],[4.72,4.64,4.42,3.82,2.2,.03]);h=np.interp(k,[0,.25,.45,.62,.80,1],[-.05,.75,1.25,1.62,1.86,1.92]);s=sin(18*a+7*k);r=r*(1+.016*s);yield from facing(C1.at(a,r,h+.035*s*(k<.95)),'silk',.55+.24*s-.08*k,top,True,.07)
    yield 'silk',uv(orb(C1.at(0,0,1.95),[.34,.18,.34],12,6),None,(.35,.85))
    z=np.linspace(0,1,7)[:,None];yield from facing(C1.at(a,4.72+.14*sin(pi*z)+.05*sin(TAU*2.5*z)+.03*sin(9*a+3*z),.02+.88*z+.04*sin(4*a)),'satin',.55+.26*sin(TAU*2.5*z)+.06*cos(3*a),top,True,.04)
    # Poppies, cornflowers and barley on her right.
    for b,r,h,z,k,m,j in((-.95,5.0,.75,1.30,PEONY,'poppy',1),(-1.50,5.15,.70,1.10,PEONY,'poppy',2),(-.45,5.05,.55,.80,MUM,'corn',3),(-1.95,4.95,.65,.78,MUM,'corn',4),(-1.22,4.55,1.45,.74,MUM,'corn',5),(-1.70,4.45,1.35,.60,DAISY,'daisy',6),(-.72,4.50,1.35,.62,DAISY,'daisy',7),(-1.22,5.85,.62,.60,DAISY,'daisy',8)):
        yield from flower(C1.at(b,r,h),unit(C1.out(b)*.75+C1.up*.75),z,k,m,'seed' if m!='daisy' else 'gold',j,20+j,5)
    for b,r,h,db in((-.15,4.8,.45,.8),(-.60,5.7,.40,.3),(-2.25,4.9,.45,-.8),(-1.85,5.6,.45,-.4),(-1.2,5.2,.35,.05)):c=C1.at(b,r,h);yield leaf(c,C1.at(b+db*.35,r+.8,h+.18)-c,C1.up+C1.out(b)*.4,1.15,'corn',.24)
    for j,b in enumerate((-.35,-1.05,-1.75,-2.15)):
        q=np.array([C1.at(b,4.75,.6),C1.at(b+.10*(-1)**j,5.2,1.45),C1.at(b+.16*(-1)**j,5.75,2.05)]);c=path(q,16);yield 'wheat',uv(tube(c[:9],.030,4),None,(.35,.8))
        for i in range(9,16):
            o=c[i];d=unit(c[min(15,i+1)]-c[i-1]);s=unit(np.cross(d,C1.out(b)))
            for g in(-1,1):yield 'wheat',orbat(o+s*.09*g,(s,d,np.cross(s,d)),(.065,.14,.065),6,4);yield 'wheat',uv(tube(np.array([o+s*.10*g,o+s*.24*g+d*.42]),np.array([.012,.004]),3),None,(.5,.95))
    c=C1.at(pi,4.75,.52);o=unit(C1.out(pi)+C1.up*.2);yield from knotbow(c+o*.1,(C1.x,-unit(C1.up-o*(C1.up@o)),o),1.55,.62,'satin',((-.55,2.0,.40),(.50,2.45,.42)),.34,.15,3)
# ------------------------------------------------------------------ 2 · calash
def hood(t,k,off=0.):
    """t: from ear to ear, 0 to 1. k: 0 at the face, 1 at the nape."""
    t,k=np.broadcast_arrays(np.asarray(t,float),np.asarray(k,float));a=pi*(t-.5);q=np.radians(-38+146*k);R=6.05+.75*(1-k)**2-.35*k+off;c=np.maximum(0,cos(a))**.72;s=np.sign(sin(a))*abs(sin(a))**.80;w=5.35+.30*sin(pi*k)+off*.8;return np.stack([w*s,-4.65-R*c*cos(q)*(1+.02*0),.75+R*c*sin(q)],-1)
def calash():
    t=np.linspace(0,1,81)[None];mid=np.array([0,-4.6,.8]);n=6
    for i in range(n-1):
        # Between two canes the silk is gathered and puffs out.
        k=np.linspace(0,1,9)[:,None];K=(i+k)/(n-1);g=sin(TAU*26*t+1.3*i+2.2*k)+.35*sin(TAU*9.3*t+i);puff=.42*sin(pi*k)**.75*(1+.16*g)*(.35+.65*sin(pi*t)**.5);p=hood(t,K,puff+.03);yield from facing(p,'silk',.52+.20*g*sin(pi*k)**.5+.12*sin(pi*k)-.16*abs(2*k-1)**3,mid,False,.10,'lining',.42)
    for i in range(n):
        q=hood(t[0],i/(n-1),.05);yield 'cane',uv(tube(q,.105 if i else .13,7),None,(.40,.92))
        for g in(0,-1):yield 'gold',orb(q[g]+[0,.05,0],[.17,.17,.17],8,6)
    # Pinked frills lie on both sides of the first cane, a deeper one falls on the nape.
    q=hood(t[0],0.,.05);o=unit(q-mid);d=unit(np.stack([0*q[:,0],-.25+0*q[:,0],-1+0*q[:,0]],-1));yield from gathered(q+d*.05,o,d,.62*(.55+.45*sin(pi*t[0])**.5),30,'silk',.16,'lining',4,.62,None,.10);yield from gathered(q-d*.05+o*.08,o,-d,.45,30,'silk',.14,'silk',4,.60,None,.12)
    yield from beads_(q+o*.13,41,.075,'pearl')
    q=hood(t[0],1.,.02);keep=slice(6,75);b=q[keep];yield from gathered(b,np.stack([b[:,0]*.12,0*b[:,0],1+0*b[:,0]],-1),unit(np.stack([b[:,0]*.02,1+0*b[:,0],.35+0*b[:,0]],-1)),1.55,16,'silk',.22,'lining',6,.55,None,.10)
    # A drawstring closes the back with a bow, and a rose sits where the strings are tied to the first cane.
    c=hood(.5,1.,.18);yield from knotbow(c+[0,.05,.12],((1.,0,0),(0,1,0),(0,0,1)),1.7,.72,'ribbon',((-.6,2.6,.42),(.55,3.0,.44)),.36,.12,2)
    for s in(-1,1):
        e=hood(.5+.5*s*.985,.10,.10);yield from rosette(e+[s*.12,-.10,-.1],(s,0,-.35),.72,'ribbon',2.4,3+s);yield 'pearl',orb(e+[s*.42,-.10,-.22],[.13]*3,8,6)
        q=np.array([e,[s*4.9,-2.6,-1.5],[s*3.6,-1.0,-2.9],[s*1.4,.05,-3.75],[s*.12,.25,-3.95]]);yield from ribbon(q,(0,.35,-1),(.30,.34,.34,.28,.16),'ribbon',None,0.,.10,5,26,.05)
    yield from knotbow(np.array([0,.28,-4.02]),((1.,0,0),(0,1,0),(0,0,-1)),1.35,.62,'ribbon',((-.62,2.2,.36),(.55,2.65,.38)),.32,.10,5)
def beads_(line,n,r,mat):
    d=np.r_[0,np.linalg.norm(np.diff(line,axis=0),axis=1).cumsum()];s=np.linspace(0,d[-1],n);q=np.stack([np.interp(s,d,line[:,i]) for i in range(3)],-1)
    for p in q:yield mat,orb(p,[r]*3,7,5)
# ------------------------------------------------------------------ 3 · tricorne
C3=Hat((0,-8.75,.35),(.10,-1,.05),1.05)
def cocked(a,k,off=0.):
    a,k=np.broadcast_arrays(np.asarray(a,float),np.asarray(k,float));m=abs(cos(1.5*a));f=np.radians(14+112*(1-m**1.5)**1.05);L=3.55-.25*m+.35*(cos(1.5*a)>0)*(cos(a)>.5)*m;q=f*k;r=4.55+L*np.where(f>.01,sin(q)/f,k);h=L*(1-cos(q))/f;return C3.at(a,r-off*sin(q),h+off*cos(q))
def tricorne():
    a=np.linspace(0,TAU,145)[None];k=np.linspace(0,1,11)[:,None];mid=C3.at(0,0,1.2);p=cocked(a,k);n=normals(p,True);n=n*np.sign((n@C3.up).sum());u=fold(a/TAU,12);yield 'velvet',piece(p,n,u,np.clip(.56+.12*k+.05*cos(3*a),0,1)+0*a);yield 'velvet',piece(p-n*.12,-n,u,np.clip(.60-.10*k+.06*cos(3*a),0,1)+0*a)
    # Broad galloon on both faces of the edge, then a fringe of down.
    for s in(1,-1):
        k=np.linspace(.80,.985,4)[:,None];q=cocked(a,k);m=normals(q,True);m=m*np.sign((m@C3.up).sum());q=q+m*(.03 if s>0 else -.15);yield 'galloon',piece(q,m*s,fold(a/TAU,34),(k-.80)/.185*.92+.04+0*a)
    e=cocked(a[0],1.);yield 'gold',uv(tube(e,.085,6,closed=True),None,(.42,.96));b=np.linspace(0,TAU,433);e=cocked(b,1.);o=unit(cocked(b,1.)-cocked(b,.86));s=C3.up*np.ones((433,1));yield from gathered(e,unit(np.cross(o,np.gradient(e,axis=0))),o,.62,70,'down',.12,'down',4,.6,72,.0)
    k=np.linspace(0,1,13)[:,None];r=np.interp(k,[0,.45,.62,.78,1],[4.55,4.30,3.95,2.7,.02]);h=np.interp(k,[0,.45,.62,.78,1],[-.05,1.95,2.45,2.75,2.86]);yield from facing(C3.at(a,r,h),'velvet',.52+.08*cos(a-.6)-.05*k,mid-C3.up*2,True,.08)
    z=np.linspace(0,1,5)[:,None];yield from facing(C3.at(a,4.62+.05*sin(pi*z),.02+.62*z),'ribbon',.55+.16*sin(TAU*z),mid,True,.03)
    # Cockade with a jewelled button on her left, two short feathers behind it.
    b=pi/3;c=C3.at(b,5.05,1.65);o=unit(C3.out(b)*-.15+C3.up*.35+C3.out(b)*1.1);c=cocked(b,.62,-.22);yield from rosette(c,o,1.18,'ribbon',3.0,4);yield from jewel(c+o*.42,o,.34,'gold','stone')
    for i in range(10):q=TAU*i/10;E,D,O=frame(o);yield 'pearl',orb(c+o*.36+E*.55*sin(q)+D*.55*cos(q),[.075]*3,7,5)
    for j,(l,w,t) in enumerate(((5.6,.80,.0),(4.6,.72,.45),(3.6,.60,-.35))):q=[C3.at(b+.12,4.9,1.7+.1*j),C3.at(b+.62,5.1+.15*j,3.5+.3*t),C3.at(b+1.25,5.3+.25*j,3.7+.5*t),C3.at(b+1.25+l*.13,6.0+.35*j,2.7+.5*t)];yield from plume(q,C3.up*.5+C3.out(b+1.),w,'feather',24,.38)
    q=[cocked(b+.25,.75,.12),C3.at(1.75,4.7,.9),C3.at(2.35,4.75,.75),cocked(3*pi/3-.25,.72,.12)];yield from links_(q)
def links_(q):
    c=path(np.array(q),40);yield 'gold',uv(tube(c,.045,5),None,(.45,.95));yield from beads_(c,17,.085,'pearl')
# ------------------------------------------------------------------ 4 · comet
C4=Hat((1.55,-9.55,-1.25),(.62,-1,-.42),1.0)
def comet():
    a=np.linspace(0,TAU,57)[None];low=C4.at(0,0,-3.);k=np.linspace(0,1,11)[:,None];r=np.interp(k,[0,.12,.55,.85,1],[2.62,2.66,2.10,.95,.02]);h=np.interp(k,[0,.12,.55,.85,1],[-.12,.08,.52,.78,.84])+.10*sin(a)*k*0;yield from facing(C4.at(a,r,h),'velvet',.52+.10*cos(a-.5),low,True,.10,'silk',.45);yield 'silver',uv(tube(C4.at(a[0],2.66,.02),.075,6,closed=True),None,(.45,.95))
    yield from beads_(C4.at(a[0],2.42,.30),37,.075,'pearl')
    # Swirls of soutache on the felt.
    for i in range(7):b=TAU*i/7;t=np.linspace(0,1,22);R=.55+1.5*t;yield 'silver',uv(tube(C4.at(b+1.5*(1-t)**1.2+.0*t,R,np.interp(R,[0,.95,2.10,2.66],[.90,.83,.58,.13])),.030,4),None,(.5,.95))
    # The comet: curled quills that sweep to the back, each a little longer.
    for j in range(7):
        g=j/6;q=[C4.at(1.2+.3*g,1.3,.75),C4.at(1.7+.2*g,2.6+.5*g,2.2+.9*g),C4.at(2.15+.18*g,4.4+.7*g,2.9+1.0*g),C4.at(2.45+.20*g,6.3+.8*g,2.2+.9*g),C4.at(2.62+.30*g,7.1+.6*g,1.0+.7*g)];yield from plume(q,C4.up*.55+C4.out(1.7)*(1-2*g),.46+.08*g,'feather',26,.42,'silver')
    for j in range(5):q=path([C4.at(1.0,1.2,.75),C4.at(1.3+.24*j,2.5,2.0+.25*j),C4.at(1.7+.24*j,4.0,2.5+.3*j)],14);yield 'silver',uv(tube(q,np.linspace(.028,.014,14),4),None,(.5,.95));yield 'stone',orb(q[-1],[.13,.13,.13],8,5,True)
    # A star of silver and crystal in front of the feathers.
    c=C4.at(1.05,1.15,.86);o=unit(C4.up*.8+C4.out(.6)*.6);E,D,O=frame(o)
    for i in range(16):b=TAU*i/16;l=1.05 if i%4==0 else .72 if i%2==0 else .42;d=E*sin(b)-D*cos(b);yield 'silver',uv(tube(np.array([c+o*.12+d*.16,c+o*.16+d*l]),np.array([.080,.010]),4),None,(.45,.98))
    yield from jewel(c+o*.14,o,.33,'silver','stone')
    for i in range(8):b=TAU*(i+.5)/8;d=E*sin(b)-D*cos(b);yield 'stone',orb(c+o*.16+d*.52,[.07]*3,6,4,True)
    # A short veil of net, spotted, stands clear of the brow.
    t=np.linspace(0,1,49)[None];k=np.linspace(0,1,11)[:,None];b=np.radians(-78+150*t);rx=5.15+1.35*k-.45*k*k;rz=5.0+1.55*k-.45*k*k;y=-9.75+.45*(1-sin(pi*t))+k*(4.15-1.35*abs(2*t-1)**2);w=.10*sin(TAU*7*t)*k;p=np.stack(np.broadcast_arrays((rx+w)*sin(b),y,-(rz+w)*cos(b)),-1);n=normals(p,False);n=n*np.sign((n*(p*[1,0,1])).sum());u=fold(t,5);v=.03+.94*k+0*t;yield 'net',piece(p,n,u,v);yield 'net',piece(p-n*.02,-n,u,v)
    yield 'silver',uv(tube(p[0],.035,4),None,(.4,.9))
# ------------------------------------------------------------------ 5 · wheat-ear diadem
def diadem():
    L=arc(5.0,-4.95,4.95,-2.55,-80,80,81,.35);t,o,s=around(L);n=81;f=np.array([0,-.28,-1.]);f=unit(f)
    # Two rails, and between them leaves of stones.
    for d,r in((-.16,.075),(.30,.060)):yield 'gold',uv(tube(L+o*d+f*.05,r,6),None,(.42,.96))
    yield from beads_(L+o*.07+f*.10,61,.085,'crystal');yield from beads_(L+o*.42+f*.05,47,.060,'pearl')
    E=np.array([1.,0,0]);U=np.array([0,-1.,.12])
    for g in(-1,1):
        for j in range(6):
            i=int(40+g*(3+5.6*j));c=L[i]+o[i]*.36;h=(3.0-.36*j)*.86;d=unit(o[i]*.72+U*(.30+.12*j)+E*g*.10);e=unit(np.cross(d,f));q=c+np.outer(np.linspace(0,1,17),d)*h+np.outer(np.linspace(0,1,17)**2,E*g)*(.30+.12*j)+np.outer(sin(pi*np.linspace(0,1,17)),f)*.12;yield 'gold',uv(tube(q,np.linspace(.050,.020,17),5),None,(.45,.95))
            for k in range(5,17,2):
                a=unit(q[min(16,k+1)]-q[k-1]);z=unit(np.cross(a,f));w=.115*(1-.35*(k-5)/11)
                for m in(-1,1):D=unit(a+z*m*.55);yield 'crystal' if (k//2)%2 else 'gold',orbat(q[k]+z*m*.12+f*.04,(unit(np.cross(D,f)),D,unit(np.cross(unit(np.cross(D,f)),D))),(w*.62,w*1.45,w*.62),7,5,(k//2)%2==1);yield 'gold',uv(tube(np.array([q[k]+z*m*.15+D*.08,q[k]+z*m*.26+D*.52]),np.array([.014,.004]),3),None,(.5,.98))
            yield 'crystal',orbat(q[-1]+unit(q[-1]-q[-2])*.10,(e,d,unit(np.cross(e,d))),(.075,.17,.075),7,5,True)
            # A leaf bends out at the foot of every ear.
            yield from (('gold',m) for _,m in [leaf(c,unit(o[i]*.55+E*g*.9),f,.95-.06*j,'gold',.24)])
    c=L[40]+o[40]*.92+f*.24;yield from jewel(c,f,.46,'gold','stone',(.80,1.15))
    for i in range(14):b=TAU*i/14;yield 'crystal',orb(c+E*.52*sin(b)+np.array([0,-1,0])*.70*cos(b)+f*.06,[.080]*3,7,5,True)
    yield 'pearl',orb(c+[0,-1.05,.02],[.16,.21,.16],9,7);yield 'gold',uv(tube(np.array([c+[0,.72,-.02],c+[0,1.0,-.10]]),.024,4),None,(.5,.9));yield 'pearl',orb(c+[0,1.16,-.12],[.13,.19,.13],9,7)
    for g in(0,-1):yield 'gold',orb(L[g],[.14]*3,8,6)
# ------------------------------------------------------------------ 6 · heart-shaped attifet
def attifet():
    def rim(t):
        x=2*t-1;a=abs(x);b=np.radians(112)*x;lobe=1.35*np.exp(-((a-.40)/.24)**2)-.62*np.exp(-(a/.13)**2);return b,a,lobe
    t=np.linspace(0,1,113);b,a,lobe=rim(t);k=np.linspace(0,1,8)[:,None]
    # Its foot lies on the hair from ear to ear, the upper edge stands out like the top of a heart.
    base=np.stack([4.92*sin(b),-8.75+5.1*np.clip((a-.30)/.70,0,1)**1.55-.55*np.exp(-(a/.35)**2),-(3.55*cos(b)+.4)],-1);out=unit(np.stack([sin(b)*1.15,-.85-.35*lobe*0+0*b,-.55*cos(b)-.15],-1));tall=1.25+lobe*.95-.55*a**2;p=base[None]+out[None]*(tall*k)[...,None]+np.array([0,-.12,-.55])*(sin(pi*k*.5)**2*tall)[...,None]*.35;front=np.array([0,-3.,6.])
    n=normals(p,False);n=n*np.sign((n*(p-front)).sum());u=(.015+.97*t)[None];yield 'velvet',piece(p,n,u,np.clip(.48+.16*k+.05*sin(9*t),0,1));yield 'silk',piece(p-n*.09,-n,u,np.clip(.55-.10*k+0*t,0,1))
    for r,q in((.10,p[-1]),(.075,p[0])):yield 'gold',uv(tube(q,r,6),None,(.42,.96))
    # A network of gold cord with a pearl in every mesh.
    P=lambda T,K:np.stack([np.interp(T,t,np.array([np.interp(K,k[:,0],p[:,j,i]) for j in range(113)])) for i in range(3)],-1)
    N=26
    for i in range(N+1):
        for g in(-1,1):
            T0,T1=i/N,(i+g)/N
            if 0<=T1<=1:
                h=np.linspace(0,1,5);j=np.clip(((T0+(T1-T0)*h)*112),0,112);q=[]
                for J,K in zip(j,h*7*.93+.25):j0,k0=int(min(J,111)),int(min(K,6));fj,fk=J-j0,K-k0;q.append((p[k0,j0]*(1-fj)+p[k0,j0+1]*fj)*(1-fk)+(p[k0+1,j0]*(1-fj)+p[k0+1,j0+1]*fj)*fk+n[k0,j0]*.05)
                yield 'gold',uv(tube(np.array(q),.026,4),None,(.45,.95))
        J=int(np.clip(i/N*112,1,111));yield 'pearl',orb(p[3,J]*.45+p[4,J]*.55+n[3,J]*.09,[.105 if i%2 else .080]*3,7,5)
    # Bobbin lace in scallops, pearls along the edge and a drop at the dip of the brow.
    yield from gathered(p[-1],n[-1],unit(p[-1]-p[-3]),.62,11,'lace',.06,'lace',4,.6,30)
    for q in p[-1][2:-2:4]:yield 'pearl',orb(q+n[-1][56]*.05,[.115]*3,8,6)
    m=p[0,56]+n[0,56]*.12;yield from jewel(m+[0,-.35,-.05],unit(np.array([0,-.2,-1.])),.30,'gold','stone');yield 'gold',uv(tube(np.array([m+[0,.0,-.1],m+[0,.34,-.18]]),.022,4),None,(.5,.9));yield 'pearl',orb(m+[0,.55,-.20],[.13,.22,.13],9,7)
    # The cap behind is quilted silk with gold bands. It ends above the nape and lets the hair fall.
    q=np.linspace(0,1,89)[None];K=np.linspace(0,1,17)[:,None];bb=np.radians(112)*(2*q-1);aa=abs(2*q-1);y0=-8.75+5.1*np.clip((aa-.30)/.70,0,1)**1.55-.55*np.exp(-(aa/.35)**2);A=np.stack(np.broadcast_arrays(4.92*sin(bb),y0,-(3.55*cos(bb)+.4)),-1);end=np.stack(np.broadcast_arrays(3.6*sin(bb*.9),-7.35+1.2*aa**2,5.25-1.1*aa**2),-1);top=np.stack(np.broadcast_arrays(4.6*sin(bb*.95),-10.15+3.2*aa**2.2,1.1+.8*aa),-1);S=A*(1-K[...,None])**2+top*(2*K*(1-K))[...,None]*1.16+end*(K**2)[...,None];o=unit(S-np.array([0,-6.4,.6]));w=bell((q*18)%1-.5,.10);S=S+o*(.10*sin(pi*((q*18)%1))**.6*sin(pi*K)**.4)[...,None];yield from facing(S,'silk',.62-.22*w+.0*K,(0,-6.,.6),False,.06)
    yield 'gold',uv(tube(S[-1],.085,6),None,(.42,.95));yield from beads_(S[-1],45,.085,'pearl')
    for i in range(1,18,2):j=int(round(i/18*88));yield 'gold',uv(tube(S[:,j]+o[:,j]*.05,.040,4),None,(.45,.95))
# ------------------------------------------------------------------ 7 · dormeuse
C7=Hat((0,-7.95,.85),(0,-.93,.36),1.04)
def dormeuse():
    a=np.linspace(0,TAU,161)[None];low=C7.at(0,0,-3);k=np.linspace(0,1,19)[:,None];s=sin(34*a+1.5*k)+.4*sin(11*a);K=np.array([0,.08,.20,.34,.48,.62,.76,.88,1]);r=np.interp(k,K,[4.80,5.20,5.62,5.72,5.40,4.62,3.30,1.75,.03])*(1+.022*s);h=np.interp(k,K,[0,.30,1.0,1.85,2.70,3.45,4.02,4.32,4.40])+.05*s*(k<.95);yield from facing(C7.at(a,r,h),'lawn',.60+.17*s*(1-.5*k)-.12*bell(k,.06),low,True,.06)
    # Two falls of lace frame the face. They are longest at the temples and short over the brow.
    b=np.linspace(-pi,pi,433);R=lambda x:C7.at(b,x,.02);o=np.stack([C7.out(q) for q in b]);w=.95+.55*bell(abs(b)-1.45,.6)+.10*(abs(b)>2.4)
    for i,(z,d) in enumerate(((1.0,.0),(.72,.16))):dn=unit(o*(.62+.18*i)-C7.up*(.55+.25*sin(abs(b)/2)[:,None]));yield from gathered(R(4.72)+C7.up*(.06+d),unit(o+C7.up*.6),dn,w*z,28,'lace',.22,'lace',6,.6,40,.05,phase=i*1.5)
    z=np.linspace(0,1,7)[:,None];yield from facing(C7.at(a,4.86+.13*sin(pi*z)+.03*sin(8*a+4*z),.02+.72*z+.03*sin(5*a)),'ribbon',.55+.24*sin(TAU*2*z)+.06*cos(3*a),low,True,.03)
    # Insertion lace runs round the crown, threaded with a narrow ribbon.
    z=np.linspace(0,1,4)[:,None];H_=1.30+.55*z;rr=np.interp(H_,[1.0,1.85,2.70],[5.62,5.72,5.40])*1.024+.05;yield from facing(C7.at(a,rr,H_),'insert',.04+.92*z+0*a,low,True,.02,None,None,fold(a/TAU,18))
    c=C7.at(0,5.05,.40);O=unit(C7.out(0)+C7.up*.45);E,D,_=frame(O);yield from bigbow(c+O*.10,(E,D,O),1.75,.70,'ribbon',.42,(-.10,-.05),(.30,.34),8,None,.06);yield from flower(c+O*.62,O,.62,ROSE,'rose','gold',.3,4,3)
    for g in(-1,1):yield from spray(c+E*g*.45+O*.45,E*g+D*.25,O,3,.72,'rose',g+3)
    # Two lappets hang behind the ears.
    for g in(-1,1):q=np.array([C7.at(g*2.35,4.9,.05),[g*4.55,-5.4,4.6],[g*4.35,-3.0,5.1],[g*4.5,-.6,5.2]]);yield from ribbon(q,(1,0,.2*g),(.30,.55,.60,.62),'lace',None,.3,.12,5,22,.10);yield from (loop_ for loop_ in knotbow(C7.at(g*2.35,5.1,.18),((0,0,1.),(0,1,0),(g,0,0)),.62,.34,'ribbon',(),.22,.1,5))
# ------------------------------------------------------------------ 8 · slashed velvet beret
C8=Hat((.35,-8.90,.45),(.32,-1,.08),1.04)
def beret():
    n=14;low=C8.at(0,0,-2.5);prof=np.array([[4.60,.05],[5.20,.22],[6.15,.72],[6.55,1.25],[6.25,1.85],[5.0,2.28],[3.0,2.48],[.03,2.50]]);d=np.r_[0,np.hypot(*np.diff(prof,axis=0).T).cumsum()];d/=d[-1];sag=lambda a,k:-.42*sin(pi*np.clip(k/.8,0,1))*(.5+.5*sin(a+.35))
    def at(a,k,off=0.):R=np.interp(k,d,prof[:,0]);h=np.interp(k,d,prof[:,1]);dr,dh=np.gradient(prof[:,0],d),np.gradient(prof[:,1],d);x,y=np.interp(k,d,dh),-np.interp(k,d,dr);l=np.hypot(x,y)+1e-6;return C8.at(a,np.maximum(.02,R+off*x/l),h+off*y/l+sag(a,k))
    k=np.linspace(.0,1,27)[:,None]
    for i in range(n):
        u=np.linspace(0,1,9)[None];open_=.36*bell(k-.42,.20);a=TAU*(i+open_/2+(1-open_)*u)/n;puff=.16*sin(pi*u)**.7*np.minimum(1,(1-k)*5);yield from facing(at(a,k,puff),'velvet',.42+.22*sin(pi*u)+.06*cos(a-.6),low,False,.06,None,None,.03+.94*u)
        for e in(0,-1):yield 'gold',uv(tube(at(a[:,e],k[:,0],.03)[1:-3],.040,4),None,(.45,.95))
        # Silk swells out of every slash.
        K=np.linspace(.14,.70,15)[:,None];w=.36*bell(K-.42,.20)+.05;u=np.linspace(-.5,.5,7)[None];a=TAU*(i+w*1.05*u)/n;q=at(a,K,-.06+.34*cos(pi*u)**.7*sin(pi*(K-.14)/.56)**.6*(1+.10*sin(26*K+i)));yield from facing(q,'silk',.52+.30*cos(pi*u)+.12*sin(26*K+i),low,False,.03,None,None,.05+.9*(u+.5));b=TAU*i/n;yield 'pearl',orb(at(b,.42,.42),[.13]*3,8,6)
    yield 'gold',uv(orb(at(0,1.,.06),[.32,.20,.32],12,6),None,(.4,.95));yield 'stone',orb(at(0,1.,.24),[.18,.15,.18],9,5,True)
    a=np.linspace(0,TAU,97)[None];z=np.linspace(0,1,5)[:,None];yield from facing(C8.at(a,4.66+.05*sin(pi*z),-.30+.62*z),'band',.04+.92*z+0*a,low,True,.03,None,None,fold(a/TAU,14))
    for h in(-.30,.32):yield 'gold',uv(tube(C8.at(a[0],4.68,h),.055,5,closed=True),None,(.45,.95))
    # A brooch holds two ostrich plumes that fall over the lower side.
    b=-.95;c=C8.at(b,5.05,.35);o=unit(C8.out(b)+C8.up*.35);yield from jewel(c+o*.35,o,.42,'gold','stone',(1,1.2))
    for i in range(12):q=TAU*i/12;E,D,O=frame(o);yield 'pearl',orb(c+o*.35+E*.60*sin(q)+D*.70*cos(q),[.085]*3,7,5)
    for j in range(3):q=[C8.at(b-.05,5.2,.35),C8.at(b-.45-.05*j,6.7,1.8+.35*j),C8.at(b-1.05-.08*j,7.3-.2*j,2.0+.5*j),C8.at(b-1.65-.1*j,7.1-.3*j,.9+.55*j),C8.at(b-1.95-.1*j,7.2-.3*j,-.35+.6*j)];yield from plume(q,C8.up*.8+C8.out(b-1.)*(.5-.4*j),1.15-.12*j,'feather',30,.50)
# ------------------------------------------------------------------ 9 · grand headbow
def headbow():
    L=arc(5.05,-4.95,4.95,.15,-82,82,97,.35);yield padded(L,.62,.34,'satin',22,.55);t,o,s=around(L)
    for g in(-1,1):q=L+s*g*.60+o*.16;yield 'gold',uv(tube(q[3:-3],.040,5),None,(.45,.95))
    for j,p in enumerate(L[8:-8:8]):yield 'pearl',orb(p+o[8+8*j]*.54,[.105]*3,8,6)
    # Behind the crown stands a bow of three layers.
    c=np.array([0,-10.35,1.05]);O=unit(np.array([0,-.42,-1.]));E=np.array([1.,0,0]);D=np.cross(O,E);D=D*np.sign(D[1]);ax=(E,D,O)
    yield from bigbow(c-O*.35,ax,4.6,1.55,'satin',.75,(-.75,-.65),(.85,.75),3,'lining',.05,.45,(.20,.30,.30),None,.62);yield from bigbow(c+O*.10+[0,.10,0],ax,3.35,1.15,'sheer',.60,(-.35,-.42),(.62,.55),11,None,.06,.4,(.2,.3,.3),None,.60);yield from bigbow(c+O*.40+[0,.10,0],ax,2.35,.88,'satin',.55,(-.20,-.12),(.40,.35),5,'lining',.06,.35,(.34,.62,.40),None,.66)
    yield from jewel(c+O*1.12+[0,.08,0],O,.42,'gold','stone',(.85,1.2))
    for i in range(12):b=TAU*i/12;yield 'pearl',orb(c+O*1.08+[0,.08,0]+E*.52*sin(b)+D*.66*cos(b),[.080]*3,7,5)
    # Four tails fall behind the head.
    for x,y,w,m,g in((-1.7,-2.2,.62,'satin',0),(1.6,-1.6,.62,'satin',1),(-.65,-.4,.50,'sheer',2),(.75,-1.0,.50,'sheer',3)):q=np.array([c-O*.25,[x*.45,-9.7,3.9],[x*.8,-7.6,5.75+.1*g],[x,-4.8,6.05+.15*g],[x*1.12,y,6.1+.15*g]]);yield from ribbon(q,(1,0,0),(.35,.55,w,w*1.1,w*1.15),m,'lining' if m=='satin' else None,.6,.14,7,30,.12)
# ------------------------------------------------------------------ 10 · midsummer wreath
C10=Hat((0,-8.25,.35),(0,-1,-.16),1.03)
def wreath():
    a=np.linspace(0,TAU,121);R=4.92
    for j in range(3):yield 'stem',uv(tube(C10.at(a,R+.13*cos(9*a+TAU*j/3),.10+.13*sin(9*a+TAU*j/3)),.060,5,closed=True),None,(.3,.85))
    r=np.random.default_rng(12)
    for i in range(64):b=TAU*(i+r.uniform(-.3,.3))/64;g=1 if b<pi else -1;c=C10.at(b,R+r.uniform(-.05,.2),r.uniform(-.05,.35));d=C10.at(b-g*.5,R+r.uniform(.2,.8),r.uniform(-.35,.9))-C10.at(b,R,.1);yield leaf(c,d,C10.out(b)*.8+C10.up*.6,r.uniform(.90,1.40),'leaf' if i%3 else 'sage',r.uniform(.22,.34))
    # Large blooms stand a little to her left, smaller ones follow round to the back.
    for b,h,z,k,m,j in((.55,.42,1.22,ROSE,'rose',1),(-.02,.40,1.02,ROSE,'cream',2),(1.12,.40,1.05,PEONY,'cream',3),(-.55,.38,.86,ROSE,'rose',4),(1.65,.36,.84,ROSE,'rose',5),(-1.05,.34,.72,PEONY,'cream',6),(2.15,.34,.70,PEONY,'cream',7),(-1.6,.32,.66,ROSE,'rose',8),(-2.2,.32,.60,BUD,'cream',9),(2.7,.32,.62,ROSE,'rose',10),(-2.75,.32,.60,ROSE,'rose',11)):yield from flower(C10.at(b,R+.32,h),unit(C10.out(b)+C10.up*.42),z*1.18,k,m,'gold',j*.7,40+j,4)
    for i in range(20):b=TAU*(i+.35)/20;c=C10.at(b,R+.45,.35+.25*(i%2));o=C10.out(b);yield from ((m,p) for m,p in flower(c,unit(o+C10.up*.3),.30,DAISY[:1],'sky','gold',i,60+i,1))
    for i in range(16):
        b=TAU*(i+.8)/16;c=C10.at(b,R+.25,.30)
        for q in range(3):e=c+C10.out(b)*.38+C10.up*(.30+.12*q)+C10.x*(.16*(q-1));yield 'stem',uv(tube(np.array([c,e]),.018,3),None,(.4,.8));yield 'berry',orb(e,[.105]*3,7,5)
    c=C10.at(pi,R+.30,.10);yield from knotbow(c+[0,0,.15],((1.,0,0),(0,1,0),(0,0,1.)),1.45,.60,'ribbon',(),.34,.10,6)
    for x,y,w,m in((-1.35,-1.4,.26,'ribbon'),(-.45,.3,.24,'silk'),(.50,-.6,.26,'ribbon'),(1.35,.0,.24,'silk'),(0.05,-2.6,.22,'ribbon')):q=np.array([c+[0,0,.12],[x*.5,-6.6,6.0],[x*.9,-3.8,6.25+.1*abs(x)],[x*1.15,y,6.15]]);yield from ribbon(q,(1,0,0),(w*.7,w,w,w),m,None,.7,.35,5,30,.05)
# ================================================================== paint
def paint(kind,color='#ffffff',res=504,deep='#404040',lit='#ffffff',accent='#ffffff',petal='#ffffff'):
    name=kind[3:].replace('_vine','');y,x=np.mgrid[:res,:res]/res;rng,grain=grainy(res,910+sum(map(ord,name)));C,D,L,A,P=(rgb(q) for q in(color,deep,lit,accent,petal))
    def mix(img,col,m):return img+(col-img)*np.clip(m,0,1)[...,None]
    def out(img,al=255):return np.dstack((img,np.broadcast_to(np.asarray(al,float),x.shape))).clip(0,255).astype('uint8')
    if name=='crin':
        # Plaited horsehair: two slanting threads, a rail at either edge and a row of picots.
        q=np.maximum(abs(cos(pi*(9*x+9*y))),abs(cos(pi*(9*x-9*y))));e=np.maximum.reduce([ease((.045-y)/.02),ease((y-.955)/.02),bell(y-.5,.020),bell(y-.44,.010),bell(y-.56,.010)]);m=np.maximum(ease((q-.90)/.05),e);return out(ramp(np.clip(.35+.5*m+.05*grain+.08*sin(40*x),0,1),[deep,color,lit]),np.where(m>.35,255,0))
    if name=='galloon':
        # Woven gold braid with a wave between two cords.
        w=y-.5-.20*sin(TAU*x);w2=y-.5+.20*sin(TAU*x);t=.5+.5*cos(TAU*(44*x+44*y));img=ramp(np.clip(.30+.16*t+.05*grain,0,1),[deep,color,lit]);m=np.maximum.reduce([bell(w,.045),bell(w2,.045),bell(y-.08,.035),bell(y-.92,.035),ease((1-np.hypot(((x*2)%1-.5)/.16,(y-.5)/.10))/.3)]);return out(mix(img,L,.85*m*(.65+.35*t)))
    if name=='band':
        d=abs(((x*4)%1)-.5)*2;q=d+abs(y-.5)*2;img=ramp(np.clip(.38+.05*grain+.06*cos(TAU*60*y),0,1),[deep,color,lit]);img=mix(img,A,.95*np.maximum.reduce([bell(q-.78,.07),bell(y-.06,.03),bell(y-.94,.03)]));img=mix(img,P,.95*ease((.30-q)/.08));return out(mix(img,A,.95*ease((.24-(1-d)-abs(y-.5)*0-abs(abs(y-.5)-.36)*2)/.1)))
    raise ValueError('Unknown paint '+kind)
# ================================================================== what the library reads
def c(color,deep,lit_,shadow=None,kind='at_cloth'):return dict(kind=kind,color=color,deep=deep,lit=lit_,**(dict(shadow=shadow) if shadow else {}))
def lace(name,color,deep,lit_,accent='#ffffff',petal='#ffffff'):return dict(kind=name,color=color,deep=deep,lit=lit_,accent=accent,petal=petal)
def gem(color,deep,lit_='#ffffff'):return dict(kind='at_gem',color=color,deep=deep,lit=lit_)
def flo(a,b,l,leaf_='#6f8a5a'):return dict(kind='at_petal',color=a,deep=b,lit=l,accent=leaf_)
def fea(a,b,l):return dict(kind='at_feather_vine',color=a,deep=b,lit=l)
GOLD=c('#c9a55a','#7a5a26','#f3dfa6',kind='at_plate');SILVER=c('#bfc2c9','#666a73','#f6f8fb',kind='at_plate');PEARL=dict(kind='pearl',color='#f4eee4')
HATS=dict(
 cartwheel=("Poppy Field Cartwheel",cartwheel,dict(crin=lace('ml_crin_vine','#f0e4c9','#b79f74','#fffaf0'),satin=c('#e9dcc0','#a8946c','#fff9ea','#8a7750'),silk=c('#f2e8d2','#b7a47f','#fffbf0','#9a8763'),wire=c('#cdb88c','#8a7447','#f3e6c4'),poppy=flo('#c4372f','#5e0f10','#f28a72','#7f9a4e'),corn=flo('#5470b8','#26366f','#a9bdf0','#7f9a4e'),daisy=flo('#f7f1e2','#c9bd9e','#ffffff','#7f9a4e'),seed=c('#2c2a2a','#0f0e0e','#5c5753'),gold=c('#e3b545','#9a701c','#ffe59a'),wheat=c('#d8b56c','#8f6d30','#f8e3ad'))),
 calash=("Ribboned Silk Calash",calash,dict(silk=c('#6f8d80','#36503f','#b4cdbf','#25392d'),lining=c('#e6c9bd','#a88478','#fbeae2','#8a675c'),cane=c('#c8a46a','#7d5c2f','#f0d8a4'),ribbon=c('#dba99a','#965f52','#f8d8cc','#75463b'),gold=GOLD,pearl=PEARL)),
 tricorne=("Marigold Tricorne",tricorne,dict(velvet=c('#26324f','#0f1629','#5a6c97','#080c18'),galloon=lace('ml_galloon','#c69c4b','#6d4c1b','#f7dfa1'),down=fea('#f3ecdc','#b9ad93','#ffffff'),ribbon=c('#c98a2c','#7a4c10','#f2c46e','#56340a'),feather=fea('#f3ecdc','#b9ad93','#ffffff'),quill=c('#e6dcc6','#a7997a','#fffaf0'),gold=GOLD,pearl=PEARL,stone=gem('#d58a24','#6d3d08','#ffe9b8'))),
 comet=("Comet Cocktail Hat",comet,dict(velvet=c('#1f1c2b','#0a0912','#4f4a66','#050409'),silk=c('#2c2740','#131020','#625a80'),silver=SILVER,feather=fea('#2a2540','#0d0a18','#746a9c'),stone=gem('#cfdcf6','#7588b4'),pearl=PEARL,net=lace('cp_net_vine','#1b1826','#08070e','#565070'))),
 diadem=("Harvest Diadem",diadem,dict(gold=GOLD,crystal=gem('#eef4fb','#9fb0c4'),pearl=PEARL,stone=gem('#2f8a63','#0d3f2a','#c9ffe4'))),
 attifet=("Pearled Heart Attifet",attifet,dict(velvet=c('#5a1730','#270813','#97415d','#180409'),silk=c('#c9a27e','#7f5c3d','#f1d8b8','#61432a'),lace=lace('cp_edging_vine','#f5ecda','#c3b494','#ffffff'),gold=GOLD,pearl=PEARL,stone=gem('#a0203c','#440a16','#ffc6d0'))),
 dormeuse=("Lace Dormeuse Cap",dormeuse,dict(lawn=c('#f3ede0','#bfb39b','#ffffff','#a3967c'),lace=lace('cp_flounce_vine','#f8f2e6','#c9bca2','#ffffff'),insert=lace('cp_beading_vine','#f8f2e6','#c9bca2','#ffffff','#9db4cf','#9db4cf'),ribbon=c('#9db4cf','#5a7292','#dbe8f6','#435872'),rose=flo('#e6a8ad','#a45d68','#ffe0de','#8aa37a'),gold=GOLD)),
 beret=("Slashed Velvet Beret",beret,dict(velvet=c('#3d2a5c','#1a1029','#7660a0','#10091b'),silk=c('#e3c46f','#96752c','#fbeab4','#745819'),band=lace('ml_band','#3d2a5c','#1a1029','#7660a0','#d8b45e','#b8344a'),feather=fea('#f1e6cf','#b5a27c','#ffffff'),quill=c('#e3d5b8','#a38f69','#fff7e6'),gold=GOLD,pearl=PEARL,stone=gem('#b8344a','#54101c','#ffd0d6'))),
 headbow=("Grand Salon Headbow",headbow,dict(satin=c('#c2546e','#6f2036','#f3a8b6','#511425'),lining=c('#e9b5bd','#a86a77','#ffe3e6','#864d5a'),sheer=c('#f3cdd2','#b77f8a','#fff1f2','#94606b'),gold=GOLD,pearl=PEARL,stone=gem('#e8c7d0','#96606f'))),
 wreath=("Midsummer Rose Wreath",wreath,dict(stem=c('#6a5a37','#33290f','#a8955f'),leaf=flo('#7a9a63','#40592f','#c3d9a6','#5f8a4c'),sage=flo('#a9b79a','#66765a','#dfe8d2','#8fa586'),rose=flo('#d98b93','#8d4453','#fcd3d1','#5f8a4c'),cream=flo('#f4e6cf','#c2a884','#fffaf0','#5f8a4c'),sky=flo('#8fa9d6','#4c659a','#d5e3fb','#5f8a4c'),berry=c('#a32c3a','#4c0c16','#e87f84'),gold=c('#dcb04e','#8f6a1e','#ffe6a0'),ribbon=c('#a9b79a','#66765a','#e3ecd6','#4c5b42'),silk=c('#e6b3b2','#a06a6d','#ffe2de','#7d4e52'))))
LOOK=dict(velvet='velvet',silk='silk',lining='silk',satin='satin',ribbon='satin',sheer='silk',lace='linen',insert='linen',lawn='linen',crin='linen',net='linen',galloon='metal',gold='metal',silver='metal',wire='metal',feather='fur',down='fur',cane='lacquer',berry='lacquer',band='velvet')
parts={k:v[1] for k,v in HATS.items()}
def recipes():return {k:dict(type='2-1',name=n,pieces=[dict(id=k,kind='milliner',part=k,bone='head')],materials=m,surfaces={q:LOOK[q] for q in m if q in LOOK}) for k,(n,f,m) in HATS.items()}
