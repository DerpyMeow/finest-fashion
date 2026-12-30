"""Ivory Promenade (Isolde). A walking ensemble of cream cotton: a pin-tucked blouse, a sage brocade corset and one patterned drape caught at the left hip."""
from .tailor import *
from .empress import skin as bare_skin,raised
from .modern import lit,outwards
from .coiffure import top
from . import coiffure
from .finish import buttonrow,backseams,onbody
from .winterwear import drawnback

G=Gown([[9.0,3.22,2.25,2.27],[9.7,3.42,2.42,2.62],[10.4,3.95,2.75,3.35],[11.3,4.72,3.20,4.20],[12.4,5.55,3.72,4.95],[13.8,6.50,4.42,5.75],[15.6,7.55,5.28,6.65],[17.8,8.70,6.25,7.70],[20.2,9.75,7.15,8.75],[22.2,10.55,7.85,9.60],[23.8,11.05,8.30,10.20]],tail=(.5,3.9),wide=(.45,.2,.4),slim=(.45,.18,.70))
def on(turn,y,off):return raised(torso(np.asarray(turn,float),np.asarray(y,float),off),np.asarray(y,float))
def damask(p,mat,scale,off=.035,start=0,closed=False):
    """Woven flowers on shaded cloth. The pattern keeps its size and leaves the light of the folds below it."""
    yield from patterned(p,mat,scale,off=off,start=start,closed=closed)

# ---------------------------------------------------------------- blouse
TUCKS=tuple(np.r_[.022,.034,.046,.084,.096,.108])
def bodice():
    """Fine cotton. Sewn tucks stand up in front beside two lengths of insertion lace, the back is smooth and buttoned."""
    y=np.r_[np.linspace(1.0,9.0,17),9.4,9.9][:,None]
    for k in (0,1):
        t=np.linspace(-.25,.25,141 if not k else 57)[None]+.5*k;h=y+0*t;o=.13+.26*np.clip((h-9.2)/.7,0,1);v=.60+.10*cos(TAU*2*t)+0*h
        if not k:
            d=abs(t);line=sum(bell(d-a,.0030) for a in TUCKS);o=o+.075*line*np.clip((h-1.)/.7,0,1);v=v+.26*line-.20*sum(bell(d-a-.0052,.0028) for a in TUCKS)
            # The cotton is drawn in lightly between shoulder and corset.
            soft=np.clip((d-.115)/.03,0,1)*bell(h-3.2,1.9);ph=TAU*(t*46+.25*sin(1.3*h));o=o+.030*soft*sin(ph);v=v+.09*soft*sin(ph)
        p=on(t+0*h,np.minimum(h,9.9),o);m=grid(p);m.vertices[:,4]=np.clip(v,.05,.96).ravel();yield 'cotton',m
    yield from yoke('cotton',.13,1.5,.60)
    for s in (-1,1):
        q=np.stack([on(s*(.051+.028*z)+0*np.linspace(0,1,33),np.linspace(1.10,5.4,33),.19) for z in np.linspace(0,1,4)]);yield from strip(q,'insertion',3.1,reverse=s>0)
        for e in (0,-1):yield 'cotton',uv(tube(q[e]+unit(q[e]*[1,0,1])*.012,.026,4),None,(.60,.92))
    yield from buttonrow('pearl',1.75,4.5,5,.185,.105,'cotton');yield from backseams('cotton',1.6,9.0,off=.155,r=.022);yield from _behind()
def _behind():
    from .finish import buttonrow as row
    for m,p in row('pearl',1.5,4.4,6,.17,.085,None):v=p.vertices.copy();v[:,[0,2]]*=-1;v[:,[5,7]]*=-1;v[:,2]+=.0;yield m,Mesh(v,p.faces)
