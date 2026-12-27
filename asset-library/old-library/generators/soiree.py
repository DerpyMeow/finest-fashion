"""Four evening gowns of the 2.1 collection. Each one has a silhouette of its own: a fur A-line with a slit, a satin mermaid, a chiffon cascade and an embroidered column."""
from .modern import *
from .suits import table,bareskin,armbare,face
parts=dict(skin=bareskin,arm=armbare,face=face)
FRAMEHEM=24.92
def front_top(mid,bust,side,back,dip=.055,wide=.10):
    """Edge of a strapless bodice, by turn: a dip between two curves, then level to the back."""
    def f(t):a=abs(np.asarray(t,float));return bust+(mid-bust)*np.exp(-(a/dip)**2)+(side-bust)*ease((a-wide)/.11)+(back-side)*ease((a-.27)/.18)
    return f
def folds_(at,rows,mat,span=(-.27,.27),n=57,k=6,off=.17,bulge=.13,base=.60):
    """Draped folds laid over a bodice. rows: (height at her right, in the middle, at her left, width at the right, middle, left)."""
    s=np.linspace(0,1,n)[None]
    for i,(a,b,c,w0,w1,w2) in enumerate(rows):
        q=np.linspace(0,1,k)[:,None];y=a*(1-s)*(1-2*s)+4*b*s*(1-s)+c*s*(2*s-1);w=w0*(1-s)*(1-2*s)+4*w1*s*(1-s)+w2*s*(2*s-1);p=at(span[0]+(span[1]-span[0])*s,y+w*(q-.12),off+.022*(len(rows)-i)+bulge*np.sin(pi*np.clip(.10+.86*q,0,1))**.8*(1-.35*abs(2*s-1)));yield lit(p,mat,base+.30*sin(pi*q)-.22*q+.05*sin(9*s+i))
def boned(at,turns,y0,y1,mat,off=.16,r=.045):
    off=off+.025
    for a in turns:
        for s in (-1,1):yield from seamline(at,s*a,y0(s*a) if callable(y0) else y0,y1(s*a) if callable(y1) else y1,mat,off,r,17)
def silkgloves(side,start,mat,folds=0):
    """Long gloves. folds: how deep the cloth is ruched along the arm."""
    if not folds:yield from gloves(side,start,mat);return
    yield from gloves(side,8.9,mat,False);a=np.linspace(0,TAU,29)[None]-pi/2;y=np.linspace(start,9.3,53)[:,None];w=TAU*(y*1.75+.42*sin(a+.35*y)+.20*sin(2*a+1.1*y)+.10*sin(3*a-2*y));o=.13+folds*(.5+.5*pleat(w))*ease((y-start)/.3)*(1-.6*ease((y-8.6)/.6));p=armat(side,a,y,o);ax=(5.95*side,0);yield lit(p,mat,.52+.20*pleat(w)*(.7+.3*sin(2*a+1.7*y)),True,ax);yield cord_(p[0],mat,.05,5,closed=True)

# ================================================================ The Ermine Soiree
# A sheer boned corset hung with slanting strings of pearls between a fur band and a long fur skirt that opens over the left leg.
def S3(g):return Trained([(9.0,3.34,2.29,2.29),(9.8,3.55,2.40,2.55),(10.8,4.20,2.62,3.10),(12.0,4.95,2.92,3.65),(14.0,5.95,3.35,4.40),(17.0,7.10,3.95,5.35),(20.0,8.20,4.60,6.35),(FRAMEHEM,9.70,5.50,7.80)],FRAMEHEM,8.6 if g else 2.0,.42)
B3=bodyat(S3(0))
def e_corset():
    low=lambda t:9.8+0*np.asarray(t);yield from shell(B3,2.0,low,'nude',None,.09,rows=19,cols=89)
    t=np.linspace(-.5,.5,97)[None];k=np.linspace(0,1,25)[:,None];p=B3(t,2.0+(low(t)-2.0)*k,.125);yield from cloth(p,'net',2.6,start=(.5,0),closed=True)
    yield from boned(B3,(.048,.108,.172,.31,.40),2.2,low,'ivory',.15,.050);yield from upright(B3,.5,2.2,9.7,'ivory',2.,.20,.16)
    p=B3(np.linspace(-.5,.5,97),low(np.linspace(-.5,.5,97)),.17);yield cord_(p,'ivory',.075,5,closed=True)
    # Pearls fan out from her left hip.
    for i in range(9):
        u=i/8;s=np.linspace(0,1,41);a=.205-.012*i;b=.10-.40*u;y0=9.7-.22*i;y1=2.4+4.4*u**1.3;yield from pearls(B3(a+(b-a)*s,y0+(y1-y0)*s**.92+.35*sin(pi*s),.21),'pearl',.080,2.15,5,3)
    for i in range(4):
        s=np.linspace(0,1,33);yield from pearls(B3(.62-.20*s-.05*i,8.9-5.8*s+.7*i*s,.21),'pearl',.080,2.15,5,3)
