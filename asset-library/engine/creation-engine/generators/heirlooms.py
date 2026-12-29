"""The three umbrellas of before 3.0, worked out as finely as the fans. Outline, folds, grip and names of the old cloths stay, so a dye that was chosen once still meets the same cloth.
What is new has a cloth of its own at the end of the list: lining, embroidery, seams, shaft, fittings and stones."""
import numpy as np
from numpy import sin,cos,pi
from .modern import TAU,unit,tube,uv,orb,normals,piece,cord_
from .atelier import ease,bell,ramp,grainy
from .parasol import turned,bow
from . import parasol as P0,umbrellas as U0
from .umbrellas import Umbrella,loop
from .canopies import Canopy,beads,droplet,collar,tassel,rosette,foliage,star,Y
from .couturiere import Thread
from .materials import rgb
def shift(parts,table,first=None):
    """The old work with some of its cloths under a new name. first: a name for the very first piece, the shaft."""
    for i,(m,p) in enumerate(parts):yield (first if first and i==0 else table.get(m,m)),p
# ------------------------------------------------------------------ ivory lace
class Ivory(Canopy):
    def __init__(self):super().__init__(P0.N,P0.R,P0.DEPTH,'dome',-.075,.42,P0.HUB,P0.LONG,STEPS=8,RINGS=15,RUN=(-11.4,-7.6))
    def cloth(self,phi,s,shut,off=0.):return P0.cloth(phi,s,shut,off)
IVORY=Ivory()
def ivory(shut):
    U=IVORY;yield from U.surface(shut,'canopy','lining',lambda phi,s,m:((.52+.30*m) if not shut else (.40+.46*m))-.06*s);yield from U.layer(shut,'sprigs',.14,.555,.030,8);yield from U.layer(shut,'lace',.86,.985,.035,3,9,(.08,.92))
    for at,wide,lift in((1.0,.80,.10),(.80,.62,.22),(.58,.50,.20)):yield from U.frill(shut,'frill',at,wide,lift,5,'piping')
    # Beading threaded with ribbon hides the seam of every upper frill.
    for at in(.80,.58):yield from U.layer(shut,'beading',at-.030,at+.010,.075,3,20,(.06,.94))
    for i in range(U.N):
        a=TAU*i/U.N;yield 'piping',uv(tube(U.cloth(a,np.linspace(.05,.985,13),shut,.040),.034,4),None,(.45,.95));yield from rosette(U,a,.795,shut,.34,'flower','pearl',.5*i,((6,1.,.25),(5,.66,.8)),.12)
        for t in(.45,pi-.45):yield from foliage(U,a,.800,shut,.40,'flower',t,.09)
        for k in range(1,6):q,e,d,o=U.seat(a+TAU*k/6/U.N,.985,shut,.10);yield 'pearl',orb(q,[.055]*3,5,4)
    for i in range(20):q,e,d,o=U.seat(TAU*(i+.5)/20,.055,shut,.06);yield 'pearl',orb(q,[.060]*3,6,4)
    yield from U.bones(shut,'metal',lambda p,d,a:iter([('gilt',uv(orb(p,[.10]*3,7,5),None,(.45,.98))),('gilt',uv(tube(np.array([p+[0,.06,0],p+[0,.20,0]]),.020,4),None,(.4,.9))),droplet(p+[0,.40,0],.15,'pearl')]),'gilt')
def ivorystick():
    H=P0.HUB;yield from shift(P0.stick(),dict(metal='gilt',wood='handle'),'shaft')
    # Pearls lie in a turned hollow and in a spiral round the grip. A wreath of leaves is cast on the tip.
    for i in range(12):a=TAU*i/12;yield 'pearl',orb([.31*sin(a),-1.42,-.31*cos(a)],[.050]*3,6,4)
    t=np.linspace(0,1,49);a=TAU*2.0*t;y=-.95+2.15*t;r=np.interp(y,[-1.20,-.60,.10,.80,1.35],[.27,.33,.37,.34,.27])+.004;yield 'gilt',uv(tube(np.stack([r*sin(a),y,-r*cos(a)],-1),.020,4),None,(.45,.95))
    for i in range(10):k=int(2+i*4.8);b=a[k]+pi;yield 'pearl',orb([r[k]*sin(b),y[k],-r[k]*cos(b)],[.045]*3,6,4)
    for i in range(8):
        b=TAU*i/8;f=np.array([sin(b),0,-cos(b)]);g=np.array([cos(b),0,sin(b)]);k=np.linspace(0,1,6)[:,None];x=np.linspace(-1,1,3)[None];q=np.array([0,H-.12,0])+f*(.42+.16*sin(pi*k)-.20*k)[...,None]-Y*(.62*k)[...,None]+g*(.13*sin(pi*(.1+.85*k))*x)[...,None];n=normals(q,False);n=n*np.sign((n*f).sum(-1,keepdims=True));yield 'gilt',piece(q,n,.5+.4*x,.45+.45*k)
    yield 'pearl',orb([0,H-1.70,0],[.13,.15,.13],8,6);yield 'pearl',orb([0,3.10,0],[.13,.12,.13],8,6);yield collar(2.90,.24,'gilt',.06)
