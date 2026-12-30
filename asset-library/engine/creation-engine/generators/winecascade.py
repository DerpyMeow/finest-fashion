"""Wine Cascade (Inez): a dusk-violet corset ruched towards a buttoned front, a wine apron that falls in cowls between ragged charcoal scarves, and long crushed gloves."""
from .season import *
G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.55,2.42,2.65],[10.6,4.25,2.90,3.80],[12.0,5.05,3.50,5.00],[14.5,6.15,4.40,6.20],[17.5,7.05,5.25,7.10],[19.6,7.95,6.10,8.00],[21.5,9.20,7.25,9.10],[23.8,10.70,8.60,10.60]],tail=(1.1,6.2),wide=(.5,.3,.4))
neck=neckline_(2.95,-.1,-.35,.0,.35)
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=23,depth=.55,lift=.30,cols=221,rows=19,seed=8)
        for s,k in((1,'scarfl'),(-1,'scarfr')):L.robe(k,(lambda t,s=s:(40 if s>0 else -86)-0*t),(lambda t,s=s:(86 if s>0 else -40)+0*t),count=6,depth=.30,lift=.16,seed=9+s,cols=61,rows=17,hem=19.2,gap=.12,belly=.08)
        L.pouf('back',(84,276),(80,280),[(80,16.0),(112,17.8),(146,16.4),(180,18.6),(214,16.4),(248,17.8),(280,16.0)],17,.60,.75,1.25,seed=17,rest=1.0)
        L.cowl('apron',-46,46,[(-46,10.3),(0,11.6),(46,10.3)],[(-46,15.0),(-24,18.9),(0,20.6),(24,18.9),(46,15.0)],9,.46,.55,cols=67,seed=21,belly=.75,hang=.55)
        L.cowl('sash',-108,108,[(-108,9.45),(-50,9.7),(0,11.0),(50,9.7),(108,9.45)],[(-108,10.7),(-60,11.9),(0,14.3),(60,11.9),(108,10.7)],4.5,.24,.32,cols=121,rows=37,seed=33,belly=.25,hang=.4)
    return _L[g]
def under(grand=0):yield from G.under('dark',grand,.32)
def skirt(grand=0):
    """Wine silk in crowded folds that spring out below a seam of torn lace."""
    L=layers(grand);p=L.s['base'];yield from G.lined(p,'silk','dark',base=.52,up=((.08,.4),),grand=grand);c=Cover(G,grand).add(p);a=np.radians(np.linspace(-180,180,181))
    for y,l,w in((18.6,1.5,7.),(22.0,1.45,8.)):
        t=np.linspace(-180,180,181)[None];k=np.linspace(0,1,6)[:,None];q=c.rest(G.surface(t/360,y+.35*sin(np.radians(3*t)+y)+l*k,.1,grand),.07+.10*0,2);yield from trim_(q,'ragged',w,away(q))
    q,m=along_hem(p,1.7,5,.12,.02,1.75);yield from rinceau(Patch(q[:,2:-2],m[:,2:-2]),'dark','dark',('flower','silver','flower'),4.6,.050,seed=8,petal='dusk',core='silver')
def drapes(grand=0):
    """Charcoal scarves of worn lace at the sides, puffed silk behind, and the apron with its cowls."""
    L=layers(grand)
    for k in('scarfl','scarfr'):p=L.s[k];n=away(p);yield from G.lined(p[:15],'dark',base=.42,up=((.1,.3),),grand=grand);yield from trim_(p+n*.05,'ragged',9.5,n)
    for k in('back','apron','sash'):p=L.s[k];yield from G.lined(p,'silk','dark',base=.55 if k!='sash' else .50,gap=.22,up=((.07,.30),(.2,.6)),grand=grand)
    # The cut edges are bound, with a narrow fringe of worked loops below the apron and the puffs behind.
    for k in('back','apron','sash'):
        p=L.s[k];n=away(p);h=p[-1]+n[-1]*.02;yield cord_(h,'dark',.045,4)
        if k!='sash':yield from frilled(h,n[-1]*.30+[0,1.,0],'dark',.42,30 if k=='apron' else 46,.09,3,.45);yield from picots(frilled.p[-1],np.broadcast_to([0,1.,0],frilled.p[-1].shape),'dark',.22,.50,.026)
    p=L.s['sash'];q,m=along_hem(p,1.2,5,.07,.02,.12);yield from rinceau(Patch(q[:,8:-8],m[:,8:-8]),'dark','dark',('flower','silver'),3.4,.040,seed=5,petal='dusk',core='silver')
def flourish(grand=0):
    """Rolled roses of the same silk where the sash meets the apron, with loose ends of ribbon."""
    L=layers(grand);c=L.c
    for i,(d,y,z,m) in enumerate(((0,14.35,1.10,'silk'),(5.,15.8,1.0,'dark'),(-4.5,16.9,.90,'silk'),(2.,18.0,.75,'dark'))):q,e,dn,o=c.on(d,y,.10,3);yield from rose(q+o*.05,o,z*.98,m,seed=40+i,back='dark',level=.05);yield from merged([leaf(q-o*.03,e*cos(b)+dn*sin(b),o,z*1.35,'dark',.34) for b in((.3,2.8) if i%2 else (-.4,3.5,1.9))])
    # A smaller cluster holds the puffs behind, with three ribbons that end in small bells.
    for i,(d,y,z,m) in enumerate(((180,10.7,.95,'silk'),(171,11.6,.70,'dark'),(190,11.7,.66,'silk'))):q,e,dn,o=c.on(d,y,.12,3);o=unit(o+[0,-.2,0]);yield from rose(q+o*.08,o,z,m,seed=60+i,back='dark',level=.05);yield from merged([leaf(q-o*.02,e*cos(b)+dn*sin(b),o,z*1.4,'dark',.34) for b in(.5,2.7,-.6)])
    for d,l,s in((176,6.2,1),(184,5.2,-1),(191,4.2,1)):
        t=np.linspace(0,1,17);q=np.stack([c.on(d+s*3.5*sin(3.2*k)*k,11.4+l*k,.16,3)[0] for k in t]);yield from cable(q,'dark',.06,.7,3);yield from pear(q[-1]-[0,.05,0],[0,1.,0],.5,.15,'silver','silver')
