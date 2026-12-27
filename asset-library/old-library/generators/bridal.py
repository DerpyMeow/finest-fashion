"""Three bridal gowns of the 2.1 collection: draped satin over beaded lace, a trumpet of pearl embroidery under a cape of petals, and organza over blush lace."""
from .modern import *
from .suits import table,bareskin,armbare,face
from .soiree import front_top,folds_,boned,FRAMEHEM
parts=dict(skin=bareskin,arm=armbare,face=face)
def laced_skirt(S,top,mat,scale,back,lining,off=.10,rows=37,cols=97,start=(.5,0),level_=None):
    """Openwork over a plain skirt, both to the floor."""
    f=off if callable(off) else lambda t,y:off+0*t;yield from closed_skirt(S,top,S.hem,back,lining,None,off=lambda t,y:f(t,y)-.15,rows=rows,cols=cols,level_=level_ or (lambda t,y:.60+.10*cos(TAU*2*t)));p=S.grid(top,S.hem,f,cols=cols,rows=rows);yield from cloth(p,mat,scale,start=start,closed=True)
def wirebow(c,ax,r,mat='pearl',wire='silver'):
    """A little bow of beaded wire."""
    e,d,o=ax;t=np.linspace(0,1,13)
    for s in (-1,1):
        q=c+np.outer(s*r*1.25*sin(pi*t),e)+np.outer(r*.62*sin(TAU*t)*(-1),d)+np.outer(.10*sin(pi*t),o);yield cord_(q,wire,.034,4,(.6,.95));q=c+np.outer(s*r*(.10+.55*t),e)+np.outer(r*1.35*t+.10*r*sin(TAU*t),d)+np.outer(.05+.04*sin(pi*t),o);yield cord_(q,wire,.030,4,(.6,.95));yield mat,orb(q[-1],[.06]*3,5,3)
    yield mat,orb(c+o*.08,[.10]*3,6,4)
def scatter_(at,rng,count,t0,t1,y0,y1,off,mats,r=(.045,.085),power=1.):
    """Loose beads, more of them towards y0."""
    from .core import join
    out={m:[] for m in mats}
    for i in range(count):
        t=rng.uniform(t0,t1);y=y0+(y1-y0)*rng.random()**power;z=rng.uniform(*r);out[mats[i%len(mats)]].append(orb(at(np.array(t),np.array(y),np.array(off)),[z]*3,5,3))
    for m,v in out.items():
        if v:yield m,join(v)
def cluster(c,ax,rng,n,mat='pearl',r=(.13,.24),size=.55,seg=6,rings=4):
    """Round pearls sewn on in a heap."""
    from .core import join
    e,d,o=ax;v=[]
    for i in range(n):b=2.39996*i+rng.uniform(-.3,.3);w=size*np.sqrt((i+.3)/n);z=rng.uniform(*r)*(1.1-.35*w/size);v.append(orb(c+e*w*cos(b)+d*w*sin(b)*1.25+o*(z*.55),[z]*3,seg,rings))
    yield mat,join(v)
def petalmass(points,outs,sizes,mats,seed=0,core='pearl',count=5):
    """Many open petals side by side, as on a cape of silk flowers. Each head turns its own way."""
    rng=np.random.default_rng(seed)
    for i,(c,o,z) in enumerate(zip(points,outs,sizes)):
        o=unit(o+rng.normal(0,.22,3));yield from flower(c,o,z*rng.uniform(.85,1.15),((count,1.,rng.uniform(.62,.90),.58,rng.uniform(-.05,.22)),(3,.56,.42,.60,.05)),mats[i%len(mats)],core,rng.uniform(0,TAU),int(rng.integers(1e6)),0,4,3)
def bridalgarland(at,places,mats,size=.5,seed=0,off=.1):
    for i,(d,y) in enumerate(places):c,e,g,o=place(at,d,y,off);yield from flower(c,o,size,((6,1.,.9,.42,.14),(5,.6,.6,.45,.05)),mats[i%len(mats)],'pearl',i,seed+i,4,3,3)
def handle_(m,s,c):return lambda:handle(m,s,c)

