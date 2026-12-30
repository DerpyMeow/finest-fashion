"""Violet Polonaise (Mei): a jacket of purple and black brocade over black lace, with side drapery edged in ruffles and an apron of crushed silk."""
from .season import *
G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.55,2.42,2.75],[10.6,4.55,3.10,4.10],[12.0,5.55,4.15,5.55],[14.5,6.75,5.30,6.60],[17.5,7.90,5.65,7.70],[20.5,9.05,6.45,9.00],[23.8,10.25,7.60,10.70]],tail=(1.2,7.6),wide=(.5,.3,.4))
heart=neckline_(3.05,-.2,-.4,.75,.30,.30)
def edge(y):return np.interp(y,[.3,1.0,2.0,3.2,4.6,6.5,9.0,10.5,12],[.128,.118,.098,.074,.052,.040,.032,.024,.014])
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=22,depth=.42,lift=.26,cols=213,rows=17);L.panel('panel',lambda t:-(7+4*t),lambda t:7+4*t,cols=19,y0=10.4,gap=.05)
        L.cowl('apron',-31,31,[(-31,9.7),(0,10.9),(31,9.7)],[(-31,13.1),(0,15.6),(31,13.1)],5,.34,.30,cols=51,seed=7,belly=.35,hang=.5)
        for s,k in((1,'left'),(-1,'right')):L.pouf(k,(16*s,(185 if s>0 else 179)*s),(27*s,(185 if s>0 else 180)*s),[(27*s,19.4),(48*s,21.9),(78*s,19.0),(110*s,20.0),(142*s,20.2),(180*s,23.1)],13,.72,.85,1.5,seed=5 if s>0 else 15,power=1.35,rest=1.0,top=[(-180,9.6),(-60,9.6),(-16,10.1),(16,10.1),(60,9.6),(180,9.6)],cols=141,rows=27)
    return _L[g]
def under(grand=0):yield from G.under('black',grand,.32)
def skirt(grand=0):
    """Black silk with a deep gathered flounce, and a narrow panel of brocade between two ruffles."""
    L=layers(grand);p=L.s['base'];yield from G.lined(p,'black',base=.52,up=((.08,.4),),grand=grand);q=L.s['panel'];n=away(q);yield from patterned(q,'figure',4.6);c=Cover(G,grand).add(p,q);a=np.linspace(-180,180,161);h=np.array([c.on(float(d),21.1+.25*sin(np.radians(3*d)),.16,2)[0] for d in a]);o=unit(h*[1,0,1])*.42+[0,1.,0];yield from frilled(h,o,'black',2.35,46,.24,5,.52);f=frilled.p;yield cord_(f[-1],'violet',.032,3);yield cord_(f[-1]*.22+f[-2]*.78+unit(f[-1]*[1,0,1])*.03,'black',.024,3);yield from frilled(h+unit(h*[1,0,1])*.05,unit(h*[1,0,1])*.5+[0,-1.,0],'black',.42,46,.10,3,.5);yield from gimp(h+unit(h*[1,0,1])*.16,unit(h*[1,0,1]),'gold',.10,.95,.030,'jet')
    for j,s in((0,-1),(-1,1)):e=q[:,j]+n[:,j]*.08;yield from frilled(e,unit(np.cross(n[:,j],unit(np.gradient(e,axis=0))))*(1 if j==0 else -1)*1.+n[:,j]*.3,'black',.72,26,.14,4,.52)
def overskirt(grand=0):
    """The apron falls in round folds. Brocade is caught up at both sides, runs down behind, and a ruffle follows every edge."""
    L=layers(grand);p=L.s['apron'];yield from G.lined(p,'black',base=.52,gap=.2,up=((.07,.3),(.2,.6)),grand=grand)
    for k,s in(('left',1),('right',-1)):
        p=L.s[k];yield from truesize(G.lined(p,'brocade','black',base=.54,gap=.22,up=((.07,.3),(.2,.7)),grand=grand),p,'brocade',5.6);n=away(p);j=0 if s>0 else -1;e=p[:,j]+n[:,j]*.02;w=np.r_[0,np.linalg.norm(np.diff(e,axis=0),axis=1).cumsum()];yield from frilled(e,unit(p[:,j]-p[:,3 if j==0 else -4])+n[:,j]*.35,'black',.75,w[-1]*2.1,.14,4,.54);h=p[-1];yield from frilled(h-[0,.05,0],unit(h*[1,0,1])*.45+[0,1.,0],'black',.72,np.linalg.norm(np.diff(h,axis=0),axis=1).sum()*1.7,.14,4,.52);yield cord_(frilled.p[-1],'violet',.026,3)
        # Gold braid with jet covers both seams of the drapery.
        a,b=along_hem(p,.32,2,.05,rise=.10);yield from gimp(a[1],b[1],'gold',.11,.90,.030,'jet');e=p[:-2,2 if j==0 else -3]+n[:-2,2 if j==0 else -3]*.05;yield from gimp(e,n[:-2,j],'gold',.11,.90,.030,'jet')
    # Behind, strings of jet run from a gold clasp at the waist to both sides, and tassels hang where they meet the cloth.
    c=Cover(G,grand).add(L.s['left'],L.s['right']);on=lambda d,y,o:c.on(d,y,o,3)
    for s in(-1,1):
        for d1,y1,l in((46,13.0,1.7),(66,12.2,3.1)):t=np.linspace(0,1,33);q=np.array([on(180+s*d1*z,10.6+(y1-10.6)*z+l*4*z*(1-z)*.5,.16)[0] for z in t]);yield from strung(q,.080,'jet',2.15,4)
        for d,y in((46,13.0),(66,12.2)):yield from tassel(*on(180+s*d,y,.20),1.7)
    x,e,dn,o=on(180,10.6,.20);yield from merged(cluster_(x,e,dn,o,.62));yield from tassel(x+dn*.55,e,dn,o,2.5)
