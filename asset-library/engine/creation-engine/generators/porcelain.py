"""TO1. Porcelain Duchess: ivory brocade corset, small puffs, a long plain skirt and blue hip drapes caught up under white flowers."""
from .atelier import *
from . import couturiere as rc
from .empress import skin as bare_skin,raised

G=Gown([[9.0,3.25,2.26,2.26],[9.7,3.45,2.40,2.50],[10.5,4.05,2.72,3.05],[11.5,4.85,3.18,3.75],[12.7,5.75,3.80,4.55],[14.2,6.70,4.62,5.50],[16.,7.75,5.62,6.60],[18.,8.90,6.72,7.80],[20.2,10.15,7.85,9.10],[22.2,11.25,8.75,10.20],[23.8,12.05,9.35,11.00]],tail=(.6,5.4),wide=(.7,.25,.5),slim=(.5,.2,.8))
SPOT=57;DROP=15.4   # Where each hip drape is caught up: degrees from the front, and height.

# ---------------------------------------------------------------- bodice
def neckline(turn):
    a=TAU*np.asarray(turn);return 2.72+.22*bell(sin(a),.20)*(cos(a)>0)-.12*bell(abs(sin(a))-.55,.30)*(cos(a)>0)+.55*ease((.1-cos(a))/1.1)
def bodice():
    from .finish import backseams,laced
    yield from laced(torso,3.6,8.9,'brocade','aqua','satin','silver',(.018,.028),6,'silver',.66,.16,6,.040);yield from backseams('silver',3.6,9.3,((.110,.066),(.205,.150)),.15,.026)
    y=np.linspace(0,1,17)[:,None]
    for k in (0,1):
        turn=np.linspace(-.25,.25,49)+.5*k;top=neckline(turn)+1.15;low=9.45+.55*bell(TAU*turn,.35)*(k==0);m=grid(torso(turn[None],np.minimum(top+(low-top)*y,9.9),.13+.22*np.clip((top+(low-top)*y-9.2)/.8,0,1)));yield 'brocade',m
    # Powder blue band with a soft pleat along its lower edge.
    turn=np.linspace(0,1,97);top=neckline(turn);t=np.linspace(0,1,8)[:,None];q=torso(turn[None],top-.03+1.30*t+.10*cos(TAU*turn)[None]*t,.17+.13*sin(pi*t)**.8+.03*sin(TAU*(3*t+5*sin(TAU*turn)[None]*.1)));m=grid(q,True);m.vertices[:,4]=np.clip(.50+.24*sin(pi*(t+.15))+.10*cos(TAU*(2.5*t+.4*sin(2*TAU*turn)[None])),0,1).ravel();yield 'aqua',m
    yield from strip(torso(turn[None],top-.05+1.38*np.linspace(0,1,4)[:,None],.335-.10*abs(np.linspace(-1,1,4)[:,None])),'net',13.)
    for e,o in ((top-.03,.16),(top+1.28+.10*cos(TAU*turn),.17)):yield 'silver',tube(torso(turn,e,o),.05,5,closed=False)
    # Fine piping follows the corset seams into the point.
    for s in (-1,1):
        for q,w in ((.055,.022),(.112,.060),(.175,.125)):
            t=np.linspace(0,1,17);y=neckline(np.array(s*q))+1.40+(9.45-neckline(np.array(s*q))-1.40)*t;yield 'silver',tube(torso(s*(q+(w-q)*t**.8),y,.155),.032,4)
    c=torso(0,3.0,.38);yield from jewel(c+[0,.10,0],[0,-.1,-1],.17,'silver','gem',(1,1.2))
def choker():
    p,m=band('black',.04,.44,.10,wave=.05);yield m;yield 'silver',tube(p[-1],.032,4)
    yield from strip(np.stack([p[-1],p[-1]+unit(p[-1]*[1,0,1])*.10+[0,.20,0]]),'lace',5.,v=(.45,1))
    c=p[2,0]+[0,.02,-.08];yield from jewel(c,[0,-.05,-1],.21,'silver','gem',(1.25,1))
def earrings():
    for s in (-1,1):c=np.array([s*4.16,-1.75,-2.35]);yield 'silver',orb(c,[.11,.16,.16],8,5);yield 'gem',orb(c+[s*.08,0,0],[.07,.10,.10],7,5,True);yield drop(c+[s*.03,.42,0],.15,'pearl')