def e_band():
    t=np.linspace(0,1,49)[:-1];y=2.05+.40*cos(TAU*t)**2*(cos(TAU*t)>0)+.18*np.maximum(0,-cos(TAU*t));yield from furring(onbody(t,y,.46),.92,mat='fur',tuft='tuft',seed=3,sides=11,step=.44,reach=.52)
def e_sleeve(side=1):
    a=np.linspace(0,TAU,27)[None]-pi/2;y=np.linspace(2.0,9.0,19)[:,None];o=.34+.30*ease((y-3)/5.5)+.07*sin(3*a+2.1*y)+.06*sin(5*a-3.0*y);ax=(5.95*side,0);yield from shaggy(armat(side,a,y,o),'fur','tuft',3.6,1.0,.60,True,ax,.20)
    for yy,r,o in ((2.05,.58,.40),(9.0,.44,.62)):b=np.linspace(0,TAU,29)[:-1];yield from fur(armat(side,b,yy,o),r,'fur','tuft',7,9,True,out=unit(np.stack([sin(b),0*b,-cos(b)],1)),step=.42,reach=.50)
    p=armat(side,a,8.6+.5*np.linspace(0,1,3)[:,None],.30);yield lit(p,'ivory',.25,True,ax,n=-outwards(p,True,ax))
def e_skirt(grand=0):
    S=S3(grand);slit=(.105,13.2,.105);top=9.55
    list(closed_skirt(S,top,S.hem,'fur','ivory',3.6,off=lambda t,y:.18+.30*ease((y-10.5)/2.5)*(.5+.5*sin(1.75*y+1.3*sin(TAU*3*t)+.8*sin(TAU*5*t+1)))**1.3+.10*sin(TAU*5*t+.7*y)+.08*sin(TAU*9*t-1.1*y),rows=39,cols=97,slit=slit));p=closed_skirt.p;yield from shaggy(p,'fur','tuft',3.6,1.25,.70)
    n=outwards(p);q,m=beneath(p,n,.12+.30*ease((p[...,1]-18.6)/2.2)*np.interp(np.linspace(0,1,len(p)),(0,.88,1),(1.7,1.7,0))[:,None],.14);yield lit(q,'ivory',.52,n=-m)
    for e in (p[7:,0],p[7:,-1]):yield from fur(e,.34,'fur','tuft',5,8,out=unit(e*[1,0,1]),step=.5,reach=.5)
    yield from fur(p[-1]-n[-1]*.05,.40,'fur','tuft',9,8,out=n[-1],step=.55,reach=.5)
    k=np.linspace(0,1,5)[:,None];w=S.at(np.linspace(0,1,89)[None],9.45+.55*k,.26+.06*sin(pi*k));yield lit(w,'ivory',.55+.25*sin(pi*k),True)
    # Tulle under the fur. It shows where the skirt opens.
    for j,(y0,w_,o) in enumerate(((13.9,.088,-.14),(14.8,.060,-.30))):
        H=lambda t:S.hem(t)-.35;yield from closed_skirt(S,10.0,H,'tulle','tulle',None,off=lambda t,y,o=o:o+.10*pleat(TAU*17*t+.4*y)*ease((y-13)/4),rows=19,cols=113,level_=lambda t,y:.58+.22*pleat(TAU*17*t+.4*y),slit=(.105,y0,w_))
def e_glove(side=1):yield from silkgloves(side,8.3,'glove')
def e_necklace():
    for h,o in ((-.02,.12),(.32,.16)):yield from pearls(neckring(h,o,61,.10),'pearl',.150,1.9)
    c=neckring(.32,.24,3,.10)[1]*0+np.array([0,.62,0]);q=neckring(.32,.20,61,.10);c=q[np.argmin(q[:,2])];yield from jewel(c+[0,.12,-.05],[0,-.1,-1],.19,'silver','crystal');yield drop(c+[0,.62,-.08],.26,'pearl')
def e_earrings():
    for s in (-1,1):yield stud(s,'pearl',.26);yield stud(s,'silver',.12,-1.42);yield stud(s,'crystal',.09,-1.30)
def e_shoes():
    yield from pumps(1.2,'satinshoe','sole','stiletto',(23.12,23.42,22.70),.55,lining='ivory');c=arch(onfoot(np.array(0.),23.20,.16)[None],1.2)[0];yield from knotbow(c,(np.array([1.,0,0]),unit(np.array([0,.55,-1.])),unit(np.array([0,-1.,-.55]))),.62,.34,'satinshoe',((-.22,.45,.12),(.22,.45,.12)),.16,.0,2,cols=9,rows=5)
