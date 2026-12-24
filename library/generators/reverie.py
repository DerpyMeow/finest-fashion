"""Porcelain Reverie (Rudbeckia). Powder blue satin under gathered ivory lace, garlands of small flowers, a full bustle and a tapering train."""
from .tailor import *
from . import couturiere as rc,court
from .accused import strand
from .empress import skin as bare_skin

G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.45,2.42,2.60],[10.4,4.10,2.80,3.55],[11.3,5.15,3.45,4.90],[12.4,6.50,4.25,6.05],[13.8,8.10,5.20,7.00],[15.6,9.60,6.35,7.95],[17.8,10.95,7.50,9.05],[20.2,12.15,8.55,10.30],[22.2,12.95,9.20,11.20],[23.8,13.45,9.60,11.80]],tail=(.8,8.6),wide=(.55,.25,.4))
FLOWERS=(('ivorybloom',.92,PEONY),('bluebloom',.70,BUD),('blushbloom',.62,BUD),('ivorybloom',.62,DAISY),('bluebloom',.86,PEONY),('ivorybloom',.52,BUD))

# ---------------------------------------------------------------- bodice
def neckline(turn):
    a=TAU*np.asarray(turn);return 2.66+.34*bell(sin(a),.16)*(cos(a)>0)-.16*bell(abs(sin(a))-.55,.30)*(cos(a)>0)+.60*ease((.1-cos(a))/1.1)
def bodice():
    y=np.linspace(0,1,18)[:,None]
    for k in (0,1):
        turn=np.linspace(-.25,.25,49)+.5*k;top=neckline(turn);low=9.5+.75*bell(TAU*turn,.32)*(k==0);h=top+(low-top)*y;m=grid(torso(turn[None],np.minimum(h,9.9),.13+.30*np.clip((h-9.2)/.8,0,1)));yield 'bodice',m
    turn=np.linspace(0,1,97);top=neckline(turn)
    for s in (-1,1):
        for q0,w in ((.050,.020),(.108,.056),(.172,.122)):
            t=np.linspace(0,1,17);y0=neckline(np.array(s*q0))+.2;yield 'silver',tube(torso(s*(q0+(w-q0)*t**.8),y0+(9.55-y0)*t,.155),.030,4)
    # Fine lace stands along the edge, behind the flowers.
    z=np.linspace(0,1,4)[:,None];ph=TAU*(23*turn+.8*sin(TAU*2*turn));yield from strip(torso(turn[None],top[None]-.42*(1-z)+1.15*z**1.0*.9,.17+.10*z+.10*z*sin(ph)[None]),'edge',6.,v=(.15,1));yield 'satin',uv(tube(torso(turn,top-.02,.19),.085,6),None,(.6,.95))
def posy():
    """Small clusters follow the neckline. They are thickest at the middle and thin out towards the arms."""
    rng=np.random.default_rng(4)
    for i,(t,dy,z,m,ring) in enumerate(((0,.55,.78,'ivorybloom',PEONY),(-.034,.22,.62,'bluebloom',PEONY),(.036,.30,.60,'blushbloom',PEONY),(.004,1.25,.54,'bluebloom',BUD),(-.030,.98,.44,'blushbloom',BUD),(.034,1.08,.46,'ivorybloom',BUD),(.010,1.92,.34,'ivorybloom',BUD),(-.070,.18,.50,'ivorybloom',BUD),(.074,.22,.52,'ivorybloom',BUD),(-.104,.10,.46,'bluebloom',BUD),(.108,.12,.44,'blushbloom',BUD),(-.140,.10,.44,'ivorybloom',BUD),(.144,.10,.46,'bluebloom',BUD),(-.178,.08,.38,'blushbloom',BUD),(.182,.08,.36,'ivorybloom',BUD))):
        c=torso(t,neckline(t)+dy,.30);o=unit(torso(t,neckline(t)+dy,1)-torso(t,neckline(t)+dy,.1)+[0,-.12,0]);yield from flower(c,o,z,ring,m,'silver',i,30+i,3 if z>.5 else 1,cols=3)
        e=unit(np.cross([0,1.,0],o))
        for k in (0,1):b=rng.uniform(-.6,1.)+pi*k;yield leaf(c-o*.08,e*cos(b)+np.array([0,1,0])*abs(sin(b))*.8,o,.85*z+.35,'ivorybloom',.26)
