"""TO1. Rosé Empress: ivory over blush, a cast rose emblem, great hip bows that fall into lined panels, and a long train."""
from .atelier import *
from .accused import strand,chest
from .penelope import face
from .empress import skin as bare_skin

G=Gown([[9.0,3.28,2.28,2.28],[9.7,3.50,2.42,2.52],[10.5,3.98,2.76,3.15],[11.4,4.90,3.36,4.02],[12.4,6.25,4.12,5.00],[13.8,8.10,5.08,6.20],[15.6,9.55,6.30,7.45],[17.8,10.95,7.50,8.80],[20.2,12.20,8.55,10.15],[22.2,13.00,9.20,11.00],[23.8,13.45,9.55,11.50]],tail=(.7,9.0))
def raise_(p):p=p.copy();p[...,1]=np.minimum(p[...,1],23.72);return p

# ---------------------------------------------------------------- bodice
def neckline(turn):
    a=TAU*np.asarray(turn);return 2.55+.62*bell(sin(a),.17)*(cos(a)>0)-.22*bell(abs(sin(a))-.52,.28)*(cos(a)>0)+.62*ease((.1-cos(a))/1.1)
def scrolls(c,axes,plan,r,mat='enamel',scale=1):
    """Mirrored cast scrolls. plan: (x, y, angle, length, turn)."""
    e,d,o=axes
    for x,y,a,l,b in plan:
        for s in (-1,1):yield from curl(c,(e*s,d,o),(x*scale,y*scale),a,l*scale,b,r,mat,15,5,.12)
def bent(parts,c,depth):
    """Lay flat ornament on a curved body. depth(x, y) is the front of that body at each point."""
    for m,p in parts:v=p.vertices;v[:,2]+=depth(v[:,0],v[:,1])-c[2];yield m,p
def bodice():
    y=np.linspace(0,1,18)[:,None]
    for k in (0,1):
        turn=np.linspace(-.25,.25,49)+.5*k;top=neckline(turn);low=9.5+.6*bell(TAU*turn,.35)*(k==0);h=top+(low-top)*y;m=grid(torso(turn[None],np.minimum(h,9.9),.13+.22*np.clip((h-9.2)/.8,0,1)));yield 'corset',m
    turn=np.linspace(0,1,97);top=neckline(turn)
    # Blush roll and a small standing frill along the neckline.
    t=np.linspace(0,1,5)[:,None];ph=TAU*(26*turn+.8*sin(TAU*2*turn));q=torso(turn[None],(top+.16)[None]-.50*t-.05*t*sin(ph)[None],.20+.13*t+.08*t*sin(ph)[None])
    for r in (0,1):
        m=grid(q-(unit(q*[1,0,1])*.04 if r else 0),True,r==1);m.vertices[:,4]=np.clip(.50+.35*t+.12*sin(ph)[None],0,1).ravel();yield 'satin',m
    yield 'blush',uv(tube(torso(turn,top+.15,.20),.105,6),None,(.45,.9));yield beads(torso(turn[::2],top[::2]+.32,.20),49,.045,'gold')
    for s in (-1,1):
        for q0,w in ((.105,.050),(.175,.125)):
            t=np.linspace(0,1,15);y0=neckline(np.array(s*q0))+.25;yield 'gold',tube(torso(s*(q0+(w-q0)*t**.8),y0+(9.5-y0)*t,.155),.034,4)
    yield from bent(heart_emblem(),torso(0,5.05,.30),lambda x,y:chest(np.clip(x,-3.4,3.4),y,.30)[...,2])