def e_fan():return fan('fan','silver','silver')
def e_handle():return handle('silver','pearl','ivory')
CELL3=dict(ivory=('cloths',0),nude=('cloths',1),tulle=('cloths',2),satinshoe=('cloths',3),pearl=('trims',0),silver=('trims',1),crystal=('trims',2),sole=('trims',3),glove=('leathers',0))
parts|=table('ermine',dict(corset=e_corset,band=e_band,sleeve=e_sleeve,skirt=e_skirt,glove=e_glove,necklace=e_necklace,earrings=e_earrings,shoes=e_shoes,fan=e_fan,handle=e_handle),CELL3)

# ================================================================ The Peony Satin
# Blush duchess satin: folded across the bust, ruched over the hips and flared below the knee, with a drape from the right hip and a pink fur stole.
def S4(g):return Trained([(9.0,3.34,2.29,2.29),(9.8,3.52,2.36,2.52),(10.8,3.88,2.44,2.88),(11.9,4.08,2.50,3.02),(13.0,4.08,2.46,2.92),(14.6,3.86,2.30,2.56),(16.4,3.62,2.12,2.24),(17.8,3.62,2.12,2.24),(19.2,3.95,2.45,2.60),(21.0,4.85,3.20,3.50),(23.0,6.20,4.20,4.80),(FRAMEHEM,7.40,5.10,5.90)],FRAMEHEM,9.2 if g else 2.2,.50)
B4=bodyat(S4(0));T4=front_top(2.25,1.72,2.15,3.0)
def p_level(t,y):return .53+.20*cos(TAU*(t+.03))**3+.12*cos(TAU*4*t+.3*y)
def p_bodice():
    yield from shell(B4,T4,10.3,'satin','lining',lambda t,y:.12+.03*bell(y-6.8,1.4),level_=p_level,edge='satin')
    # Folded across the bust: many narrow folds that leave her left side together, swing down and spread under her right arm.
    s=np.linspace(0,1,81)[None];k=np.linspace(0,1,41)[:,None];turn=-.27+.54*s;up=T4(turn)-.06;down=5.9-1.5*s**1.4+1.0*np.exp(-((s-.42)/.24)**2);q=TAU*(6.2*k**.9+.55*s*(1-k)+.10*sin(TAU*1.3*s+4*k));amp=(.35+.65*sin(pi*np.clip(s*1.02,0,1))**.6)*np.minimum(1,(1-k)/.10+.15);p=B4(turn,up+(down-up)*k,.17+.080*(.5+.5*pleat(q))*amp);yield lit(p,'satin',.52+.22*pleat(q)*amp*(.8+.2*sin(5*s+3*k))+.12*np.exp(-((s-.62)/.18)**2))
    yield from boned(B4,(.060,.130,.36,.43),lambda a:5.6 if abs(a)<.2 else 3.2,10.0,'satin',.13,.028);yield from backseams('satin',3.2,9.6,lines=(),surface=B4);yield from buttonrow('pearl',3.4,9.4,15,.18,.10)
def p_skirt(grand=0):
    S=S4(grand);fl=lambda t,y:.10+.42*ease((y-17.6)/6)*(.5+.5*pleat(TAU*9*t+.5*sin(TAU*2*t)))*(1-.88*ease((y-S.hem(t)+1.5)/1.3)) # The folds run out flat at the hem.
    yield from closed_skirt(S,9.3,S.hem,'satin','lining',None,off=fl,rows=51,cols=129,level_=lambda t,y:np.clip(p_level(t,np.minimum(y,17))+.24*ease((y-17.6)/5)*pleat(TAU*9*t+.5*sin(TAU*2*t)),.05,.97))
    # Ruching over the hips: folds that swing up to the right.
    t=np.linspace(-.5,.5,105)[None];y=np.linspace(9.2,14.2,53)[:,None];q=TAU*(y*1.55+1.15*cos(TAU*(t+.24))+.12*sin(TAU*3*t+.8*y)+.10*sin(TAU*5*t-y));w=(1-ease((y-13.0)/1.2))*ease((y-9.1)/.35);p=S.at(t,y+.10*sin(TAU*2*t),.13+.095*(.5+.5*pleat(q))*w*(.6+.4*sin(TAU*2*t+1.3*y)));yield lit(p,'satin',.53+.24*pleat(q)*w*(.65+.35*sin(TAU*2*t+1.3*y))+.12*cos(TAU*(t+.03)),True)
    # The long drape from her right hip.
    for j,(a0,a1,b0,b1,d,l) in enumerate(((-.235,-.175,-.335,-.115,.42,.62),(-.250,-.200,-.40,-.225,.38,.40))):
        p=hang(lambda t,y,o:S.at(t,y,o*(1-.74*ease((y-S.floor+S.bend+1.2)/3.2))+fl(t,y)-.10),lambda x:a0+(b0-a0)*x**1.1,lambda x:a1+(b1-a1)*x**1.1,10.1+.3*j,lambda q:S.hem(q)-(.25 if j else .9)-3.4*(1-j)*np.exp(-((q+.115)/.05)**2),4.5,d,l,.35,49,33,4+j,(.10,.10),.25);yield from drape_(p,'satin','lining',.60,rim=('hem','sides'))
    c,e,d,o=S.place(-76,10.25,.42);yield from rosette(c,o,.95,'satin',2.4,3,44,4)
