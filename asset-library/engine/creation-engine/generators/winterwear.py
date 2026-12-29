"""Five winter coats, one per person. They share one way of building a coat and differ in cut, closing, collar, hem and hat.

Every part takes first=<outfit id>. Nothing here is a recolour: the shapes come from the tables and branches below."""
from .tailor import *
from . import couturiere as rc
from .empress import skin as bare_skin,raised
from .finish import boxpleat,tucks,flap

# ---------------------------------------------------------------- cut
ROWS=dict(
    woodland =[[9.0,3.25,2.26,2.28],[9.7,3.45,2.42,2.55],[10.4,3.95,2.75,3.15],[11.3,4.75,3.25,3.95],[12.4,5.75,3.85,4.85],[13.8,6.95,4.65,5.85],[15.6,8.35,5.65,7.05],[17.8,9.85,6.85,8.40],[20.2,11.25,8.0,9.70],[22.2,12.15,8.8,10.6],[23.8,12.70,9.3,11.2]],
    burgundy =[[9.0,3.25,2.26,2.32],[9.7,3.45,2.42,2.95],[10.4,3.90,2.70,4.40],[11.3,4.60,3.15,5.90],[12.4,5.50,3.70,6.95],[13.8,6.60,4.45,7.65],[15.6,7.95,5.40,8.35],[17.8,9.45,6.55,9.20],[20.2,10.9,7.70,10.3],[22.2,11.9,8.50,11.1],[23.8,12.50,9.0,11.7]],
    sovereign=[[9.0,3.25,2.26,2.28],[9.7,3.42,2.40,2.55],[10.4,3.80,2.65,3.10],[11.3,4.40,3.05,3.80],[12.4,5.20,3.55,4.60],[13.8,6.20,4.25,5.50],[15.6,7.45,5.15,6.60],[17.8,8.95,6.25,7.90],[20.2,10.4,7.40,9.20],[22.2,11.4,8.20,10.2],[23.8,12.00,8.7,10.9]],
    frost    =[[9.0,3.25,2.26,2.28],[9.7,3.46,2.42,2.60],[10.4,4.10,2.80,3.35],[11.3,5.05,3.35,4.25],[12.4,6.15,4.05,5.20],[13.8,7.40,4.90,6.20],[15.6,8.80,5.95,7.30],[17.8,10.2,7.10,8.55],[20.2,11.5,8.25,9.80],[22.2,12.3,9.00,10.7],[23.8,12.80,9.45,11.3]],
    blossom  =[[9.0,3.25,2.26,2.28],[9.7,3.50,2.45,2.70],[10.4,4.45,3.00,3.75],[11.3,5.75,3.80,5.00],[12.4,7.05,4.65,6.15],[13.8,8.30,5.50,7.15],[15.6,9.45,6.45,8.05],[17.8,10.5,7.40,8.95],[20.2,11.4,8.30,9.90],[22.2,12.0,8.90,10.7],[23.8,12.40,9.3,11.2]])
TAIL=dict(woodland=(.4,4.2),burgundy=(.7,5.4),sovereign=(.9,7.6),frost=(.5,4.8),blossom=(.4,4.0))
GOWNS={k:Gown(v,tail=TAIL[k],wide=(.4,.2,.35)) for k,v in ROWS.items()}
def around_hem(front,side,back):return [(-180,back),(-120,(side+back)/2),(-90,side),(-45,(side+front)/2),(0,front),(45,(side+front)/2),(90,side),(120,(side+back)/2),(180,back)]
CUT=dict(
    woodland =dict(hem=21.0,count=9,depth=.42,lift=.18,seed=3,uneven=.25,low=around_hem(20.6,20.9,21.3)),
    burgundy =dict(hem=21.6,count=10,depth=.50,lift=.16,seed=11,uneven=.30,low=around_hem(20.4,21.4,22.1),open=lambda t:2.0+33*np.clip(t,0,1)**1.35),
    sovereign=dict(hem=22.4,count=11,depth=.46,lift=.14,seed=23,uneven=.25,low=around_hem(22.0,22.4,22.9),open=lambda t:np.maximum(1.0,32*np.clip((t-.10)/.90,0,1)**1.7),shut=lambda t:np.maximum(1.0,9*np.clip((t-.10)/.90,0,1)**1.7)),
    frost    =dict(hem=20.4,count=13,depth=.44,lift=.24,seed=31,uneven=.30,low=around_hem(19.6,20.2,21.1),open=lambda t:1.2+19*np.clip(t,0,1)**1.1),
    blossom  =dict(hem=19.4,count=12,depth=.46,lift=.34,seed=41,uneven=.18,low=around_hem(18.7,19.2,20.0)))
class Cut(Coat):
    """A coat that may open in front. open/shut: degrees from the middle, by the share fallen, on her left and right."""
    def __init__(self,G,grand,open=None,shut=None,hem=20.7,count=9,depth=.4,lift=.2,seed=3,uneven=.3,low=None,over=.26):
        if open is None:super().__init__(G,hem,count,depth,lift,seed,over,grand,157,17,uneven=uneven,low=low);self.open=False;return
        self.G=G;self.grand=grand;self.over=over;self.hem=hem;self.top=.62;self.seam=9.72;self.close=None;self.open=True;self.left=open;self.right=shut or open
        self.p,_=G.fall(lambda t:open(t),lambda t:360-self.right(t),self.seam,sorted([((a+360)%360 if a<0 else a,y) for a,y in low if a>-180]+[(360,dict(low)[0])]),count,depth,lift,157,17,seed,grand,(0,0),.10,uneven,over+.02,rise=1.05);self.cover=Cover(G,grand).add(self.p)
_coats={}
def coat(first,grand=0):
    if (first,grand) not in _coats:_coats[first,grand]=Cut(GOWNS[first],grand,**CUT[first])
    return _coats[first,grand]
def on(turn,y,off):return raised(torso(np.asarray(turn,float),np.asarray(y,float),off),np.asarray(y,float))
def nape(turn,y=0.,off=.2):
    """The line where a collar is set on, close to the neck."""
    b,_=band('fur',y,y+.5,off);q=b[0];t=np.asarray(turn,float)%1;w=(np.arctan2(q[:-1,0],-q[:-1,2])/TAU)%1;o=np.argsort(w);return np.stack([np.interp(t,w[o],q[:-1][o,i],period=1) for i in range(3)],-1)

