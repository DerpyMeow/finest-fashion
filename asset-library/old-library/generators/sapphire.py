"""TO1. Sapphire Aristocrat: open navy court gown over an embroidered ivory front, lace at the elbow, a plumed hat and arranged curls."""
from .atelier import *
from . import faces
from .penelope import face
from .tailor import Cover,band_to_knot,bigbow,tails,roots,rootlocks
from .empress import skin as bare_skin,raised

G=Gown([[9.0,3.30,2.28,2.28],[9.7,3.50,2.42,2.50],[10.5,4.05,2.76,3.12],[11.4,5.05,3.40,4.00],[12.4,6.50,4.15,4.90],[13.8,8.35,5.10,5.95],[15.6,9.95,6.25,7.10],[17.8,11.15,7.45,8.45],[20.2,12.25,8.50,9.80],[22.2,12.95,9.15,10.65],[23.8,13.35,9.50,11.15]],tail=(.6,5.2))
def on(turn,y,off):return raised(torso(np.asarray(turn),np.asarray(y,float),off),np.asarray(y,float)) if np.min(y)<2 else torso(np.asarray(turn),np.asarray(y,float),off)

# ---------------------------------------------------------------- bodice
def neckline(turn):
    """Square in front, on the shoulder at the side, shallow behind."""
    t=abs((np.asarray(turn)+.5)%1-.5);front=2.62-1.80*ease((t-.092)/.040);return np.where(t<.25,front,.82+.75*ease((t-.30)/.16))
def bodice():
    from .finish import backseams,buttonrow
    yield from backseams('gold',2.7,9.5,off=.15);yield from buttonrow('gold',2.6,9.1,10,.17,.12,'velvet')
    y=np.linspace(0,1,18)[:,None]
    for k in (0,1):
        turn=np.linspace(-.25,.25,53)+.5*k;top=neckline(turn);m=grid(on(turn[None],top+(9.75-top)*y,.13));yield 'navy',m
    # Ivory front, pointed below the waist and edged with gold.
    s=np.linspace(-1,1,25)[None];t=np.linspace(0,1,19)[:,None];half=.090-.052*t**.85;low=9.55+1.15*(1-abs(s))**.8;yy=2.55+(low-2.55)*t
    def front(s_,t_,off):
        h=.090-.052*t_**.85;l=9.55+1.15*np.maximum(0,1-abs(s_))**.8;q=2.55+(l-2.55)*t_;return torso(h*s_,np.minimum(q,9.9),off+.30*np.clip((q-9.3)/1.4,0,1)*1.0)+np.stack([0*q,np.maximum(0,q-9.9),0*q],-1)
    p=front(s,t,.24);m=grid(p);m.vertices[:,3]=np.tile(.30+.20*(s[0]+1),19);yield 'ivory',m
    for e in (0,-1):
        yield 'gold',tube(p[:,e],.075,6);q=front(np.full(40,1.12 if e else -1.12),np.linspace(.02,.99,40),.22);yield beads(q,40,.060,'gold')
    yield 'gold',tube(p[-1],.07,6)
    # Lace tucker inside the square neck.
    s=np.linspace(-1,1,37);z=np.linspace(0,1,4)[:,None];q=torso(.094*s[None],2.28+.95*z+.05*z*cos(TAU*9*s)[None],.30+.05*z*cos(TAU*9*s)[None]);yield from strip(q,'lace',6.5)
    # Four blue ribbon knots, smaller towards the waist.
    for i,(y0,w) in enumerate(((3.75,.98),(5.10,.88),(6.40,.76),(7.60,.66))):
        c=torso(0,y0,.42);yield from bow(c,frame([0,0,-1]),w,.40*w,'azure',.17,[(-.34*w,.72*w,.13),(.38*w,.66*w,.13)],-.06,i,None,.3,15,5);yield from jewel(c+[0,0,-.26],[0,0,-1],.12,'gold','pearl')