def collar():
    """A close standing collar with a narrow gathered frill and an olive edge. It ends below the chin."""
    yield from highneck('cotton',.02,1.15,.15,.60);a=np.linspace(0,TAU,97);b,_=band('cotton',.10,.16,.16);b=path(b[0],97);o=unit(b*[1,0,1]);ph=TAU*21*np.linspace(0,1,97)
    q=np.stack([b+o*(.02+.30*k+.10*k*sin(ph))[:,None]+np.array([0,1.,0])*(-.02-.24*k+.03*k*cos(ph))[:,None] for k in np.linspace(0,1,4)]);yield from twosided(q,'cotton',np.clip(.52+.22*np.linspace(0,1,4)[:,None]+.20*sin(ph)[None],0,1),.025)
    yield 'trim',uv(tube(q[-1]+o*.02,.030,4,closed=True),None,(.45,.85))
    for h,r in ((.52,.030),(1.02,.036)):c,_=band('trim',h,h+.04,.20);yield 'trim',uv(tube(path(c[0],73),r,4),None,(.45,.85))
def throat():
    """A pale flower pinned at her left side of the collar, and a small dark brooch in worn gold."""
    c=on(.030,1.05,.30)+[0,0,-.10];o=unit(np.array([.34,-.10,-1]))
    for b,z in ((.3,1.05),(1.5,.95),(2.6,1.0),(-.7,.85)):yield leaf(c-o*.06,np.array([cos(b),sin(b),0]),o,z,'flower',.30)
    yield from flower(c+o*.06,o,.98,PEONY,'flower','pearl',.3,5,5,cols=4);yield from flower(c+[.62,.52,.04],unit(o+[.3,.2,0]),.48,BUD,'flower','pearl',1.,6,1,cols=3)
    c=on(-.022,1.22,.24)+[0,0,-.06];yield from jewel(c,[-.12,-.10,-1],.27,'metal','onyx',(.92,1.15))
    for b in np.linspace(0,TAU,13)[:-1]:yield 'metal',orb(c+[.37*cos(b),.45*sin(b),-.02],[.05,.05,.045],5,3)

# ---------------------------------------------------------------- corset
def upper(t):
    """Height of the corset's upper edge: a shallow heart in front, level at the sides, a little lower behind."""
    d=abs((np.asarray(t,float)+.5)%1-.5);return 5.15-.42*bell(d-.062,.034)+.10*bell(d,.02)-.10*bell(d-.25,.10)+.10*np.clip((d-.36)/.14,0,1)
def lower(t):
    d=abs((np.asarray(t,float)+.5)%1-.5);return 9.72+1.12*np.exp(-(d/.060)**1.45)-.16*bell(d-.25,.08)+.18*bell(d-.5,.05)
SEAMS=((.046,.026),(.100,.066),(.160,.128),(.235,.222),(.315,.330),(.405,.425))
def corsetsheet(cols=145,rows=17):
    t=np.linspace(-.5,.5,cols)[None];z=np.linspace(0,1,rows)[:,None];a=upper(t);h=a+(lower(t)-a)*z;f=ease(z);seam=0
    for a_,b_ in SEAMS:seam=seam+bell((abs(t)-(a_+(b_-a_)*f)),.0075)
    puffed=.045*(1-np.minimum(1,seam));o=.19+puffed+.05*ease(z*5)-.035*seam+.20*np.clip((h-9.1)/.8,0,1);over=np.maximum(0,h-9.9);p=torso(t+0*h,np.minimum(h,9.9),o)+np.stack([0*h,over,-.30*over*np.sign(cos(TAU*t))],-1);return p,seam,t,h