# ---------------------------------------------------------------- upper part
LINE=dict(woodland=[(40,.95),(31,2.4),(20,5.2),(13,8.6),(12,10.5),(14,13),(18,16.5),(21,20.0)],burgundy=[(26,3.4),(15,5.6),(7,8.0),(2,9.9)],frost=[(4,2.6),(4,6),(2.5,8.4),(1.5,9.9)],blossom=[(7,.95),(9,2.6),(10,5.5),(8,8.8),(8,10.6),(9,13),(10,15.8),(10,18.3)])
def bodice(first='woodland'):
    c=coat(first);yield from yoke('wool',c.over,1.7,.60);yield from c.torso('wool',base=.57)
    piping=dict(woodland=None,burgundy='jet',sovereign='lining',frost='metal',blossom=None)[first]
    if piping:c0=c;yield from c0.seamlines(piping,.040 if first!='frost' else .030,.035,9.6,n=26)
def front(first='woodland'):
    """The closing above the waist. Below it the skirt carries the same line on."""
    c=coat(first)
    if first=='sovereign':
        # Two rows of dark buttons on a panel edged in red.
        y=np.linspace(1.5,9.75,15);w=np.interp(y,[1.5,3,6,9.75],[.100,.098,.066,.036]);k=np.linspace(-1,1,17)[:,None];p=torso(w*k,np.broadcast_to(y,(17,15)),c.over+.09*(1-abs(k)**6));m=grid(p.transpose(1,0,2));m.vertices[:,4]=np.clip(.56+.10*cos(pi*k[:,0]*1.2)+0*y[:,None],0,1).ravel();yield 'velvet',m
        for s in (-1,1):
            yield 'lining',uv(tube(torso(s*w,y,c.over+.05),.055,5),None,(.5,.9))
            for i,h in enumerate(np.linspace(2.5,9.0,6)):
                t=s*np.interp(h,y,w)*.66;q,e,d,o=c.place(t*360,h,.12);yield from button_(q,(e,d,o),.27,'metal')
        for h in np.linspace(2.5,9.0,6):t=np.interp(h,y,w)*.52;k=np.linspace(-1,1,9);yield 'metal',tube(torso(k*t,h+.10*(1-k**2),c.over+.13),.030,4)
        return
    if first=='burgundy':
        y=np.linspace(0,1,17);L=np.array(LINE[first],float);q=path(np.c_[L,0*L[:,:1]],17);t,h=q[:,0]/360,q[:,1];k=np.linspace(0,1,5)[:,None];p=torso(t-.05*(1-k),h+0*k,c.over+.02+.10*ease(k*1.5));m=grid(p.transpose(1,0,2));m.vertices[:,4]=np.clip(.52+.16*np.tile(k[:,0],17),0,1);yield 'wool',m
        yield 'jet',uv(tube(torso(t,h,c.over+.12),.06,5),None,(.45,.9))
        for i,u in enumerate((.10,.36,.62,.88)):
            tt,hh=np.interp(u,y,t),np.interp(u,y,h);b,e,d,o=c.place(tt*360-7,hh,.16);yield from button_(b,(e,d,o),.30,'metal')
            # Corded frogs hold the slanting edge.
            for s in (-1,1):
                a=np.linspace(0,TAU,17);yield 'jet',uv(tube(c.at((tt*360-7)/360+s*(.030+.022*(1-cos(a))/2*1.),hh+.26*sin(a),.17),.05,4),None,(.5,.9))
        return
    yield from closure(c,[q for q in LINE[first] if q[1]<9.75]+[(np.interp(9.8,[h for _,h in LINE[first]],[a for a,_ in LINE[first]]),9.8)],'cord' if first!='frost' else 'metal','button',dict(woodland=6,frost=6,blossom=6)[first],'cord' if first=='woodland' else None,'wool',dict(woodland=.020,frost=0,blossom=.008)[first],dict(woodland=6,frost=0,blossom=6)[first],size=dict(woodland=.27,frost=.25,blossom=.24)[first],n=61)
    if first=='frost':
        # Silver embroidery runs down both sides of the closing.
        y=np.linspace(2.4,9.6,25)
        for s in (-1,1):k=np.linspace(0,1,5)[:,None];p=torso(s*(.018+.052*k)*np.ones_like(y)+.008,y+0*k,c.over+.035);yield from strip(p,'embroidery',6.2,reverse=s<0,v=(.03,.72))
def collar(first='woodland'):
    """Fur at the neck. Each coat wears it in another shape."""
    a=np.linspace(0,TAU,41)[:-1];ring=lambda y,r:on(a/TAU,y,r)
    if first=='woodland':
        # A deep standing roll, as thick as a hand.
        for y,r,z in ((.62,.80,.80),(.12,.44,.60)):dip=np.maximum(0,cos(a))**1.1;yield from furring(nape(a/TAU,y,r)+np.array([0,1,0])*(.55*dip*(y<.5))[:,None],z*(1-.30*np.r_[dip,dip[:1]]*(y<.5)),seed=int(9*z),step=.36,sides=9,width=2.6,fins=(-.4,.2,.7),reach=.30)
    if first=='burgundy':
        # Long pointed revers that cross at the breast.
        for s in (-1,1):
            u=np.linspace(0,1,23);end=.062 if s>0 else .004;t=s*np.interp(u,[0,.35,.62,1],[.5,.27,.13,end]);A=on(t,np.interp(u,[0,.55,.72,1],[.4,.5,1.3,4.6]),.34);k=ease(np.clip((.62-u)/.25,0,1))[:,None];A=nape(t,.05,.22)*k+A*(1-k);yo=np.interp(u,[0,.35,.60,.80,.90,1],[2.7,2.6,3.4,4.9,5.6,5.3]);to=s*np.interp(u,[0,.35,.60,.80,.90,1],[.5,.27,.215,.180,.135,abs(end)+.018]);yield from pelt(A,on(to,yo,.30),.60,seed=5+s,step=.38,rows=8)
    if first=='sovereign':
        # A heavy roll at the throat over a wide fur cape.
        u=np.linspace(0,1,35);t=.030+.940*u;d=abs(2*u-1);yield from pelt(nape(t,.10,.30),on(t,np.interp(d,[0,.45,.8,1],[4.3,3.4,3.9,4.7]),.34),.74,seed=9,step=.42,rows=9)
        yield from furring(nape(a/TAU,.10,.72),.98,seed=13,step=.40,sides=9,width=2.8,fins=(-.4,.2,.8),reach=.34)
    if first=='frost':
        # A broad round shawl collar.
        u=np.linspace(0,1,33);t=.012+.976*u;d=abs(2*u-1);k=ease(np.clip((.93-d)/.12,0,1))[:,None];A=nape(t,.0,.26)*k+on(t,np.interp(d,[0,.8,1],[.3,.6,1.9]),.30)*(1-k);yield from pelt(A,on(t,np.interp(d,[0,.5,.75,.93,1],[3.7,3.1,3.6,4.2,3.4]),.34),.66,seed=21,step=.42,rows=8)
    if first=='blossom':
        # Two round lappets and a soft roll at the throat.
        for s in (-1,1):
            u=np.linspace(0,1,21);t=s*(.006+.490*u);yield from pelt(nape(t,.15,.30),on(t,1.0+2.2*sin(pi*np.clip(.12+.72*u,0,1))**.5,.32),.58,seed=31+s,step=.40)
        yield from furring(nape(a/TAU,.0,.40),.62,seed=33,step=.36,sides=8,width=2.6,fins=(-.4,.3))
