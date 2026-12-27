"""Scarlet Regent (Seraphina): a ceremonial court gown of our own in ruby velvet over wine, with striped revers, pointed shoulders and a standing fan collar."""
from .tailor import *
from . import coiffure
from .atelier import onhead,drawn
from .penelope import lock
from .empress import skin as bare_skin,raised
from .modern import armat,sleeve_,lit,cord_,piece,outwards,spread,neckring
class Court(Gown):
    """grand 2 is the imperial train of 2.5: as wide as the grand skirt, but it runs out much farther and draws together towards its end."""
    LONG=18.4
    def envelope(self,turn,y,grand=0):
        if grand!=2:return super().envelope(turn,y,grand)
        p=super().envelope(turn,y,1);a=TAU*np.asarray(turn,float);y=np.asarray(y,float);rear=np.maximum(0,-cos(a));d=np.clip((y-13)/10.7,0,1);p[...,2]+=self.LONG*rear**2.3*(.30*np.clip((y-11.5)/12.2,0,1)**2+.70*d**1.9)-self.tail[1]*rear**1.8*d**1.9;return p
G=Court([[9.0,3.25,2.26,2.26],[9.7,3.45,2.40,2.55],[10.4,4.05,2.74,3.35],[11.3,4.95,3.30,4.45],[12.4,6.05,4.00,5.45],[13.8,7.25,4.85,6.40],[15.6,8.45,5.95,7.45],[17.8,9.70,7.10,8.70],[20.2,10.90,8.20,10.05],[22.2,11.80,8.95,11.00],[23.8,12.35,9.40,11.60]],tail=(1.1,9.6),wide=(.45,.2,.4))

# ---------------------------------------------------------------- bodice
def neckline(turn):
    a=TAU*np.asarray(turn);return 2.35+.30*bell(sin(a),.20)*(cos(a)>0)-.55*bell(abs(sin(a))-.80,.30)*(cos(a)>0)-.35*ease((.1-cos(a))/1.1)
def onbod(turn,y,off):
    """The torso, and below the waist the point that lies on the skirt."""
    turn,y,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(y,float),np.asarray(off,float));p=torso(turn.ravel(),np.minimum(y,9.9).ravel(),(off+.30*np.clip((y-9.2)/.8,0,1)).ravel()).reshape(turn.shape+(3,));low=np.maximum(0,y-9.9);p[...,1]+=low;p[...,2]-=.35*low;return p
def bodice():
    """Ruby velvet, boned and pointed, between two dark side panels."""
    yield from corset(neckline,'velvet',1.15,shaded=panels(.52));yield from edging(neckline,'metal',.075)
    for s in(-1,1):
        # A dark panel under each arm, narrower at the waist, with piping on both seams.
        k=np.linspace(0,1,17)[:,None];a=s*np.linspace(.148,.262,9)[None];y0=neckline(a)+.05;y=y0+(9.75-y0)*k;p=onbod(s*(.205+(abs(a)-.205)*(1-.30*k)),y,.165);yield lit(p,'dark',.50+.12*cos(TAU*8*(abs(a)-.2)))
        for j in(0,-1):yield cord_(p[:,j]+unit(p[:,j]*[1,0,1])*.02,'metal',.040,5)
    yield from boning(neckline,'metal',seams_=((.108,.056),),r=.030)
    for s in(-1,1):h=np.linspace(2.0,9.6,19);t=s*(.5-.105*(1-.45*(h-2.0)/7.6));yield cord_(onbod(t,h,.17),'metal',.032,5)
def closing():
    """Small gold buttons down the middle of the back."""
    h=np.linspace(1.75,9.2,13);yield cord_(onbod(.5+0*h,h,.155),'dark',.030,4)
    for y in h[1:]:yield 'metal',uv(orb(onbod(.5,y,.20),[.10,.10,.06],8,5),None,(.45,.98))