def waist():
    p,seam,t,h=corsetsheet();m=grid(p);m.vertices[:,4]=np.clip(.57+.13*cos(TAU*2*t+.3)-.34*np.minimum(1,seam)+.10*bell(h-7.0,1.2)-.10*bell(h-9.0,.7),.05,.95).ravel();yield 'sage',m;yield from damask(p,'brocade',3.4,.018)
    inner=grid(p-normals(p,False)*.10,reverse=True);inner.vertices[:,4]=.35;yield 'sage',inner
    n=normals(p,False)
    # Bones in their casings, one on each seam, and olive piping round both edges.
    for a_,b_ in SEAMS:
        for s in (-1,1):z=np.linspace(.02,.98,17);tt=s*(a_+(b_-a_)*ease(z));hh=upper(tt)+(lower(tt)-upper(tt))*z;over=np.maximum(0,hh-9.9);yield 'trim',uv(tube(torso(tt,np.minimum(hh,9.9),.285+.20*np.clip((hh-9.1)/.8,0,1))+np.stack([0*hh,over,-.30*over*np.sign(cos(TAU*tt))],-1),.030,4),None,(.40,.82))
    for i in (0,-1):yield 'trim',uv(tube((p+n*.02)[i],.070,6),None,(.40,.90))
    # The busk: a raised strip with five worn studs.
    z=np.linspace(0,1,15)[:,None];x=np.linspace(-1,1,7)[None];hh=5.32+5.35*z;over=np.maximum(0,hh-9.9);q=torso(.0135*x+0*hh,np.minimum(hh,9.9)+0*x,.325+.03*(1-x**2)+.20*np.clip((hh-9.1)/.8,0,1))+np.stack([0*hh+0*x,over+0*x,-.30*over+0*x],-1);m=grid(q);m.vertices[:,4]=np.clip(.66-.22*abs(x)+0*hh,0,1).ravel();yield 'sage',m
    for e in (0,-1):yield 'trim',uv(tube(q[:,e],.028,4),None,(.35,.8))
    for h_ in np.linspace(6.15,10.05,5):
        o=max(0,h_-9.9);c=torso(0,min(h_,9.9),.375+.20*np.clip((h_-9.1)/.8,0,1))+[0,o,-.30*o];yield from button_(c,frame([0,-.03,-1]),.165,'metal')
    # A small dark bow at the top, and a pale flower with one dark leaf at her left.
    c=torso(0,5.42,.42);yield from bigbow(c,frame([0,-.10,-1]),1.15,.46,'bow',.26,(-.16,-.12),(.20,.18),4,None,.08,.45,(.26,.5,.42),((.62,.24,.3),),n=15,rows=8)
    c=torso(.112,6.05,.36);o=unit(torso(.112,6.05,1.)*[1,0,1]);o=unit(o+[0,-.12,0]);e,d,_=frame(o)
    for b,z in ((2.5,.95),(1.0,1.05),(-.3,.70)):yield leaf(c,e*cos(b)+d*sin(b),o,z,'dusk',.30)
    yield from flower(c+o*.08,o,.70,PEONY,'flower','pearl',.6,9,3,cols=3)
    # Behind, the corset is laced.
    for s in (-1,1):q=torso(.5+s*.020,np.linspace(5.55,9.55,13),.33);yield 'trim',uv(tube(q,.030,4),None,(.4,.85))
    H=np.linspace(5.75,9.25,8)
    for i in range(7):
        for s in (-1,1):q=np.stack([torso(.5-s*.019,H[i],.35),torso(.5,(H[i]+H[i+1])/2,.385+.02*s),torso(.5+s*.019,H[i+1],.35)]);yield 'bow',uv(tube(path(q,7),.036,4),None,(.5,.95))
    c=torso(.5,9.35,.42);yield from bow(c,frame([0,-.05,1]),.80,.24,'bow',.18,[(-.22,1.25,.10),(.26,1.05,.10)],-.05,7,None,.3,11,5)

