"""Two umbrellas of their own. Like the parasol they have the panels stick, open, closed and tie, with the grip as origin and the tip up.
open and closed are the same meshes in two places, point for point: the mod folds one into the other. So each design describes one place on its cloth, cloth(phi, s, shut, off), and everything else hangs on it."""
import numpy as np
from numpy import sin,cos,pi
from .modern import TAU,unit,tube,uv,orb,normals,drop,piece,cord_
from .atelier import ease,bell,ramp,grainy
from .parasol import turned,both,bow
from .fans import brush,bent
from .couturiere import Thread
from .materials import rgb
from .tailor import recolor
class Umbrella:
    """What both have in common: the cloth, a rim, ribs, stretchers and the runner."""
    N=8;R=9.;DEPTH=4.;HUB=-17.;LONG=9.7;FAT=.62;RUN=(-11.2,-7.4);STEPS=8;RINGS=14
    def swag(s,u):return sin(pi*(u%1))**.8
    def shape(self,phi,e,m):raise NotImplementedError
    def cloth(self,phi,s,shut,off=0):
        phi,s,off=np.broadcast_arrays(*(np.asarray(q,float) for q in(phi,s,off)));m=self.swag(phi*self.N/TAU)
        if shut:
            full=ease(s/.30)*(1-self.PINCH*bell(s-.66,.10))*(1+.30*ease((s-.76)/.24));r=.28+.09*s+m*(self.FAT*full+.05*off);a=phi+m*(1.05-.25*s)*8/self.N;return np.stack([(r+off*.6)*sin(a),self.HUB+.12+self.LONG*s+self.DIP*m*s,-(r+off*.6)*cos(a)],-1)
        def at(e):r,y=self.shape(phi,e,m);return np.stack([r*sin(phi),y+0*phi,-r*cos(phi)],-1)
        p=at(s);d=at(s+.01)-at(s-.01);t=np.stack([cos(phi),0*phi,sin(phi)],-1);n=unit(np.cross(d,t));n=n*np.where(n[...,1:2]>0,-1,1);return p+n*off[...,None]
    PINCH=.50;DIP=.30
    def side(self,p,shut):
        """Normals that point away from the shaft, or up when it is open."""
        n=normals(p,True);w=p*[1,0,1]+(0 if shut else np.array([0,-6.,0]));return n*np.sign((n*w).sum(-1,keepdims=True)+1e-9)
    def surface(self,shut,mat,inner,light,art=False):
        c=self.N*self.STEPS+1;phi=np.linspace(0,TAU,c)[None];s=np.linspace(.03,1,self.RINGS)[:,None];p=self.cloth(phi,s,shut);n=self.side(p,shut);m=self.swag(phi*self.N/TAU)
        u=.5+(.02+.47*s)*sin(phi) if art else phi/TAU*.96+.02;v=.5-(.02+.47*s)*cos(phi) if art else np.clip(light(phi,s,m),.03,.97);yield mat,piece(p,n,u,v);yield inner,piece(p-n*.05,-n,phi/TAU*.96+.02,np.clip(.34+.18*m-.10*s,.03,.97))
    def rim(self,shut,mat,r=.05,s=1.,off=.02,k=5):
        phi=np.linspace(0,TAU,self.N*self.STEPS+1);return mat,uv(tube(self.cloth(phi,s,shut,off),r,k,closed=True),None,(.4,.95))
    def ribs(self,shut,mat,tip,over=1.03,r=.05,reach=.52):
        run=self.RUN[1 if shut else 0]
        for i in range(self.N):
            a=TAU*i/self.N;q=self.cloth(a,np.minimum(np.linspace(.03,over,11),1),shut,-.09);q[-1]+=unit(q[-1]-q[-3])*.26;yield mat,uv(tube(q,r,4),None,(.40,.92));j=self.cloth(a,reach,shut,-.15);b=np.array([sin(a)*.27,run,-cos(a)*.27]);yield mat,uv(tube(np.linspace(b,j,3),r*.8,4),None,(.36,.88));yield from tip(q[-1],a,shut)
        y=np.array([-.42,-.36,-.10,0,.10,.55,.62]);yield turned(run+y,np.array([.20,.30,.30,.24,.30,.27,.20]),mat)