# ================================================================ The Chapel Satin
# A corset of folded satin and a satin basque over a column of beaded lace, open skirts with a long train, a great bow behind and a veil in tiers.
def S8(g):return Trained([(9.0,3.34,2.29,2.29),(9.8,3.52,2.36,2.52),(10.8,3.88,2.44,2.88),(11.9,4.06,2.50,3.00),(13.0,4.06,2.46,2.90),(14.6,3.92,2.34,2.62),(16.6,3.78,2.24,2.40),(18.4,3.84,2.32,2.50),(20.4,4.12,2.62,2.90),(22.6,4.62,3.05,3.45),(FRAMEHEM,5.35,3.70,4.20)],FRAMEHEM,.9,.40)
def W8(g):return Trained([(9.0,3.34,2.29,2.29),(9.8,3.80,2.42,2.70),(10.8,4.95,2.72,3.50),(13.0,6.20,3.10,4.70),(17.0,7.30,3.60,5.90),(21.0,8.35,4.10,6.90),(FRAMEHEM,9.40,4.70,7.90)],FRAMEHEM,11.6 if g else 3.0,.78)
B8=bodyat(S8(0));T8=front_top(2.05,1.82,2.05,2.9,.07)
def c8_bodice():
    yield from shell(B8,T8,10.2,'satin','lining',lambda t,y:.12+.02*bell(y-6.6,1.3),level_=lambda t,y:.60+.16*cos(TAU*(t+.05))+.08*cos(TAU*6*t),edge='satin');yield from boned(B8,(.052,.118,.185,.31,.40),lambda a:4.6 if abs(a)<.2 else 3.0,10.0,'satin',.13,.034)
    yield from folds_(B8,[(1.98,2.35,1.98,.75,1.05,.75),(2.15,3.05,2.15,.75,1.10,.75),(2.35,3.85,2.35,.70,1.10,.70)],'satin',(-.235,.235),57,6,.16,.10,.60)
    # Lace stands above the satin.
    t=np.linspace(-.5,.5,121)[None];k=np.linspace(0,1,5)[:,None];a=T8(t);p=B8(t,a+.35-(.95+.20*abs(sin(TAU*14*t)))*k*(.55+.45*ease((.30-abs(t))/.08)),.15+.05*k);yield from cloth(p,'lace',2.4,start=(.5,0),closed=True)
    rng=np.random.default_rng(5);yield from scatter_(B8,rng,70,-.22,.22,1.35,2.1,.22,('crystal','pearl'));yield from buttonrow('satin',3.2,9.6,17,.19,.10)
def c8_skirt(grand=0):
    S=S8(grand);yield from laced_skirt(S,9.5,'lace',3.6,'pearlcloth','lining',lambda t,y:.12+.10*ease((y-19)/5)*(.5+.5*pleat(TAU*8*t)))
    rng=np.random.default_rng(9);yield from scatter_(S.at,rng,190,-.20,.20,11.5,22.0,.17,('crystal','pearl','silver'),(.045,.10),1.7)
    for d,y,z in ((-16,13.6,.46),(12,14.2,.42),(30,13.4,.38),(-34,14.8,.40),(-4,15.8,.40),(20,16.6,.36),(-22,17.4,.36),(3,18.8,.32),(34,17.8,.32)):c,e,g,o=S.place(d,y,.24);yield from wirebow(c,(e,g,o),z)
    for d in (-30,-18,-6,6,18,30):yield from pearls(S.at(np.full(9,d/360),np.linspace(12.2,15.4+.5*(d%4),9),.20),'pearl',.055,2.4,5,3)
def c8_basque():
    """Satin that crosses the hips and dips in front."""
    p=gathered(S8(0).at,-98,98,9.25,[(-98,10.3),(-60,11.2),(-25,12.6),(0,13.1),(25,12.6),(60,11.2),(98,10.3)],[(-92,9.8,11),(92,9.8,11)],.18,.34,85,25,8,.22,(.03,.03),.08);yield from drape_(p,'satin','lining',.62,.05,rim=('hem',));q=gathered(S8(0).at,-98,98,9.2,[(-98,9.9),(-50,10.3),(0,11.3),(50,10.3),(98,9.9)],[(-94,9.6,8),(94,9.6,8)],.36,.26,73,15,9,.22,(.03,.03),.08);yield from drape_(q,'satin','lining',.66,.05,rim=('hem',))