def halfwide(y):return np.interp(y,[1.6,3.,5.,7.5,10.4],[.098,.080,.054,.030,.006])
def insert():
    """Pleated ivory silk fills the front up to the collarbones. Gold clasps hold the velvet over it."""
    y=np.linspace(1.62,10.25,31)[:,None];k=np.linspace(-1,1,33)[None];t=halfwide(y)*k;f=pleat(TAU*7*k);p=onbod(t,y+.12*k**2*(1-(y-1.6)/8.6),.17+.035*f);yield lit(p,'ivory',.66+.20*f-.05*abs(k),n=outwards(p))
    for j in(0,-1):yield cord_(p[:,j]+unit(p[:,j]*[1,0,1])*.03,'metal',.062,6)
    yield cord_(p[0]+[0,-.02,-.02],'metal',.060,6)
    for i,h in enumerate((3.35,4.85,6.30,7.70,9.0)):
        w=float(halfwide(h));c=onbod(0.,h,.24);o=unit(c*[1,0,1]);z=(.32,.29,.26,.23,.20)[i]
        for s in(-1,1):
            q=onbod(s*np.linspace(.0,w+.020,7),h-.10*sin(np.linspace(0,pi,7)),.23);yield cord_(q,'metal',.040,5);e=onbod(s*(w+.016),h,.22);d=unit(e-onbod(s*(w-.01),h,.22))
            for a in(-.75,0,.75):yield leaf(e,d*cos(a)+np.array([0,1.,0])*sin(a),unit(e*[1,0,1]),z*1.35,'metal',.34)
        yield from jewel(c,o,z*.62,'metal','stone',(1,1.25))
def fan(turn,k,off=0):
    """The standing collar: it leaves the shoulders, bows outwards and stands up behind the head."""
    turn,k,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(k,float),np.asarray(off,float));g=[0,.3,.65,1.];w,d,h=[np.interp(k,g,q) for q in([3.45,4.90,6.55,7.70],[2.50,4.05,5.75,6.85],[1.02,.55,-.75,-2.65])]
    m=ease((abs(((turn+.5)%1)-.5)-.165)/.13);near=.34+.66*m;b=TAU*turn;w=3.45+(w-3.45)*near;d=2.50+(d-2.50)*near;h=1.02+(h-1.02)*(.22+.78*m);n=np.stack([sin(b),0*b,-cos(b)],-1);u=np.array([0,-1.,0])
    return np.stack([w*np.sign(sin(b))*abs(sin(b))**.86,h,-d*np.sign(cos(b))*abs(cos(b))**.86],-1)+(n*np.interp(k,g,[0,.35,.8,1.])[...,None]*-1+u*.4)*off[...,None]
def collar():
    """Pressed pleats of ivory silk, lilac in the hollows, on gold ribs. The edge runs in shallow scallops."""
    N=15;c=N*8+1;t=np.linspace(.165,.835,c)[None];s=np.linspace(0,N,c)[None];k=np.linspace(0,1,11)[:,None];f=1-abs((s%1)*2-1);e=1-.055*(1-sin(pi*(s%1))**.6);p=fan(t,k*e,.26*k*f)
    n=normals(p,False);n=n*np.sign((n*-(p*[1,0,1])).sum());yield 'pleats',piece(p,n,np.linspace(.01,.99,c)[None],np.clip(.30+.52*f+.10*k,0,.97));yield 'pleats',piece(p-n*.05,-n,np.linspace(.01,.99,c)[None],np.clip(.80-.52*f,.05,.9))
    yield cord_(p[-1],'metal',.060,6)
    for i in range(N+1):j=min(c-1,i*8);yield cord_(p[:,j]+n[:,j]*.02,'metal',.030,4);q=p[-1,j]+unit(p[-1,j]-p[-2,j])*.10;yield 'metal',uv(orb(q,[.10,.10,.10],7,5),None,(.5,.98))
    yield cord_(p[0]+[0,.02,0],'metal',.075,6)
def necklace():
    """Gold leaves on a chain round the neck, longest in front, with small garnets between them."""
    a=np.linspace(-2.15,2.15,17)
    def at(b,y,o):t=np.interp(b,[-pi,0,pi],[-.5,0,.5]);return raised(torso(np.array([t]),np.array([y]),o),np.array([y]))[0]
    line=np.array([at(b,1.02+.52*cos(b/1.5)**2,.17) for b in np.linspace(-2.7,2.7,41)]);yield cord_(line,'metal',.050,6)
    for i,b in enumerate(a):
        y=1.02+.52*cos(b/1.5)**2;c=at(b,y,.20);z=.55+.62*cos(b/1.6)**2;o=unit(c*[1,0,1]+[0,-.55 if y<1.4 else -.2,0]);d=unit(at(b*1.02,y+.4,.20)-c);yield leaf(c,d,o,z,'metal',.36);yield leaf(c+o*.03,unit(d+.55*np.cross(o,d)),o,z*.62,'metal',.30);yield leaf(c+o*.03,unit(d-.55*np.cross(o,d)),o,z*.62,'metal',.30)
        if i%2==0:yield 'stone',orb(c+o*.09,[.085,.085,.085],7,5,True)

