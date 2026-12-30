"""Verdant Estate (Rudbeckia). A country aristocrat: tailored green jacket over ivory, brown and gold corset, overskirt caught up in striped hip bows."""
from .coiffure import drawn_back
from .tailor import *
from . import couturiere as rc
from .empress import skin as bare_skin,raised
from .finish import pouf,heading

G=Gown([[9.0,3.25,2.26,2.28],[9.7,3.45,2.42,2.65],[10.4,4.15,2.82,3.55],[11.3,5.30,3.50,4.70],[12.4,6.65,4.30,5.70],[13.8,8.05,5.20,6.70],[15.6,9.30,6.30,7.70],[17.8,10.45,7.40,8.80],[20.2,11.60,8.45,10.05],[22.2,12.40,9.15,11.00],[23.8,12.90,9.55,11.60]],tail=(.6,5.6),wide=(.5,.2,.4))
HIP=(60,14.1)
def on(turn,y,off):return raised(torso(np.asarray(turn),np.asarray(y,float),off),np.asarray(y,float))
def gap(y):
    """Half width of the ivory front between the jacket edges, as a share of a turn."""
    return np.interp(y,[.9,2.2,4.2,6.4,8.,9.8],[.040,.066,.078,.064,.052,.046])

# ---------------------------------------------------------------- jacket
def bodice():
    from .finish import backseams,buttonrow
    yield from backseams('metal',1.8,9.2,off=.22,r=.028);yield from buttonrow('metal',1.9,8.9,9,.24,.14,'green')
    y=np.linspace(0,1,20)[:,None];shine=panels(.52,((.150,.105),(.255,.245),(.385,.440)),.20,.14)
    for lo,hi in ((-.25,0),(0,.25),(.25,.75)):
        if lo==.25:t=np.broadcast_to(np.linspace(.25,.75,65)[None],(20,65));h=1.0+8.8*y*np.ones((1,65))
        else:
            h=1.0+8.8*y*np.ones((1,27));e=gap(h);k=np.linspace(0,1,27)[None];t=-.25+(.25-e)*k if hi==0 else e+(.25-e)*k
        p=on(t,h,.20+.24*np.clip((h-9.2)/.8,0,1));m=grid(p);m.vertices[:,4]=np.clip(shine(t,h),.05,.95).ravel();yield 'green',m
    yield from yoke('green',.15,1.5)
    # Ivory shirt front in fine tucks.
    t=np.linspace(-.085,.085,41)[None];h=.8+9.0*np.linspace(0,1,12)[:,None];p=on(t+0*h,h+0*t,.10);m=grid(p);m.vertices[:,4]=np.clip(.66+.16*cos(TAU*t*150)+0*h,0,1).ravel();yield 'white',m
def lacing():
    """Gold lattice borders the opening. A gathered green frill stands beside it from the shoulder to the corset."""
    y=np.linspace(1.15,6.7,31)
    for s in (-1,1):
        q=np.stack([on(s*(gap(y)-.004+.030*k),y,.25) for k in np.linspace(0,1,4)]);yield from strip(q,'band',5.,reverse=s<0)
        for e in (0,-1):yield 'metal',tube(q[e]+unit(q[e]*[1,0,1])*.03,.035,4)
        yy=np.linspace(.75,6.6,73);ph=TAU*yy*2.7;w=np.interp(yy,[.75,2,5,6.6],[1.25,1.35,.95,.35]);b=on(s*(gap(yy)+.030),yy,.26);d=on(s*(gap(yy)+.065),yy,.24)-b;d=unit(d);o=unit(b*[1,0,1]);q=np.stack([b+d*(w*k)[:,None]+o*((.10+.22*k+.13*k*sin(ph)))[:,None]-np.array([0,.30,0])*(k*bell(yy-.9,.7))[:,None] for k in (0,.35,.7,1.)])
        for name,g in twosided(q,'pleats',np.clip(.38+.22*np.linspace(0,1,4)[:,None]+.24*sin(ph)[None],0,1),.03,'green'):yield name,g