def c8_over(grand=0):
    W=W8(grand);p=hang(W.at,lambda x:.178-.030*x,lambda x:.822+.030*x,9.5,lambda q:W.hem(q)-.05,11,.62,.24,.22,141,37,6,(.015,.015),.40,.25);yield from drape_(p,'satin','lining',.60,.08,rim=('hem','sides'))
def c8_bow(grand=0):
    ax=(np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,1.]));c=np.array([0,10.55,3.65]);yield from bigbow(c,(ax[0],ax[1],ax[2]),7.6,2.15,'satin',1.05,(-.55,-.35),(1.1,1.5),4,'lining',.06,.12,n=29,rows=13,base=.66);yield from bigbow(c+[0,.95,-.10],(ax[0],ax[1],ax[2]),6.4,1.55,'satin',.80,(-.1,.05),(1.9,2.2),7,'lining',.06,.12,n=25,rows=11,base=.60)
def c8_sleeve(side=1):
    ax=(5.95*side,0);a=np.linspace(0,TAU,29)[None]-pi/2;y=np.linspace(4.3,9.75,13)[:,None];y=y+np.where(y<4.5,-.16*abs(sin(7*a)),0)+np.where(y>9.6,.16*abs(sin(7*a)),0);p=armat(side,a,y,.10+.12*ease((4.9-y)/.6)+.20*ease((y-9.2)/.6));yield from cloth(p,'lace',2.4,closed=True,axis=ax);yield cord_(armat(side,a[0],4.55,.19),'pearlcloth',.045,5,closed=True)
    for b,h,z in ((side*.9,5.2,.30),(side*.3,6.8,.26),(side*1.4,7.7,.26),(side*.5,8.9,.28)):c=armat(side,np.array(b),np.array(h),np.array(.22));o=unit((c-[5.95*side,0,0])*[1,0,1]);yield from wirebow(c,frame(o),z)
def pearldrops(k=1):
    def f():
        for s in (-1,1):yield stud(s,'crystal',.17);yield stud(s,'pearl',.26*k,-1.36)
    return f
def c8_veil():yield from tulleveil('tulle',((3.6,2.0,.5),(8.2,3.1,.3)),edge='hemcord',seed=3)
WHITE=((8,1.,.86,.52,.22),(7,.78,.62,.52,.08),(5,.54,.36,.54,-.04))
ROSEY=((6,1.,.80,.60,.28),(5,.78,.56,.60,.14),(4,.56,.30,.64,0))
def bridebouquet(a,b,c,seed,size=1.75,trail=0):return lambda:bouquet([(a,ROSEY,1.10),(b,WHITE,1.0),(c,ROSEY,.92),(a,WHITE,.95)],'leaf','stem','ribbon',size,seed,core='pearl',trail=trail)
CELL8=dict(lining=('cloths',0),pearlcloth=('cloths',1),satinshoe=('cloths',2),ribbon=('cloths',3),hemcord=('cloths',1),pearl=('trims',0),silver=('trims',1),crystal=('trims',2),sole=('trims',3),rosea=('petals',0),roseb=('petals',1),leaf=('petals',2),stem=('petals',3))
def shoe(mat,h=1.2):return lambda:pumps(h,mat,'sole','stiletto',(23.12,23.42,22.70),.55,lining='lining')
parts|=table('chapel',dict(bodice=c8_bodice,skirt=c8_skirt,basque=c8_basque,over=c8_over,bow=c8_bow,sleeve=c8_sleeve,veil=c8_veil,bouquet=bridebouquet('rosea','roseb','rosea',3),earrings=pearldrops(),shoes=shoe('satinshoe'),fan=lambda:fan('fan','silver','silver'),handle=handle_('silver','pearl','lining')),CELL8)

