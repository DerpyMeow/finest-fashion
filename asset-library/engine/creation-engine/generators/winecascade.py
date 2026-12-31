"""Wine Cascade (Inez): a dusk-violet corset ruched towards a buttoned front, a wine apron that falls in cowls between ragged charcoal scarves, and long crushed gloves."""
from .season import *
G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.55,2.42,2.65],[10.6,4.25,2.90,3.80],[12.0,5.05,3.50,5.00],[14.5,6.15,4.40,6.20],[17.5,7.05,5.25,7.10],[19.6,7.95,6.10,8.00],[21.5,9.20,7.25,9.10],[23.8,10.70,8.60,10.60]],tail=(1.1,6.2),wide=(.5,.3,.4))
neck=neckline_(2.95,-.1,-.35,.0,.35)
_L={}
HEM=[(-180,23.6),(-158,23.1),(-140,23.6),(-118,22.7),(-98,23.55),(-78,22.6),(-58,23.5),(-36,22.7),(-14,23.45),(8,22.8),(30,23.55),(52,22.5),(74,23.5),(94,22.8),(116,23.6),(138,22.9),(160,23.6),(180,23.6)]
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=23,depth=.55,lift=.30,cols=221,rows=19,seed=8)
        # A second length is gathered on where the scarves end. Its hem was never cut straight.
        L.robe('tier',-181,181,count=31,depth=.80,lift=.34,seed=12,cols=289,rows=15,top=17.3,hem=HEM,gap=.10,belly=.30,ends=(.004,.004),ease_=.35,rise=.35,uneven=.75,keep=.12)
        for s,k in((1,'scarfl'),(-1,'scarfr')):
            z=lambda a,b,s=s:((lambda t:(a if s>0 else -b)+0*t),(lambda t:(b if s>0 else -a)+0*t))
            L.robe(k,*z(38,88),count=8,depth=.34,lift=.18,seed=9+s,cols=81,rows=17,hem=[(s*a,y) for a,y in((36,19.0),(46,20.2),(56,19.0),(66,20.6),(78,19.3),(90,20.0))][::s],gap=.12,belly=.08)
            L.robe(k+'2',*z(44,82),count=6,depth=.30,lift=.16,seed=19+s,cols=61,rows=13,hem=[(s*a,y) for a,y in((43,14.6),(52,16.2),(61,15.0),(70,16.6),(83,15.2))][::s],gap=.12,belly=.06)
        # Behind, two puffs lie one above the other. Both are drawn up at a few points, so the silk falls into crossing creases.
        L.pouf('back2',(82,278),(78,282),[(78,16.4),(104,18.6),(130,17.2),(156,19.2),(180,18.0),(204,19.2),(230,17.2),(256,18.6),(282,16.4)],21,.62,.60,.75,seed=17,rest=.9,rows=23)
        L.pouf('back',(88,272),(84,276),[(84,12.4),(108,14.6),(134,13.2),(158,15.2),(180,13.6),(202,15.2),(226,13.2),(252,14.6),(276,12.4)],19,.62,.62,.95,seed=27,rest=.8,rows=19)
        L.cowl('apron',-46,46,[(-46,10.3),(0,11.6),(46,10.3)],[(-46,15.4),(-24,19.4),(0,21.2),(24,19.4),(46,15.4)],11,.56,.60,cols=81,seed=21,belly=.95,hang=.62)
        L.cowl('sash',-94,94,[(-94,9.45),(-50,9.6),(0,10.9),(50,9.6),(94,9.45)],[(-94,11.0),(-74,11.8),(-46,12.4),(0,14.5),(46,12.4),(74,11.8),(94,11.0)],5.5,.30,.28,cols=121,rows=41,seed=33,belly=.25,hang=.42)
    return _L[g]
