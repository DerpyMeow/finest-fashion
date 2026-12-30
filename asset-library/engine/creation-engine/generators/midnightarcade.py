"""Midnight Arcade (Hana): black pleats and dusk-blue satin below a gilded arcade that runs round the skirt, fans of tulle at one hip, pale flowers and a wide hat."""
from .season import *
from .regent import Court
G=Court([[9.0,3.25,2.26,2.26],[9.7,3.50,2.42,2.60],[10.4,4.25,2.85,3.40],[11.3,5.35,3.50,4.50],[12.4,6.50,4.25,5.55],[13.8,7.65,5.10,6.60],[15.6,8.85,6.15,7.70],[17.8,10.10,7.30,9.00],[20.2,11.30,8.45,10.40],[22.2,12.10,9.20,11.40],[23.8,12.60,9.70,12.00]],tail=(1.0,7.6),wide=(.45,.2,.4))
neck=neckline_(2.9,-.2,-.35,.35,.22,.25)
_L={}
def layers(g):
    if g not in _L:
        L=_L[g]=Layers(G,g);L.base(count=30,depth=.24,lift=.16,cols=241,rows=15,seed=2,hem=22.0)
        L.robe('robe',-181,181,count=26,depth=.36,lift=.42,seed=6,cols=209,rows=21,gap=.24,hem=[(-181,22.2),(-120,21.6),(-75,17.2),(-45,18.2),(-10,20.2),(40,18.9),(90,20.9),(150,22.2),(181,22.2)],ends=(.004,.004),uneven=0,belly=.25)
    return _L[g]
def under(grand=0):yield from G.under('ink',grand,.32)
def skirt(grand=0):
    """Two rows of narrow black pleats."""
    L=layers(grand);yield from G.lined(L.s['base'],'ink',base=.55,up=((.08,.4),),grand=grand);c=Cover(G,grand).add(L.s['base'])
    for i,(a,b) in enumerate(((20.6,23.55),(17.6,21.3))):yield from pleated(G,c,'black' if i else 'ink',a,b,84-8*i,depth=.20,flare=.18+.14*i,rows=4,seed=i,gap=.10,base=.56);c.add(L.s['base'])
def robe(grand=0):
    """Black satin with a dusk-blue shimmer. Pale lilac flowers climb from its uneven hem."""
    L=layers(grand);p=L.s['robe'];yield from G.lined(p,'satin','ink',base=.50,gap=.2,up=((.07,.35),(.2,.7)),grand=grand);h,m=along_hem(p,.85,4,.06);yield from trim_(h,'lace',3.0,m);c=Cover(G,grand).add(p);on=lambda d,y,o:c.on(d,y,o,2);g=np.random.default_rng(3)
    for i,(d,y,z) in enumerate(((18,18.4,.95),(34,17.6,1.1),(52,18.3,.9),(66,19.3,1.1),(84,19.6,.95),(100,20.5,1.1),(118,20.3,.9),(134,21.0,1.05),(152,20.8,.95),(170,21.2,1.05),(188,20.6,.95),(206,21.1,1.0),(224,20.3,.95),(4,19.2,.85),(-14,18.9,.8))):yield from blossom_motif(on,d,y,z,'lilac' if i%3 else 'dusk','lilacleaf','silver',i,6)
    # Silver sprays climb from the flowers into the plain satin behind.
    for i,(d,y,l) in enumerate(((118,19.8,1.9),(152,20.2,2.1),(186,20.0,2.1),(206,20.4,1.9))):
        for s in(-1,1):yield from spray(on,d+s*2,y,-pi/2+s*.55,l,-s*.9,'silver','lilacleaf','lilac','gold',.42,seed=i*3+s,r=.034,n=4)
    h,m=along_hem(p,.12,2,.08,rise=.90);yield from gimp(h[0],m[0],'silver',.10,.95,.028)
