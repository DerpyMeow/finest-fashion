"""Chapter 173 court ensemble, cut on Penelope's shoulder and high-waist lines."""
import numpy as np
from numpy import cos,sin,pi,exp
from .core import TAU,grid,tube,path,orb,seal
from .winter import cord,lathe,ring,damask,fan as folding,handle as pivot,boot
from .materials import rgb
from .rose import garland

def textile(kind,res,color):
    y,x=np.mgrid[:res,:res]/res
    X,Y=TAU*x,TAU*y
    c=rgb(color)
    def tint(base,value,k):return base+(rgb(value)-base)*np.clip(k,0,1)[...,None]
    alpha=np.ones_like(x)
    def tile(p,i,j):return p[np.floor(res*j).astype(int)%res,np.floor(res*i).astype(int)%res]
    def silk(t):return .94+.079*cos(t)+.135*np.maximum(0,cos(t))**10+.013*cos(47*t)
    if kind=='em_shawl':return lace_tile(res,c)
    if kind=='em_jade':
        bloom=tile(garland(res),2*x,4*y)
        vine=tile(damask(res),x,2*y)
        shadow=np.roll(vine,3,axis=1)*.74+.39*np.roll(bloom,2,axis=0)
        c=tint(c,'#031b25',.38*shadow+.26*(1-y))
        c=tint(c,'#64b294',.24*vine+.123*bloom)
        c=tint(c,'#b9dfb5',.086*np.maximum(vine-.62,0)*2.3)
        g=silk(3*X+.69*sin(Y)+.82*cos(2*X+Y))+.092*sin(6*X+Y)+.06*cos(Y+2*X)
    elif kind=='em_lace':
        sprig=tile(garland(res),4*x,y)
        c=tint(c,'#b78481',.37*sprig+.13*(cos(8*X+Y)+1)*.5)
        c=tint(c,'#fffefe',.81*np.roll(sprig,2,axis=1))
        g=.972+.047*cos(9*X)+.04*cos(5*Y+2*X)
    elif kind=='em_fan':
        motif=tile(damask(res),8*x,y)
        c=tint(c,'#e3c489',.81*motif)
        c=tint(c,'#fff8de',.9*(y>.721)+.59*exp(-((y-.21)/.047)**2))
        net=abs(cos(64*X+Y*7)*cos(64*X-Y*7))>.72
        alpha=np.where(y<.72,1,np.clip(.1+.54*net+.84*motif+.69*(cos(16*X)>.8),0,1))
        g=silk(16*X)
    else:
        g=silk(2*X+.43*cos(Y)+.51*sin(3*X+Y))+.042*cos(Y*3+X*.48)
        if color in ('#172330','#17131f'):
            c=tint(c,'#797991',.124*np.maximum(0,cos(3*X+.61*sin(Y)))**6)
    return np.dstack((c*g[:,:,None],255*alpha)).clip(0,255).astype('uint8')

def star(center,r,material='pearl'):
    c=np.array(center)
    a=np.linspace(0,TAU,9)+pi/4
    scale=np.where(np.arange(9)%2==0,.29,1)*r
    p=np.stack((scale*sin(a),scale*1.19*cos(a),scale*0),1)
    yield material,grid([c+p,c+p*.028-[0,0,r*.39]],True)
    yield 'gold',orb(c-[0,0,r*.36],r*.138,6,4,True)

def earrings():
    for s in (-1,1):
        # They hang from the lobes of the ears.
        yield 'gold',orb([s*4.15,-1.73,-.41],.132,9,5)
        yield 'gold',cord([[s*4.17,-1.72,-.41],[s*4.31,-1.38,-.42],[s*4.33,-1.06,-.43]],.038,9,5)
        yield from star([s*4.33,-.94,-.43],.446)
        for j in [0,1]:
            yield 'jade',cord([[s*4.21,-4.34+.16*j,-2.88],[s*4.74,-4.73+.31*j,-2.02],[s*4.82,-5.12+.45*j,-1.08]], [.09,.137,.065],12,6,.66)
        yield 'gold',orb([s*4.74,-4.46,-2.11],.121,7,4)

