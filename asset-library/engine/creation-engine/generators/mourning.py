"""Rosewood Mourning (Isolde). Blue-black silk with dusty rose ribbons, antique lace in uneven scallops, and a broad bonnet lined with rose."""
from .tailor import *
from .empress import skin as bare_skin,raised

G=Gown([[9.0,3.25,2.26,2.28],[9.7,3.45,2.42,2.70],[10.4,4.10,2.80,3.75],[11.3,5.10,3.40,5.05],[12.4,6.35,4.15,6.00],[13.8,7.75,5.05,6.90],[15.6,9.10,6.20,7.80],[17.8,10.35,7.35,8.90],[20.2,11.55,8.45,10.15],[22.2,12.40,9.15,11.10],[23.8,12.90,9.55,11.75]],tail=(.7,6.6),wide=(.5,.2,.4))
def on(turn,y,off):return raised(torso(np.asarray(turn),np.asarray(y,float),off),np.asarray(y,float))

# ---------------------------------------------------------------- bodice
def neckline(turn):
    """An open V in front. Behind, the silk closes high."""
    t=abs((np.asarray(turn)+.5)%1-.5);return 1.0+2.05*np.clip(1-t/.105,0,1)**.85
def bodice():
    y=np.linspace(0,1,19)[:,None];shine=panels(.50,((.050,.020),(.150,.100),(.300,.335),(.390,.440)),.20,.14)
    for k in (0,1):
        t=np.linspace(-.25,.25,57)+.5*k;top=neckline(t);low=9.5+.95*bell(TAU*t,.30)*(k==0);h=top+(low-top)*y;p=on(np.broadcast_to(t[None],h.shape),np.minimum(h,9.9),.14+.28*np.clip((h-9.2)/.8,0,1))+np.stack([0*h,np.maximum(0,h-9.9),-.35*np.maximum(0,h-9.9)*(k==0)],-1);m=grid(p);m.vertices[:,4]=np.clip(shine(np.broadcast_to(t,h.shape),h),.04,.95).ravel();yield 'ink',m
    for s in (-1,1):yield from _shoulder(s)
    # Tarnished embroidery fills the front between the shaped seams.
    t=np.linspace(-.098,.098,45);z=np.linspace(0,1,13)[:,None];top=neckline(t)+.10;w=np.clip(1-abs(t)/.098,0,1)**.5;q=on(np.broadcast_to(t[None]*(1-.45*z),(13,45)),np.minimum(top+(3.6*w+.6)*z,9.8),.185);yield from strip(q,'briar',7.2,v=(.02,.92))
    for a,b in ((.050,.020),(.108,.056)):
        for s in (-1,1):u=np.linspace(0,1,17);y0=neckline(np.array(s*a))+.2;yield 'tarnish',tube(torso(s*(a+(b-a)*u**.8),y0+(9.55-y0)*u,.165),.030,4)
    for i,h in enumerate(np.linspace(4.3,8.9,6)):
        c=torso(0,h,.19);yield from curl(c,frame([0,-.04,-1]),(.04,0),-.5,.55,2.5,.035,'tarnish',9,4,.05);yield from curl(c,(np.array([-1.,0,0]),np.array([0,1.,0]),np.array([0,0,-1.])),(.04,0),-.5,.55,2.5,.035,'tarnish',9,4,.05)
def _shoulder(s):
    """Silk from the edge of the V over the shoulder."""
    y=np.r_[.30,.5,.75,.95,1.15,1.4][:,None];t=s*np.linspace(.085,.50,31)[None];h=y;e=np.clip((abs(t)-.085)/.03,0,1);m=grid(on(t+0*h,h+0*t,.13*e+.02),reverse=s<0);m.vertices[:,4]=.54;yield 'ink',m
def collar():
    """Antique lace over the shoulders and an ornate lace band at the throat, joined by fine chains."""
    for lo,hi in ((-.5,-.002),(.002,.5)):
        t=np.linspace(lo,hi,81);z=np.linspace(0,1,6)[:,None];ph=TAU*9*t;w=1.55-.35*bell(t,.05);p=on(np.broadcast_to(t[None],(6,81)),neckline(t)[None]-.12+w*z,.24+.10*z+.12*z*sin(ph)[None]);yield from strip(p,'point',5.4)
    p,m=band('jet',.02,.62,.10,wave=.05);yield m;yield from strip(np.stack([p[-1],p[-1]+unit(p[-1]*[1,0,1])*.10+[0,.25,0],p[-1]+unit(p[-1]*[1,0,1])*.22+[0,.52,0]]),'point',4.2,v=(.30,1));yield 'tarnish',tube(p[-1],.035,4)