def p_yoke():
    t=np.linspace(-.5,.5,89)[None];k=np.linspace(0,1,13)[:,None];a=-.25+.10*cos(TAU*t);b=T4(t)+.12;yield from cloth(onbody(t,a+(b-a)*k,.10),'net',2.6,start=(.5,0),closed=True)
    q=neckring(-.18,.16,61,.10);yield from pearls(q,'crystal',.17,1.7,6,4)
    for i,z in enumerate(neckring(.22,.20,29,.10)[:-1]):
        o=unit(z*[1,0,1]);yield from jewel(z,o,.16 if i%2 else .11,'silver','crystal')
        if i%2 and z[2]<.4:yield drop(z+[0,.44,0]+o*.05,.15,'crystal')
    rng=np.random.default_rng(6)
    for i in range(34):a=rng.uniform(-.24,.24);y=rng.uniform(.75,1.75);yield 'crystal',orb(onbody(a,y,.16),[.055]*3,5,3)
def p_earrings():
    for s in (-1,1):yield from chandelier(s,((.42,.0,1),(.85,.30,3),(1.35,.20,2)))
def p_glove(side=1):yield from silkgloves(side,2.75,'glovesilk',.075)
def p_stole():yield from furstole('fur','tuft',1.05,0,8.6,4)
def p_shoes():yield from pumps(1.2,'satinshoe','sole','stiletto',(23.12,23.42,22.70),.55,lining='lining')
def p_fan():return fan('fan','silver','silver')
def p_handle():return handle('silver','crystal','lining')
CELL4=dict(lining=('cloths',0),glovesilk=('cloths',1),satinshoe=('cloths',2),sole=('cloths',3),pearl=('trims',0),silver=('trims',1),crystal=('trims',2))
parts|=table('peony',dict(bodice=p_bodice,skirt=p_skirt,yoke=p_yoke,earrings=p_earrings,glove=p_glove,stole=p_stole,shoes=p_shoes,fan=p_fan,handle=p_handle),CELL4)

# ================================================================ The Glacier Muse
# Frost blue: a halter of silver lace, a pale panel with silver ornament, cascades of chiffon to a long train, strings of pearls and a blush stole.
def S6(g):return Trained([(9.0,3.34,2.29,2.29),(9.8,3.54,2.38,2.54),(10.8,3.96,2.52,2.95),(12.0,4.32,2.68,3.25),(14.0,4.72,2.95,3.60),(17.0,5.35,3.40,4.20),(20.0,6.15,3.95,5.00),(FRAMEHEM,7.60,4.85,6.40)],FRAMEHEM,9.6 if g else 2.4,.55)
B6=bodyat(S6(0));T6=front_top(2.75,1.75,2.35,5.4)
def g_bodice():
    low=lambda t:10.2+0*np.asarray(t);yield from shell(B6,T6,low,'aqua','lining',lambda t,y:.11+.05*(.5+.5*pleat(TAU*26*t))*ease((y-4)/1.2),level_=lambda t,y:.55+.22*pleat(TAU*26*t),cols=121,rows=11)
    # Silver lace over the bust, down to a point.
    t=np.linspace(-.235,.235,49)[None];k=np.linspace(0,1,13)[:,None];a=T6(t);b=4.35+3.5*np.exp(-(t/.055)**2)-1.0*ease((abs(t)-.13)/.10);p=B6(t,a+(b-a)*k,.20);yield from cloth(p,'silverlace',3.0,back='pearlcloth')
    for r in (0,-1):yield from pearls(p[r]+unit(p[r]*[1,0,1])*.03,'pearl',.065*1.1,3.0,5,3)
    for d,y,z in ((0,3.4,.26),(-26,3.0,.16),(26,3.0,.16),(-44,3.3,.13),(44,3.3,.13),(-14,4.1,.14),(14,4.1,.14),(0,5.4,.20),(0,6.9,.15)):c,e,q,o=place(B6,d,y,.24);yield from jewel(c,o,z,'silver','sapphire')
    # Halter: two lace straps cross to the collar.
    for s in (-1,1):
        u=np.linspace(0,1,21);tt=s*(.115-.135*ease(u));y=1.85-1.75*u;c=onbody(tt,np.maximum(y,-.1),.17);e=unit(np.gradient(c,axis=0));o=unit(c*[1,0,1]);w=np.cross(o,e);k=np.linspace(-1,1,5)[:,None];p=c[None]+w[None]*(k*.24)[...,None]+o[None]*(.05*(1-k*k))[...,None];yield lit(p,'pearlcloth',.65+.2*(1-k*k));yield from pearls(p[0],'pearl',.055*1.1,3.0,5,3);yield from pearls(p[-1],'pearl',.055*1.1,3.0,5,3)
        for i in range(4):c_,e_,d_,o_=place(onbody,s*(.115-.135*ease((i+.5)/4))*360,1.85-1.75*(i+.5)/4,.24);yield from curl(c_,(e_,d_,o_),(0,0),.4*i,.48,2.2,.026,'silver',9,4)
    q=neckring(-.05,.12,61,.10);p=np.stack([q-[0,.20,0],q+unit(q*[1,0,1])*.05,q+[0,.22,0]]);yield lit(p,'pearlcloth',.66,True);yield from pearls(p[0],'pearl',.065*1.1,3.0,5,3);yield from pearls(p[-1],'pearl',.065*1.1,3.0,5,3);c=q[np.argmin(q[:,2])];yield from jewel(c+[0,.02,-.10],[0,0,-1],.20,'silver','sapphire')