# ================================================================ The Swan Vow
# Pearl and crystal embroidery in tall medallions on a trumpet skirt, with petals massed round the arms and all down the train.
def S9(g):return Trained([(9.0,3.34,2.29,2.29),(9.8,3.52,2.36,2.52),(10.8,3.88,2.44,2.86),(11.9,4.10,2.50,2.98),(13.0,4.18,2.50,2.94),(14.8,4.22,2.56,2.86),(17.0,4.45,2.80,3.05),(19.4,5.10,3.35,3.60),(22.0,6.15,4.20,4.50),(FRAMEHEM,7.50,5.20,5.60)],FRAMEHEM,1.4,.40)
def W9(g):return Trained([(9.0,3.34,2.29,2.29),(10.4,3.95,2.50,3.30),(12.5,4.80,2.80,4.30),(16.0,5.90,3.20,5.40),(20.5,7.30,3.80,6.70),(FRAMEHEM,8.90,4.60,8.00)],FRAMEHEM,10.4 if g else 2.8,.72)
B9=bodyat(S9(0));T9=front_top(2.75,1.62,2.15,2.9,.05)
def medallion(at,d,y0,y1,w,rng):
    """A pointed oval of pearls with a crystal heart and a branch above it."""
    s=np.linspace(0,TAU,49);m=(y0+y1)/2;h=(y1-y0)/2
    for k,r in ((1.,.125),(.74,.085)) if abs(d)<40 else ((1.,.125),):yield from pearls(at((d+w*k*sin(s)*(1-.25*cos(s)))/360,m-h*k*cos(s),.18),'pearl',r*1.15,3.0,5,3)
    c,e,g,o=place(at,d,m+.1*h,.20);yield from flower(c,o,h*.30,((8,1.,.95,.24,.06),),'pearlcloth','crystal',0,3,1,3,3);yield from jewel(c+o*.05,o,h*.10+.05,'silver','crystal')
    for i in range(8):b=TAU*i/8+.2;yield 'crystal',orb(at(np.array((d+w*.50*sin(b))/360),np.array(m-h*.50*cos(b)),np.array(.20)),[.07]*3,5,3)
    for s_ in (-1,1):
        for j in range(3):c,e,g,o=place(at,d,y0-.30-.55*j,.18);yield from curl(c,(e*s_,g,o),(0,0),-.9,.60-.10*j,1.9,.042,'silver',10,4)
    c,e,g,o=place(at,d,y0-2.05,.20);yield drop(c,.16,'crystal')
def s9_bodice():
    yield from shell(B9,T9,10.2,'baroque','lining',.12,5.2,rows=21,cols=97,start=(.5,0),edge='pearlcloth');t=np.linspace(-.5,.5,121);yield from pearls(B9(t,T9(t)-.02,.20),'pearl',.095,2.5,5,3)
    for s in (-1,1):
        for y,a,b in ((2.7,18,44),(4.0,14,50),(5.4,12,46),(6.9,10,38)):
            c,e,g,o=place(B9,s*a,y,.17);yield from curl(c,(e*s,g,o),(0,0),-.35,1.5,-2.3,.048,'silver',14,4);yield from curl(c,(e*s,g,o),(0,0),.5,1.0,2.4,.040,'silver',12,4);yield from flower(place(B9,s*b,y+.25,.17)[0],o,.30,((6,1.,.95,.30,.06),),'pearlcloth','crystal',.2,3,1,3,3)
    for y,z in ((3.6,.20),(4.9,.17),(6.2,.20),(7.6,.17),(9.0,.22)):c,e,g,o=place(B9,0,y,.18);yield from jewel(c,o,z,'silver','crystal')
    yield from scatter_(B9,np.random.default_rng(3),80,-.27,.27,2.4,9.8,.17,('crystal','pearl'));yield from buttonrow('pearl',3.2,9.6,17,.18,.10)