# ---------------------------------------------------------------- arms
def shoulder(side=1):
    """The inner side of the round is drawn in. With folded hands it would come through the foot of the standing collar."""
    for name,m in capped(side,'velvet',.12,.52):v=m.vertices;d=np.clip((5.2-v[:,0]*side)/1.9,0,1);v[:,0]+=side*.85*d;v[:,1]+=.95*d*(v[:,1]<2);yield name,m
def bare(side=1):yield from ()
def petals(side=1):
    """Pointed leaves of velvet over the shoulder, in three rows. Each is lined in the dark and edged with gold."""
    rows=((.62,4.75,.34,.95,(-.85,0,.85),.66),(.50,3.45,.62,1.75,(-.55,.55),.95),(.40,2.10,.85,2.65,(0,),1.02))
    for j,(y0,y1,o0,o1,spots,half) in enumerate(rows):
        for i,m in enumerate(spots):
            u=np.linspace(-1,1,13)[None];k=np.linspace(0,1,10)[:,None];tip=1-.62*abs(u)**1.35;kk=k*tip;a=pi/2+m+half*u*(1-.10*k);low=y1-.25*abs(m);y=y0+(low-y0)*kk;out=o0+(o1*(1-.16*abs(m))-o0)*kk**1.25+.16*sin(pi*kk)*(1-u*u)+.05*(i%2)
            c=armat(side,a,np.maximum(y,1.35),out);c[...,1]=y-.42*kk**2*(o1>1)*(1-abs(u))-.05*j;r=np.minimum(1,(.42+1.9*kk));c[...,0]=side*5.95+(c[...,0]-side*5.95)*r;c[...,2]*=r
            n=normals(c,False);n=n*np.sign((n*(c-[side*5.95,3.6,0])).sum());yield lit(c,'velvet',.46+.30*(1-abs(u))**1.5+.10*k,n=n);yield lit(c-n*.07,'dark',.45+.1*k,n=-n)
            rim=np.concatenate([c[2:,0],c[-1,1:-1],c[2:,-1][::-1]]);yield cord_(rim-np.concatenate([n[2:,0],n[-1,1:-1],n[2:,-1][::-1]])*.03,'metal',.058,5);yield cord_(c[2:9,6]+n[2:9,6]*.02,'metal',.026,4)
def sleeve(side=1):
    """A close velvet sleeve. It opens below the elbow in a pointed cuff that shows its striped lining."""
    y=np.r_[1.2,1.55,1.9,np.linspace(2.5,9.7,15)];yield from sleeve_(side,y,.15,'velvet',None,'dark',.50,.035,n=33,cap=None)
    a=np.linspace(0,TAU,41)[None]-pi/2;k=np.linspace(0,1,10)[:,None];ph=TAU*7*a/TAU;f=pleat(ph+.6);out=pi/2;g=.5+.5*cos(a-out);y=7.6+(1.55+1.75*g**1.6)*k;o=.17+(.62+.50*g)*k**1.7+.12*k*f;p=armat(side,a,y,o);ax=(5.95*side,0);n=outwards(p,True,ax);yield lit(p,'velvet',.52+.22*f*k+.08*k,True,ax)
    q=p-n*.06;m=len(k)
    for i in range(3,m-1):yield lit(q[i:i+2],'copper' if i%2 else 'dark',.58,n=-n[i:i+2])
    yield cord_(p[-1],'metal',.055,5,closed=True);yield cord_(p[0]+n[0]*.03,'metal',.05,5,closed=True)

# ---------------------------------------------------------------- skirts
def under(grand=0):yield from G.under('dark',grand,.36)
def basesheet(grand,_c={}):
    if grand not in _c:_c[grand],_=G.fall(-181,181,9.70,23.55,21,.36,.24,197,15,12,grand,(.004,.004),.10,.70,.05,rise=.7)
    return _c[grand]