# ---------------------------------------------------------------- arms
def sleeve(side=1):
    yield from puff(side,2.25,4.95,.98,'satin',10,4+side)
    m=fitted(side,[4.72,4.85,5.05,5.25,5.38],.17,'satin')[1];yield 'satin',uv(m,None,(.55,.75))
    for h in (4.76,5.34):
        a=np.linspace(0,TAU,29);r=[np.interp(h,ARM[:,0],ARM[:,i])+.18 for i in (1,2)];yield 'silver',tube(np.stack([5.95*side+r[0]*around(sin(a)),h+0*a,-r[1]*around(cos(a))],-1),.045,5,closed=True)
    yield from cuff(side,5.30,((.62,.20,9),),'lace',None,2+side)
    # The gathered head of the puff, a narrow frill lying against the arm.
    yield from cloth_cuff(side,2.36,((-.42,.24,12),),'satin','satin',7+side,49,.0)
def hands(side=1):
    yield from glove(side,8.55,'leather');yield from cuff(side,8.62,((.95,.36,8),),'lace','satin',9+side,lean=.15)

# ---------------------------------------------------------------- skirt
def under(grand=0):yield from G.under('satin',grand,.40)
def skirt(grand=0):
    """The plain ivory skirt. Few folds, all of them long. The seam lies below the back panel."""
    p,_=G.fall(-181,181,9.72,23.56,15,.50,.30,201,17,5,grand,(.004,.004),.12,.62,.06,rise=.95);yield from G.lined(p,'satin',base=.60,up=((.08,.4),),grand=grand)
    yield from stitched(p,'net',(14,17),(1,200),.03,(.62,.02))
    q,s=G.fall(138,222,9.72,23.45,7,.52,.36,57,17,15,grand,(.09,.09),.22,.4,.40,rise=.95);yield from G.lined(q,'satin',base=.60,up=((.08,.4),),grand=grand)
def drapes(grand=0):
    """Blue silk gathered at the waist and at one point on each hip. Two loose rolls a side, then one length across the back."""
    for s in (-1,1):
        def d(v):return [(s*a,b) for a,b in v] if s>0 else [(s*a,b) for a,b in v][::-1]
        def side(lo,hi):return (lo,hi) if s>0 else (-hi,-lo)
        lo,hi=side(11,92);p,_=G.swag(lo,hi,9.62,d([(11,10.6),(22,12.3),(40,14.5),(SPOT,15.5),(74,15.1),(92,14.5)]),[(s*20,9.4,5),(s*SPOT,15.0,7),(s*88,10.2,4)],1.25,.70,71,19,21+s,grand,.75,(.10,.07),.10,tuck=1,rest=.62);yield from G.lined(p,'aqua',base=.55,grand=grand,gap=.30)
        lo,hi=side(24,88);p,_=G.swag(lo,hi,11.7,d([(24,13.4),(38,16.2),(SPOT,17.6),(74,16.6),(88,14.6)]),[(s*SPOT,14.4,7),(s*34,11.8,4)],.95,.55,53,13,31+s,grand,.60,(.12,.12),.08,tuck=1,rest=.66);yield from G.lined(p,'aqua',base=.50,grand=grand,gap=.25)
    p,_=G.swag(76,284,9.62,[(76,14.3),(104,15.3),(136,16.4),(180,17.2),(224,16.4),(256,15.3),(284,14.3)],[(94,10.6,8),(266,10.6,8),(180,9.3,9)],1.30,1.15,135,19,44,grand,.75,(.05,.05),.08,tuck=1,rest=1.18);yield from G.lined(p,'aqua',base=.54,grand=grand,gap=.30)
def tails(grand=0):
    """Bows, ribbon tails and pointed cascades below each bouquet. The silk fades from blue to ivory as it falls."""
    for s in (-1,1):
        sp=SPOT*s
        for a0,a1,y0,line,count,seed in ((48,88,14.9,[(48,16.9),(56,19.4),(64,22.6),(71,20.2),(78,22.2),(88,18.2)],4,1),(34,62,15.4,[(34,16.6),(41,18.9),(47,21.3),(54,18.9),(62,17.2)],3,2)):
            lo,hi=(a0,a1) if s>0 else (-a1,-a0);L=[(s*a,b+(.5 if s<0 and k%2 else 0)) for k,(a,b) in enumerate(line)];L=L if s>0 else L[::-1]
            p,_=G.fall(lo,hi,y0,L,count,.46,.62,45,13,50+seed+s,grand,(.10,.10),.15,.25,.55,rise=.25);yield from G.lined(p,'fade','satin',base=.56,up=((.15,.25),(.45,.55)),grand=grand,u=[0,.35,1])
        c,e,d,o=G.frame(sp/360,16.75,2.25,grand);yield from bow(c,(e,d,o),3.55,1.15,'aqua',.55,(),.55,60+s,None,.85,21,7);c,e,d,o=G.frame((sp+s*3)/360,17.9,2.0,grand);yield from bow(c,(e,d,o),2.7,.92,'aqua',.42,(),.50,63+s,None,.9,19,7)
        for a,y1,w,g in ((-13,22.7,.62,1),(-5,20.6,.50,-1),(6,23.0,.66,-1),(14,21.2,.48,1)):
            q=[];n=[]
            for t in np.linspace(0,1,6):
                c,e,d,o=G.frame((sp+a*t+g*2.2*sin(TAU*t))/360,16.6+(y1-16.6)*t,1.75-.25*t+.25*sin(2.2*TAU*t+a),grand);q.append(c);n.append(e*cos(.9*g*sin(TAU*t))+o*sin(.9*g*sin(TAU*t)))
            yield from ribbon(q,np.array(n),[w*.35,w*.8,w,w*.95,w*.55],'fade',None,.55,.16,5,24)