def s9_skirt(grand=0):
    S=S9(grand);rng=np.random.default_rng(12);yield from closed_skirt(S,9.6,S.hem,'baroque','lining',5.6,off=lambda t,y:.09+.12*ease((y-18)/6)*(.5+.5*pleat(TAU*8*t)),rows=29,cols=89,start=(.5,.3))
    for i,(d,y0,y1,w) in enumerate(((0,18.6,23.2,15),(-29,19.6,23.6,13),(29,19.6,23.6,13),(-56,20.0,23.8,12),(56,20.0,23.8,12))):yield from medallion(S.at,d,y0,y1,w,rng)
    for d in (-44,-15,15,44):yield from pearls(S.at(np.linspace(d*.72,d*1.0,41)/360,np.linspace(10.6,24.4,41),.17),'pearl',.085,3.8,5,3)
    t=np.linspace(0,1,161);yield from pearls(S.at(t,S.hem(t)-.75,.20),'pearl',.12,3.0,5,3);yield from scatter_(S.at,rng,110,-.22,.22,23.5,11.0,.17,('crystal','pearl','silver'),(.05,.10),1.6)
    c=S.place(0,10.9,.2);yield from jewel(c[0],c[3],.30,'silver','crystal')
def s9_sleeve(side=1):
    """Lace bands off the shoulders."""
    ax=(5.95*side,0);a=np.linspace(0,TAU,29)[None]-pi/2;y=np.linspace(2.35,4.7,7)[:,None];p=armat(side,a,y,.14);yield from cloth(p,'baroque',4.4,closed=True,axis=ax);q=armat(side,a,y,.05);yield lit(q[[0,-1]],'lining',.4,True,ax,n=-outwards(q,True,ax)[[0,-1]])
    for r in (0,-1):yield from pearls(p[r],'pearl',.095,2.6,5,3)
def s9_cape():
    """Silk petals massed in a wide roll round both arms and across the back."""
    H=np.array([[2.9,7.0,-4.1],[3.6,5.6,-4.0],[5.0,4.7,-3.3],[6.8,4.3,-2.0],[7.6,4.2,0],[6.9,4.3,2.1],[5.0,4.6,3.6],[2.6,5.0,4.4],[0,5.2,4.7]]);q=np.concatenate([H,(H*[-1,1,1])[-2::-1]]);t=np.linspace(0,1,35);R=1.25*(.80+.25*bell(t-.5,.36))*np.clip(np.minimum(t,1-t)/.05,.45,1)**.5;c=path(q,35);tan=unit(np.gradient(c,axis=0));out=unit(c*[1,0,1]);up=unit(np.cross(tan,out));up=up*np.where(up[:,1:2]<0,1,-1);out=unit(np.cross(up,tan));out=out*np.where((out*c*[1,0,1]).sum(1,keepdims=True)<0,-1,1);a=np.linspace(0,TAU,11)[None]
    p=c[:,None]+R[:,None,None]*(out[:,None]*cos(a)[...,None]*.8+up[:,None]*sin(a)[...,None]);n=out[:,None]*cos(a)[...,None]+up[:,None]*sin(a)[...,None];yield lit(p,'petalcloth',.50+.2*sin(5*a),True,n=n)
    P=[];O=[];Z=[];rng=np.random.default_rng(8)
    for i in range(1,34):
        for j,b in enumerate((-1.05,-.35,.35,1.05,1.75)):
            w=b+.35*(i%2)-.15;d=out[i]*cos(w)+up[i]*sin(w);P.append(c[i]+d*R[i]*np.array([.80,1,.80])+tan[i]*rng.uniform(-.2,.2));O.append(d);Z.append(.84+.16*sin(2.3*i+j))
    yield from petalmass(P,O,Z,('petala','petalb'),5,'pearlcloth')
def s9_train(grand=0):
    W=W9(grand);t0,t1=.205,.795;p=hang(W.at,lambda x:t0-.012*x,lambda x:t1+.012*x,9.9,lambda q:W.hem(q)-.15,9,.20,.14,.06,81,29,4,(.03,.03),.3);yield from drape_(p,'petalcloth','lining',.56,.07,rim=('hem',))
    P=[];O=[];Z=[];rows=17 if grand else 13
    for i in range(rows):
        k=(i+.6)/rows;m=int(8+7*k)
        for j in range(m):
            s=(j+.5*(i%2)+.25)/m;s=min(.985,s);r=(len(p)-1)*k**.92;u=(p.shape[1]-1)*s;a=p[int(r),int(u)];t=t0+(t1-t0)*s;y=9.9+(float(W.hem(np.array(t)))-9.9)*k**.92;c,e,g,o=W.place(t*360,min(y,float(W.hem(np.array(t)))-.3),0);P.append(a+o*.10);O.append(o-g*.35);Z.append(.86+.78*k)
    yield from petalmass(P,O,Z,('petala','petalb'),21,'pearlcloth')