def panel(c,grand,lo,hi,rows=23,cols=9,gap=.12,y1=23.5):
    """A smooth length of cloth on top of the folds. lo, hi: degrees by share fallen."""
    k=np.linspace(0,1,rows)[:,None];s=np.linspace(0,1,cols)[None];y=9.85+(y1-9.85)*k;a=lo(k)+(hi(k)-lo(k))*s;p=c.rest(G.surface(a/360,y,.10,grand),gap,2);return p
def skirt(grand=0):
    """Wine satin in long folds. In front a ruby panel hangs between two bands of gold brocade."""
    p=basesheet(grand);yield from G.lined(p,'wine',base=.56,up=((.08,.4),),grand=grand);c=Cover(G,grand).add(p)
    q=panel(c,grand,lambda k:-(3.5+2.6*k),lambda k:3.5+2.6*k,cols=13);f=pleat(np.linspace(-1,1,13)*TAU*1.5+.4)[None]*np.linspace(.2,1,23)[:,None];q=q+outwards(q)*(.06+.09*f)[...,None];yield lit(q,'ruby',.56+.26*f)
    for s in(-1,1):
        w=panel(c,grand,lambda k:np.minimum(s*(4.2+2.9*k),s*(11.0+3.6*k)),lambda k:np.maximum(s*(4.2+2.9*k),s*(11.0+3.6*k)),cols=9,gap=.16);n=outwards(w);yield lit(w,'gold',.60+.16*cos(np.linspace(-1,1,9)*1.4)[None]-.05*np.linspace(0,1,23)[:,None]);yield from patterned(w,'brocade',4.4,off=.035)
        for j in(0,-1):yield cord_(w[:,j]+n[:,j]*.03,'metal',.060,5)
        # Raised gold ribs cross the band in chevrons.
        for h in range(3,22,3):r=np.array([w[max(0,min(22,h))]*(1-z)+w[min(22,h+1)]*z for z in[0]])[0];t=abs(np.linspace(-1,1,9));r=np.stack([w[h,i]*(1-(1-t[i]))+w[h+1,i]*(1-t[i]) for i in range(9)]);yield cord_(r+n[h]*.05,'metal',.036,4)
    yield lit(np.stack([q[-1],q[-1]*[1,1,1]+[0,.12,.10]]),'dark',.4)
OPEN=(17,31)
def oversheet(grand,_c={}):
    if grand not in _c:
        lo=lambda t:OPEN[0]+(OPEN[1]-OPEN[0])*t**.85;p,_=G.fall(lo,lambda t:360-lo(t),9.70,[(30,23.35),(60,23.45),(110,23.55),(180,23.58),(250,23.55),(300,23.45),(330,23.35)],15,.98 if grand==2 else .82,.55,187,25 if grand==2 else 21,5,grand,(.05,.05),.30,.6,.26,rise=.8)
        c=Cover(G,grand).add(basesheet(grand));_c[grand]=shift(p,np.maximum(0,c.at(p,3)+.36-G.land(p,grand))*np.linspace(0,1,len(p))[:,None]**.45)
    return _c[grand]
def reversheet(grand,side,_c={}):
    """The front edge folded back over the skirt: a strip that widens to the hem. Its rows run aslant, as the stripes do."""
    key=grand,side
    if key not in _c:
        p=oversheet(grand);e=p[:,0] if side>0 else p[:,-1];c=Cover(G,grand).add(basesheet(grand),p);L=np.r_[0,np.linalg.norm(np.diff(e,axis=0),axis=1).cumsum()];N=24;r=np.linspace(.4,L[-1],N+1);w=.50+2.75*(r/L[-1])**.95;k=np.linspace(0,1,19);rows=[]
        E=np.stack([np.interp(r,L,e[:,i]) for i in range(3)],-1);t=np.interp(r,L,np.linspace(0,1,len(L)));a=side*(OPEN[0]+(OPEN[1]-OPEN[0])*t**.85)/360;R=np.linalg.norm(G.surface(a+.01,E[:,1],.1,grand)-G.surface(a-.01,E[:,1],.1,grand),axis=1)/.02
        for z in k:
            b=a+side*w*z/R;y=np.minimum(E[:,1]-.42*w*z,23.5);q=G.surface(b,y,.1,grand);rows.append(c.rest(q,.10+.22*sin(pi*min(1,z*1.25))**.7,2))
        rows[0]=E;_c[key]=np.array(rows).transpose(1,0,2)
    return _c[key]