def waist():
    """Ribbed brown corset with a pointed front, laced with ribbon over an ivory insert."""
    for s in (-1,1):
        k=np.linspace(0,1,33)[None];y=np.linspace(0,1,13)[:,None];t=.026+.224*k;top=6.9-.55*bell(t,.05)-.25*k;low=9.55+1.35*np.exp(-(t/.055)**1.5);h=top+(low-top)*y;p=torso(s*t+0*h,np.minimum(h,9.9),.30+.24*np.clip((h-9.1)/.8,0,1))+np.stack([0*h,np.maximum(0,h-9.9),-.30*np.maximum(0,h-9.9)],-1);m=grid(p,reverse=s<0);m.vertices[:,4]=np.clip(.52+.24*pleat(TAU*k*8.5)-.12*k+0*h,0,1).ravel();yield 'brown',m
        for q in (p[0],p[-1],p[:,0]):yield 'metal',tube(q+unit(q*[1,0,1])*.03,.045,5)
    y=np.linspace(0,1,13)[:,None];s=np.linspace(-1,1,9)[None];h=6.75+4.15*y;p=torso(.028*s+0*h,np.minimum(h,9.9)+0*s,.27+.24*np.clip((h-9.1)/.8,0,1))+np.stack([0*h+0*s,np.maximum(0,h-9.9)+0*s,-.30*np.maximum(0,h-9.9)+0*s],-1);m=grid(p);m.vertices[:,4]=np.clip(.68+.10*cos(TAU*1.5*s)+0*h,0,1).ravel();yield 'white',m
    for i,h in enumerate((7.25,8.05,8.85,9.6)):
        c=torso(0,h,.44+.12*max(0,h-9));w=.74-.09*i;yield from bow(c,frame([0,-.05,-1]),w,.24,'white',.13,[(-.22,.42,.09),(.25,.38,.09)],-.05,i,None,.3,9,4)
    # Gold filigree on the point.
    c=torso(0,9.85,.62)+[0,.35,-.12];ax=frame([0,-.18,-1])
    for k in (-1,1):
        for x,yv,a,l,b in ((.05,-.25,-.35,1.15,2.6),(.05,.10,.45,1.05,-2.6),(.45,-.1,.1,.8,2.4)):yield from curl(c,(ax[0]*k,ax[1],ax[2]),(x,yv),a,l,b,.055,'metal',13,5,.08)
    yield from jewel(c,ax[2],.14,'metal','emerald')
def back():
    """The jacket ends behind in two short pleated tabs under a modest bow."""
    for s in (-1,1):
        k=np.linspace(0,1,17)[None];t=np.linspace(0,1,7)[:,None];a=(180+s*(3+34*k))/360;p=G.surface(a,9.35+(2.0-.7*k)*t,.42+.13*t*pleat(TAU*3.5*k),0);p=Cover(G,0).add(*oversheets(0)).rest(p,.22+.10*t*pleat(TAU*3.5*k),4)
        for name,m in twosided(p,'green',np.clip(.50+.20*pleat(TAU*3.5*k)*t+.08*t,0,1),.04):yield name,m
        yield 'metal',tube(p[-1]+unit(p[-1]*[1,0,1])*.03,.045,5)
    c=torso(.5,9.05,.40);yield from bigbow(c,frame([0,-.15,1]),1.9,.75,'stripe',.35,(-.2,-.2),(.35,.3),3,'green',.08,.35,(.30,.5,.42),((1.5,.45,.35),(1.4,.42,-.35)),n=17,rows=9)
