"""Nocturne Brocade (Seraphina). High black satin bodice, woven silver damask, a pouffed bustle with a flat patterned bow and flounces that fall down one side."""
from .tailor import *
from .empress import skin as bare_skin,raised

G=Gown([[9.0,3.22,2.24,2.30],[9.7,3.42,2.36,2.85],[10.4,3.95,2.62,4.10],[11.3,4.65,3.05,5.65],[12.4,5.55,3.60,6.75],[13.8,6.60,4.35,7.45],[15.6,7.80,5.40,8.05],[17.8,9.10,6.60,8.95],[20.2,10.40,7.75,10.15],[22.2,11.35,8.55,11.10],[23.8,11.95,9.05,11.80]],tail=(.8,8.2),wide=(.5,.2,.4))
SCALE=5.2;KNOT=(-136,11.9)
def on(turn,y,off):return raised(torso(np.asarray(turn),np.asarray(y,float),off),np.asarray(y,float))

# ---------------------------------------------------------------- bodice
def bodice():
    from .finish import backseams,laced,onbody
    yield from laced(onbody,2.1,9.0,'velvet','satin','silver','silver',(.020,.030),8,'silver',.70,.16,4,.034);yield from backseams('silver',1.7,9.4,((.125,.075),(.225,.160)),.16,.026)
    y=np.linspace(0,1,21)[:,None];shine=panels(.54,((.060,.022),(.150,.100),(.300,.330),(.390,.440)),.22,.16)
    for k in (0,1):
        t=np.linspace(-.25,.25,53)+.5*k;h=1.05+(9.55+.8*bell(TAU*t,.34)*(k==0)-1.05)*y;p=on(np.broadcast_to(t[None],h.shape),np.minimum(h,9.9),.14+.28*np.clip((h-9.2)/.8,0,1))+np.stack([0*h,np.maximum(0,h-9.9),0*h],-1);m=grid(p)
        # The satin is gathered over the bust and drawn smooth at the waist.
        g=.09*pleat(TAU*(15*t[None]+.5*sin(9*t[None])))*bell(h-3.6,2.)*(k==0);m.vertices[:,4]=np.clip(shine(np.broadcast_to(t,h.shape),h)+g,.04,.96).ravel();yield 'satin',m
    yield from yoke('satin',.12);yield from highneck('satin',.02,1.30,.12,.58,'silver','edge')
    # A narrow frill runs down each side of the buttons.
    yy=np.linspace(1.15,9.2,61)
    for s in (-1,1):
        q=np.stack([torso(s*(.012+.030*k*np.interp(yy,[1,5,9.2],[1.,1.15,.6])),yy,.17+.09*k+.05*k*sin(TAU*yy*1.9+s)) for k in (0,.5,1)]);m=grid(q,reverse=s<0);m.vertices[:,4]=np.clip(.40+.24*np.linspace(0,1,3)[:,None]+.14*sin(TAU*yy*1.9+s)[None],0,1).ravel();yield 'satin',m
        yield 'silver',tube(q[-1],.028,4)
    for h in np.linspace(1.9,8.9,9):
        c=torso(0,h,.20);yield from jewel(c,[0,-.05,-1],.095,'silver','onyx')
def brooch():
    c=torso(0,1.02,.22);yield from jewel(c+[0,-.10,-.10],[0,-.12,-1],.27,'silver','onyx',(1.15,1.));a=np.linspace(0,TAU,13)[:-1]
    for b in a:yield 'silver',orb(c+[.42*cos(b)*1.12,-.10+.42*sin(b),-.06],[.06,.06,.05],5,3)
    for x,l in ((-.22,.42),(0,.62),(.22,.42)):yield beads([c+[x,.30,-.06],c+[x,.30+l*.7,-.06]],5,.036,'silver');yield drop(c+[x,.36+l,-.06],.095,'onyx')
def earrings():
    for s in (-1,1):
        c=np.array([s*4.16,-1.80,-2.35]);yield 'silver',orb(c,[.10,.15,.15],8,5)
        for h,r in ((.42,.13),(.86,.19)):yield from jewel(c+[s*.06,h,0],[s,0,-.3],r,'silver','onyx',(.8,1.2))
        yield drop(c+[s*.06,1.32,0],.11,'onyx')