def g_chains():
    """Fine chains over the bare back."""
    for i,(y,s) in enumerate(((1.0,.9),(1.9,.9),(2.9,.8))):yield from links(draped(onbody,108+8*i,y,252-8*i,y,s,.13,41),'silver',.12,.62,.022,seg=5)
    q=onbody(np.full(9,.5),np.linspace(.2,5.2,9),.16);yield from links(q,'silver',.12,.62,.022,seg=5)
    for y,z in ((1.9,.15),(2.8,.18),(3.7,.22)):c,e,d,o=place(onbody,180,y,.20);yield from jewel(c,o,z,'silver','sapphire')
    for s in (-1,1):yield from links(np.array([[s*2.2,-.05,.4],[s*3.2,.35,.35],[s*4.55,1.35,.1]]),'silver',.11,.62,.02,seg=5)
def g_skirt(grand=0):
    S=S6(0);S.train=.8;back=lambda t:ease((abs((np.asarray(t,float)+.5)%1-.5)-.17)/.05)  # Under the chiffon it lies flat.
    yield from closed_skirt(S,9.6,S.hem,'aqua','lining',None,off=lambda t,y:.08-.08*back(t)*ease((y-9.8)/.6)+.16*(1-.8*back(t))*(.5+.5*pleat(TAU*15*t))*ease((y-11)/7),rows=29,cols=97,level_=lambda t,y:.64+.20*pleat(TAU*15*t)*ease((y-10)/4)-.10*ease((y-17)/8)+.12*np.exp(-(t/.08)**2))
    # Silver ornament down the panel.
    for i,y in enumerate(np.linspace(10.7,21.6,8)):
        c,e,d,o=S.place(0,y,.30);z=.46-.030*i
        for s in (-1,1):yield from curl(c,(e*s,d,o),(0,0),-1.35,z*1.7,2.3,.060,'silver',13,5);yield from curl(c+d*.10,(e*s,d,o),(0,0),1.35,z*1.3,-2.1,.050,'silver',11,5)
        yield from jewel(c,o,.15 if i%2 else .20,'silver','sapphire' if i%2==0 else 'crystal');yield drop(c+d*.62,.15,'crystal')