def heart_emblem():
    """Petals and scrolls round a rose heart."""
    c=torso(0,5.05,.30);ax=frame([0,.02,-1]);e,d,o=ax
    yield from scrolls(c,ax,[(.10,-1.30,-.25,2.9,2.9),(.30,1.55,.25,2.5,-2.6),(1.05,-.55,.9,2.3,1.7),(.15,2.3,.75,1.6,-2.4),(.75,-1.75,-.9,1.7,2.6),(1.35,.55,-.2,1.5,2.3)],.095)
    a=np.linspace(0,TAU,41);hx=16*sin(a)**3/16;hy=-(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/16;q=c+e*(hx*1.22)[:,None]+d*(hy*1.22)[:,None]+o*.16;yield 'enamel',tube(q,.085,6,closed=True)
    k=np.linspace(.02,1,5)[:,None];f=c+e*(hx*1.16*k)[...,None]+d*(hy*1.16*k+0*hx)[...,None]+o*(.12+.24*(1-k**2)+0*hx)[...,None];m=grid(f,True);m=grid(f,True,(m.vertices[:,5:]@o).mean()<0);m.vertices[:,4]=np.repeat(.95-.38*k[:,0],41);yield 'blush',m
    yield from flower(c+d*2.05+o*.20,o,.52,BUD,'rosebud','gold',.3,3,3);yield drop(c+d*2.95+o*.16,.16,'pearl')
    for s in (-1,1):
        for x,y,b in ((.65,1.95,.5),(1.25,-1.25,-.7)):yield leaf(c+e*s*x+d*y+o*.12,e*s*cos(b)+d*sin(b),o,.72,'rosebud',.25)
    for s in (-1,1):
        for q0,w in ((.105,.050),(.175,.125)):
            t=np.linspace(0,1,15);y0=neckline(np.array(s*q0))+.25;yield 'gold',tube(torso(s*(q0+(w-q0)*t**.8),y0+(9.5-y0)*t,.155),.034,4)
def necklace():
    p,m=band('blush',.06,.36,.09,wave=.04);yield m;yield 'gold',tube(p[-1],.035,4)
    c=torso(0,1.12,.16);ax=frame([0,-.15,-1]);yield beads([p[-1,0],c-[0,.35,0]],5,.04,'gold');yield from scrolls(c,ax,[(.02,-.10,-.3,.75,2.6),(.02,.12,.3,.75,-2.6)],.045);yield from jewel(c+[0,0,-.10],[0,-.15,-1],.16,'gold','gem',(1,1.25));yield drop(c+[0,.55,-.06],.12,'pearl')
def earrings():
    for s in (-1,1):
        c=np.array([s*4.18,-1.72,-2.4]);yield 'gold',orb(c,[.10,.15,.15],8,5);yield from flower(c+[s*.10,0,0],[s,0,-.4],.30,BUD,'rosebud','gold',0,5,1,cols=3);yield drop(c+[s*.04,.52,0],.15,'pearl')

# ---------------------------------------------------------------- arms
def sleeve(side=1):
    """Two short ruffles below the bare shoulder and layered ivory ones at the wrist."""
    yield from cloth_cuff(side,2.62,((1.55,.62,8),(1.05,.46,9)),'satin','blush',4+side)
    a=np.linspace(0,TAU,41);r=[np.interp(2.6,ARM[:,0],ARM[:,i])+.17 for i in (1,2)];yield 'blush',uv(tube(np.stack([5.95*side+r[0]*around(sin(a)),2.6+0*a,-r[1]*around(cos(a))],-1),.13,6,closed=True),None,(.4,.85))
    yield from cloth_cuff(side,8.75,((1.95,1.02,8),(1.35,.78,9)),'satin','blush',14+side,lean=.35);yield from cloth_cuff(side,8.80,((-.62,.42,10),),'satin','satin',24+side,49,.1)
    r=[np.interp(8.75,ARM[:,0],ARM[:,i])+.17 for i in (1,2)];yield 'blush',uv(tube(np.stack([5.95*side+r[0]*around(sin(a)),8.76+0*a,-r[1]*around(cos(a))],-1),.13,6,closed=True),None,(.4,.85))
    f=unit([side*.72,-.05,-.75]);c=np.array([5.95*side+side*1.12,8.72,-1.25]);yield from bow(c,frame(f),.92,.38,'blush',.20,[(-.35,1.15,.15),(.42,1.0,.15)],-.06,5,None,.4,15,5);yield from flower(c+f*.30,f,.40,ROSE,'rosebud','gold',0,6,1,cols=3)
    c=np.array([5.95*side+side*1.40,2.58,-1.15]);yield from flower(c+f*.12,f,.44,ROSE,'rosebud','gold',1,7,1,cols=3)
def hands(side=1):return glove(side,7.6,'leather')

# ---------------------------------------------------------------- skirt
def opening(y):return np.interp(y,[9.5,11,13,16,20,23.8],[5,17,25,30,33,34])
def under(grand=0):yield from G.under('blush',grand,.38)
def front(grand=0):
    """Blush skirt in deep upright folds, with a scalloped edge."""
    p,_=G.fall(-41,41,9.75,23.52,12,.40,.20,109,16,3,grand,(0,0),.06,.30,.05,rise=.5);r=1/(len(p)-1);ups=((r,.33),(2*r,.45));yield from tucked(p,G.lined(p,'blush',base=.62,up=ups,grand=grand),ups);yield from stitched(p,'vine',(11,16),(3,106),.03,(.98,.04))
def tucked(p,sheets,ups,wide=7,plain=None):
    """The lining beside an open edge. Where the cloth turns in, towards the body is not behind the cloth, so there it follows the cloth itself.
    plain: the rows of a simple lining and the shares they lie at. Away from the edge the lining stays on that one."""
    n=normals(p,False);k=len(p)-1;rows=[k,k]+[k*(1-w) for w,_ in ups];q=lambda a,r:a[int(r)]*(1-r%1)+a[min(int(r)+1,k)]*(r%1)
    e=np.minimum(np.arange(p.shape[1]),np.arange(p.shape[1])[::-1]);f=ease(np.clip((wide-e)/3,0,1))[:,None]
    for name,m in sheets:
        v=m.vertices[:,:3].reshape(-1,p.shape[1],3);last=len(v)-len(ups)
        if plain:
            old,at=plain;old=old.reshape(-1,p.shape[1],3)[1:]
            for i,(w,_) in enumerate(ups):x=np.interp(w,(0,*at),np.arange(len(old)));j=min(int(x),len(old)-2);v[last+i]=old[j]*(1-x+j)+old[j+1]*(x-j)
        for i,r in enumerate(rows[2:]):v[last+i]=v[last+i]*(1-f)+(q(p,r)-q(n,r)*.07)*f
        m.vertices[:,:3]=v.reshape(-1,3)
        # The mod draws a quad as two triangles along the diagonal of its lowest corner. The lining runs from the hem upwards, so it was split the other way
        # than the cloth and came through in twisted folds. Counted from the other side, both have the same diagonal.
        w=p.shape[1];m.vertices=m.vertices.reshape(-1,w,8)[:,::-1].reshape(-1,8);m.faces=m.faces//w*w+w-1-m.faces%w;yield name,m
def overskirt(grand=0):
    """Ivory over blush. It opens in front and runs out into the train in broad overlapping folds."""
    lo=lambda t:opening(9.75+13.8*t);hi=lambda t:360-opening(9.75+13.8*t)
    p,_=G.fall(lo,hi,9.75,23.48,17,.86,.70,197,18,12,grand,(0,0),.45,.60,.10,pool=.28,rise=.95)
    d=abs((np.degrees(np.arctan2(p[...,0],-p[...,2]))+180)%360-180);lie=np.linspace(0,1,18)[:,None];p=shift(p,np.maximum(0,1.05*ease(np.minimum(1,lie/.25))*(1-ease((d-50)/14))-G.land(p,grand)))
    k=np.minimum(np.arange(197),np.arange(197)[::-1]);p=shift(p,-(.42*np.exp(-(k/1.1)**2))[None]*np.minimum(1,lie/.15));
    # The hem curves outwards. A lining with two rows went straight on and came out in front beside the opening. Its rows are rows of the cloth, or the two cross in a twisted fold.
    r=1/(len(p)-1);ups=((r,.30),(2*r,.43),(3*r,.52),(4*r,.6))
    plain=dict(G.lined(p,'satin','blush',base=.60,up=((.08,.35),(.20,.6)),grand=grand))['blush'].vertices[:,:3],(.08,.20)
    for name,m in G.lined(p,'satin','blush',base=.60,up=ups,grand=grand):yield from tucked(p,[(name,m)],ups,plain=plain) if name=='blush' else [(name,m)]
    yield from stitched(p,'vine',(12,18),(5,192),.035,(.80,.02))
    for e in (1,-1):
        i=np.arange(1,6) if e>0 else np.arange(195,190,-1);q=p[:,i]+normals(p,False)[:,i]*.07;q=np.stack([path(q[:,j],50) for j in range(5)]);w=unit(q[-1]-q[0]);q=np.stack([q[0]+w*(1.15*u)+unit(q[0]*[1,0,1])*(.08*sin(pi*u)) for u in np.linspace(-.12,1,5)]);yield from strip(q[:,8:],'braid',12.,reverse=e>0)
def swags(grand=0):
    """Two lengths cross the front of the waist and run to the hip bows. A third hangs across the back."""
    for s in (-1,1):
        def d(v):return [(s*a,b) for a,b in v] if s>0 else [(s*a,b) for a,b in v][::-1]
        lo,hi=(1,98) if s>0 else (-98,-1);p,_=G.swag(lo,hi,9.62,d([(1,10.3),(10,11.9),(24,13.6),(42,14.9),(60,15.0),(80,14.3),(98,13.0)]),[(s*5,9.6,5),(s*94,11.6,7)],1.05,.60,69,17,21+s,grand,.55,(.06,.08),.08,tuck=.8,rest=.95);yield from G.lined(p,'satin','blush',base=.60,grand=grand,gap=.28)
        q=p[-1]+normals(p,False)[-1]*.05;yield beads(q[3:-3],49,.055,'gold')
    p,_=G.swag(88,272,9.62,[(88,13.4),(108,15.0),(132,16.4),(156,17.2),(180,17.5),(204,17.2),(228,16.4),(252,15.0),(272,13.4)],[(106,10.8,8),(254,10.8,8),(180,9.4,9)],1.25,1.15,121,18,44,grand,.75,(.05,.05),.08,tuck=.9,rest=1.55);yield from G.lined(p,'satin','blush',base=.60,grand=grand,gap=.30)
HIP=112
def bows(grand=0):
    """Hip bows. Each knot also gathers the panels, so the cloth runs on from one to the other."""
    for s in (-1,1):
        for a0,a1,y0,line,count,j in ((92,134,11.9,[(92,20.6),(102,22.0),(113,23.0),(124,21.4),(134,19.6)],4,1),(48,92,11.9,[(48,18.0),(59,19.7),(70,21.2),(81,19.6),(92,18.2)],3,2)):
            # Narrow at the knot, wide at the end.
            m0=(a0*.25+HIP*.75);m1=(a1*.25+HIP*.75);f=lambda t,a,b:a+(b-a)*ease(np.minimum(1,t/.75))
            L=[(s*a,b) for a,b in line];L=L if s>0 else L[::-1];lo=(lambda t:f(t,m0,a0)) if s>0 else (lambda t:-f(t,m1,a1));hi=(lambda t:f(t,m1,a1)) if s>0 else (lambda t:-f(t,m0,a0))
            p,side=G.fall(lo,hi,y0,L,count,.44,.78,43,16,50+j+s,grand,(.08,.08),.35,.3,.9 if j==1 else 1.15,rise=.22);yield from G.lined(p,'satin','blush',base=.62,up=((.10,.16),(.30,.42)),grand=grand);yield from trim(p,side)
        c,e,d,o=G.frame(s*HIP/360,11.45,2.0,grand);o=unit(unit(o*[1,0,1])+[0,-.22,0]);e=unit(e-o*(e@o));d=np.cross(o,e);d=d*np.sign(d[1]);c=c+o*.45;ax=(e*s,d,o)
        for x,(w,h,lift,sd) in enumerate(((4.3,1.55,-1.45,1),(2.9,1.10,.55,2))):
            for k in (-1,1):yield from loop(c+o*(.10+.12*x)+d*.12*x,(e*k,d,o),w*(1 if k*s>0 else .78),h,.78-.2*x,'satin',lift*(1+.25*k),.10*k,70+sd+k,19,8,'blush',.55)
        yield from knot(c+o*.42,ax,.62,.78,.46,'satin');yield from flower(c+o*.95,o,1.02,ROSE,'rosebud','gold',s,80,1)
        for b in (.5,2.5,4.4):yield leaf(c+o*.62,e*cos(b)+d*sin(b),o,1.55,'rosebud',.27)
        # Cast scrolls with a drop hang below the bow.
        c,e,d,o=on_cloth(p,s*70,16.3);c=c+o*.55;yield from scrolls(c,(e,d,o),[(.05,-.95,-.4,1.9,2.8),(.05,.25,.3,1.7,-2.7),(.35,-.25,.6,1.2,2.2)],.085);yield from flower(c+o*.12-d*.35,o,.50,BUD,'rosebud','gold',0,81,3,cols=3);yield drop(c+d*1.55+o*.10,.20,'gem');yield drop(c+d*2.15+o*.10,.13,'pearl')
def trim(p,side):
    c=np.flatnonzero(side>.8);n=normals(p,False);yield from strip((p+n*.045)[-5:-1,c[0]:c[-1]+1],'braid',12.,v=(0,1))
def emblem(grand=0):
    c=G.frame(0,12.75,1.35,grand)[0]
    def lie(x,y):k=np.interp(y,G.y,G.x);return G.surface(np.arcsin(np.clip(x/k,-.9,.9))/TAU,y,1.35,grand)[...,2]
    slope=lambda x,y:c[2]+lie(x,y)-lie(0*x,y)
    yield from bent(cluster(grand),c,slope);yield from waistknot()
def cluster(grand=0):
    """Rose cluster and cast scrolls where the overskirt parts."""
    c,e,d,o=G.frame(0,12.75,1.35,grand);ax=(e,d,o)
    yield from scrolls(c,ax,[(.35,-.55,-.35,3.6,2.3),(.35,.35,.35,3.6,-2.3),(1.5,-.05,-.55,2.5,2.8),(.12,-1.0,-1.1,2.1,2.7),(.12,1.0,1.1,2.4,-2.7),(2.2,.30,.2,1.7,-2.5)],.12)
    for y,l in ((-1.25,1.35),(1.35,1.75)):
        z=np.sign(y);q=np.array([[0,y],[.24,y+z*l*.35],[0,y+z*l],[-.24,y+z*l*.35]]);yield 'enamel',tube(c+e*q[:,:1]+d*q[:,1:]+o*.14,.07,5,closed=True);yield drop(c+d*(y+z*l*.42)+o*.16,.15,'gem')
    for x,y,r,j in ((0,0,1.12,0),(-1.18,.28,.74,1),(1.18,.22,.78,2),(-.55,.98,.56,3),(.60,.95,.52,4)):yield from flower(c+e*x+d*y+o*(.22+.10*(j==0)),unit(o+.22*e*x+.2*d*y),r,ROSE,'rosebud' if j in (0,3,4) else 'ivoryrose','gold',j,85+j,1)
    for b in (.25,1.0,2.1,2.9,3.7,5.7):yield leaf(c+(e*cos(b)+d*sin(b))*.9+o*.10,e*cos(b)+d*sin(b),o,1.25,'rosebud',.27)
def waistknot():
    """Bow and rose, one line above the emblem."""
    q=torso(0,9.45,.70)+[0,0,-.10];yield from bow(q,frame([0,-.1,-1]),1.35,.56,'blush',.30,[(-.55,1.5,.22),(.62,1.35,.22)],-.15,2,None,.5,17,7);yield from flower(q+[0,0,-.36],[0,-.1,-1],.50,ROSE,'rosebud','gold',0,90,1,cols=3)
def footwear():return shoes('satin','gold','gem')

# ---------------------------------------------------------------- hair
TIE=np.array([-3.55,-8.05,1.75])
def front_hair():
    """Side-swept fringe from a parting on the wearer's left. Each lock keeps the direction of its root."""
    tips=[(-3.95,-2.1,.42,1.05),(-3.30,-3.55,.60,1.10),(-2.50,-2.95,.70,.92),(-1.85,-4.55,.66,.96),(-1.05,-4.05,.72,.92),(-.30,-5.15,.55,.95),(.50,-4.75,.45,.80),(1.38,-5.45,.16,.84),(2.25,-5.25,-.26,.90),(2.90,-4.05,-.44,.92),(3.45,-4.35,-.44,.92),(3.95,-2.2,-.36,.96)]
    yield from fringe(1.35,tips,((-3.3,-4.9),(-2.0,-5.3),(-.6,-5.6),(1.5,-5.7),(2.7,-5.2),(3.5,-4.8)))
def framing():
    """Two waved locks in front of each ear."""
    for s in (-1,1):
        for x,z,y1,w,ph,m in ((3.95,-3.25,2.2,.62,0,'berry'),(4.35,-2.35,3.3,.70,1.3,'wine'),(4.05,-3.45,.4,.34,2.2,'berry')):
            y=np.linspace(-6.6,y1,9);t=np.linspace(0,1,9);q=np.stack([s*(x+.34*t*sin(TAU*(y+ph)/5.2)+.25*t),y,z-.35*t+.28*t*cos(TAU*(y+ph)/5.2)],1);q[0]=[s*3.3,-7.7,z+.55];yield m,lock(q,np.array([.18,.62,.95,1.05,1.08,1.,.82,.45,.01])*w,34,[1,0,.5],.45,.5*s,8)
def heart():
    """The two small locks at the parting that close to a heart."""
    for s in (-1,1):
        t=np.linspace(0,1,9);x=np.array([0,.10,.55,1.0,1.18,.98,.62,.28,.10]);y=np.array([0,-.65,-1.30,-1.75,-2.20,-2.55,-2.58,-2.32,-1.98]);yield 'berry',lock(np.stack([1.35+s*x*.74,-8.98+y*.68,-1.4+.15*sin(3*t)],1),[.16,.30,.34,.33,.31,.27,.21,.13,.01],26,[0,0,1],.7,0,8)
def crown():
    yield from scalped()
    yield from sweeps(down=True)
def gathered():
    """All hair is drawn over the back of the head to a tie at the wearer's right."""
    yield from combed()
    for i,(a,w,b) in enumerate((((4.0,-7.0,-3.0),1.0,(0,-2.2,0)),((4.3,-5.2,-2.4),1.08,(.2,-1.6,1.2)),((4.4,-3.6,-1.0),1.12,(.6,-.8,2.2)),((4.1,-2.3,1.4),1.1,(1.0,0,2.2)),((2.9,-1.7,3.0),1.1,(.8,0,1.6)),((1.1,-1.3,3.6),1.1,(0,0,1.2)),((-1.0,-1.3,3.6),1.1,(-.4,0,.8)),((-2.8,-1.7,2.9),1.1,(-1.2,0,.6)),((-4.2,-2.6,1.0),1.1,(-1.2,0,0)),((-4.3,-4.2,-1.0),1.05,(-1.,0,0)),((-4.1,-6.0,-2.8),.95,(-.8,-.6,0)))):
        yield drawn(a,TIE,np.array([.62 if i<3 or i>8 else .22,.90,1.,1.02,.95,.80,.60,.40])*w,'berry' if i%2 else 'wine',.16+.12*(i%2),b)
    for i,(a,w,b) in enumerate((((2.4,-8.7,-3.1),.9,(.4,-1.2,.6)),((3.6,-8.1,-2.6),.95,(.4,-1.2,1.6)),((-2.4,-8.7,-3.1),.85,(-.4,-1.2,0)))):yield drawn(a,TIE,np.array([.70,.92,1.,1.,.9,.72,.55,.40])*w,'berry',.24,b)
    a=np.linspace(0,TAU,17);yield 'wine',tube(TIE+np.array([-.25,-.1,.15])+np.stack([.45*sin(a),.62*cos(a),.75*sin(a)],1),.26,7,closed=True)
def tail():
    """High side section. Heavy waves leave the tie, cross the shoulder and end in separate curls."""
    for i,(dx,dz,end,w,ph,m) in enumerate(((0,.2,12.4,1.25,0,'wine'),(-.75,-.45,10.6,1.05,.8,'berry'),(.65,.75,11.8,1.10,1.9,'berry'),(-.35,.95,13.4,1.02,3.0,'berry'),(-1.25,.35,9.2,.86,2.2,'berry'),(.25,-.75,9.8,.80,4.1,'berry'),(.95,.15,13.0,.82,5.0,'wine'),(-.85,.55,11.4,.36,1.2,'berry'))):
        y=np.array([TIE[1],-8.75,-7.6,-5.6,-3.2,-.8,1.6,4.0,6.4,8.6,end-1.2,end]);t=np.linspace(0,1,12);k=ease(t/.35);wave=sin(TAU*(y+ph*1.1)/7.4)
        x=TIE[0]+np.interp(t,[0,.10,.25,.45,.7,1],[0,-.85,-2.05,-2.75,-3.35,-3.05])+dx*k*(1+.5*t)+k*(.55+.45*t)*wave;z=TIE[2]+np.interp(t,[0,.10,.3,.6,1],[0,.35,.85,2.05,3.75])+dz*k*(1+.4*t)+.42*k*cos(TAU*(y+ph)/7.4+.5)
        x[-1]+=.8*sin(ph*2+1);yield m,lock(np.stack([x,y,z],1),w*np.array([.28,.62,.95,1.10,1.15,1.05,1.12,1.0,1.02,.80,.42,.01]),46,[.5,0,1],.55,.5*sin(i*2.1),9)
def waves():
    """All lengths down. Broad waves over the back and both shoulders."""
    for i in range(7):d=(i-3)/3.1;q,w=strand(d,-.50,10.4+.7*cos(i*2.1),.7*d+1.1,1.78,.8,8.6);yield 'wine',lock(q,w,34,[1,0,-.6*d],.38,0,7)
    for i,(d,end) in enumerate(((-1.02,9.4),(-.74,11.2),(-.45,10.0),(-.16,11.5),(.13,10.3),(.42,11.3),(.72,9.8),(1.0,10.8))):q,w=strand(d,.08+.24*(i%2),end,1.2*d+.6*sin(i*1.9),1.30,1.05,7.8);yield 'berry',lock(q,w,46,[1,0,-.7*d],.52,.55*sin(i*2.1),9)
    for i,(d,end) in enumerate(((-.86,9.6),(-.30,10.2),(.28,9.8),(.86,10.4))):q,w=strand(d,.62,end,1.2*d+1.5+.5*i,.62,1.1,7.2);yield 'berry',lock(q,w,42,[1,0,-.6*d],.58,.6*cos(i*1.7),8)

def ribbonbow(loose=0):
    """Pointed ivory bow with blush lining, a rose, cast scrolls and hanging accents."""
    c=np.array([-4.75,-8.05,.35]) if not loose else np.array([-4.55,-7.0,-.75]);o=unit(np.array([-.74,-.16,-.66]));ax=frame(o,(.22,-1,0));e,d,_=ax
    for k,w,h,l,sd in ((1,3.3,1.25,-1.75,1),(-1,3.0,1.15,-.75,2),(1,2.15,.80,.75,3),(-1,1.9,.75,1.10,4)):yield from loop(c+o*(.05*sd),(e*k,d,o),w,h,.62,'satin',l,.12*k,sd,21,7,'blush',1.)
    for x,y,w in ((-1.15,3.5,.42),(.55,3.9,.44)):yield from ribbon([c,c+e*x*.4+d*y*.3+o*.25,c+e*x*.9+d*y*.7+o*.12,c+e*x*1.05+d*y+o*.20],e,[w*.4,w,w*1.1,w*.8],'satin','blush',.8,.18,5,18)
    yield from knot(c+o*.30,ax,.42,.52,.34,'satin');yield from scrolls(c+o*.42,ax,[(.12,-.35,-.6,1.35,2.6),(.12,.40,.6,1.35,-2.6)],.065);yield from flower(c+o*.62,o,.72,ROSE,'rosebud','gold',0,95,1)
    for x,l in ((-.42,1.25),(.10,1.70),(.55,1.10)):
        q=c+e*x+d*.45+o*.50;yield beads([q,q+[0,l*.5,0],q+[0,l,0]],8,.045,'gold');yield drop(q+[0,l+.18,0],.14,'gem' if x==.10 else 'pearl')

def stole():return wrap('wrap','rosetrim',.55,.1)
def leafs():return fan('fan','gold','gold')
def grip():return handle('gold','gem','blush')
parts=dict(face=face,skin=bare_skin,bodice=bodice,necklace=necklace,earrings=earrings,shoulder=shoulder,bare=bare,sleeve=sleeve,glove=hands,under=under,front=front,overskirt=overskirt,swags=swags,bows=bows,emblem=emblem,shoes=footwear,bangs=front_hair,framing=framing,heart=heart,crown=crown,gathered=gathered,tail=tail,waves=waves,bow=ribbonbow,stole=stole,fan=leafs,handle=grip)
parts=shared(parts,dict(enamel=('trims',0),gold=('trims',1),pearl=('trims',2),gem=('trims',3),braid=('cuts',0),leather=('cuts',1),rosetrim=('trims',0),rosebud=('petals',0),ivoryrose=('petals',1)))