def collar():
    """Broad lace that frames the neck and lies over the shoulders and the back."""
    for lo,hi in ((-.5,-.092),(.092,.5)):
        n=97;t=np.linspace(lo,hi,n);k=t[::2];z=np.linspace(0,1,6)[:,None];y=neckline(t)[None];w=1.62-.62*ease((.14-abs(t))/.05)[None]-.15*ease((abs(t)-.3)/.2)[None];ph=TAU*13*t[None]+.8*sin(TAU*3*t)[None]
        # In front the frill runs beside the square, so it widens outwards instead of down.
        side=np.sign(t)[None]*.045*ease((.135-abs(t))/.035)[None];p=on(t[None]+side*z,y-.05+w*z*(1-.55*ease((.135-abs(t))/.035)[None]),.24+.12*z+.16*z*sin(ph));yield from strip(p,'lace',6.5)
        yield beads(on(k,neckline(k)-.02,.24),len(k),.075,'gold')
def choker():
    p,m=band('azure',.06,.46,.10,wave=.05);yield m
    for r,e in ((0,-1),(-1,1)):yield from strip(np.stack([p[r],p[r]+unit(p[r]*[1,0,1])*.08+[0,.20*e,0]]),'lace',5.,reverse=e<0,v=(.45,1))
    c=p[3,0]+[0,.16,-.12];yield from jewel(c,[0,-.1,-1],.25,'gold','gem',(1,1.2));yield drop(c+[0,.50,-.14],.13,'pearl')
def earrings():
    for s in (-1,1):
        c=np.array([s*4.20,-1.78,-2.30]);yield 'gold',orb(c,[.13,.19,.19],8,5);yield 'gem',orb(c+[s*.10,.02,0],[.09,.13,.13],7,5,True);yield beads([c+[0,.22,0],c+[s*.04,.62,0]],5,.045,'gold');yield drop(c+[s*.04,.84,0],.17,'pearl')

# ---------------------------------------------------------------- arms
def sleeve(side=1):
    cx=5.95*side;y=np.r_[.74,.80,.94,1.2,1.6,2.15,2.8,3.4,3.9,4.4,4.9,5.35,5.75,6.0]
    def off(h):return .15+.035*sin(6.2*h)*ease((h-1.4)/1.)
    m=fitted(side,y,off,'velvet')[1];a=np.tile(np.linspace(0,TAU,29),len(y));m.vertices[:,4]=np.clip(.55+.14*cos(a-side*.7)+.06*sin(6.2*m.vertices[:,1]+1.2*sin(a)),0,1);yield 'velvet',m
    yield 'velvet',uv(seal(m,28,.02,2),None,(.5,.6));yield 'velvet',uv(orb([cx-side*1.18,1.62,0],[1.64,.89,1.07],18,8),None,(.45,.62))
    yield from cuff(side,5.72,((3.35,1.45,8),(2.55,1.22,9),(1.70,.98,10)),'lace','silk',3+side)
    a=np.linspace(0,TAU,33);r=[np.interp(5.70,ARM[:,0],ARM[:,i])+.24 for i in (1,2)];yield beads(np.stack([cx+r[0]*around(sin(a)),5.68+0*a,-r[1]*around(cos(a))],-1),33,.075,'gold',closed=True)
    # White bow on the outside of the elbow.
    c=np.array([cx+side*1.30,5.55,-.95]);yield from bow(c,frame([side*.75,-.1,-.7]),.78,.34,'silk',.18,[(-.3,.95,.14),(.34,.85,.14)],-.05,5,None,.2,15,5);yield from jewel(c+unit([side*.75,-.1,-.7])*.30,[side*.75,-.1,-.7],.10,'gold','pearl')
def hands(side=1):return glove(side,7.3,'glove')

# ---------------------------------------------------------------- skirt
def opening(y):
    """Half width of the ivory front in degrees."""
    return np.interp(y,[9.5,11,13,16,20,23.8],[13,17,21.5,25,28,30])