def g_over(grand=0):
    """Chiffon from the sides to the train, paler above and deep blue at the hem."""
    S=S6(grand);fade=lambda n:np.interp(np.linspace(0,1,n)[:,None],[0,.45,1],[1.18,1.0,.62])
    p=hang(S.at,lambda x:.145-.030*x,lambda x:.855+.030*x,9.7,lambda q:S.hem(q)-.10,17,.42,.30,.12,121,27,3,(.02,.02),.35,keep=.10);yield from drape_(p,'chiffon','chiffon',.62,.06,rim=('hem',),fade=fade(27))
    for s in (-1,1):
        # Falls of chiffon that turn back from the opening, one behind the other.
        for j,(a,b,reach,off) in enumerate(((.142,.118,.085,.62),(.175,.158,.090,.86),(.215,.210,.095,.95),(.27,.285,.10,.85))):
            A=[(s*a,10.0+.4*j),(s*(a*.6+b*.4),14.5),(s*(a*.2+b*.8),19.0),(s*b,23.4)];B=[(s*(a+.012),10.5+.4*j),(s*(a+reach*.50),15.6),(s*(b+reach*.90),20.4),(s*(b+reach*1.1),24.3)];q=ruffled(S.at,A,B,7,.55,off,.32,61,7,11+j*3+(s>0),.012,.05);yield from drape_(q if s<0 else q[:,::-1],'chiffon','chiffon',.62,.05,rim=('hem',),fade=np.interp(np.linspace(0,1,61)[None],[0,.5,1],[1.22,1.0,.70] if s<0 else [.70,1.0,1.22]))
    # A soft swag under the waist in front.
    p=gathered(S.at,-62,62,9.75,[(-62,10.5),(-30,11.6),(0,12.15),(30,11.6),(62,10.5)],[(-60,9.9,5),(60,9.9,5)],.22,.20,57,15,5,.30);yield from drape_(p,'chiffon','chiffon',.66,rim=('hem',))
def g_pearls(grand=0):
    S=S6(grand);at=lambda t,y,o=0:S.at(t,y,np.asarray(o)+.95*ease((np.asarray(y)-10)/3)*ease((abs((np.asarray(t)+.5)%1-.5)-.10)/.05)+.12)
    for d0,y0,d1,y1,sag,r in ((-58,10.1,58,10.1,2.9,.095),(-54,10.1,54,10.1,4.1,.080),(60,10.2,104,12.6,2.4,.085),(-60,10.2,-104,12.6,2.4,.085),(104,12.4,150,12.8,2.6,.085),(-104,12.4,-150,12.8,2.6,.085),(150,12.6,210,12.6,2.8,.09),(100,15.4,142,16.2,2.5,.08),(-100,15.4,-142,16.2,2.5,.08),(142,16.2,218,16.2,2.8,.08),(112,19.2,150,20.4,2.0,.08),(-112,19.2,-150,20.4,2.0,.08),(150,20.4,210,20.4,2.2,.08)):
        yield from pearls(draped(at,d0,y0,d1,y1,sag,.18,41),'pearl',r*1.12,3.3,5,3)
    for d,y in ((60,10.2),(-60,10.2),(104,12.5),(-104,12.5),(150,12.7),(-150,12.7),(142,16.2),(-142,16.2)):
        c,e,q,o=place(at,d,y,.24);yield from flower(c,o,.36,((6,1.,.9,.34,.1),),'silver','sapphire',.2,3,1,3,3)
        # Tassels of small beads.
        for i in range(5):b=(i-2)*.09;yield from pearls(np.array([c+e*b,c+e*b*1.7+q*.55+o*.05,c+e*b*1.9+q*(1.15+.12*(i%2))]),'pearl',.062,2.6,5,3)
def g_sleeve(side=1):
    ax=(5.95*side,0);a=np.linspace(0,TAU,27)[None]-pi/2;y=np.r_[np.linspace(3.1,9.4,12),9.75,10.1][:,None];p=armat(side,a,y,.09+.34*ease((y-9.2)/.9)*(1+.35*sin(8*a)));yield from cloth(p,'bluelace',2.4,closed=True,axis=ax,back='aqua')
    for r in (0,-1):yield from pearls(p[r],'pearl',.055*1.1,3.0,5,3)
    q=armat(side,a,y[:3],.05);yield lit(q,'aqua',.5,True,ax,n=-outwards(q,True,ax))
    for i in range(3):c=armat(side,side*pi/2+0*y[0],8.9-.9*i,.14);yield from jewel(c[0],frame(unit((c[0]-[5.95*side,0,0])*[1,0,1]))[2],.10,'silver','sapphire')
def g_stole():
    yield from furstole('fur','tuft',1.12,.75,11.4,8)
    for s in (-1,1):
        for j in range(5):
            y=6.0+1.05*j;b=np.linspace(2.9,.25,13) if j%2 else np.linspace(.25,2.9,13);h=y+1.05*np.linspace(0,1,13)+.25*sin(np.linspace(0,pi,13));q=np.stack([s*(2.57+1.10*cos(b)),h,-4.0-.92*sin(b)],1);yield from pearls(q,'pearl',.075,2.3,5,3)
def g_earrings():
    for s in (-1,1):yield from chandelier(s,((.40,0,1),(1.35,.16,3)),'silver','sapphire',r=.12)