def threads(L,p,mat,long,step=1,r=.030,seed=0,bead=None):
    """A fringe of loose twisted threads that hangs from the lower edge of a sheet and lies on what is below it."""
    g=np.random.default_rng(seed);o=[];n=away(p)[-1]
    for j in range(1,p.shape[1]-1,step):
        c=p[-1,j]+n[j]*.04;l=long*g.uniform(.62,1.15);k=np.linspace(0,1,4);a=np.arctan2(c[0],-c[2])/TAU+g.uniform(-.002,.002)*k;y=np.minimum(c[1]-.10+l*k,23.55);q=L.c.rest(L.G.surface(a[None],y[None],.05,L.grand),.07+.03*(j%3),2)[0];R_=np.hypot(q[:,0],q[:,2]);R_=np.hypot(c[0],c[2])+(max(R_.max(),np.hypot(c[0],c[2]))-np.hypot(c[0],c[2]))*np.array([0,.75,1.,1.]);q[:,[0,2]]*=(R_/np.hypot(q[:,0],q[:,2]))[:,None];q[0]=c-[0,.10,0];o.append((mat,uv(tube(q,r*np.array([1.,.95,1.,.55]),3),None,(.35,.95))))
        if bead and j%(4*step)==1:o.append((bead,orb(q[-1],[.055,.075,.055],5,4)))
    yield from merged(o)
def under(grand=0):
    """The charcoal foundation ends in two small gathered flounces with a line of stitched silk."""
    yield from G.under('dark',grand,.32);a=np.linspace(-.5,.5,145)
    for y,w,l in((21.6,1.5,.50),(22.6,1.05,.58)):q=G.surface(a,y+0*a,-.10,grand);n=unit(q*[1,0,1]);yield from frilled(q,np.broadcast_to([0,1.,0],q.shape)+n*.10,'dark',w,44,.06,3,l);yield cord_(frilled.p[-1],'dusk',.026,3)
def skirt(grand=0):
    """Wine silk in crowded folds. Below a gathered heading of torn lace a second length springs out, longer here and shorter there."""
    L=layers(grand);p=L.s['base'];yield from G.lined(p,'silk','dark',base=.50,up=((.08,.4),),grand=grand);a=np.radians(np.linspace(-180,180,181))
    p=L.s['tier'];n=away(p);yield from G.lined(p,'silk','dark',base=.60,gap=.20,up=((.10,.34),(.35,.5)),grand=grand);yield cord_(p[-1]-n[-1]*.02,'dark',.040,4)
    # The seam is covered by its own ruched heading, a row of torn lace hangs over it.
    yield from frilled(p[1]+n[1]*.10,n[1]*.45+[0,-1.,0],'silk',.55,50,.12,3,.60)
    c=Cover(G,grand).add(L.s['base'],p)
    for y,l,w in((17.7,1.7,7.),(21.0,1.45,8.)):
        t=np.linspace(-180,180,181)[None];k=np.linspace(0,1,6)[:,None];q=c.rest(G.surface(t/360,np.minimum(y+.40*sin(np.radians(3*t)+y)+l*k,23.2),.1,grand),.07,2);yield from trim_(q,'ragged',w,away(q))
    q,m=along_hem(p,1.5,5,.10,.02,.45);yield from rinceau(Patch(q[:,2:-2],m[:,2:-2]),'dark','dark',('flower','silver','flower'),4.6,.046,seed=8,petal='dusk',core='silver')
def drapes(grand=0):
    """Two worn scarves on each side with loose fringes, puffed silk behind, and the apron with its deep cowls."""
    L=layers(grand)
    for k in('scarfl','scarfl2','scarfr','scarfr2'):
        p=L.s[k];n=away(p);u=k[-1]=='2';yield from G.lined(p[:-1],'dark',base=.46 if u else .40,up=((.1,.3),),grand=grand);yield from trim_(p+n*.05,'ragged',9.5 if not u else 7.5,n);yield from threads(L,p[:-1],'dark',2.3 if not u else 1.7,2 if u else 2,.042,3+len(k),'silver')
        # Long cords of knotted silk run down in the folds.
        o=[]
        for j in range(6,p.shape[1]-5,9 if u else 11):o+=list(cable(p[1:-1,j]+n[1:-1,j]*.07,'dusk' if u else 'dark',.050,.75,3))
        yield from merged(o)
    for k in('back2','back','apron','sash'):p=L.s[k];yield from G.lined(p,'silk','dark',base=.55 if k!='sash' else .52,gap=.22,up=((.07,.30),(.2,.6)),grand=grand)
    # The cut edges are bound, with a narrow fringe of worked loops below the apron and the puffs behind.
    for k in('back2','back','apron','sash'):
        p=L.s[k];n=away(p);h=p[-1]+n[-1]*.02;yield cord_(h,'dark',.045,4)
        if k!='sash':yield from frilled(h,n[-1]*.30+[0,1.,0],'dark',.46,28 if k=='apron' else 40,.10,3,.45)
    # Fine beads follow the lowest folds of the sash, small drops hang between them.
    p=L.s['sash'];q,m=along_hem(p,1.2,5,.07,.02,.12);yield from rinceau(Patch(q[:,8:-8],m[:,8:-8]),'dark','dark',('flower','silver'),3.4,.040,seed=5,petal='dusk',core='silver');n=away(p);e=p[-1,8:-8]+n[-1,8:-8]*.06;yield from strung(e,.042,'silver',2.6,4)
    o=[]
    for i,c in enumerate(places(e,25,.05,.95)):f=unit(c*[1,0,1]);o+=pear(c+f*.10,[0,1.,0],.34 if i%2 else .50,.075 if i%2 else .11,'wine','silver',6)
    yield from merged(o)