def under(grand=0):yield from G.under('velvet',grand,.40)
def front(grand=0):
    """Ivory front. Soft gathers, with room for needlework above and lace and a ribbon garland below."""
    p,_=G.fall(-35,35,9.75,23.55,9,.26,.18,61,15,3,grand,(0,0),.05,.4,.05);yield from G.lined(p,'silk',base=.66,up=((.10,.4),),grand=grand)
    a=np.linspace(0,1,33)[None];t=np.linspace(0,1,17)[:,None];y=10.6+7.9*t;w=np.minimum(opening(y)-1.5,24);q=G.surface((-w+2*w*a)/360,y,.62-.10*t+.10*sin(pi*a),grand)
    m=grid(q);m.vertices[:,3]=np.tile(a[0],17);m.vertices[:,4]=np.repeat(np.linspace(0,.93,17),33);yield 'panel',m
    for y0,d,o in ((18.35,1.35,.62),(22.25,1.30,.55)):
        s=np.linspace(-1,1,81)*(opening(y0+d)+2)/360;z=np.linspace(0,1,5)[:,None];ph=TAU*(15*np.linspace(0,1,81)+.5*sin(7*np.linspace(0,1,81)));r=G.surface(s[None],y0+d*z+.18*cos(TAU*3.*np.linspace(-1,1,81))[None],o+.22*z+.20*z*sin(ph)[None],grand);yield from strip(r,'lace',6.5)
        yield 'silk',uv(tube(r[0],.10,6),None,(.6,.8))
    # Oval garland of twisted ribbon with a white bow, tied to the opening by two swags.
    def at(x,y,off=.95):
        x=np.asarray(x,float);y=np.asarray(y,float);k=np.interp(y,G.y,G.x);return G.surface(np.arcsin(np.clip(x/k,-1,1))/TAU,y,off,grand)
    b=np.linspace(0,TAU,49);r=1+.045*sin(12*b);yield from twist(at(2.05*sin(b)*r,20.75-1.22*cos(b)*r),.27,'azure')
    for s in (-1,1):
        t=np.linspace(0,1,17);yield from twist(at(s*(2.1+3.7*t),20.75+.75*sin(pi*t)-.45*t),.24,'azure')
        c,e,d,o=frame_at(at,s*2.1,20.75);yield from bow(c,(e,d,o),.80,.36,'azure',.22,[(-.35,.95,.15),(.40,.85,.15)],-.05,3+s,None,.3,15,5)
    c,e,d,o=frame_at(at,0,20.55,.80);yield from bow(c,(e,d,o),1.10,.46,'silk',.25,[(-.55,1.05,.20),(.60,.98,.20)],-.10,8,None,.2);yield from jewel(c+o*.34,o,.13,'gold','pearl')
def frame_at(f,x,y,off=1.05):
    c=f(x,y,off);e=unit(f(x+.1,y,off)-f(x-.1,y,off));d=f(x,y+.1,off)-f(x,y-.1,off);d=unit(d-e*(e@d));return c,e,d,np.cross(d,e) if np.cross(d,e)@(c*[1,0,1])>0 else np.cross(e,d)
def twist(q,r,mat):
    """Ribbon wound on itself. The turns are modeled as a two-sided cord."""
    m=tube(q,r*(1+.14*sin(np.linspace(0,1,len(q))*TAU*len(q)/7)),8,.55,len(q)*.42);yield mat,uv(m,None,(.30,.92))
def navy(grand=0):
    """Navy cloth from one edge of the opening round the back to the other. Deep folds leave the waist and settle at the floor."""
    lo=lambda t:opening(9.75+13.8*t);hi=lambda t:360-opening(9.75+13.8*t)
    p,_=G.fall(lo,hi,9.75,23.5,21,.72,.62,185,18,11,grand,(0,0),.42,.55,.10,pool=.16,rise=.40)
    # The edges ride above the gathered front, wherever that lies.
    d=abs((np.degrees(np.arctan2(p[...,0],-p[...,2]))+180)%360-180);lie=np.linspace(0,1,18)[:,None]
    p=shift(p,np.maximum(0,1.12*ease(np.minimum(1,lie/.25))*(1-ease((d-46)/14))-G.land(p,grand)))
    # Each front edge folds back on itself in a narrow facing.
    k=np.minimum(np.arange(185),np.arange(185)[::-1]);return shift(p,-(.42*np.exp(-(k/1.1)**2))[None]*np.minimum(1,np.linspace(0,1,18)/.15)[:,None])
