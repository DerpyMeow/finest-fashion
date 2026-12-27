"""Reusable Anok profile. Portrait, closed head, neck and shoulders, bare arms, and the finger-wave hairstyle."""
import json
from pathlib import Path
import numpy as np
from numpy import sin,cos,exp,pi
from .core import TAU,Mesh,grid,path,unit,tube,orb
from .winter import lathe
from .penelope import lock
from .materials import rgb

def put(v,axis=-1):return np.stack(np.broadcast_arrays(*v),axis)
def bell(t,w):return exp(-(t/w)**2)
def ease(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def power(t,e):return np.sign(t)*abs(t)**e
def patch(mesh,columns,rows=slice(None),cols=slice(None)):
    """Part of a larger grid. It keeps the shared normals, so neighbours meet without a seam."""
    v=mesh.vertices.reshape(-1,columns,8)[rows,cols].copy();h,w=v.shape[:2]
    a=np.arange(h*w).reshape(h,w)[:-1,:-1].ravel()
    return Mesh(v.reshape(-1,8),np.stack((a,a+w,a+w+1,a+1),1))
def facing(mesh,center):
    """Turn a surface outwards from a point inside it."""
    v=mesh.vertices
    if ((v[:,:3]-center)*v[:,5:]).sum()<0:
        v[:,5:]*=-1;mesh.faces=mesh.faces[:,::-1]
    return mesh

# ---------------------------------------------------------------- landmarks
# Proportions come from characters/anok_landmarks.json, in face heights. H and F place them on the rig.
MARKS=json.loads((Path(__file__).resolve().parents[1]/'characters/anok_landmarks.json').read_text(encoding='utf8'))
H,F=MARKS['hairline'],MARKS['face']
def at(t):return H+F*np.asarray(t,float)
def curve(table,y):
    """Smooth monotone reading of a profile table."""
    k=np.interp(y,table[:,0],np.arange(len(table)));n=len(table)
    i=np.clip(k.astype(int),0,n-2);s=(k-i)[...,None]
    m=np.gradient(table[:,1:],axis=0);p=table[:,1:]
    return np.moveaxis(p[i]*(1-s)**2*(1+2*s)+p[i+1]*s*s*(3-2*s)+s*(1-s)*((1-s)*m[i]-s*m[i+1]),-1,0)
def trace(points,x):
    """Height of a traced contour at x."""
    p=np.array(points,float);return curve(p,np.clip(x,p[0,0],p[-1,0]))[0]

# ---------------------------------------------------------------- head sculpt
# Front and rear reach by height, with the section centre moving forward along the jaw.
_t=np.array(MARKS['outline'])[:,0]
SKULL=np.column_stack((at(_t),F*np.array(MARKS['outline'])[:,1],
    [1.10,1.95,2.55,2.86,3.00,3.03,2.95,2.93,2.95,2.98,2.98,2.92,2.74,2.45],
    [1.20,2.10,2.80,3.15,3.38,3.42,3.22,2.85,2.20,1.30,.45,-.45,-1.10,-1.55],
    [0,0,0,0,0,0,0,0,-.10,-.55,-1.05,-1.55,-1.85,-2.0]))
FRONT,BACK=.93,.95
RIDGE=np.array([[-1,0],[.28,0],[.325,.002],[.37,.011],[.42,.028],[.48,.050],[.54,.077],[.575,.094],[.597,.097],[.618,.078],[.640,.030],[.662,0],[2,0]])
def relief(x,y):
    """Sculpted planes in front of the plain skull. Written in face heights, returned in model pixels."""
    a=abs(np.asarray(x,float))/F;t=(np.asarray(y,float)-H)/F
    ridge=curve(RIDGE,t)[0]
    broad=np.interp(t,[.33,.42,.50,.56,.60,.64],[.046,.037,.042,.054,.062,.060])
    nose=ridge*exp(-(a/broad)**2.5)
    wing=.047*exp(-(abs(a-.066)/.031)**2.2)*exp(-(abs(t-.616)/.031)**2.4)
    eye=-.032*bell(a-.178,.090)*bell(t-.392,.050)-.022*bell(a-.088,.034)*bell(t-.405,.045)+.024*bell(a-.188,.066)*bell(t-.414,.034)
    lid=.0055*bell(t-(trace(MARKS['eye']['upper'],a)-.012),.010)*bell(a-.188,.075)
    brow=.015*bell(a-.155,.115)*bell(t-.318+.10*(a-.15),.034)
    u=(a-.262)*.86-(t-.530)*.50;v=(a-.262)*.50+(t-.530)*.86
    cheek=.036*exp(-(u/.105)**2-(v/.052)**2)-.021*bell(a-.232-.22*(.72-t),.060)*bell(t-.715,.085)
    muzzle=.020*bell(a,.125)*bell(t-.752,.100)
    seam=trace(MARKS['lips']['seam'],a);side=ease((.134-a)/.075)
    lips=side*(.020*bell(t-(seam-.034),.026)+.027*bell(t-(seam+.041),.033)-.013*bell(t-seam,.0095))-.007*bell(a-.142,.018)*bell(t-.768,.022)
    chin=.024*bell(a,.080)*bell(t-.945,.036)-.015*bell(a,.085)*bell(t-.882,.021)
    philtrum=-.006*bell(a,.011)*bell(t-.678,.024)+.003*bell(a-.022,.010)*bell(t-.678,.024)
    return F*(nose+wing+eye+lid+brow+cheek+muzzle+lips+chin+philtrum)
def skull(a,y,off=0):
    a,y=np.broadcast_arrays(np.asarray(a,float),np.asarray(y,float))
    w,f,b,c=curve(SKULL,y);front=cos(a)>0;e=np.where(front,FRONT,BACK)
    x=(w+off)*power(sin(a),e)
    z=c+np.where(front,-(f+c+off),b-c+off)*abs(cos(a))**e
    return put([x,y,z-relief(x,y)*ease(cos(a)*3)])
def brow_point(x,y,off=0):
    """A point on the front of the face at a given x and height."""
    w=curve(SKULL,np.asarray(y,float))[0]
    a=np.arcsin(np.clip(abs(np.asarray(x)/w),0,.995)**(1/FRONT))*np.sign(x)
    p=skull(a,y);p[...,2]-=off
    return p
CENTER=np.array([0,-4.75,.05])
def scalp(d,off=0):
    """Point on the bare skull along a direction from CENTER, plus an offset along that direction."""
    d=unit(np.asarray(d,float));lo=np.zeros(d.shape[:-1])+.3;hi=lo+6.5
    for _ in range(26):
        r=(lo+hi)/2;p=CENTER+d*r[...,None]
        w,f,b,c=curve(SKULL,p[...,1]);z=p[...,2]-c;front=z<0
        g=(abs(p[...,0])/w)**(2/np.where(front,FRONT,BACK))+(abs(z)/np.maximum(.05,np.where(front,f+c,b-c)))**(2/np.where(front,FRONT,BACK))
        inside=(g<1)&(p[...,1]>SKULL[0,0]);lo=np.where(inside,r,lo);hi=np.where(inside,hi,r)
    return CENTER+d*(lo+off)[...,None]

# ---------------------------------------------------------------- textiles
TOP,TALL,WIDE=-7.75,7.42,5.3   # Portrait tile window on the face.
def soft(img,s):
    """Small separable blur."""
    r=int(3*s)+1;k=exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum()
    p=np.pad(img,r,mode='edge')
    p=np.apply_along_axis(np.convolve,0,p,k,'same');return np.apply_along_axis(np.convolve,1,p,k,'same')[r:-r,r:-r]
def portrait(n,color,closed):
    v,u=np.mgrid[:n,:n]/(n-1);x=(u-.5)*WIDE;y=v*TALL+TOP
    a=abs(x)/F;t=(y-H)/F;side=np.sign(x)+(x==0)
    skin=rgb(color);base=np.ones((n,n,1))*skin
    def paint(c,k):
        nonlocal base
        c=rgb(c) if isinstance(c,str) else np.asarray(c,float)
        base=base+(c-base)*np.clip(k,0,1)[...,None]
    def glow(c,k):
        nonlocal base
        base=base+np.asarray(c,float)*np.clip(k,0,1.5)[...,None]
    def spot(px,py,w,h,turn=0):
        dx,dy=a-px,t-py;c,s=cos(turn),sin(turn)
        return exp(-((dx*c+dy*s)/w)**2-((dy*c-dx*s)/h)**2)
    def cut(d,w=.0030):return np.clip(.5+d/w,0,1)
    # Soft light from the sculpted surface itself. It follows every plane, so it holds in game light.
    whole=brow_point(x,y)[...,2];z=-relief(x,y)*ease((1.02-abs(x)/skull(EDGE+.25,y)[...,0])/.35)*1.0+.30*whole;sx,sy=(n-1)/WIDE,(n-1)/TALL
    nx=np.gradient(z,axis=1)*sx;ny=np.gradient(z,axis=0)*sy;ln=np.sqrt(nx**2+ny**2+1)
    lit=np.clip((.78+.62*ny)/ln/.78,.25,1.35)
    hollow=np.clip((soft(-z,9)-(-z))*1.0,-.12,.22);wide=np.clip((soft(-z,26)-(-z)),-.25,.35)
    side_=.5*np.clip(abs(nx)/ln-.25,0,1)*exp(-(a/.13)**4)
    shade=1+.72*(lit+.42*side_-1)*np.where(lit<1,1,.75)-.62*np.maximum(0,hollow)-.16*np.maximum(0,wide)+.55*np.maximum(0,-hollow)+.10*np.maximum(0,-wide)
    # Warm depth in the shadows and golden bloom on the lit planes.
    paint('#24110c',.48*spot(.262,.735,.060,.125,-.30)+.26*spot(.350,.55,.055,.25)+.32*spot(.315,.10,.085,.17)+.25*spot(.13,.90,.06,.03))
    paint('#a8693a',.58*spot(0,.19,.17,.12)+.56*spot(.225,.505,.105,.060,-.36)+.42*spot(.12,.545,.08,.085)+.30*spot(.05,.33,.05,.05)+.34*spot(0,.50,.026,.13)+.22*spot(0,.94,.07,.03)+.20*spot(.11,.52,.07,.05))
    base*=np.clip(shade*1.17,.36,1.65)[...,None]
    # Smoked sockets and lids.
    eye=MARKS['eye'];up=trace(eye['upper'],a);lowline=trace(eye['lower'],a);mid=.186
    paint('#1c0d0a',.96*spot(.196,.384,.092,.032,-.20)+.80*spot(.262,.385,.045,.032,-.45)+.50*spot(.108,.392,.030,.048)+.62*spot(.200,.446,.082,.015,-.14))
    paint('#7a4a24',.36*spot(.180,.372,.040,.011,-.12)+.30*spot(.20,.334,.060,.010,-.30))
    ix,iy,ir=eye['iris'];inside=(a>eye['inner'][0])&(a<eye['outer'][0])
    if not closed:
        open_=cut(np.minimum(t-up,lowline-t))*inside
        white=np.array([184,168,152])*(.62+.38*ease((t-up)/.018))[...,None]*(1-.42*(abs(a-mid)/.078)**2)[...,None]
        base=base*(1-open_[...,None])+white*open_[...,None]
        # Both eyes look the same way: the iris is offset in x, not mirrored outwards.
        r=np.hypot(a-ix,(t-iy));q=np.arctan2(t-iy,(a-ix)*side)
        rays=.5+.5*sin(q*23+2*sin(q*5))
        iris=np.array([112,94,58])*(.70+.38*rays*ease((r/ir-.35)/.3)+.32*ease((t-iy)/ir+.2))[...,None]
        disk=cut(ir-r)*open_
        base=base*(1-disk[...,None])+iris*disk[...,None]
        paint('#120b08',open_*(.90*bell(r-ir,.0042)+cut(.0125-r)))
        paint('#0b0605',open_*.55*exp(-np.maximum(0,t-up)/.0065))
        glint=exp(-(((x/F-side*ix)+.0085)/.0042)**2-((t-iy+.0100)/.0044)**2);glow([225,222,212],glint*open_)
        glow([70,60,45],.7*open_*exp(-(((x/F-side*ix)-.008)/.006)**2-((t-iy-.011)/.004)**2))
        paint('#6b3a2c',.75*bell(t-lowline-.0015,.0026)*inside);paint('#8a5044',.8*exp(-((a-.1165)/.0050)**2-((t-.428)/.0045)**2))
        edge=up;weight=.0062+.0050*ease((a-.13)/.10)
    else:
        paint('#24120d',.92*cut(np.minimum(t-(up-.004),lowline-.002-t),.006)*inside)
        paint('#7a4a24',.55*exp(-((a-.186)/.045)**2-((t-.402)/.013)**2)*inside)
        edge=lowline-.004;weight=.0050+.0040*ease((a-.13)/.10)
    # Lash line, wing and separate outer lashes.
    paint('#080405',cut(weight-abs(t-edge+.002))*inside)
    k=(a-.255)/.040;wing=trace(eye['outer'] and [[.255,.4085],[.275,.392],[.297,.378]],a)
    paint('#080405',cut(.0060*(1-k)-abs(t-wing))*(a>.255)*(a<.297))
    paint('#0d0606',.60*cut(.0026-abs(t-lowline-.003))*ease((a-.17)/.07)*(a<.264))
    for j in range(9):
        x0=.176+.0112*j;y0=trace(eye['upper'],np.array(x0)) if not closed else trace(eye['lower'],np.array(x0))-.002
        s=np.clip((a-x0)/.014,0,1);d=(-.018 if not closed else .012)*s**.8
        paint('#080405',cut(.0026*(1-s)-abs(t-(y0+d)))*(a>x0)*(a<x0+.014))
    if not closed:
        crease=up-.0165-.004*ease((a-.17)/.06);paint('#0f0706',.62*bell(t-crease,.0034)*ease((a-.118)/.03)*ease((.272-a)/.03))
    # Brows: low at the root, strong arch, tapered tail, laid in fine hairs.
    b=MARKS['brow'];ba=np.array(b['line']);arch=trace(b['line'],a);half=np.interp(a,ba[:,0],b['half'])
    rough=soft(np.random.default_rng(7).normal(0,1,(n,n)),1.1)*2.2
    hair=np.clip(.90+.16*cos(520*a+300*(t-arch)+6*rough),.70,1)
    paint('#0f0706',cut(half+.0012*rough-abs(t-arch),.0085)*ease((a-.046)/.024)*(a<.279)*hair*(.80+.20*ease((a-.08)/.06)))
    glow([54,32,14],.8*spot(.215,.289,.050,.008,-.02)*(t>arch+half))
    # Nostrils and the soft crease round each wing.
    paint('#0d0504',.95*exp(-(abs(a-.040)/.022)**2.6-(abs(t-.6395+.10*(a-.04))/.0085)**2.4))
    paint('#1f0e0a',.40*bell(np.hypot((a-.066)*1.0,(t-.616)*1.05)-.041,.0085)*ease((a-.060)/.03)*ease((t-.575)/.03)*ease((.650-t)/.01))
    paint('#241009',.40*spot(0,.652,.055,.010))
    # Lips: dark contour that melts inwards, rose-brown centre, narrow broken gloss.
    L=MARKS['lips'];top,seam,bot=(trace(L[k],a) for k in ('top','seam','bottom'));within=a<.130
    upper=cut(np.minimum(t-top,seam-t),.0045)*within;lower=cut(np.minimum(t-seam,bot-t),.0045)*within
    full=np.clip((a/.130),0,1)
    for m,c0,c1 in ((upper,'#33191a','#644039'),(lower,'#3f1f1d','#a66f68')):
        p=np.where(t<seam,(seam-t)/np.maximum(.004,seam-top),(t-seam)/np.maximum(.004,bot-seam))
        core=ease(1.35-abs(p-.48)*1.9)*(1-full**2.6)
        col=rgb(c0)+(rgb(c1)-rgb(c0))*core[...,None]
        col=col*(.94+.06*cos(430*a+30*sin(60*a)))[...,None]*np.clip(.60+.40*shade,.5,1.3)[...,None]
        base=base*(1-m[...,None])+col*m[...,None]
    paint('#0c0404',.92*bell(t-seam,.0042)*ease((.134-a)/.012)+.45*exp(-((a-.131)/.009)**2-((t-.767)/.008)**2))
    paint('#1c0c09',.42*bell(t-bot-.008,.0095)*ease((.09-a)/.05))
    glow([92,66,58],(.85*spot(.030,.812,.030,.0075)+.45*spot(0,.808,.05,.012))*lower*(.7+.3*cos(500*a)));glow([60,40,32],.8*spot(.026,.701,.018,.0045))
    # Shine is narrow and warm: bridge, tip, cheekbone, forehead and chin.
    gleam=np.clip((.93+.37*ny)/ln,0,1)**26
    glow([92,58,28],.55*spot(0,.485,.0095,.085)+1.0*spot(0,.583,.019,.018)+.30*spot(.236,.488,.060,.026,-.46)+.55*spot(0,.180,.13,.085)+.30*spot(.17,.505,.05,.03,-.3)+.26*spot(0,.930,.035,.013)+.10*gleam)
    # Fine pores, then an exact match to the skin tile along the real panel edge.
    grain=np.random.default_rng(81).normal(0,1,(n,n));base*=1+(.016*soft(grain,.8)*2)[...,None]
    edge=skull(np.full(n,EDGE),y[:,0])[:,0][:,None]
    k=np.clip(ease((abs(x)-(edge-.62))/.56)+ease((-.030-t)/.045)+ease((t-.985)/.03),0,1)[...,None]
    base=base*(1-k)+skin*k
    return np.dstack((base,x*0+255)).clip(0,255).astype('uint8')
def textile(kind,color,res):
    if kind in ('an_face','an_blink'):return portrait(res,color,kind=='an_blink')
    y,x=np.mgrid[:res,:res]/(res-1);X=x*TAU;Y=y*TAU;c=rgb(color)
    rng=np.random.default_rng(120);noise=rng.normal(0,1,(res,res))
    if kind=='an_skin':
        img=c*(1+.012*cos(X)*cos(Y)+.010*noise)[...,None]
    elif kind=='an_scalp':
        img=c*(.86+.10*cos(31*X)+.06*cos(74*X)+.02*noise)[...,None]
    elif kind in ('an_wave','an_curl'):
        # Four lock variants side by side. Columns are strands. Rows run from the shaded bend to the lit crest.
        q=(x*4)%1;j=np.floor(x*3.9999)
        fine=rng.normal(0,1,res);fine=np.convolve(np.r_[fine,fine,fine],[.25,.5,.25],'same')[res:2*res]
        broad=np.convolve(np.r_[rng.normal(0,1,res)]*1,np.ones(9)/3,'same')
        strand=(.16*fine+.13*broad)[None]+.03*noise
        body=sin(pi*np.clip(q,0,1))**.55
        img=c*((.40+.75*body)*(1+strand))[...,None]
        shine=ease((y-.42)/.50)**1.4*np.clip(.62+.55*fine+.35*broad,0,1.6)[None]*body*(.8+.2*sin(2.1*j))
        img=img+shine[...,None]*np.array([122,80,52])+(ease((y-.80)/.2)*np.clip(broad,0,1.4)[None]*body)[...,None]*[70,54,42]
        if kind=='an_curl':
            # Rows run from bare skin at the root into gilded strands.
            comb_=np.clip(.55+.40*fine+.45*broad,0,1.3)[None]
            grow=ease((y*1.5-.55*(1-comb_)-.10)/.55)
            gilt=rgb('#5a3a29')*1.0+(comb_*.9)[...,None]*[46,28,12]
            hair_=c*((.45+.70*body)*(1+strand))[...,None]+(np.clip(.55+.5*fine+.3*broad,0,1.5)[None]*body)[...,None]*np.array([96,62,38])*.75
            img=rgb('#69402c')*(1-grow[...,None])+hair_*grow[...,None]+(bell(y-.45,.25)*np.clip(broad,0,1)[None])[...,None]*np.array([40,26,12])*0
    else:raise ValueError('Unknown Anok material '+kind)
    return np.dstack((img,y*0+255)).clip(0,255).astype('uint8')

# ---------------------------------------------------------------- head meshes
EDGE=1.16;ACROSS=67
def _head():
    # Steps are finer over the eyes, nose and mouth and widen over the cheeks and skull.
    fine=np.linspace(-EDGE,EDGE,8001);d=skull(fine,at(.5));x=abs(d[:,0])/F
    s=np.r_[0,(np.linalg.norm(np.diff(d*[1,1,.6],axis=0),axis=1)*(1+1.1*(x[1:]<.15)+.55*(x[1:]<.27))).cumsum()]
    step=np.interp(np.linspace(0,s[-1],ACROSS),s,fine);step=(step-step[::-1])/2
    back=np.linspace(EDGE,TAU-EDGE,31)[1:]
    a=np.r_[step,back]
    f=np.linspace(-.075,.985,8001);k=1+1.0*bell(f-.41,.055)+.9*bell(f-.605,.050)+1.3*bell(f-.775,.075)
    s=np.r_[0,k[1:].cumsum()];rows=np.interp(np.linspace(0,s[-1],74),s,f)
    t=np.r_[np.linspace(-.222,-.075,7)[:-1],rows,.994,1.0]
    return grid(skull(a[None],at(t)[:,None]),True),len(a),len(t)
def face():
    m,w,h=_head()
    p=patch(m,w,rows=slice(6,None),cols=slice(0,ACROSS));v=p.vertices
    v[:,3]=np.clip(v[:,0]/WIDE+.5,0,1);v[:,4]=np.clip((v[:,1]-TOP)/TALL,0,1)
    yield 'portrait',p
def ear(s):
    """Shell, rolled helix, inner ridge, bowl and lobe, set against the skull."""
    base=skull(np.array(s*1.62),at(.50));c=np.array([base[0]-s*.10,at(.482),.40])
    q=np.linspace(-.55,4.15,26);r=np.interp(q,[-.55,.6,1.6,3,4.15],[.55,.95,1.0,.95,.80])
    out=s*(.15+.12*sin(np.clip(q,0,pi)))
    yield 'skin',tube(put([c[0]+out,c[1]+.02-.90*cos(q)*r,c[2]+.46*sin(q)*r+.05]),[.05,.10,.105,.10,.085,.05],7)
    a,b=np.meshgrid(np.linspace(0,TAU,17),np.linspace(.03,1,7))
    dish=s*(.05+.17*b**2);yield 'skin',facing(grid(put([c[0]+dish,c[1]+.02-.90*b*cos(a),c[2]+.05+.45*b*sin(a)]),True),c-[s*3,0,0])
    yield 'skin',facing(grid(put([c[0]+s*(.22*(1-(1-b)**2)-.10*(1-b)),c[1]+.02-(.90+.02*(1-b))*cos(a)*(1-.10*(1-b)),c[2]+.05+.47*sin(a)*(1-.10*(1-b))]),True),c)
    q=np.linspace(-.1,3.0,14);yield 'skin',tube(put([c[0]+s*.19+0*q,c[1]+.02-.52*cos(q),c[2]+.05+.24*sin(q)]),[.025,.07,.075,.03],6)
    yield 'skin',orb([c[0]+s*.14,c[1]+.10,c[2]-.36],[.10,.17,.10],8,6)
    yield 'skin',orb([c[0]+s*.14,c[1]+.90,c[2]-.10],[.12,.25,.22],10,8)
def head():
    m,w,h=_head();yield 'skin',patch(m,w,cols=slice(ACROSS-1,w));yield 'skin',patch(m,w,rows=slice(0,7),cols=slice(0,ACROSS))
    rim=m.vertices.reshape(h,w,8)
    for row,s in ((rim[-1,:,:3],.05),(rim[0,:,:3],-.10)):
        c=row[:-1].mean(0);t=np.linspace(0,.985,6)[:,None,None]
        p=row[None]+(c-row[None])*t;p[...,1]+=s*(1-(1-t[...,0])**2)
        yield 'skin',facing(grid(p,True),[0,-4,0])
    for s in (-1,1):yield from ear(s)

# ---------------------------------------------------------------- body
# y, half width, front, rear, roundness. Shoulders slope into the arm caps.
TRUNK=np.array([[-3.3,1.34,.90,1.62,1],[-2.0,1.34,1.02,1.62,1],[-1.0,1.33,1.12,1.60,1],[-.3,1.38,1.20,1.64,1],[.12,1.70,1.34,1.76,.98],[.42,2.65,1.50,1.88,.95],[.68,3.95,1.64,1.92,.92],
                [1.05,5.30,1.80,1.92,.92],[1.6,5.60,2.00,2.04,.86],[2.4,4.98,2.36,2.22,.80],[3.2,4.36,2.56,2.24,.78],[4.2,3.96,2.62,2.18,.78],[5.2,3.60,2.46,2.06,.78],
                [6.3,3.14,2.16,1.94,.79],[7.4,2.88,1.98,1.94,.80],[8.5,2.96,2.02,2.16,.81],[9.7,3.32,2.18,2.52,.82],[10.9,3.62,2.32,2.76,.83],[12.0,3.70,2.38,2.80,.84],[13.0,3.62,2.36,2.70,.85],[14.2,3.56,2.34,2.64,.85]])
def trunk(a,y,off=0):
    a,y=np.broadcast_arrays(np.asarray(a,float),np.asarray(y,float))
    w,f,b,e=curve(TRUNK,y)
    p=put([(w+off)*power(sin(a),e),y,np.where(cos(a)>0,-(f+off),b+off)*abs(cos(a))**e])
    # Fine collarbones and the hollow between them.
    x=abs(p[...,0]);bone=1.02-.10*x+.025*x*x
    p[...,2]-=ease(cos(a)*3)*(.13*bell(y-bone,.13)*ease((x-.35)/.5)*ease((4.1-x)/1.2)-.10*bell(x,.4)*bell(y-.85,.3)-.05*bell(y-bone-.38,.22)*ease((x-.6)/.8)*ease((3.6-x)/1))
    return p
def chest(x,y,off=0):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    w,f,b,e=curve(TRUNK,y)
    return trunk(np.arcsin(np.clip(abs(x)/w,0,.995)**(1/e))*np.sign(x),y)-put([0*x,0*x,0*x+off])
def evenly(n):
    """Angles giving even steps round the rounded torso section."""
    a=np.linspace(0,TAU,4001);p=put([4*power(sin(a),.74),2.5*power(cos(a),.74)])
    s=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    return np.interp(np.asarray(n)*s[-1],s,a)
def neck(section='chest'):
    """One surface from the nape to the bust. The throat bends with the head, the chest stays on the torso."""
    y=np.r_[np.linspace(-3.1,.35,12)[:-1],np.linspace(.35,2.0,16),np.linspace(2.0,4.6,8)[1:]]
    m=grid(trunk(evenly(np.linspace(0,1,73))[None],y[:,None]),True)
    yield 'skin',patch(m,73,rows=slice(0,12) if section=='throat' else slice(11,None))
def lining():
    """Opaque modest slip from the bust to the thigh."""
    y=np.linspace(3.9,14.0,17)
    yield 'underdress',grid(trunk(evenly(np.linspace(0,1,49))[None],y[:,None],.035),True)

ARM=np.array([[.86,.08,.10],[.90,.42,.46],[1.04,.76,.82],[1.32,1.00,1.06],[1.85,1.14,1.19],[2.5,1.14,1.19],[3.4,1.06,1.11],[4.6,.98,1.02],[5.6,.95,.98],[6.6,.98,1.01],[7.8,.89,.92],[8.8,.77,.81],[9.4,.73,.77]])
HAND=np.array([[9.4,.73,.77],[9.9,.75,.80],[10.6,.83,.87],[11.3,.88,.88],[11.72,.76,.75],[11.93,.42,.42],[11.98,.03,.03]])
def limb(rows,cx,off=0,n=26):
    r=np.array(rows,float);r[:,1:]+=off
    # A small open end is a visible pinhole on bare skin. Close it to a point.
    if r[0,1]<.2:r=np.vstack(([r[0,0]-.012,.002,.002],r))
    if r[-1,1]<.2:r=np.vstack((r,[r[-1,0]+.012,.002,.002]))
    return lathe(r,n,.86,0,cx)
def thumb(s,cx,off=0):
    return lock([[cx-s*.30,10.05,-.35],[cx-s*.50,10.55,-.68],[cx-s*.58,11.0,-.86],[cx-s*.54,11.40,-.88],[cx-s*.50,11.56,-.84]],np.r_[np.array([.22,.30,.29,.25])+off,.004],13,[1,0,0],.92,sides=9,polish=.8)
def shoulder(side=1):
    y=np.r_[.86,.90,1.04,1.18,np.linspace(1.4,5.4,12)]
    yield 'skin',limb(np.column_stack((y,curve(ARM,y).T)),5.95*side)
def forearm(side=1):
    s=side;cx=5.95*s;y=np.linspace(5.4,9.4,11)
    arm=np.vstack((np.column_stack((y,curve(ARM,y).T)),HAND[1:]))
    yield 'skin',limb(arm,cx)
    yield 'skin',thumb(s,cx)

# ---------------------------------------------------------------- finger waves
# Guides, front to nape: hairline, crown or above the ear, rear, nape. k runs from the centre to the ear.
def comb(u,v):
    """Combed directions over the scalp. u runs from hairline to nape and v from the right ear over the crown to the left."""
    u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float));s=np.sign(v);k=np.clip(abs(v),0,1)
    keys=np.linspace(0,1,8);read=lambda q:np.interp(k,keys,q)
    # Rounded forehead, deep temple recess, then the sideburn in front of the ear. Heights are traced.
    front=(read([0,.62,1.20,1.66,2.02,2.28,2.44,2.50]),at(read([-.012,-.008,.010,.050,.130,.235,.335,.400])),read([-3.0,-2.9,-2.6,-2.15,-1.65,-1.15,-.75,-.50]))
    one=(read([0,.62,1.22,1.75,2.15,2.42,2.56,2.62]),read([-9.1,-9.05,-8.85,-8.4,-7.75,-6.9,-6.05,-5.45]),read([-.6,-.55,-.45,-.35,-.2,.05,.3,.45]))
    two=(read([0,.6,1.15,1.65,2.02,2.28,2.42,2.48]),read([-7.3,-7.2,-6.9,-6.4,-5.8,-5.1,-4.5,-4.05]),read([3.2,3.15,3.0,2.75,2.45,2.05,1.65,1.35]))
    back=(read([0,.34,.68,1.02,1.34,1.62,1.86,2.0]),read([-2.55,-2.55,-2.58,-2.64,-2.72,-2.84,-3.0,-3.15]),read([2.75,2.72,2.65,2.5,2.3,2.05,1.7,1.35]))
    p=np.stack([unit(put([s*x,y,z])-CENTER) for x,y,z in (front,one,two,back)])
    t=np.clip(u,0,1)*3;i=np.minimum(t.astype(int),2);f=(t-i)[...,None]
    m=np.stack([p[1]-p[0],(p[2]-p[0])*.5,(p[3]-p[1])*.5,p[3]-p[2]])
    pick=lambda q,j:np.take_along_axis(q,j[None,...,None].repeat(3,-1),0)[0]
    a,b,ma,mb=pick(p,i),pick(p,i+1),pick(m,i),pick(m,i+1)
    return unit(a*(1-f)**2*(1+2*f)+b*f*f*(3-2*f)+f*(1-f)*((1-f)*ma-f*mb))