def arch(c,a,w,y0,y1,out,grand,pointed=False,k=0):
    """One bay: two slim columns with capitals and bases, a round arch with a keystone, and a finial below."""
    f=lambda d,y,o=.16:c.on(d,y,o,2)
    for s in(-1,1):
        d=a+s*w*.5
        for u in(-.045,.045):q=np.array([f(d+u*w*1.3,y,.20)[0] for y in np.linspace(y0+1.05,y1,5)]);out.append(('gold',tube(q,.075,4)))
        for y,r in((y0+1.02,.17),(y0+1.16,.12),(y1,.17),(y1-.14,.12)):x,e,dn,o=f(d,y,.20);out.append(('gold',orbat(x,(e,dn,o),(r*1.35,r*.55,r),7,5)))
        x,e,dn,o=f(d,y1+.28,.22);out.append(('gold',orbat(x,(e,dn,o),(.11,.24,.11),6,5)));out.append(('gold',orbat(f(d,y1+.62,.22)[0],(e,dn,o),(.06,.14,.06),5,4)))
    for r,z in((.5,.095),(.36,.055)):
        t=np.linspace(0,pi,17);q=np.array([f(a+w*r*cos(b),y0+1.05-.95*(r/.5)*sin(b)**(.8 if pointed else 1.),.20)[0] for b in t]);out.append(('gold',tube(q,z,5)))
    x,e,dn,o=f(a,y0+.12,.24);out.append(('gold',orbat(x,(e,dn,o),(.13,.20,.12),6,5)))
    # Tracery in the head of the bay: a four-leaved opening round a stone, and leaves that spread from both capitals.
    x,e,dn,o=f(a,y0+.98,.20);R=.27
    for b in(0,1,2,3):
        z=np.linspace(-2.2,2.2,8)+b*pi/2;m=x+(e*cos(b*pi/2)+dn*sin(b*pi/2))*R*.80;out.append(('gold',tube(m+(e*cos(z)[:,None]+dn*sin(z)[:,None])*R*.62,.036,3)))
    out+=jewel(x+o*.03,o,.115,'gold','crystal' if k%2 else 'sapphire')
    for s in(-1,1):
        x,e,dn,o=f(a+s*w*.40,y0+1.30,.17)
        for b,l in((-.55,.50),(.35,.40)):out.append(leaf(x,-e*s*cos(b)+dn*sin(b),o,l,'gold',.32))
    # A branch in silver thread with one lilac bud grows between the columns.
    if k%2==0:
        h=np.linspace(0,1,9);q=np.array([f(a+w*.05*sin(5*t),y1+.1-1.75*t,.06)[0] for t in h]);out.append(('silver',tube(q,.030,3)))
        for i in(1,3,5):
            x,e,dn,o=f(a+w*.05*sin(5*h[i]),y1+.1-1.75*h[i],.07)
            for s in(-1,1):out.append(leaf(x,e*s*.8-dn*.6,o,.40-.03*i,'lilacleaf',.36))
        x,e,dn,o=f(a+w*.05*sin(5.),y1-1.65,.10);out+=list(flower(x,o,.30,((5,1.,.92,.46,.05),(4,.55,.7,.44,.0)),'lilac','gold',k,k,1))