def necklace():
    c=torso(0,1.30,.24)+[0,0,-.10];yield from jewel(c,[0,-.12,-1],.22,'tarnish','garnetgem',(1,1.2))
    for s in (-1,1):
        q=torso(s*np.linspace(.004,.070,11),1.10-.55*np.linspace(0,1,11)**1.5+.25*sin(pi*np.linspace(0,1,11)),.26);yield beads(q,15,.045,'tarnish')
        for t,l in ((.022,.55),(.044,.38)):k=torso(s*t,1.25-.2*t*10,.27);yield beads([k,k+[0,l,0]],5,.036,'tarnish');yield drop(k+[0,l+.12,0],.09,'garnetgem')
    yield beads([c+[0,.3,0],c+[0,.75,0]],5,.04,'tarnish');yield drop(c+[0,.95,0],.14,'garnetgem')
def earrings():
    for s in (-1,1):c=np.array([s*4.18,-1.80,-2.30]);yield 'tarnish',orb(c,[.11,.17,.17],8,5);yield from jewel(c+[s*.10,.42,0],[s,0,-.3],.20,'tarnish','garnetgem',(.9,1.25));yield drop(c+[s*.10,.98,0],.11,'garnetgem')

# ---------------------------------------------------------------- arms
def sleeve(side=1):
    """A small pleated head, a long fitted arm and a deep lace cuff."""
    yield from capped(side,'ink',.13);yield from puff(side,.98,3.45,.58,'ink',13,24+side,61,.45);yield armring(side,3.42,'jet',.09,.17)
    y=np.r_[3.3,3.9,4.6,5.3,5.7,6.1,6.9,7.8,8.7,9.5,10.1];m=fitted(side,y,.12,'ink')[1];a=np.tile(np.linspace(0,TAU,29),len(y));v=m.vertices;v[:,4]=np.clip(.52+.12*cos(a-side*.7)+.07*bell(v[:,1]-5.7,.8)*sin(9*v[:,1]),0,1);yield 'ink',m
    # Embroidery climbs from the wrist.
    z=np.linspace(0,1,7)[:,None];a=np.linspace(0,TAU,45)[None];h=10.0-2.5*z;r=[np.interp(h,ARM[:,0],ARM[:,i])+.155 for i in (1,2)];q=np.stack(np.broadcast_arrays(5.95*side+r[0]*around(sin(a)),h,-r[1]*around(cos(a))),-1);yield from strip(q,'briar',6.5,reverse=True,v=(.02,.85))
    yield armring(side,10.0,'tarnish',.05,.16);yield from cuff(side,9.55,((2.15,.80,7),(1.30,.55,8)),'point','jet',5+side,lean=.55)
    c,o=onarm(side,30,9.75,.26);yield from bow(c,frame(o),.72,.27,'rose',.15,[(-.25,.95,.12),(.28,.80,.12)],-.05,5,None,.3,11,5)
def hands(side=1):return gloves(side,9.9,'glove',False)

# ---------------------------------------------------------------- skirt
def under(grand=0):yield from G.under('ink',grand,.32)
def basesheet(grand):
    p,_=G.fall(-181,181,9.72,23.48,16,.50,.28,145,12,5,grand,(.004,.004),.12,.62,.05,rise=.9);return p
def flounce(grand,_c={}):
    """Runs all round under the overskirt. Both ends meet behind, and under the drape its folds are laid flat, so only the free ones stand out."""
    if grand in _c:return _c[grand]
    c=Cover(G,grand).add(basesheet(grand));p,_=ruffle(G,c,[(-180,20.9),(-60,21.2),(0,21.5),(60,21.2),(180,20.9)],2.45,30,-180,180,depth=.40,flare=.45,cols=181,rows=6,seed=6,ends=(0,0),wave=0)
    k=ease(np.linspace(0,1,15)[1:])[None,:,None];a,b=p[:,0].copy(),p[:,-1].copy();far=lambda q:np.linalg.norm(q*[1,0,1],axis=-1,keepdims=True);to=np.where(far(a)>far(b),a,b);p[:,-14:]+=(to-b)[:,None]*k;p[:,:14]+=(to-a)[:,None]*k[:,::-1]
    over=Cover(G,grand).add(oversheets(grand)[0]).h;far_=np.where(over>0,over,99.)
    for ax in (0,1):far_=np.minimum.reduce([far_]+[np.roll(far_,n,ax) for n in (-2,-1,1,2)])
    over=np.where(far_<99,far_,0.);i=np.clip(np.round((p[...,1]-Cover.Y0)/Cover.DY).astype(int),0,125);j=np.round((np.arctan2(p[...,0],-p[...,2])/TAU%1)*Cover.N).astype(int)%Cover.N
    land=G.land(p,grand);d=np.where(over[i,j]>0,np.minimum(0,np.maximum(c.at(p,1)+.02,over[i,j]-.16)-land),0.)
    for _ in range(3):q=np.pad(d,((1,1),(0,0)),mode='edge');q=(q[:-2]+2*q[1:-1]+q[2:])/4;e=(np.roll(d,1,1)+2*d+np.roll(d,-1,1))/4;d=np.minimum(d,(q+e)/2)
    _c[grand]=shift(p,d);return _c[grand]