def ivorytie():
    yield from P0.tie();y=P0.HUB+.10+P0.LONG*.66;yield from beads([np.array([.90*sin(a),y+.20*s,-.90*cos(a)]) for a in np.linspace(0,TAU,25)[:-1] for s in(-1,1)],.034,'pearl',5,3);yield 'gilt',uv(orb([0,y,-1.02],[.15,.17,.09],10,6),None,(.4,.98));yield 'pearl',orb([0,y,-1.10],[.09,.10,.06],8,5)
# ------------------------------------------------------------------ the pagoda
class Pagoda(Canopy):
    def __init__(self):p=U0.PAGODA;super().__init__(p.N,p.R,p.DEPTH,'sweep',-.105,.34,p.HUB,p.LONG,p.FAT,p.STEPS,15,p.PINCH,p.DIP,p.RUN)
    def shape(self,phi,e,m):return U0.PAGODA.shape(phi,e,m)
PAG=Pagoda()
def pagoda(shut):
    U=PAG
    for m,p in U0.pagoda(shut):
        if m in('metal','stone'):continue
        yield m,p
    yield from U.layer(shut,'clouds',.20,.775,.032,10)
    # Fretwork of gilt thread hangs below the edge, cut away between the ribs.
    yield from U.past(shut,.52,'fret',32,.03,.06,3);yield U.rim(shut,'seam',.036,.865,.05);yield U.rim(shut,'seam',.036,.925,.05)
    for i in range(U.N):
        a=TAU*i/U.N
        for s in(.30,.46,.62):p,e,d,o=U.seat(a,s,shut,.085);yield from star(p,o,e,.13,.05,'metal',4)
        # A cast ruyi head covers the end of every rib.
        p,e,d,o=U.seat(a,.955,shut,.07)
        for s in(-1,1):
            t=np.linspace(0,1,13);b=1.45*pi*t;q=p+e*(s*(.05+.26*sin(b)*(1-.25*t)))[:,None]+d*(.22-.34*t-.10*cos(b))[:,None]+o*.03;yield cord_(q,'metal',.034,5,(.45,.97))
        yield 'enamel',orb(p+o*.05,[.11]*3,8,6)
    def tip(p,d,a):
        yield 'metal',uv(orb(p,[.13]*3,7,5),None,(.4,.98));yield 'metal',uv(tube(np.array([p+[0,.08,0],p+[0,.40,0]]),.026,4),None,(.4,.9));yield droplet(p+[0,.70,0],.19,'stone');q=p+[0,.98,0];yield 'metal',uv(orb(q,[.075,.06,.075],7,4),None,(.45,.95))
        for i in range(7):b=TAU*i/7;yield cord_(np.array([q+[.03*cos(b),.02,.03*sin(b)],q+[.07*cos(b),.30,.07*sin(b)],q+[.085*cos(b),.62,.085*sin(b)]]),'tassel',.030,3,(.4,.95))
    yield from U.bones(shut,'rib',tip,'metal')
def pagodastick():
    H=PAG.HUB;parts=list(U0.crook());yield 'shaft',parts[0][1]
    for m,p in parts[1:]:yield ('tassel' if m=='cord' else m),p
    # Enamel rings, a wound cord on the grip and a small lantern in the finial.
    for h in(-1.58,1.35):yield collar(h,.325,'enamel',.045)
    t=np.linspace(0,1,81);a=TAU*8*t;y=-1.20+2.35*t;yield 'cord',uv(tube(np.stack([.292*sin(a),y,-.292*cos(a)],-1),.028,4),None,(.45,.95))
    for i in range(8):
        a=TAU*i/8;q=np.array([[.22*sin(a),H-.62,-.22*cos(a)],[.32*sin(a),H-.86,-.32*cos(a)],[.22*sin(a),H-1.12,-.22*cos(a)]]);yield 'metal',uv(tube(q,.022,4),None,(.45,.97));yield 'enamel',orb([.40*sin(a),H+.20,-.40*cos(a)],[.060]*3,6,4)