def g_shoes():yield from pumps(1.2,'satinshoe','sole','stiletto',(23.12,23.42,22.70),.55,lining='lining')
def g_fan():return fan('fan','silver','silver')
def g_handle():return handle('silver','sapphire','lining')
CELL6=dict(lining=('cloths',0),aqua=('cloths',1),pearlcloth=('cloths',2),satinshoe=('cloths',3),pearl=('trims',0),silver=('trims',1),crystal=('trims',2),sapphire=('trims',3),sole=('leathers',0))
parts|=table('glacier',dict(bodice=g_bodice,chains=g_chains,skirt=g_skirt,over=g_over,pearls=g_pearls,sleeve=g_sleeve,stole=g_stole,earrings=g_earrings,shoes=g_shoes,fan=g_fan,handle=g_handle),CELL6)

# ================================================================ The Gobelin Column
# A mauve column worked like a tapestry in velvet, silk and beads, between great gathered wings of taffeta that run into the train.
def S7(g):return Trained([(9.0,3.34,2.29,2.29),(9.8,3.52,2.36,2.52),(10.8,3.88,2.44,2.88),(11.9,4.06,2.50,3.00),(13.0,4.06,2.46,2.90),(14.6,3.88,2.32,2.60),(16.6,3.70,2.18,2.32),(18.4,3.74,2.24,2.40),(20.4,4.10,2.60,2.85),(22.6,4.80,3.20,3.60),(FRAMEHEM,5.70,3.90,4.60)],FRAMEHEM,1.6,.40)
def W7(g):return Trained([(9.0,3.34,2.29,2.29),(9.8,3.75,2.42,2.62),(10.8,5.15,2.75,3.45),(12.2,6.70,3.15,4.35),(14.5,7.35,3.45,4.95),(17.5,7.05,3.55,5.15),(20.5,7.20,3.80,5.60),(FRAMEHEM,8.70,4.60,6.90)],FRAMEHEM,9.4 if g else 2.6,.60)
B7=bodyat(S7(0));T7=front_top(3.05,1.62,2.1,3.1,.045)
def t_bodice():
    yield from shell(B7,T7,10.3,'flora','lining',.12,7.2,rows=29,start=(.5,0),edge='mauve');q=B7(np.linspace(-.5,.5,97),T7(np.linspace(-.5,.5,97)),.18);yield from pearls(q,'crystal',.075,2.0,5,3)
    yield from buttonrow('mauve',3.4,9.6,15,.18,.10)
def velvetbloom(at,deg,y,size,mats,seed,off=.05):
    c,e,d,o=place(at,deg,y,off);yield from flower(c,o,size,((6,1.,.95,.50,.14),),mats[0],'gold',.3*seed,seed,0,4,4);yield from flower(c+o*.05,o,size*.62,((5,1.,.80,.50,.05),),mats[1],'gold',.7*seed,seed,0,4,3);yield from jewel(c+o*size*.24,o,size*.17,'gold','crystal')
    for i in range(3):b=.3*seed+2.1*i+.5;g=e*cos(b)+d*sin(b);yield leaf(c+g*size*.80-o*.02,g,o,size*.95,mats[2])
    for i in range(7):b=.9*i+seed;yield 'crystal',orb(c+(e*cos(b)+d*sin(b))*size*1.18+o*.02,[.055]*3,5,3)
def t_blooms():
    for i,(d,y,z,m) in enumerate(((-24,2.75,.62,('plum','rosevelvet','goldleaf')),(24,2.75,.62,('rosevelvet','plum','goldleaf')),(0,5.0,.34,('rosevelvet','blush','goldleaf')),(-14,7.6,.34,('teal','blush','goldleaf')),(15,8.3,.36,('plum','blush','goldleaf')),(-52,4.9,.32,('blush','rosevelvet','goldleaf')),(52,4.9,.32,('blush','rosevelvet','goldleaf')))):yield from velvetbloom(B7,d,y,z,m,i,.14)
    c,e,d,o=place(B7,0,3.75,.20)
    for a,b,r in ((0,0,.20),(.26,-.20,.12),(-.26,-.20,.12),(.24,.24,.12),(-.24,.24,.12),(0,.42,.13)):yield from jewel(c+e*a+d*b,o,r,'gold','crystal')
def t_straps():
    for s in (-1,1):
        f=onbody(s*np.array([.135,.125,.118]),np.array([2.0,1.4,.95]),.16);b=onbody(s*np.array([.375,.385,.392]),np.array([.95,1.8,3.1]),.16);q=path(np.concatenate([f,[[s*3.05,.46,-.95],[s*3.10,.38,.35]],b]),33);t=unit(np.gradient(q,axis=0));o=unit(q*[.6,0,1]-[0,1.5,0]*bell(q[:,2:3],1.2));w=unit(np.cross(o,t));k=np.linspace(-1,1,5)[:,None];p=q[None]+w[None]*(k*.27)[...,None]+o[None]*(.04+.05*(1-k*k))[...,None];n=normals(p,False);n=n*(1 if (n*o[None]).sum()>0 else -1);yield lit(p,'mauve',.62,n=n)
        for r in (0,-1):yield from pearls(p[r]+o*.03,'gold',.050,2.0,5,3)
        for i,j in enumerate(range(2,32,3)):yield from jewel(p[2,j]+o[j]*.04,o[j],.15 if i%2 else .11,'gold','crystal' if i%2 else 'ruby')