def skirt(grand=0):
    yield from G.lined(basesheet(grand),'ink',base=.52,up=((.08,.4),),grand=grand);yield from G.lined(flounce(grand),'ink',base=.54,up=((.30,.12),),gap=.08,grand=grand)
ROW=((12.3,2.9,25),(15.5,2.9,27),(18.6,2.9,29))
def panel(grand=0):
    """The middle of the skirt: three gathered rows. Each carries stitched roses, folded dark ones, and an edge of lace."""
    c=Cover(G,grand).add(basesheet(grand))
    for i,(y,l,w) in enumerate(ROW):
        p,_=ruffle(G,c,y-.35,l,7,-w,w,depth=.20,flare=.36,cols=57,rows=8,seed=10+i,ends=(0,0),wave=0);yield from G.lined(p,'ink',base=.52,up=((.25,.14),),gap=.08,grand=grand)
        n=normals(p,False);yield from strip((p+n*.04)[1:7],'briar',8.5,v=(.95,.05));c.add(p);yield from lacetier(G,c,y+l-.75,1.65,6,-w,w,'point',5.6,'jet',depth=.18,flare=.24,cols=57,rows=5,seed=14+i,ends=(0,0),wave=0,v=(.02,1))
        for j,a in enumerate(np.linspace(-w*.74,w*.74,4)):q,e,d,o=c.on(a,y+l-1.35+.12*(j%2),.10);yield from rosette(q,o+[0,-.1,0],.62,'jet',2.2,10*i+j,30,3,None)
def REV(e):return e<0
def oversheets(grand,_c={}):
    """The open overskirt. Both fronts run on the slant from the waist to the floor, the left one lower than the right."""
    if grand in _c:return _c[grand]
    c=Cover(G,grand).add(basesheet(grand));p,_=G.fall(lambda t:13+17*t,lambda t:347-15*t,9.72,[(30,17.8),(52,19.6),(84,20.7),(130,21.8),(180,22.4),(228,21.6),(274,20.2),(306,18.6),(332,16.4)],15,.72,.55,145,17,21,grand,(.0,.0),.35,.55,.16,rise=.5);p=shift(p,np.maximum(0,c.at(p,2)+.12-G.land(p,grand))*np.linspace(0,1,17)[:,None]**.6);c.add(p);out=[p]
    for lo,hi,L,hips,s in ((22,176,[(22,11.9),(46,13.6),(74,14.9),(104,15.8),(140,16.4),(176,15.3)],[(50,11.0,10),(116,11.2,13),(170,10.4,9)],1),(-172,-20,[(-172,15.2),(-140,16.9),(-104,16.3),(-72,15.1),(-44,13.4),(-20,11.6)],[(-166,10.4,9),(-108,11.4,13),(-46,10.8,10)],2)):
        q,_=G.swag(lo,hi,9.62,L,hips,1.15,1.35,89,16,30+s,grand,.95,(.05,.05),.10,tuck=.9,rest=1.05);q=soften(shift(q,np.maximum(0,c.at(q,2)+.14-G.land(q,grand))*np.linspace(0,1,16)[:,None]**.6),1);c.add(q);out.append(q)
    _c[grand]=out;return out