def cluster_(c,e,d,o,r):
    """A clasp of gold leaves round a jet stone."""
    out=jewel(c+o*.06,o,r*.42,'gold','jet',(1,1.2),'jet')
    for a in np.linspace(0,TAU,9)[:-1]:v=e*cos(a)+d*sin(a);out.append(leaf(c+v*r*.35,v,o,r*(1.05 if abs(sin(2*a))<.5 else .72),'gold',.34))
    return out
def tassel(c,e,d,o,l):
    """A cord, a bound head and a skirt of silk threads."""
    q=np.stack([c,c+d*l*.45+o*.04]);out=[('gold',tube(q,.032,4)),('gold',orb(q[1]+d*.10,[.13]*3,7,5)),('jet',orb(c,[.10]*3,6,4))];h=q[1]+d*.18
    for a in np.linspace(0,TAU,11)[:-1]:v=e*cos(a)+o*sin(a)*.8;out.append(('black' if int(a*5)%3 else 'gold',tube(np.stack([h+v*.05,h+v*.12+d*l*.22,h+v*.15+d*l*.50]),.032,3)))
    yield from merged(out)
def bodice():
    """A black lace front closed with small hooks, framed by the brocade fronts of the jacket."""
    yield from corset(heart,'black',1.55,shaded=panels(.5));t=np.linspace(-.125,.125,41)[None];k=np.linspace(0,1,21)[:,None];p=onbod(t,heart(t)+(10.4-heart(t))*k,.165);yield from patterned(p,'lace',3.4)
    top=lambda t:np.interp(abs(((t+.5)%1)-.5),[0,.12,.2,.28,.4,.5],[.42,.42,.50,.46,.40,.36]);low=lambda t:9.5+1.75*bell(TAU*(((t+.5)%1)-.5),.34)+.25*bell(TAU*(((t+.5)%1)),.5)+.25*bell(TAU*(1-((t+.5)%1)),.5)
    yield from fronts(edge,top,low,'brocade',.225,109,33,5.6,'black');q=fronts.p;n=fronts.n
    for j in(0,-1):yield cord_(q[:,j]+n[:,j]*.01,'black',.05,5)
    yield cord_(q[-1]+n[-1]*.01,'black',.05,5);y=np.linspace(0,1,33)
    for s in(-1,1):
        for a,b in((.118,.066),(.185,.140),(.345,.385)):h=.9+(9.4-.9)*y if a>.12 else 3.6+(9.8-3.6)*y;yield cord_(onbod(s*(a+(b-a)*y**.8),h,.235),'black',.022,4)
    yield from merged([z for i,h in enumerate(np.linspace(3.9,10.6,12)) for z in jewel(onbod(0.,h,.30),[0,-.05,-1.],.10,'gold' if i%2 else 'silver','jet')]);O=[]
    # Frogs of twisted cord join the brocade fronts across the lace: a bar, and three loops on the cloth.
    for h in np.linspace(4.45,9.35,6):
        a=float(edge(h))
        for s in(-1,1):
            O+=list(cable(onbod(s*np.linspace(.004,a+.006,9),h+0*np.zeros(9),.29),'gold',.040,.30,3))
            for v,l in((0,.62),(1.15,.44),(-1.15,.44)):w=np.linspace(0,TAU,13);x=l*(.5-.5*cos(w));y=l*.26*sin(w)*np.sin(w/2)**.5;O.append(('gold',tube(onbod(s*(a+.008+(x*cos(v)-y*sin(v))/21),h+x*sin(v)+y*cos(v),.27),.030,3)))
            O.append(('jet',orb(onbod(np.array(s*(a+.008)),np.array(h),np.array(.30)),[.075]*3,6,4)))
    yield from merged(O);y=np.linspace(0,1,41)
    for s in(-1,1):q=onbod(s*(.345+.040*y**.8),1.2+8.0*y,.25);yield from gimp(q,unit(q*[1,0,1]),'gold',.085,.66,.026,'jet')
    for k_,h in enumerate(np.linspace(1.4,9.2,12)):yield 'jet',orb(onbod(np.array(.5),np.array(h),np.array(.26)),[.085,.085,.06],6,4);u=np.linspace(-.13,.13,41);q=onbod(u,heart(u)+.02,.22);yield from frilled(q,np.broadcast_to([0,-1.,0],q.shape)+unit(q*[1,0,1])*.4,'black',.30,16,.08,3,.5)