def t_skirt(grand=0):
    S=S7(0);yield from closed_skirt(S,9.6,S.hem,'flora','lining',8.4,off=lambda t,y:.09+.10*ease((y-18)/5)*(.5+.5*pleat(TAU*7*t)),rows=43,start=(.5,.3))
    for i,(d,y,z,m) in enumerate(((-20,11.2,.50,('plum','rosevelvet','goldleaf')),(20,11.6,.50,('teal','blush','goldleaf')),(0,13.0,.42,('rosevelvet','blush','goldleaf')),(13,16.6,.42,('plum','rosevelvet','goldleaf')),(-22,19.6,.62,('teal','blush','goldleaf')),(6,21.0,.80,('rosevelvet','plum','goldleaf')),(32,20.6,.58,('plum','blush','goldleaf')),(-6,23.3,.50,('blush','rosevelvet','goldleaf')),(-34,22.9,.60,('plum','rosevelvet','goldleaf')),(26,23.4,.52,('teal','blush','goldleaf')))):yield from velvetbloom(S.at,d,y,z,m,i+7,.16)
def t_wings(grand=0):
    """Taffeta gathered into each hip: a high puffed fold in front, then long lengths to the floor."""
    W=W7(grand);p=hang(W.at,lambda x:.139-.012*x,lambda x:.861+.012*x,9.7,lambda q:W.hem(q)-.05,25,.58,.26,.24,193,39,3,(.02,.02),.22,.40);yield from drape_(p,'taffeta','lining',.56,.07,rim=('hem','sides'))
    for s in (-1,1):
        f=lambda v:[(s*d,y) for d,y in v]
        for j,(lo,hi,top,line,l,b) in enumerate(((50,128,9.9,[(50,14.4),(76,16.7),(104,16.4),(128,13.0)],.62,.85),(52,112,9.9,[(52,11.8),(74,13.5),(96,13.1),(112,11.2)],.95,.75))):
            p=gathered(W.at,s*lo,s*hi,top,f(line),[(s*58,10.1,19),(s*hi*.97,10.6,13)],l,.56,77,27,9+j+(s>0),b,(.10,.10),.12,1,.35+.35*j,4.4);q=p if s>0 else p[:,::-1];yield from drape_(q,'taffeta','lining',.62,.07,rim=('hem',))
        c,e,d,o=S7(0).place(s*58,10.15,.42);yield from jewel(c,o,.26,'gold','ruby')
        for i in range(8):b=TAU*i/8;yield 'crystal',orb(c+(e*cos(b)+d*sin(b))*.36,[.08]*3,6,4)
def t_hem(grand=0):
    """Embroidery that spills over the taffeta near the floor."""
    W=W7(grand);at=lambda t,y,o=0:W.at(t,y,np.asarray(o)+.95)
    for s in (-1,1):
        for i,(d,y,z,m) in enumerate(((58,22.4,.56,('rosevelvet','blush','goldleaf')),(74,23.4,.50,('plum','rosevelvet','goldleaf')),(96,23.9,.46,('teal','blush','goldleaf')),(122,24.6,.44,('rosevelvet','plum','goldleaf')))):yield from velvetbloom(at,s*d,y,z,m,i+20,.10)
def t_earrings():
    for s in (-1,1):yield from chandelier(s,((.38,0,1),(.82,.18,2),(1.25,0,1)),'gold','crystal',r=.15)
def t_shoes():yield from pumps(1.2,'mauveshoe','sole','stiletto',(23.12,23.42,22.70),.55,lining='lining')
def t_fan():return fan('fan','gold','gold')
def t_handle():return handle('gold','ruby','mauve')
CELL7=dict(lining=('cloths',0),mauve=('cloths',1),mauveshoe=('cloths',2),sole=('cloths',3),gold=('trims',0),crystal=('trims',1),ruby=('trims',2),plum=('petals',0),rosevelvet=('petals',1),teal=('petals',2),blush=('petals',3),goldleaf=('leaves',0))
parts|=table('gobelin',dict(bodice=t_bodice,blooms=t_blooms,straps=t_straps,skirt=t_skirt,wings=t_wings,hem=t_hem,earrings=t_earrings,shoes=t_shoes,fan=t_fan,handle=t_handle),CELL7)