def necklace():
    a=np.linspace(0,TAU,57);p,_=band('pearl',.36,.40,.12,wave=.10);yield beads(p[0],57,.085,'pearl')
    t=np.linspace(-.105,.105,31);y=1.02+.62*(1-(t/.105)**2)**1.0;yield beads(torso(t,y,.17),33,.070,'pearl')
    for i,(q,z,m) in enumerate(((0,.42,'ivorybloom'),(-.036,.30,'bluebloom'),(.036,.30,'bluebloom'),(-.066,.22,'ivorybloom'),(.066,.22,'ivorybloom'))):h=1.02+.62*(1-(q/.105)**2);c=torso(q,h+.05,.20);yield from flower(c,[0,-.12,-1],z,BUD,m,'silver',i,i,1,cols=3)
    yield drop(torso(0,2.22,.30),.17,'pearl')
def earrings():
    for s in (-1,1):c=np.array([s*4.16,-1.80,-2.35]);yield from flower(c,[s,0,-.4],.27,BUD,'ivorybloom','silver',0,5,1,cols=3);yield beads([c+[s*.05,.2,0],c+[s*.05,.60,0]],4,.05,'silver');yield drop(c+[s*.05,.82,0],.16,'pearl')

# ---------------------------------------------------------------- arms
def sleeve(side=1):
    """Lace falls in three lengths from a gathered band below the bare shoulder. It hangs, it is never blown up."""
    yield from cuff(side,2.62,((4.55,1.50,7),(3.20,1.22,8),(1.85,.92,9)),'lace','veilcloth',11+side,lean=.42)
    a=np.linspace(0,TAU,41);r=[np.interp(2.6,ARM[:,0],ARM[:,i])+.20 for i in (1,2)];yield 'satin',uv(tube(np.stack([5.95*side+r[0]*around(sin(a)),2.56-.12*side*sin(a),-r[1]*around(cos(a))],-1),.15,6,closed=True),None,(.45,.9))
    f=unit([side*.62,-.12,-.80])
    for i,(x,y,z,s,m) in enumerate(((1.05,2.62,-1.42,.56,'ivorybloom'),(.35,2.70,-1.72,.42,'bluebloom'),(1.55,2.58,-.80,.42,'blushbloom'))):c=np.array([5.95*side+side*x,y,z]);yield from flower(c,f,s,PEONY if s>.5 else BUD,m,'silver',i,6+i,2,cols=3);yield leaf(c,[side*(.8-i),.5,0],f,.75,'ivorybloom')
def hands(side=1):yield from gloves(side,8.35,'glove');yield from cuff(side,8.42,((.85,.30,8),),'edge',None,9+side,lean=.15)

# ---------------------------------------------------------------- skirt
def under(grand=0):yield from G.under('satin',grand,.40)
def base(grand):
    p,_=G.fall(-181,181,9.72,23.52,16,.56,.30,181,14,5,grand,(.004,.004),.14,.62,.06,rise=.9);return p
def skirt(grand=0):
    """The blue foundation is one unbroken cloth. Its lowest flounce and the lace on it run all the way round."""
    p=base(grand);yield from G.lined(p,'satin',base=.58,up=((.08,.4),),grand=grand)
    c=Cover(G,grand).add(p);yield from flounced(G,c,[(-180,20.7),(-90,20.9),(-30,20.4),(40,21.0),(110,20.7),(180,20.7)],2.55,34,-180,180,'satin','lace',8.,1.0,depth=.30,flare=.35,cols=221,rows=5,seed=6,ends=(0,0),wave=0)