# ------------------------------------------------------------------ a pagoda of dark silk
class Pagoda(Umbrella):
    """Eight ribs that sweep up to a high point and out to the rim again, with a crook to hold and a drop at every rib."""
    N=8;R=8.7;DEPTH=3.9;HUB=-17.3;LONG=9.4;STEPS=10;FAT=.66
    def shape(self,phi,e,m):
        r=self.R*e*(1-.105*m*ease((e-.25)/.75));h=self.DEPTH*(.62*np.clip(e,0,2)**.62+.38*e**2.2-.10*bell(e-1.,.16));return r,self.HUB+h+.34*m*sin(pi*np.clip(e,0,1))
PAGODA=Pagoda()
def pagoda(shut):
    P=PAGODA;yield from P.surface(shut,'silk','inner',lambda phi,s,m:(.44+.36*m if not shut else .34+.50*m)+.10*bell(s-.55,.30)-.05*s)
    # A broad band with a cord on either side. Its lower edge is the edge of the cloth.
    c=P.N*P.STEPS+1;phi=np.linspace(0,TAU,c)[None];s=np.linspace(.80,.985,4)[:,None];q=P.cloth(phi,s,shut,.030);n=P.side(q,shut);w=abs((np.linspace(0,P.N*2,c)%2)-1)*.97+.015;yield 'band',piece(q,n,w[None],np.linspace(.03,.97,4)[:,None]);yield P.rim(shut,'cord',.050,.80,.04);yield P.rim(shut,'cord',.065,1.,.02)
    # A cord runs down every rib from the crown.
    for i in range(P.N):a=TAU*i/P.N;yield 'cord',uv(tube(P.cloth(a,np.linspace(.05,.99,12),shut,.045),.042,4),None,(.45,.95))
    # A garland of beads swings from rib to rib below the edge.
    for i in range(P.N):
        for j in range(1,10):
            u=j/10;f=TAU*(i+u)/P.N;b=P.cloth(f,1.,shut);d=np.array([0,.10+.62*sin(pi*u),0]);yield 'bead',orb(b+d,[.085]*3,6,4,True)
    def tip(p,a,shut):
        yield 'metal',uv(orb(p,[.13,.13,.13],7,5),None,(.4,.98));yield 'metal',uv(tube(np.array([p+[0,.08,0],p+[0,.40,0]]),.026,4),None,(.4,.9));yield drop(p+[0,.72,0],.19,'stone')
    yield from P.ribs(shut,'metal',tip)
def crook():
    P=PAGODA;y=np.linspace(-1.6,P.HUB-.08,9);yield turned(y,0*y+.155,'wood',10)
    # The handle bends round like the head of a swan.
    t=np.linspace(0,1,27);b=pi*1.12*np.clip((t-.52)/.48,0,1);q=np.stack([0*t,np.where(t<.52,-1.75+3.35*t/.52,1.60+1.0*sin(b)),np.where(t<.52,0,-1.0*(1-cos(b)))],-1);r=np.interp(t,[0,.1,.5,.8,.95,1],[.23,.27,.29,.27,.22,.10]);yield 'wood',uv(tube(q,r,10),None,(.35,.95))
    for h,w in((-1.72,.33),(-1.45,.31)):yield turned([h-.08,h-.05,h+.05,h+.08],[w-.08,w,w,w-.08],'metal',14)
    yield 'metal',uv(orb(q[-1],[.20,.20,.20],10,7),None,(.4,.98));yield 'stone',orb(q[-1]+[0,.12,.10],[.12,.12,.12],8,5,True)
    H=P.HUB;y=[H+.40,H+.34,H+.02,H-.12,H-.34,H-.60,H-1.15,H-1.40,H-1.66,H-1.80,H-1.94,H-2.40,H-2.42];r=[.18,.36,.44,.34,.18,.15,.13,.26,.30,.18,.10,.05,.005];yield turned(y,r,'metal',14);yield 'stone',orb([0,H-.86,0],[.19,.20,.19],10,6,True)
    # A tassel on a cord.
    k=np.linspace(0,1,9);yield 'cord',uv(tube(np.stack([.30+.22*k,-1.58+1.5*k-.5*sin(pi*k)*.3,-.05+0*k],-1),.035,4),None,(.4,.9));e=np.array([.52,-.02,-.05]);yield 'metal',uv(orb(e,[.13,.15,.13],8,6),None,(.4,.95))
    for i in range(9):b=TAU*i/9;yield cord_(np.array([e+[.05*cos(b),.08,.05*sin(b)],e+[.13*cos(b),.60,.13*sin(b)],e+[.16*cos(b+.2),1.15,.16*sin(b+.2)]]),'cord',.040,4,(.4,.95))