def bodice():
    """Violet-grey silk drawn aslant into small folds, a wine bust and a narrow front with covered buttons."""
    ph=lambda t,k:TAU*(9.5*abs(t)**.8*2.1+3.2*k*(1-1.2*abs(t)));yield from ruching(neck,'dusk',ph,point=1.35,depth=.05,rows=37,cols=145)
    ends=lambda t:4.55+.9*bell(abs(t)-.075,.05)+.4*ease((abs(t)-.15)/.1);k=np.linspace(0,1,15)[:,None];t=np.linspace(-.27,.27,121)[None];y=neck(t)+(ends(t)-neck(t))*k;f=pleat(TAU*(17*abs(t)**.75-1.4*k)+.5);p=onbod(t,y,.235+.06*sin(pi*k)+.045*f*(1-k**6));yield lit(p,'silk',np.clip(.48+.28*f,.05,.95),n=away(p))
    h=np.linspace(0,1,29)[:,None];w=np.linspace(-1,1,9)[None];t=w*(.024-.012*h);y=3.05+7.7*h;f=pleat(w*TAU*1.5);p=onbod(t,y,.23+.03*f);yield lit(p,'silk',.55+.22*f,n=away(p))
    for j in(0,-1):yield cord_(p[:,j],'dark',.045,5)
    yield from merged([('dark',orb(onbod(s*.030*(1-.45*i/12),3.6+.52*i,.24),[.10,.10,.08],7,5)) for i in range(13) for s in(-1,1)]);tt=np.linspace(-.5,.5,145);q=onbody(tt,neck(tt)+.02,.18);yield from frilled(q,np.broadcast_to([0,-1.,0],q.shape)+unit(q*[1,0,1])*.4,'dark',.28,52,.08,3,.5);yield from edging(neck,'silk',.08);yield from laced(neck,'dark',eyelet='silver',placket='dusk');yield from boning(neck,'dusk',r=.036,off=.215,start=2.2);yield from flossing(onb,[(s*d,8.7,-1) for s in(-1,1) for d in(21,41,63,112,140)],'silk',.38,.024);yield from picots(q+[0,.02,0],np.broadcast_to([0,1.,0],q.shape)+unit(q*[1,0,1])*.5,'dark',.24,.36,.022)
    for s in(-1,1):yield from spray(onb,s*30,8.6,-pi/2-.1*s,3.6,-.4*s,'silk','silk','silk','silver',.34,seed=3+s,r=.028,off=.215);yield from spray(onb,180+s*48,8.8,-pi/2,4.6,.3*s,'silk','silk','silk','silver',.40,seed=6+s,r=.030,off=.215)
    for s in(-1,1):
        yield from strap(neck,s,.125,'silk',wide=.42,off=.17)
def sleeve(side=1):
    """A crushed puff that hangs from the strap just below the shoulder."""
    yield from balloon(side,'silk',[(1.25,.22,.05),(1.7,.95,.22),(2.6,1.45,.32),(3.5,1.35,.30),(4.2,.75,.2),(4.55,.25,.05)],9,.75,5,.10,inner=.5,droop=.12);p=balloon.p
    for i in(0,-1):yield cord_(p[i],'dark',.08,5,closed=True)
def glove(side=1):
    """Crushed silk, bound at the elbow in dark cord, with five small buttons at the wrist."""
    yield from longglove(side,'silk',5.0,.11,.085,14,6);a=np.linspace(0,TAU,41)-pi/2;q=armat(side,a,5.0+0*a,.24);yield from picots(q,np.broadcast_to([0,-1.,0],q.shape),'dark',.24,.32,.024);yield from cable(q,'dark',.06,.6,3)
    yield from merged([('silver',orb(armat(side,np.array(-pi/2+.5*side),np.array(y),np.array(.30)),[.07]*3,6,4)) for y in np.linspace(7.4,9.2,5)])
def necklace():
    """A dark cord with a small silver bell."""
    s=np.linspace(-1,1,41);y=.45+2.0*(1-abs(s)**1.6);yield from cable(onbody(.17*np.sign(s)*abs(s)**.8,y,.14),'dark',.045,.5,3,mats=('dark','silver'));c,o=throat(0,2.5,.18);yield 'silver',grid(teardrop(c,np.array([0,1.,0]),.62,.17),True);yield 'silver',orb(c,[.09]*3,6,4)
parts=dict(skin=bare_skin,under=under,skirt=skirt,drapes=drapes,flourish=flourish,bodice=bodice,sleeve=sleeve,glove=glove,necklace=necklace)
parts=shared(parts,dict(silk=('cloths',0),dark=('cloths',1),dusk=('cloths',2),silver=('trims',0)))