def ribbon(q,w,mat='ink',edge='night'):
    t,u=np.meshgrid(np.linspace(0,1,19),np.linspace(-1,1,8),indexing='ij')
    p=path(q,len(t))[:,None]+np.stack((w*u*(.32+.18*t),-.32*abs(u)*t**6,.09*w*sin(u*pi+.63*t)+.095*u*t),2)
    yield mat,grid(p)
    for j in [0,-1]:yield edge,tube(p[:,j],.026,5)
def ruching(q,width,cycles,s,mat='lace'):
    t,u=np.meshgrid(np.linspace(0,1,cycles*5+1),np.linspace(-1,1,6),indexing='ij')
    angle=TAU*cycles*t+.36*sin(17*t)+.29*u
    edge=width*(.69+.11*sin(angle)+.15*cos(4*angle/3))
    p=path(q,len(t))[:,None]+np.stack([s*u*edge,.061*cos(angle)+.12*u,.165*cos(angle)+.072*u*u],2)
    yield mat,grid(p,reverse=s<0)
    for j in [0,-1]:yield 'pearl',tube(p[:,j],.043,5)
def blouse():
    chest=lathe([[-.75,1.92,1.81],[.17,2.25,2.01],[.61,3.63,2.08],[1.25,4.17,2.23],[2.45,4.19,2.34],[3.01,4.08,2.4]],42,.71)
    yield 'skin',chest
    yield 'skin',seal(chest,42,.95)
    body=lathe([[1.96,4.26,2.52],[3.4,4.27,2.63],[4.51,4.08,2.6],[6.52,3.48,2.26],[8.41,3.12,2.1],[9.82,3.49,2.27],[10.4,3.69,2.44]],46,.76,.024)
    yield 'milk',body
    # Behind, the blouse is laced like the front.
    from .finish import Relief,laced
    yield from laced(Relief([body]),2.25,8.7,'milk','night','lacing','gold',(.022,.032),7,'gold',.66,.05,8,.034)
    # Raised scalloped linen collar and suspended circular locket.
    a,u=np.meshgrid(np.linspace(0,TAU,89),np.linspace(0,1,5))
    p=np.stack([2.43*sin(a),-.12+.76*u+.073*cos(22*a)*u,-2.24*cos(a)],2)
    yield 'lace',grid(p,True)
    for edge in (p[0],p[-1]):yield 'pearl',tube(edge,.058,5,closed=True)
    yield 'ink',ring(2.43,.27,2.24,.078)
    for y,r,mat,z in [(.83,.415,'gold',-2.38),(.83,.318,'night',-2.51),(.84,.255,'gold',-2.57),(.81,.136,'pearl',-2.67)]:
        yield mat,orb([0,y,z],[r,r,.137],14,7)
    yield 'gold',cord([[0,.22,-2.38],[0,.57,-2.51],[0,.84,-2.48]],.045)
    # Square neckline and the folded chemise beneath the lacing.
    u,t=np.meshgrid(np.linspace(-1,1,49),np.linspace(0,1,8))
    p=np.stack([3.05*u,1.77+.63*t+.087*cos(10*pi*u)-.13*u*u,-2.75+.38*u*u+.085*cos(10*pi*u)],2)
    yield 'lace',grid(p)
    for edge in (p[0],p[-1]):yield 'pearl',tube(edge,.051,5)
    u,t=np.meshgrid(np.linspace(-1,1,31),np.linspace(0,1,40))
    p=np.stack([(2.51-2.03*t)*u,2.31+6.63*t,-2.82+.45*t+.093*cos(12*pi*t+u)+.099*u*u],2)
    yield 'milk',grid(p)
    for j in range(5):
        t0=j/5;t1=(j+1)/5
        for s in (-1,1):
            x0=s*(2.47-2.04*t0);x1=-s*(2.47-2.04*t1)
            z=-2.99+.41*t0
            yield 'lacing',cord([[x0,2.42+6.38*t0,z],[(x0+x1)*.5,2.42+6.38*(t0+.096),z-.079-.041*s],[x1,2.42+6.38*t1,z+.078]],.063,13,6,.63)
            yield 'gold',orb([x0,2.42+6.38*t0,z],.11,6,4)
    for s in [-1,1]:
        q=[[s*4.03,.72,-1.69],[s*3.12,1.69,-2.57],[s*2.45,3.17,-2.97],[s*1.78,5.14,-2.86],[s*.98,7.12,-2.73],[s*.21,8.97,-2.53]]
        yield from ruching(q,.628,15,s)
        yield 'gold',cord([[s*3.83,2.05,-1.85],[s*3.61,3.62,-2.02],[s*2.83,5.74,-2.09],[s*1.87,8.56,-2.22]],.036,22,5)
        yield 'milk',cord([[s*3.36,1.41,-2.3],[s*4.29,.76,-1.24],[s*4.2,.69,1.29],[s*3.47,1.58,2.14],[0,2.18,2.42]],.386,20,9,.71)