def loop(U,at,mat,pin,r):
    """The band that holds the folded cloth."""
    y=U.HUB+.12+U.LONG*at;a=np.linspace(0,TAU,25)[None];k=np.linspace(-1,1,3)[:,None];w=r+.02*(1-k*k);p=np.stack([w*sin(a),y+.17*k+0*a,-w*cos(a)],-1);n=unit(p*[1,0,1]);yield mat,piece(p,n,a/TAU*.96+.02,np.clip(.66-.12*k*k+0*a,0,1));yield mat,piece(p-n*.03,-n,a/TAU*.96+.02,.4+0*k*a);yield from pin(np.array([0,y,-w.max()]))
def pagodatie():
    def pin(p):yield 'metal',uv(orb(p,[.24,.24,.08],12,6),None,(.4,.98));yield 'stone',orb(p+[0,0,-.07],[.14,.14,.09],10,6,True)
    yield from loop(PAGODA,.66,'band_silk',pin,.86)
# ------------------------------------------------------------------ painted oiled paper
class Paper(Umbrella):
    """Twelve straight ribs under paper that is stretched flat between them."""
    N=12;R=9.6;DEPTH=3.1;HUB=-16.9;LONG=10.1;STEPS=4;RINGS=9;FAT=.40;PINCH=.18;DIP=.06
    def swag(s,u):return 1-abs(2*(u%1)-1)
    def shape(self,phi,e,m):k=cos(pi/self.N)/cos(((phi*self.N/TAU)%1-.5)*TAU/self.N);return self.R*e*(.35+.65*k),self.HUB+self.DEPTH*(.93*e+.07*e*e)+.05*m*e
PAPER=Paper()
def paper(shut):
    P=PAPER;yield from P.surface(shut,'painting','paper',None,True);yield P.rim(shut,'binding',.060,1.,.01);yield P.rim(shut,'thread',.030,.30,.02)
    # Between two ribs lies a second, thinner one, glued under the paper.
    for i in range(P.N):a=TAU*(i+.5)/P.N;yield 'bamboo',uv(tube(P.cloth(a,np.linspace(.08,.99,6),shut,-.20 if shut else -.07),.034,4),None,(.35,.85))
    for i in range(P.N):a=TAU*i/P.N;yield 'lacquer',uv(tube(P.cloth(a,np.linspace(.03,.16,4),shut,.05),.050,4),None,(.4,.95))
    # Two rings of coloured thread lace the stretchers together.
    run=P.RUN[1 if shut else 0]
    for k in(.35,.62):
        q=[]
        for i in range(P.N*2+1):a=TAU*i/(P.N*2);j=P.cloth(TAU*round(i/2)/P.N if i%2==0 else a,.52,shut,-.15);b=np.array([sin(a)*.27,run,-cos(a)*.27]);q.append(b+(j-b)*k+[0,(.10 if i%2 else 0)*(0 if shut else 1),0])
        yield 'thread',uv(tube(np.array(q[:-1]+[q[0]]),.030,4,closed=True),None,(.4,.95))
    def tip(p,a,shut):yield 'lacquer',uv(orb(p,[.09,.09,.09],6,4),None,(.4,.98))
    yield from P.ribs(shut,'bamboo',tip,1.02,.058)
