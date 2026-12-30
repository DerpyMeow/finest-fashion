"""Midnight Rosarium (Penelope). Petrol velvet and slate satin caught up at uneven hip points, roses that wind from the waist to the train, black ruffles below."""
from .tailor import *
from .empress import skin as bare_skin

G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.45,2.40,2.55],[10.4,4.05,2.74,3.35],[11.3,4.95,3.30,4.45],[12.4,6.05,4.00,5.45],[13.8,7.35,4.85,6.40],[15.6,8.65,5.95,7.45],[17.8,9.95,7.10,8.70],[20.2,11.15,8.20,10.05],[22.2,12.05,8.95,11.10],[23.8,12.60,9.40,11.80]],tail=(.9,9.2),wide=(.45,.2,.4))
THORN=(('wine',1.12,ROSE),('garnet',.80,ROSE),('wine',.62,BUD),('garnet',1.0,ROSE),('wine',.78,ROSE),('garnet',.52,BUD))

# ---------------------------------------------------------------- bodice
def neckline(turn):
    a=TAU*np.asarray(turn);return 2.70+.50*bell(sin(a),.17)*(cos(a)>0)-.24*bell(abs(sin(a))-.55,.28)*(cos(a)>0)+.62*ease((.1-cos(a))/1.1)
def bodice():
    yield from corset(neckline,'velvet',1.15,shaded=panels(.50));yield from edging(neckline,'velvet',.09);yield from boning(neckline,'bronze',r=.024)
    # Stitched roses follow the edge and run down the middle seam into the point.
    turn=np.linspace(-.235,.235,71);top=neckline(turn);z=np.linspace(0,1,6)[:,None];yield from strip(torso(turn[None],top[None]+.02+2.1*z*(1-.45*(abs(turn)/.235))[None],.165),'briar',8.6,v=(.02,.62))
    y=np.linspace(3.5,10.1,31);w=np.interp(y,[3.5,5,8,10.1],[.050,.040,.024,.010])
    for s in (-1,1):q=np.stack([torso(s*w*k+0*y,np.minimum(y,9.9),.17+.30*np.clip((y-9.2)/.8,0,1))+np.c_[0*y,np.maximum(0,y-9.9),0*y] for k in (0,.35,.7,1.05,1.5)]);yield from strip(q,'briar',6.8,reverse=s>0,v=(.10,.66))
def posy():
    """Small folded roses where the embroidery is thickest, and two on the wearer's left shoulder."""
    for i,(t,dy,z,m) in enumerate(((.004,.40,.60,'wine'),(-.036,.10,.46,'garnet'),(.042,.12,.50,'garnet'),(-.012,1.35,.40,'garnet'),(.016,2.25,.32,'wine'),(-.082,.06,.38,'wine'),(.090,.06,.40,'wine'),(.004,3.3,.25,'garnet'))):
        c=torso(t,neckline(t)+dy,.24);o=unit(c*[1,0,1]+[0,-.3,0]);yield from flower(c,o,z,ROSE if z>.45 else BUD,m,'bronze',i,i,1,cols=3)
        for b in (.4+i,2.6+i):yield leaf(c-o*.06,[cos(b),sin(b)*.8,0],o,.55+.5*z,'wine',.27)
def necklace():
    p,m=band('jet',.10,.34,.09,wave=.05);yield m;yield beads(p[-1],57,.045,'bronze')
    c=torso(0,1.02,.16);yield from jewel(c+[0,-.12,-.05],[0,-.12,-1],.21,'bronze','garnetgem',(1,1.25));yield drop(c+[0,.42,-.06],.15,'garnetgem')
    for s in (-1,1):q=torso(s*np.linspace(.012,.075,9),.62+.42*(1-np.linspace(0,1,9))**2,.15);yield beads(q,11,.045,'jet');yield drop(torso(s*.040,1.05,.16),.10,'garnetgem')
def earrings():
    for s in (-1,1):c=np.array([s*4.16,-1.78,-2.35]);yield 'bronze',orb(c,[.11,.16,.16],8,5);yield 'garnetgem',orb(c+[s*.09,0,0],[.07,.10,.10],7,5,True);yield beads([c+[s*.03,.2,0],c+[s*.03,.55,0]],4,.04,'bronze');yield drop(c+[s*.03,.78,0],.17,'garnetgem')