# ---------------------------------------------------------------- arms
def around_arm(side,h,a,off):r=[np.interp(h,ARM[:,0],ARM[:,i]) for i in (1,2)];return np.stack(np.broadcast_arrays(5.95*side+(r[0]+off)*around(sin(a)),h,-(r[1]+off)*around(cos(a))),-1)
def sleeve(side=1):
    """Gathered into the shoulder, close on the upper arm, full round the elbow, then drawn into a lace cuff."""
    yield from capped(side,'cotton',.14,.60);a=np.linspace(0,TAU,101)[None];y=np.r_[.98,1.10,1.3,1.6,2.0,2.5,3.1,3.7,4.3,4.8,5.2,5.6,6.0,6.4,6.9,7.4,7.9,8.4,8.8,9.05,9.2][:,None]
    z=np.random.default_rng(11+side).uniform(0,TAU,4);full=np.interp(y,[.98,1.3,2.1,3.2,4.4,5.4,6.2,7.1,8.0,8.8,9.2],[.13,.42,.38,.26,.42,.84,.98,.80,.46,.18,.12]);full=full*(1-.45*np.maximum(0,-side*sin(a))**1.5)*(1+.08*sin(2*a+z[0]))
    ph=25*a+.7*sin(2*a+z[1])+.5*sin(3*a+z[2])+.35*sin(.9*y);fold=pleat(ph)*(.8+.25*sin(3*a+z[3]));deep=np.interp(y,[.98,1.5,3.2,5.6,7.5,9.2],[.05,.085,.055,.10,.085,.03])
    # Soft creases cross the pleats where the elbow bends.
    crease=.06*bell(y-5.9,.9)*sin(6.2*y+1.1*sin(a+.5*side));p=around_arm(side,y+.05*bell(y-6,1.5)*sin(5*a),a,full+deep*fold+crease);m=grid(p,True);m.vertices[:,4]=np.clip(.60+.24*fold+.12*(full-.35)+1.1*crease,.05,.96).ravel();yield 'cotton',m
    b=np.linspace(0,TAU,45)[None];h=np.linspace(9.02,9.62,4)[:,None];p=around_arm(side,h,b,.185+.03*sin(pi*(h-9.02)/.6));m=grid(p,True);m.vertices[:,4]=.60;yield 'cotton',m
    for h in (9.02,9.62):yield armring(side,h,'trim',.036,.185,v=(.45,.85))
    yield from cuff(side,9.66,((1.30,.50,9),(.80,.34,10)),'frill','cotton',5+side,lean=.25)
    for i in range(3):c,o=onarm(side,96,9.14+.17*i,.22);yield 'pearl',orb(c,[.07,.07,.07],6,4)

# ---------------------------------------------------------------- skirt
def under(grand=0):yield from G.under('cotton',grand,.46)
def basesheet(grand,_c={}):
    if grand not in _c:
        p,_=G.fall(-181,181,9.70,21.4,25,.36,.22,217,14,8,grand,(.004,.004),.10,.70,.05,rise=.7);_c[grand]=p
    return _c[grand]
FLOUNCE=[(-180,19.95),(-120,20.05),(-60,20.15),(0,20.25),(60,20.15),(120,20.05),(180,19.95)]
def skirt(grand=0):
    """Matte cotton in long uneven folds, with one deep gathered flounce under a small heading."""
    p=basesheet(grand);yield from G.lined(p,'cotton',base=.60,up=((.08,.4),),grand=grand);c=Cover(G,grand).add(p)
    yield from flounced(G,c,FLOUNCE,3.62,40,-180,180,'cotton',None,depth=.40,flare=.52,cols=241,rows=7,seed=9,ends=(0,0),wave=0,base=.62)
    # The heading stands up above the gathers. Its cord holds it.
    s=np.linspace(-180,180,241);y0=along(FLOUNCE,s);ph=TAU*40*np.linspace(0,1,241);q=np.stack([G.surface(s/360,y0+.10-.52*k,.30+.10*k+.09*k*sin(ph),grand) for k in (0,.5,1.)]);d=Cover(G,grand).add(p);q=d.rest(q,.20,1);q=q[::-1];q=np.concatenate([q[:1]-unit(q[:1]*[1,0,1])*.16+[0,.05,0],q[:1]-unit(q[:1]*[1,0,1])*.07+[0,-.04,0],q]);yield lit(q,'cotton',np.clip(.50+.20*np.array([1,1,1,.5,0])[:,None]+.18*sin(ph)[None],0,1),n=outwards(q))
    yield 'trim',uv(tube(d.rest(G.surface(s/360,y0+.10,.34,grand),.29,1),.055,5),None,(.45,.85))
    # Two rows of narrow tucks near the hem of the flounce.
    yield from hemrow(G,c,grand)