def overskirt(grand=0):
    """The great ruby skirt. It stands open in front, and its edges are turned back to a lining pieced lengthwise in copper and dark stripes."""
    p=oversheet(grand);yield from G.lined(p,'velvet','dark',base=.50,up=((.08,.35),(.20,.7)),grand=grand);yield edgecord(G,p,'metal',.050,None,-1,.05)
    for s in(-1,1):
        q=reversheet(grand,s);n=outwards(q)
        # Six lengths of cloth sewn side by side. Each runs from waist to hem, widens with the fold and swells a little between its seams.
        for i in range(6):z=np.linspace(0,1,4);t=q[:,3*i:3*i+4]+n[:,3*i:3*i+4]*(.10*sin(pi*z))[None,:,None]*np.linspace(.3,1,len(q))[:,None,None];yield lit(t,'dark' if i%2 else 'copper',.50+.24*sin(pi*(.15+.7*z))[None]-.08*np.linspace(0,1,len(q))[:,None],n=n[:,3*i:3*i+4])
        yield cord_(q[:,-1]+n[:,-1]*.02,'metal',.065,6);yield cord_(q[:,0]+n[:,0]*.03,'metal',.050,5);yield cord_(q[-1]+n[-1]*.02,'metal',.045,5)
def drapesheets(grand,_c={}):
    if grand not in _c:
        c=Cover(G,grand).add(basesheet(grand),oversheet(grand),reversheet(grand,1),reversheet(grand,-1));out=[]
        for lo,hi,L,hips,l,d,cols,rows,s in((10,140,[(10,11.0),(34,13.6),(66,16.4),(100,16.0),(140,11.9)],((14,10.2,4.5),(136,10.3,5)),.72,.80,85,19,4),(-128,-8,[(-128,11.9),(-94,14.9),(-62,15.2),(-32,12.9),(-8,10.9)],((-12,10.1,4.5),(-124,10.3,5)),.66,.76,79,19,9)):
            p,_=G.swag(lo,hi,9.62,L,hips,l,d,cols,rows,s,grand,.70,(.05,.05),.08,tuck=.7,rest=.85);p=shift(p,np.maximum(0,c.at(p,3)+c.clear(p,.16)-G.land(p,grand))*np.linspace(0,1,rows)[:,None]**.6);p=soften(p,1);out.append(p)
        _c[grand]=out
    return _c[grand]
def drapes(grand=0):
    """Ruby satin caught up over both hips, deeper on her left, with a broad gold border."""
    for i,p in enumerate(drapesheets(grand)):
        yield from G.lined(p,'ruby','dark',base=.56,grand=grand,gap=.22,up=((.10,.30),));c=Cover(G,grand).add(p);n=normals(p,False);n=n*np.sign((n*p*[1,0,1]).sum(-1,keepdims=True));L=np.r_[np.zeros((1,p.shape[1])),np.linalg.norm(np.diff(p,axis=0),axis=2).cumsum(0)];D=L[-1]
        q=np.array([[[np.interp(D[j]-min(.95,.30*D[j])*(1-f),L[:,j],(p+n*.05)[:,j,k]) for k in range(3)] for j in range(p.shape[1])] for f in np.linspace(0,1,5)]);yield lit(q,'gold',np.array([.45,.70,.80,.70,.45])[:,None]);yield cord_(q[0]+n[-1]*.02,'metal',.040,4);yield cord_(q[-1]+n[-1]*.02,'metal',.055,5)
        for j in range(4,p.shape[1]-3,6):yield cord_(q[:,j]+n[-1,j]*.03,'metal',.026,3)
def clasps(grand=0):
    """A cast clasp at each hip in front, where the drapes meet the point of the bodice."""
    c=Cover(G,grand).add(basesheet(grand),oversheet(grand),*drapesheets(grand))
    for s in(-1,1):
        q,e,d,o=c.on(s*13,10.55,.16);yield from jewel(q,o,.36,'metal','stone',(1,1.2))
        for i in range(7):b=TAU*i/7+.2;yield leaf(q-o*.03+(e*cos(b)+d*sin(b))*.26,e*cos(b)+d*sin(b),o,.62,'metal',.36)