# ---------------------------------------------------------------- arms
def sleeve(side=1):
    """Five gathered rosettes of petrol and slate satin lie against the upper arm. They overlap like tiles and leave the shoulder free."""
    yield armring(side,2.62,'velvet',.16,.18,-.16);yield from cloth_cuff(side,2.62,((1.75,.42,9),),'velvet','jet',4+side,41,.1)
    for i,(d,y,z,m) in enumerate(((92,3.05,1.10,'velvet'),(32,2.95,.98,'slate'),(150,3.05,.98,'slate'),(62,4.10,.92,'slate'),(122,4.15,.92,'velvet'),(4,3.75,.78,'velvet'),(178,3.95,.76,'velvet'))):
        c,o=onarm(side,d,y,.12);yield from rosette(c,o+[0,-.22,0],z,m,2.5,10*i+side,44,4,'jet')
    if side>0:
        for d,y,z,m in ((18,2.10,.78,'wine'),(58,1.98,.62,'garnet'),(-16,2.35,.50,'wine')):
            c,o=onarm(side,d,y,.35);yield from flower(c,o+[0,-.7,0],z,ROSE,m,'bronze',d,int(d+40),1,cols=3);yield leaf(c-[0,-.1,0],[cos(d),.3,sin(d)],o+[0,-.5,0],.95,'wine',.28)
    else:
        c,o=onarm(side,22,2.35,.30);yield from flower(c,o+[0,-.4,0],.50,ROSE,'garnet','bronze',1,3,1,cols=3);yield leaf(c,[.4,.6,0],o,.8,'wine')
def hands(side=1):yield from gloves(side,6.4,'glove');yield armring(side,6.42,'jet',.05,.09)

# ---------------------------------------------------------------- skirt
def under(grand=0):yield from G.under('jet',grand,.30)
def ruffles(grand=0):
    """Black underskirt. Loose rows of torn-edged silk, uneven in length, show below the drapes."""
    c=Cover(G,grand)
    for i,(y,d,n,l) in enumerate(((20.9,2.75,30,.42),(18.9,2.7,27,.40),(17.0,2.6,22,.38))):
        lo,hi=(-180,180) if i==0 else (-118,112);yield from flounced(G,c,[(-180,y),(-60,y+.25),(20,y-.25),(100,y+.2),(180,y)],d,n,lo,hi,'jet','lace' if i==0 else None,7.,.7,depth=.36,flare=l,cols=n*5+1,rows=5,seed=3+i,ends=(0,0) if i==0 else (.04,.04),wave=0,base=.54,v=(.1,1))
def base(grand,_c={}):
    if grand not in _c:_c[grand]=[m.vertices[:,:3].reshape(1,-1,3) for k,m in ruffles(grand)]
    return Cover(G,grand).add(*_c[grand])
def trainsheet(grand):
    p,_=G.fall(72,288,9.70,[(72,20.0),(92,22.2),(120,23.2),(150,23.5),(180,23.56),(210,23.5),(240,23.2),(268,22.2),(288,20.0)],13,.74,.62,153,19,8,grand,(.05,.05),.38,.6,.30,rise=.85);return shift(p,np.maximum(0,base(grand).at(p,2)+.10-G.land(p,grand))*np.linspace(0,1,19)[:,None]**.7)
def train(grand=0):
    """The petrol velvet back. Its folds leave the waist close together and part on the floor. Thorns and roses border the whole edge."""
    p=trainsheet(grand);yield from G.lined(p,'velvet','jet',base=.52,up=((.08,.35),(.20,.7)),grand=grand);yield from stitched(p,'tonal',(3,15),(6,147),.03,(0,1),width=11.)
    yield from stitched(p,'briar',(13,19),(3,150),.05,(.70,.02),width=10.)
    c=Cover(G,grand).add(p);yield from hemlace(G,c,p,'lace',8.,.8)
PINS=dict(right=(-74,11.6),left=(52,10.9))
def drapesheets(grand,_c={}):
    """Slate satin is drawn to two hip points of different height. The long folds cross the front on the slant."""
    if grand in _c:return _c[grand]
    c=base(grand).add(trainsheet(grand));out=[]
    for lo,hi,L,hips,l,d,cols,rows,s in ((34,112,[(34,14.8),(46,17.9),(62,21.3),(80,21.9),(98,20.4),(112,17.8)],[(52,10.6,13),(100,10.4,8),(38,10.0,5)],.75,1.15,73,25,21),
                                       (-112,48,[(-112,18.2),(-92,21.0),(-70,21.9),(-48,20.6),(-26,17.9),(-4,15.6),(18,13.9),(36,12.7),(48,11.6)],[(-74,11.2,16),(44,9.9,12),(-104,10.4,7)],1.0,1.7,145,25,22),
                                       (-86,42,[(-86,14.2),(-70,15.1),(-46,15.7),(-20,14.4),(6,12.9),(26,11.7),(42,10.9)],[(-74,10.6,16),(38,9.7,14)],1.35,1.35,105,13,23)):
        p,_=G.swag(lo,hi,9.62,L,hips,l,d,cols,rows,s,grand,.80,(.05,.05),.10,tuck=.75,rest=.85);p=shift(p,np.maximum(0,c.at(p,3)+c.clear(p,.18)-G.land(p,grand))*np.linspace(0,1,rows)[:,None]**.6);p=soften(p,1)
        # Smoothing lets the highest folds of the drape below come through again. They are covered once more, with the edge at the waist left where it is.
        if out:p=shift(p,np.maximum(0,c.at(p,2)+c.clear(p,.14)-G.land(p,grand))*np.minimum(1,np.linspace(0,1,rows)/.12)[:,None])
        p[...,1]=np.minimum(p[...,1],23.6);c.add(p);out.append(p)
    _c[grand]=out;return out