def pagodatie():
    yield from U0.pagodatie();y=PAG.HUB+.12+PAG.LONG*.66
    for s in(-1,1):a=np.linspace(0,TAU,29);yield 'cord',uv(tube(np.stack([.895*sin(a),y+.18*s+0*a,-.895*cos(a)],-1),.030,4,closed=True),None,(.45,.95))
    yield from beads([np.array([.30*sin(a),y+.30*cos(a),-.92]) for a in np.linspace(0,TAU,11)[:-1]],.040,'metal',5,3);yield from tassel(np.array([0,y+.52,-.98]),'tassel','metal',.85,8,.032)
# ------------------------------------------------------------------ oiled paper
class Oiled(Canopy):
    def __init__(self):p=U0.PAPER;super().__init__(p.N,p.R,p.DEPTH,'cone',0.,.05,p.HUB,p.LONG,p.FAT,p.STEPS,p.RINGS,p.PINCH,p.DIP,p.RUN)
    def swag(self,s=None,u=None):return 0
    def cloth(self,phi,s,shut,off=0.):return U0.PAPER.cloth(phi,s,shut,off)
OIL=Oiled();OIL.swag=lambda u:1-abs(2*(u%1)-1)
def paper(shut):
    U=OIL;P=U0.PAPER;run=P.RUN[1 if shut else 0]
    for m,p in U0.paper(shut):yield m,p
    yield from U.layer(shut,'gilding',.09,.36,.022,5);yield from U.layer(shut,'gilding',.885,.985,.022,3,24)
    yield P.rim(shut,'gold',.030,.88,.02);yield P.rim(shut,'gold',.026,.975,.022)
    # A web of coloured thread inside: two more rings and zigzags between them, a bead at every turn.
    def ring(k,j):
        i=j/2;a=TAU*i/P.N;t=P.cloth(TAU*round(i)/P.N if j%2==0 else a,.52,shut,-.15);b=np.array([sin(a)*.27,run,-cos(a)*.27]);return b+(t-b)*k+[0,(.06 if j%2 else 0)*(0 if shut else 1),0]
    for k in(.48,.76):yield 'silkthread',uv(tube(np.array([ring(k,j) for j in range(P.N*2)]+[ring(k,0)]),.024,4,closed=True),None,(.4,.95))
    yield 'silkthread',uv(tube(np.array([ring(.62 if j%2 else .48,j) for j in range(P.N*2)]+[ring(.48,0)]),.020,3,closed=True),None,(.4,.95));yield 'thread',uv(tube(np.array([ring(.76 if j%2==0 else .62,j) for j in range(P.N*2)]+[ring(.76,0)]),.020,3,closed=True),None,(.4,.95))
    for j in range(0,P.N*2):yield 'jade',orb(ring(.62 if j%2 else .76,j),[.055]*3,5,4)
    for i in range(P.N):
        # The rim is stitched to each rib and wears a small knot of cord.
        a=TAU*i/P.N;p,e,d,o=U.seat(a,.955,shut,.06)
        for s in(-1,1):t=np.linspace(0,TAU,13);yield cord_(p+e*(s*.13*(1-cos(t)))[:,None]+d*(.11*sin(t))[:,None]+o*.02,'silkthread',.026,4,(.4,.95),True)
        yield 'jade',orb(p+o*.05,[.065]*3,6,4)
def oilstick():
    H=OIL.HUB
    for i,(m,p) in enumerate(U0.bamboo()):yield ('shaft' if i<4 else m),p
    # Leaves of gold on the lacquered cap, and a ring of jade with a tassel at the loop.
    for i in range(12):
        a=TAU*i/12;f=np.array([sin(a),0,-cos(a)]);g=np.array([cos(a),0,sin(a)]);k=np.linspace(0,1,5)[:,None];x=np.linspace(-1,1,3)[None];rr=np.interp(k,[0,.35,1],[.66,.80,.60])+.012;q=np.array([0,H+.42,0])+f*rr[...,None]-Y*(.56*k)[...,None]+g*(.12*sin(pi*(.08+.86*k))*x)[...,None];n=normals(q,False);n=n*np.sign((n*f).sum(-1,keepdims=True));yield 'gold',piece(q,n,.5+.4*x,.5+.4*k)
    for h in(-2.0,2.60):yield collar(h,.372,'gold',.030)
    t=np.linspace(0,1,61);a=TAU*5*t;y=-1.6+3.8*t;rr=.300+.03*sin(pi*(y+1.95)/4.5);
    for s in(1,-1):yield 'silkthread',uv(tube(np.stack([rr*sin(s*a),y,-rr*cos(s*a)],-1),.022,4),None,(.45,.95))
    a=np.linspace(0,TAU,21);yield 'jade',uv(tube(np.stack([.20*sin(a),4.12-.20*cos(a),0*a],-1),.075,7,closed=True),None,(.35,.95));yield from tassel(np.array([0,4.46,0]),'silkthread','gold',.95,9,.034)