def jabot():
    """Ivory falls in three gathered layers from a raised collar."""
    yield from highneck('white',.0,.62,.13,.66);a=np.linspace(0,TAU,73);b,_=band('white',.10,.14,.16);b=path(b[0],73);o=unit(b*[1,0,1]);ph=16*a
    for z0,z1,dy in ((.02,.34,-.36),(.02,.42,.34)):q=np.stack([b+o*(z0+(z1-z0)*k)+np.array([0,1,0])*dy*k+o*(.09*k*sin(ph))[:,None] for k in (0,.5,1.)]);yield from twosided(q,'white',np.clip(.55+.2*np.linspace(0,1,3)[:,None]+.18*sin(ph)[None],0,1),.02)
    for i,(y0,l,w) in enumerate(((1.05,4.6,.135),(1.0,3.35,.115),(.95,2.1,.090))):
        s=np.linspace(-1,1,41)[None];t=np.linspace(0,1,9)[:,None];ph=TAU*(3.6*s+.25*i);f=pleat(ph)*np.ones_like(t);y=y0+l*t*(1-.42*abs(s)**1.5)+.14*t*f;x=w*s*(.30+.70*t**.8);p=on(x,y,.32+.13*(2-i)*0+.13*i+.30*sin(pi*t*.6)+.16*f*t);yield from twosided(p,'white',np.clip(.60+.16*t+.22*f*(.3+.7*t),0,1),.03);yield from strip(np.stack([p[-1]+[0,-.10,-.03],p[-1]+[0,.10,-.05],p[-1]+[0,.32,-.06]]),'lace',4.,v=(.62,1))
def brooch():
    c=torso(0,1.05,.42)+[0,-.02,-.32];yield from jewel(c,[0,-.12,-1],.34,'metal','emerald',(1,1.22));a=np.linspace(0,TAU,15)[:-1]
    for b in a:yield 'metal',orb(c+[.50*cos(b),.60*sin(b),.02],[.075,.075,.06],5,3)
    yield drop(c+[0,.86,-.02],.13,'pearl')
def earrings():
    for s in (-1,1):c=np.array([s*4.16,-1.80,-2.35]);yield 'metal',orb(c,[.11,.16,.16],8,5);yield 'emerald',orb(c+[s*.09,0,0],[.07,.10,.10],7,5,True);yield drop(c+[s*.03,.46,0],.13,'pearl')

# ---------------------------------------------------------------- arms
def sleeve(side=1):
    yield from capped(side,'green',.13);y=np.r_[1.3,1.7,2.2,2.8,3.4,4.0,4.6,5.1,5.5];m=fitted(side,y,lambda h:.15+.012*sin(5*h)*ease((h-1.6)/1.),'green')[1];a=np.tile(np.linspace(0,TAU,29),len(y));m.vertices[:,4]=np.clip(.54+.13*cos(a-side*.7)+.03*sin(5*m.vertices[:,1]+sin(a)),0,1);yield 'green',m
    # A gathered shoulder frill, then ivory cuffs below a green one.
    yield from cuff(side,5.62,((3.05,1.25,8),(2.10,1.02,9)),'lace','white',5+side,lean=.35);yield from cloth_cuff(side,5.40,((1.15,1.42,10),),'pleats','green',7+side,57,.25);yield from cloth_cuff(side,5.46,((-.42,.24,14),),'pleats','green',9+side,49,.0)
    for h in (5.36,5.56):yield armring(side,h,'metal',.045,.25)
    c,o=onarm(side,118,5.6,.42);yield from bigbow(c,frame(o+[0,-.1,0]),1.05,.46,'stripe',.22,(-.12,-.1),(.2,.2),5,'green',.08,.35,(.30,.5,.42),((.95,.26,.3),),n=13,rows=7)
def hands(side=1):return gloves(side,8.6,'glove')