def flowers(grand=0):
    for s in (-1,1):
        for da,y,r,kind,j,lift in ((0,14.35,1.75,MUM,0,2.45),(-10,15.25,1.25,DAISY,1,2.3),(9,15.35,1.45,MUM,2,2.35),(-1,16.15,1.05,DAISY,3,2.5),(-9,13.55,.85,DAISY,4,2.1),(10,13.85,.90,DAISY,5,2.1)):
            c,e,d,o=G.frame(s*(SPOT+da)/360,y,lift,grand);out=unit(o+.35*e*s*da/12+.30*d*(y-15.2)/1.4);yield from flower(c,out,r,kind,'bloom','pollen',j,70+j,7,rows=4,cols=3)
        for da,y,b,z in ((-17,14.7,3.3,1.5),(16,15.0,.1,1.5),(-15,16.6,2.5,1.4),(13,16.9,.7,1.3),(2,13.1,-1.4,1.4)):
            c,e,d,o=G.frame(s*(SPOT+da*.72)/360,y,2.0,grand);yield leaf(c,e*s*cos(b)+d*sin(b),o,z,'bloom',.26)
def footwear():return shoes('satin','silver','gem')

# ---------------------------------------------------------------- hair
def updo():
    for f in ('knot','sweep'):yield from rc.parts[f]()
def curls():return rc.parts['curls']()
def wisps():return rc.parts['wisps']()
def clip(raised=0):
    """Black flowers and ribbon at the wearer's left temple. Each hairstyle has its own depth."""
    c=np.array([4.42,-6.55,-2.65]) if not raised else np.array([4.30,-6.50,-2.75]);o=unit(np.array([.80,-.32,-.62]));axes=frame(o,(0,-1,.1));e,d,_=axes
    yield from bow(c+d*.25-e*.1,axes,1.75,.66,'black',.36,[(-.95,2.35,.30),(.55,2.75,.32),(1.25,1.75,.24)],-.30,5,None,.7,19,7);yield from bow(c-d*.55+e*.25+o*.12,axes,1.30,.52,'black',.30,(),-.45,8,None,.7,17,6)
    for x,y,r,j in ((-.35,-.55,1.02,0),(.72,.05,.82,1),(-.62,.62,.66,2)):yield from flower(c+e*x+d*y+o*.42,unit(o+.25*e*x+.2*d*y),r,PEONY if r>.7 else BUD,'night','silver',j,90+j,4,cols=4)
    for x,y,a in ((1.15,-.75,-.6),(-1.25,.1,2.9),(.35,1.15,1.2)):yield leaf(c+e*x*.8+d*y*.8+o*.25,e*cos(a)+d*sin(a),o,1.05,'night',.24)
    yield from jewel(c+e*.32+d*.95+o*.42,o,.17,'silver','gem')

def stole():return wrap('wrap','silver',.95,.1)
def leafs():return fan('fan','silver','dark')
def grip():return handle('dark','gem','aqua')
parts=dict(skin=bare_skin,bodice=bodice,choker=choker,earrings=earrings,shoulder=shoulder,bare=bare,sleeve=sleeve,glove=hands,under=under,skirt=skirt,drapes=drapes,tails=tails,flowers=flowers,shoes=footwear,updo=updo,curls=curls,wisps=wisps,clip=clip,stole=stole,fan=leafs,handle=grip)
parts=shared(parts,dict(bloom=('petals',0),night=('petals',1),black=('darks',0),leather=('darks',1),dark=('darks',2),pollen=('darks',3),silver=('trims',0),pearl=('trims',1),gem=('trims',2)))