def oiltie():
    yield from U0.papertie();y=OIL.HUB+.12+OIL.LONG*.70
    for s in(-1,1):a=np.linspace(0,TAU,29);yield 'gold',uv(tube(np.stack([.755*sin(a),y+.19*s+0*a,-.755*cos(a)],-1),.026,4,closed=True),None,(.45,.95))
    yield 'jade',orb([0,y,-.90],[.11,.13,.07],8,6)
# ================================================================== paint
def paint(kind,color='#ffffff',res=504,deep='#404040',lit='#ffffff',accent='#ffffff',petal='#ffffff'):
    name=kind[3:].replace('_vine','');y,x=np.mgrid[:res,:res]/res;rng,grain=grainy(res,980+sum(map(ord,name)));C,D,L,A,P=(rgb(q) for q in(color,deep,lit,accent,petal))
    def mix(img,col,m):return img+(col-img)*np.clip(m,0,1)[...,None]
    def out(img,al=255):return np.dstack((img,np.broadcast_to(np.asarray(al,float),x.shape))).clip(0,255).astype('uint8')
    if name=='fret':
        # A key pattern of thread between two rails, with a drop at the lower one.
        X=x*8;Y_=y*8;m=np.zeros_like(x)
        for x0,x1,y0,y1 in((0,8,.2,.8),(1,1.6,.8,5.4),(1,6.4,4.8,5.4),(5.8,6.4,2.0,5.4),(3,6.4,2.0,2.6),(3,3.6,2.0,3.9),(3,4.8,3.3,3.9),(0,8,6.0,6.5),(7.4,8,.8,6.0),(3.7,4.3,6.5,7.6)):m=np.maximum(m,((X>=x0)&(X<=x1)&(Y_>=y0)&(Y_<=y1))*1.)
        return out(ramp(np.clip(.45+.18*cos(TAU*(40*x+40*y))+.06*grain,0,1),[deep,color,lit]),np.where(m>.5,255,0))
    if name=='clouds':
        # Clouds in couched thread: every one a heap of rounds with a second line inside and a curl in each round.
        w=.34+.66*y;X=(x-.5)*7.*w;V=y*6.;m=np.zeros_like(x);core=np.zeros_like(x)
        for u,v,z in((0,.95,.55),(-.72,2.35,.72),(.95,3.25,.62),(-1.25,4.15,.80),(.75,4.95,.95),(2.35,4.05,.52),(-2.55,5.35,.60),(2.75,5.45,.50),(-.55,5.72,.42)):
            a=(X-u)/z;b=(V-v)/z;d=np.minimum.reduce([np.hypot(a-p,b-q)-r for p,q,r in((0,-.18,.50),(-.62,.10,.36),(.62,.08,.38),(1.12,.24,.22),(-1.08,.26,.20))]);d=np.maximum(d,b-.42);k=.035/z;m=np.maximum.reduce([m,bell(d,k*1.25),bell(d+.13,k*.8)*(b<.30)])
            for p,q,r in((0,-.18,.30),(-.62,.10,.20),(.62,.08,.21)):h=np.hypot(a-p,b-q);t=np.arctan2(b-q,a-p);m=np.maximum(m,bell(h-r*(.28+.72*((t/TAU+.25)%1)),k*.9)*(h<r*1.05)*(b<.36))
            for l,o in((1.5,.56),(1.05,.70)):m=np.maximum(m,bell(b-o,k*.8)*ease((l-abs(a+.18))/.3))
        for u,v in((1.35,2.0),(-1.55,3.05),(2.0,2.9),(-.1,3.9),(-2.35,4.45),(1.9,5.75),(.1,1.75)):h=np.hypot(X-u,V-v);t=np.arctan2(V-v,X-u);core=np.maximum(core,ease((.13*(.62+.38*cos(5*t))-h)/.02));m=np.maximum(m,ease((.035-h)/.01))
        img=ramp(np.clip(.34+.45*m+.10*cos(TAU*(50*x+50*y)),0,1),[deep,color,lit]);return out(mix(img,A,core*(m<.5)),np.where(np.maximum(m,core)>.36,255,0))
    if name=='gilding':
        # Gold leaf that was blown over wet lacquer: flakes, fine rays and an outline of petals.
        r=np.random.default_rng(6);m=np.zeros_like(x)
        for _ in range(190):cx,cy=r.uniform(0,1),r.uniform(0,1)**1.6;s=r.uniform(.004,.015);a=r.uniform(0,pi);q=abs((x-cx)*cos(a)+(y-cy)*sin(a))+.7*abs((y-cy)*cos(a)-(x-cx)*sin(a));m=np.maximum(m,(q<s)*1.)
        e=y-.55-.34*abs(sin(pi*x*2))**.6;m=np.maximum.reduce([m,bell(e,.012),bell(e+.07,.006),bell(y-.03,.014)]);return out(ramp(np.clip(.45+.25*r.normal(0,1,x.shape)*.3+.25*sin(9*x+7*y),0,1),[deep,color,lit]),np.where(m>.4,255,0))
    raise ValueError('Unknown paint '+kind)