def s9_veil():yield from tulleveil('tulle',((9.8,3.2,.3),),edge='hemcord',seed=6)
CELL9=dict(lining=('cloths',0),pearlcloth=('cloths',1),satinshoe=('cloths',2),ribbon=('cloths',3),petalcloth=('cloths',1),hemcord=('cloths',1),pearl=('trims',0),silver=('trims',1),crystal=('trims',2),sole=('trims',3),petala=('petals',0),petalb=('petals',1),leaf=('petals',2),stem=('petals',3))
parts|=table('swan',dict(bodice=s9_bodice,skirt=s9_skirt,sleeve=s9_sleeve,cape=s9_cape,train=s9_train,veil=s9_veil,bouquet=bridebouquet('petala','petalb','petala',7,1.70),earrings=pearldrops(1.1),shoes=shoe('satinshoe',.80),fan=lambda:fan('fan','silver','silver'),handle=handle_('silver','pearl','lining')),CELL9)

# ================================================================ The Organza Vow
# One shoulder of beads on bare net, blush lace in front, and organza skirts strewn with heaps of pearls. A length of organza lies round her left arm.
def S10(g):return Trained([(9.0,3.34,2.29,2.29),(9.8,3.52,2.36,2.52),(10.8,3.90,2.46,2.88),(11.9,4.12,2.56,3.00),(13.0,4.20,2.62,2.98),(16.0,4.35,2.90,3.10),(20.0,4.75,3.40,3.50),(FRAMEHEM,5.50,4.20,4.20)],FRAMEHEM,.8,.40)
def W10(g):return Trained([(9.0,3.34,2.29,2.29),(9.8,4.00,2.50,2.90),(10.8,5.60,2.95,4.10),(12.6,7.10,3.45,5.40),(16.0,8.40,4.10,6.60),(20.5,9.40,4.80,7.60),(FRAMEHEM,10.40,5.60,8.60)],FRAMEHEM,11.8 if g else 3.0,.80)
B10=bodyat(S10(0))
def T10(t):
    """Higher towards her right shoulder."""
    t=(np.asarray(t,float)+.5)%1-.5;return 2.35+.45*sin(TAU*t)-.25*np.exp(-((abs(t)-.10)/.06)**2)+.55*ease((abs(t)-.28)/.18)
def o_bodice():
    yield from shell(B10,T10,10.2,'blushcloth','lining',.10,rows=23,cols=97);t=np.linspace(-.5,.5,105)[None];k=np.linspace(0,1,21)[:,None];a=T10(t);p=B10(t,a+(10.2-a)*k,.14);yield from cloth(p,'lace',3.2,start=(.5,0),closed=True)
    rng=np.random.default_rng(31);yield from scatter_(B10,rng,170,-.30,.30,1.6,6.8,.20,('crystal','pearl','silver'),(.05,.115),1.4)
    for d,y,z in ((-46,2.0,.5),(-38,3.4,.42),(-20,2.6,.36),(40,3.4,.36),(-54,5.2,.38),(14,3.1,.30)):c,e,g,o=place(B10,d,y,.18);yield from cluster(c,(e,g,o),rng,7,'pearl',(.11,.19),z)
    # Organza pulled across the waist, from her left bust to the right hip.
    s=np.linspace(0,1,61)[None];k=np.linspace(0,1,17)[:,None];turn=-.27+.53*s;mid=8.3-3.5*s**1.2;w=1.25+.45*sin(pi*s);q=TAU*(3.2*k+.25*sin(3*s+2*k));p=B10(turn,mid+w*(k-.5)*2,.26+.10*(.5+.5*pleat(q))*np.minimum(1,np.minimum(k,1-k)/.12));yield lit(p,'organza',.72+.20*pleat(q));yield from buttonrow('pearl',3.4,9.6,16,.18,.10)
