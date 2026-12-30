"""The vampire queen, built on the Scarlet Regent (regent.py, royal.py): the same figure, stitches and gold, another cut.

Hair laid in two level wings, a wide standing collar with drawn-out points, bladed shoulders, a pointed bodice, long sleeves with hanging panels,
a slender skirt in long folds and a ceremonial train. The train is a flat pattern (x across, v along) that `Train.at` lays down her back and over the
ground; everything sewn on it asks that function for its place, and so does the cloth of the game (Train.java)."""
import json
from pathlib import Path
from .tailor import *
from . import regent as R
from .royal import onto,trim,woven,gem,pearl,pearls,spray,deeper,lengths,degrees_,facing_
from .atelier import onhead
from .modern import armat,sleeve_,lit,cord_,piece,outwards
from .styles import line,at
from . import tresses as T

# ---------------------------------------------------------------- textiles
def textile(kind,color='#c39a49',res=504,deep='#64471a',lit='#ebcf87',accent='#140a0f',petal='#c39a49',shadow=None,seed=0):
    """Her own needlework: thorn, crescent and the ribs of a wing instead of lilies. Drawn with the tools of needle.py."""
    from .needle import relief,Thread,grainy,rgb,cutout
    y,x=np.mgrid[:res,:res]/res;_,grain=grainy(res,900+seed)
    def out(img,alpha=255):return np.dstack((img,np.full_like(x,alpha))).clip(0,255).astype('uint8')
    def moon(t,u,v,r,turn=0.,w=.24):a=np.linspace(-2.2,2.2,21);t.stroke(np.c_[u+r*sin(a+turn),v+r*cos(a+turn)],[.02,w*r*.6,w*r,w*r*.6,.02])
    def thorn(t,u,v,a,l,w=.09):t.stroke([[u,v],[u+l*.55*cos(a+.18),v+l*.55*sin(a+.18)],[u+l*cos(a),v+l*sin(a)]],[w,w*.8,.01])
    def wing(t,u,v,s,up=1,ribs=((-.10,1.),(.32,1.08),(.72,1.02),(1.12,.80))):
        """Two wings open from one point, each of four ribs with a web between them."""
        for d in(-1,1):
            tip=[]
            for a,l in ribs:
                b=pi/2*up-d*up*(a+.28);e=[u+s*l*cos(b),v+s*l*sin(b)];m=[u+s*l*.5*cos(b-.16*d*up),v+s*l*.5*sin(b-.16*d*up)];t.stroke([[u,v],m,e],[.10*s**.5,.085*s**.5,.015]);tip.append(e)
            for p,q in zip(tip,tip[1:]):c=[(p[0]+q[0])/2*.76+u*.24,(p[1]+q[1])/2*.76+v*.24];t.stroke([p,c,q],[.02,.07*s**.5,.02])
    if kind=='vq_thorn_vine':
        # A thorned stem in waves, a crescent in each bend.
        W,H=12.,4.;t=Thread(res,W,H,23+seed);q=np.linspace(-1,13,57);t.stroke(np.c_[q,2+.80*sin(TAU*q/6)],[.105]*2)
        for k in range(-1,6):
            f=1 if k%2 else -1;c=1.5+3*k;moon(t,c,2+f*.28,.56,pi*(f<0),.26);t.dot(c,2+f*.20,.15,'light')
            for d in(-1,1):t.scroll(c+d*1.05,2-f*.10,(pi/2 if f>0 else -pi/2)-d*f*.25,1.75,-d*f*1.75,.095,1);thorn(t,c+d*.75,2-f*.62,-f*pi/2+d*.7,.66,.10)
            thorn(t,c,2-f*.80,-f*pi/2,.98,.12);t.dot(c+1.5,2+f*1.2,.12,'silver');t.dot(c+1.5,2-f*1.2,.12,'silver')
        m=np.clip(t.silver,0,1);return relief(m,m>.40,out,color,deep,lit,t.light,grain)
    if kind=='vq_wing_vine':
        # Spires and open wings that grow from a border into plain cloth. y = 0 is the border.
        W,H=12.,6.;t=Thread(res,W,H,29+seed)
        for k in range(-1,5):
            c=1.5+3*k
            if k%2:
                t.stroke([[c,-.1],[c,1.2],[c,2.6]],[.13,.11,.09]);wing(t,c,2.35,1.45);t.stroke([[c,2.5],[c,4.2],[c,5.75]],[.10,.13,.01]);moon(t,c,4.25,.40,0,.30);t.dot(c,4.18,.14,'light');t.dot(c,2.35,.17,'light')
                for d in(-1,1):t.scroll(c,.55,(pi/2-d*.75),2.5,-d*1.35,.11,0);thorn(t,c+d*.08,1.55,pi/2-d*.95,.80,.10)
            else:
                t.stroke([[c,-.1],[c,1.6],[c,3.7]],[.11,.10,.01]);moon(t,c,1.75,.46,pi,.28);t.dot(c,1.75,.17,'light')
                for d in(-1,1):t.scroll(c+d*.1,.35,(pi/2-d*1.05),1.65,-d*1.2,.09,0);thorn(t,c+d*.05,2.3,pi/2-d*.55,.85,.09)
        m=np.clip(t.silver,0,1);return relief(m[::-1],m[::-1]>.40,out,color,deep,lit,t.light[::-1],grain[::-1])[::-1]
    if kind=='vq_band':
        # An embroidered band between two cords, on black satin: small wings, garnet eyes, thorns.
        W,H=12.,2.3;t=Thread(res,W,H,31+seed)
        for k in range(-1,5):
            c=3*k;t.crystal(c,1.15,.30);t.dot(c,1.15,.15,'light');moon(t,c+1.5,1.15 +(.12 if k%2 else -.12),.46,0 if k%2 else pi,.30)
            for d in(-1,1):
                for e in(-1,1):t.stroke([[c+d*.25,1.15+e*.08],[c+d*.62,1.15+e*.50],[c+d*1.08,1.15+e*.62]],[.08,.10,.01])
                t.stroke([[c+d*.35,1.15],[c+d*.75,1.15],[c+d*1.02,1.15]],[.07,.06,.01])
        v=y*H;cord=bell(v-.15,.11)+bell(v-H+.15,.11);m=np.clip(np.maximum(t.silver,cord),0,1);ground=rgb(accent)*(.94+.08*cos(TAU*70*(x+y))+.03*grain)[...,None];im=relief(m,m>.40,out,color,deep,lit,t.light,grain)[...,:3].astype(float);rim=np.clip(np.roll(m,(3,2),(0,1))-m,0,1)
        eye=np.clip(1.35-np.hypot(((x*W+1.5)%3)-1.5,(v-1.15)*.8)/.20,0,1)[...,None];im=np.where((m>.40)[...,None],im,ground*(1-.45*rim)[...,None]);return out(im*(1-eye)+eye*(rgb('#8f1226')*(.75+.5*(1-y))[...,None]))
    if kind=='vq_lattice_vine':
        # Woven pattern: pointed windows of thorn with a pair of wings in each, half a step apart. Closed in both directions.
        W=H=13.;t=Thread(res,W,H,37+seed)
        for i in range(-1,3):
            for j in range(-1,5):
                cx=6.5*i+3.25*(j%2);cy=3.25*j;wing(t,cx,cy+.75,1.05,-1,((.0,1.),(.55,1.05),(1.1,.85)));t.stroke([[cx,cy+1.5],[cx,cy],[cx,cy-1.25]],[.03,.11,.02]);t.dot(cx,cy-1.75,.13,'silver')
                for d in(-1,1):q=np.linspace(0,1,9);t.stroke(np.c_[cx+d*(3.25*(q-.17*sin(TAU*q))),cy-3.25+3.25*q][1:-1],[.05,.085,.05]);thorn(t,cx+d*1.15,cy-2.2,pi/2-d*.9,.75,.085);thorn(t,cx+d*2.1,cy-1.15,-pi/2+d*.6,.62,.075)
        return cutout(t,color,petal,lit,.18)
    if kind=='vq_device_vine':
        from .carmilla.needle import emblem
        import numpy as n
        p=emblem(1008).astype(float);a=p[...,3:]/255;q=(p[...,:3]*a).reshape(504,2,504,2,3).sum((1,3))/n.maximum(a.reshape(504,2,504,2,1).sum((1,3)),1e-3);b=a.reshape(504,2,504,2).mean((1,3));return n.dstack((q,n.where(b>.38,255,0))).clip(0,255).astype('uint8')[:res,:res]
    raise ValueError('Unknown cloth '+kind)