def hemrow(G,c,grand):
    s=np.linspace(-180,180,241)
    for h in (22.55,22.85):yield 'cotton',uv(tube(c.rest(G.surface(s/360,h+0*s,.3,grand),.035,0),.034,4),None,(.70,.96))

# ---------------------------------------------------------------- drape
HIP=(56,11.1)
def oversheets(grand,_c={}):
    """The apron runs from the right of the waist across the front to the left hip. A second length goes from there round the back."""
    if grand in _c:return _c[grand]
    c=Cover(G,grand).add(basesheet(grand));out=[]
    p,_=G.swag(-66,HIP[0]+10,9.60,[(-66,10.5),(-50,11.7),(-30,13.8),(-8,16.0),(14,17.8),(34,19.1),(50,19.2),(66,17.0)],[(HIP[0]-3,HIP[1],17),(-54,9.4,7)],.80,1.35,121,25,31,grand,.55,(.03,.03),.09,tuck=.45,rest=.95);p=soften(p,1);p=shift(p,np.maximum(0,c.at(p,2)+.12-G.land(p,grand))*np.linspace(0,1,25)[:,None]**.5);c.add(p);out.append(p)
    # It ends a hand further than the apron begins. With a gap between them the cotton shone through under the bodice.
    p,_=G.swag(HIP[0]-8,304,9.60,[(48,12.6),(70,14.8),(94,16.4),(124,17.6),(160,18.1),(196,17.6),(232,15.6),(264,13.2),(288,11.4),(304,10.6)],[(HIP[0]+6,HIP[1],14),(182,9.6,10),(294,9.5,6)],1.00,1.30,121,21,32,grand,.65,(.03,.03),.09,tuck=.45,rest=1.0);p=soften(p,1);p=shift(p,np.maximum(0,c.at(p,2)+.12-G.land(p,grand))*np.linspace(0,1,21)[:,None]**.5);c.add(p);out.append(p);_c[grand]=out;return out
def cascade(grand,_c={}):
    """Cloth folded to and fro below the hip. Each fold ends lower than the one beside it, so the pale lining shows in steps."""
    if grand in _c:return _c[grand]
    c=Cover(G,grand).add(basesheet(grand),*oversheets(grand));out=[]
    for k,(mid,wide,low,folds,flip) in enumerate(((HIP[0]+15,17,20.9,3,1),(HIP[0]-9,15,19.4,3,-1))):
        n=folds*2;u=np.linspace(0,1,n*10+1)[None];t=np.linspace(0,1,17)[:,None];w=u*n;i=np.minimum(np.floor(w),n-1);f=w-i;zig=np.where(i%2==0,f,1-f);step=u
        x=(zig-.5)*(.55+.45*t)+.20*(step-.5);a=mid+flip*wide*x*(.35+.65*t**.8);y0=HIP[1]-.35;y1=low-(low-14.2)*(step**1.05)*1.0-.35*zig*(1-step);y=y0+(y1-y0)*t
        layer=.12+.19*(n*step)+.10*sin(pi*f)*t;p=G.surface(a/360,y,layer,grand);p=c.rest(p,.06,1)+0*p;o=unit(p*[1,0,1]);p=p+o*(layer*(.35+.65*t)+.18*sin(pi*np.minimum(1,t*1.2)))[...,None];p[...,1]=np.minimum(p[...,1],23.3);out.append((p,i,f))
    _c[grand]=out;return out