def overskirt(grand=0):
    P=oversheets(grand);c=Cover(G,grand).add(basesheet(grand),*P)
    for i,p in enumerate(P):yield from G.lined(p,'ink',base=.54,grand=grand,gap=.24,up=((.10,.3),))
    # Lace falls from under the slanting edge in two depths, and once more along the ruched drapes.
    p=P[0];k=np.degrees(np.arctan2(p[-1,:,0],-p[-1,:,2]))
    d=Cover(G,grand).add(basesheet(grand),flounce(grand));d.h=d.soft(2);d.add(p);yield from hemlace(G,d,p,'lace',9.,2.5,.6,(0,1),.16,10)
    for q in P[1:]:yield from hemlace(G,Cover(G,grand).add(basesheet(grand),p),q,'point',5.2,1.35,.3,(.12,1),.14,5)
    for e in (1,-1):
        # The front edges carry a gathered fall of lace that grows towards the floor.
        i=1 if e>0 else -2;q=path(p[:,i],61);t=np.linspace(0,1,61);n=unit(q*[1,0,1]);s=np.stack([-n[:,2],0*t,n[:,0]],1)*(1 if e<0 else -1);s=s*np.sign((s@np.array([1.,0,0])).mean())*-e;w=.5+1.5*t**.7;f=sin(TAU*(8*t+.4*sin(6*t)));r=np.stack([q+n*(.10+.20*z+.18*z*f)[:,None]+s*(w*z)[:,None]+np.array([0,.55,0])*(z*w)[:,None] for z in np.linspace(0,1,6)]);r[...,1]=np.minimum(r[...,1],23.6);yield from strip(c.rest(r,.05,1),'point',5.,reverse=REV(e))
def ribbons(grand=0):
    """Black bows sit where the drapes are gathered. Dusty rose lengths trail from the waist at both sides and behind."""
    P=oversheets(grand);c=Cover(G,grand).add(basesheet(grand),*P)
    for i,(a,y,w) in enumerate(((50,11.9,1.25),(116,12.4,1.35),(-46,11.7,1.2),(-108,12.5,1.35),(34,15.6,1.05),(38,18.4,.95),(-32,14.6,1.0),(-36,17.2,.95),(150,17.2,1.15),(-140,17.6,1.15))):
        q,e,d,o=c.on(a,y,.14);o=unit(o+[0,-.15,0]);yield from bigbow(q,(e,d,o),w,w*.42,'jet',.28,(-.12,-.1),(.25,.2),i,None,.10,.4,(.30,.5,.42),((w*.75,w*.22,.3),),.66,9,5)
def sash(grand=0):
    P=oversheets(grand);c=Cover(G,grand).add(basesheet(grand),*P)
    for k,ends in (((76,10.0),((66,80,20.6,1.5),(79,94,18.2,1.4))),((-66,10.0),((-72,-57,19.4,1.5),(-88,-73,21.2,1.5))),((180,10.2),((184,204,21.9,1.9),(157,177,20.4,1.8)))):
        yield from tails(G,c,k,ends,'rose',None,int(abs(k[0])),depth=.42,lift=.16,gap=.34,cols=13,rows=12,base=.56,edge='rose',cut=.8)
        q,e,d,o=c.on(k[0],k[1]+.1,.20);o=unit(unit(o*[1,0,1])+[0,-.18,0]);e=unit(e-o*(e@o));d=np.cross(o,e);d=d*np.sign(d[1]);w=2.5 if k[0]==180 else 1.35;yield from bigbow(q+o*.1,(e,d,o),w,w*.40,'rose',.42,(-.25,-.2),(.5,.4),int(abs(k[0])),None,.10,.4,(.28,.5,.44),((w*.6,w*.2,.3),),n=13,rows=7)
def belt():
    a=np.linspace(0,1,81)[None];z=np.linspace(0,1,5)[:,None];p=torso(a,9.0+.72*z+.45*z*bell(TAU*(((a+.5)%1)-.5),.35),.32+.06*sin(pi*z));m=grid(p,True);m.vertices[:,4]=np.clip(.52+.18*sin(pi*(z*2.5+.2))+.05*cos(TAU*3*a),0,1).ravel();yield 'rose',m
def footwear():return shoes('ink','tarnish','garnetgem')

# ---------------------------------------------------------------- hair
def lowroll():
    """A low chignon with two rolled sections above it. It clears the bonnet."""
    yield from lowknot()
    for s in (-1,1):
        for y0,w,m in ((-6.1,.92,'berry'),(-4.7,.86,'wine')):yield drawn([s*4.3,y0,-1.6],[s*.5,-3.4,4.6],np.array([.35,.85,1.,1.,.9,.6])*w,m,.30,(s*.9,1.0,1.4),24)
def napecurls():
    for i,(x,z,y1,r) in enumerate(((-2.1,4.3,1.9,.52),(-.9,5.0,2.7,.56),(1.0,5.0,2.1,.54),(2.2,4.2,2.6,.50))):yield from ringlet([[x*.8,-2.6,z*.92],[x,-1.2,z+.1],[x*1.08,.3,z+.05],[x*1.05,y1,z+.2]],[.22,r,r*.95,.08],3.0*(-1 if i%2 else 1),'berry' if i%2 else 'wine',28,12,1,.38,i)