# ---------------------------------------------------------------- hair
WING=np.array([[2.35,-8.10,-2.35],[4.20,-8.85,-1.55],[6.05,-9.10,-.35],[7.75,-9.00,1.05],[9.05,-8.70,2.65],[9.80,-8.35,4.25]])
def wing_(t,b,off=0.,s=1):
    """A place on one of the two level wings of hair. t: from the brow to the tip, b: round it, 0 is outwards, a quarter is up."""
    c=path(WING,121);u=np.linspace(0,1,121);tan=unit(np.gradient(c,axis=0));o=unit(np.stack([.35+0*c[:,0],0*c[:,0],-1+0*c[:,0]],1));o=unit(o-tan*(o*tan).sum(-1,keepdims=True));e=np.cross(tan,o);e=e*np.sign(-e[:,1:2]);t,b,off=np.broadcast_arrays(np.asarray(t,float),np.asarray(b,float),np.asarray(off,float));I=lambda q:np.stack([np.interp(t,u,q[:,i]) for i in range(3)],-1)
    r=np.interp(t,[0,.12,.28,.46,.66,.84,1],[1.05,1.55,1.72,1.62,1.36,1.06,.80]);p=I(c)+I(o)*((r*.92+off)*cos(b))[...,None]+I(e)*((r*.98+off)*sin(b))[...,None];n=I(o)*cos(b)[...,None]+I(e)*sin(b)[...,None];return p*[s,1,1],n*[s,1,1]
# Where the hair of one wing leaves the head: a closed line from the parting over the brow, the temple and the ear to the crown. First its angle round the wing.
ROOT=np.array([[-25,.06,-5.66,-4.35],[-44,1.30,-5.98,-4.25],[-62,2.75,-5.72,-3.9],[-84,4.05,-4.88,-2.7],[-112,4.42,-5.05,-.2],[-142,4.38,-6.00,2.2],[-172,3.90,-7.40,3.3],[-206,2.70,-8.75,2.9],[-240,1.10,-9.25,2.0],[-270,.06,-9.30,.6],[-300,.06,-9.15,-1.6],[-325,.06,-8.30,-3.6],[-352,.06,-7.00,-4.25],[-385,.06,-5.66,-4.35]],float)
def sculpted(s,flutes=26,per=6,off=0.):
    """The hair of one side as one carved form: it is drawn from the parting and the temple into the wing, and its fine strands run without a break from the skin to the gold at the end."""
    cols=flutes*per+1;b=np.radians(np.linspace(-25,-385,cols));ring=np.stack([np.interp(-np.degrees(b),-ROOT[:,0],ROOT[:,i]) for i in(1,2,3)],1);loop=np.vstack([ring[-9:-1],ring,ring[1:9]]);soft=sum(np.roll(loop,k,0) for k in(-3,-2,-1,0,1,2,3))/7;ring=soft[8:-8];ring[:,0]-=.32*ease((.9-ring[:,0])/.9);rows=[]
    first=wing_(.13,b,0)[0]
    for g in np.linspace(0,1,13)[:-1]:
        flat=ring*(1-g)+first*g;w=ease(g)**1.6;rows.append(onhead(flat,(.02+.55*g**1.3+.95*ease((-7.6-flat[:,1])/1.5)*(1-.5*g))[:,None])*(1-w)+flat*w)
    for t in np.linspace(.13,.99,24):rows.append(wing_(t,b,0)[0])
    p=np.array(rows);p[:,-1]=p[:,0];n=normals(p,True);k=np.linspace(0,1,len(p))[:,None];n=n*np.sign((n[14:]*(p[14:]-p[14:].mean(1,keepdims=True))).sum())
    # A flute is round on its back and meets its neighbour in a sharp groove. All of them wind a little on their way.
    q=np.linspace(0,flutes,cols)[None];h=abs(sin(pi*q))**.62*(.62+.38*abs(sin(pi*q/3.25+.6)));amp=np.interp(k,[0,.10,.35,.70,1],[.05,.10,.15,.13,.08]);p=p+n*(amp*(h-.35)+off)[...,None];m=normals(p,True);m=m*np.sign((m*n).sum());side=np.array([s,1.,1.]);p=p*side;m=m*side
    v=np.stack([T.gloss(p[:,i],m[:,i],'head') for i in range(cols)],1);v=np.clip(v+.11*(1-h),.02,.98);u=np.where((q%1==0)&(q>0),1.,q%1);u=.08+.84*abs((q%2)-1);return piece(p,m,np.broadcast_to(u,v.shape),v)
def crown():
    """Crimson hair combed back from the brow in two carved forms that turn outwards into level wings and run back beside the head."""
    yield T.cap(1,-.06,0,brow=.2)
    for s in(-1,1):yield T.tone(sculpted(s),0)
    for i,x in enumerate((-2.5,-1.5,-.5,.5,1.5,2.5)):yield T.hug([[x*1.05,-9.2,.2],[x*1.05,-9.25,1.6],[x*.95,-8.5,3.3],[x*.62,-6.4,4.4],[x*.35,-4.7,4.6]],.98,i%2,.26-.06*(i%2),30,start=-.05,sink=.35)
    for s in(-1,1):
        for i,(a,y,w) in enumerate(((122,-2.6,.92),(142,-1.2,.86))):
            b=np.radians(a);yield T.hug([[4.5*sin(b)*s,y,.25-4.4*cos(b)],[s*4.4,y-.9-.25*i,.9+.55*i],[s*3.5,y*.6-2.2,3.6],[s*1.3,-3.9,4.75]],w,i%2,.20,26,start=.0,sink=.3)
def knot_():
    """A flat coil at the back of the head, where the drawn hair meets."""
    for r,w,t,ph in((1.62,.62,0,0.),(1.02,.58,1,1.4),(.45,.52,0,2.6)):
        b=np.linspace(0,TAU*1.06,44)+ph;o=np.stack([cos(b),sin(b),0*b],1);q=np.array([0,-4.55,4.95+.42*(1.6-r)])+o*np.array([r*1.12,r*.92,0])+np.array([0,0,1.])*(.10*cos(3*b))[:,None];yield T.strand(q,np.array([.4,1,1.05,1,.4])*w,t,.62,8,out=unit(o*.45+[0,0,1.]),shine='wind')
def falls():
    """Two smooth lengths of hair hang straight before each shoulder, held together by a cast gold sleeve."""
    for s in(-1,1):
        for x,z,y1,w,t in((4.52,-1.85,7.2,.84,0),(4.34,-2.40,9.6,.78,1)):
            y=np.linspace(-6.4,y1,15);X=x+.42*ease((y+6)/5)-.35*ease((y-2)/6);Z=z-.35*ease((y+1)/5)-1.15*ease((y-.5)/3.2);q=np.stack([s*X,y,Z],1);yield T.strand(T.even(path(q,72),3),np.array([.10,.55,.86,.98,1.02,1.04,1.04,1.02,.96,.80,.48,.02])*w,t,.50,9,out=(s*.55,0,-1.),twist=.12*s)
        a=np.linspace(0,TAU,25)[None];h=np.linspace(0,1,9)[:,None];c=np.array([s*4.86,1.25,-2.94]);r=1+.14*abs(sin(3*pi*h))-.10*bell(h-.5,.7);p=c+np.stack(np.broadcast_arrays(1.02*r*cos(a),1.30*h+0*a,.98*r*sin(a)),-1);yield 'metal',piece(p,outwards(p,True,(c[0],c[2])),a/TAU*.98+.01,np.clip(.52-.10*cos(6*pi*h)-.22*sin(a),.05,.97))
def ears(tilt=.95):
    """Slender pointed ears. They follow the skin of her face."""
    for s in(-1,1):
        k=np.linspace(0,1,13);c=np.array([[4.02,-2.45,-.10],[4.14,-3.05,-.05],[4.26,-3.75,.20],[4.48,-4.45,.70],[4.80,-5.10,1.35]]);c=path(c,13);w=np.interp(k,[0,.2,.45,.7,.9,1],[.26,.52,.60,.42,.17,.01]);d=np.interp(k,[0,.3,.7,1],[.20,.26,.18,.01]);tan=unit(np.gradient(c,axis=0));e=unit(np.array([.35,0,1.])-tan*(tan@np.array([.35,0,1.]))[:,None]);o=np.cross(e,tan);o=o*np.sign(o[:,:1]);a=np.linspace(0,TAU,15)
        # A rolled rim and a hollow in front of it.
        p=c[:,None]+e[:,None]*(w[:,None]*cos(a))[...,None]+o[:,None]*(d[:,None]*(sin(a)-.95*np.maximum(0,sin(a))**3*(abs(cos(a))<.72)))[...,None];n=normals(p,True);n=n*np.sign((n*(p-c[:,None])).sum());shadow=np.where(sin(a)>.2,.30,.62);yield 'ear',piece(p*[s,1,1],n*[s,1,1],a[None]/TAU*.98+.01,np.broadcast_to(shadow,p.shape[:2]))

# ---------------------------------------------------------------- headdress
def ferrule(s,t0,t1,ribs,r=.10):
    """A cast gold sleeve round a wing of hair, ribbed along its length, between two rolled edges."""
    a=np.linspace(0,TAU,ribs*10+1)[None];k=np.linspace(0,1,11)[:,None];rib=np.clip(1.6*cos(ribs*a)+.5,0,1)*np.clip(5*np.minimum(k,1-k)-.25,0,1);q,m=wing_(t0+(t1-t0)*k,a,HAIR+r+.26*rib,s);yield 'bronze' if False else 'metal',piece(q,m,a/TAU*.98+.01,np.clip(.10+.42*rib-.14*m[...,1],.04,.92))
    for t in(t0,t1):yield 'metal',uv(tube(wing_(t,a[0],HAIR+r+.05,s)[0],.13,7,closed=True),None,(.5,.98))