def _locks():
    """Hand-spaced lock widths over the head, wide at the crown and finer at the temples."""
    r=np.random.default_rng(26);n=27;c=np.linspace(-1,1,n)
    w=(1.0+.34*r.uniform(-1,1,n))*(1.15-.35*abs(c)**2);e=np.r_[0,w.cumsum()];return 2*e/e[-1]-1
def rhythm(u,q):
    """Phase of the set wave. Bands bend forward at the temples and drift slowly over the crown."""
    return TAU*(4.1*u**.86+.55*abs(q)-.10*q)+.7*sin(2.3*q+.6)+.35*sin(5*q+3*u)
def body_height(u,q):
    """Close coiffure over the scalp: tight at the hairline, fuller behind the crown, with a tucked nape roll."""
    side=1-ease((abs(q)-.72)/.28)*.45
    return .03+(.15*ease(u*4)+.40*exp(-((u-.70)/.17)**2)+.30*exp(-((u-.93)/.09)**2))*side
def fingerwaves():
    # Dark underlayer closes every gap below the locks.
    u,v=np.meshgrid(np.linspace(.085,1,22),np.linspace(-1,1,37))
    yield 'scalp',facing(grid(scalp(comb(u,.985*v),np.interp(u,[.085,.14],[-.03,.035])+.6*body_height(u,v)*ease((u-.085)*12))),CENTER)
    edges=_locks();rows=54
    t=np.r_[np.linspace(0,.10,9)[:-1],np.linspace(.10,1,rows-8)]
    for i in range(len(edges)-1):
        lo,hi=edges[i],edges[i+1];mid=(lo+hi)/2;wid=hi-lo;k=sin(2.4*i+.6)
        g=np.array([-.06,.05,.22,.46,.72,.93,1.06]);U,G=np.meshgrid(t,g,indexing='ij')
        q=lo+wid*G;ph=rhythm(U,q)
        # The strands swing in S-curves. Neighbours share the phase, so the swathe reads as one surface.
        grow=ease(U*9);amp=(.052-.018*abs(mid))*grow*(1-.45*ease((U-.8)/.2))
        across=q+amp*sin(ph)+.010*k*sin(TAU*1.7*U+i)*grow
        # Locks taper to fine points at the hairline and at the tucked end.
        taper=np.interp(U,[0,.04,.10,.95,1],[.92,.96,1,1,.80]);across=across+(mid-q)*(1-taper)
        rise=body_height(U,mid)+grow*(.075+.115*(.5+.5*sin(ph-.9))**1.5)*(1+.18*k)
        # One edge tucks under its neighbour. The other keeps a clean lip.
        shape=np.interp(g,[-.06,.05,.22,.46,.72,.93,1.06],[-.9,-.10,.55,1,.92,.45,-.75])[None]
        lift=rise+(.030+.055*grow)*(shape-.4)*(.75+.25*cos(ph))
        lift=np.interp(U,[0,.02,.12],[-.035,.012,1])*np.where(U<.12,abs(lift),1)*1.0+np.where(U<.12,0,lift-1)
        P=scalp(comb(U,np.clip(across,-1.03,1.03)),lift)
        m=facing(grid(P),CENTER);v=m.vertices
        # Column: strands of one of four lock textures. Row: light by position on the wave.
        lit=np.clip(.10+.80*(.5+.5*sin(ph-.35))**1.2+.05*k,0,1)*np.clip(1.12-.28*U,0,1)
        v[:,3]=((i%4)+.02+.96*np.clip((G-g[0])/(g[-1]-g[0]),0,1)).ravel()/4;v[:,4]=np.clip(lit,0,1).ravel()
        w=len(g);cut=10
        root=patch(m,w,rows=slice(0,cut+1));root.vertices[:,4]=np.clip(U[:cut+1]/t[cut],0,1).ravel()
        yield 'curl',root
        yield 'wave',patch(m,w,rows=slice(cut,None))