def overskirt(grand=0):
    p=navy(grand)
    yield from G.lined(p,'velvet',base=.50,up=((.08,.5),),grand=grand)
    yield from stitched(p,'tonal',(9,18),(4,181),.035,(.98,.04),width=13.)
    for e in (1,-1):
        # Braid along both edges, then loose blossoms at the hip.
        i=np.arange(1,6) if e>0 else np.arange(183,178,-1);q=p[:,i]+normals(p,False)[:,i]*.07;q=np.stack([path(q[:,j],58) for j in range(q.shape[1])]);w=q[-1]-q[0];w=unit(w);q=np.stack([q[0]+w*(1.30*u) +unit(q[0]*[1,0,1])*(.10*sin(pi*u)) for u in np.linspace(-.12,1,5)]);yield from strip(q,'braid',12.,reverse=e>0);yield 'gold',tube(q[0],.075,6)
        for d,y,s,b in ((26,12.0,.82,0),(33,12.55,.62,1),(31,11.35,.55,2),(47,14.6,.60,3),(62,13.4,.50,4),(40,17.2,.52,5)):
            c,a,g,o=on_cloth(p,e*d,y);c=c+o*.10;yield from flower(c,o,s,BUD if s<.6 else PEONY,'bloom','gold',b,20+b);yield leaf(c-o*.10,a*e+g*.6,o,s*1.5,'bloom');yield leaf(c-o*.10,-a*e+g*.9,o,s*1.3,'bloom')
def basque(grand=0):
    yield from G.flounce('velvet',None,9.10,lambda d:1.25+.25*bell(abs(d)-180,40)-1.2*bell(d,14),.62,19,4,grand,n=110,level=.52)
    b=np.linspace(0,1,81);b=b[(b>.055)&(b<.945)];yield beads(torso(b,9.14,.34),len(b),.075,'gold')
def sash(grand=0):
    c=torso(0,9.35,.95)+[0,0,-.12];yield from bow(c,frame([0,-.12,-1]),1.85,.78,'azure',.42,[(-.85,2.35,.34),(.95,2.05,.34)],-.22,2,None,.25);yield from jewel(c+[0,-.03,-.55],[0,0,-1],.22,'gold','gem')
def rear_sash(grand=0):
    """Powder blue satin from both hips to a bow at the back, with two tails over the skirt."""
    cover=Cover(G,grand).add(navy(grand));knot=(180,12.35)
    for s in (-1,1):yield from band_to_knot(G,cover,(54,9.95),knot,s,'powder',(.55,1.15,1.55,1.50,.80),3.4,.20,.55,41,13,30+s)
    yield from tails(G,cover,(180,12.6),((183,211,22.7,2.9),(151,178,21.1,2.6)),'powder',None,33,depth=.42,base=.52,edge='silk')
    c,e,d,o=cover.on(180,12.25,.42);o=unit(unit(o*[1,0,1])+[0,-.20,0]);e=unit(e-o*(e@o));d=np.cross(o,e);d=d*np.sign(d[1])
    yield from bigbow(c+o*.10,(e,d,o),4.7,1.95,'powder',.85,(-.35,-.75),(1.25,.90),40,None,.09,.45,(.30,.52,.50),((2.5,1.25,.18),))
def footwear():return shoes('velvet','gold','gem')

# ---------------------------------------------------------------- hair
def scalp():
    yield from combed();yield from sweeps()
    # The rear ends of the front locks belong to the raised style only.
    for m,p in flip(court.bangs()):
        if p.vertices[:,2].max()>1.5:yield 'berry' if m!='skin' else m,thin(taper(p))
def front_hair():
    """Swept from the wearer's left, so the parting is not the one of any earlier character."""
    for m,p in flip(court.bangs()):
        if p.vertices[:,2].max()<=1.5:yield 'berry' if m!='skin' else m,thin(taper(p))