def drapes(grand=0):
    for i,p in enumerate(drapesheets(grand)):yield from G.lined(p,'slate',base=.54 if i else .50,grand=grand,gap=.22,up=((.10,.30),))
def dressed(grand):return base(grand).add(trainsheet(grand),*drapesheets(grand))
def roses(grand=0):
    c=dressed(grand)
    # One vine leaves the left hip point, crosses the front with the folds and climbs down to the hem.
    yield from garland(c,[(50,10.6),(34,11.9),(16,13.4),(4,15.4),(8,17.6),(20,19.6),(30,21.6)],16,THORN,'wine','bronze',.75,20,.12,(.85,1.05),1.75,4,wide=.34)
    # Another lies over the waist seam and the back, thickest at both hips.
    yield from garland(c,[(54,10.6),(80,10.9),(108,11.6),(136,11.3),(164,10.7),(192,10.6),(222,11.1),(252,11.6),(284,11.3)],18,(THORN[4],THORN[2],THORN[1],THORN[5],THORN[2]),'wine','bronze',.50,40,.14,(.92,.92),1.6,4,wide=.34)
    # Full roses gather where the train meets the drapes and grow fewer towards the middle of the back.
    for L,n,z,s in (([(66,17.6),(74,19.4),(88,21.2),(106,22.3),(128,22.7),(156,22.8)],12,(1.30,.80),60),([(286,18.6),(276,20.4),(260,21.8),(238,22.6),(208,22.8)],10,(1.05,.72),80)):yield from garland(c,L,n,THORN,'wine','bronze',.80,s,.14,z,1.6,3,wide=.32)
def hipknot(grand=0):
    c=dressed(grand)
    for (a,y),w,s in ((PINS['right'],1.9,1),(PINS['left'],1.6,2)):
        q,e,d,o=c.on(a,y-.35,.18);o=unit(o+[0,-.2,0]);yield from rosette(q,o,w*.62,'slate',2.4,s,46,4,'jet');yield from rosette(q+e*.95+d*.45,unit(o+.3*e),w*.42,'velvet',2.2,s+4,38,4,'jet')
def footwear():return shoes('jet','bronze','garnetgem')

# ---------------------------------------------------------------- hair ornament, wrap, fan
def comb():
    """A low comb of roses behind the left temple."""
    H=((4.15,-7.0,-1.4,.98,'wine',ROSE),(3.45,-8.1,-.9,.76,'garnet',ROSE),(4.45,-5.7,-.6,.70,'garnet',ROSE),(4.4,-6.4,.6,.60,'wine',ROSE),(2.6,-8.85,-.4,.50,'wine',BUD),(4.5,-4.6,.1,.44,'wine',BUD))
    for i,(x,y,z,s,m,k) in enumerate(H):
        p=onhead(np.array([[x,y,z]]),.62)[0];o=unit(p-[0,-4.6,.2]);yield from flower(p,o,s,k,m,'bronze',i,60+i,1,cols=3);e=unit(np.cross(o,[0,0,1.]))
        for b in (0,2.2):yield leaf(p-o*.06,e*cos(b+i)+np.cross(o,e)*sin(b+i),o,.75+.5*s,'wine',.28)
    t=np.linspace(0,1,15)[:,None];q=onhead(np.array([[1.7,-9.0,-.2]])*(1-t)+np.array([[4.5,-3.9,.7]])*t+np.array([[1.4,-1.2,0]])*sin(pi*t),.40);yield 'bronze',tube(q,.09,6);yield beads(q+unit(q-[0,-4.6,.2])*.14,17,.075,'garnetgem')
    c=onhead(np.array([[4.5,-4.3,.5]]),.60)[0]
    for dx,l in ((0,1.5),(.35,1.05)):yield beads([c+[0,0,dx],c+[.12,l*.5,dx],c+[.10,l,dx]],8,.05,'jet');yield drop(c+[.10,l+.2,dx],.13,'garnetgem')
def stole():return wrap('wrap','jet',1.15,.2)
def leafs():return fan('fan','bronze','jet')
def grip():return handle('jet','garnetgem','slate')
parts=dict(skin=bare_skin,bodice=bodice,posy=posy,necklace=necklace,earrings=earrings,shoulder=shoulder,bare=bare,sleeve=sleeve,glove=hands,under=under,ruffles=ruffles,train=train,drapes=drapes,roses=roses,hipknot=hipknot,shoes=footwear,comb=comb,stole=stole,fan=leafs,handle=grip)
parts=shared(parts,dict(glove=('cloths',0),bronze=('trims',0),garnetgem=('trims',1),wine=('petals',0),garnet=('petals',1)))