def ribbons():
    for s in [-1,1]:
        yield 'ink',orb([s*4.49,.669,-1.57],[.49,.39,.4],11,6)
        yield 'gold',orb([s*4.49,.659,-1.94],.124,8,4)
        yield from ribbon([[s*4.48,.68,-1.68],[s*4.5,1.56,-2.13],[s*4.49,3.16,-2.54],[s*4.72,4.64,-2.69]],.62)
        yield from ribbon([[s*4.59,.68,-1.72],[s*5.14,1.54,-2.19],[s*5.4,2.87,-2.54],[s*5.84,3.76,-2.49]],.72,'night','ink')
def waist():
    a,t=np.meshgrid(np.linspace(0,TAU,53),np.linspace(0,1,9))
    r=3.32+.46*t**2+.14*cos(TAU*t*2)
    p=np.stack([r*np.sign(sin(a))*abs(sin(a))**.79,8.0+1.71*t+.88*cos(a)**6*t-.21*sin(a*2)*(1-t),-(2.31+.42*t+.074*cos(TAU*t*2))*np.sign(cos(a))*abs(cos(a))**.76],2)
    yield 'ink',grid(p,True)
    for e in [p[0],p[-1]]:yield 'night',tube(e,.084,6,closed=True)
    for s in [-1,1]:
        u,t=np.meshgrid(np.linspace(0,TAU,22),np.linspace(0,1,11))
        p=np.stack([s*(.24+2.8*t-.39*t**3*cos(u)**2),9.52-.6*t+(.31+.63*t)*sin(u),-2.95-(.21+.22*t)*cos(u)+.35*t**3+.12*sin(4*u+t)],2)
        yield 'ink',grid(p,True,s>0)
        yield 'night',tube(p[-1],.069,5,closed=True)
    yield 'ink',orb([0,9.61,-3.14],[.71,.74,.67],16,9)
    yield from star([0,9.65,-3.81],.244)
def streamers():
    for s in [-1,1]:
        yield from ribbon([[0,9.72,-3.48],[s*.91,11.21,-4.09],[s*1.57,12.73,-5.01],[s*1.68,14.53-.31*s,-5.69],[s*2.49,16.42-.58*s,-6.63]],1.48)