def brooch(first='woodland'):
    if first=='burgundy':c=torso(.010,4.55,.62);z=.36
    elif first=='frost':c=torso(0,2.75,.78);z=.32
    elif first=='sovereign':c=torso(0,1.35,1.15)+[0,0,-.25];z=.38
    elif first=='blossom':c=torso(0,1.45,.95);z=.30
    else:c=torso(0,1.55,.62)+[0,0,-.10];z=.34
    o=np.array([0,-.12,-1.]);e,d,o=ax=frame(o);yield from jewel(c,o,z,'metal','gem',(1,1.25) if first!='blossom' else (1.15,1))
    if first in('sovereign','burgundy'):
        for x,l in ((-.24,.55),(0,.85),(.24,.55)):q=c+e*x+d*z*1.35;yield beads([q,q+d*l],7,.05,'metal');yield drop(q+d*(l+.16),.11,'gem')
    elif first=='frost':
        for b in np.linspace(0,TAU,9)[:-1]:yield 'metal',tube([c+(e*cos(b)+d*sin(b))*z*1.1,c+(e*cos(b)+d*sin(b))*z*(2.0 if int(round(b/(TAU/8)))%2 else 2.6)],[.055,.012],4)
    else:
        for b in (-2.6,-.55,.7,2.4):yield leaf(c,e*cos(b)+d*sin(b),o,.72,'bloom',.26)
def earrings(first='woodland'):
    for s in (-1,1):c=np.array([s*4.18,-1.85,-2.30]);yield 'metal',orb(c,[.11,.17,.17],8,5);yield 'gem',orb(c+[s*.09,0,0],[.07,.10,.10],7,5,True);yield drop(c+[s*.04,.44,0],.11,'gem')
def back(first='woodland'):
    """What closes each coat behind."""
    c=coat(first)
    if first in('woodland','frost'):
        # Half belt with two buttons.
        t=np.linspace(.36,.64,25)[None];z=np.linspace(0,1,4)[:,None];w=.58-.10*abs(t-.5)/.14;p=torso(t,8.85+(z-.5)*2*w*.62,c.over+.07+.03*sin(pi*z));m=grid(p);m.vertices[:,4]=np.clip(.50+.16*sin(pi*z)+0*t,0,1).ravel();yield 'wool',m
        for r in (0,-1):yield 'cord' if first=='woodland' else 'metal',tube(p[r]+unit(p[r]*[1,0,1])*.02,.04,4)
        for a in (138,222):q,e,d,o=c.place(a,8.85,.14);yield from button_(q,(e,d,o),.29,'button')
        if first=='frost':
            y=np.linspace(3.2,8.3,15);k=np.linspace(-1,1,7)[:,None];p=torso(.5+k*np.interp(y,[3,8.3],[.085,.045]),y+0*k,c.over+.035)
            for s,i in ((1,slice(3,7)),(-1,slice(0,4))):yield from strip(p[i] if s>0 else p[i][::-1],'embroidery',5.,reverse=s<0,v=(.03,.72))
    elif first=='sovereign':
        for i,h in enumerate(np.linspace(6.4,9.2,4)):
            for s in (-1,1):q,e,d,o=c.place(180+s*(15-1.2*i),h,.06);yield from button_(q,(e,d,o),.20,'metal')
    elif first=='burgundy':
        # A pointed inset narrows from the shoulders to the waist. Angular where the other coats are round.
        y=np.linspace(2.3,9.5,13);w=np.interp(y,[2.3,9.5],[.105,.022]);k=np.linspace(-1,1,13)[:,None];p=torso(.5+w*k,y+0*k,c.over+.05);m=grid(p.transpose(1,0,2));m.vertices[:,4]=np.clip(.55+.12*cos(pi*k[:,0])+0*y[:,None],0,1).ravel();yield 'velvet',m
        for r_ in (0,-1):yield 'jet',uv(tube(p[r_]+unit(p[r_]*[1,0,1])*.02,.055,5),None,(.5,.9))
        for h in np.linspace(3.6,8.8,5):q,e,d,o=c.place(180,h,.10);yield from button_(q,(e,d,o),.17,'metal')
    elif first=='blossom':
        q=torso(.5,9.15,c.over+.35);yield from bigbow(q,frame([0,-.15,1]),2.3,.95,'ribbon',.50,(-.25,-.2),(.45,.40),7,None,.08,.42,(.28,.5,.44),((2.2,.60,.32),(1.9,.58,-.34)),n=17,rows=9)
        a=np.linspace(0,1,81)[None];z=np.linspace(0,1,4)[:,None];p=torso(a,8.75+.75*z,c.over+.06+.05*sin(pi*z));m=grid(p,True);m.vertices[:,4]=np.clip(.50+.2*sin(pi*z)+0*a,0,1).ravel();yield 'ribbon',m