def drape(grand=0):
    P=oversheets(grand);c=Cover(G,grand).add(basesheet(grand))
    for p in P:
        yield from G.lined(p,'sage','champagne',base=.56,grand=grand,gap=.20,up=((.10,.3),(.24,.7)));yield from damask(p,'brocade',4.3,.030);yield from _turned(p);yield from hemlace(G,Cover(G,grand).add(basesheet(grand)),p,'frill',6.5,.95,.30,(.30,1),.14,4)
    for p,i,f in cascade(grand):
        n=p.shape[1]//1;v=np.clip(.40+.30*np.sin(pi*f)*np.ones((17,1))+.16*np.linspace(0,1,17)[:,None],.05,.95);u=normals(p,False);out=np.sign((u*p*[1,0,1]).sum(-1));
        # Seen from outside, every other panel shows the lining.
        for j in range(int(i.max())+1):
            k=np.where(i[0]==j)[0];k=np.r_[k,min(k[-1]+1,p.shape[1]-1)] if k[-1]+1<p.shape[1] else k;q=p[:,k];w=v[:,k];face=(normals(q,False)*q*[1,0,1]).sum()>0
            a,b=('sage','champagne') if j%2==0 else ('champagne','sage');o=normals(q,False)*(1 if face else -1)
            for name,z,r in ((a,.02,not face),(b,-.02,face)):m=grid(q+o*z,reverse=r);m.vertices[:,4]=w.ravel();yield name,m
            # Near its fold a panel lies under the next one. Woven figures would come through there.
            if a=='sage':z=q if j==int(i.max()) else q[:,:-2];yield from damask(z if face else z[:,::-1],'brocade',4.3,.04)
        yield 'trim',uv(tube(p[-1]+unit(p[-1]*[1,0,1])*.02+[0,-.03,0],.040,4),None,(.45,.85))
def _turned(p):
    """A narrow roll of the pale lining along the edge, with an olive cord above it."""
    n=normals(p,False);n=n*np.sign((n*p*[1,0,1]).sum(-1,keepdims=True));e=unit(p[-1]-p[-2]);q=np.stack([p[-1]-e*.26+n[-1]*.05,p[-1]-e*.15+n[-1]*.10,p[-1]+n[-1]*.09,p[-1]+e*.06+n[-1]*.02]);m=grid(q);r=(m.vertices[:,5:]*(q*[1,0,1]).reshape(-1,3)).sum(-1).mean()<0;m=grid(q,reverse=r);m.vertices[:,4]=np.repeat([.45,.72,.80,.40],q.shape[1]);yield 'champagne',m
    yield 'trim',uv(tube(p[-1]-e*.30+n[-1]*.06,.034,4),None,(.45,.85))
def hipknot(grand=0):
    """Where the drapes meet: folds pulled through a loop, a flower and two short dark ends."""
    c=Cover(G,grand).add(basesheet(grand),*oversheets(grand));q,e,d,o=c.on(HIP[0]+2,HIP[1]-.15,.22);o=unit(unit(o*[1,0,1])+[0,-.12,0]);e=unit(e-o*(e@o));d=np.cross(o,e);d=d*np.sign(d[1])
    yield from bigbow(q+o*.10,(e,d,o),1.55,.72,'bow',.36,(-.22,-.18),(.35,.30),12,None,.08,.42,(.26,.5,.42),((.9,.34,.3),),n=15,rows=8)
    for b,z in ((2.4,1.0),(.8,1.1),(-.5,.8)):yield leaf(q+o*.5,e*cos(b)+d*sin(b),o,z,'dusk',.30)
    yield from flower(q+o*.62,o,.80,PEONY,'flower','pearl',.2,21,3,cols=3)

# ---------------------------------------------------------------- hair
def crown():
    """Dark brown hair drawn back from the brow, closed over the crown and tucked into rolls behind the ears."""
    yield from recolor(coiffure.low(),dict(flax='wine',honey='berry'));yield from recolor(lean(top(('wine','berry'),-6.4,.16)),{})
    for s in (-1,1):
        for y0,w,m,l in ((-6.6,.95,'berry',.30),(-5.2,.98,'wine',.34),(-3.7,.90,'berry',.30)):yield drawn([s*4.30,y0,-1.7],[s*.55,-2.9,4.55],np.array([.25,.80,1.02,1.08,.98,.62])*w,m,l,(s*.9,.85,1.25),24)
def knot_():
    """The low knot itself: a coiled centre held by a plait, close to the nape."""
    yield from lowknot((0,-2.35,4.75),.80,1.25);a=np.linspace(0,TAU,15);q=np.stack([1.80*sin(a),-2.35-1.50*cos(a),4.85+.20*cos(a)],1);yield from braid(q,.84,('berry','wine','berry'),9,out=(0,.1,1),n=72,sides=6,ends=(.9,.9))