# ================================================================== what the library reads
c=U0.c
def lace(kind,color,deep,lit_,accent='#ffffff',petal='#ffffff'):return dict(kind=kind,color=color,deep=deep,lit=lit_,accent=accent,petal=petal)
def gem(color,deep,lit_='#ffffff'):return dict(kind='at_gem',color=color,deep=deep,lit=lit_)
GILT=dict(kind='at_plate',color='#c9a55a',deep='#7a5a26',lit='#f3dfa6')
def recipes(old):
    """old: the recipes of before, by name. Their cloths stay first and as they are."""
    R={}
    for k,new,look in(('parasol',dict(lining=c('#f3e6d8','#c3ac94','#fffaf2','#a8917a'),sprigs=lace('cp_sprigs_vine','#d9c7a0','#a48d5f','#fff6df','#c9b48a','#f4dcd6'),beading=lace('cp_beading_vine','#fbf6ea','#cfc3ab','#ffffff','#dccbb2','#dccbb2'),piping=c('#e2d3b6','#a8966f','#fff6e2','#8b7a57'),flower=dict(kind='at_petal',color='#f7e9e0',deep='#c9a698',lit='#fffdf8',accent='#c3cbb0'),shaft=c('#ddd2b7','#a5946f','#f6efdc','#8b7a57'),gilt=GILT,pearl=dict(kind='pearl',color='#f4eee4')),dict(lining='silk',sprigs='satin',beading='linen',piping='satin',flower='silk',shaft='lacquer',gilt='metal')),
        ('pagoda',dict(clouds=lace('hl_clouds_vine','#c2a05a','#77592a','#f3dfa6','#a9b8e6'),fret=lace('hl_fret_vine','#c9a863','#7a5c2b','#f6e2ab'),seam=c('#8d9ccf','#4a578a','#cdd7f6','#38446f'),shaft=c('#3a2420','#1c0f0d','#7c564b','#120908'),rib=dict(kind='at_plate',color='#8b8f9e',deep='#424654',lit='#dfe3ee'),enamel=c('#2f6f8c','#123548','#8ec7de','#0b2532'),tassel=c('#4a5790','#232c54','#98a5da','#181f3d')),dict(clouds='satin',fret='satin',seam='satin',shaft='lacquer',rib='metal',enamel='lacquer',tassel='satin')),
        ('paper',dict(gilding=lace('hl_gilding_vine','#d2ac58','#8c6a28','#fbe9b4'),gold=GILT,silkthread=c('#c95f6d','#7c2c38','#f2abb1','#5e1f2a'),shaft=c('#c8a56a','#8c6b38','#f0d8a4','#6f5228'),jade=gem('#7fb59a','#3b6a55','#e2f6ea')),dict(gilding='metal',gold='metal',silkthread='satin',shaft='lacquer'))):
        o=old[k];R[k]=dict(type='8-4',name=o['name'],pieces=[dict(id=q,kind='heirlooms',part=f'{k}_{q}',bone='umbrella') for q in('stick','open','closed','tie')],materials=o['materials']|new,surfaces=o['surfaces']|look)
    return R
parts=dict(parasol_stick=ivorystick,parasol_open=lambda:ivory(0),parasol_closed=lambda:ivory(1),parasol_tie=ivorytie,pagoda_stick=pagodastick,pagoda_open=lambda:pagoda(0),pagoda_closed=lambda:pagoda(1),pagoda_tie=pagodatie,paper_stick=oilstick,paper_open=lambda:paper(0),paper_closed=lambda:paper(1),paper_tie=oiltie)