def bamboo():
    P=PAPER;y=np.linspace(-1.9,P.HUB-.05,9);yield turned(y,0*y+.18,'bamboo',10)
    # The nodes of the cane.
    for h in(-14.2,-9.6,-5.4):yield turned([h-.12,h-.05,h+.02,h+.10],[.18,.225,.225,.18],'bamboo',10)
    # A grip wound with cane, between two lacquered rings.
    y=np.linspace(-1.95,2.55,55);yield turned(y,.285+.022*cos(y*TAU*5.6)+.03*sin(pi*(y+1.95)/4.5),'cane',12)
    for h in(-2.0,2.60):yield turned([h-.13,h-.08,h+.08,h+.13],[.20,.355,.355,.20],'lacquer',14)
    yield turned([2.68,2.76,2.88,2.96,2.98],[.24,.25,.20,.10,.01],'lacquer',12)
    H=P.HUB;y=[H+.52,H+.46,H+.18,H-.10,H-.42,H-.70,H-.86,H-.98,H-1.04,H-1.22,H-1.30,H-1.32];r=[.20,.62,.78,.66,.42,.30,.32,.32,.22,.20,.12,.01];yield turned(y,r,'lacquer',16)
    # Paper cords are tied under the cap, and a flat loop hangs from the grip.
    yield turned([H-.62,H-.58,H-.50,H-.46],[.33,.385,.40,.36],'thread',12);t=np.linspace(0,1,19);yield 'thread',uv(tube(np.stack([.30*sin(TAU*t),3.42-.50*cos(TAU*t),0*t],-1),.045,5,closed=True),None,(.4,.95))
def papertie():
    def pin(p):yield from recolor(bow(p+[0,0,-.02],(1,0,0),(0,1,0),(0,0,-1),.70),dict(ribbon='thread'))
    yield from loop(PAPER,.70,'thread',pin,.72)
def paint(kind,color,res,deep,lit,accent,petal):
    """The paper from above: the crown is the middle of the picture."""
    name=kind[3:].replace('_vine','');y,x=np.mgrid[:res,:res]/res;rng,grain=grainy(res,530);X,Y=(x-.5)/.49,(y-.5)/.49;d=np.hypot(X,Y);c,A,P,L=(rgb(q) for q in(color,accent,petal,lit))
    def mix(img,col,m):return img+(col-img)*np.clip(m,0,1)[...,None]
    if name=='umbrella_band':
        t=Thread(res,6.,2.6,12);t.flower(5.6,1.3,.62,.2,6);t.scroll(4.9,1.2,3.0,2.6,.75,.085,6);t.scroll(4.7,1.7,2.7,2.2,-.9,.070,4);t.flower(2.2,1.35,.42,.6);t.scroll(1.9,1.3,3.3,1.7,.8,.070,4);t.flower(.2,1.3,.50,.1,6)
        m=np.clip(np.maximum.reduce([t.silver,.95*t.rose,bell(y-.07,.022),bell(y-.93,.022)]),0,1);img=ramp(np.clip(.45+.10*grain+.05*cos(TAU*70*(x+y)),0,1),[deep,color,color]);img=img*(1-.35*np.clip(np.roll(m,(3,2),(0,1))-m,0,1))[...,None];return np.dstack((mix(img,ramp(np.clip(.55+.5*(np.roll(m,(2,2),(0,1))-np.roll(m,(-2,-2),(0,1)))*-1+.06*grain,0,1),[accent,petal,lit]),m),np.full_like(x,255))).clip(0,255).astype('uint8')
    a=np.arctan2(X,-Y);seg=(a/TAU*12)%1;fibre=.03*grain+.025*sin(60*X+8*sin(9*Y))*sin(50*Y+7*sin(8*X));img=ramp(np.clip(.58+.18*(1-abs(2*seg-1))-.16*d+fibre*2,0,1),[deep,color,lit])
    # A broad ring of colour with a pale rim, and a dark crown.
    img=mix(img,A*(.92+.22*(1-abs(2*seg-1))+fibre)[...,None],ease((d-.855)/.008)*ease((.965-d)/.008));img=mix(img,A*(.80+.2*(1-abs(2*seg-1)))[...,None],ease((.20-d)/.008))
    for r,w in((.835,.0045),(.225,.0045),(.245,.0025)):img=mix(img,A,bell(d-r,w))
    # Wisteria hangs from two boughs. The clusters point to the rim.
    r=np.random.default_rng(8)
    def flower(u,v,s,tone):
        nonlocal img;q=np.hypot(X-u,(Y-v))/s;img=mix(img,(P*(1-tone)+L*tone),ease((1-q)/.35)*.92)
    for start,way in((-.9,1),(2.3,1)):
        t=np.linspace(0,1,20);b=start+2.35*t;h=.36+.10*sin(5*t+start)+.10*t;q=np.stack([h*sin(b),-h*cos(b)],-1);img=mix(img,rgb('#5a4634'),brush(X,Y,q,np.linspace(.020,.006,20)))
        for i in range(2,20,2):
            o=q[i]/np.hypot(*q[i]);side=np.array([-o[1],o[0]]);n=r.integers(9,15);l=(.80-h[i])*r.uniform(.70,.98)
            for z in range(3):g=q[i]+o*r.uniform(-.05,.05)+side*r.uniform(-.09,.09);img=mix(img,rgb('#7f9a66')*r.uniform(.85,1.15),brush(X,Y,np.array([g-side*.05+o*.01,g,g+side*.05+o*.02]),[.004,.014,.003]))
            img=mix(img,rgb('#7a8a58'),brush(X,Y,np.array([q[i],q[i]+o*l]),[.005,.002]))
            for j in range(n):
                k=j/n;w=.050*(1-k)**.7+.004
                for z in(-1,0,1):flower(*(q[i]+o*l*(.08+.92*k)+side*w*(z+r.uniform(-.3,.3))),.021*(1-.45*k),np.clip(.75-.75*k+r.uniform(-.15,.15),0,1))
    return np.dstack((img,np.full_like(x,255))).clip(0,255).astype('uint8')