def coils():
    """Rolled curls packed behind the crown. The hat rests above them."""
    rolls=[(0,-7.55,4.35,1.75,.88,0),(-1.75,-6.35,4.35,1.45,.82,.35),(1.75,-6.35,4.35,1.45,.82,-.35),(0,-5.15,4.75,1.60,.86,0),(-1.95,-4.05,4.05,1.35,.78,.5),(1.95,-4.05,4.05,1.35,.78,-.5),(0,-3.05,4.45,1.45,.80,0),(-3.05,-5.35,3.15,1.05,.72,.9),(3.05,-5.35,3.15,1.05,.72,-.9)]
    for i,(x,y,z,l,r,tilt) in enumerate(rolls):
        e=np.array([cos(tilt),.18*sin(i*2.),-sin(tilt)*np.sign(x+1e-9)*-1 if x else 0.]);e=unit(e);c=np.array([x,y,z]);yield 'berry' if i%3 else 'wine',next(ringlet([c-e*l,c-e*l*.4,c+e*l*.4,c+e*l],[r*.62,r,r*1.04,r*.62],1.5,'berry',20,13,1,.28,i))[1]
        for s in (-1,1):yield 'wine',orb(c+e*l*s*.93,[r*.55,r*.55,r*.55],9,6)
def side_curls():
    """Two heavy ringlets at each side of the neck. They hang from the temple over the collarbone."""
    for s in (-1,1):
        for q,w,k,m in (([[3.72,-5.3,-2.55],[4.35,-4.1,-2.75],[4.55,-2.4,-2.75],[4.42,-.7,-2.95],[4.50,1.0,-3.22],[4.30,2.7+.25*s,-3.38]],[.30,.62,.74,.72,.64,.12],4.6,'berry'),
                        ([[3.80,-5.2,-.9],[4.55,-3.9,-1.0],[4.85,-2.3,-1.05],[4.80,-.8,-1.35],[4.95,.35,-1.75],[4.80,1.35-.2*s,-1.95]],[.30,.60,.72,.68,.56,.10],4.0,'berry')):yield from ringlet(np.array(q)*[s,1,1],w,k*s,m,46,15,1,.40,s)
        q=np.array([[3.55,-6.2,-3.45],[4.02,-4.8,-3.35],[4.12,-3.5,-3.20],[3.95,-2.3,-3.30],[4.15,-1.3,-3.42]])*[s,1,1];yield 'berry',lock(q,[.10,.17,.17,.12,.006],34,[0,0,1],.5,1.2*s,7)
def back_curls():
    for i,(x,z,y1,r) in enumerate(((-3.55,2.35,1.9,.74),(-1.75,4.1,2.9,.80),(.35,4.45,2.3,.78),(2.15,3.95,3.0,.80),(3.65,2.15,1.7,.74))):
        yield from ringlet([[x*.86,-4.2,z*.86],[x*1.03,-2.6,z*1.02],[x*1.10,-.8,z*1.06],[x*1.12,.8,z*1.02+.15],[x*1.08,y1,z+.1]],[.30,r,r*1.05,r*.92,.12],4.2*(-1 if i%2 else 1),'berry' if i%2 else 'wine',42,14,1,.38,i)
def crown():
    yield from scalped()
    yield from sweeps(down=True)
def hairline():
    """Hair under the swept front of the long style. Without it the forehead showed through beside the temple."""
    yield roots('wine',-1,[(6,-7.7),(20,-7.0),(36,-5.75),(48,-5.15),(70,-4.9),(100,-4.7)]);yield roots('wine',1,[(6,-7.9),(16,-7.8),(30,-7.2),(44,-6.3),(56,-5.6),(75,-5.1),(100,-4.7)])
    yield from rootlocks(('berry','wine'),-1,((-3.55,-5.25,-3.6),(-4.05,-4.95,-3.0),(-4.30,-4.75,-2.2)),.60,.24,(.5,-8.95,-2.0));yield from rootlocks(('berry','wine'),1,((3.95,-5.9,-3.1),(4.25,-5.2,-2.4)),.46,.20,(1.5,-8.95,-1.9))