def babyhairs():
    """Two set temple curls and short edge strands. Flat, tapered, and rooted under the first wave."""
    def strand(points,width,n,k=0):
        # A low ribbon on the skin: three combed ridges, tapered at both ends.
        q=path(points,n);d=unit(np.gradient(q,axis=0));side=np.column_stack((-d[:,1],d[:,0]))
        w=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(width)),width)*1.25;g=np.linspace(-1,1,9)
        x=q[:,:1]+side[:,:1]*w[:,None]*g;y=q[:,1:]+side[:,1:]*w[:,None]*g
        p=brow_point(x,y);up=(1-abs(g)**2.6)*(.80+.20*cos(3*TAU*g/2));p[...,2]-=w[:,None]*.72*up-.012
        m=facing(grid(p),[0,-4,1.5]);v=m.vertices;s=v[:,4].copy()
        v[:,3]=(k%4+.02+.96*v[:,3])/4;v[:,4]=np.clip(.56+.40*sin(pi*s)**.6*(.70+.30*sin(8*s+k)),0,1)
        yield 'wave',m
    def curl(x,t0,r,turns,start,hand,lead,width,k):
        """A lead-in strand that winds into a flat spiral."""
        z=np.linspace(0,1,22);a=start+hand*TAU*turns*z;rr=r*(1-.78*z**.9)
        q=np.column_stack((F*(x+rr*cos(a)),at(t0+rr*.92*sin(a))))
        lead=np.column_stack((F*np.array(lead)[:,0],at(np.array(lead)[:,1])))
        yield from strand(np.vstack((lead,q)),np.array(width),46,k)
    # The large curl sits at the wearer's left temple, the smaller one lower on the right.
    yield from curl(.196,.040,.040,1.15,-2.5,1,[(.110,-.075),(.135,-.040),(.156,-.014)],[.03,.08,.10,.10,.09,.07,.03],0)
    yield from curl(.200,.044,.055,.62,-2.2,1,[(.085,-.072),(.112,-.034)],[.03,.07,.085,.07,.05,.006],1)
    yield from curl(-.243,.098,.034,1.05,-.7,-1,[(-.215,-.035),(-.226,.005),(-.232,.040)],[.05,.095,.105,.095,.08,.06,.03],2)
    yield from curl(-.160,.012,.028,.75,-.6,-1,[(-.100,-.072),(-.122,-.040)],[.04,.08,.085,.07,.045,.006],3)
    for s in (-1,1):
        for i,(x,t0,l,b) in enumerate(((.306,.150,.070,.016),(.334,.232,.075,.018),(.350,.312,.070,.014))):
            z=np.linspace(0,1,7);px=x+.022-(.022+b)*sin(2.3*z)+.003*s;py=t0-.030+l*z
            yield from strand(np.column_stack((F*s*px,at(py))),[.03,.06,.055,.035,.005],16,i)
parts=dict(face=face,head=head,neck=neck,lining=lining,shoulder=shoulder,forearm=forearm,fingerwaves=fingerwaves,babyhairs=babyhairs)