# ---------------------------------------------------------------- arms
def sleeve(side=1,first='woodland'):
    """A coat sleeve: set in at the shoulder, bent and creased at the elbow, closed by fur at the wrist."""
    full=dict(woodland=.10,burgundy=.12,sovereign=.06,frost=.12,blossom=.30)[first];yield from capped(side,'wool',.24)
    if full>.14:yield from puff(side,.92,3.3 if first=='blossom' else 3.0,.52 if first=='blossom' else .34,'wool',17,31+side,69,.5)
    y=np.r_[1.3 if full<=.14 else 2.6,2.2,3.0,3.9,4.7,5.2,5.6,6.0,6.6,7.4,8.2,9.0,9.5];y=np.unique(y);m=fitted(side,y,lambda h:.22+.10*bell(h-3.0,1.4)+.035*sin(6.5*h)*bell(h-5.7,.8)+.10*np.clip((h-7)/2.5,0,1),'wool')[1];a=np.tile(np.linspace(0,TAU,29),len(y));v=m.vertices;v[:,4]=np.clip(.55+.12*cos(a-side*.7)+.10*bell(v[:,1]-5.7,.8)*sin(6.5*v[:,1]+1.2*cos(a)),0,1);yield 'wool',m
    b=np.linspace(0,TAU,27)[:-1]
    def ring(h,off):r=[np.interp(h,ARM[:,0],ARM[:,i])+off for i in (1,2)];return np.stack([5.95*side+r[0]*around(sin(b)),h+0*b,-r[1]*around(cos(b))],1)
    big=dict(woodland=(.58,.62),burgundy=(.50,.66),sovereign=(.62,.70),frost=(.56,.60),blossom=(.52,.52))[first];P=ring(9,0)-[5.95*side,9,0]
    for i,(h,z) in enumerate(((8.55,big[0]),(9.35,big[1])) if first!='blossom' else ((9.25,.62),)):yield from furring(ring(h,.38),z,seed=3*i+side+2,step=.34,sides=7,width=2.6,out=unit(P*[1,0,1]),fins=(-.45,.45))
    if first in('blossom','frost'):
        z=np.linspace(0,1,6)[:,None];q=np.linspace(0,TAU,45)[None];h=(8.75 if first=='blossom' else 8.05)-2.0*z;r=[np.interp(h,ARM[:,0],ARM[:,i])+.36 for i in (1,2)];p=np.stack(np.broadcast_arrays(5.95*side+r[0]*around(sin(q)),h,-r[1]*around(cos(q))),-1);yield from strip(p,'embroidery',6.2,reverse=True,v=(.03,.82))
    if first=='sovereign':
        for h in (7.7,7.45):yield armring(side,h,'lining',.045,.34)
    if first=='burgundy':
        for i in range(4):q,o=onarm(side,95,4.9+.62*i,.34);yield from button_(q,frame(o),.15,'metal')
def hands(side=1,first='woodland'):return gloves(side,8.9,'glove',False)