# ---------------------------------------------------------------- arms
def sleeve(side=1):
    """Full satin head gathered into the elbow, then damask fitted to the wrist."""
    yield from capped(side,'satin');yield from puff(side,.92,5.55,.92,'satin',9,14+side,61,.50)
    yield armring(side,5.48,'velvet',.11,.18);yield from cloth_cuff(side,5.42,((.58,.22,12),),'satin','velvet',5+side,41,.0)
    y=np.linspace(5.35,10.75,13);m=fitted(side,y,.11,'damask')[1];a=np.linspace(0,1,29);m.vertices[:,3]=np.tile(abs((a*2.6+.2)%2-1)*.98+.01,13);m.vertices[:,4]=np.repeat(abs(((y-5.35)/SCALE+.1)%2-1)*.98+.01,29);yield 'damask',m
    for i,h in enumerate(np.linspace(8.3,10.4,5)):c,o=onarm(side,128,h,.14);yield 'onyx',orb(c,[.09,.09,.09],6,4)
    yield armring(side,10.72,'silver',.045,.13);yield from cuff(side,10.62,((.80,.26,9),),'edge',None,3+side,lean=.1)
def hands(side=1):return gloves(side,10.2,'glove',False)

# ---------------------------------------------------------------- skirt
def under(grand=0):yield from G.under('satin',grand,.26)
def hemsheet(grand):
    p,_=G.fall(-181,181,9.72,23.45,17,.42,.22,181,13,5,grand,(.004,.004),.10,.6,.05,rise=.9);return p
def pleats(grand=0):
    """The satin skirt and its pressed lower border."""
    p=hemsheet(grand);yield from G.lined(p,'satin',base=.50,up=((.08,.4),),grand=grand);c=Cover(G,grand).add(p)
    yield from pleated(G,c,'satin',[(-122,20.3),(-60,20.0),(0,19.8),(60,20.0),(122,20.3)],[(-122,23.62),(0,23.62),(122,23.62)],46,-122,122,.30,.30,seed=2,base=.60)
    a=np.linspace(-118,118,131)/360;h=19.95+.35*(abs(a*360)/120)**2;q=np.stack([G.surface(a,h-.5+z*1.0,.0,grand) for z in (0,.4,.75,1)]);q=shift(q,c.at(q,3)+np.array([.10,.16,.20,.18])[:,None]);yield from strip(q,'lace',7.5,v=(.30,1));yield 'velvet',uv(tube(q[0],.10,5),None,(.4,.8))
def frontpanel(grand=0):
    """One broad length of damask, cut wider towards the hem. The pattern stays centred on it."""
    c=Cover(G,grand).add(hemsheet(grand));w=lambda t:15+21*t**.8;s=np.linspace(-1,1,49)[None];t=np.linspace(0,1,23)[:,None];y=9.75+10.1*t;p=G.surface(s*w(t)/360,y,.12+.20*np.minimum(1,t/.3)+.10*cos(TAU*1.5*s)*t,grand);p=shift(p,np.maximum(0,c.at(p,4)+.14-G.land(p,grand)));yield from patterned(p,'damask',SCALE)
    for e in (0,-1):yield 'velvet',uv(tube(p[:,e]+unit(p[:,e]*[1,0,1])*.03,.13,6),None,(.35,.75));yield 'silver',tube(p[:,e]+unit(p[:,e]*[1,0,1])*.14,.040,4)
SIDE=dict(right=((19.4,3.6,-128,-31,13),(17.3,3.4,-126,-28,12),(15.2,3.3,-122,-25,11),(13.2,3.1,-116,-22,10),(11.3,2.9,-108,-19,9)),left=((19.0,4.0,30,126,12),(16.0,4.2,27,122,11),(12.9,4.2,22,116,10)))
def sideflounces(grand,_c={}):
    """Flounces climb towards the bustle. The wearer's right has five narrow ones, the left three deep ones."""
    if grand in _c:return _c[grand]
    c=Cover(G,grand).add(hemsheet(grand));out=[]
    for s,rows in ((-1,SIDE['right']),(1,SIDE['left'])):
        for i,(y,l,lo,hi,n) in enumerate(rows):
            near,far=(hi,lo) if s<0 else (lo,hi);L=[(near,y+1.35),(near+(far-near)*.35,y+.55),(near+(far-near)*.7,y-.45),(far,y-1.5)];p,_=ruffle(G,c,sorted(L),[(min(lo,hi),l*(.95 if s<0 else .8)),((lo+hi)/2,l),(max(lo,hi),l*(.8 if s<0 else .95))],n,lo,hi,depth=.48,flare=.72,cols=n*5+1,rows=7,seed=60+i+10*(s>0),ends=(.04,.04),wave=.05,lean=2*s);c.add(p);out.append(p)
    _c[grand]=out;return out