def templecurls():
    for s in (-1,1):yield from ringlet(np.array([[3.75,-5.3,-2.5],[4.32,-4.0,-2.65],[4.45,-2.4,-2.6],[4.30,-.8,-2.85],[4.32,.8+.2*s,-3.05]])*[s,1,1],[.16,.40,.44,.38,.05],3.8*s,'berry',36,12,1,.40,s)

# ---------------------------------------------------------------- bonnet
B=Bonnet(front=3.9,rear=1.0,droop=1.55,lift=.45)
def bonnet():
    yield from B.shell('velvet','rose','jet');yield from B.ruche('rose',1.0,.50,38);yield from B.ribbon_('jet',.12,1.0)
    # Roses and dark leaves on the wearer's right, a bow behind them.
    for b,r,h,z,m,k,j in ((-1.45,5.35,.95,1.45,'dusk',ROSE,0),(-1.05,5.45,.90,1.15,'dusk',ROSE,1),(-1.85,5.30,1.05,1.20,'plum',ROSE,2),(-1.35,5.05,2.15,1.10,'plum',ROSE,3),(-1.75,4.95,2.30,.95,'dusk',ROSE,4),(-.72,5.55,.75,.80,'plum',BUD,5),(-2.15,5.35,.85,.80,'dusk',BUD,6),(-1.10,4.85,2.35,.70,'dusk',BUD,7)):
        c=B.at(b,r,h);o=unit(B.out(b)*.85+B.up*.55);yield from flower(c,o,z,k,m,'tarnish',j,40+j,1,cols=4 if z>1.2 else 3)
    for b,r,h,db,z in ((-.55,5.6,.7,.5,1.5),(-.85,5.3,1.6,.4,1.3),(-2.3,5.4,.9,-.5,1.5),(-2.05,5.1,2.1,-.4,1.4),(-1.55,4.9,2.9,.1,1.4),(-1.2,5.9,.45,.2,1.4),(-1.75,5.9,.5,-.2,1.4)):c=B.at(b,r,h);yield leaf(c,B.at(b+db*.5,r+.9,h+.9)-c,B.out(b)+B.up*.4,z,'plum',.27)
    c=B.at(pi,5.25,.55);o=unit(B.out(pi)+B.up*.15);e=B.x;d=unit(np.cross(o,e));d=d*np.sign(d[1]);yield from bigbow(c+o*.1,(e,d,o),2.5,1.0,'rose',.5,(-.3,-.2),(.5,.45),50,None,.10,.4,(.28,.5,.44),((1.3,.45,.3),),n=15,rows=9)
def bonnetties():
    """Long ribbons hang from the back bow and beside the roses."""
    for i,(x,z,y1,w,g) in enumerate(((-.7,5.3,5.8,.52,1),(.65,5.4,7.2,.55,-1),(-4.9,2.2,4.4,.46,1),(-4.6,3.0,2.8,.42,-1))):
        y0=-3.3 if abs(x)<2 else -4.6;q=[[x*.5 if abs(x)<2 else x,y0,z-.3]]+[[x+.35*g*sin(2.2*TAU*t+i),y0+(y1-y0)*t,z+.35*t+.22*cos(2.2*TAU*t+i)] for t in np.linspace(.2,1,6)];n=[[cos(.8*sin(TAU*t)),0,sin(.8*sin(TAU*t))] if abs(x)<2 else [.35+.5*sin(TAU*t),0,.9] for t in np.linspace(0,1,7)];yield from ribbon(q,np.array(n),[w*.5,w*.9,w,w,w*.95],'rose',None,.6,.22,5,24)
def stole():return wrap('wrap','jet',.55,.25)
def leafs():return fan('fan','tarnish','tarnish')
def grip():return handle('tarnish','garnetgem','rose')
parts=dict(skin=bare_skin,bodice=bodice,collar=collar,necklace=necklace,belt=belt,earrings=earrings,shoulder=shoulder,bare=bare,sleeve=sleeve,glove=hands,under=under,skirt=skirt,panel=panel,overskirt=overskirt,ribbons=ribbons,sash=sash,shoes=footwear,lowroll=lowroll,napecurls=napecurls,templecurls=templecurls,bonnet=bonnet,bonnetties=bonnetties,stole=stole,fan=leafs,handle=grip)
parts=shared(parts,dict(jet=('cloths',0),glove=('cloths',1),velvet=('cloths',2),tarnish=('trims',0),garnetgem=('trims',1),dusk=('petals',0),plum=('petals',1)))