def long_curls():
    """Half-up style: a smooth crown and long lengths that wind into ringlets below the shoulder."""
    from .empress import fall
    for m,p in list(fall())[:14]:
        # The straight under-layer stops high, so the lengths end in curls.
        v=p.vertices;v[:,1]=np.where(v[:,1]>-1,-1+(v[:,1]+1)*.33,v[:,1])
        # It opened wide further down. That much higher it would stand out over the shoulders.
        a=abs(v[:,0]);v[:,0]=np.sign(v[:,0])*np.where(a>3.9,3.9+.9*np.tanh((a-3.9)/.9),a);yield m,thin(p)
    for i,(x,z,y0,y1,r) in enumerate(((-4.7,2.5,1.5,7.4,.92),(-3.2,4.2,1.0,9.3,1.0),(-1.3,5.0,1.4,8.4,1.0),(.6,5.05,.9,9.6,1.02),(2.5,4.5,1.4,8.6,1.0),(4.3,2.9,1.1,7.8,.94))):
        yield from ringlet([[x*.88,-3.4,z*.92],[x*.98,-1.2,z],[x*1.04,y0,z+.05],[x*1.10,(y0+y1)/2,z+.55],[x*1.06,y1,z+.95]],[.25,r*.8,r*1.1,r,.10],5.*(-1 if i%2 else 1),'berry',50,14,1,.38,i)

# ---------------------------------------------------------------- hat
HAT=np.array([-.15,-8.80,-.10]);UP=unit(np.array([-.19,-.95,-.15]));ACROSS=unit(np.array([1,0,0])-UP*UP[0]);FORE=np.cross(ACROSS,UP);FORE=FORE*(-1 if FORE[2]>0 else 1)
def onhat(a,r,h):
    a,r,h=np.broadcast_arrays(np.asarray(a,float),np.asarray(r,float),np.asarray(h,float));return HAT+ACROSS*(r*1.08*sin(a))[...,None]+FORE*(r*cos(a))[...,None]+UP*h[...,None]
def brim(a):
    """Rim radius and rise. It lifts over the wearer's left and dips over the right temple."""
    return 6.45+.35*sin(2*a+.5)+.22*cos(3*a),.75*np.maximum(0,sin(a+.15))**2+.42*cos(2*a+.6)-.12*sin(3*a)