def flourish(grand=0):
    """A coil of the same silk grows into rolled roses down the middle of the apron. Behind, a smaller cluster holds the puffs."""
    L=layers(grand);c=L.c
    # The cloth itself is twisted into a rope that winds between the flowers.
    t=np.linspace(0,1,61);q=np.stack([c.on(5.6*sin(9.2*k+.4)*(1-.35*k),14.2+5.0*k,.10+.10*cos(9.2*k),3)[0] for k in t]);yield from cable(q,'silk',.17,1.35,6,mats=('silk','silk'))
    for i,(d,y,z,m) in enumerate(((0,14.2,.86,'silk'),(6.5,15.2,.70,'dark'),(-5.5,15.5,.80,'silk'),(3.2,16.4,.62,'silk'),(-4.0,17.1,.55,'dark'),(1.5,17.9,.56,'silk'),(-1.5,18.9,.40,'dark'))):q,e,dn,o=c.on(d,y,.12,3);yield from rose(q+o*.05,o,z,m,seed=40+i,back='dark',level=.05);yield from merged([leaf(q-o*.03,e*cos(b)+dn*sin(b),o,z*1.35,'dark',.34) for b in((.3,2.8) if i%2 else (-.4,3.5))])
    for i,(d,y,z,m) in enumerate(((180,13.3,.86,'silk'),(172,14.1,.66,'dark'),(189,14.1,.62,'silk'),(181,14.9,.50,'silk'))):q,e,dn,o=c.on(d,y,.12,3);o=unit(o+[0,-.2,0]);yield from rose(q+o*.08,o,z,m,seed=60+i,back='dark',level=.05);yield from merged([leaf(q-o*.02,e*cos(b)+dn*sin(b),o,z*1.4,'dark',.34) for b in(.5,2.7,-.6)])
    for d,l,s in((176,6.2,1),(184,5.2,-1),(191,4.2,1)):
        t=np.linspace(0,1,17);q=np.stack([c.on(d+s*3.5*sin(3.2*k)*k,14.0+l*.72*k,.16,3)[0] for k in t]);yield from cable(q,'dark',.06,.7,3);yield from pear(q[-1]-[0,.05,0],[0,1.,0],.5,.15,'silver','silver')
    # Where the sash is caught at her left hip sits a brooch, and chains with small drops swing from it to the middle.
    q,e,dn,o=c.on(44,11.3,.16,3);B=jewel(q+o*.10,o,.34,'silver','wine',(1,1.25),'silver')
    for b in np.arange(8)*pi/4+pi/8:B.append(leaf(q+o*.02,e*cos(b)+dn*sin(b),o,.66 if round(b*4/pi-.5)%2 else .50,'silver',.36))
    for x,l in((-.18,.62),(0,.86),(.18,.62)):B+=pear(q+e*x+dn*.52+o*.14,[0,1.,0],l,.13,'wine','silver')
    yield from merged(B)
    for a,b in((1.5,.028),(2.3,.024)):
        t=np.linspace(0,1,41);q=np.stack([c.on(44-40*k,11.3+2.2*k*(1-k)*a+1.5*k,.20,3)[0] for k in t]);yield from strung(q,b*1.35,'silver',2.4,4);yield from merged([z for k in range(5,37,6) for z in pear(q[k]+[0,.02,0],[0,1.,0],.26,.062,'wine','silver',5)])