# ---------------------------------------------------------------- skirt
def opening(y):return np.interp(y,[9.7,12,16,20,23.8],[17,22,27,31,33])
# The hem of the petticoat lies further in with the train, so that no fold of it comes through the gold on a saddle.
def under(grand=0):yield from G.under('white',grand,.52,-1.1-.5*ease((np.r_[np.linspace(8.95,23.2,10),23.7][:,None]-17)/4) if grand else -.62)
def front(grand=0):
    """Pressed ivory skirt between the green panels, with a pointed lace panel and two gathered rows at the floor."""
    # The rows lie flat towards their ends, where the green panels and the gold hem close over them.
    c=Cover(G,grand);yield from pleated(G,c,'white',9.75,23.5,22,-40,40,.20,.10,seed=1,base=.70,rows=9)
    yield from flounced(G,c,21.4,2.15,13,-36,36,'white',None,depth=.30,flare=.35,cols=79,rows=5,seed=2,base=.66,ends=(.16,.16));yield from flounced(G,c,[(-36,19.7),(0,20.0),(36,19.7)],1.85,12,-36,36,'white',None,depth=.28,flare=.32,cols=73,rows=5,seed=3,base=.68,ends=(.16,.16))
    yield from lacetier(G,c,[(-37,17.0),(0,18.2),(37,17.0)],[(-37,2.9),(-22,3.1),(-10,3.6),(0,4.5),(10,3.6),(22,3.1),(37,2.9)],7,-37,37,'lace',7.,'white',depth=.22,flare=.30,cols=61,rows=9,seed=4,ends=(.16,.16))
def panelsheet(grand,_c={}):
    if grand not in _c:
        lo=lambda t:opening(9.75+12.2*t);hi=lambda t:360-opening(9.75+12.2*t);p,_=G.fall(lo,hi,9.72,21.6,17,.60,.55,175,16,11,grand,(0,0),.30,.55,.10,rise=.5);d=abs((np.degrees(np.arctan2(p[...,0],-p[...,2]))+180)%360-180);lie=np.linspace(0,1,16)[:,None];p=shift(p,np.maximum(0,.98*ease(np.minimum(1,lie/.25))*(1-ease((d-46)/14))-G.land(p,grand)));_c[grand]=p
    return _c[grand]
def skirt(grand=0):
    """Green panels with corded steps above a broad hem of antique gold."""
    p=panelsheet(grand);yield from G.lined(p,'green','gold',base=.50,up=((.08,.4),),grand=grand);c=Cover(G,grand).add(p)
    lo,hi=opening(21.6),360-opening(21.6);yield from flounced(G,c,20.75,2.80,27,lo,hi,'gold',None,depth=.34,flare=.42,cols=175,rows=6,seed=5,ends=(0,0),wave=0,base=.54)
    
    # Three gold cords run round above the hem. They follow the cloth, so they never break.
    for i,r in ((-2,.060),(-3,.038)):yield 'metal',uv(tube(c.rest(soften(p,1)[i,4:171],.07,1),r,5),None,(.45,.92))
    for e in (1,-1):
        i=np.arange(1,5) if e>0 else np.arange(173,169,-1);q=(p+normals(p,False)*.06)[2:-1,i].transpose(1,0,2)
        for k in (0,1,2):yield 'metal',tube(q[k],.05,4)
def oversheets(grand,_c={}):
    """Three lengths of green silk: one from the point to each hip, one deep fall behind."""
    if grand in _c:return _c[grand]
    c=Cover(G,grand).add(panelsheet(grand));out=[]
    for s in (-1,1):
        L=[(s*7,10.2),(s*17,12.0),(s*32,14.2),(s*48,15.5),(s*HIP[0],15.9),(s*80,15.3),(s*104,14.6)];p,_=G.swag(min(s*7,s*104),max(s*7,s*104),9.62,sorted(L),[(s*HIP[0],HIP[1]-.3,10),(s*20,9.5,7),(s*92,9.6,7)],1.25,.95,69,17,20+s,grand,.95,(.03,.03),.08,tuck=.8,rest=1.0);p=soften(p,1);c.add(p);out.append(p)
    p=pouf(G,74,286,9.62,[(74,15.4),(96,16.2),(126,17.4),(154,18.2),(180,18.5),(206,18.2),(234,17.4),(264,16.2),(286,15.4)],15,1.55,.50,30,grand,19,scallop=3);p=shift(p,np.maximum(0,c.at(p,2)+.14-G.land(p,grand))*np.linspace(0,1,19)[:,None]**.6);c.add(p);out.append(p);_c[grand]=out;return out