def arcade(grand=0):
    """The gilded arcade: a cornice, a gallery of small arches, a string course and a row of tall ones."""
    L=layers(grand);c=Cover(G,grand).add(L.s['robe']);out=[];lo,hi=-14.,222.;n=16;w=(hi-lo)/n;A=np.linspace(lo,hi,141)
    def rail(y,r,off=.18):out.append(('gold',tube(np.array([c.on(d,y,off,2)[0] for d in A]),r,6)))
    for y,r in((12.05,.13),(12.28,.07),(14.02,.12),(14.24,.07),(14.46,.10)):rail(y,r)
    for i in range(n):arch(c,lo+w*(i+.5),w*.98,14.42,17.0,out,grand,False,i)
    for i in range(2*n):
        a=lo+w*(i+.5)/2;t=np.linspace(0,pi,11);q=[c.on(a+w*.23*cos(b),13.0-.52*sin(b),.18,2)[0] for b in t];out.append(('gold',tube(np.array([c.on(a+w*.23,13.95,.18,2)[0],*q,c.on(a-w*.23,13.95,.18,2)[0]]),.06,4)));x,e,dn,o=c.on(a,12.05,.24,2);out.append(('gold',orbat(x-dn*.22,(e,dn,o),(.07,.15,.07),5,4)))
    yield from merged(out)
    # A bow of dusk satin covers the place where the arcade begins, and the cornice carries a beaded braid.
    x,e,dn,o=c.on(lo+.5,12.9,.42,2);yield from knotbow(x,(e,dn,o),1.55,.95,'dusk',((-.55,3.6,.42),(.45,4.4,.46)),.42,.12,3);yield from merged(jewel(x+o*.46,o,.24,'gold','crystal',(1,1.2),'gold')+pear(x+o*.46+dn*.34,dn,.70,.13,'crystal','gold'))
    q=np.array([c.on(d,14.34,.30,2)[0] for d in A]);yield from strung(q,.050,'crystal',4.2,4)
def chains(grand=0):
    """Gold chains with drops hang below the arcade and from the fans."""
    L=layers(grand);c=Cover(G,grand).add(L.s['robe']);out=[]
    for i in range(8):
        a=-14+i*29.5;t=np.linspace(0,1,27);q=np.array([c.on(a+29.5*z,17.2+1.5*(1-(2*z-1)**2),.22,2)[0] for z in t]);yield from strung(q,.055,'gold',2.4)
        if i:x,e,dn,o=c.on(a,17.5,.26,2);out+=[('gold',tube(np.stack([x,x+dn*1.5]),.035,4)),('crystal',orbat(x+dn*1.75,(e,dn,o),(.13,.26,.13),7,5,))]
    yield from merged(out)
def tulle(grand=0):
    """At the right hip stand fans of pleated tulle, one above another down to the hem, round a rose of gold wire and crystal."""
    L=layers(grand);c=Cover(G,grand).add(L.s['robe']);out=[]
    def fan(d,y,r,open_,turn,lift,N,mat):
        x,e,dn,o=c.on(d,y,.35+lift,3);b=np.linspace(-open_,open_,N*6+1)[None];k=np.linspace(0,1,7)[:,None];f=pleat(np.linspace(0,TAU*N,N*6+1))[None];v=dn[None,None]*cos(b+turn)[...,None]+e[None,None]*sin(b+turn)[...,None];p=x+v*(r*k*(1+.035*f))[...,None]+o*(.10+.55*k**1.4*r*.42+.26*f*k**.8-(r*k*sin(b+turn))**2/15-np.where(cos(b+turn)<0,(r*k*cos(b+turn))**2/11,0))[...,None];n=normals(p,False);n=n*(1 if (n@o).sum()>0 else -1);w=np.clip(.56+.30*f*np.ones_like(k),.05,.95);yield lit(p,mat,w,n=n);yield lit(p-n*.06,mat,w*.72,n=-n);yield cord_(p[-1]+n[-1]*.02,'silver',.035,4)
    for d,y,r,a,t,l,N,m in((-62,14.2,3.3,2.7,pi,.05,30,'duskfan'),(-62,14.7,2.5,3.14,0,.95,30,'icefan'),(-72,17.4,3.3,1.5,.1,.10,20,'icefan'),(-50,17.7,2.9,1.4,-.2,.25,18,'duskfan'),(-84,20.0,2.9,1.35,.2,.10,17,'duskfan'),(-60,20.6,2.7,1.35,0,.25,17,'icefan')):yield from fan(d,y,r,a,t,l,N,m)
    x,e,dn,o=c.on(-62,14.5,1.75,3)
    for i in range(9):
        a=TAU*i/9;v=e*cos(a)+dn*sin(a);w=np.cross(o,v);out+=list(curl(x,(v,w,o),(.25,0),0.,2.1,2.9*(1 if i%2 else -1),.065,'gold',16,5,.05));out+=list(jewel(x+v*.85+o*.10,o,.15,'gold','crystal'))
    yield from flower(x+o*.10,o,.80,((7,1.,.95,.42,.10),(6,.7,.85,.40,.04),(5,.42,.75,.34,.0)),'dusk','gold',0,5,1,4,3);yield from merged(out)
    for j,(a,l) in enumerate(((-66,20.8),(-60,22.3),(-54,20.2))):q=np.array([c.on(a-6*z*(j-1),14.6+(l-14.6)*z,1.9-1.1*z,3)[0] for z in np.linspace(0,1,13)]);yield from strung(q,.07,'gold',2.4);yield 'crystal',orb(q[-1]+[0,.28,0],[.14,.28,.14],7,5,True)