def hat():
    a=np.linspace(0,TAU,73)[None];R,H=brim(a);prof=np.array([[.02,1.85],[1.4,1.83],[2.75,1.72],[3.25,1.45],[3.42,.90],[3.48,.35],[3.56,.08],[4.1,.02],[4.9,.04],[5.7,.16],[6.45,.34]]);r=prof[:,:1]*np.where(prof[:,:1]>3.52,1+(R/6.45-1)*np.clip((prof[:,:1]-3.52)/2.93,0,1),1);k=np.clip((prof[:,:1]-3.52)/2.93,0,1)**1.4
    top=onhat(a,r,prof[:,1:]+H*k);m=grid(top,True);m.vertices[:,4]=np.clip(.50+.10*cos(a*2+.5)+.16*k-.18*bell(prof[:,:1]-3.52,.3),0,1).ravel();yield 'velvet',m
    low=onhat(a,r[6:]-.02,prof[6:,1:]+H*k[6:]-.12);m=grid(low,True,True);m.vertices[:,4]=.60;yield 'velvet',m
    yield 'velvet',uv(grid(onhat(a,np.array([[3.58],[1.8],[.03]]),np.array([[-.04],[.0],[.05]])),True,True),None,(.4,.5));yield 'azure',uv(tube(onhat(a,R,.34+H-.05)[0],.10,6,closed=True),None,(.5,.8))
    # Pale lace on the upper rim and a pleated ribbon round the crown.
    z=np.linspace(0,1,4)[:,None];rr=R*(1-.135*(1-z));yield from strip(onhat(a,rr,.34*((rr-3.52)/2.93)**1.4+H*np.clip((rr-3.52)/2.93,0,1)**1.4+.09+.04*sin(18*a)),'lace',7.,reverse=False)
    z=np.linspace(0,1,6)[:,None];p=onhat(a,3.54+.13*sin(pi*z)+.05*cos(11*a+3*z),.12+.72*z);m=grid(p[::-1],True);m.vertices[:,4]=np.clip(.55+.22*cos(11*a+3*z),0,1).ravel();yield 'azure',m
    # Feathers rise behind the flowers on the wearer's left and curl over the back.
    for i,(b,r,h,pts,w,s) in enumerate(((1.15,2.7,.9,[(1.3,3.6,3.4),(1.5,4.9,5.3),(1.75,6.7,5.9),(1.95,8.2,4.7),(2.05,8.7,3.1)],1.30,.5),(1.45,2.8,.8,[(1.7,4.0,2.9),(1.95,5.8,4.1),(2.15,7.6,3.7),(2.3,8.9,2.0),(2.35,9.1,.5)],1.25,.9),(.80,2.7,.9,[(.95,3.1,3.6),(1.1,3.8,5.9),(1.3,5.2,7.2),(1.55,6.7,7.0),(1.7,7.5,5.8)],1.10,.2),(1.85,2.9,.6,[(2.05,4.6,1.9),(2.3,6.3,2.3),(2.5,7.9,1.4),(2.6,8.7,-.1)],1.00,1.2))):
        q=[onhat(b,r,h)]+[onhat(*c) for c in pts];yield from plume(q,ACROSS*cos(s)+FORE*sin(s)+UP*.25,w,n=24,droop=.30)
    for b,r,h,size,mat,kind,j in ((-.42,4.25,1.15,1.70,'bluebloom',PEONY,0),(-1.02,4.15,1.05,1.40,'bloom',PEONY,1),(.20,4.20,1.15,1.40,'bloom',PEONY,2),(-1.55,4.05,1.00,1.20,'bluebloom',PEONY,3),(.75,4.15,1.05,1.25,'bluebloom',PEONY,4),(-.15,3.2,2.15,1.20,'bluebloom',BUD,5),(-.85,3.2,2.05,1.05,'bloom',BUD,6),(-.65,5.35,.75,.80,'bloom',BUD,7),(-.05,5.35,.75,.70,'bluebloom',BUD,8)):
        c=onhat(b,r,h+.18);o=unit(onhat(b,r+1,h+.18)-c);yield from flower(c,UP*.75+o*.70,size,kind,mat,'gold',j,40+j)
    for b,r,h,db,z in ((-1.25,4.8,.85,-.5,1.5),(.0,5.1,.80,.3,1.4),(.50,4.9,.85,.6,1.5),(-1.85,4.5,.85,-.4,1.3),(1.05,4.5,.85,.5,1.3),(-.6,5.2,.8,-.3,1.2)):c=onhat(b,r,h);yield leaf(c,onhat(b+db*.35,r+1.2,h+.25)-c,UP,z,'bluebloom')
    c=onhat(-2.15,3.80,.75);o=unit(onhat(-2.15,4.80,.75)-c);yield from bow(c,frame(o+UP*.4,-UP*-1),1.35,.55,'azure',.30,[(-.7,1.5,.22),(.8,1.3,.22)],-.1,6,None,.3)

# ---------------------------------------------------------------- wrap, fan
def stole():return wrap('wrap','gold',.15)
def leafs():return fan('fan','gold','gold')
def grip():return handle('gold','gem','azure')
parts=dict(face=face,skin=bare_skin,bodice=bodice,collar=collar,choker=choker,earrings=earrings,shoulder=shoulder,bare=bare,sleeve=sleeve,glove=hands,under=under,front=front,overskirt=overskirt,basque=basque,sash=sash,rear_sash=rear_sash,shoes=footwear,
           scalp=scalp,bangs=front_hair,coils=coils,side_curls=side_curls,back_curls=back_curls,crown=crown,hairline=hairline,long_curls=long_curls,hat=hat,stole=stole,fan=leafs,handle=grip)
parts=shared(parts,dict(navy='velvet',silk=('cloths',0),azure=('cloths',1),glove=('cloths',2),quill=('cloths',3),gold=('trims',0),pearl=('trims',1),gem=('trims',2),powder=('trims',3),feather=('cuts',0),braid=('cuts',1),bloom=('petals',0),bluebloom=('petals',1)))