def bodice():
    """Violet-grey silk drawn aslant into small folds, a wine bust and a narrow front with covered buttons."""
    ph=lambda t,k:TAU*(13.5*abs(t)**.8*2.1+3.2*k*(1-1.2*abs(t)));yield from ruching(neck,'dusk',ph,point=1.35,depth=.058,rows=29,cols=209)
    ends=lambda t:4.55+.9*bell(abs(t)-.075,.05)+.4*ease((abs(t)-.15)/.1);k=np.linspace(0,1,15)[:,None];t=np.linspace(-.27,.27,121)[None];y=neck(t)+(ends(t)-neck(t))*k;f=pleat(TAU*(17*abs(t)**.75-1.4*k)+.5);p=onbod(t,y,.235+.06*sin(pi*k)+.045*f*(1-k**6));yield lit(p,'silk',np.clip(.48+.28*f,.05,.95),n=away(p))
    h=np.linspace(0,1,29)[:,None];w=np.linspace(-1,1,9)[None];t=w*(.024-.012*h);y=3.05+7.7*h;f=pleat(w*TAU*1.5);p=onbod(t,y,.23+.03*f);yield lit(p,'silk',.55+.22*f,n=away(p))
    for j in(0,-1):yield cord_(p[:,j],'dark',.045,5)
    yield from merged([('dark',orb(onbod(s*.030*(1-.45*i/12),3.6+.52*i,.24),[.10,.10,.08],7,5)) for i in range(13) for s in(-1,1)]);tt=np.linspace(-.5,.5,145);q=onbody(tt,neck(tt)+.02,.18);yield from frilled(q,np.broadcast_to([0,-1.,0],q.shape)+unit(q*[1,0,1])*.4,'dark',.28,52,.08,3,.5);yield from edging(neck,'silk',.08);yield from laced(neck,'dark',eyelet='silver',placket='dusk');yield from boning(neck,'dusk',r=.036,off=.215,start=2.2);yield from flossing(onb,[(s*d,8.7,-1) for s in(-1,1) for d in(21,41,63,112,140)],'silk',.38,.024);yield from picots(q+[0,.02,0],np.broadcast_to([0,1.,0],q.shape)+unit(q*[1,0,1])*.5,'dark',.24,.36,.022)
    for s in(-1,1):yield from spray(onb,s*30,8.6,-pi/2-.1*s,3.6,-.4*s,'silk','silk','silk','silver',.34,seed=3+s,r=.028,off=.215);yield from spray(onb,180+s*48,8.8,-pi/2,4.6,.3*s,'silk','silk','silk','silver',.40,seed=6+s,r=.030,off=.215)
    for s in(-1,1):
        yield from strap(neck,s,.125,'silk',wide=.42,off=.17)
    yield from finery()
def sleeve(side=1):
    """A puff of crushed silk in two bags, gathered on a corded band between them, with a worked frill at the arm."""
    yield from balloon(side,'silk',[(1.15,.20,.05),(1.55,.95,.24),(2.35,1.50,.36),(3.05,1.30,.32),(3.45,.62,.2)],11,.80,5,.16,97,inner=.5,droop=.10);p=balloon.p;yield cord_(p[0],'dark',.08,5,closed=True);q=p[-1]
    yield from balloon(side,'silk',[(3.35,.60,.18),(3.75,1.05,.28),(4.25,.98,.26),(4.62,.34,.08)],12,.62,9,.12,97,.56,inner=.5,droop=.08);p2=balloon.p;n=balloon.n
    yield from cable(p2[0]+n[0]*.10,'dark',.075,.6,4,closed=True);e=p2[-1];yield cord_(e,'dark',.07,5,closed=True);o=n[-1]*.55+np.array([0,1.,0]);yield from frilled(e,o,'dark',.52,26,.10,4,.5);yield from picots(frilled.p[-1],np.broadcast_to([0,1.,0],frilled.p[-1].shape),'dark',.20,.36,.022,'silver')
    J=[]
    for k in range(0,96,12):c=p2[0,k]+n[0,k]*.20;J+=pear(c,[0,1.,0],.36,.075,'wine','silver',5)
    a=np.array(pi/2 if side>0 else pi/2);c=p2[0,48]+n[0,48]*.24;J+=jewel(c,n[0,48],.20,'silver','wine',(1,1.15),'silver');yield from merged(J)