def peplum(grand=0):
    """Dusk-blue satin puffs over the top of the skirt, with a gold cord along its edge."""
    L=Layers(G,grand);L.c.add(layers(grand).s['robe']);p=L.pouf('p',(-179,179),(-179,179),[(-180,12.3),(-90,12.0),(-40,11.7),(0,12.5),(40,11.7),(90,12.0),(180,12.3)],38,.34,.30,.45,rows=15,seed=3,gap=.12,add=False,ends=(.004,.004));yield from G.lined(p,'dusk','ink',base=.55,gap=.12,up=((.10,.3),),grand=grand);n=away(p);yield from strung(p[-3]+n[-3]*.08,.07,'gold')
def bodice():
    """Black velvet drawn to a point, with gold leaves down the front."""
    yield from corset(neck,'velvet',1.35,shaded=panels(.50));yield from boning(neck,'gold',r=.03);yield from laced(neck,'gold',placket='dusk');out=[]
    for s in(-1,1):yield from spray(onb,s*58,9.0,-pi/2-s*.10,4.6,-s*.35,'silver','lilacleaf','lilac','gold',.42,seed=4+s,r=.030,off=.17);yield from spray(onb,180-s*36,9.0,-pi/2-s*.10,4.8,s*.40,'silver','lilacleaf','lilac','gold',.42,seed=9+s,r=.030,off=.17)
    yield from flossing(onb,[(s*d,9.0,-1) for s in(-1,1) for d in(20,39,62,122)],'gold',.36)
    for i,y in enumerate(np.linspace(4.2,10.2,7)):
        c=onbod(0.,y,.22);o=np.array([0,-.03,-1.])
        for s in(-1,1):out.append(leaf(c,unit(np.array([s*.9,.55,0])),o,.80-.05*i,'gold',.30));out+=list(curl(c,(np.array([s*1.,0,0]),np.array([0,1.,0]),o),(.1,0),-.5,.9-.05*i,2.6*(1 if i%2 else -1),.040,'gold',12,4,.03))
        out+=list(jewel(c+o*.05,o,.14,'gold','crystal'))
    yield from merged(out)