def arm(side=1,gloves=False):
    cx=side*5.95
    yield 'skin',lathe([[.31,.48,.51],[.94,1.39,1.27],[2.68,1.42,1.38],[4.08,1.17,1.24],[5.58,1.0,1.04],[6.42,1.09,1.16],[8.78,.89,.91],[10.31,.785,.86]],26,.77,0,cx)
    # The higher layer cuts away toward the outside of the shoulder.
    for j in [2,1,0]:
        a,t=np.meshgrid(np.linspace(0,TAU,55),np.linspace(0,1,10 if j<2 else 5))
        outer=sin(a)*side
        h=(4.72,5.3,5.8)[j]-.58*outer+.13*sin(4*a+.37)
        start=(.43,.65,4.06)[j]
        y=start+t*(h-start)
        r=(1.14,1.08,1.62)[j]+(1.13,.99,.38)[j]*t**.89
        r+=.107*sin((9 if j!=2 else 18)*a+.4*t)*(.32+.68*t)
        p=np.stack([cx+r*sin(a)+side*.29*t,y,-r*cos(a)],2)
        yield 'milk' if j<2 else 'lace',grid(p,True)
        yield 'gold' if j<2 else 'pearl',tube(p[-1],.046 if j<2 else .061,5,closed=True)
        if j==0:yield 'gold',tube(p[:,-1],.044,5)
    yield 'milk',orb([cx,.68,0],[1.29,.47,1.25],16,7)
    yield 'ink' if gloves else 'skin',lathe([[6.38 if gloves else 9.41,1.13 if gloves else .86,1.19 if gloves else .881],[9.92,.84,.91],[10.65,.846,.89],[11.48,.91,.866],[11.92,.68,.65],[12.02,.03,.041]],22,.76,0,cx)
    yield 'ink',lathe([[9.34,.959,.957],[9.67,.978,.994],[9.91,.93,.937]],25,.81,.027,cx)
    yield 'gold',ring(.965,9.74,.988,.034,cx)
    if gloves:yield 'gold',ring(1.14,6.41,1.2,.052,cx)
    yield from star([cx,9.69,-1.02],.207)

def shape(a,y,extra,train=0):
    t=np.clip((y-9.31)/14.04,0,1)
    f=cos(a);rear=np.maximum(0,-f)
    pleat=13*a+.62*sin(3*a-1.58*t)+.49*sin(5*a)
    fold=(.55*cos(pleat)-.16*cos(2*pleat)+.24*sin(7*a+t*4))*(.16+.84*t**.78)
    ext=train*rear**2.3*t**2.6
    radius=3.4+6.52*(.35*t+.65*t**1.53)+fold+extra+.22*ext
    z=2.22+5.18*(1-(1-t)**1.39)+1.39*t*rear+.73*fold+.93*extra
    return np.stack([radius*sin(a),np.minimum(y+.052*ext,23.74),-z*f+ext],2)

def under():
    for j in range(8):
        a,t=np.meshgrid(np.linspace(0,1,15),np.linspace(0,1,20))
        a=(j+a+.5)*TAU/8
        y=9.46+13.16*t+.19*sin(7*a+.57)*t**2
        p=shape(a,y,0)
        yield 'pool',grid(p)
        yield 'ink',tube(p[-1],.097,5)
    a,t=np.meshgrid(np.linspace(0,TAU,177),np.linspace(0,1,6))
    y=22.19+.19*sin(7*a+.57)+t*(1.32+.136*cos(42*a))
    p=shape(a,y,-.134+.16*sin(42*a)*t)
    yield 'ink',grid(p,True)
    yield 'night',tube(p[-1],.055,5,closed=True)
def over(train=0):
    # Each half has an inset pleated facing and an arcing emerald outer panel.
    for side in [-1,1]:
        for lining in (True,False):
            for j in range(3):
                u,t=np.meshgrid(np.linspace(0,1,23),np.linspace(0,1,24))
                u=(j+u)/3
                split=.018+.004*t+(.934 if lining else 1.16)*t**3.47
                a=split+u*(pi-split)
                height=10.88+2.41*np.sin(.5*pi*u)**.72-.21*cos(7*u*pi)*u
                if lining:height+=1.1-.96*u
                y=9.42+t*height+.09*t*t*sin(13*a)
                depth=(.09+.38*t if lining else .234+.91*t)+.33*sin(pi*t)*sin(4*a+.8*t)**2
                if lining:
                    depth+=.172*t*cos(38*a)
                    y+=.128*t**2*cos(38*a+.36)
                p=shape(a*side,y,depth,train)
                yield 'milk' if lining else 'jade',grid(p,reverse=side<0)
                if j==0:
                    yield 'pearl' if lining else 'pool',tube(p[:,0],.062,6)
                    if not lining:
                        yield 'pool',tube(p[:,1],.045,5)
                yield 'gold' if lining else 'pool',tube(p[-1],.045 if lining else .078,5)