def nape():
    yield from drawnback()
def wisps():
    for s in (-1,1):yield from waved(np.array([[3.9,-5.6,-2.7],[4.30,-4.3,-2.75],[4.42,-2.9,-2.65],[4.32,-1.6,-2.85],[4.22,-.7,-3.0]])*[s,1,1],.26,'berry',.12,1.3,s,24,.45,6,(0,0,1))

# ---------------------------------------------------------------- hat
# The hat rests on the hair. Set lower, the full front hair comes through the brim.
H=Hat((.10,-9.40,.10),(.10,-1,-.06),1.05);W=4.35
def reach(a):return 6.35+.30*cos(a)+.12*sin(2*a+.5)
def rise(a,k):
    """The brim: level at the crown, lifted at both sides and a little lower over the brow."""
    return k**1.6*(1.05*abs(sin(a))**1.6-.30*np.maximum(0,cos(a))**1.5+.15*np.maximum(0,-cos(a)))+.05*k*sin(3*a+.7)
def hat():
    """Fine cream straw. The crown is low and flat."""
    a=np.linspace(0,TAU,65)[None];top_=np.array([[.02,2.15,0],[1.3,2.14,.10],[2.5,2.08,.20],[3.32,1.96,.28],[3.81,1.70,.34],[4.07,1.20,.42],[4.27,.55,.50],[4.37,.06,.56]]);r=top_[:,:1]*(1+0*a);h=top_[:,1:2]+0*a
    m=grid(H.at(a,r,h),True);m=grid(H.at(a,r,h),True,(m.vertices[:,5:]*(H.at(a,r,h)-H.at(0,0,.5)).reshape(-1,3)).sum(-1).mean()<0);m.vertices[:,4]=np.repeat(top_[:,2],65);yield 'straw',m
    k=np.linspace(0,1,9)[:,None];r=W-.02+(reach(a)-W)*k;h=.05+rise(a,k)
    for off,up in ((0,True),(-.11,False)):
        p=H.at(a,r-(0 if up else .03),h+off);m=grid(p,True);u=(m.vertices[:,5:]@H.up).mean()>0;m=grid(p,True,u!=up);m.vertices[:,4]=np.repeat(np.linspace(.58,.97,9),65);yield 'straw',m
    yield 'cotton',uv(tube(H.at(a[0],reach(a[0]),.0+rise(a[0],1.)),.085,6,closed=True),None,(.55,.92))
    m=grid(H.at(a,np.array([[4.40],[2.4],[.03]])+0*a,np.array([[-.04],[.45],[.65]])+0*a),True);m=grid(H.at(a,np.array([[4.40],[2.4],[.03]])+0*a,np.array([[-.04],[.45],[.65]])+0*a),True,(m.vertices[:,5:]@H.up).mean()>0);m.vertices[:,4]=.4;yield 'straw',m
    # A soft folded ribbon, tied behind.
    t=np.linspace(0,1,8)[:,None];q=H.at(a,4.41+.13*sin(pi*t)+.035*sin(TAU*2.5*t)+.03*sin(7*a+4*t),.08+.98*t+.05*sin(3*a+.4));m=grid(q,True);m=grid(q,True,(m.vertices[:,5:]*(q-H.at(0,0,.5)).reshape(-1,3)).sum(-1).mean()<0);m.vertices[:,4]=np.clip(.58+.24*sin(TAU*2.5*t)+.08*cos(2*a),0,1).ravel();yield 'satin',m
    # Flowers lie on the brim at her left, from the front towards the ear.
    for b,r,h,z,k,j in ((.78,4.75,.92,1.10,PEONY,0),(1.28,4.75,1.12,1.24,ROSE,1),(1.75,4.70,1.12,.98,PEONY,2),(1.02,5.35,.80,.60,BUD,3),(1.55,4.35,1.45,.62,BUD,4)):
        c=H.at(b,r+.25,h+.18);yield from flower(c,unit(H.out(b)*.75+H.up*.75),z,k,'flower','pearl',j,70+j,3,cols=4 if z>1 else 3)
    for b,r,h,db,z in ((.45,4.7,.35,-.6,1.2),(.62,5.2,.35,-.3,1.0),(2.10,4.7,.7,.6,1.25),(1.95,5.1,.6,.3,1.0),(1.35,5.3,.6,.1,1.05),(1.15,4.3,1.35,-.4,1.0)):r=r+.25;h=max(h,.12+float(rise(b,(r-W)/2)));c=H.at(b,r,h);d=b+db*.5;yield leaf(c,H.at(d,r+.7,max(h+.45,.32+float(rise(d,min(1,(r+z-W)/2)))))-c,H.out(b)*.5+H.up,z,'dusk',.29)
    c=H.at(pi,4.72,1.28);o=unit(H.out(pi)+H.up*.25);e=H.x;d=unit(np.cross(o,e));d=d*np.sign(d[1]);yield from bigbow(c+o*.10,(e,d,o),1.9,.80,'satin',.46,(.10,.12),(.42,.36),33,None,.08,.4,(.28,.5,.42),((1.2,.42,.3),),n=17,rows=9)
