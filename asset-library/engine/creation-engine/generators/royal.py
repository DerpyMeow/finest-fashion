"""Royal finish of the Scarlet Regent: gold lace, metal embroidery, roses, pearls and a bow behind, sewn to the cloth of regent.py.

Every trimming asks the finished sheet it lies on for its points, so it follows each fold and moves with it.
Version 2 is the imperial form: maroon velvet with deep shadows, dark cloth let into the hollows of the skirt, a train of nearly twice the
length (grand 2), three broad pointed shoulder layers, and a headdress that stands a little wider."""
from .tailor import *
from . import regent as R
from .regent import G,OPEN,onbod,halfwide,neckline,basesheet,oversheet,reversheet,drapesheets,panel,fan,rolled
from .modern import armat,lit,cord_,piece,outwards

# ---------------------------------------------------------------- sewing on finished cloth
def facing_(p,closed=False):return outwards(p,closed)
def lengths(p):return np.r_[np.zeros((1,p.shape[1])),np.linalg.norm(np.diff(p,axis=0),axis=2).cumsum(0)]
def onto(p,up,off,n=None):
    """Lines on a sheet, measured along the cloth from its lower edge. up: distances, or one row of distances for each line. Below the edge the line runs on straight."""
    n=facing_(p) if n is None else n;L=lengths(p);D=L[-1];rows=[]
    for d,o in zip(up,np.broadcast_to(np.asarray(off,float),len(up))):
        at=D-np.broadcast_to(np.asarray(d,float),D.shape);q=np.stack([[np.interp(at[j],L[:,j],p[:,j,k]+n[:,j,k]*o) for k in range(3)] for j in range(p.shape[1])]);past=np.maximum(0,at-D);q=q+unit(p[-1]-p[-2])*past[:,None];q[:,1]=np.minimum(q[:,1],23.74);rows.append(q)
    return np.array(rows)
def share(p,y,top=9.7,low=23.5):
    """Distance from the lower edge to a height the gown has at that place, also where the train lies flat."""
    k=np.clip((np.asarray(y,float)-top)/(low-top),0,1)*(len(p)-1);L=lengths(p);i=np.minimum(k.astype(int),len(p)-2);j=np.arange(p.shape[1]);return L[-1]-(L[i,j]+(L[i+1,j]-L[i,j])*(k-i))