def glove(side=1):
    """Crushed silk, bound at the elbow in dark cord, with five small buttons at the wrist."""
    yield from longglove(side,'silk',5.0,.11,.085,14,6);a=np.linspace(0,TAU,41)-pi/2;q=armat(side,a,5.0+0*a,.24);yield from picots(q,np.broadcast_to([0,-1.,0],q.shape),'dark',.24,.32,.024);yield from cable(q,'dark',.06,.6,3)
    yield from merged([('silver',orb(armat(side,np.array(-pi/2+.5*side),np.array(y),np.array(.30)),[.07]*3,6,4)) for y in np.linspace(7.4,9.2,5)])
def finery():
    """Fine work on the corset: beads along the gathers of the bust, worked lace at the waist and a small stone on every bone."""
    tt=np.linspace(-.27,.27,61);e=4.62+.9*bell(abs(tt)-.075,.05)+.4*ease((abs(tt)-.15)/.1);yield from strung(onbod(tt,e,.27),.040,'silver',2.5,4);o=[]
    for i in range(3,58,6):o+=pear(onbod(tt[i],e[i]+.03,.30),[0,1.,0],.30,.070,'wine','silver',5)
    yield from merged(o);a=np.linspace(-.5,.5,145);q=onbod(a,8.55+.75*bell(TAU*a,.32),.21);n=unit(q*[1,0,1]);yield from picots(q,np.broadcast_to([0,-1.,0],q.shape)+n*.2,'dark',.34,.42,.026,'silver');yield from cable(q+n*.03,'dark',.045,.5,3)
    o=[]
    for s in(-1,1):
        for d,y in((21,5.9),(41,6.5),(63,6.0)):c=onb(s*d,y,.26)[0];o+=jewel(c,unit(c*[1,0,1]),.085,'silver','wine')
    c,o_=onbod(0.,float(neck(0.))+.30,.36),np.array([0,-.1,-1.]);o+=jewel(c,o_,.21,'silver','wine',(1,1.2),'silver')
    for x,l in((-.16,.34),(0,.52),(.16,.34)):o+=pear(c+[x,.26,-.02],[0,1.,0],l,.085,'wine','silver',6)
    yield from merged(o)
def necklace():
    """A close collar of dark velvet with silver edges and a wine-red stone, and below it a dark cord with a chain of small drops."""
    yield from choker('dark',.10,.62,.10,'silver',61);c,o=throat(0,.40,.20);J=jewel(c,o,.26,'silver','wine',(1,1.25),'silver')
    for s in(-1,1):
        for i,t in enumerate((.055,.10,.145,.19)):q,m=throat(s*t,.38,.17);J+=jewel(q,m,.10 if i%2 else .13,'silver','wine')
    J+=pear(c+[0,.34,0]+o*.02,[0,1.,0],.62,.17,'wine','silver');yield from merged(J)
    s=np.linspace(-1,1,41);y=.75+1.75*(1-abs(s)**1.6);q=onbody(.17*np.sign(s)*abs(s)**.8,y,.14);yield from cable(q,'dark',.045,.5,3,mats=('dark','silver'));J=[]
    for i in range(8,33,4):
        if i!=20:J+=pear(q[i]+[0,.03,0],[0,1.,0],.34,.085,'wine','silver',6)
    c,o=throat(0,2.5,.18);yield 'silver',grid(teardrop(c,np.array([0,1.,0]),.62,.17),True);yield 'silver',orb(c,[.09]*3,6,4);yield from merged(J)
def earrings():
    """Two tiers of wine-red stones and a long drop."""
    for s in(-1,1):yield from chandelier(s,((.62,.0,1),(1.10,.30,3)),'silver','wine',4.36,-1.95,-1.55,.135)
parts=dict(skin=bare_skin,under=under,skirt=skirt,drapes=drapes,flourish=flourish,earrings=earrings,bodice=bodice,sleeve=sleeve,glove=glove,necklace=necklace)
parts=shared(parts,dict(silk=('cloths',0),dark=('cloths',1),dusk=('cloths',2),silver=('trims',0),wine=('trims',1)))