def collar():
    """Folds of dusk satin lie off the shoulders, held in front by a gold clasp with chains."""
    S=[(4.5,2.25,.22,1.75,1.5),(5.5,2.75,.70,2.6,2.2),(5.9,3.0,.95,3.55,3.1)]
    yield from bertha(S,'dusk',0,0,9,rows=17,cols=121,v=None);p,n=bertha.p,bertha.n;yield from trim_(np.stack([p[-1]+n[-1]*.03+np.array([0,1.,0])*z+n[-1]*z*.25 for z in np.linspace(-.1,.95,5)]),'lace',2.8,np.broadcast_to(n[-1],(5,)+n[-1].shape));c=np.array([0,3.0,-3.5]);o=np.array([0,-.1,-1.]);out=[]
    for s in(-1,1):
        for a,l,t in((-.5,1.6,2.6),(.2,1.8,-2.6),(.8,1.4,2.7)):out+=list(curl(c,(np.array([s*1.,0,0]),np.array([0,1.,0]),o),(.15,0),a,l,t,.06,'gold',16,5,.05))
        z=np.linspace(0,1,21);yield from strung(np.stack([s*(.3+3.4*z),2.95+1.5*sin(pi*z)-.9*z,-3.5+.9*z**2],-1),.06,'gold',2.4)
    out+=list(jewel(c+o*.10,o,.32,'gold','crystal',(1,1.2),'gold'))+pear(c+o*.14+[0,.42,0],[0,1.,0],.8,.15,'crystal','gold')
    for s in(-1,1):out+=[leaf(c+[s*.30,0,-.02],[s,z,0],o,.75,'gold',.32) for z in(-.45,.45)]
    yield from merged(out);yield from strung(p[-1]+n[-1]*.06,.055,'gold',2.6,4)
def sleeve(side=1):
    """Close velvet sleeves with gold buttons, open below the elbow over a fall of ice-blue tulle."""
    yield from slim(side,'velvet',9.3,.14,y0=2.6);out=[]
    for y in np.linspace(5.4,8.9,7):c=armat(side,np.array(pi/2),np.array(y),np.array(.20));out.append(('gold',orb(c,[.10]*3,7,5)))
    yield from merged(out);q=armat(side,np.linspace(0,TAU,61),np.full(61,9.2),np.full(61,.18));o=unit((q-[5.95*side,0,0])*[1,0,1]);yield from frilled(q,o*.55+[0,1.,0],'icefan',.95,15,.15,5,.58);yield from strung(q+o*.05,.09,'gold',2.2);yield cord_(frilled.p[-1],'silver',.026,3);a=np.linspace(0,TAU,61);q=armat(side,a,8.72+0*a,.20);yield from gimp(q,unit((q-[5.95*side,0,0])*[1,0,1]),'gold',.13,.80,.032,'crystal')
    P=Patch(armat(side,np.linspace(pi/2-1.1,pi/2+1.1,17)[None],np.linspace(5.2,8.5,9)[:,None],.15),outwards(armat(side,np.linspace(pi/2-1.1,pi/2+1.1,17)[None],np.linspace(5.2,8.5,9)[:,None],.15),False,(5.95*side,0)));out=[]
    for s in(-1,1):
        for v,b,l,t in((1.4,-.9,2.5,2.4),(.2,-1.2,2.0,2.5)):m_,(x,y)=P.scroll(P.long/2,v,(b if s>0 else pi-b),l,s*t,.036,'gold',14,3,.04);out.append(m_);f=P.axes(x,y)[2];out+=jewel(P.at(x,y,.05),f,.07,'gold','crystal')
        e,w,f=P.axes(P.long/2,.2)
        for v,z in((1.3,.62),(.1,.52),(-.9,.42)):out.append(pad(P.at(P.long/2,v,.04),e*s*.7-w*.7,f,z,'lilacleaf'))
    yield from merged(out)
def necklace():
    yield from choker('velvet',-.05,.55,.12,'gold');out=[]
    for i,a in enumerate(np.linspace(-.13,.13,9)):c,o=throat(a,.78,.18);l=.35+.5*bell(TAU*a,.35);out+=[('gold',tube(np.stack([c-[0,.25,0],c+[0,l,0]]),.03,4)),('crystal',orb(c+[0,l+.15,-.02],[.10,.18,.09],6,5,True))]
    yield from merged(out)
def earrings():
    for s in(-1,1):yield from chandelier(s,((.45,.0,1),(1.0,.18,2),(1.7,.0,1)),'gold','crystal')