def finial(s):
    """The end of a wing: a closed cap of gold that runs out backwards in one long point."""
    a=np.linspace(0,TAU,37)[None];k=np.linspace(0,1,13)[:,None];c0=wing_(1.,0,-9,s)[0]*0+WING[-1]*[s,1,1];q,m=wing_(1.,a[0],0,s);c=q.mean(0);d=unit(np.array([.42*s,.20,1.]));e=unit(q-c);r=np.linalg.norm(q-c,axis=1).mean()+HAIR+.10;R_=r*(1-k**1.9)**.75*(1-.45*k);p=c+e[None]*R_[...,None]+d*(3.1*k**1.25)[...,None];n=outwards_(p,c+d*(3.1*k[:,0]**1.25)[:,None]);yield 'metal',piece(p,n,a/TAU*.98+.01,np.clip(.56-.30*n[...,1]-.18*k,.05,.97))
def outwards_(p,c):n=normals(p,True);return n*np.sign((n*(p-np.asarray(c)[:,None])).sum())
def headdress():
    """A gold diadem that follows the hairline to a point above the brow, and ribbed sleeves and points of gold that hold both wings of hair."""
    x=np.linspace(-1,1,41);v=np.stack([4.42*np.sign(x)*abs(sin(1.35*x))/sin(1.35),-5.42-1.02*abs(x)**.75-.50*abs(x)**3,-4.42+2.75*abs(x)**2.6],1);yield cord_(v,'metal',.075,6);yield drop([0,-4.98,-4.52],.17,'stone')
    g=np.array([0,-6.10,-4.62]);o=unit(np.array([0,-.30,-1.]));e,d,o=frame(o);yield from jewel(g+o*.10,o,.36,'metal','stone',(1,1.5))
    for s in(-1,1):
        for a,l,w,z in((-.18,2.6,.52,0.),(-.62,1.85,.46,.08),(-1.10,1.45,.40,.13)):
            k=np.linspace(0,1,9);A=a-.30*k**1.3;x=.30+l*k;q=np.stack([s*x*cos(A),x*sin(A)],1);c=g+e*q[:,:1]*np.sign(e[0])+d*q[:,1:]-o*(.10+.085*(l*k)**1.55)[:,None]+o*z;yield from blade(c,o,w*np.interp(k,[0,.25,.6,1],[.35,1,.75,.02])*.5)
        yield from ferrule(s,.36,.47,10);yield from ferrule(s,.86,.99,9,.12);yield from finial(s)
    for s in(-1,1):k=np.linspace(0,1,9);c=np.array([0,-4.55,5.95])+np.stack([s*(.35+2.35*k),-.55*k-.25*k**2,-.55*k**2],1);yield from blade(c,(0,0,1.),.26*np.interp(k,[0,.3,1],[.6,1,.03]))
    yield from jewel(np.array([0,-4.55,6.05]),(0,0,1.),.34,'metal','stone',(1,1.2))
HAIR=.36
def boss(c,out,r=.72):
    """A round cast boss with a garnet, where parts of the dress are joined."""
    e,d,o=frame(unit(np.asarray(out,float)));a=np.linspace(0,TAU,37)[None];g=[0,.18,.42,.62,.82,1];z=np.linspace(0,1,19)[:,None];q=c+e*(r*np.interp(z,g,[1,1.03,.84,.70,.46,.30])*cos(a))[...,None]+d*(r*np.interp(z,g,[1,1.03,.84,.70,.46,.30])*sin(a))[...,None]+o*(r*np.interp(z,g,[-.5,.06,.12,.34,.40,.28])+0*a)[...,None];yield 'metal',piece(q,outwards_(q,np.broadcast_to(c-o,(19,3))),a/TAU*.98+.01,np.clip(np.interp(z,g,[.05,.85,.25,.9,.6,.2])+.10*sin(a),.05,.97));yield from jewel(c+o*r*.30,o,r*.40,'metal','stone',(1,1.0))
def blade(c,out,w,mat='metal'):
    """A cast leaf with a ridge. c: its middle line, out: where its face looks, w: half width along it."""
    c=np.asarray(c,float);n=len(c);tan=unit(np.gradient(c,axis=0));o=np.broadcast_to(np.asarray(out,float),c.shape);o=unit(o-tan*(o*tan).sum(-1,keepdims=True));e=np.cross(tan,o);w=np.broadcast_to(w,n);a=np.array([-1,-.5,0,.5,1,.0,-1]);z=np.array([0,.20,.46,.20,0,-.20,0]);p=c[:,None]+e[:,None]*(w[:,None]*a)[...,None]+o[:,None]*(w[:,None]*z)[...,None]
    m=grid(p,True)
    if (m.vertices[:,5:]*(p-c[:,None]-o[:,None]*.05*w[:,None,None]).reshape(-1,3)).sum()<0:m=grid(p,True,True)
    m.vertices[:,3]=np.tile(np.array([.08,.30,.50,.62,.85,.95,.99]),n);m.vertices[:,4]=np.repeat(np.linspace(.1,.9,n),7);yield mat,m

# ---------------------------------------------------------------- collar
RIBS=np.array([.150,.205,.262,.322,.385,.4425,.5,.5575,.615,.678,.738,.795,.850])
def fan(turn,k,off=0.):
    """The collar: from the shoulders it swings out wide to both sides, and stands behind the head. k: from its foot to its edge."""
    turn,k,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(k,float),np.asarray(off,float));g=[0,.25,.6,1.];b=TAU*turn;side=abs(sin(b));back=np.clip(-cos(b),0,1);w,d,h=[np.interp(k,g,q) for q in([3.55,5.20,8.40,12.3],[2.55,3.95,5.95,7.70],[1.05,.65,-1.15,-4.45])]
    m=ease((abs(((turn+.5)%1)-.5)-.140)/.15);near=.40+.60*m;w=3.45+(w-3.45)*near;d=2.50+(d-2.50)*near;h=1.02+(h-1.02)*(.30+.70*m)*(1-.16*back**3);n=np.stack([sin(b),0*b,-cos(b)],-1);u=np.array([0,-1.,0]);z=-d*np.sign(cos(b))*abs(cos(b))**.86
    return np.stack([w*np.sign(sin(b))*side**.80,h,z+1.1*k**2*side**2],-1)+(-n*np.interp(k,g,[0,.35,.75,1.])[...,None]+u*.5)*off[...,None]
def collarsheet(per=10,rows=13):
    N=len(RIBS)-1;c=N*per+1;s=np.linspace(0,N,c);t=np.interp(s,np.arange(N+1),RIBS)[None];f=(s%1)[None];k=np.linspace(0,1,rows)[:,None];hang=4*f*(1-f);long=np.interp(abs(s-N/2)/(N/2),[0,.3,.62,.84,1],[1.02,.98,1.10,.98,.80])[None]
    # Between two ribs the edge is drawn in, so each rib ends in a point.
    e=long*(1-.075*hang**.80);p=fan(t,k*e,.10*k*(.5-hang));n=normals(p,False);return p,n*np.sign((n*-(p*[1,0,1])).sum()),N,per