def cascade(train=0):
    """Three lengths of night blue silk hang from hip to back on each side, one over the other. Tassels follow every edge, bows hold the ends."""
    from .finish import festoon3,tassels
    from .atelier import bow,frame
    from .core import unit
    def on(turn,y,off):
        a=TAU*np.asarray(turn,float);y=np.asarray(y,float);h=np.clip((y-9.42)/13.28,0,1);return shape(a,y,.234+.91*h+.33*sin(pi*h)*sin(4*abs(a)+.8*h)**2+off,train)
    def at(turn,y,off):return on(np.array([[turn]]),np.array([[y]]),off)[0,0]
    for side in (-1,1):
        lo,hi=(56,163) if side>0 else (-163,-56);yield from festoon3(on,((17.0,3.5),(13.9,3.6),(10.9,3.7)),lo,hi,'night',3.0,57,19,.54,'ink',5+side,.62,.24,.20)
        for p in festoon3.edges:
            yield 'gold',tube(p[-1]+unit(p[-1]*[1,0,1])*.05,.050,5);yield from tassels(p[-1,2:-2],'gold',.55,.62)
        for d in (lo,hi):
            for i,y in enumerate((17.1,14.0,11.0)):c=at(d/360,y,.62+.2*i);yield from bow(c,frame(unit(c*[1,0,1])),1.05-.08*i,.50,'ink',.24,((-.2,1.5,.13),(.28,1.9,.13)),.05,i,None,.2,11,4)
def lace_tile(res,c):
    # Three scallops per repeat. Cutwork teardrops radiate from a stitched daisy.
    y,x=np.mgrid[:res,:res]/(res-1)
    u=3*x%1-.5
    def seam(d,w):return exp(-np.square(d/w))
    r=np.hypot(u,(y-.764)*2.45)
    a=np.arctan2((y-.764)*2.45,u)
    petals=.5+.5*cos(10*a)
    holes=(r>.172)&(r<.355+.092*petals)&(petals>.44)
    edge=.807-.072*cos(TAU*u)
    vine=.44+.098*cos(TAU*u)
    flower=seam(r-.117-.029*cos(7*a),.025)+seam(r-.057,.018)
    border=seam(y-.987,.015)+seam(y-.946,.008)+seam(y-edge+.134,.012)
    ray=seam(r-.435,.021)*(.6+.4*petals)+seam(petals-.39,.24)*(r>.16)*(r<.43)
    thread=seam(y-vine,.009)+seam(y-vine+.043,.005)
    for s in (-1,1):
        for i in range(3):
            dx=u-s*(.069+.112*i)
            dy=(y-.389+i*.062)*2.6
            leaf=(dx*.7-s*dy*.71)**2/.108**2+(dy*.7+s*dx*.71)**2/.044**2
            thread+=seam(leaf-.74,.52)+.41*exp(-leaf)
    bud=np.hypot(u,2.5*(y-.209))
    thread+=seam(bud-.114-.035*cos(6*np.arctan2(2.5*(y-.209),u)),.02)+seam(bud,.051)
    net=np.maximum(abs(cos(TAU*(8*u+17*y))),abs(cos(TAU*(8*u-17*y))))**10
    stitch=np.clip(thread+flower+ray+border,0,1)
    alpha=np.where(y>.585,.74+.18*net,.598+.144*net+.036*cos(12*pi*x))
    alpha=np.where(holes,.046,alpha)
    alpha=np.maximum(alpha,stitch)
    shadow=np.roll(stitch,4,axis=0)+.49*np.roll(stitch,3,axis=1)
    shade=.924+.048*net-.212*shadow+.172*stitch+.021*cos(TAU*6*x+1.1*sin(4*y))
    color=c*shade[...,None]+stitch[...,None]*[0,6,15]+(1-stitch[...,None])*[0,0,9]
    return np.dstack([color,alpha*255]).clip(0,255).astype('uint8')