TIERS=(([(-118,18.0),(-70,18.7),(-20,17.5),(25,18.6),(60,19.9)],2.6,20,(-118,-84,-46,-14,24,60)),([(-122,15.6),(-78,16.3),(-34,14.6),(8,16.0),(40,17.9)],2.7,17,(-122,-92,-60,-22,10,40)),([(-120,13.2),(-82,14.0),(-46,12.2),(-12,13.4),(18,15.7)],2.7,14,(-120,-86,-50,-16,18)))
def tiers(grand=0):
    """Descending tiers on the wearer's right and front. Each is pinned up at uneven places and sags between them."""
    c=Cover(G,grand).add(base(grand))
    for i,(L,dr,n,A) in enumerate(TIERS):yield from flounced(G,c,festoon(L,A,.75),dr-.55,n,L[0][0],L[-1][0],'satin','lace',7.6,1.25,depth=.34,flare=.42,cols=n*6+1,rows=5,seed=20+i,v=(.05,1),ends=(.05,.06),base=.60)
    # Airy lace is caught up at the waist and falls over the tiers in one uneven point.
    yield from laceswag(G,c,-78,22,9.62,[(-78,13.6),(-56,15.1),(-30,12.9),(-6,14.3),(10,12.6),(22,11.2)],[(-66,9.5,6),(14,9.4,6),(-20,9.2,4)],.35,.24,79,11,31,'lace',9.)
    # Four short lengths tumble from the left hip, each out from under the one above.
    for i,(y,l,lo,hi,n) in enumerate(((19.6,3.3,34,98,11),(17.1,3.5,30,92,10),(14.4,3.6,32,94,9),(11.6,3.7,28,88,8))):yield from lacetier(G,c,festoon([(lo,y+.9),((lo+hi)/2,y-.3),(hi,y+.7)],(lo,lo+.42*(hi-lo),hi),.7),[(lo,l*.75),(lo+.35*(hi-lo),l),(lo+.7*(hi-lo),l*.85),(hi,l*.65)],n,lo,hi,'lace',8.5,'satin',depth=.36,flare=.50,cols=n*6+1,rows=6,seed=35+i)
def bustle(grand=0):
    """Satin is drawn up behind both hips. Two full lengths overlap, and the lower one runs out over the train."""
    c=Cover(G,grand).add(base(grand))
    p,_=G.fall(100,262,11.0,[(100,19.6),(128,21.6),(158,22.9),(190,23.3),(222,22.6),(246,21.0),(262,18.9)],10,.85,.70,113,17,40,grand,(.07,.07),.45,.5,.35,rise=.35);p=shift(p,np.maximum(0,c.at(p,2)+.12-G.land(p,grand)));yield from G.lined(p,'satin','veilcloth',base=.58,up=((.08,.35),(.2,.6)),grand=grand)
    yield from hemlace(G,c,p,'lace',9.,1.1);c.add(p)
    for lo,hi,L,hips,l,d,s,m in ((84,276,[(84,14.4),(108,16.2),(140,17.7),(176,18.5),(212,17.9),(250,16.0),(276,13.9)],[(100,10.9,11),(262,10.6,11),(182,9.4,12)],1.65,1.25,44,'satin'),(98,264,[(98,12.0),(120,13.6),(150,14.8),(184,15.3),(220,14.6),(246,13.2),(264,11.6)],[(108,9.7,11),(256,9.7,11),(182,9.2,12)],1.75,.85,45,'satin')):
        p,_=G.swag(lo,hi,9.62,L,hips,l,d,109,15,s,grand,1.15,(.05,.05),.08,tuck=.9,rest=1.6);p=shift(p,np.maximum(0,c.at(p,1)+.10-G.land(p,grand))*np.linspace(0,1,15)[:,None]**.5);yield from G.lined(p,m,'veilcloth',base=.58,grand=grand,gap=.30)
        yield from hemlace(G,c,p,'lace',7.6,1.25);c.add(p)