def overskirt(grand=0):
    c=Cover(G,grand).add(panelsheet(grand),*oversheets(grand))
    for i,p in enumerate(oversheets(grand)):
        yield from G.lined(p,'green',base=.56,grand=grand,gap=.26);yield from border(G,c,p,'band',5.,.80);yield edgecord(G,p,'metal',.045,None,-1,.08)
        # Knife pleats stand out from under the band.
        e=p[-1];n=e.shape[0];q=np.repeat(e,2,0)[:-1];q[1::2]=(e[:-1]+e[1:])/2;saw=np.tile([0,1.],n)[:2*n-1];o=unit(q*[1,0,1]);r=np.stack([q-o*.10-[0,.25,0],q+[0,.35,0]+o*(.02+.10*saw)[:,None],q+[0,.95,0]+o*(.04+.16*saw)[:,None]]);r[1:]=c.rest(r[1:],.05,1);yield from twosided(r,'pleats',np.clip(.30+.42*saw[None]*np.ones((3,1)),0,1),.03)
def swagged(grand=0):
    """Ivory cloth hangs in a deep curve between the two hip bows."""
    c=Cover(G,grand).add(panelsheet(grand),G.surface(np.linspace(-.12,.12,41)[None],np.linspace(9.8,20,30)[:,None],.45,grand),*oversheets(grand)[:2]);p=curtain(G,c,-HIP[0],HIP[0],[(-60,13.9),(-42,14.8),(-20,15.9),(0,16.2),(20,15.9),(42,14.8),(60,13.9)],[(-60,15.0),(-44,17.7),(-22,19.8),(0,20.4),(22,19.8),(44,17.7),(60,15.0)],.50,2.6,.17,seed=6);yield from G.lined(p,'white',base=.66,grand=grand,gap=.2,up=((.08,.3),))
def bows(grand=0):
    """Striped bows on the hips. Pleated fans of the same silk fall from each knot."""
    c=Cover(G,grand).add(panelsheet(grand),*oversheets(grand))
    for s in (-1,1):
        ends=((44,64,20.0,2.6),(62,88,21.2,3.0)) if s>0 else ((-64,-44,20.6,2.6),(-88,-62,19.6,3.0));yield from tails(G,c,(s*HIP[0],HIP[1]+.3),ends,'stripe','green',60+s,depth=.30,cols=25,rows=13,base=.56,u=None,cut=.5)
        q,e,d,o=c.on(s*HIP[0],HIP[1]+.2,.25);o=unit(unit(o*[1,0,1])+[0,-.2,0]);e=unit(e-o*(e@o));d=np.cross(o,e);d=d*np.sign(d[1]);yield from bigbow(q+o*.15,(e,d,o),2.75,1.15,'stripe',.55,(-.5,-.4),(.55,.5),62+s,'green',.08,.40,(.28,.5,.46),((1.9,.65,.3),),n=19,rows=9);yield from jewel(q+o*.98,o,.17,'metal','emerald')
def footwear():return shoes('brown','metal','emerald')

# ---------------------------------------------------------------- hair
def crown():
    """Hair is drawn back loosely, with a plait over the crown."""
    yield from drawn_back();t=np.linspace(-1,1,11);yield from braid(onhead(np.stack([4.4*sin(t*1.7),-6.75-.5*cos(t*pi/2),.4+4.2*cos(t*1.7)],1),.28),.80,('honey','flax','honey'),7,n=66,sides=6)