def o_yoke():
    """Bare net over her right shoulder, beaded thickly at the edge."""
    t=np.linspace(-.5,.5,81)[None];k=np.linspace(0,1,9)[:,None];top=.55-.30*np.sin(TAU*t)*-1;b=T10(t)+.15;p=onbody(t,top+(b-top)*k,.09);yield from cloth(p,'net',2.6,start=(.5,0),closed=True)
    rng=np.random.default_rng(17);yield from scatter_(onbody,rng,150,-.30,.24,2.3,.75,.15,('crystal','pearl','silver'),(.040,.090),1.8);yield from pearls(onbody(t[0],top[0],.12),'pearl',.055,2.6,5,3)
    for d,y,z in ((-68,1.15,.40),(-62,1.85,.36),(-88,1.4,.34),(-112,1.5,.32),(-50,1.45,.30)):c,e,g,o=place(onbody,d,y,.12);yield from cluster(c,(e,g,o),rng,7,'pearl',(.11,.18),z)
def o_skirt(grand=0):
    S=S10(grand);yield from laced_skirt(S,9.5,'lace',3.6,'blushcloth','lining',.12);rng=np.random.default_rng(23);yield from scatter_(S.at,rng,200,-.115,.115,10.2,23.6,.18,('crystal','silver','pearl'),(.05,.115),1.35)
    for d,y in ((0,14.5),(-9,18.4),(10,21.2)):
        c,e,g,o=S.place(d,y,.20);yield from jewel(c,o,.17,'silver','crystal')
        for i in range(8):b=TAU*i/8;yield 'crystal',orb(c+(e*cos(b)+g*sin(b))*.34,[.07]*3,5,3)
    for d,y,s in ((-12,16.4,1),(13,18.2,-1),(-6,21.6,1),(8,12.6,-1)):c,e,g,o=S.place(d,y,.20);yield from curl(c,(e*s,g,o),(0,0),-.4,2.0,-4.4,.050,'silver',20,4)
def o_over(grand=0):
    W=W10(grand);p=hang(W.at,lambda x:.128-.016*x,lambda x:.872+.016*x,9.5,lambda q:W.hem(q)-.05,17,.66,.26,.22,149,31,12,(.015,.015),.36,.35);o_over.p=p;yield from drape_(p,'organza','organzain',.62,.08,rim=('hem','sides'))
def o_pearls(grand=0):
    """Heaps of pearls along the opening and lost ones over the skirt."""
    W=W10(grand);list(o_over(grand));p=o_over.p;rng=np.random.default_rng(41);R,C=p.shape[:2];n=outwards(p)
    for s in (0,1):
        for i in range(12):
            r=int((R-1)*(.07+.80*i/11));u=int((C-1)*(.022+.030*((i*.618)%1)));u=u if s else C-1-u;c=p[r,u];o=unit(n[r,u]);e=unit(np.cross([0,1.,0],o));yield from cluster(c,(e,np.cross(o,e),o),rng,int(rng.integers(6,12)),'pearl',(.13,.25),.40+.30*rng.random(),5,4)
    v=[];w=[]
    for i in range(26):
        r=int((R-1)*rng.uniform(.10,.86));u=int((C-1)*rng.uniform(.06,.94));o=unit(n[r,u]);e=unit(np.cross([0,1.,.01],o));yield from cluster(p[r,u],(e,np.cross(o,e),o),rng,int(rng.integers(3,7)),'pearl' if i%4 else 'silver',(.09,.20),.38,5,3)
    from .core import join
    for i in range(170):r=int((R-1)*rng.random()**1.2*.95);u=int((C-1)*(rng.uniform(.005,.12) if i%2 else rng.uniform(.88,.995)));v.append(orb(p[r,u]+unit(n[r,u])*.05,[rng.uniform(.045,.10)]*3,4,3))
    yield 'crystal',join(v)