def collar():
    """A ruffle of black silk that stands round the neck behind and runs down both fronts to the waist."""
    y=np.r_[np.linspace(9.6,.62,45)];r=np.stack([onbod(float(edge(h)),float(h),.27) for h in y]);a=np.linspace(float(edge(.45)),1-float(edge(.45)),61);b=onbod(a,.40-.05*sin(pi*np.linspace(0,1,61)),.20);l=r*[-1,1,1];q=np.concatenate([r,b[2:-2],l[::-1]]);m=np.r_[np.linspace(0,.30,45),.30+.70*sin(pi*np.linspace(0,1,57))**.6,np.linspace(.30,0,45)][:,None]
    side=np.sign(q[:,:1])*np.array([[1.,0,0]]);o=(1-m)*(unit(q*[1,0,1])*.75+side*.75)+m*(unit((q-[0,0,.2])*[1,0,1])*.62+np.array([0,-1.,0]));q=path(q,241);o=np.stack([np.interp(np.linspace(0,1,241),np.linspace(0,1,len(o)),o[:,i]) for i in range(3)],-1);w=np.interp(np.linspace(0,1,241),[0,.2,.36,.5,.64,.8,1],[.45,.62,1.15,1.45,1.15,.62,.45])
    yield from _ruff(q,o,w)
def _ruff(q,o,w):
    L=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];n=64*8+1;s=np.linspace(0,L[-1],n);I=lambda a:np.stack([np.interp(s,L,a[:,i]) for i in range(a.shape[1])],-1);c=I(q);d=unit(I(o));W=I(w[:,None])[:,0];e=unit(np.cross(unit(np.gradient(c,axis=0)),d));f=pleat(TAU*64*s/L[-1]+.7*sin(s));k=np.linspace(0,1,5)[:,None];p=c[None]+d[None]*(W*k)[...,None]+e[None]*(.17*k**.8*f)[...,None];yield from twosided(p,'black',np.clip(.54+.28*f*k-.1*(1-k),.05,.95),.03);yield cord_(p[-1],'violet',.028,4)
def sleeve(side=1):
    """A gathered head and a close arm in brocade, with two falls of black lace at the wrist."""
    yield from capped(side,'violet',.13,.5);yield from balloon(side,'brocade',[(.95,.16,.02),(1.5,.62,.09),(2.3,.62,.09),(3.1,.30,.04),(3.6,.19,.01)],11,.7,2,.02,inner=.5,scale=5.6);yield from sleeve_(side,np.linspace(3.4,9.5,19),.18,'brocade',5.6,'black',crease=.035,n=37,cap=None);yield from cuff(side,9.2,((1.75,1.15,10),(1.15,.75,9)),'laces','black',seed=3 if side>0 else 8);yield armring(side,9.2,'black',.08,.26)
    a=np.linspace(0,TAU,61)
    for h,r in((3.62,.27),(8.85,.215)):q=armat(side,a,h+0*a,r);yield from gimp(q,unit((q-[5.95*side,0,0])*[1,0,1]),'gold',.10,.80,.028,'jet')
    yield from merged([z for h in np.linspace(6.3,8.4,6) for z in jewel(armat(side,np.array(pi/2),np.array(h),np.array(.24)),[0,0,1.],.085,'gold','jet')])
def necklace():
    """A black velvet choker with silver chains and a large jet drop."""
    yield from choker('black',.02,.36,.12);out=[]
    for a,l,w in((0,1.55,.17),(0,.95,.11)):s=np.linspace(-1,1,33);q=onbody(w*s,.40+l*(1-abs(s)**1.8),.16);yield from links(q,'silver',.085,.62,.024,1.5)
    c,o=throat(0,1.95,.20);yield from jewel(c,o,.26,'silver','jet',(1,1.35))
    for a in(-.075,.075):c,o=throat(a,1.62,.18);out+=list(jewel(c,o,.11,'silver','jet'))
    yield from merged(out);c,o=throat(0,2.30,.20);yield 'jet',grid(teardrop(c,np.array([0,1.,-.1]),.7,.14),True)
def earrings():
    for s in(-1,1):yield from chandelier(s,((.5,.0,1),(1.05,.18,2)),'silver','jet')
parts=dict(skin=bare_skin,under=under,skirt=skirt,overskirt=overskirt,bodice=bodice,collar=collar,sleeve=sleeve,necklace=necklace,earrings=earrings)
parts=shared(parts,dict(black=('cloths',0),violet=('cloths',1),silver=('trims',0),jet=('trims',1),gold=('trims',2)))