def garlands(grand=0):
    c=Cover(G,grand).add(*sheets(grand))
    yield from garland(c,[(58,10.3),(46,12.0),(26,13.8),(6,15.9),(-4,18.2),(10,20.4),(34,21.6)],20,FLOWERS,'ivorybloom','silver',.60,50,.18,(1.05,.92),1.15)
    yield from garland(c,[(118,11.0),(132,13.2),(140,15.6),(150,18.0),(164,20.4),(182,22.4)] if grand else [(118,11.0),(132,13.4),(142,16.2),(150,19.0),(160,21.8)],23 if grand else 18,FLOWERS,'ivorybloom','silver',.70,60,.18,(1.15,.90),1.2)
    yield from garland(c,[(-64,10.2),(-72,12.0),(-84,13.8),(-98,15.2)],9,FLOWERS,'ivorybloom','silver',.45,70,.16,(.95,.70),1.0)
    yield from scatter(c,((-40,17.0),(-62,19.3),(-20,19.6),(-90,17.5),(74,15.0),(88,18.6),(30,17.6),(206,17.0),(224,20.0),(200,20.6),(236,16.4),(170,15.6)),('ivorybloom','bluebloom','blushbloom'),'silver',.46,BUD,80,.10,2,'ivorybloom')
def sheets(grand,_c={}):
    """Everything the flowers rest on. Built once for each length."""
    if grand not in _c:_c[grand]=[np.concatenate([m.vertices[:,:3]]).reshape(1,-1,3) for f in (tiers,bustle) for k,m in f(grand)]
    return _c[grand]
def hipbow(grand=0):
    c=Cover(G,grand).add(*sheets(grand))
    for a,y,w,s in ((116,10.9,2.9,1),(-112,10.7,2.3,2)):
        q,e,d,o=c.on(a,y,.35);o=unit(unit(o*[1,0,1])+[0,-.2,0]);e=unit(e-o*(e@o));d=np.cross(o,e);d=d*np.sign(d[1]);yield from bigbow(q+o*.1,(e,d,o),w,w*.40,'satin',.5,(-.30,-.55),(.8,.6),s,None,.10,.35,flap=((w*.55,w*.25,.25),),n=19,rows=9)
def footwear():return shoes('satin','silver','gem')

# ---------------------------------------------------------------- hair
def crown():
    """Hair is rolled off the brow and pinned at the crown in curls. The lengths stay loose below."""
    yield from recolor(combed(),GOLDEN);yield from lean(rc.sweep())
    # A plait runs from ear to ear over the back. The loose lengths leave from under it.
    t=np.linspace(-1,1,13);yield from braid(onhead(np.stack([4.5*sin(t*1.85),-6.35-.55*cos(t*pi/2*.9)-.35*abs(t)**2,.2-4.6*cos(t*1.85)*-1],1),.42),.92,('honey','flax','honey'),8,n=84)
    for k in (-1,1):yield from braid(onhead(np.array([[k*1.0,-8.9,-1.9],[k*2.7,-8.55,-1.1],[k*3.8,-7.7,.2],[k*3.9,-7.0,1.8],[k*3.2,-6.8,3.2]]),.34),.56,('flax','honey','honey'),5,n=40,sides=6)
def lengths():
    """Curls of different weight and length leave the pinned crown. Between them lies a smooth layer, so the back never shows a gap."""
    for i in range(7):
        x=(i-3)*1.18;q=np.array([[x*.85,-5.6,3.9],[x*.98,-3.2,4.4],[x*1.05,-.8,4.15],[x*1.06+.2*sin(i*2),1.4,4.05],[x*.98,3.4+.7*cos(i*2.1),4.35]]);q[:2]=onhead(q[:2],.10);yield 'flax',lock(q,[.5,.95,1.0,.85,.10],20,[1,0,0],.34,0,7)
    for i,(x,z,y0,y1,r,k) in enumerate(((-4.15,2.6,.9,6.4,.76,4.8),(-2.35,4.3,1.6,9.8,.88,5.8),(-.55,4.75,1.0,7.6,.80,4.8),(1.25,4.7,1.7,10.2,.90,6.0),(3.3,3.7,1.2,8.6,.82,5.2),(4.5,1.6,.5,4.8,.62,4.2))):
        w=.35*sin(i*1.7);a=np.array([[x*.82,-6.2,z],[x*.95,-4.4,z*1.05]]);a=onhead(a,.18);yield from ringlet([*a,[x*1.02+w*.4,-1.4,max(z,2.)+.25],[x*1.03+w,y0,z+.20],[x*1.08-w,(y0+y1)/2,z+.50],[x*1.05+w*.8,y1-1.0,z+.85],[x*1.03,y1,z+.95]],[.30,r*.66,r*.92,r*1.04,r*1.04,r*.72,.07],k*(-1 if i%2 else 1),'honey' if i%3 else 'flax',42,12,1,.40,i)
    for i,(x,z,y1,w) in enumerate(((-4.6,1.4,4.6,.62),(-3.35,3.75,8.3,.78),(-1.45,4.85,8.9,.72),(.35,5.05,9.2,.74),(2.35,4.65,7.3,.72),(4.05,2.9,7.0,.70),(-2.6,5.0,6.4,.42),(1.9,5.25,6.1,.40))):
        a=onhead(np.array([[x*.84,-6.3,z],[x*.95,-4.2,z*1.05]]),.22);yield from waved([*a,[x*1.02,-1.2,max(z,2.2)+.2],[x*1.05,(y1-1)/2,z+.35],[x*1.04,y1,z+.95]],w,'honey' if i%2 else 'flax',.34,2.3+.3*(i%3),i*1.9)