def flounces(grand=0):
    for p in sideflounces(grand):yield from G.lined(p,'satin',base=.54,up=((.25,.14),),gap=.08,grand=grand);yield edgecord(G,p,'silver',.030,None,-1,.03)
def tailsheet(grand):
    """Patterned train. It is seamed to the satin below the bustle and spreads on the floor."""
    p,_=G.fall(118,242,12.6,[(118,22.3),(134,23.2),(156,23.5),(180,23.6),(204,23.5),(226,23.2),(242,22.3)],8,.62,.55,97,17,9,grand,(.05,.05),.35,.5,.30,rise=.7);c=Cover(G,grand).add(hemsheet(grand),*sideflounces(grand));return shift(p,np.maximum(0,c.at(p,2)+.10-G.land(p,grand)))
def train(grand=0):
    p=tailsheet(grand);yield from G.lined(p,'satin',base=.48,up=((.08,.35),(.20,.7)),grand=grand);c=Cover(G,grand).add(p)
    # A deep damask border, two satin rows above it, and a lace edge that touches the ground.
    k=11;q=[path(p[k:,j]+normals(p,False)[k:,j]*.06,9) for j in range(p.shape[1])];yield from patterned(np.stack(q,1),'damask',SCALE)
    yield from hemlace(G,c,p,'lace',8.,.8)
    yield from trainrows(grand,c)
def trainrows(grand,c):
    for i,(y,l,lo,hi,n) in enumerate(((18.4,2.5,121,239,13),(16.2,2.6,124,236,12))):yield from flounced(G,c,festoon([(lo,y-.6),(150,y+.2),(180,y+.5),(212,y+.1),(hi,y-.7)],(lo,146,186,216,hi),.35),l,n,lo,hi,'satin',None,depth=.44,flare=.55,cols=n*5+1,rows=6,seed=90+i,base=.56)
def bustlesheets(grand,_c={}):
    if grand in _c:return _c[grand]
    c=Cover(G,grand).add(hemsheet(grand),*sideflounces(grand),tailsheet(grand));out=[]
    for lo,hi,L,hips,l,d,cols,rows,s in ((-24,-150,[(-150,17.4),(-128,16.2),(-104,14.2),(-78,12.9),(-50,12.0),(-24,11.4)],[(-130,11.4,13),(-34,9.6,8)],.65,1.0,81,17,1),(24,150,[(24,11.6),(50,12.5),(78,13.7),(104,15.4),(128,17.0),(150,17.9)],[(128,10.8,13),(34,9.6,8)],.65,1.0,81,17,2),
                                       (112,250,[(112,14.6),(132,16.6),(156,17.7),(184,18.0),(210,17.3),(232,16.1),(250,14.2)],[(128,10.4,16),(226,11.2,19),(178,9.5,15)],1.30,2.1,97,19,3)):
        a,b=min(lo,hi),max(lo,hi);p,_=G.swag(a,b,9.62,sorted(L),hips,l,d,cols,rows,s,grand,.95,(.05,.05),.10,tuck=.9,rest=1.2);p=soften(shift(p,np.maximum(0,c.at(p,2)+.16-G.land(p,grand))*np.linspace(0,1,rows)[:,None]**.6),1);c.add(p);out.append(p)
    _c[grand]=out;return out
def bustle(grand=0):
    """Smooth satin is swept from the front of the waist to the back, where it is caught up in one deep pouf."""
    for p in bustlesheets(grand):yield from G.lined(p,'satin',base=.56,grand=grand,gap=.28)