def lengths():
    """Soft waves, not curls: broad locks in two layers over a smooth ground. Two more come forward over the collarbones."""
    yield from tresses([(x,z,y,1.22,0) for x,z,y in ((-4.3,2.2,5.6),(-3.0,3.9,7.2),(-1.5,4.45,7.9),(0,4.6,8.1),(1.5,4.45,7.7),(3.0,3.9,7.0),(4.3,2.2,5.4))],('honey','flax'),.40,7.6,.3,start=-7.7)
    yield from tresses([(x,z,y,w,2.3) for x,z,y,w in ((-4.75,1.2,6.3,.92),(-3.75,3.35,8.2,1.12),(-2.25,4.35,9.1,1.20),(-.75,4.7,8.5,1.16),(.8,4.7,9.3,1.22),(2.3,4.35,8.6,1.18),(3.75,3.35,8.0,1.10),(4.75,1.2,6.0,.90))],('flax','honey','flax'),.46,7.6,.3,start=-7.7)
    yield from tresses([(-1.5,4.75,7.4,.66,3.7),(1.55,4.75,7.0,.62,3.7),(3.2,4.0,6.6,.56,3.5)],('honey','flax'),.46,7.6,.3,n=30,start=-7.5)
def locks():
    for s in (-1,1):
        for q,w,m,k in (([[3.7,-6.9,-2.6],[4.25,-4.9,-2.7],[4.45,-2.8,-2.5],[4.35,-.8,-2.9],[4.25,1.2,-3.35],[3.9,3.2+.4*s,-3.55]],.60,'honey',.4),([[3.9,-6.4,-1.6],[4.45,-4.4,-1.6],[4.75,-2.2,-1.5],[4.75,-.3,-2.2],[4.70,1.0,-2.75],[4.45,2.1,-3.1]],.52,'flax',2.0)):yield from waved(np.array(q)*[s,1,1],w,m,.30,1.7,k+s,36,.42,8,(0,0,1))
def flower_(raised=1):
    """White rose at the wearer's left temple with leaves, a green ribbon and strings of pearl."""
    c=onhead(np.array([[4.0,-6.9,-1.9]]),.62)[0];o=unit(c-[0,-4.6,.3]);ax=frame(o,(0,-1,.1));e,d,_=ax
    yield from bow(c+d*.5+e*.35-o*.05,ax,1.25,.46,'silk',.28,[(-.35,2.2,.24),(.75,2.6,.26)],-.2,5,None,.5,17,6);yield from flower(c+o*.12,o,1.35,ROSE,'whiterose','metal',0,60,1,cols=4);yield from flower(c+e*.55+d*1.0+o*.08,unit(o+.3*d),.66,ROSE,'whiterose','metal',1,61,1,cols=3)
    for b in (-2.5,-1.4,.2,2.7):yield leaf(c+(e*cos(b)+d*sin(b))*.6,e*cos(b)+d*sin(b),o,1.45,'whiterose',.28)
    for x,l in ((-.35,1.5),(.15,2.0),(.55,1.4)):q=c+e*x+d*1.2+o*.22;yield beads([q,q+[0,l*.5,0]+o*.05,q+[0,l,0]],11,.065,'pearl');yield drop(q+[0,l+.16,0],.12,'pearl')
def stole():return wrap('wrap','metal',.80,.25)
def leafs():return fan('fan','metal','metal')
def grip():return handle('metal','emerald','silk')
parts=dict(skin=bare_skin,bodice=bodice,lacing=lacing,waist=waist,back=back,jabot=jabot,brooch=brooch,earrings=earrings,shoulder=shoulder,bare=bare,sleeve=sleeve,glove=hands,under=under,front=front,skirt=skirt,overskirt=overskirt,swagged=swagged,bows=bows,shoes=footwear,crown=crown,lengths=lengths,locks=locks,flower=flower_,stole=stole,fan=leafs,handle=grip)
parts=shared(parts,dict(glove=('cloths',0),brown=('cloths',1),silk=('cloths',2),metal=('trims',0),emerald=('trims',1),pearl=('trims',2),whiterose=('petals',0)))