def curls():return rc.parts['curls']()
def pins(raised=1):
    """Flowers pinned through the crown, from the left temple over the back."""
    H=((3.3,-7.9,-2.5,.86,'ivorybloom',PEONY),(4.05,-7.0,-1.5,.66,'bluebloom',PEONY),(2.3,-8.75,-2.2,.60,'blushbloom',BUD),(4.35,-6.0,-.6,.62,'ivorybloom',BUD),(3.7,-7.9,-.6,.56,'bluebloom',BUD),(1.1,-9.15,-1.9,.50,'ivorybloom',BUD),(-.4,-9.2,-1.9,.46,'bluebloom',BUD),(-1.8,-8.95,-1.9,.48,'ivorybloom',BUD),(-3.1,-8.2,-1.8,.46,'blushbloom',BUD)) if raised else ((3.9,-7.2,-2.2,.86,'ivorybloom',PEONY),(4.35,-6.1,-1.6,.64,'bluebloom',PEONY),(3.4,-8.2,-1.9,.56,'blushbloom',BUD),(4.4,-5.1,-1.2,.50,'ivorybloom',BUD))
    for i,(x,y,z,s,m,k) in enumerate(H):
        p=onhead(np.array([[x,y,z]]),.62 if raised else .55)[0];o=unit(p-[0,-4.6,.3]);yield from flower(p,o,s,k,m,'silver',i,60+i,3,cols=3);e=unit(np.cross(o,[0,0,1.]))
        for b in (0,2.4):yield leaf(p-o*.05,e*cos(b+i)+np.cross(o,e)*sin(b+i),o,.62+.4*s,'ivorybloom',.27)
    if raised:
        for i,(x,y,z,s,m) in enumerate(((-2.2,-3.2,5.0,.46,'ivorybloom'),(1.6,-1.9,5.55,.42,'bluebloom'),(3.4,-.4,4.5,.40,'ivorybloom'),(-3.6,-.2,4.6,.38,'blushbloom'))):yield from flower([x,y,z],[x*.12,-.15,1],s,BUD,m,'silver',i,80+i,1,cols=3)
def stole():return wrap('wrap','silver',1.10,.2)
def leafs():return fan('fan','silver','silver')
def grip():return handle('silver','gem','satin')
parts=dict(skin=bare_skin,bodice=bodice,posy=posy,necklace=necklace,earrings=earrings,shoulder=shoulder,bare=bare,sleeve=sleeve,glove=hands,under=under,skirt=skirt,tiers=tiers,bustle=bustle,garlands=garlands,hipbow=hipbow,shoes=footwear,crown=crown,lengths=lengths,curls=curls,pins=pins,stole=stole,fan=leafs,handle=grip)
parts=shared(parts,dict(veilcloth=('cloths',0),glove=('cloths',1),blush=('cloths',2),edge=('laces',0),silver=('trims',0),pearl=('trims',1),gem=('trims',2),ivorybloom=('petals',0),bluebloom=('petals',1),blushbloom=('petals',2)))