# ------------------------------------------------------------------
def c(color,deep,lit_,shadow=None,kind='at_cloth'):return dict(kind=kind,color=color,deep=deep,lit=lit_,**(dict(shadow=shadow) if shadow else {}))
parts=dict(pagoda_stick=crook,pagoda_open=lambda:pagoda(0),pagoda_closed=lambda:pagoda(1),pagoda_tie=pagodatie,paper_stick=bamboo,paper_open=lambda:paper(0),paper_closed=lambda:paper(1),paper_tie=papertie)
def recipes():
    def of(k):return [dict(id=p,kind='umbrellas',part=k+'_'+p,bone='umbrella') for p in('stick','open','closed','tie')]
    return dict(
     pagoda=dict(type='8-4',name="Midnight Pagoda Umbrella",pieces=of('pagoda'),materials=dict(silk=c('#2c3350','#12162a','#6a7499','#0a0d1b'),inner=c('#5c4a66','#33273b','#94809f','#221927'),band=dict(kind='um_umbrella_band',color='#20253d',deep='#0f1222',lit='#fbeec4',accent='#8a6a30',petal='#d2ad62'),band_silk=c('#3a4266','#1a1f36','#7c86ad','#10142a'),cord=c('#c5a25c','#7f6330','#efdba6','#604a22'),metal=c('#c2a05a','#725525','#f0dba2',kind='at_plate'),wood=c('#33201c','#170d0b','#775248','#0e0706'),bead=dict(kind='at_gem',color='#28304f',deep='#0b0e1d',lit='#c3cdf2'),stone=dict(kind='at_gem',color='#7187c9',deep='#26346b',lit='#e9efff')),surfaces=dict(silk='silk',inner='silk',band='satin',band_silk='satin',cord='satin',wood='lacquer',metal='metal')),
     paper=dict(type='8-4',name="Wisteria Oiled-Paper Umbrella",pieces=of('paper'),materials=dict(painting=dict(kind='um_paper',color='#eedfbd',deep='#c4ab7c',lit='#fcf3dc',accent='#6b4a78',petal='#8268a8'),paper=c('#e8d5ab','#b2976a','#f8ecd0','#94794f'),binding=c('#5c3f68','#32203a','#8f6f9c','#241629'),bamboo=c('#c9a468','#83622f','#ecd39f','#664a22'),lacquer=c('#4b2c56','#25132c','#8d6a9a','#190c1e'),thread=c('#8a6ca6','#503a66','#c3abdb','#3b294d'),cane=c('#d8bc86','#94753f','#f4e2ba','#745a2e')),surfaces=dict(painting='linen',paper='linen',binding='lacquer',bamboo='lacquer',lacquer='lacquer',thread='satin',cane='linen')))