def capelet():
    # Each guide runs from the pointed front to the nape across one shoulder.
    rows=[
        [[.35,.57,-2.32],[1.41,.44,-1.99],[2.14,.39,-1.47],[2.51,.29,-.82],[2.55,.29,0],[2.48,.31,.83],[2.06,.4,1.54],[1.28,.53,2.05],[0,.57,2.32]],
        [[.49,1.19,-2.91],[1.91,.84,-2.59],[3.86,.34,-1.94],[4.76,.16,-1.31],[4.98,.11,0],[4.62,.27,1.18],[3.81,.51,1.76],[2.04,.89,2.31],[0,1.15,2.49]],
        [[.67,2.26,-3.39],[2.29,1.83,-3.04],[4.42,.86,-2.44],[6.21,.43,-1.75],[7.01,.19,0],[6.32,.49,1.68],[4.34,1.1,2.25],[2.31,1.64,2.66],[0,2.02,2.81]],
        [[.88,3.69,-3.54],[2.74,2.98,-3.27],[4.95,2.13,-2.89],[7.03,1.76,-2.35],[8.01,1.6,0],[7.14,1.74,2.13],[4.89,2.39,2.76],[2.51,2.89,2.96],[0,3.08,3.03]],
        [[1.31,5.34,-3.73],[3.01,4.36,-3.48],[5.07,3.76,-3.21],[7.45,3.76,-2.74],[8.79,3.54,0],[7.49,3.68,2.47],[5.02,3.94,3.17],[2.72,4.53,3.35],[0,4.87,3.46]]]
    guide=np.array([path(row,97) for row in rows])
    shape=np.stack([path(col,16) for col in guide.transpose(1,0,2)],axis=1)
    u,t=np.meshgrid(np.linspace(0,1,97),np.linspace(0,1,16))
    edge=(.5-.5*cos(TAU*12*u))**.6
    fold=.139*sin(TAU*8*u+.38*t)*t**.78
    shape[:,:,0]+=(fold+.09*edge*t**5)*sin(pi*u)
    shape[:,:,2]-=(fold+.064*edge*t**6)*cos(pi*u)
    shape[:,:,1]+=.436*edge*t**4-.069*cos(16*pi*u)*t
    for s in [-1,1]:
        p=shape*[s,1,1]
        for i in range(4):
            yield 'shawl',grid(p[:,24*i:24*i+25],reverse=s<0)
        yield 'pearl',tube(p[:,0],.038,5)
        yield 'pearl',tube(p[-1],.029,4)
        # Bow below the locket and a pair of ivory ribbon tails.
        q=[[0,1.34,-3.32],[s*.61,1.06,-3.36],[s*1.14,1.1,-3.21],[s*.92,1.43,-3.24],[s*.14,1.36,-3.39]]
        yield 'milk',cord(q,[.09,.19,.24,.154,.06],17,7,.54)
        yield from ribbon([[s*.08,1.33,-3.32],[s*.37,1.91,-3.56],[s*.42,2.47,-3.67],[s*.65,3.11+.16*s,-3.77]],.35,'milk','pearl')
    yield 'pearl',orb([0,1.35,-3.39],[.232,.175,.146],12,6)

def shoes():
    for mat,m in boot():
        yield dict(deep='ink',ivory='night',silver='gold',ice='jade')[mat],m
def fan():
    for mat,m in folding():
        yield dict(silver='gold',navy='ink',ivory='pearl',fan='fan')[mat],m
def handle():
    for mat,m in pivot():yield ('ink' if mat=='silver' else 'jade'),m
    yield from star([0,0,-.42],.42)
parts=dict(capelet=capelet,earrings=earrings,blouse=blouse,ribbons=ribbons,waist=waist,streamers=streamers,arm=arm,under=under,over=over,cascade=cascade,shoes=shoes,fan=fan,handle=handle)