# ---------------------------------------------------------------- skirt
def under(grand=0,first='woodland'):yield from GOWNS[first].under('inner' if first!='burgundy' else 'jet',grand,.30)
def pinned_stripes(G,c,*a,**k):
    """A gathered flounce whose stripes keep their width, however long the hem is."""
    n=k['cols'];x=abs(((np.linspace(0,1,n)*8)%2)-1)*.985+.0075
    for name,m in flounced(G,c,*a,**k):
        if len(m.vertices)%n==0:m.vertices[:,3]=np.tile(x,len(m.vertices)//n)
        yield name,m
def joined(sheets,cols,over=14):
    """A flounce that runs all round. Its gathers are not a whole number of waves, so both ends are led to the outer one of the two and no slit stays
    behind. Cloth only moves outwards, or the skirt below would come through."""
    k=ease(np.linspace(0,1,over+1)[1:])[None,:,None]
    for name,m in sheets:
        v=m.vertices
        if len(v)%cols==0:
            g=v.reshape(-1,cols,8);a,b=g[:,0,:3].copy(),g[:,-1,:3].copy()
            if np.linalg.norm(a-b,axis=1).max()<1.5:
                r=lambda p:np.linalg.norm(p[:,[0,2]],axis=1,keepdims=True);to=np.where(r(a)>r(b),a,b);g[:,-over:,:3]+=(to-b)[:,None]*k;g[:,:over,:3]+=(to-a)[:,None]*k[:,::-1]
                e=unit(g[:,0,5:]+g[:,-1,5:])[:,None];g[:,-over:,5:]=unit(g[:,-over:,5:]*(1-k)+e*k);g[:,:over,5:]=unit(g[:,:over,5:]*(1-k[:,::-1])+e*k[:,::-1])
        yield name,m
def petticoat(grand=0,first='woodland'):
    """The inner skirt. Below a closed coat its border shows; under an open one it is finished up to the waist."""
    G=GOWNS[first];c=Cover(G,grand)
    if first=='woodland':yield from joined(pinned_stripes(G,c,around_hem(20.0,20.3,20.7),3.55,34,-180,180,'inner',None,depth=.40,flare=.42,cols=205,rows=7,seed=5,ends=(0,0),wave=0,base=.56),205)
    elif first=='burgundy':
        # Patterned front with gathers from the waist, plain silk at the sides, one flounce all round.
        t=np.linspace(0,1,17)[:,None];a=np.linspace(-52,52,65)[None];p=G.surface(a/360,9.75+12.1*t,.05+.22*pleat(TAU*7*(a/104+.5))*t**.7,grand);yield from patterned(p,'inner',7.0,None,0);c.add(p);yield from joined(flounced(G,c,21.1,2.55,30,-180,180,'jet',None,depth=.36,flare=.42,cols=181,rows=6,seed=6,ends=(0,0),wave=0,base=.54),181)
    elif first=='sovereign':yield from pleated(G,c,'inner',9.75,23.55,20,-62,62,.24,.08,seed=2,base=.54,rows=8);yield from flounced(G,c,21.9,1.75,30,-180,180,'inner',None,depth=.20,flare=.10,cols=161,rows=5,seed=7,ends=(0,0),wave=0,base=.50)
    elif first=='frost':
        yield from pleated(G,c,'inner',9.75,20.2,16,-50,50,.22,.08,seed=3,base=.60,rows=7);yield from pleated(G,c,'inner',around_hem(18.6,18.8,19.4),23.55,56,-180,180,.40,.42,seed=4,base=.60,rows=6)
        t=np.linspace(0,1,5)[:,None];a=np.linspace(-180,180,181)[None];q=G.surface(a/360,22.6-1.9*t,0,grand);q=shift(q,c.at(q,2)+.05);yield from strip(q,'embroidery',7.0,v=(.03,.62))
    else:
        yield from pleated(G,c,'inner',around_hem(16.9,17.4,18.0),23.55,60,-180,180,.42,.46,seed=6,base=.64,rows=7);yield from lacetier(G,c,22.0,1.55,24,-180,180,'laceedge',5.,None,depth=.10,flare=.16,cols=161,rows=4,seed=8,ends=(0,0),wave=0,v=(.02,1))
def scallops(c,p,deep,count):
    """Rounded lower edge: the cloth itself is cut, so lining, fur and embroidery follow."""
    a=np.degrees(np.arctan2(p[-1,:,0],-p[-1,:,2]));k=abs(sin(pi*count*np.linspace(0,1,p.shape[1])))**.75;t=np.linspace(0,1,len(p))[:,None]**5;q=p.copy();q[...,1]=q[...,1]+deep*(k[None]-.6)*t;return q
def shaped(c,first):
    """The skirt and all that lies on its hem share one cut, whichever is made first."""
    if first=='blossom' and not hasattr(c,'cut'):c.p=scallops(c,c.p,1.15,14);c.cut=1
    return c
def skirt(grand=0,first='woodland'):
    c=coat(first,grand)
    shaped(c,first)
    lining='lining';yield from c.skirt('wool',lining,.54)
    if first=='sovereign':yield from c.seamlines('lining',.045,.04,21.8,keep=(2,3,4,5),n=30)
    if first=='burgundy':yield from c.seamlines('jet',.045,.04,21.0,keep=(2,3,4,5),n=28)
def trimming(grand=0,first='woodland'):
    """Fur, cords and buttons on the coat skirt."""
    c=shaped(coat(first,grand),first);p=c.p;n=normals(p,False);n=n*np.sign((n*p*[1,0,1]).sum(-1,keepdims=True));low=p[-1]+n[-1]*.12
    # Every coat has its fullness laid in deep pleats behind, and pockets with buttoned flaps on the hips.
    piping=dict(woodland='cord',burgundy='jet',sovereign='lining',frost='metal',blossom=None)[first];wool=dict(sovereign='velvet').get(first,'wool');button='button' if first in('woodland','frost','blossom') else 'metal'
    if first!='burgundy':
        if first in('frost','blossom'):yield from tucks(c.at,.5,9.95,14.6 if first=='frost' else 13.6,9,.018,'wool')
        else:
            for a in (.5,.418,.582):yield from boxpleat(c.at,a,9.95,float(c.edge(a*360))-.55,.010,.036 if a==.5 else .027,'wool',piping if a==.5 else None,.26)
        for s in (-1,1):q,e,d,o=c.place((.5+s*.028)*360,10.05,.22);yield from button_(q,(e,d,o),.24,button)
    for s in (-1,1):yield from flap(c.place,s*62,11.3,17,1.35,wool,piping or 'inner',button,button_,.35*s)
    if first=='woodland':
        yield from furring(low[:-1]-[0,.10,0],.92,seed=2,step=.46,sides=9,fins=(-.5,.1,.8),reach=.30,rough=.10)
        yield from closure(c,[(12.2,9.75)]+[q for q in LINE[first] if q[1]>10],'cord','button',7,'cord','wool',.013,7,size=.32,n=73,wide=.04)
    if first=='burgundy':
        # Fur borders the open fronts and meets at the hem.
        edge=np.concatenate([p[3:,0],p[-1,1:-1],p[3:,-1][::-1]]);o=np.concatenate([n[3:,0],n[-1,1:-1],n[3:,-1][::-1]]);L=np.r_[0,np.linalg.norm(np.diff(edge,axis=0),axis=1).cumsum()]/1.;r=np.interp(np.linspace(0,1,40),[0,.05,.25,.75,.95,1],[.28,.56,.80,.80,.56,.28]);yield from fur(edge+o*.12,r,seed=4,step=.46,sides=8,fins=(-.5,.1,.8),out=o)
    if first=='sovereign':
        for i in (0,-1):yield 'lining',uv(tube(p[:,i]+n[:,i]*.04,.06,5),None,(.5,.9))
        # Heavy fur only on the hem behind and at the sides.
        j=slice(18,139);r=np.interp(np.linspace(0,1,40),[0,.12,.5,.88,1],[.30,.80,1.0,.80,.30]);yield from fur(low[j]-[0,.10,0],r,seed=6,step=.46,sides=8,fins=(-.5,.1,.8),out=n[-1][j]);yield 'lining',uv(tube(p[-1]+n[-1]*.03,.055,5),None,(.5,.9))
        # One front corner is turned back and buttoned, so the red lining shows.
        t=np.linspace(0,1,13)[:,None];k=np.linspace(0,1,9)[None];a=c.left(.30+.70*t)+(1.5+25*t**1.1)*k;y=9.72+(np.array(22.0)-9.72)*(.30+.70*t)-1.0*k*t;q=c.at(a/360,y,.10+.34*sin(pi*np.minimum(1,k*.9+.05))*t);yield from twosided(q,'lining',np.clip(.44+.24*sin(pi*k)+.10*t,0,1),.05);yield 'metal',tube(q[:,-1]+unit(q[:,-1]*[1,0,1])*.03,.035,4)
        b,e,d,o=c.place(float(c.left(1.)+25),20.4,.32);yield from button_(b,(e,d,o),.36,'metal')
    if first=='frost':
        for s,i in ((1,0),(-1,-1)):
            yield 'metal',uv(tube(p[:,i]+n[:,i]*.04,.05,5),None,(.5,.9));yield from fur((p+n*.12)[7:,i],np.interp(np.linspace(0,1,20),[0,.3,1],[.12,.42,.58]),seed=8+i,step=.46,sides=7,fins=(-.4,.4),out=n[7:,i])
        yield from furring(np.r_[low[:1],low[1:-1],low[-1:]][:-1],.50,seed=9,step=.46,sides=7,fins=(-.45,.45)) if False else fur(low-[0,.08,0],.56,seed=9,step=.46,sides=7,fins=(-.45,.45),out=n[-1])
        q=(p+n*.05)[-2:-8:-1];yield from strip(q,'embroidery',9.0,v=(.02,.95),reverse=True)
    if first=='blossom':
        yield from furring(low[:-1]-[0,.10,0],.46,seed=12,step=.44,sides=7,fins=(-.4,.4));q=(p+n*.05)[-2:-9:-1];yield from strip(q,'embroidery',8.0,v=(.02,.97),reverse=True)
        yield from closure(c,[(8,9.75)]+[q for q in LINE[first] if q[1]>10],'cord','button',5,None,'wool',.006,5,size=.29,n=51,wide=.04)
def bustle(grand=0,first='burgundy'):
    """Velvet drawn up behind over the coat skirt. Only the burgundy coat has it."""
    c=coat(first,grand);G=c.G;p,_=G.swag(96,264,9.55,[(96,11.6),(116,14.6),(136,15.0),(158,17.6),(180,18.6),(202,17.6),(224,15.0),(244,14.6),(264,11.6)],[(108,10.4,12),(252,10.4,12),(146,10.6,12),(214,10.6,12),(180,9.2,16)],.95,1.75,109,19,44,grand,.8,(.05,.05),.12,tuck=.8,rest=1.0);p=soften(shift(p,np.maximum(0,c.cover.at(p,2)+.14-G.land(p,grand))*np.linspace(0,1,19)[:,None]**.6),1);yield from G.lined(p,'wool','lining',base=.55,grand=grand,gap=.24,up=((.10,.3),));yield edgecord(G,p,'jet',.06,None,-1,.05)
    yield 'velvet',uv(tube(torso(np.linspace(.24,.76,45),9.42+0*np.linspace(0,1,45),c.over+.22),np.interp(np.linspace(0,1,45),[0,.1,.9,1],[.03,.20,.20,.03]),7),None,(.35,.75))
    q=Cover(G,grand).add(c.p,p);b,e,d,o=q.on(180,10.1,.15);o=unit(unit(o*[1,0,1])+[0,-.15,0]);e=unit(e-o*(e@o));d=np.cross(o,e);d=d*np.sign(d[1]);yield from bigbow(b+o*.1,(e,d,o),2.0,.85,'velvet',.42,(-.2,-.2),(.4,.35),46,None,.08,.35,(.30,.5,.42),((1.9,.55,.30),(1.7,.52,-.32)),n=15,rows=8);yield from jewel(b+o*.75,o,.20,'metal','gem')
def footwear(first='woodland'):return shoes('glove','metal','button')

# ---------------------------------------------------------------- muff
def hold(first='woodland'):
    half,r=dict(woodland=(2.75,1.62),burgundy=(2.60,1.50),sovereign=(3.05,1.72),frost=(2.70,1.60),blossom=(2.35,1.55))[first];yield from muff('fur','tuft','jet',half,r,seed=len(first))
    o=np.array([0,-.35,-1.]);c=np.array([0,-.30,-r*.98])-[0,0,.10]
    if first=='burgundy':
        # Gold clasp on a velvet band round the middle.
        a=np.linspace(0,TAU,37)[None];z=np.linspace(-.42,.42,4)[:,None];p=np.stack(np.broadcast_arrays(z,(r*1.09+.08)*sin(a),-(r*.95+.08)*cos(a)),-1);m=grid(p,True);m=grid(p,True,(m.vertices[:,5:]*(p*[0,1,1]).reshape(-1,3)).sum(-1).mean()<0);m.vertices[:,4]=.5;yield 'velvet',m
        yield from jewel(c,o,.42,'metal','gem',(1,1.3))
        for s in (-1,1):yield from curl(c+[0,0,-.02],(np.array([s*1.,0,0]),np.array([0,1.,0]),unit(o)),(.35,0),0,1.0,3.2,.065,'metal',13,5,.05)
    elif first=='blossom':
        e,d,o=ax=frame(o);yield from bow(c-o*.05,ax,1.7,.62,'ribbon',.34,[(-.3,1.5,.28),(.35,1.8,.28)],-.05,3,None,.4,15,6);yield from flower(c+o*.42,o,.42,BUD,'bloom','button',0,3,2,cols=3)
    elif first=='frost':yield from jewel(c,o,.32,'metal','gem',(1,1))
    elif first=='sovereign':
        for s in (-1,1):q=np.array([[s*2.7,.4,-1.2],[s*1.6,1.55,-1.45],[0,2.05,-1.5]]);yield beads(path(q,9),19,.07,'metal')
        yield drop([0,2.35,-1.5],.20,'gem')

# ---------------------------------------------------------------- hats
# Brimmed hats sit nearly level: tilted forward, the fringe would come through the brim.
SEAT=dict(woodland=((.1,-8.85,-.2),(-.16,-.97,-.16)),burgundy=((.25,-9.40,-.15),(-.15,-.98,.05)),sovereign=((.10,-9.42,-.05),(-.10,-.99,.05)),frost=((-.10,-8.85,-.2),(.17,-.96,-.16)))
def seat(first):return Hat(*SEAT[first],1.08)
def pin(H,pts,width,mat='feather',tilt=.4,n=24,droop=.28):q=[H.at(*c) for c in pts];return plume(q,H.x*cos(tilt)+H.f*sin(tilt)+H.up*.25,width,mat,n=n,droop=droop)
def topped(H,mat,prof,base=.55,n=49,gather=0,v=None):
    a=np.linspace(0,TAU,n)[None];P=np.array(prof,float);wave=(lambda a,k:(gather*pleat(9*a+1.3*sin(2*a))*k*(1-k)*4,0*a)) if gather else None;sh=base+.10*cos(a+.6)+(.18*pleat(9*a+1.3*sin(2*a)) if gather else 0)-.12*np.linspace(1,0,len(P))[:,None]**3;return H.turned(prof,mat,sh,wave,n)
def ringed(H,r,h,z,seed,**k):
    a=np.linspace(0,TAU,41)[:-1];q=H.at(a,r,h);return furring(q,z,seed=seed,step=.38,width=2.9,out=np.array([H.out(b) for b in a]),**k)
def hat(first='woodland'):
    if first=='blossom':yield from _bonnet();return
    H=seat(first);yield H.turned([(3.55,-.10),(1.8,-.02),(.02,.02)],'jet',.35,inside=True)
    if first=='woodland':
        # Round fur cap in two rolls, with a long feather swept back over it.
        yield from ringed(H,3.42,.55,.98,1,sides=9,fins=(-.5,.1,.7),rough=.10);yield from ringed(H,2.75,1.62,.92,2,sides=9,fins=(-.1,.5,1.),rough=.10);yield topped(H,'fur',[(2.9,1.7),(2.2,2.35),(1.2,2.62),(.02,2.68)],.6)
        yield from pinned_(H,1.30,3.95,1.35,'metal','gem',.34)
        for pts,w,s in (([(1.2,4.0,1.2),(1.35,4.5,3.2),(1.7,5.0,5.0),(2.2,6.2,5.9),(2.5,8.6,5.4),(2.65,10.6,3.6)],.78,.7),([(1.3,3.9,1.1),(1.5,4.7,2.6),(1.95,5.6,4.0),(2.35,7.2,4.3),(2.6,9.2,3.2)],.70,1.0),([(1.1,3.9,1.3),(1.15,4.2,3.2),(1.35,4.4,5.2),(1.8,5.2,6.6),(2.2,6.6,7.0)],.55,.4)):yield from pin(H,pts,w,tilt=s)
    if first=='burgundy':
        # Small velvet hat with an angular brim, turned up on her left.
        a=np.linspace(0,TAU,65)[None];up=1.35*np.maximum(0,sin(a-.2))**3;R=5.3-.6*np.maximum(0,sin(a))**2+.45*np.maximum(0,cos(a))**6;k=np.linspace(0,1,7)[:,None];rr=3.4+(R-3.4)*k*(1-.25*k*np.maximum(0,sin(a-.2))**3);hh=.12*k+up*k**1.6-.38*np.maximum(0,cos(a))**6*k**2
        for off,flip in ((0,0),(-.12,1)):p=H.at(a,rr,hh+off);m=grid(p,True);u=(m.vertices[:,5:]@H.up).mean()>0;m=grid(p,True,u==bool(flip));m.vertices[:,4]=np.clip(.52+.16*k+.08*cos(a),0,1).ravel();yield 'velvet',m
        yield 'metal',tube(H.at(a,3.4+(R-3.4)*(1-.25*np.maximum(0,sin(a-.2))**3),.06+up-.38*np.maximum(0,cos(a))**6)[0],.065,5)
        yield topped(H,'velvet',[(3.42,0),(3.36,.9),(3.22,1.9),(3.02,2.55),(2.5,2.86),(1.4,2.82),(.02,2.70)],.56);yield from ringed(H,3.50,.42,.40,3,sides=7,fins=(-.3,.6))
        yield from pinned_(H,1.0,3.85,.95,'metal','gem',.46)
        for pts,w,s in (([(1.0,3.7,.9),(1.2,4.2,2.7),(1.55,5.0,4.3),(2.0,6.6,4.8),(2.35,8.4,3.8),(2.5,9.4,2.0)],1.15,.6),([(1.1,3.7,.8),(1.45,4.6,2.0),(1.95,6.0,3.0),(2.3,7.6,2.4),(2.45,8.5,.8)],1.05,1.0)):yield from pin(H,pts,w,tilt=s)
    if first=='sovereign':
        # Tall riding hat with a rolled brim and a crimson rose.
        a=np.linspace(0,TAU,65)[None];k=np.linspace(0,1,7)[:,None];roll=1.05*abs(sin(a))**2.2;R=5.15-.35*abs(sin(a));rr=3.35+(R-3.35)*np.minimum(1,k*1.15)*(1-.06*roll*k**3);hh=roll*k**2.2-.25*cos(a)*k**2
        for off,flip in ((0,0),(-.13,1)):p=H.at(a,rr,hh+off);m=grid(p,True);u=(m.vertices[:,5:]@H.up).mean()>0;m=grid(p,True,u==bool(flip));m.vertices[:,4]=np.clip(.52+.16*k+.08*cos(a),0,1).ravel();yield 'velvet',m
        yield 'lining',uv(tube(H.at(a[0],rr[-1],hh[-1]-.05),.08,5),None,(.5,.9));yield topped(H,'velvet',[(3.36,0),(3.18,1.0),(3.05,2.2),(3.10,3.4),(3.28,4.25),(3.20,4.42),(1.8,4.50),(.02,4.50)],.56)
        z=np.linspace(0,1,4)[:,None];p=H.at(a,3.40-.10*z+.05*sin(pi*z),.15+.85*z);m=grid(p,True);m=grid(p,True,(m.vertices[:,5:]*(p-H.at(0,0,.5)).reshape(-1,3)).sum(-1).mean()<0);m.vertices[:,4]=.5;yield 'lining',m
        for pts,w,s in (([(1.15,3.6,.9),(1.3,4.1,3.0),(1.6,4.7,5.0),(2.05,6.2,6.0),(2.4,8.2,5.4),(2.55,9.6,3.4)],1.25,.6),([(1.35,3.6,.8),(1.6,4.6,2.4),(2.0,6.0,3.8),(2.35,7.9,3.4),(2.5,9.0,1.6)],1.15,1.0)):yield from pin(H,pts,w,tilt=s)
        for b,r,h,z,j in ((.80,3.85,1.05,1.45,0),(1.32,3.75,1.15,1.0,1),(.38,3.95,.85,.85,2)):c=H.at(b,r,h);o=unit(H.out(b)+H.up*.45);yield from flower(c,o,z,ROSE,'bloom','metal',j,60+j,1)
        for b,h,db in ((.1,.8,-.4),(1.75,1.0,.5),(1.0,.45,.1)):c=H.at(b,3.9,h);yield leaf(c,H.at(b+db*.6,4.9,h+.4)-c,H.out(b)+H.up*.4,1.35,'bloom',.28)
    if first=='frost':
        # Fur brim and a soft gathered velvet crown, two pale feathers and a few blue flowers.
        yield from ringed(H,3.62,.45,.92,5,sides=9,fins=(-.5,.1,.7),rough=.12);yield topped(H,'velvet',[(3.55,.4),(3.95,1.2),(4.05,2.0),(3.6,2.75),(2.4,3.15),(1.0,3.22),(.02,3.15)],.55,57,.16);yield 'metal',orbat(H.at(0,0,3.22),(H.x,H.f,H.up),(.30,.30,.18),9,5)
        for pts,w,s in (([(-1.0,3.8,1.2),(-1.15,4.4,3.2),(-1.45,5.2,5.0),(-1.9,6.6,5.8),(-2.3,8.4,5.0),(-2.5,9.6,3.0)],1.15,-.6),([(-1.2,3.8,1.0),(-1.5,4.9,2.4),(-1.95,6.3,3.4),(-2.3,8.0,2.8),(-2.45,8.9,1.0)],1.05,-1.0)):yield from pin(H,pts,w,tilt=s)
        for b,r,h,z,m,j in ((-.72,4.35,1.30,1.05,'bloom',0),(-1.18,4.30,1.35,.82,'bloom2',1),(-.34,4.40,1.15,.72,'bloom2',2)):c=H.at(b,r,h);o=unit(H.out(b)+H.up*.5);yield from flower(c,o,z,PEONY if z>.8 else BUD,m,'metal',j,70+j,3)
        for b,h,db in ((-.12,1.1,.4),(-1.5,1.3,-.5),(-.8,.75,.0)):c=H.at(b,4.3,h);yield leaf(c,H.at(b+db*.6,5.2,h+.3)-c,H.out(b)+H.up*.4,1.05,'bloom',.28)
def pinned_(H,b,r,h,rim,stone,z):
    c=H.at(b,r,h);o=unit(H.out(b)+H.up*.2);e,d,o=frame(o);yield from jewel(c,o,z,rim,stone,(1,1.2))
    for k in np.linspace(0,TAU,9)[:-1]:yield rim,orb(c+(e*cos(k)*1.35+d*sin(k)*1.6)*z,np.ones(3)*z*.20,5,3)
B=Bonnet(c=(0,-6.7,.75),front=2.7,rear=.7,droop=1.0,lift=.35,power=1.1)
def _bonnet():
    """Rounded bonnet, lined with gathered cream silk and edged with fur. The ribbon runs down to the chin."""
    yield from B.shell('wool','lining','ribbon',folds=.04);yield from B.ribbon_('ribbon',.10,1.05);a=np.linspace(0,TAU,57)[:-1];q=B.brim(a,1.0,0);yield from furring(q,.40,seed=8,step=.40,sides=7,width=2.8,out=unit(q-B.at(0,0,.5)),fins=(-.4,.5))
    for b,r,h,z,m,k,j in ((1.35,5.35,.95,1.25,'bloom',ROSE,0),(.95,5.45,.85,.95,'bloom2',PEONY,1),(1.78,5.30,1.0,.95,'bloom2',PEONY,2),(1.40,5.05,1.95,.80,'bloom',BUD,3)):c=B.at(b,r,h);o=unit(B.out(b)*.85+B.up*.5);yield from flower(c,o,z,k,m,'button',j,80+j,2)
    for b,h,db in ((.6,.75,-.4),(2.15,.9,.5),(1.2,.45,-.2)):c=B.at(b,5.5,h);yield leaf(c,B.at(b+db*.5,6.4,h+.6)-c,B.out(b)+B.up*.4,1.25,'bloom',.28)
    c=B.at(pi,5.05,2.35);o=unit(B.out(pi)+B.up*.30);e=B.x;d=unit(np.cross(o,e));d=d*np.sign(d[1]);yield from bigbow(c+o*.1,(e,d,o),1.9,.80,'ribbon',.42,(-.3,-.2),(.45,.40),52,None,.08,.4,(.28,.5,.44),((1.5,.45,.3),(1.3,.42,-.3)),n=13,rows=8)
def ties(first='blossom'):
    """Bonnet ribbon: both ends come down in front of the hair and are tied under her left cheek."""
    knot=np.array([3.05,.12,-4.05])
    for s in (-1,1):
        q=np.array([[s*4.95,-5.6,-1.4],[s*5.00,-3.2,-2.0],[s*4.55,-1.0,-2.9]]);q=np.r_[q,[[-2.4,.22,-4.0],[.6,.40,-4.35],knot]] if s<0 else np.r_[q,[knot]];n=np.array([[s*1.,0,-.35]]*3+([[-.35,.1,-1],[0,.15,-1],[.25,.1,-1]] if s<0 else [[.5,0,-1]]));yield from ribbon(q,n,[.42]*5,'ribbon',None,0,.10,4,20)
    ax=frame([.35,-.05,-1]);yield from bow(knot,ax,1.7,.62,'ribbon',.36,[(-.30,2.2,.30),(.42,1.8,.30)],-.05,9,None,.4,15,6)

# ---------------------------------------------------------------- hair for the hats
def crown_blonde():yield from recolor(combed(),GOLDEN);yield from lean(rc.sweep())
def lowcoil(first='woodland'):
    """Rudbeckia: a full plait from the nape, brought over her left shoulder."""
    yield from recolor(lowknot((0,-2.4,4.5),.72),GOLDEN)
def plait():
    q=[[.4,-2.6,4.9],[2.2,-.6,4.7],[4.0,1.3,3.1],[4.35,2.7,.4],[3.55,3.9,-2.6],[2.95,5.6,-3.75],[2.75,7.3,-3.95]];yield from braid(q,1.05,('honey','flax','honey'),5,n=60,sides=7)
    q=np.array(q[-1]);yield 'cord',uv(tube(q+np.array([[.30*cos(a),-.05,.30*sin(a)] for a in np.linspace(0,TAU,11)]),.10,5),None,(.5,.9))
    for i in range(3):yield 'honey',lock(q+np.array([[0,0,0],[.12*(i-1),.5,-.05],[.22*(i-1),1.15,.05]]),[.22,.26,.03],8,[1,0,0],.6,0,6)
def framing():
    for s in (-1,1):yield from waved(np.array([[3.75,-6.8,-2.6],[4.3,-4.8,-2.75],[4.5,-2.7,-2.6],[4.35,-.9,-3.0],[4.1,.7,-3.35]])*[s,1,1],.46,'honey' if s>0 else 'flax',.28,1.6,s,30,.42,7,(0,0,1))
def lowroll():
    """Dark or bright hair rolled at the nape, below any hat."""
    yield from lowknot()
    for s in (-1,1):
        for y0,w,m in ((-5.9,.92,'berry'),(-4.4,.86,'wine'),(-2.9,.78,'berry')):yield drawn([s*4.35,y0,-1.4],[s*.5,-3.2,4.6],np.array([.30,.85,1.,1.,.9,.6])*w,m,.26,(s*.8,.9,1.2),22)
def drawnback():
    """Locks drawn over the back of the head from the crown to the roll, and close hair under them."""
    for s in (-1,1):yield roots('wine',s,[(60,-3.2),(100,-2.6),(140,-2.2),(181,-2.0)],.16,(62,181),n=37)
    for i,x in enumerate((3.75,-3.75,2.95,-2.95,2.0,-2.0,1.0,-1.0,0)):
        # Each lock leaves the crown under the hat, bends once over the back of the head and lies on its neighbor.
        q=np.array([[x*.86,-8.62,.10],[x*.98,-8.50,1.45],[x*1.02,-7.75,3.05],[x*.98,-6.55,3.98],[x*.80,-5.2,4.35],[x*.52,-4.0,4.50],[x*.32,-3.1,4.55]]);q[:,2]-=np.array([.0,.1,.45,.55,.45,.2,0])*(abs(x)/3.75)**2
        yield ('berry','wine')[i//2%2],lock(q,np.array([.55,.95,1.08,1.08,1.02,.86,.55]),22,q[3]-[0,-4.6,.2],.17,.06*np.sign(x),7)
def pinktwist():
    """Two twisted lengths that meet in a small knot at the nape, with a ribbon."""
    yield from lowknot((0,-2.7,4.65),.80)
    for s in (-1,1):yield from braid([[s*4.0,-6.6,-1.2],[s*4.65,-4.9,.8],[s*3.9,-3.7,3.2],[s*1.2,-3.2,4.9]],.86,('berry','wine'),4,n=44,sides=6)
    q=np.array([0,-1.0,5.1]);yield from bow(q,frame([0,.1,1]),1.7,.62,'ribbon',.3,[(-.35,2.0,.26),(.4,1.7,.26)],-.05,6,None,.4,15,6)
def leafs(first='woodland'):return fan('fan','metal','metal')
def grip(first='woodland'):return handle('metal','gem','ribbon')
parts=dict(skin=bare_skin,bodice=bodice,front=front,collar=collar,brooch=brooch,earrings=earrings,back=back,shoulder=shoulder,bare=bare,sleeve=sleeve,glove=hands,under=under,petticoat=petticoat,skirt=skirt,trimming=trimming,bustle=bustle,shoes=footwear,muff=hold,hat=hat,ties=ties,
           crown_blonde=crown_blonde,lowcoil=lowcoil,plait=plait,framing=framing,lowroll=lowroll,drawnback=drawnback,pinktwist=pinktwist,fan=leafs,handle=grip)
def _blind(f):
    """Parts that are the same for everyone may still be asked for by name."""
    import inspect
    if 'first' in inspect.signature(f).parameters:return f
    def g(first=None,**k):return f(**k)
    return g
parts={k:_blind(f) for k,f in parts.items()}
parts=shared(parts,dict(glove=('cloths',0),lining=('cloths',1),jet=('cloths',2),ribbon=('cloths',3),metal=('trims',0),gem=('trims',1),button=('trims',2),cord=('trims',3),bloom=('petals',0),bloom2=('petals',1),feather=('cuts',0),laceedge=('cuts',1),quill=('cloths',2)))