def collar():
    """Ivory silk within, crimson velvet and embroidery without, on gold ribs that run out in points."""
    p,n,N,per=collarsheet();k=np.linspace(0,1,len(p))[:,None];s=np.linspace(0,N,p.shape[1])[None];f=s%1;hang=4*f*(1-f);yield 'ivory',piece(p,n,np.linspace(.01,.99,p.shape[1])[None],np.clip(.40+.36*hang**.7+.14*k,0,.97));q=p-n*(.10*np.minimum(1,.3+k))[...,None];yield 'velvet',piece(q,-n,np.linspace(.01,.99,p.shape[1])[None],np.clip(.34+.34*hang**.7+.10*k,.05,.95))
    yield cord_(p[-1]-n[-1]*.05,'metal',.125,7);yield cord_(p[0]+[0,.02,0],'metal',.085,6)
    for j in(0,-1):yield cord_(p[:,j]-n[:,j]*.05,'metal',.065,5)
    for j in(0,-1):yield from boss(p[len(p)//2,j]-n[len(p)//2,j]*.05,unit(p[len(p)//2,j]*[.5,0,1.]+[0,-1.2,0]),.66)
    for i in range(1,N):
        j=min(p.shape[1]-1,i*per);o=n[:,j]
        for g in(1,-1):yield cord_(p[:,j]+o*(.03 if g>0 else -.13),'metal',np.linspace(.060,.034,len(p)),5) if False else ('metal',uv(tube(p[:,j]+o*(.03 if g>0 else -.13),np.linspace(.070,.040,len(p)),5),None,(.45,.95)))
        up=unit(p[-1,j]-p[-3,j]);a=np.linspace(0,1,7);z=(.62 if 0<i<N else .45);c=p[-1,j]-o[-1]*.05+up*(a*z-.22)[:,None]
        for g in(1,-1):yield from blade(c+o[-1]*.05*g,o[-1]*g,np.interp(a,[0,.3,1],[.08,.21,.01]))
        yield from gem(p[-1,j]-up*.12+o[-1]*.06,o[-1],.085)
def necklace():
    """A heavy gold collar on the bare collarbones: cast plates side by side, longest in the middle, each drawn out to a point, under a rounded bar."""
    def at_(b,y,o):t=np.interp(b,[-pi,0,pi],[-.5,0,.5]);return R.raised(torso(np.array([t]),np.array([y]),o),np.array([y]))[0]
    top=lambda b:.86+.52*cos(b/2.1)**4;B=np.linspace(-2.35,2.35,57);yield cord_(np.array([at_(b,top(b),.22) for b in B]),'metal',.125,8);yield cord_(np.array([at_(b,top(b)+.24,.20) for b in B]),'metal',.055,5)
    N=25
    for i,b in enumerate(np.linspace(-1.72,1.72,N)):
        m=abs(i-N//2)/(N//2);l=2.15-.95*m**.9;l*=1 if i%2==N//2%2 else .80;w=(.40 if i%2==N//2%2 else .32)*(1-.18*m);k=np.linspace(0,1,9);y=top(b)+.10+l*k;q=np.array([at_(b*(1+.05*z),h,.17+.07*sin(pi*z)) for z,h in zip(k,y)]);o=unit(q[3]*[1,0,1]+[0,-.40,0]);yield from blade(q,o,w*np.interp(k,[0,.10,.62,.80,1],[.92,1,.96,.66,.02]))
        if i%2==N//2%2 and m<.8:c=at_(b,top(b)+.44,.30);yield from gem(c,o,.085)
    c=at_(0,top(0)+.72,.38);o=unit(np.array([0,-.25,-1.]));yield from jewel(c,o,.34,'metal','stone',(1,1.5));yield drop(at_(0,top(0)+2.10,.32),.17,'stone')
def earrings():
    """Long gold points with a garnet drop, hung from the lobe."""
    for s in(-1,1):
        c=np.array([s*4.22,-2.05,-.05]);o=np.array([s,0,-.5]);yield from gem(c,o,.11);k=np.linspace(0,1,9);q=c+np.stack([s*.10*sin(pi*k),.18+1.15*k,0*k],1);yield from blade(q,o,np.interp(k,[0,.35,1],[.05,.20,.02]));yield from blade(q,-o,np.interp(k,[0,.35,1],[.05,.20,.02]));yield drop(q[-1]+[0,.22,0],.15,'stone')

# ---------------------------------------------------------------- bodice
def neckline(turn):
    """Wide off the shoulders. In front it rises over the breast on both sides and dips between them."""
    a=TAU*np.asarray(turn);f=cos(a)>0;return 2.92+.98*bell(sin(a),.20)*f-.26*bell(abs(sin(a))-.52,.24)*f-.10*bell(abs(sin(a))-1,.25)-1.80*ease((.1-cos(a))/1.1)
def onbod(turn,y,off):
    """The torso. Below the waist a long point lies on the skirt."""
    turn,y,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(y,float),np.asarray(off,float));p=torso(turn.ravel(),np.minimum(y,9.9).ravel(),(off+.30*np.clip((y-9.2)/.8,0,1)).ravel()).reshape(turn.shape+(3,));low=np.maximum(0,y-9.9);p[...,1]+=low;p[...,2]-=.30*low;return p
def halfwide(y):return np.interp(y,[2.4,4.,6.,8.,10.,11.6],[.072,.060,.043,.027,.013,.002])
def inner(y):
    """The seam between crimson and black: a long curve from under the arm to the point."""
    return np.interp(y,[1.9,3.2,5.,7.,8.6,9.8,11.],[.158,.140,.112,.082,.060,.040,.014])
SEAMS=((.030,.010),(.098,.030),(.170,.062))
def seam(i,y,low=11.4):
    """A line of the bodice from the neckline to the point in front: it curves round the breast, runs close at the waist and meets the others below."""
    k=np.clip((np.asarray(y,float)-2.5)/(low-2.5),0,1);a,b=SEAMS[i];return (a+(b-a)*ease(k*1.25))*(1-.80*ease((k-.55)/.45))
def bodice():
    """A cuirass of crimson satin. Black panels let into its sides make the waist slender, ribs of gold lie on its seams like the frame of a vault, and a heavy gold edge carries the neckline."""
    yield from deeper(corset(neckline,'ruby',1.75,shaded=panels(.56,((.030,.012),(.098,.040),(.300,.340),(.385,.440)),.24,.24)),('ruby',),1.25,.52,.03);t=np.linspace(0,1,97);yield 'metal',uv(tube(onbod(t,neckline(t)-.02,.20),.135,8),None,(.40,.98))
    for s in(-1,1):
        y=np.linspace(0,1,27)[:,None];k=np.linspace(0,1,9)[None];a0=np.interp(y,[0,.35,.7,1],[.175,.150,.105,.062]);a1=np.interp(y,[0,.35,.7,1],[.268,.246,.232,.150]);a=a0+(a1-a0)*k;Y=neckline(a)+.05+(np.interp(k,[0,1],[10.7,9.8])-neckline(a)-.05)*y;p=onbod(s*a,Y,.23);yield lit(p,'dark',.50+.22*cos(pi*(k-.35)))
        for j,r in((0,.085),(-1,.060)):yield cord_(p[:,j]+unit(p[:,j]*[1,0,1])*.03,'metal',r,6)
        # The frame: ribs that spring from the point, part over the waist and end in blades at the neckline.
        for i in(0,1):
            z=np.linspace(0,1,25);t=s*seam(i,neckline(seam(i,2.7))+.0+(11.2-neckline(seam(i,2.7)))*z);h=neckline(seam(i,2.7))+(11.2-neckline(seam(i,2.7)))*z;yield 'metal',uv(tube(onbod(t,h,.185),np.interp(z,[0,.12,.6,1],[.10,.085,.060,.040]),6),None,(.45,.95))
        for y0,y1,w in((4.3,6.4,.21),(5.9,7.9,.18),(7.4,9.2,.15)):g=np.linspace(0,1,13);h=y0+(y1-y0)*g**1.3;b0=np.interp((h-2.6)/8,[0,.35,.7,1],[.175,.150,.105,.062]);b=np.interp((h-2.6)/8,[0,.35,.7,1],[.268,.246,.232,.150]);q=onbod(s*(b+(b0-b)*g),h,.275);yield from blade(q,outwards(np.stack([q,q+[0,.1,0]]))[0],w*np.interp(g,[0,.2,.6,1],[.25,1,.7,.05]))
def closing():
    """No lacing: a spine of gold runs down her back, blade over blade, each a little smaller."""
    for i,h in enumerate(np.linspace(2.9,8.6,7)):
        z=1-.07*i;k=np.linspace(0,1,8);o=unit(onbod(.5,h,.3)*[1,0,1]);yield from blade(onbod(.5+0*k,h-.45+1.45*z*k,.24+.05*sin(pi*k)),o,.26*z*np.interp(k,[0,.25,.6,1],[.4,1,.65,.02]))
        for s in(-1,1):yield from blade(onbod(.5+s*(.008+.075*z*k),h-.10+.0*k-.75*z*k**1.6,.215),o,.13*z*np.interp(k,[0,.3,1],[.9,1,.02]))
def insert():
    """The ivory breastpiece: one narrow tongue of silk between two ribs, from the neckline to the point."""
    y=np.linspace(0,1,37)[:,None];k=np.linspace(-1,1,13)[None];top=float(neckline(0.));Y=top-.04+(11.0-top)*y;t=np.maximum(.0015,seam(0,Y))*k;p=onbod(t,np.maximum(Y,neckline(t)-.02),.215+.05*(1-k*k));yield lit(p,'ivory',.72-.22*k*k-.10*y,n=outwards(p))
def waistpiece():
    """The girdle: a cartouche of gold where all lines of the bodice meet, with broad wings that lie along both hips and hold the gown."""
    c=onbod(0.,10.55,.42);o=unit(np.array([0,-.10,-1.]));e,d,o=frame(o);e=e*np.sign(e[0]);yield from jewel(c+o*.12,o,.46,'metal','stone',(1,1.45));k=np.linspace(0,1,17)
    for s in(-1,1):
        for y0,y1,l,w in((9.95,9.15,.215,.42),(10.45,10.05,.165,.38),(10.95,11.15,.105,.32)):t=s*(.018+l*k);h=y0+(y1-y0)*k**1.2+.30*sin(pi*k);q=onbod(t,h,.36+.06*sin(pi*k));yield from blade(q,outwards(np.stack([q,q+[0,.1,0]]))[0],w*np.interp(k,[0,.18,.55,1],[.45,1,.72,.02]))
    k=np.linspace(0,1,9)
    for a,l,w in((pi/2,2.3,.34),(pi/2-.50,1.45,.24),(pi/2+.50,1.45,.24)):q=c+(e*cos(a)+d*sin(a))*(.35+l*k)[:,None]+o*(.06*sin(pi*k)-.10*k)[:,None];yield from blade(q,o,w*np.interp(k,[0,.3,1],[.55,1,.01]))
# ---------------------------------------------------------------- skirt
class Slender(R.Court):
    """A tall narrow skirt: close over the hips, long lines in front, all its fullness behind."""
    LONG=3.5
G=Slender([[9.0,3.20,2.24,2.24],[9.7,3.32,2.32,2.44],[10.4,3.62,2.48,2.86],[11.3,3.95,2.66,3.30],[12.4,4.22,2.82,3.72],[13.8,4.34,2.94,4.08],[15.6,4.44,3.06,4.48],[17.8,4.72,3.32,5.10],[19.6,5.20,3.70,5.85],[21.2,6.05,4.32,6.90],[22.6,7.55,5.40,8.40],[23.8,9.30,6.70,10.0]],tail=(1.0,2.6),wide=(.35,.15,.4),slim=(0,0,0))
g_=2
def under(grand=0):
    """The closed ground under all layers. Behind it ends higher, where the train takes over."""
    for k in range(4):
        t=np.linspace(k/4,(k+1)/4,17)[None];low=23.35-2.7*np.clip(-cos(TAU*t),0,1)**2;s=np.linspace(0,1,12)[:,None];yield lit(G.surface(t,8.95+(low-8.95)*s,-.16,g_),'dark',.36+.08*cos(23*TAU*t))
def basesheet(_c={}):
    if not _c:_c[0],_=G.fall(-181,181,9.70,[(-181,20.0),(-155,20.6),(-122,23.4),(0,23.6),(122,23.4),(155,20.6),(181,20.0)],17,.50,.20,229,21,12,g_,(.004,.004),.05,.60,.05,pool=.55,rise=.60)
    return _c[0]
def pointed(c,mid,h0,h1,y1,rows=21,cols=13,gap=.12,top=9.85,tip=.20,swell=0.,lean=0.):
    """A length of cloth over the folds that ends in a point. mid: degrees, h0, h1: half its width in pixels above and below."""
    k=np.linspace(0,1,rows)[:,None];u=np.linspace(-1,1,cols)[None];h=(h0+(h1-h0)*k**.9)*(1-.10*k**6);y=top+(y1-top)*k*(1-tip*abs(u)**1.25*k);r=np.linalg.norm(G.surface((mid+1)/360,y[:,cols//2],.1,g_)-G.surface((mid-1)/360,y[:,cols//2],.1,g_),axis=1)[:,None]/2
    return c.rest(G.surface((mid+lean*k**1.5+u*h/r)/360,y,.10+swell*(1-u*u)*np.minimum(1,4*k),g_),gap,2)
def finished(p,mat,lining='dark',edge='thorn',v=None,wide=(.72,.40,.08),motif=None,cord=.058,scale=2.4):
    """Such a length made up: its cloth, a dark back, a worked border and a gold cord all round its open edge."""
    n=outwards(p);u=np.linspace(-1,1,p.shape[1])[None];k=np.linspace(0,1,len(p))[:,None];yield lit(p,mat,.46+.16*(1-u*u)+.08*cos(5*u)-.06*k if v is None else v,n=n);yield lit(p-n*.07,lining,.42,n=-n)
    rim=np.concatenate([p[:,0],p[-1,1:-1],p[:,-1][::-1]]);yield cord_(rim,'metal',cord,5)
    if edge:
        # The border runs down one side, round the point and up the other.
        c=p.shape[1];rows=[]
        for d in wide:
            x=np.linalg.norm(p[:,1:]-p[:,:-1],axis=2).sum(1);a=np.clip(d/np.maximum(x,.1),0,.49)*(c-1);take=lambda i,j:(p+n*.05)[i,int(j)]*(1-j%1)+(p+n*.05)[i,min(c-1,int(j)+1)]*(j%1);L=[take(i,a[i]) for i in range(1,len(p)-2)];Rr=[take(i,c-1-a[i]) for i in range(1,len(p)-2)];low=onto(p,(d,),.05,n)[0];z=a[-2];low=[low[int(j)]*(1-j%1)+low[min(c-1,int(j)+1)]*(j%1) for j in np.linspace(z,c-1-z,c-2)];rows.append(np.array(L+low+Rr[::-1]))
        q=np.array(rows);m=np.concatenate([n[1:-2,1],n[-2,1:-1],n[1:-2,-2][::-1]]);yield from trim(q,edge,scale,(.02,.98),np.broadcast_to(m,q.shape))
    if motif:
        name,i0,i1=motif;j=p.shape[1]//2;b=slice(j-3,j+4);yield name,piece(p[i0:i1,b]+n[i0:i1,b]*.05,n[i0:i1,b],np.linspace(.255,.495,7)[None],np.linspace(.34,.99,i1-i0)[:,None])
def hem(p,cols=(0,None),band=.95,crest=2.0,width=(3.6,6.0),off=.06):
    """The foot of the gown: an embroidered band between cords, and spires that grow from it into the plain cloth."""
    q=p[:,slice(*cols)];n=facing_(p)[:,slice(*cols)];wide=lambda k,v:np.broadcast_to(v,(k,)+n.shape[1:]);low=onto(q,(band+.05,band/2,.03),(off,off+.02,off+.02),n);yield from trim(low,'band',width[0],(0,1),wide(3,n[-1]));yield cord_(low[0],'metal',.048,4);yield cord_(low[-1],'metal',.060,4)
    if crest:up=onto(q,(band,band+crest*.34,band+crest*.67,band+crest),off-.01,n);yield from trim(up,'crest',width[1],(0,1),wide(4,n[-2]))
def skirt(grand=0):
    """The ground of the gown: black satin in long narrow folds, seen where the crimson opens."""
    p=basesheet();yield from deeper(G.lined(p,'dark','dark',base=.52,up=((.08,.4),),grand=g_),('dark',),1.40,.50,.03);yield cord_(p[-1],'metal',.060,5)
OPEN=(7,24)
def oversheet(_c={}):
    if not _c:
        lo=lambda t:OPEN[0]+(OPEN[1]-OPEN[0])*t**.8;p,_=G.fall(lo,lambda t:360-lo(t),9.70,[(33,23.55),(118,23.5),(142,22.3),(160,19.9),(200,19.9),(218,22.3),(242,23.5),(327,23.55)],13,.78,.40,193,25,5,g_,(.05,.05),.10,.60,.20,pool=.5,rise=.65);c=Cover(G,g_).add(basesheet());_c[0]=shift(p,np.maximum(0,c.at(p,3)+.30-G.land(p,g_))*np.linspace(0,1,len(p))[:,None]**.45)
    return _c[0]
def reverssheet(side,_c={}):
    """The front edge turned back: narrow above, a hand wide at the hem."""
    if side not in _c:
        p=oversheet();e=p[:,0] if side>0 else p[:,-1];c=Cover(G,g_).add(basesheet(),p);k=np.linspace(0,1,len(e));w=.30+1.55*k**1.2;t=np.linspace(0,1,9);a=side*(OPEN[0]+(OPEN[1]-OPEN[0])*k**.8)/360;r=np.linalg.norm(G.surface(a+.01,e[:,1],.1,g_)-G.surface(a-.01,e[:,1],.1,g_),axis=1)/.02;rows=[c.rest(G.surface(a+side*w*z/r,np.minimum(e[:,1]-.30*w*z,23.5),.1,g_),.08+.20*sin(pi*min(1,z*1.2))**.7,2) for z in t];rows[0]=e;_c[side]=np.array(rows).transpose(1,0,2)
    return _c[side]
def ground(_c={}):
    if not _c:_c[0]=Cover(G,g_).add(basesheet(),oversheet(),reverssheet(1),reverssheet(-1))
    return _c[0]
def overskirt(grand=0):
    """The crimson satin gown. In front it opens on broad ivory facings that widen to the ground. Its only border is one line of gold."""
    p=oversheet();yield from deeper(G.lined(p,'ruby','dark',base=.54,up=((.08,.35),(.20,.7)),grand=g_),('ruby',),1.55,.50,.03);n=facing_(p);yield cord_(p[-1]+n[-1]*.02,'metal',.085,6)
    for s in(-1,1):q=reverssheet(s);m=outwards(q);z=np.linspace(0,1,9)[None];yield lit(q,'ivory',.44+.20*sin(pi*z)-.12*z+.10*cos(TAU*2.5*z),n=m);yield cord_(q[:,-1]+m[:,-1]*.02,'metal',.085,6);yield cord_(q[:,0]+m[:,0]*.02,'metal',.055,5)
def sweepsheet(side,_c={}):
    """One great length of satin on each hip. It leaves the belt in front and sweeps backwards to the ground, so its front edge crosses the skirt in a long curve."""
    if side not in _c:
        lo=lambda t:side*(27+61*np.asarray(t)**1.35);hi=lambda t:side*(104+44*np.asarray(t)**.8);a=side*np.array([88.,100,118,134,148]);L=[(x,h) for x,h in zip(a,(21.6,22.9,23.5,23.55,23.4))]
        if side<0:lo,hi,L=hi,lo,L[::-1]
        p,_=G.fall(lo,hi,9.66,L,6,.62,.42,65,25,21+side,g_,(.05,.05),.22,.75,.16,rise=.45);c=Cover(G,g_).add(basesheet(),oversheet());p=shift(p,np.maximum(0,c.at(p,3)+c.clear(p,.16)-G.land(p,g_))*np.linspace(0,1,25)[:,None]**.4);_c[side]=soften(p,1)
    return _c[side]
def turned(side,_c={}):
    """Its front edge folds over and shows the lining, a hand wide where it is highest off the skirt."""
    if side not in _c:
        p=sweepsheet(side);e=p[:,0] if side>0 else p[:,-1];c=Cover(G,g_).add(basesheet(),oversheet(),p);k=np.linspace(0,1,len(e));w=.25+2.55*np.sin(pi*np.clip(k*.74+.05,0,1))**1.2;a=np.degrees(np.unwrap(np.arctan2(e[:,0],-e[:,2])));rows=[]
        r=np.linalg.norm(G.surface(a/360+.01,e[:,1],.1,g_)-G.surface(a/360-.01,e[:,1],.1,g_),axis=1)/.02
        for z in np.linspace(0,1,9):rows.append(c.rest(G.surface(a/360+side*w*z/r,np.minimum(e[:,1]+.22*w*z,23.5),.1,g_),.05+.20*sin(pi*min(1,z*1.15))**.7,2))
        rows[0]=e;_c[side]=np.array(rows).transpose(1,0,2)
    return _c[side]
def hips(grand=0):
    """The great sweeps of crimson satin over both hips, turned back in front to show a deeper crimson."""
    for s in(-1,1):
        p=sweepsheet(s);yield from deeper(G.lined(p,'ruby','wine',base=.54,up=((.10,.30),),gap=.12,grand=g_),('ruby',),1.55,.50,.0);yield cord_(p[-1]+facing_(p)[-1]*.02,'metal',.075,6)
        q=turned(s);m=outwards(q);yield lit(q,'wine',.34+.30*sin(pi*np.linspace(0,1,9))[None],n=m);yield cord_(q[:,-1]+m[:,-1]*.02,'metal',.075,6);yield cord_(q[:,0]+m[:,0]*.02,'metal',.055,5);yield cord_(q[-1],'metal',.055,5)
PANELS=((30,),(-30,),(66,),(-66,),(102,),(-102,))
def girdle(grand=0):
    """A plain double bar of gold on the seam that carries the gown behind."""
    c=Cover(G,g_).add(basesheet(),oversheet(),sweepsheet(1),sweepsheet(-1),turned(1),turned(-1));b=np.linspace(16,344,83);yield cord_(np.array([c.on(x,9.95,.12)[0] for x in b]),'metal',.115,7);yield cord_(np.array([c.on(x,10.28,.10)[0] for x in b]),'metal',.055,5)
# ---------------------------------------------------------------- train
class Pattern:
    """The train as a flat pattern. x: across, v: along its middle from the waist, both in pixels. at() lays it down the back of the gown and over the ground."""
    TOP=10.15
    def __init__(self,length=100.):
        # length: how far it lies behind the hem.
        ys=np.linspace(self.TOP,20.9,54);t=np.linspace(0,.30,61);P=np.array([G.surface(.5-t,y,1.45,g_) for y in ys]);self.P=P;x=np.concatenate([np.zeros((len(ys),1)),np.linalg.norm(np.diff(P,axis=1),axis=2).cumsum(1)],1);z0=P[-1,0,2];mid=np.vstack([P[:,0,1:],[[y,max(G.surface(.5,y,1.5,g_)[2],z0+h)] for y,h in((21.8,1.5),(22.6,3.4))]+[[23.15,z0+6.4],[23.45,z0+9.8],[23.55,z0+14]]]);mid=path(np.c_[mid[:,1]*0,mid],260)[:,1:];l=np.r_[0,np.linalg.norm(np.diff(mid,axis=0),axis=1).cumsum()];self.l=l;self.mid=mid
        self.X=np.linspace(0,14,71);on=np.interp(np.arange(len(ys)),np.arange(len(ys)),ys);self.vy=np.array([np.interp(y,mid[:np.argmax(mid[:,0]>=20.9)+1,0],l[:np.argmax(mid[:,0]>=20.9)+1]) for y in ys]);self.ax=np.array([np.interp(self.X,x[i],P[i,:,0]) for i in range(len(ys))]);self.az=np.array([np.interp(self.X,x[i],P[i,:,2]-P[i,0,2]) for i in range(len(ys))]);self.down=self.vy[-1];self.floor=l[-1]-3;self.L=self.floor+length
    def half(self,v):return np.interp(v,[0,4,9,self.down,self.floor,self.floor+22,self.L],[1.25,2.7,4.6,6.6,8.6,10.8,12.6])
    def base(self,x,v):
        x,v=np.broadcast_arrays(np.asarray(x,float),np.asarray(v,float));y=np.interp(v,self.l,self.mid[:,0]);z=np.where(v<=self.l[-1],np.interp(v,self.l,self.mid[:,1]),self.mid[-1,1]+v-self.l[-1]);i=np.clip(np.interp(v,self.vy,np.arange(len(self.vy))),0,len(self.vy)-1.001);j=np.clip(abs(x)/14*70,0,69.999);a,b=i.astype(int),j.astype(int);f,g=i-a,j-b
        B=lambda T_:(T_[a,b]*(1-f)*(1-g)+T_[a+1,b]*f*(1-g)+T_[a,b+1]*(1-f)*g+T_[a+1,b+1]*f*g);k=ease(np.clip((v-self.down)/(self.floor+16-self.down),0,1));return np.stack([np.sign(x)*B(self.ax)*(1-k)+x*k,y,z+B(self.az)*(1-k)],-1)
    def normal(self,x,v):
        h=.25;n=np.cross(self.base(x+h,v)-self.base(x-h,v),self.base(x,v+h)-self.base(x,v-h));n=unit(n);return n*np.sign((n*np.array([0,-1.,.6])).sum(-1,keepdims=True)+1e-9)
    def fold(self,x,v):
        """Folds that leave the waist together. On the ground each lives its own life: it swells, wanders, runs out, and another takes its place."""
        s=x/self.half(v);u=v/self.L;lay=np.clip((v-self.down)/24,0,1);A=np.interp(v,[0,3,self.down,self.floor+12,self.L*.75,self.L],[.12,.42,.82,.80,.58,.28]);h=0
        for c,w,a,f,q in self.ridges:
            z=(s-c-lay*(.075*sin(TAU*f*u*1.3+q)+.05*sin(TAU*f*u*2.9+2*q)))/(w*(1+.35*lay*sin(TAU*f*u+q*1.7)));h=h+a*(1-lay*(.48-.46*sin(TAU*f*u*1.9+3*q)))*np.exp(-abs(z)**2.4)
        swell=lay*(.20*sin(TAU*v/31+2.3*s)*cos(2.6*s+TAU*v/57)+.11*sin(TAU*v/13.5+4*s*sin(TAU*v/43)));return A*h*.95+np.maximum(swell,-.10)+.12
    ridges=[(c+.03*np.sin(7.1*i),(.075,.105,.060,.090,.070)[i%5],(1.,.78,.92,.62,.85)[(3*i)%5],(1.7,2.6,2.1,3.3)[i%4],2.399*i) for i,c in enumerate(np.linspace(-.90,.90,11))]
    def at(self,x,v,off=0.):
        x,v,off=np.broadcast_arrays(np.asarray(x,float),np.asarray(v,float),np.asarray(off,float));p=self.base(x,v)+self.normal(x,v)*(self.fold(x,v)+off)[...,None];p[...,1]=np.minimum(p[...,1],23.80-np.maximum(off,0)*.5-.02);return p
    def face(self,x,v):
        h=.12;n=np.cross(self.at(x+h,v)-self.at(x-h,v),self.at(x,v+h)-self.at(x,v-h));n=unit(n);return n*np.sign((n*self.normal(x,v)).sum(-1,keepdims=True)+1e-9)
    def light(self,x,v):
        f=self.fold(x,v);g=.5*f+.25*(self.fold(x+.6,v)+self.fold(x-.6,v));w=(self.fold(x+1.5,v)+self.fold(x-1.5,v)+self.fold(x+2.6,v)+self.fold(x-2.6,v))/4;return np.clip(.50+.62*(g-w)+.10*(f-.5),.06,.92)
    def rim(self,n=700,first=2.0):
        """The outline from the waist down one side, round the end and up the other, drawn in between its points. Returns the places and the way inwards."""
        r=15.;v1=self.L-r;a=np.linspace(0,1,400);side=np.stack([self.half(first+(v1-first)*a),first+(v1-first)*a],1);b=np.linspace(0,pi,241)[1:-1];w=self.half(v1);end=np.stack([w*np.sign(cos(b))*abs(cos(b))**.86,v1+r*sin(b)**.92+1.6*np.exp(-((b-pi/2)/.16)**2)],1);q=np.vstack([side,end,side[::-1]*[-1,1]])
        l=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];s=np.linspace(0,l[-1],n);q=np.stack([np.interp(s,l,q[:,i]) for i in(0,1)],1);t=unit(np.gradient(q,axis=0));m=np.stack([-t[:,1],t[:,0]],1);m=m*np.sign((m*(np.array([0,self.L*.6])-q)).sum(1,keepdims=True)*0+np.where((m*np.stack([-q[:,0],0*q[:,0]],1)).sum(1,keepdims=True)+(q[:,1:]>v1)*(-m[:,1:]*8)>0,1,-1))
        # An even number of bows on each half, so a point lies in the middle of the end.
        start=self.floor-2;half=l[-1]/2;k=np.clip((s-start)/(half-start),0,None);k=np.where(s>half,np.clip((l[-1]-s-start)/(half-start),0,None),k);N=round((half-start)/10.5);f=(k*N)%1;bow=(4*f*(1-f))**.62*(k>0);return q+m*(1.05*bow)[:,None],m,s,k*N
_P={}
def pattern(length=100.):
    if length not in _P:_P[length]=Pattern(length)
    return _P[length]
def train(grand=1,length=100.):
    """Seven blocks of crimson velvet, lined in deep crimson, which shows from below when she floats. The satin itself stays plain, so its folds show. A black band and spires run round the edge, and the great device lies near the end."""
    p=pattern(length);q,m,s,k=p.rim();rows=np.r_[np.linspace(0,p.floor,26)[:-1],np.linspace(p.floor,p.L-15,56)[:-1],p.L-15+15*sin(np.linspace(0,1,20)*pi/2)];half=len(q)//2;Q=q[:half];vm=np.maximum.accumulate(Q[:,1]);wide=np.interp(rows,vm,Q[:,0]);wide=np.where(rows>=vm[-1],.02,wide);wide[0]=1.0;u=np.linspace(-1,1,53)[None];x=wide[:,None]*u;v=np.minimum(rows,vm[-1])[:,None]+0*u;c=p.at(x,v);n=p.face(x,v);yield 'ruby',piece(c,n,np.linspace(.01,.99,53)[None],p.light(x,v));l=p.base(x,v)+p.normal(x,v)*np.where(v<p.down+6,np.maximum(p.fold(x,v)-.45,-.05),-.20)[...,None];l[...,1]=np.minimum(l[...,1],23.80);yield 'wine',piece(l,-p.normal(x,v),np.linspace(.01,.99,53)[None],.30+.25*p.light(x,v))
    def strip_(d0,d1,mat,width,lo,hi,V=(0,1),k=3,step=.95,off=.055):
        """A border along the outline, d0 to d1 pixels inside it, in whole repeats."""
        L=hi-lo;N=max(1,round(L/width));C=max(4,int(np.ceil(L/N/step)))
        for j in range(N):
            z=np.linspace(lo+L*j/N,lo+L*(j+1)/N,C+1);a=np.stack([np.interp(z,s,q[:,i]) for i in(0,1)],1);b=unit(np.stack([np.interp(z,s,m[:,i]) for i in(0,1)],1));d=np.linspace(d0,d1,k)[:,None,None];w=a[None]+b[None]*d;yield mat,piece(p.at(w[...,0],w[...,1],off),p.face(w[...,0],w[...,1]),np.linspace(0,1,C+1)[None],np.linspace(*V,k)[:,None])
    E=s[-1];yield cord_(p.at(q[::2,0],q[::2,1],.02),'metal',.125,6);a=q[::2]+m[::2]*1.15;yield cord_(p.at(a[:,0],a[:,1],.05),'metal',.055,5)
    # Cast points with a garnet where the edge comes to a point.
    for z in range(1,int(k.max())*2):
        i=int(np.argmin(abs(np.where(s<E/2,k,2*k.max()-k)-z)));w=q[i];o=p.face(w[0],w[1]);d=unit(p.at(*(w-m[i]*.8))-p.at(*w)) if True else 0;y=np.linspace(0,1,7);b=p.at(*(w+m[i]*.35),.08)+d*(1.05*y-.2)[:,None];b[:,1]=np.minimum(b[:,1],23.75);yield from blade(b,o,np.interp(y,[0,.3,1],[.10,.27,.01]));yield from gem(p.at(*(w+m[i]*.60),.12),o,.17)
def bustlesheets(_c={}):
    """Velvet caught up behind in two layers over the head of the train."""
    if not _c:
        c=Cover(G,g_).add(basesheet(),oversheet(),sweepsheet(1),sweepsheet(-1));p=pattern();v=np.linspace(0,p.down,40)[:,None];x=p.half(v)*np.linspace(-1,1,41)[None];c.add(p.at(x,v));out=[]
        for lo,hi,L,hips_,l,d,s in((116,244,[(116,11.2),(140,14.6),(180,17.4),(220,14.6),(244,11.2)],((120,10.2,4.),(240,10.2,4.)),.55,.62,5),(134,226,[(134,10.9),(155,13.0),(180,14.4),(205,13.0),(226,10.9)],((138,10.1,3.5),(222,10.1,3.5)),.60,.55,8)):
            q,_=G.swag(lo,hi,9.66,L,hips_,l,d,57,17,s,g_,.55,(.06,.06),.06,tuck=.5,rest=.8);q=shift(q,np.maximum(0,c.at(q,3)+c.clear(q,.16)-G.land(q,g_))*np.linspace(0,1,17)[:,None]**.5);q=soften(q,1);c.add(q);out.append(q)
        _c[0]=out
    return _c[0]
def bustle(grand=0):
    """The satin caught up behind under a great clasp of gold blades."""
    for i,p in enumerate(bustlesheets()):
        yield from G.lined(p,'ruby','dark',base=.55,grand=g_,gap=.2,up=((.10,.30),));n=facing_(p);yield cord_(p[-1]+n[-1]*.02,'metal',.080,6)
    c=Cover(G,g_).add(*bustlesheets());q,e,d,o=c.on(180,10.9,.42,3);o=unit(o*[1,0,1]+[0,-.1,0]);d=np.array([0,1.,0]);d=unit(d-o*(d@o));e=np.cross(d,o);yield from jewel(q,o,.42,'metal','stone',(1,1.4));k=np.linspace(0,1,9)
    for s in(-1,1):
        for a,l,z in((-.15,2.5,.36),(.30,2.0,.30),(-.55,1.7,.28),(.85,1.35,.22)):yield from blade(q+o*.16+(e*s*cos(a)+d*sin(a))*(.30+l*k)[:,None]+o*(.10*sin(pi*k)-.05*(l*k)**1.6*.6)[:,None]-d*(.10*l*k**2)[:,None],o,z*np.interp(k,[0,.28,.65,1],[.35,1,.7,.03]))
    yield from blade(q+d*(.45+2.3*k)[:,None]+o*(.06*sin(pi*k))[:,None],o,.30*np.interp(k,[0,.28,.65,1],[.35,1,.7,.03]))

# ---------------------------------------------------------------- arms
#        reach out, reach to front and back, root radius, root height, rise of the point, fall in front and behind, dome
PLATES=((7.35,3.70,.95,.10,1.90,1.75,.80),(6.45,3.55,1.35,1.35,.55,1.95,.90),(5.15,3.10,1.55,2.90,-.35,1.95,.75))
def platesheet(side,j,cols=41,rows=15,under=0.):
    """One plate of the shoulder: a smooth shell that leaves the neck, rounds over the arm and runs out to one long point, a little behind the arm."""
    X,Z,r0,y0,lift,fall,dome=PLATES[j];u=np.linspace(-1,1,cols)[None];k=np.linspace(0,1,rows)[:,None];a=u*1.56-.0;S=np.clip(1-abs(u+.16)/1.05,0,1);point=S**2.6
    Rr=np.hypot(X*cos(a)*(.70+.30*point),Z*sin(a));r=r0+(Rr-r0)*k;y=y0-dome*sin(pi*np.clip(k**.85,0,1))*(.45+.55*cos(a)**2)+fall*k**1.6*abs(sin(a))**1.5+(1.15*(1-point)-lift*point)*k**2.2*cos(a)**2
    p=np.stack(np.broadcast_arrays(side*(5.95+(.40 if j==0 else 0)+r*cos(a)),y+under*sin(pi*k**.7)**.6*(.55+.45*k),-r*sin(a)),-1);n=normals(p,False);n=n*np.sign((n*(p-[side*6.4,6.2,0])).sum());return p,n,point
def shoulder(side=1):
    for name,m in capped(side,'velvet',.12,.52):v=m.vertices;d=np.clip((5.2-v[:,0]*side)/1.9,0,1);v[:,0]+=side*.85*d;v[:,1]+=.95*d*(v[:,1]<2);yield name,m
def petals(side=1):
    """Three plates, one under the other: polished crimson shells with a rolled gold edge, and ribbed gold on the side that looks down."""
    for j in(2,1,0):
        p,n,S=platesheet(side,j);k=np.linspace(0,1,len(p))[:,None];u=np.linspace(-1,1,p.shape[1])[None];yield lit(p,'ruby',np.clip(.30+.42*bell(k-.42-.10*u,.20)+.22*k**3-.12*abs(u),.05,.95),n=n);q,m,_=platesheet(side,j,under=.42);yield lit(q,'bronze',.78-.40*k+.10*cos(18*u),n=-m)
        rim=np.concatenate([p[1:,0],p[-1,1:-1],p[1:,-1][::-1]]);low=np.concatenate([q[1:,0],q[-1,1:-1],q[1:,-1][::-1]]);yield cord_((rim+low)/2,'metal',np.full(len(rim),.150),8)
        for i in range(4,p.shape[1]-3,4):yield 'metal',uv(tube(q[2:,i]-m[2:,i]*.03,np.linspace(.040,.070,len(q)-2),5),None,(.35,.85))
        # One raised rib follows the crest to the point, one line runs along the edge.
        c=int(round((p.shape[1]-1)*.42));yield 'metal',uv(tube(p[1:,c]+n[1:,c]*.03,np.linspace(.05,.10,len(p)-1),6),None,(.45,.95));yield cord_(onto(p,(.62,),.035,n)[0,2:-2],'metal',.045,5)
        tip=p[-1,c];d=unit(p[-1,c]-p[-3,c]);g=np.linspace(0,1,8)
        for f in(1,-1):yield from blade(tip+d*(-.55+1.35*g)[:,None]+n[-1,c]*.05*f,n[-1,c]*f,.30*np.interp(g,[0,.35,1],[.35,1,.02]))
def sleeve(side=1):
    """A close sleeve of crimson satin. From the elbow a gauntlet of black satin runs out to a point on the hand, framed in gold like the bodice."""
    y=np.r_[1.2,1.55,1.9,np.linspace(2.5,10.15,17)];yield from deeper(sleeve_(side,y,.15,'ruby',None,'dark',.54,.035,n=33,cap=None),('ruby',),1.35,.54,.02);ax=(5.95*side,0)
    b=np.linspace(0,TAU,37)[None]-pi/2;k=np.linspace(0,1,12)[:,None];g=.5+.5*cos(b-pi/2);tip=1.25*g**4;top=7.55-2.35*g**3;y=top+(10.05+tip-top)*k;p=armat(side,b,np.minimum(y,11.4),.20+.10*k**2+.02*sin(pi*k));p[...,1]=y;n=outwards(p,True,ax);yield lit(p,'dark',.50+.24*cos(2*b),True,ax);yield lit(p-n*.05,'dark',.42,n=-n)
    for q,r in((p[0],.095),(p[-1],.095)):yield cord_(q+n[0]*.02,'metal',r,6,closed=True)
    c=int(np.argmax(g[0]));m=np.linspace(0,1,13);q=armat(side,np.full(13,pi/2),5.25+m*5.9,.34);yield from blade(q,(side,0,0),.24*np.interp(m,[0,.25,.6,1],[.3,1,.65,.02]))
    for f in(-1,1):
        for y0,l,w in((6.6,3.4,.17),(7.9,2.3,.14)):q=armat(side,pi/2+f*(.12+.85*m**1.2),y0+m*l-.25*sin(pi*m),.30);yield from blade(q,unit(q-[5.95*side,0,0]*np.array([1,0,1])-q*[0,1,0]),w*np.interp(m,[0,.25,.6,1],[.3,1,.65,.02]))
    yield from jewel(p[0,c]+n[0,c]*.12+[0,.12,0],n[0,c],.20,'metal','stone',(1,1.4))
MANTLE=np.array([[2.3,6.30,2.75],[4.5,6.75,3.35],[8.,7.20,4.60],[11.5,7.30,6.00],[15.,7.55,7.00],[18.5,8.10,8.00],[21.,8.95,9.20],[23.4,10.4,11.0]])
def mantlesheet(side,cols=57,rows=31):
    """A long mantle in two halves, each from under a shoulder plate to the ground beside the train. Its folds leave the shoulder together and widen as they fall."""
    u=np.linspace(0,1,cols)[None];k=np.linspace(0,1,rows)[:,None];a=np.radians(np.interp(k,[0,.3,1],[88,86,80])+(np.interp(k,[0,.3,1],[152,150,150])-np.interp(k,[0,.3,1],[88,86,80]))*u);y1=23.45-1.6*(1-u)**2.2;y0=2.55-.35*sin(pi*u*.5)+.0*k;y=y0+(y1-y0)*k;rx=np.interp(y,MANTLE[:,0],MANTLE[:,1]);rz=np.interp(y,MANTLE[:,0],MANTLE[:,2])
    q=u+.035*sin(TAU*(k*.55+u))*k+.012*sin(TAU*(1.7*k+3*u));fold=.62*np.maximum(0,cos(TAU*3.4*q+.4))**1.15+.38*np.maximum(0,cos(TAU*5.9*q+1.9+.8*k))**1.4-.30;amp=.16+1.20*ease(k*1.1)*(.75+.25*sin(TAU*q*1.3+1));edge=ease(np.minimum(1,np.minimum(u,1-u)/.05));o=fold*amp*(.35+.65*edge)
    p=np.stack(np.broadcast_arrays(side*(rx+o)*abs(sin(a))**.85*np.sign(sin(a)),y,-(rz+o)*cos(a)),-1)
    # It lies outside the gown everywhere below the waist.
    c=ground().__class__(G,g_).add(basesheet(),oversheet(),sweepsheet(1),sweepsheet(-1),turned(1),turned(-1));p=shift(p,np.maximum(0,c.at(p,3)+.85+.25*np.maximum(fold,-.2)-G.land(p,g_))*ease((y-9.)/3));return p,fold
def hanging(side=1):
    """The mantle: crimson satin outside, black within so the waist stands clear against it, edged with one line of gold."""
    p,f=mantlesheet(side);n=normals(p,False);n=n*np.sign((n*(p*[1,0,1])).sum());k=np.linspace(0,1,len(p))[:,None];yield lit(p,'ruby',np.clip(.46+.62*f-.04*k,.05,.95),n=n);yield lit(p-n*.10,'dark',np.clip(.44-.35*f,.05,.9),n=-n);rim=np.concatenate([p[:,0],p[-1,1:-1],p[:,-1][::-1]]);yield cord_(rim,'metal',.085,6)

parts=dict(skin=R.bare_skin,crown=crown,coil=knot_,falls=falls,ears=ears,headdress=headdress,collar=collar,necklace=necklace,earrings=earrings,bodice=bodice,closing=closing,insert=insert,waist=waistpiece,shoulder=shoulder,petals=petals,sleeve=sleeve,hanging=hanging,under=under,skirt=skirt,overskirt=overskirt,hips=hips,girdle=girdle,train=train,bustle=bustle)
TABLE=dict(ruby=('cloths',0),dark=('cloths',1),wine=('cloths',2),gold=('cloths',3),metal=('trims',0),stone=('trims',1),pearl=('trims',2),ivory=('silks',0),lining=('silks',1),crimson=('silks',2),garnet=('silks',3),thorn=('threads',0),crest=('threads',1),band=('threads',2),tonal=('threads',3),pale=('soft',0),goldwork=('soft',1),bronze=('trims',3))
parts=shared(parts,TABLE)

# ---------------------------------------------------------------- drafts for preview.py
LIKE='scarletregent'
BARE=('7-1','7-2','8-2','4-2')
SPEC=Path(__file__).resolve().parent.parent/'outfits/vq1/vesper.json'
def recipe(key):
    """One asset of the recipe file with everything it needs, as asset.py takes it."""
    s=json.loads(SPEC.read_text(encoding='utf8'));a=s['assets'][key]
    if 'figure' in a:return json.loads((SPEC.parent/a['figure']).read_text(encoding='utf8'))
    out=dict(outfit='vesper',recipe='outfits/vq1/vesper.json',tile=a.get('tile',512),grid=True,pieces=a['pieces'],materials={m:s['materials'][m] for m in a['materials']},profiles=s['profiles'])
    if 'traits' in a:out['traits']=a['traits']
    return out
def draft():return {k:recipe(k) for k in json.loads(SPEC.read_text(encoding='utf8'))['assets']}
def sources(key):
    g=Path(__file__).resolve().parent;return ''.join((g/f).read_text(encoding='utf8') for f in({'1-1':('figures.py',),'1-2':('faces.py',)}.get(key,('vesper.py',))))