K=Hat((.15,-8.75,.35),(.22,-1,-.16),1.03)
def hat():
    """A wide brim of black straw under pointed lace, turned up on one side, with dusk flowers and strings of crystal."""
    a=np.linspace(0,TAU,97)[None];k=np.linspace(0,1,13)[:,None];R=4.35+(4.6+.35*cos(a))*k;H=.05+.25*k+1.1*k**2*np.clip(sin(a+.4),0,1)**2-.35*k**1.6*(1+cos(a))*.5+.12*sin(4*a)*k**2;p=K.at(a,R,H);n=normals(p,True);n=n*(1 if (n@K.up).sum()>0 else -1);yield lit(p,'satin',np.clip(.46+.12*sin(3*a+1)*k,.05,.95),n=n,closed=True);yield lit(p-n*.10,'dusk',np.clip(.5+.25*pleat(40*a)*k**.5,.05,.95),n=-n,closed=True)
    e=p[-1];o=unit(e-K.at(a[0],R[-1]-1,H[-1]));q=np.stack([e+(o*z-K.up*.12*z) for z in np.linspace(-.25,1.45,5)]);yield from trim_(q,'point',3.2,np.broadcast_to(n[-1],q.shape));yield from strung(e+n[-1]*.04,.075,'gold',2.2);m=6;yield cord_(p[m]+n[m]*.04,'gold',.05,5,closed=True)
    yield K.turned(((4.40,.0),(4.35,.9),(4.15,2.1),(3.75,2.75),(2.6,3.05),(.02,3.1)),'velvet');yield 'gold',tube(K.at(a[0],4.48,.45+0*a[0]),.10,6,closed=True);yield K.turned(((4.52,.15),(4.55,.5),(4.52,.95)),'dusk');out=[];q=K.at(a[0],4.60,.72+0*a[0]);yield from gimp(q,unit(q-K.at(a[0],4.0,.72+0*a[0])),'gold',.15,.95,.036,'crystal')
    for i,(b,r,h,s,m) in enumerate(((1.15,4.9,1.0,1.35,'dusk'),(.72,5.0,.75,1.05,'lilac'),(1.62,5.1,.85,1.10,'lilac'),(1.2,4.6,2.1,.95,'lilac'),(.35,5.0,.55,.75,'dusk'),(2.05,5.0,.6,.75,'dusk'))):
        c=K.at(b,r,h);u=unit(K.out(b)*.8+K.up*.6);yield from flower(c,u,s,((7,1.,.95,.42,.10),(6,.7,.85,.40,.04),(5,.42,.75,.34,.0)),m,'gold',i,30+i,1,4,3)
        for z in(-1,1):v=unit(np.cross(u,K.up))*z;out.append(leaf(c-u*.2,unit(v+K.up*.35),u,1.5*s,'lilacleaf',.32));out+=list(curl(c-u*.1,(v,K.up,u),(.3,0),.3,1.9*s,2.4*z,.05,'gold',14,4,.04))
    for j,(b,l) in enumerate(((1.35,5.2),(1.55,6.4),(1.78,4.4))):c=K.at(b,8.6,1.0);z=np.linspace(0,1,17);yield from strung(np.stack([c[0]+.1*sin(4*z+j),c[1]+l*z,c[2]+0*z],-1),.075,'crystal');yield 'crystal',orb(c+[0,l+.25,0],[.14,.28,.14],7,5,True)
    yield from merged(out)
parts=dict(skin=bare_skin,under=under,skirt=skirt,robe=robe,arcade=arcade,chains=chains,tulle=tulle,peplum=peplum,bodice=bodice,collar=collar,sleeve=sleeve,necklace=necklace,earrings=earrings,hat=hat)
parts=shared(parts,dict(ink=('cloths',0),black=('cloths',1),satin=('cloths',2),dusk=('cloths',3),lilac=('silks',0),lilacleaf=('silks',1),icefan=('silks',2),duskfan=('silks',3),gold=('trims',0),metal=('trims',0),silver=('trims',1),crystal=('trims',2),sapphire=('trims',3)))