def bow(grand=0):
    """The great patterned bow sits where the right side meets the back. Two broad tails run down over the flounces."""
    # The satin rows of the train count as well. The tails lie on them instead of going through.
    c=Cover(G,grand).add(hemsheet(grand),*sideflounces(grand),tailsheet(grand),*bustlesheets(grand));c.add(*[m.vertices[:,:3].reshape(1,-1,3) for _,m in trainrows(grand,Cover(G,grand).add(tailsheet(grand)))])
    for i,(a0,a1,y1,k) in enumerate(((-178,-146,21.6,1),(-134,-108,20.2,2))):
        m=KNOT[0];n=11;t=np.linspace(0,1,27)[:,None];s=np.linspace(0,1,n)[None];f=ease(np.minimum(1,t/.85))**.8;lo=m-4+(a0-m+4)*f;hi=m+4+(a1-m-4)*f;y=KNOT[1]+(y1+(.9*(s-.5) if i else -.9*(s-.5))-KNOT[1])*t;p=G.surface((lo+(hi-lo)*s)/360,y,.2,grand);p=soften(shift(p,c.at(p,4)+c.clear(p,.16)-.2+.16*pleat(TAU*(1.3*s+.2*i))*np.minimum(1,t*3)),1);p[...,1]=np.minimum(p[...,1],23.6);yield from patterned(p,'damask',SCALE,back='velvet')
        for e in (0,-1):yield 'silver',tube(p[:,e]+unit(p[:,e]*[1,0,1])*.05,.045,4)
        yield 'silver',tube(p[-1]+unit(p[-1]*[1,0,1])*.05,.045,4)
    q,e,d,o=c.on(KNOT[0],KNOT[1]-.1,.35);o=unit(unit(o*[1,0,1])+[0,-.18,0]);e=unit(e-o*(e@o));d=np.cross(o,e);d=d*np.sign(d[1]);yield from bigbow(q+o*.15,(e,d,o),4.5,1.75,'damask',.75,(-.55,-.15),(.9,.6),7,'velvet',.10,.40,(.24,.46,.46),((2.1,1.1,.12),),woven=3.6,center='satin')
def belt():
    p=torso(np.linspace(0,1,97)[None],8.95+.75*np.linspace(0,1,5)[:,None],.25+.05*sin(pi*np.linspace(0,1,5))[:,None]);m=grid(p,True);m.vertices[:,4]=np.repeat([.30,.55,.62,.5,.3],97);yield 'velvet',m
    for r in (0,-1):yield 'silver',tube(p[r],.032,4)
def footwear():return shoes('satin','silver','onyx')

# ---------------------------------------------------------------- comb, wrap, fan
def comb(raised=1):
    """Jeweled comb with one black flower and two short plumes."""
    c=onhead(np.array([[3.7,-8.0,-1.6]]),.10)[0] if raised else onhead(np.array([[3.9,-7.6,-1.4]]),.25)[0];o=unit(c-[0,-4.6,.3]);e,d,_=ax=frame(o,(.3,-1,.2))
    for k in (-1,1):
        for x,y,a,l,b in ((.15,-.25,-.7,1.5,2.7),(.2,.3,.5,1.5,-2.6),(.55,.0,-.1,1.1,2.4)):yield from curl(c,(e*k,d,o),(x,y),a,l,b,.075,'silver',13,5,.10)
    yield from flower(c+o*.16,o,.95,PEONY,'nightbloom','silver',0,11,4,cols=4);yield from jewel(c+o*.52,o,.17,'silver','onyx')
    for i,(x,y) in enumerate(((-.95,-.35),(.95,-.30),(-.55,.75),(.60,.80))):yield from jewel(c+e*x+d*y+o*.14,o,.12,'silver','onyx');yield leaf(c+e*x*.4+d*y*.4+o*.04,e*x+d*y,o,1.05,'nightbloom',.26)
    for i,(x,h,w) in enumerate(((-.2,2.5,.55),(.7,2.0,.48))):yield from plume([c-o*.05,c-d*h*.5+e*x*.5+o*.35,c-d*h*.9+e*x+o*.7+[0,0,.35],c-d*h+e*(x+.4)+o*.9+[0,.1,.9]],e,w,'feather',16,.3,None)
def stole():return wrap('wrap','silver',1.25,.25)
def leafs():return fan('fan','silver','silver')
def grip():return handle('silver','onyx','satin')
parts=dict(skin=bare_skin,bodice=bodice,brooch=brooch,belt=belt,earrings=earrings,shoulder=shoulder,bare=bare,sleeve=sleeve,glove=hands,under=under,pleats=pleats,frontpanel=frontpanel,flounces=flounces,train=train,bustle=bustle,bow=bow,shoes=footwear,comb=comb,stole=stole,fan=leafs,handle=grip)
parts=shared(parts,dict(glove=('cloths',0),velvet=('cloths',1),edge=('cloths',2),feather=('cloths',3),silver=('trims',0),onyx=('trims',1),nightbloom=('trims',2)))