def o_sleeve(side=1):
    if side<0:return
    ax=(5.95*side,0);a=np.linspace(0,TAU,33)[None]-pi/2;y=np.linspace(2.3,6.6,9)[:,None];p=armat(side,a,y,.10);yield from cloth(p,'lace',2.6,closed=True,axis=ax);rng=np.random.default_rng(5);at=lambda t,y,o:armat(side,np.asarray(t)*TAU,y,o);yield from scatter_(at,rng,80,0,1,2.4,6.4,.16,('crystal','pearl'),(.05,.10))
    for b,h,z in ((side*1.2,2.7,.34),(side*.4,3.1,.30),(side*2.0,3.0,.30)):c=armat(side,np.array(b),np.array(h),np.array(.18));yield from cluster(c,frame(unit((c-[5.95*side,0,0])*[1,0,1])),rng,6,'pearl',(.11,.18),z)
    # The length of organza hangs in a loop below the elbow side.
    k=np.linspace(0,1,17)[:,None];q=TAU*(2.7*k+.25*sin(a+2*k));p=armat(side,a,3.5+(1.9+.55*cos(a-side*.6))*k,.30+.55*sin(pi*k)**.8+.10*pleat(q));yield lit(p,'organza',.62+.22*pleat(q),True,ax);m=outwards(p,True,ax);yield lit((p-m*.06)[::2],'organzain',.45,True,ax,n=-m[::2])
def o_band():
    """A band of crystals across the hair."""
    from . import celestial
    # The hair itself is measured, so the band lies on the locks from ear to ear and presses into them a little.
    hair=np.concatenate([np.asarray(getattr(m,'vertices',m),float).reshape(-1,8)[:,:3] for f in (celestial.scalp,celestial.bangs) for m_,m in f() if m_!='skin']);c=np.array([0,-5.2])
    a=np.linspace(-1.62,1.62,61);z=-1.15+.55*sin(a)**2;ha=np.arctan2(hair[:,0],c[1]-hair[:,1]);hr=np.hypot(hair[:,0],hair[:,1]-c[1])
    r=np.array([np.percentile(hr[(abs(ha-x)<.07)&(abs(hair[:,2]-w)<.6)],97) for x,w in zip(a,z)])
    r=np.array([np.average(r,weights=np.exp(-((a-x)/.13)**2)) for x in a]);w=np.linspace(-1,1,9);R=r[:,None]-.04+.20*np.sqrt(np.clip(1-w**2,0,1))
    p=np.stack(np.broadcast_arrays(R*sin(a)[:,None],c[1]-R*cos(a)[:,None],z[:,None]+.44*w*(1-.35*abs(a[:,None]/1.62)**4)),-1);o=np.stack([sin(a),-cos(a),0*a],1);n=unit(o[:,None]+w[:,None]*np.array([0,0,1.1]));yield 'silver',piece(p,n,.5+.4*sin(7*a)[:,None],.62+.25*w)
    for s in (0,-1):yield cord_(p[:,s]+o*.05,'silver',.055,5,(.5,.95))
    for i in range(3,58,3):yield from jewel(p[i,4]+o[i]*.03,o[i]-[0,0,.05],.21 if i%2 else .15,'silver','crystal' if i%2 else 'pearl')
def o_veil():yield from tulleveil('tulle',((11.4,3.8,.3),),edge='hemcord',seed=9)
CELL10=dict(lining=('cloths',0),blushcloth=('cloths',1),organzain=('cloths',2),ribbon=('cloths',3),satinshoe=('cloths',3),hemcord=('cloths',2),pearl=('trims',0),silver=('trims',1),crystal=('trims',2),sole=('trims',3),rosea=('petals',0),roseb=('petals',1),leaf=('petals',2),stem=('petals',3))
parts|=table('organza',dict(bodice=o_bodice,yoke=o_yoke,skirt=o_skirt,over=o_over,pearls=o_pearls,sleeve=o_sleeve,band=o_band,veil=o_veil,bouquet=bridebouquet('rosea','roseb','roseb',5,1.75,.5),earrings=pearldrops(1.1),shoes=shoe('satinshoe'),fan=lambda:fan('fan','silver','silver'),handle=handle_('silver','pearl','lining')),CELL10)