# ---------------------------------------------------------------- hair and headdress
DARK=dict(flax='wineh',honey='berry',wine='wineh')
def crown():
    """Sleek auburn hair, parted in the middle and drawn back into a high coil under the headdress."""
    yield from recolor(coiffure.low(),DARK);yield from recolor(lean(coiffure.top(('flax','honey'),-6.0,.14)),DARK)
    for s in(-1,1):
        for y0,w,m,l in((-6.6,.95,'berry',.28),(-5.2,.98,'wineh',.32),(-3.8,.90,'berry',.28)):yield drawn([s*4.30,y0,-1.7],[s*.55,-4.4,4.5],np.array([.25,.80,1.02,1.08,.98,.62])*w,m,l,(s*.8,.5,1.1),24)
def coil():
    yield from lowknot((0,-4.15,4.70),.80,1.25,DARK);a=np.linspace(0,TAU,15);yield from braid(np.stack([1.78*sin(a),-4.15-1.45*cos(a),4.75+.20*cos(a)],1),.70,('berry','wineh','berry'),9,out=(0,.1,1),n=64,sides=6,ends=(.9,.9))
def sidelocks():
    """One straight smooth lock beside each cheek, cut to a point above the collar."""
    for s in(-1,1):
        for x,z,y1,w,m in((4.05,-3.05,-.35,.46,'wineh'),(4.38,-2.35,-.75,.44,'berry')):
            y=np.linspace(-6.4,y1,8);q=np.stack([s*(x+.10*np.linspace(0,1,8)),y,0*y+z],1);yield m,lock(q,np.array([.45,.9,1.,1.,1.,.94,.70,.04])*w,26,(1,0,.35*s),.40,.06*s,8)
ARC=np.array([[-4.55,-4.7,1.0],[-4.98,-6.3,.45],[-4.72,-8.0,-.45],[-3.55,-9.25,-1.35],[-1.85,-9.55,-2.15],[0,-9.02,-2.75],[1.85,-9.55,-2.15],[3.55,-9.25,-1.35],[4.72,-8.0,-.45],[4.98,-6.3,.45],[4.55,-4.7,1.0]])
def rolled(t,b,off=0):
    """A place on the padded roll. t: along it, b: round it, 0 is outwards."""
    c=path(ARC,161);u=np.linspace(0,1,161);tan=unit(np.gradient(c,axis=0));o=unit(c-[0,-4.6,.5]);o=unit(o-tan*(o*tan).sum(-1,keepdims=True));e=np.cross(tan,o);t,b,off=np.broadcast_arrays(np.asarray(t,float),np.asarray(b,float),np.asarray(off,float));I=lambda q:np.stack([np.interp(t,u,q[:,i]) for i in range(3)],-1)
    r=np.interp(t,[0,.035,.16,.29,.42,.5,.58,.71,.84,.965,1],[.10,.52,1.08,1.50,.95,.60,.95,1.50,1.08,.52,.10]);r=r*(1-.045*abs(sin(4*b))**8)+off;return I(c)+I(o)*(r*cos(b))[...,None]*1.02+I(e)*(r*sin(b))[...,None]*.94