def tail():
    """Tulle gathered under the bow. It passes over the knot, falls behind the neck in two lengths and ends in soft points."""
    for j,(x0,w,low,out,seed) in enumerate(((-.40,2.35,8.6,0.,3),(.55,1.80,5.6,.34,4))):
        s=np.linspace(-1,1,37)[None];t=np.linspace(0,1,29)[:,None];L=np.array([[-10.08,4.65],[-10.05,6.40],[-9.55,6.80],[-6.0,7.05],[-3.6,7.35],[-1.4,7.30],[.6,6.65],[3.0,5.6],[6.0,4.9],[9.0,4.7]]);w_=np.r_[0,np.hypot(*np.diff(L,axis=0).T).cumsum()];end=np.interp(low,L[:,0],w_);d_=end*t*(1-.10*abs(s)**2.2);y=np.interp(d_,w_,L[:,0]);wide=.34+w*ease(np.minimum(1,t/.7))*(1-.08*t);ph=TAU*(2.8*s+.18*seed)+1.6*sin(1.5*t+seed);fold=pleat(ph)
        z=np.interp(d_,w_,L[:,1]);z=z+out+(.06+.26*t)*fold-.35*abs(s)**2*t;x=x0*(1-t)+wide*s+.35*t*sin(2.2*t+seed);p=np.stack([x,y,z],-1);m=grid(p);r=m.vertices[:,7].mean()<0
        for rev,off in ((r,0),(not r,-.02)):m=grid(p+[0,0,off],reverse=rev);m.vertices[:,3]=np.tile(np.linspace(.02,.98,37),29);m.vertices[:,4]=np.repeat(np.linspace(.03,.97,29),37);yield 'tulle',m
def puffs():
    """A small cloud of the same tulle beside the bow."""
    for i,(b,h,w) in enumerate(((pi-.42,.75,1.25),(pi+.42,.72,1.20),(pi,1.35,1.05))):
        c=H.at(b,4.68,h);o=unit(H.out(b)+H.up*.35);e=unit(np.cross(H.up,o));d=np.cross(o,e);yield from loop(c,(e*(1 if i%2 else -1),d,o),w,.62,.55,'tulle',.05,.1,40+i,15,7)
parts=dict(skin=bare_skin,bodice=bodice,collar=collar,throat=throat,waist=waist,shoulder=shoulder,bare=bare,sleeve=sleeve,under=under,skirt=skirt,drape=drape,hipknot=hipknot,crown=crown,knot=knot_,nape=nape,wisps=wisps,hat=hat,tail=tail,puffs=puffs)
parts=shared(parts,dict(bow=('cloths',0),champagne=('cloths',1),satin=('cloths',2),metal=('trims',0),pearl=('trims',1),onyx=('trims',2),flower=('petals',0),dusk=('petals',1)))