def degrees_(p,row=-1):
    a=np.degrees(np.unwrap(np.arctan2(p[row,:,0],-p[row,:,2])));return a-360*np.round(a[len(a)//2]/360)
def trim(p,mat,width,v=(0,1),n=None,closed=False):
    """A repeating border over rows of points. Whole repeats only, and always lit from outside."""
    p=np.asarray(p,float);n=outwards(p,closed) if n is None else np.broadcast_to(n,p.shape);a=np.r_[0,np.linalg.norm(np.diff(p,axis=1),axis=2).mean(0).cumsum()];w=a[-1]/max(1,round(a[-1]/width));cut=sorted({int(np.argmin(abs(a-w*i))) for i in range(int(round(a[-1]/w))+1)});V=np.linspace(*v,len(p))[:,None]
    for i,j in zip(cut,cut[1:]):yield mat,piece(p[:,i:j+1],n[:,i:j+1],((a[i:j+1]-a[i])/(a[j]-a[i]))[None],V)
def woven(p,mat,scale,off,rows=None,at=None):
    """Court pattern woven into a sheet. at: the row whose width sets the pattern. It then narrows towards the waist like the cloth, and folds never shear it."""
    n=facing_(p);j=p.shape[1]//2;wide=np.linalg.norm(np.diff(p,axis=1),axis=2).cumsum(1);x=np.c_[np.zeros(len(p)),wide];x=x-x[:,j:j+1];x=np.broadcast_to(x[at],x.shape) if at is not None else x
    d=lengths(p).mean(1);rows=list(range(len(p))) if rows is None else rows;tri=lambda q:abs((q%2)-1)*.985+.0075;yield mat,piece((p+n*off)[rows],n[rows],tri(x/scale)[rows],tri(d/scale)[rows][:,None])
def gem(c,o,r,stone='stone',tall=1.2):
    """A small set stone. Cheaper than jewel, for places where many are sewn on."""
    e,d,o=frame(o);c=np.asarray(c,float)
    for mat,k,z,h,s in(('metal',1.32,0,.50,8),(stone,.96,.32,.62,7)):
        m=orb([0,0,0],[k*r,k*r*tall,h*r],s,3,mat!='metal');v=m.vertices;M=np.stack([e,d,-o]);v[:,:3]=v[:,:3]@M+c+o*r*z;v[:,5:]=v[:,5:]@M;yield mat,m
def pearl(c,r=.09,mat='pearl'):return mat,orb(np.asarray(c,float),[r,r,r],6,4)
def pearls(q,step=.26,r=.085):q=np.asarray(q,float);return beads(q,max(5,2*int(np.linalg.norm(np.diff(path(q,60),axis=0),axis=1).sum()/step)+1),r,'pearl',4)
def spray(c,e,d,o,z,angles,mat='goldleaf',wide=.32):
    for i,a in enumerate(angles):yield leaf(c-o*.02+(e*cos(a)+d*sin(a))*z*.30,e*cos(a)+d*sin(a),o,z*(1 if i%2 else .82),mat,wide)
FULL=((6,1.,.90,.60,.30),(5,.78,.64,.62,.14),(4,.56,.36,.66,.0),(3,.36,.12,.70,-.05))
OPENED=((6,1.,.90,.56,.26),(5,.74,.60,.58,.08),(3,.46,.24,.66,-.04))
def posy(cover,deg,y,s,size=1.,seed=0,off=.16,down=1):
    """A bunch at a gathering point: one full rose, two half open, buds, gold leaves and a few pearls. s mirrors it."""
    c,e,d,o=cover.on(deg,y,off,3);e=e*s;at=lambda x,h,z:c+(e*x+d*h)*size+o*z
    for a,z in((-2.75,1.35),(-1.9,1.1),(-.35,1.35),(.35,1.55),(1.25,1.25),(2.35,1.5),(3.05,1.2)):yield leaf(at(.35*cos(a),.35*sin(a),.03),e*cos(a)+d*sin(a),unit(o+.1*d),z*size,'goldleaf',.31)
    for i,(x,h,z,l,mat,ring) in enumerate(((0,0,.92,.16,'rosered',FULL),(.98,.42,.66,.06,'burgundy',OPENED),(-.82,.46,.58,.06,'rosered',OPENED),(.36,1.02,.44,.03,'ivorybud',BUD),(-.62,-.50,.40,.03,'burgundy',BUD),(.74,-.46,.36,.03,'ivorybud',BUD),(1.52,.92,.36,.0,'burgundy',BUD))):
        yield from flower(at(x,h,l*size),unit(o+.30*(e*x+d*h)/max(.4,np.hypot(x,h))*(i>0)+[0,-.10,0]),z*size,ring,mat,'metal' if mat!='ivorybud' else 'pearl',seed+i*1.7,seed+i,2 if z>.5 else 1,3 if z>.5 else 3,3)
    for x,h in((-1.12,.10),(-.16,.98),(1.24,-.08)):yield pearl(at(x*.98,h,.10),.10*size**.5)
def vine(cover,L,n,seed=0,s=1,sizes=(.80,.55),off=.15):
    """Roses along a line over the skirt, each different, with a gold stem behind them."""
    rng=np.random.default_rng(seed);q=trail(cover,L,n);dense=trail(cover,L,n*3);stem=np.array([cover.on(a,min(y,23.2),.09,3)[0] for a,y in dense]);yield cord_(stem,'metal',.045,3)
    plan=(('rosered',1.,OPENED),('burgundy',.66,BUD),('ivorybud',.56,BUD),('burgundy',.86,OPENED),('rosered',.62,BUD),('ivorybud',.50,BUD))
    for i,(a,y) in enumerate(q):
        mat,z,ring=plan[i%6];z=z*(sizes[0]+(sizes[1]-sizes[0])*i/max(1,n-1))*rng.uniform(.90,1.10);c,e,d,o=cover.on(a,min(y,23.1),off,3);x=(.42 if i%2 else -.30)*s;c=c+e*x;c[1]=min(c[1],23.2)
        yield from flower(c+o*.06,unit(o+.22*e*x+[0,-.10,0]),z,ring,mat,'pearl' if mat=='ivorybud' else 'metal',rng.uniform(0,TAU),seed+i,1,3,3)
        for k in range(2):b=pi*k+rng.uniform(-.5,.5)+.5*s;yield leaf(c-o*.04+(e*cos(b)+d*sin(b))*z*.5,e*cos(b)+d*sin(b),o,(.75+.45*z)*rng.uniform(.85,1.1),'goldleaf',.30)

def deeper(parts,mats=('velvet',),gain=1.5,mid=.60,drop=.07):
    """More light and shade in the folds of velvet. Its picture runs from shadow to light, so only the place on it changes."""
    for name,m in parts:
        if name in mats:v=m.vertices;v[:,4]=np.clip(mid+(v[:,4]-mid)*gain-drop,.03,.97)
        yield name,m
def godets(p,grand,lo,hi,top,cols=2,off=.030):
    """Dark satin let into the deepest hollows between the folds. Each length begins in a point and widens to the hem, like the cloth round it."""
    n=facing_(p);h=G.land(p,grand);r=int(len(p)*.72);a=degrees_(p,r)%360;L=h[r-3:r+3].mean(0);L=np.convolve(np.pad(L,2,mode='edge'),[.1,.2,.4,.2,.1],'valid')
    for j in range(cols+3,p.shape[1]-cols-3):
        if L[j]>L[j-4:j+5].min()+1e-9 or not lo<=a[j]<=hi or max(L[j-4:j+5])-L[j]<.22:continue
        i=np.arange(int(top*len(p)),len(p)-1);k=np.linspace(0,1,len(i))[:,None];x=j+np.linspace(-1,1,5)[None]*(cols+.4)*(.10+.90*k**.7);j0=np.floor(x).astype(int);f=(x-j0)[...,None];I=i[:,None];q=(p+n*off)[I,j0]*(1-f)+(p+n*off)[I,j0+1]*f;m=n[I,j0]*(1-f)+n[I,j0+1]*f
        yield 'dark',piece(q,m,np.linspace(.05,.95,5)[None],np.clip(.62-.30*k+.16*abs(np.linspace(-1,1,5)[None]),.05,.95))

# ---------------------------------------------------------------- bodice
def seam(turn,half,y,off,mat,width,v=(0,1),cols=None):
    """A border that runs down the body. turn and half may change with the height."""
    y=np.asarray(y,float);k=np.linspace(-1,1,3)[:,None];p=onbod(np.broadcast_to(turn,y.shape)[None]+np.broadcast_to(half,y.shape)[None]*k,np.broadcast_to(y,(3,len(y))),off);return trim(p,mat,width,v,outwards(p))
def bodice():
    """Gold scrolls frame the ivory front and run down the dark side panels and both sides of the back."""
    yield from deeper(R.bodice(),gain=1.06,mid=.55,drop=.02)
    for s in(-1,1):
        y=np.linspace(3.0,9.75,19);w=np.interp(y,[3,6,9.75],[.021,.020,.014]);yield from seam(s*(halfwide(y)+.013+w),s*w,y,.225,'scroll',3.4)
        y=np.linspace(3.1,9.2,15);k=(y-3.1)/6.4;yield from seam(s*(.205+0*k),s*.030*(1-.25*k),y,.215,'scroll',3.4)
        y=np.linspace(2.35,9.4,19);k=(y-2.35)/7.3;yield from seam(s*(.5-.054*(1-.42*k)),s*.026*(1-.40*k),y,.205,'scroll',3.4);yield cord_(onbod(s*(.5-.022*(1-.35*k)),y,.185),'metal',.030,3);yield cord_(onbod(s*(.5-.088*(1-.42*k)),y,.185),'metal',.024,3)
        # A band of embroidery closes the upper edge, from the side panels round to the lacing.
    t=np.linspace(.155,.845,57);y=neckline(t);p=np.stack([onbod(t,y+h,o) for h,o in((.05,.19),(.36,.20),(.67,.185))]);yield from trim(p,'orphrey',3.1,(0,1))
def closing():
    """Gold lacing crosses between the buttons. A cast lily with a garnet stands at its head."""
    yield from R.closing();h=np.linspace(2.65,8.9,13)
    for s in(-1,1):
        yield cord_(onbod(.5+s*.0185*(-1.)**np.arange(13)*(1-.25*(h-2.65)/6.3),h,.215),'metal',.030,3)
    c=onbod(.5,2.42,.26);o=np.array([0,-.05,1.]);yield from gem(c,o,.20);e,d,o=frame(o)
    for a in(-1.57,-.55,-2.59,.55,2.59):yield leaf(c-o*.02+(e*cos(a)+d*sin(a))*.16,e*cos(a)+d*sin(a),o,.52,'metal',.34)
def insert():
    """Pearl buttons between the clasps, and a small gold sprig beside each of them."""
    yield from R.insert()
    for h in(2.75,4.10,5.58,7.02,8.36):
        c=onbod(0.,h,.25);yield pearl(c,.115);w=float(halfwide(h))
        if h<7:
            for s in(-1,1):
                b=onbod(s*w*.42,h,.215);o=unit(b*[1,0,1]);e=unit(onbod(s*w*.6,h,.215)-b)
                for a in(-.7,.0,.7):yield leaf(b,e*cos(a)+np.array([0,1.,0])*sin(a),o,.34,'metal',.30)

# ---------------------------------------------------------------- collar and necklace
def collarsheet():
    N=15;c=N*8+1;t=np.linspace(.165,.835,c)[None];s=np.linspace(0,N,c)[None];k=np.linspace(0,1,11)[:,None];f=1-abs((s%1)*2-1);e=1-.055*(1-sin(pi*(s%1))**.6);p=fan(t,k*e,.26*k*f);n=normals(p,False);return p,n*np.sign((n*-(p*[1,0,1])).sum()),N
def collar():
    """Gold lace stands on the pressed rim. Lilies are worked into every second pleat, inside and outside."""
    yield from R.collar();p,n,N=collarsheet();up=unit(p[-1]-p[-3]);q=np.stack([p[-1]-up*.10,p[-1]+up*.20,p[-1]+up*.50])
    for f in(1,-1):yield from trim(q+n[-1]*.03*f,'guipure',2.3,(.22,1),np.broadcast_to(n[-1]*f+[0,-.25,0],q.shape))
    for i in range(N):
        a=slice(i*8+1,i*8+8);yield pearl(p[-1,i*8+4]+up[i*8+4]*.03,.105)
        if i%2==0 or i in(0,N-1):
            for f in(1,-1):b=p[4:11,a]+n[4:11,a]*(.045 if f>0 else -.095);yield 'crest',piece(b,n[4:11,a]*f,np.linspace(.255,.495,7)[None],np.linspace(.34,.99,7)[:,None])
def necklace():
    """A string of small pearls above the leaves, single pearls between the leaves and one garnet drop in the middle."""
    yield from R.necklace()
    def at(b,y,o):t=np.interp(b,[-pi,0,pi],[-.5,0,.5]);return R.raised(torso(np.array([t]),np.array([y]),o),np.array([y]))[0]
    line=np.array([at(b,.74+.46*cos(b/1.5)**2,.20) for b in np.linspace(-2.6,2.6,45)]);yield beads(line,143,.105,'pearl',4)
    for i,b in enumerate(np.linspace(-2.15,2.15,17)):
        y=1.02+.52*cos(b/1.5)**2;c=at(b,y,.24);o=unit(c*[1,0,1])
        if i%2:yield pearl(c+o*.07,.085)
    c=at(0,2.72,.34);yield from gem(c,[0,-.1,-1],.17,'stone',1.35)

# ---------------------------------------------------------------- arms
PEAKS=np.array([-.98,0.,.98])
#      tip outwards, front and back, root radius, root height, rise of the tip, fall in front and behind
TIERS=((4.00,2.95,1.10,-.10,.12,1.75),(4.62,3.20,1.60,.85,.72,1.70),(4.90,3.30,2.00,2.00,1.55,1.65))
def tiersheet(side,j,cols=33,rows=9):
    """One layer of the shoulder: a stiff sheet that leaves the crown of the sleeve, stands out over the arm and falls towards front and back. Its edge runs in shallow curves between three points."""
    X,Z,r0,y0,rise,fall=TIERS[j];u=np.linspace(-1,1,cols)[None];k=np.linspace(0,1,rows)[:,None];a=u*1.52;t=np.abs(u[...,None]-PEAKS*.66).min(-1)/.33;S=np.clip(1-t,0,1)**1.5
    R=np.hypot(X*cos(a),Z*sin(a))*(.83+.17*S);r=r0+(R-r0)*k;y=y0+rise*k**1.8*cos(a)**2+fall*k**1.25*abs(sin(a))**1.7-(.34+.10*j)*sin(pi*k**1.15)*(1-.45*abs(sin(a)))-.30*k**6*cos(a)**4
    p=np.stack(np.broadcast_arrays(side*(5.95+r*cos(a)),y,-r*sin(a)*1.0),-1);n=normals(p,False);n=n*np.sign((n*(p-[side*6.6,3.8,0])).sum());return p,n,S
def petals(side=1):
    """Three broad pointed layers of velvet, one above the other, lined in near-black. Each has a gold cord on its edge, lace inside it, ribs to its points and a worked lily."""
    for j in range(3):
        p,n,S=tiersheet(side,j);k=np.linspace(0,1,len(p))[:,None];u=np.linspace(-1,1,p.shape[1])[None];yield lit(p,'velvet',.20+.52*k**.8*(.72+.28*S)+.06*cos(pi*u),n=n);q=p-n*(.085*np.minimum(1,.35+k))[...,None];yield lit(q,'dark',.62-.42*k,n=-n)
        rim=np.concatenate([p[2:,0],p[-1,1:-1],p[2:,-1][::-1]]);rn=np.concatenate([n[2:,0],n[-1,1:-1],n[2:,-1][::-1]]);yield cord_(rim-rn*.04,'metal',.080,5)
        e=onto(p,(.46,.25,.05),.050,n);yield from trim(e,'guipure',1.55,(.10,.98),np.broadcast_to(n[-1],e.shape))
        for i in (5,16,27):
            
            if i!=16:yield cord_(p[2:,i]+n[2:,i]*.03,'metal',.036,4)
            tip=p[-1,i];o=unit(n[-1,i]+.25*unit(p[-1,i]-p[-3,i]));yield from gem(tip+n[-1,i]*.05-unit(p[-1,i]-p[-3,i])*.12,o,.115 if i==16 else .085)
        for c in (16,):w=4;b=p[2:8,c-w:c+w+1]+n[2:8,c-w:c+w+1]*.055;yield 'crest',piece(b,n[2:8,c-w:c+w+1],np.linspace(.255,.495,2*w+1)[None],np.linspace(.34,.99,6)[:,None])
    a,b=tiersheet(side,2)[0][-1,5],tiersheet(side,2)[0][-1,27];t=np.linspace(0,1,13)[:,None];q=a*(1-t)+b*t;q=np.stack([5.95*side+side*np.interp(t[:,0],[0,.5,1],[1.6,3.3,1.6]),q[:,1]+.95*sin(pi*t[:,0])**.8,q[:,2]],1);yield pearls(q,.24,.075)
def sleeve(side=1):
    """Bands of embroidery on the upper arm, above the cuff and round its opening."""
    yield from deeper(R.sleeve(side),gain=1.3,mid=.58,drop=.04);a=np.linspace(0,TAU,29)-pi/2;ax=(5.95*side,0)
    for y0,y1,o in((5.28,5.98,.215),(7.02,7.56,.225)):
        p=armat(side,a[None],np.array([y0,(y0+y1)/2,y1])[:,None],np.array([o,o+.02,o])[:,None]);yield from trim(p,'orphrey',3.6 if y1<7 else 2.8,(0,1),outwards(p,True,ax))
    b=np.linspace(0,TAU,41)[None]-pi/2;k=np.linspace(0,1,10)[:,None];ph=TAU*7*b/TAU;f=pleat(ph+.6);g=.5+.5*cos(b-pi/2);y=7.6+(1.55+1.75*g**1.6)*k;o=.17+(.62+.50*g)*k**1.7+.12*k*f;p=armat(side,b,y,o);n=outwards(p,True,ax)
    q=onto(p,(.62,.33,.04),.055,n);yield from trim(q,'scroll',2.6,(.04,.96),np.broadcast_to(n[-2],q.shape))
    for i in range(2,40,6):yield pearl(p[-1,i]+n[-1,i]*.05,.070)

# ---------------------------------------------------------------- skirts
def border(p,grand,cols=(0,None),lace=1.25,band=.95,crest=2.1,off=.075,rich=0,width=(4.2,3.9,6.4)):
    """The whole hem: openwork at the edge, an embroidered band with a cord above it, and lilies growing into the plain cloth. rich: how much taller the lilies are behind."""
    q=p[:,slice(*cols)];n=facing_(p)[:,slice(*cols)];wide=lambda k,v:np.broadcast_to(v[:,None] if np.ndim(v)==1 else v,(k,)+n.shape[1:])
    low=onto(q,(lace,lace*.55,lace*.12,-.16),(off,off+.03,off+.05,off+.06),n);yield from trim(low,'guipure',width[0],(0,1),wide(4,n[-1]))
    if band:
        top=onto(q,(lace+band,lace+band/2,lace-.05),(off-.01,off+.015,off+.01),n);yield from trim(top,'orphrey',width[1],(0,1),wide(3,n[-2]));yield cord_(top[0],'metal',.050,3)
    if crest:
        z=crest*(1+rich*np.clip(-cos(np.radians(degrees_(q))),0,1)**1.5);up=onto(q,(lace+band-.02,lace+band+z*.34,lace+band+z*.67,lace+band+z),off-.015,n);yield from trim(up,'crest',width[2],(0,1),wide(4,n[-3]))
def skirt(grand=0):
    """The wine skirt and the ruby panel get their own lace hem. The gold bands keep their chevrons and carry stones, a rosette below and an embroidered foot."""
    yield from R.skirt(grand);p=basesheet(grand);a=degrees_(p)
    for s in(-1,1):j=np.where((s*a>15.5)&(s*a<46))[0];yield from border(p,grand,(j[0],j[-1]+1),1.0,.75,0,.07)
    c=Cover(G,grand).add(p);q=panel(c,grand,lambda k:-(3.5+2.6*k),lambda k:3.5+2.6*k,cols=13);f=pleat(np.linspace(-1,1,13)*TAU*1.5+.4)[None]*np.linspace(.2,1,23)[:,None];q=q+outwards(q)*(.06+.09*f)[...,None];yield from border(q,grand,(0,None),1.0,.75,0,.06,0,(2.7,2.5,3.))
    n=outwards(q);b=onto(q,(1.75,2.4,3.05,3.7),.06,n)[:,2:11];yield 'crest',piece(b,n[-4:,2:11],np.linspace(.255,.495,9)[None],np.linspace(.30,.99,4)[:,None])
    for s in(-1,1):
        w=panel(c,grand,lambda k:np.minimum(s*(4.2+2.9*k),s*(11.0+3.6*k)),lambda k:np.maximum(s*(4.2+2.9*k),s*(11.0+3.6*k)),cols=9,gap=.16);n=outwards(w);foot=onto(w,(1.05,.55,.05),.085,n);yield from trim(foot,'orphrey',2.1,(0,1),np.broadcast_to(n[-1],foot.shape));yield cord_(foot[0],'metal',.045,3)
        for h in(7,11,15):yield from gem(w[h,4]*.55+w[h+1,4]*.45+n[h,4]*.08,n[h,4],.115+.006*h/3)
        k=19;x=w[k,4]+n[k,4]*.12;e,d,o=frame(n[k,4]);yield from spray(x,e,d,o,.62,(-2.6,-1.57,-.55,.55,1.57,2.6));yield from flower(x+o*.05,o,.40,BUD,'rosered','pearl',s,3,1,3,3)
def festoonline(a,grand):
    """Where the upper lace is caught up, and how far it hangs between. It lies higher behind, where the drapes leave the skirt plain."""
    pins=np.array([20.,52,92,136,180,224,268,308,340]);high=np.array([18.2,18.3,18.5,17.5,17.0,17.5,18.5,18.3,18.2]);a=a%360;i=np.clip(np.searchsorted(pins,a)-1,0,7);t=np.clip((a-pins[i])/(pins[i+1]-pins[i]),0,1);return np.interp(a,pins,high)+1.45*(4*t*(1-t))**.85,pins[1:-1],high[1:-1]
def overskirt(grand=0):
    """The ruby skirt with a woven court pattern, a broad gold hem all round and a second lace hung in swags above it."""
    p=oversheet(grand);yield from deeper(R.overskirt(grand));n=facing_(p);m=(8,-8);h=round((len(p)-1)*.7);yield from godets(p,grand,62,298,.42)
    yield from woven(p,'tonal',5.2,.050,[*range(4,len(p)-(6 if grand else 4))],h+1);yield from border(p,grand,m,rich=.55 if grand else .15)
    q=p[:,slice(*m)];nn=n[:,slice(*m)];a=degrees_(q,h);y,pins,high=festoonline(a,grand);d=share(q,y);w=1.25;b=onto(q,(d,d-w*.5,d-w),(.10,.13,.14),nn);yield from trim(b,'guipure',3.6,(0,1),np.broadcast_to(nn[h],b.shape));yield cord_(b[0],'metal',.050,3)
    for x in pins:
        j=int(np.argmin(abs(a%360-x)));c=b[0,j];o=unit(nn[h-1,j]+0);e,dn,o=frame(o);yield from spray(c+o*.05,e,dn,o,.62,(-2.5,-1.57,-.64,.5,2.64));yield from gem(c+o*.10,o,.19);yield drop(c+dn*.52+o*.12,.13,'pearl')
    for s in(-1,1):q=reversheet(grand,s);yield from border(q[:,2:],grand,(0,None),1.0,.75,0,.10)
def drapecover(grand,_c={}):
    if grand not in _c:_c[grand]=Cover(G,grand).add(basesheet(grand),oversheet(grand),reversheet(grand,1),reversheet(grand,-1))
    return _c[grand]
def drapes(grand=0):
    """The gold edge of the drapes stays and is trimmed on both sides: hanging gold lace below, worked lilies above. Pearls join the clasps to the hips."""
    yield from R.drapes(grand);under=Cover(G,grand);under.h=drapecover(grand).h.copy()
    for i,p in enumerate(drapesheets(grand)):
        n=facing_(p);D=lengths(p)[-1];yield from woven(p,'goldwork',4.2,.045,[*range(3,len(p)-3)]);g=np.minimum(.95,.30*D);h=np.minimum(1.7,.40*D);up=onto(p,(g+.02,g+h*.5,g+h),.075,n);yield from trim(up,'crest',5.2,(0,1),np.broadcast_to(n[-4],up.shape))
        e=unit(p[-1]-p[-3]);k=np.array([0,.33,.66,1.])[:,None,None];o=unit(p[-1]*[1,0,1]);z=np.minimum(1.35,.45*D)[None,:,None];q=p[-1]-e*.14+k*(e*.4+[0,.75,0])*z+o*(.09+.10*k);q[1:]=under.rest(q[1:],.16,1);yield from trim(q,'guipure',3.7,(0,1),np.broadcast_to(n[-2],q.shape))
    c=Cover(G,grand).add(basesheet(grand),oversheet(grand),*drapesheets(grand))
    for s in(-1,1):
        q=np.array([c.on(s*(14.5+19*t),10.8+.2*t+1.35*4*t*(1-t),.17)[0] for t in np.linspace(0,1,13)]);yield pearls(q,.25,.115)
def clasps(grand=0):yield from R.clasps(grand)

# ---------------------------------------------------------------- roses and bow
def ground(grand,_c={}):
    if grand not in _c:_c[grand]=Cover(G,grand).add(basesheet(grand),oversheet(grand),reversheet(grand,1),reversheet(grand,-1),*drapesheets(grand))
    return _c[grand]
def roses(grand=0):
    """A bunch at each gathering point of the drapes. From the front ones a short spray falls beside the stripes, from the rear ones a vine runs down over the back."""
    c=ground(grand)
    for s in(-1,1):
        yield from posy(c,s*33,11.5,s,.98,3+s);yield from posy(c,132 if s>0 else -122,11.7,-s,.92,13+s)
        yield from vine(c,[(s*38,13.0),(s*42,14.9),(s*46,16.6)],5,20+s,s,(.66,.50));yield from vine(c,[(s*50,19.2),(s*53,20.6),(s*58,21.6)],4,24+s,s,(.62,.46))
        b=180-s*46 if s>0 else 180+58;L=[(b,12.6),(180-s*37,14.6),(180-s*31,16.6),(180-s*33,18.8),(180-s*41,20.8),(180-s*52,22.0)];yield from vine(c,L,(11,14,19)[grand],30+s,s,(.86,.62))
def bow(grand=0):
    """Dark satin bound in gold: two broad loops, a brooch with a garnet, and two tails that lie on the folds."""
    c=Cover(G,grand);c.h=ground(grand).h.copy();q,e,d,o=c.on(180,10.95,.30,3);o=unit(unit(o*[1,0,1])+[0,-.16,0]);e=unit(e-o*(e@o));d=np.cross(o,e);d=d*np.sign(d[1])
    k=2.35;ends=((158,176,18.6,3),(184,202,19.8,3));gap=.16
    for i,(a0,a1,y1,count) in enumerate(ends):
        mid=(a0+a1)/2;f=lambda t,a:180+(a-180)*(.22+.78*ease(np.minimum(1,t/.9))**.8);L=[(a0,y1-.9),((a0+a1)/2,y1+.45),(a1,y1-.9)]
        p,_=G.fall(lambda t:f(t,a0),lambda t:f(t,a1),11.0,L,count,.30,.12,17,15,70+i,grand,(.06,.06),.10,.30,.05,rise=.25);p=shift(p,np.maximum(0,c.at(p,4)+c.clear(p,gap)-G.land(p,grand)));yield from G.lined(p,'garnet',None,base=.62,up=((.12,.10),),gap=.05,grand=grand)
        n=facing_(p);edge=np.concatenate([p[1:,0]+n[1:,0]*.03,p[-1,1:-1]+n[-1,1:-1]*.03,p[1:,-1][::-1]+n[1:,-1][::-1]*.03]);yield cord_(edge,'metal',.075,4);j=8;k0=np.linspace(-1,1,7)
        # The lily stands upright on the tail, although the tail ends in a point.
        yy=np.linspace(y1-.75,y1-3.1,5);b=np.stack([[[np.interp(h,p[:,int(round(j+x*4)),1],(p+n*.06)[:,int(round(j+x*4)),q_]) for q_ in range(3)] for x in k0] for h in yy]);nn=np.broadcast_to(n[-5,j],b.shape);yield 'crest',piece(b,nn,np.linspace(.255,.495,7)[None],np.linspace(.28,.99,5)[:,None])
        t=p[2:-5,6:11]+n[2:-5,6:11]*.06;yield from trim(t.transpose(1,0,2),'scroll',3.6,(.0,1),n[2:-5,6:11].transpose(1,0,2));c.add(p)
    # A second, smaller pair of loops lies on the first and gives the bow its height.
    yield from bigbow(q+o*.72,(e,d,o),2.15,.80,'garnet',.46,(-.28,-.28),(.38,.38),9,None,.04,.25,n=15,rows=5,base=.80)
    first=0
    for name,m in bigbow(q+o*.25,(e,d,o),3.45,1.32,'garnet',.72,(-.42,-.42),(.70,.70),4,'gold',.04,.30,flap=((1.75,.62,.62),(1.75,.62,-.62)),n=21,rows=7,base=.60):
        yield name,m;v=m.vertices[:,:3]
        if len(v)==21*7:
            g=v.reshape(21,7,3);first+=1
            if first%2:
                for r in(0,-1):yield cord_(g[1:-1,r],'metal',.085,4)
    x=q+o*1.32;yield from jewel(x,o,.36,'metal','stone',(1,1.25))
    for i in range(8):b=TAU*i/8;yield leaf(x-o*.05+(e*cos(b)+d*sin(b))*.30,e*cos(b)+d*sin(b),o,.58 if i%2 else .74,'metal',.34)
    for i in range(8):b=TAU*(i+.5)/8;yield pearl(x+(e*cos(b)*1.0+d*sin(b)*1.15)*.50+o*.02,.075)
    for z,h in((-.32,.0),(.32,.0),(0,.24)):yield pearls([x+e*z+d*(.55+h*0),x+e*z+d*(1.0+h)],.2,.055);yield drop(x+e*z+d*(1.16+h),.13,'stone')

# ---------------------------------------------------------------- headdress
def headdress():
    """Drawn a little wider at the sides. The crest and all that lies over the brow stay where they were."""
    for name,m in crowned():
        v=m.vertices;x=abs(v[:,0]);k=ease((x-1.1)/3.2);v[:,0]*=1+.095*k;v[:,1]-=.22*k*np.clip((-v[:,1]-5.2)/2.5,0,1);yield name,m
def crowned():
    """The padded roll with gold scrolls worked on its red fields and stones on its bands. A cast crest rises in the dip, and the cap has a border of pearls."""
    yield from deeper(R.headdress(),gain=1.3,mid=.58,drop=.04);a=np.linspace(0,TAU,29)
    c=np.stack([np.interp(np.linspace(0,1,161),np.linspace(0,1,161),path(R.ARC,161)[:,i]) for i in range(3)],-1);mid=lambda t:np.array([np.interp(t,np.linspace(0,1,161),c[:,i]) for i in range(3)])
    front=-1 if rolled(.3,-1.57)[2]<rolled(.3,1.57)[2] else 1
    for t0,t1 in((.050,.146),(.242,.332),(.432,.480),(.520,.568),(.668,.758),(.854,.950)):
        t=np.linspace(t0,t1,9 if t1-t0>.06 else 6)[None];small=t1-t0<.06 
        for b0,w in(((.15,.62),(1.75,.62)) if not small else ((.55,.8),)):
            if t0<.1 or t0>.85:w=.75
            b=front*(b0+np.linspace(-w,w,5)[:,None]);q=rolled(t,b,.10 if small else .075);n=unit(q-np.array([mid(x) for x in t[0]])[None]);yield from trim(q,'scroll',2.6,(.02,.98),n)
    for u in(.215,.355,.645,.785):
        for b0,r in((1.05,.17),(-.35,.12),(2.35,.12)):q=rolled(u,front*b0,.10);yield from gem(q,unit(q-mid(u)),r)
    # The crest: a lily of cast leaves round a large garnet, pearls along its foot, and three drops that end above the hair line.
    g=np.array([0,-9.05,-3.62]);o=unit(np.array([0,-.30,-1.]));e,d,o=frame(o);yield from jewel(g,o,.43,'metal','stone',(1,1.32))
    for x,z,w in((-1.57,1.55,.30),(-2.12,1.25,.30),(-1.02,1.25,.30),(-2.75,1.05,.28),(-.39,1.05,.28),(2.75,.80,.28),(.39,.80,.28)):yield leaf(g-o*.10+e*cos(x)*.46+d*sin(x)*.60,e*cos(x)+d*sin(x),o,z,'metal',w)
    for x in(-2.44,-1.85,-1.29,-.70):yield pearl(g+(e*cos(x)+d*sin(x))*1.02+o*.12,.10)
    yield pearl(g-d*1.98+o*.06,.13)
    for x,h in((-.62,.62),(.62,.62),(-1.16,.42),(1.16,.42)):yield drop(g+e*x+d*h+[0,0,-.55],.10 if abs(x)>1 else .12,'pearl' if abs(x)>1 else 'stone')
    # Behind: an embroidered band along the edge of the cap, and a pearl on every crossing of the net.
    from .atelier import onhead
    x=np.linspace(-1,1,57)[None];k=np.linspace(0,1,17)[:,None];f=pleat(TAU*5.5*x+.5);z=-2.2+6.9*np.minimum(1,k/.70);y=-9.4+3.6*np.clip((k-.52)/.48,0,1)**1.2;q=onhead(np.stack([4.35*x*(1-.12*k)+0*z,y+0*x,z+0*x],-1),((.46+.09*f*np.minimum(1,3*k)+.10*sin(pi*k))*(1-.45*abs(x)**7))[...,None]);n=normals(q,False);n=n*np.sign((n*(q-[0,-4.6,.3])).sum())
    b=q[13:17,1:-1]+n[13:17,1:-1]*.085;yield from trim(b,'orphrey',3.0,(0,1),n[13:17,1:-1]);yield beads(q[-1]+n[-1]*.10+[0,.06,0],57,.075,'pearl',4)
    for i in range(-3,5):
        for w in(.12+.86*.16,.12+.86*.5) if i<4 else():
            xx=np.clip(.30*i-(.0 if w>.4 else .15),-.95,.95);v=np.array([np.interp(w,k[:,0],[np.interp(xx,x[0],q[r,:,c_]) for r in range(17)]) for c_ in range(3)]);yield pearl(v+unit(v-[0,-4.6,.3])*.11,.085)
parts=dict(skin=R.bare_skin,under=R.under,bodice=bodice,insert=insert,closing=closing,collar=collar,necklace=necklace,shoulder=R.shoulder,petals=petals,sleeve=sleeve,skirt=skirt,overskirt=overskirt,drapes=drapes,clasps=clasps,roses=roses,bow=bow,headdress=headdress)
parts=shared(parts,dict(ruby=('cloths',0),dark=('cloths',1),copper=('cloths',2),gold=('cloths',3),metal=('trims',0),stone=('trims',1),pearl=('trims',2),ivory=('silks',0),pleats=('silks',1),wine=('silks',2),garnet=('silks',3),scroll=('threads',0),crest=('threads',1),orphrey=('threads',2),tonal=('threads',3),rosered=('petals',0),burgundy=('petals',1),ivorybud=('petals',2),goldwork=('trims',3),goldleaf=('petals',3)))