def headdress():
    """An original court headdress: one padded roll that swells over the temples and dips at the brow, with a pleated cap and a gold net behind."""
    t=np.linspace(0,1,73)[:,None];b=np.linspace(0,TAU,29)[None];p=rolled(t,b);c=rolled(t[:,0],0*t[:,0],-5)*0+np.stack([np.interp(t[:,0],np.linspace(0,1,161),path(ARC,161)[:,i]) for i in range(3)],-1);n=normals(p,True);n=n*np.sign((n*(p-c[:,None])).sum());yield 'velvet',piece(p,n,b/TAU*.98+.01,np.clip(.42-.26*n[...,1]+.10*cos(4*b),.05,.97))
    for u,w in((.155,.0),(.215,.17),(.355,.17),(.415,.0),(.585,.0),(.645,.17),(.785,.17),(.845,.0)):
        a=np.linspace(0,TAU,29)
        if w:k=np.linspace(-1,1,5)[:,None];q=rolled(u+.0115*k*w/.17,a[None],.055+.03*(1-k*k));m=normals(q,True);m=m*np.sign((m*n[int(u*72)][None]).sum());yield 'gold',piece(q,m,a[None]/TAU*.98+.01,np.clip(.55-.28*m[...,1]+.12*(1-k*k),.05,.97));e=(q[0],q[-1])
        else:e=(rolled(u,a,.02),)
        for q in e:yield 'metal',uv(tube(q,.055,5,closed=True),None,(.5,.98))
    # Gold rope along the brow, and a cast leaf with a garnet in the dip.
    h=np.linspace(.10,.90,61);q=rolled(h,0*h+2.35);r=rolled(h,0*h-2.35);q=q if q[:,2].mean()<r[:,2].mean() else r;yield 'metal',uv(tube(q,.075,6),None,(.45,.98));yield beads(q+[0,.05,-.09],49,.065,'pearl')
    g=rolled(.5,0.,.0);g=np.array([0,-8.80,-3.42]);o=unit(np.array([0,-.30,-1.]));yield from jewel(g,o,.30,'metal','stone',(1,1.35))
    for a in(-2.6,-2.1,-1.57,-1.05,-.55):d=np.array([cos(a),sin(a),0]);yield leaf(g+d*.22,d,o,.95-.12*abs(a+1.57),'metal',.34)
    yield drop(g+[0,.62,-.05],.15,'stone')
    # The cap: velvet laid in pleats from the roll to the back of the head.
    x=np.linspace(-1,1,57)[None];k=np.linspace(0,1,17)[:,None];f=pleat(TAU*5.5*x+.5);z=-2.2+6.9*np.minimum(1,k/.70);y=-9.4+3.6*np.clip((k-.52)/.48,0,1)**1.2;q=onhead(np.stack([4.35*x*(1-.12*k)+0*z,y+0*x,z+0*x],-1),((.46+.09*f*np.minimum(1,3*k)+.10*sin(pi*k))*(1-.45*abs(x)**7))[...,None]);m=normals(q,False);m=m*np.sign((m*(q-[0,-4.6,.3])).sum());yield 'wine',piece(q,m,np.linspace(.01,.99,57)[None],np.clip(.52+.24*f,0,1)+0*k);yield 'metal',uv(tube(q[-1],.075,6),None,(.45,.98))
    for j in(0,-1):yield 'metal',uv(tube(q[2:,j],.060,5),None,(.45,.98))
    for i in range(-3,4):
        for s in(-1,1):
            w=np.linspace(.12,.98,21);xx=np.clip(.30*i+s*.55*(w-.5),-.97,.97);v=np.stack([np.interp(w,k[:,0],[np.interp(xx[j],x[0],q[a,:,d]) for a in range(17)]) for j in range(0) for d in range(3)]) if False else np.array([[np.interp(w[j],k[:,0],np.array([np.interp(xx[j],x[0],q[a,:,d]) for a in range(17)])) for d in range(3)] for j in range(21)]);yield 'metal',uv(tube(v+unit(v-[0,-4.6,.3])*.07,.030,4),None,(.5,.95))
def earrings():
    """Gold leaves with a garnet drop."""
    for s in(-1,1):c=np.array([s*4.40,-1.7,-1.95]);yield 'metal',orb(c,[.10,.15,.15],8,5);yield leaf(c+[s*.05,.10,0],[0,1.,0],[s,0,-.4],.62,'metal',.34);yield drop(c+[s*.06,.95,0],.17,'stone')
parts=dict(skin=bare_skin,bodice=bodice,insert=insert,closing=closing,collar=collar,necklace=necklace,shoulder=shoulder,petals=petals,sleeve=sleeve,under=under,skirt=skirt,overskirt=overskirt,drapes=drapes,clasps=clasps,crown=crown,coil=coil,sidelocks=sidelocks,headdress=headdress,earrings=earrings)
parts=shared(parts,dict(ruby=('cloths',0),dark=('cloths',1),copper=('cloths',2),gold=('cloths',3),metal=('trims',0),stone=('trims',1),pearl=('trims',2),ivory=('silks',0),pleats=('silks',1),wine=('silks',2)))
