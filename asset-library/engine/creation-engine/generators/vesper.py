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
WING=np.array([[2.70,-7.85,-2.75],[4.55,-8.20,-1.95],[6.30,-8.25,-.75],[7.95,-8.35,.75],[9.35,-8.80,2.45],[10.35,-9.75,4.25]])
def wing_(t,b,off=0.,s=1):
    """A place on one of the two level wings of hair. t: from the brow to the tip, b: round it, 0 is outwards, a quarter is up."""
    c=path(WING,121);u=np.linspace(0,1,121);tan=unit(np.gradient(c,axis=0));o=unit(np.stack([.35+0*c[:,0],0*c[:,0],-1+0*c[:,0]],1));o=unit(o-tan*(o*tan).sum(-1,keepdims=True));e=np.cross(tan,o);e=e*np.sign(-e[:,1:2]);t,b,off=np.broadcast_arrays(np.asarray(t,float),np.asarray(b,float),np.asarray(off,float));I=lambda q:np.stack([np.interp(t,u,q[:,i]) for i in range(3)],-1)
    r=np.interp(t,[0,.12,.28,.46,.66,.84,1],[.95,1.22,1.36,1.24,.90,.46,.02]);p=I(c)+I(o)*((r*.92+off)*cos(b))[...,None]+I(e)*((r*.98+off)*sin(b))[...,None];n=I(o)*cos(b)[...,None]+I(e)*sin(b)[...,None];return p*[s,1,1],n*[s,1,1]
def crown():
    """Crimson hair combed back from the brow. From the temples it turns outwards into two level wings, bound in gold, that run back beside the head."""
    yield T.cap(1,-.06,0,brow=.2)
    # A widow's peak: locks part from one low point and follow the brow to both temples.
    for s in(-1,1):
        for i,(y0,y1,y2,w) in enumerate(((-6.20,-6.75,-5.25,.62),(-6.62,-7.45,-6.35,.74),(-7.10,-8.10,-7.35,.80))):yield T.hug([[-s*.16,y0+.10,-4.2],[s*.62,y0-.36,-4.2],[s*1.9,y1-.12,-4.1],[s*3.1,y1*.5+y2*.5,-3.85],[s*4.05,y2,-2.75],[s*4.35,y2-.75,-1.3],[s*4.3,y2-1.3,.2]],w,i%2,.24+.05*i,34,shape=T.LEAF,flat=.42,start=.10)
    yield T.hug([[0,-6.30,-4.2],[0,-7.2,-4.2],[0,-8.4,-3.9],[0,-9.2,-2.4]],.50,0,.30,20,shape=T.LEAF,flat=.45,start=.12)
    for i,x in enumerate((-2.7,-1.6,-.55,.55,1.6,2.7)):
        k=abs(x)/2.7;yield T.hug([[x*.86,-6.92+.25*k,-3.9],[x*.98,-8.3,-3.35],[x*1.05,-9.2,-1.5],[x*1.05,-9.25,.9],[x*.95,-8.6,3.2],[x*.62,-6.4,4.4],[x*.35,-4.7,4.6]],.98,i%2,.34-.10*(i%2),30,start=.05,sink=.30)
    for s in(-1,1):
        # Under the wing the hair is drawn from temple and ear to the knot.
        for i,(a,y,w) in enumerate(((66,-5.1,.86),(80,-4.35,.92),(97,-3.3,.90),(116,-1.9,.86),(140,-.95,.82))):
            b=np.radians(a);yield T.hug([[4.5*sin(b)*s,y,.25-4.4*cos(b)],[s*4.4,y-.9-.25*i,.2+.55*i],[s*3.5,y*.6-2.2,3.6],[s*1.3,-3.9,4.75]],w,i%2,.20,26,start=.0,sink=.3)
        # The wing: broad locks from the hairline that twist slowly round its core.
        N=11
        for i in range(N):
            b0=TAU*i/N+.2;a=np.interp(sin(b0),[-1,1],[74,17])+8*cos(b0);root=np.array([4.3*sin(np.radians(a))*s,float(line(a))+.10,.25-4.35*cos(np.radians(a))]);t=np.linspace(.10,.995,26);q,n=wing_(t,b0+.42*t,.0+.07*(i%2),s)
            g=np.linspace(0,1,7)[:,None];h=onhead(root*(1-g)+(q[0]-[s*.9,0,0])*g,.06+.40*g**1.4);way=T.even(path(np.vstack([h[:5],q[2:]]),64),5);k=np.r_[np.linspace(0,1,64)][:,None];nn=np.vstack([unit(h[:5]-[0,-4.6,.3]),n[2:]]);out=np.stack([np.interp(np.linspace(0,1,64),np.linspace(0,1,len(nn)),nn[:,j]) for j in range(3)],1)
            yield T.strand(way,np.array([.10,.40,.66,.78,.86,.88,.84,.74,.60,.42,.22,.02])*.80,int(i%4==2),.38,8,out=out,shine='along' if False else 'head')
        # One slender lock springs clear of the tip.
        q,_=wing_(np.linspace(.50,.92,8),np.full(8,1.3),.14,s);yield T.strand(np.vstack([q,q[-1]+[s*.15,-.75,1.05],q[-1]+[s*.55,-1.0,2.0]]),np.array([.05,.35,.46,.42,.30,.14,.01]),0,.5,7,out=(s*.3,-1,0))
def knot_():
    """A flat coil at the back of the head, where the drawn hair meets."""
    for r,w,t,ph in((1.62,.62,0,0.),(1.02,.58,1,1.4),(.45,.52,0,2.6)):
        b=np.linspace(0,TAU*1.06,44)+ph;o=np.stack([cos(b),sin(b),0*b],1);q=np.array([0,-4.55,4.95+.42*(1.6-r)])+o*np.array([r*1.12,r*.92,0])+np.array([0,0,1.])*(.10*cos(3*b))[:,None];yield T.strand(q,np.array([.4,1,1.05,1,.4])*w,t,.62,8,out=unit(o*.45+[0,0,1.]),shine='wind')
def falls():
    """Long descending lengths: three before each shoulder, from under the wing to the breast."""
    for s in(-1,1):
        for x,z,y1,w,t,ph in((4.45,-1.55,5.4,.50,1,.6),(4.25,-2.65,9.2,.56,0,.0),(4.62,-2.15,7.4,.40,0,1.7)):
            y=np.linspace(-6.6,y1,15);k=np.clip((y+1)/6,0,1);X=x+.30*np.clip((y+6.6)/5,0,1)-.55*ease((y-1.5)/5)+.34*sin(.80*y+ph)*np.clip((y+4)/6,0,1);Z=z-.55*ease(k)-1.35*ease((y-.5)/3.2)+.30*cos(.80*y+ph)*np.clip((y+4)/6,0,1);q=np.stack([s*X,y,Z],1);yield T.strand(T.even(path(q,72),3),np.array([.10,.42,.62,.74,.86,.98,1.05,1.02,.90,.64,.30,.02])*w,t,.44,8,out=(s*.55,0,-1.),twist=.35*s)
def ears(tilt=.95):
    """Slender pointed ears. They follow the skin of her face."""
    for s in(-1,1):
        k=np.linspace(0,1,13);c=np.array([[4.02,-2.45,-.10],[4.14,-3.05,-.05],[4.26,-3.75,.20],[4.48,-4.45,.70],[4.80,-5.10,1.35]]);c=path(c,13);w=np.interp(k,[0,.2,.45,.7,.9,1],[.26,.52,.60,.42,.17,.01]);d=np.interp(k,[0,.3,.7,1],[.20,.26,.18,.01]);tan=unit(np.gradient(c,axis=0));e=unit(np.array([.35,0,1.])-tan*(tan@np.array([.35,0,1.]))[:,None]);o=np.cross(e,tan);o=o*np.sign(o[:,:1]);a=np.linspace(0,TAU,15)
        # A rolled rim and a hollow in front of it.
        p=c[:,None]+e[:,None]*(w[:,None]*cos(a))[...,None]+o[:,None]*(d[:,None]*(sin(a)-.95*np.maximum(0,sin(a))**3*(abs(cos(a))<.72)))[...,None];n=normals(p,True);n=n*np.sign((n*(p-c[:,None])).sum());shadow=np.where(sin(a)>.2,.30,.62);yield 'skin',piece(p*[s,1,1],n*[s,1,1],a[None]/TAU*.98+.01,np.broadcast_to(shadow,p.shape[:2]))

# ---------------------------------------------------------------- headdress
def bandeau(t,b,off=0.):
    """A flat padded roll that lies level across the hair, from wing to wing. t: along it, b: round it."""
    t,b,off=np.broadcast_arrays(np.asarray(t,float),np.asarray(b,float),np.asarray(off,float));x=2*t-1;a=x*1.35;c=np.stack([4.75*np.sign(x)*abs(sin(a))/sin(1.35),-9.62+.95*abs(x)**2.6+.20*np.exp(-(x/.16)**2),-1.55-.35*(1-abs(x)**2)+.9*abs(x)**2],-1);r=np.interp(abs(x),[0,.12,.45,.80,1],[.52,.62,.82,.78,.55])
    o=np.stack([.55*x,-1+.25*abs(x),0*x],-1);o=unit(o);return c+o*((r*.86+off)*cos(b))[...,None]+np.array([0,0,1.])*((r*1.28+off)*sin(b))[...,None]
def headdress():
    """Crimson velvet between gold bands, a swept gold ornament at the brow and clasps round both wings."""
    t=np.linspace(0,1,57)[:,None];b=np.linspace(0,TAU,25)[None];p=bandeau(t,b);n=normals(p,True);mid=p.mean(1,keepdims=True);n=n*np.sign((n*(p-mid)).sum());yield 'velvet',piece(p,n,b/TAU*.98+.01,np.clip(.46-.24*n[...,1]+.08*cos(5*b),.05,.97))
    for q0 in(-pi/2,pi/2):q=bandeau(np.linspace(.01,.99,57),q0,.02);yield 'metal',uv(tube(q,.075,6),None,(.45,.98))
    for t0,t1 in((.05,.21),(.25,.41),(.59,.75),(.79,.95)):
        u=np.linspace(t0,t1,9)[None];q=bandeau(u,np.linspace(-.95,.95,5)[:,None],.045);m=unit(q-bandeau(u,0,-9)*0-np.array([0,-8.9,0])*0-q.mean(0,keepdims=True)*0-(bandeau(u,pi)+bandeau(u,0))/2);yield from trim(q,'thorn',2.4,(.02,.98),m)
    for u in(.23,.42,.58,.77):
        a=np.linspace(0,TAU,25)
        for d in(-.012,.012):yield 'metal',uv(tube(bandeau(u+d,a,.05),.055,5,closed=True),None,(.5,.98))
        c=bandeau(u,-.35,.10);yield from gem(c,unit(c-bandeau(u,pi)),.13)
    # The ornament: a garnet in a pointed setting, blades of gold laid level to both sides, one short spire.
    g=np.array([0,-8.72,-4.12]);o=unit(np.array([0,-.42,-1.]));e,d,o=frame(o);yield from jewel(g+o*.10,o,.40,'metal','stone',(1,1.45))
    for s in(-1,1):
        for a,l,w,z in((-.10,2.75,.62,0.),(-.42,2.25,.56,.07),(-.80,1.70,.50,.12),(.22,1.95,.46,.05)):
            k=np.linspace(0,1,9);A=a-.38*k**1.3;x=.34+l*k;q=np.stack([s*x*cos(.55*a),x*sin(a*.8)-.42*l*k**2*(a<.1)*.5+.0*k,0*k],1);c=g+e*q[:,:1]*np.sign(e[0])+d*q[:,1:2]-o*(.10+.085*(l*k)**1.55)[:,None]+o*z;yield from blade(c,o,w*np.interp(k,[0,.25,.6,1],[.35,1,.75,.02])*.5)
    k=np.linspace(0,1,9);c=g-d*(.45+1.45*k)[:,None]-o*(.35*k**1.5)[:,None];yield from blade(c,o,np.interp(k,[0,.3,.7,1],[.14,.30,.18,.01]));yield pearl(c[-1]-d*.10,.10)
    for x,y,r in((0,.80,.13),):yield drop(g+d*(y+.10)+o*.10,r,'stone')
    # Clasps on the wings.
    for s in(-1,1):
        a=np.linspace(0,TAU,29)
        for t0,w in((.33,.022),(.56,.017),(.76,.013)):
            q=np.stack([wing_(t0+f*w,a,HAIR+.05*(1-f*f),s)[0] for f in(-1,-.4,.4,1)]);m=wing_(t0,a,0,s)[1];yield 'gold',piece(q,np.broadcast_to(m,q.shape),a[None]/TAU*.98+.01,np.clip(.52-.30*m[:,1],.05,.97)[None])
            for f in(-1,1):yield 'metal',uv(tube(wing_(t0+f*w,a,HAIR+.03,s)[0],.062,5,closed=True),None,(.5,.98))
            for b0,r in((.10,.17),(1.25,.12),(-1.05,.12)):c,m=wing_(t0,b0,HAIR+.09,s);yield from gem(c,m,r)
        # A cast blade runs back along the outside of each wing and holds both clasps together.
        for b0,w0,t1 in((.10,.24,.98),(1.25,.15,.86),(-1.05,.15,.86)):k=np.linspace(.33,t1,17);c,m=wing_(k,np.full(17,b0),HAIR*np.interp(k,[.3,.8,1],[1,.8,.3])+.03,s);yield from blade(c,m,w0*np.interp(np.linspace(0,1,17),[0,.12,.6,1],[.5,1,.7,.03]))
    # A pin through the coil at the back.
    for s in(-1,1):k=np.linspace(0,1,9);c=np.array([0,-4.55,5.95])+np.stack([s*(.35+2.35*k),-.55*k-.25*k**2,-.55*k**2],1);yield from blade(c,(0,0,1.),.26*np.interp(k,[0,.3,1],[.6,1,.03]))
    yield from jewel(np.array([0,-4.55,6.05]),(0,0,1.),.34,'metal','stone',(1,1.2))
HAIR=.36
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
    turn,k,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(k,float),np.asarray(off,float));g=[0,.25,.6,1.];b=TAU*turn;side=abs(sin(b));back=np.clip(-cos(b),0,1);w,d,h=[np.interp(k,g,q) for q in([3.45,4.75,7.10,10.2],[2.50,3.75,5.35,6.90],[1.02,.62,-1.05,-4.30])]
    m=ease((abs(((turn+.5)%1)-.5)-.140)/.15);near=.40+.60*m;w=3.45+(w-3.45)*near;d=2.50+(d-2.50)*near;h=1.02+(h-1.02)*(.30+.70*m)*(1-.16*back**3);n=np.stack([sin(b),0*b,-cos(b)],-1);u=np.array([0,-1.,0]);z=-d*np.sign(cos(b))*abs(cos(b))**.86
    return np.stack([w*np.sign(sin(b))*side**.80,h,z+1.1*k**2*side**2],-1)+(-n*np.interp(k,g,[0,.35,.75,1.])[...,None]+u*.5)*off[...,None]
def collarsheet(per=10,rows=13):
    N=len(RIBS)-1;c=N*per+1;s=np.linspace(0,N,c);t=np.interp(s,np.arange(N+1),RIBS)[None];f=(s%1)[None];k=np.linspace(0,1,rows)[:,None];hang=4*f*(1-f);long=np.interp(abs(s-N/2)/(N/2),[0,.3,.62,.84,1],[1.02,.98,1.10,.98,.80])[None]
    # Between two ribs the edge is drawn in, so each rib ends in a point.
    e=long*(1-.150*hang**.62);p=fan(t,k*e,.10*k*(.5-hang));n=normals(p,False);return p,n*np.sign((n*-(p*[1,0,1])).sum()),N,per
def collar():
    """Ivory silk within, crimson velvet and embroidery without, on gold ribs that run out in points."""
    p,n,N,per=collarsheet();k=np.linspace(0,1,len(p))[:,None];s=np.linspace(0,N,p.shape[1])[None];f=s%1;hang=4*f*(1-f);yield 'ivory',piece(p,n,np.linspace(.01,.99,p.shape[1])[None],np.clip(.40+.36*hang**.7+.14*k,0,.97));q=p-n*(.10*np.minimum(1,.3+k))[...,None];yield 'velvet',piece(q,-n,np.linspace(.01,.99,p.shape[1])[None],np.clip(.34+.34*hang**.7+.10*k,.05,.95))
    yield cord_(p[-1]-n[-1]*.05,'metal',.075,6);yield cord_(p[0]+[0,.02,0],'metal',.085,6)
    for j in(0,-1):yield cord_(p[:,j]-n[:,j]*.05,'metal',.065,5)
    for i in range(N+1):
        j=min(p.shape[1]-1,i*per);o=n[:,j]
        for g in(1,-1):yield cord_(p[:,j]+o*(.03 if g>0 else -.13),'metal',np.linspace(.060,.034,len(p)),5) if False else ('metal',uv(tube(p[:,j]+o*(.03 if g>0 else -.13),np.linspace(.070,.040,len(p)),5),None,(.45,.95)))
        up=unit(p[-1,j]-p[-3,j]);a=np.linspace(0,1,7);z=(.80 if 0<i<N else .55);c=p[-1,j]-o[-1]*.05+up*(a*z-.22)[:,None]
        for g in(1,-1):yield from blade(c+o[-1]*.05*g,o[-1]*g,np.interp(a,[0,.3,1],[.08,.21,.01]))
        yield from gem(p[-1,j]-up*.12+o[-1]*.06,o[-1],.085)
    # Worked borders on both faces, a pair of wings in every field outside.
    for g in(1,-1):
        b=onto(p,(.80,.44,.08),(.05 if g>0 else .15)*g,n)
        for i in range(N):yield from trim(b[:,i*per:(i+1)*per+1],'thorn',2.6,(.04,.96),np.broadcast_to(n[-1,i*per:(i+1)*per+1]*g,b[:,i*per:(i+1)*per+1].shape))
        for i in range(1,N-1):
            a=slice(i*per+1,(i+1)*per);r=slice(4,11);m=n[r,a]*g;c=p[r,a]+n[r,a]*(.045 if g>0 else -.145);yield 'crest' if g<0 else 'pale',piece(c,m,np.linspace(.27,.48,per-1)[None],np.linspace(.03,.99,7)[:,None])
def necklace():
    """A gorget: black satin round the neck between gold rings, worked with thorn, from which cast points spread over the collarbones like the ribs of a wing."""
    from .atelier import band as neck
    p,(mat,g)=neck('dark',-.62,.60,.16,57,.06,5);n=outwards(p,True);yield 'dark',g;yield from trim(p[1:4]+n[1:4]*.05,'thorn',2.2,(.04,.96),n[1:4],closed=True)
    for i,r in((0,.070),(4,.085)):yield 'metal',uv(tube(p[i,:-1]+n[i,:-1]*.02,r,6,closed=True),None,(.45,.95))
    def at_(b,y,o):t=np.interp(b,[-pi,0,pi],[-.5,0,.5]);return R.raised(torso(np.array([t]),np.array([y]),o),np.array([y]))[0]
    f=lambda b:1.02+.34*cos(b/1.5)**2;B=np.linspace(-2.3,2.3,45)
    for i,b in enumerate(np.linspace(-1.30,1.30,13)):
        long=(.62+.85*cos(b/1.6)**2)*(1. if i%2==0 else .66);k=np.linspace(0,1,8);y=.66+long*k;q=np.array([at_(b*(1+.10*z),h,.20+.05*sin(pi*z)) for z,h in zip(k,y)]);o=unit(q[3]*[1,0,1]+[0,-.45,0]);yield from blade(q,o,(.21 if i%2==0 else .14)*np.interp(k,[0,.35,1],[.75,1,.02]))
        if i%2==0:c=at_(b,.78,.28);yield from gem(c,o,.095)
    yield cord_(np.array([at_(b,.92+.30*cos(b/1.6)**2,.20) for b in B]),'metal',.042,5)
    c=at_(0,1.55,.34);o=np.array([0,-.15,-1.]);yield from jewel(c,o,.29,'metal','stone',(1,1.4));e,d,o=frame(o)
    for s in(-1,1):
        for a,l in((-.25,.95),(.45,.70)):k=np.linspace(0,1,8);yield from blade(c+(e*s*cos(a)+d*sin(a))*(.24+l*k)[:,None]-o*(.16*k**1.5)[:,None],o,np.interp(k,[0,.3,1],[.06,.15,.01]))
    yield drop(c+[0,.72,.0],.16,'stone')
def earrings():
    """Long gold points with a garnet drop, hung from the lobe."""
    for s in(-1,1):
        c=np.array([s*4.22,-2.05,-.05]);o=np.array([s,0,-.5]);yield from gem(c,o,.11);k=np.linspace(0,1,9);q=c+np.stack([s*.10*sin(pi*k),.18+1.15*k,0*k],1);yield from blade(q,o,np.interp(k,[0,.35,1],[.05,.20,.02]));yield from blade(q,-o,np.interp(k,[0,.35,1],[.05,.20,.02]));yield drop(q[-1]+[0,.22,0],.15,'stone')

# ---------------------------------------------------------------- bodice
def neckline(turn):
    a=TAU*np.asarray(turn);return 2.30+.62*bell(sin(a),.24)*(cos(a)>0)-.62*bell(abs(sin(a))-.72,.32)*(cos(a)>0)-.25*ease((.1-cos(a))/1.1)
def onbod(turn,y,off):
    """The torso. Below the waist a long point lies on the skirt."""
    turn,y,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(y,float),np.asarray(off,float));p=torso(turn.ravel(),np.minimum(y,9.9).ravel(),(off+.30*np.clip((y-9.2)/.8,0,1)).ravel()).reshape(turn.shape+(3,));low=np.maximum(0,y-9.9);p[...,1]+=low;p[...,2]-=.30*low;return p
def halfwide(y):return np.interp(y,[2.4,4.,6.,8.,10.,11.6],[.072,.060,.043,.027,.013,.002])
def inner(y):
    """The seam between crimson and black: a long curve from under the arm to the point."""
    return np.interp(y,[1.9,3.2,5.,7.,8.6,9.8,11.],[.158,.140,.112,.082,.060,.040,.014])
def bodice():
    """Crimson velvet, boned, with a black panel that curves from under each arm to the point in front, and gold on every seam."""
    yield from deeper(corset(neckline,'velvet',1.75,shaded=panels(.52)),('velvet',),1.10,.55,.02);yield from edging(neckline,'metal',.080)
    for s in(-1,1):
        y=np.linspace(0,1,27)[:,None];k=np.linspace(0,1,9)[None];top=np.interp(k,[0,1],[float(neckline(.150)),float(neckline(.215))])+.05;Y=top+(np.interp(k,[0,1],[10.9,9.75])-top)*y;a=inner(Y);w=np.interp(Y,[2,5,8,10,11],[.066,.062,.056,.050,.022]);p=onbod(s*(a+w*k),Y,.165);yield lit(p,'dark',.50+.16*cos(pi*(k-.35)))
        for j in(0,-1):yield cord_(p[:,j]+unit(p[:,j]*[1,0,1])*.03,'metal',.048 if j==0 else .034,5)
        q=onbod(s*(a+w*k),Y,.205)[2:-3,[2,4,6]].transpose(1,0,2);yield from trim(q,'thorn',2.9,(0,1),outwards(q))
        # Ribs of gold sweep from the side seams to the middle: the bones of a wing.
        for y0,y1 in((4.1,6.0),(5.7,7.5),(7.2,8.9)):
            g=np.linspace(0,1,13);Y1=y0+(y1-y0)*g**1.35;t=inner(y0)*(1-g)+halfwide(y1)*1.0*g;yield 'metal',uv(tube(onbod(s*t,Y1,.185),np.interp(g,[0,.15,1],[.02,.055,.030]),5),None,(.45,.95))
        y=np.linspace(2.45,9.4,17);k=(y-2.45)/7;t=np.stack([onbod(s*(.5-.060*(1-.42*k)+f*.024*(1-.4*k)),y,.205) for f in(-1,0,1)]);yield from trim(t,'thorn',2.9,(0,1),outwards(t))
        for f in(.030,.092):yield cord_(onbod(s*(.5-f*(1-.42*k)),y,.185),'metal',.030,4)
    t=np.linspace(.150,.850,57);y=neckline(t);p=np.stack([onbod(t,y+h,o) for h,o in((.06,.19),(.36,.20),(.66,.185))]);yield from trim(p,'band',3.1,(0,1))
    for s in(-1,1):t=s*np.linspace(.074,.150,13);y=neckline(t);p=np.stack([onbod(t,y+h,o) for h,o in((.06,.19),(.30,.20),(.54,.185))]);yield from trim(p,'thorn',2.4,(0,1),outwards(p))
def closing():
    """Laced behind with gold cord."""
    h=np.linspace(2.2,9.4,15);yield cord_(onbod(.5+0*h,h,.155),'dark',.030,4)
    for s in(-1,1):yield cord_(onbod(.5+s*.0185*(-1.)**np.arange(15)*(1-.25*(h-2.2)/7.2),h,.205),'metal',.034,4)
    c=onbod(.5,2.25,.26);o=np.array([0,-.05,1.]);yield from gem(c,o,.20)
    for y in h[2::3]:yield pearl(onbod(.5,y,.24),.085)
def insert():
    """A narrow ivory front in fine pleats under a ladder of cast ornaments, each smaller than the one above."""
    y=np.linspace(2.62,11.45,37)[:,None];k=np.linspace(-1,1,25)[None];t=halfwide(y)*k;f=pleat(TAU*5*k);p=onbod(t,np.maximum(y,neckline(t)+.02),.185+.030*f);yield lit(p,'ivory',.62+.20*f-.10*abs(k)-.10*np.clip((y-9)/2.5,0,1),n=outwards(p))
    for j in(0,-1):yield cord_(p[:,j]+unit(p[:,j]*[1,0,1])*.03,'metal',.062,6)
    for i,h in enumerate((3.15,4.55,5.85,7.05,8.15,9.15,10.05)):
        z=.50*.885**i;c=onbod(0.,h,.25);o=unit(c*[1,0,1]+[0,-.05,0]);e,d,o=frame(o);w=float(halfwide(h))
        yield from jewel(c+o*.03,o,.34*z+.02,'metal','stone',(1,1.45))
        for s in(-1,1):
            for l,b in((1.,-.35),(.72,.55)):q=np.linspace(0,1,9);x=np.stack([onbod(s*(w+.010)*l*u,h+z*(.10-b*1.1*u**1.5),.235)+o*.03*sin(pi*u) for u in q]);yield from blade(x,o,z*np.interp(q,[0,.3,1],[.12,.21,.02]))
        if i<6:yield pearl(onbod(0.,h+.66*.93**i,.24),.085*.95**i)
def waistpiece():
    """A chain of gold points round the hips, joined by a garnet where the point of the bodice ends."""
    c=onbod(0.,11.05,.34);o=unit(np.array([0,-.10,-1.]));e,d,o=frame(o);yield from jewel(c+o*.10,o,.30,'metal','stone',(1,1.35))
    for a,l in((pi/2,1.35),(pi/2-.62,.98),(pi/2+.62,.98),(-.15,.85),(pi+.15,.85),(-.85,.60),(pi+.85,.60)):k=np.linspace(0,1,8);q=c+(e*cos(a)+d*sin(a))*(.22+l*k)[:,None]+o*(.06+.05*sin(pi*k)-.06*k)[:,None];yield from blade(q,o,np.interp(k,[0,.3,1],[.08,.17,.01]))

# ---------------------------------------------------------------- skirt
class Slender(R.Court):
    """A tall narrow skirt: close over the hips, long lines in front, all its fullness behind."""
    LONG=3.5
G=Slender([[9.0,3.20,2.24,2.24],[9.7,3.32,2.32,2.44],[10.4,3.62,2.48,2.86],[11.3,3.95,2.66,3.30],[12.4,4.22,2.82,3.72],[13.8,4.46,3.00,4.16],[15.6,4.74,3.24,4.70],[17.8,5.20,3.60,5.45],[19.6,5.85,4.10,6.35],[21.2,6.85,4.80,7.50],[22.6,8.20,5.75,8.80],[23.8,9.70,6.90,10.10]],tail=(1.0,2.6),wide=(.35,.15,.4),slim=(0,0,0))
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
    """Crimson satin in long narrow folds with black in their hollows. In front a black tabard under a ladder of gold."""
    from .royal import godets
    p=basesheet();yield from deeper(G.lined(p,'ruby','dark',base=.52,up=((.08,.4),),grand=g_),('ruby',),1.30,.50,.03);h=G.land(p,g_);n=facing_(p);a=degrees_(p,12)%360;L=h[9:14].mean(0)
    for j in range(5,p.shape[1]-5):
        if L[j]>L[j-4:j+5].min()+1e-9 or max(L[j-4:j+5])-L[j]<.18 or 60<a[j]<300:continue
        i=np.arange(3,len(p));k=np.linspace(0,1,len(i))[:,None];x=j+np.linspace(-1,1,5)[None]*2.6*(.12+.88*k**.7);j0=np.floor(x).astype(int);f=(x-j0)[...,None];I=i[:,None];q=(p+n*.03)[I,j0]*(1-f)+(p+n*.03)[I,j0+1]*f;m=n[I,j0]*(1-f)+n[I,j0+1]*f;yield 'dark',piece(q,m,np.linspace(.05,.95,5)[None],np.clip(.58-.20*k+.16*abs(np.linspace(-1,1,5)[None]),.05,.95))
    j=np.where((a<52)|(a>308))[0];mid=np.argsort((degrees_(p,12)+180)%360-180);d=(degrees_(p,12)+180)%360-180;run=np.where(abs(d)<50)[0];run=run[(run>4)&(run<p.shape[1]-4)]
    for part in np.split(run,np.where(np.diff(run)>1)[0]+1):
        if len(part)>12:yield from hem(p,(part[0],part[-1]+1),.85,1.5,(3.0,4.6))
    c=Cover(G,g_).add(p);t=tabard(c);yield from finished(t,'dark',edge='thorn',v=.50+.14*cos(np.linspace(-1,1,13)*1.5)[None],cord=.066);n=outwards(t)
    for i,r in((3,.16),(6,.18),(9,.20),(12,.22),(15,.24)):
        x=t[i,6]+n[i,6]*.09;o=n[i,6];e,d,o=frame(o);yield from jewel(x,o,r*1.05,'metal','stone',(1,1.45))
        for s in(-1,1):
            for b,l in((-.30,1.),(.42,.72)):k=np.linspace(0,1,7);z=.42+.032*i;q=x+o*(.05-.06*k)[:,None]+(e*s*cos(b)+d*sin(b))*(.20+z*l*k)[:,None]-d*(.20*z*k**2)[:,None];yield from blade(q,o,z*np.interp(k,[0,.3,1],[.10,.19,.02]))
    b=slice(2,11);yield 'crest',piece(t[17:23,b]+n[17:23,b]*.055,n[17:23,b],np.linspace(.255,.495,9)[None],np.linspace(.34,.99,6)[:,None])
def tabard(c):return pointed(c,0,.55,1.55,22.9,25,13,.14,10.6,.14)
OPEN=(12,27)
def oversheet(_c={}):
    if not _c:
        lo=lambda t:OPEN[0]+(OPEN[1]-OPEN[0])*t**.8;p,_=G.fall(lo,lambda t:360-lo(t),9.70,[(33,23.55),(118,23.5),(142,22.3),(160,19.9),(200,19.9),(218,22.3),(242,23.5),(327,23.55)],15,.60,.34,193,25,5,g_,(.05,.05),.10,.60,.20,pool=.5,rise=.65);c=Cover(G,g_).add(basesheet());_c[0]=shift(p,np.maximum(0,c.at(p,3)+.30-G.land(p,g_))*np.linspace(0,1,len(p))[:,None]**.45)
    return _c[0]
def reverssheet(side,_c={}):
    """The front edge turned back: narrow above, a hand wide at the hem."""
    if side not in _c:
        p=oversheet();e=p[:,0] if side>0 else p[:,-1];c=Cover(G,g_).add(basesheet(),p);k=np.linspace(0,1,len(e));w=.32+1.55*k**1.1;t=np.linspace(0,1,9);a=side*(OPEN[0]+(OPEN[1]-OPEN[0])*k**.8)/360;r=np.linalg.norm(G.surface(a+.01,e[:,1],.1,g_)-G.surface(a-.01,e[:,1],.1,g_),axis=1)/.02;rows=[c.rest(G.surface(a+side*w*z/r,np.minimum(e[:,1]-.30*w*z,23.5),.1,g_),.08+.20*sin(pi*min(1,z*1.2))**.7,2) for z in t];rows[0]=e;_c[side]=np.array(rows).transpose(1,0,2)
    return _c[side]
def ground(_c={}):
    if not _c:_c[0]=Cover(G,g_).add(basesheet(),oversheet(),reverssheet(1),reverssheet(-1))
    return _c[0]
def overskirt(grand=0):
    """The crimson velvet gown, open in front on black facings, with a woven pattern and a deep embroidered foot."""
    p=oversheet();yield from deeper(G.lined(p,'ruby','dark',base=.52,up=((.08,.35),(.20,.7)),grand=g_),('ruby',),1.40,.50,.03);n=facing_(p);yield from woven(p,'tonal',5.0,.045,[*range(3,len(p)-4)],17);yield from hem(p,(1,-1),1.05,2.7,(4.0,6.4),.07)
    for s in(-1,1):
        i=(0,1,2,3) if s>0 else (-1,-2,-3,-4);t=np.stack([p[2:-1,j]+n[2:-1,j]*.07 for j in i[:3]]);yield from trim(t,'band',3.0,(0,1),np.stack([n[2:-1,j] for j in i[:3]]));yield cord_(p[:,i[0]]+n[:,i[0]]*.02,'metal',.060,5);yield cord_(p[2:,i[2]]+n[2:,i[2]]*.07,'metal',.040,4)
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
        p=sweepsheet(side);e=p[:,0] if side>0 else p[:,-1];c=Cover(G,g_).add(basesheet(),oversheet(),p);k=np.linspace(0,1,len(e));w=.18+1.75*np.sin(pi*np.clip(k*.80+.06,0,1))**1.2;a=np.degrees(np.unwrap(np.arctan2(e[:,0],-e[:,2])));rows=[]
        r=np.linalg.norm(G.surface(a/360+.01,e[:,1],.1,g_)-G.surface(a/360-.01,e[:,1],.1,g_),axis=1)/.02
        for z in np.linspace(0,1,9):rows.append(c.rest(G.surface(a/360+side*w*z/r,np.minimum(e[:,1]+.22*w*z,23.5),.1,g_),.05+.20*sin(pi*min(1,z*1.15))**.7,2))
        rows[0]=e;_c[side]=np.array(rows).transpose(1,0,2)
    return _c[side]
def hips(grand=0):
    """The sweeping panels: crimson satin, turned back in front to a black lining woven with gold, with a worked foot."""
    for s in(-1,1):
        p=sweepsheet(s);yield from deeper(G.lined(p,'ruby','dark',base=.52,up=((.10,.30),),gap=.12,grand=g_),('ruby',),1.32,.50,.0);n=facing_(p);yield from hem(p,(3,None) if s>0 else (0,-3),.90,2.3,(3.4,5.6),.06)
        q=turned(s);m=outwards(q);yield lit(q,'dark',.42+.24*sin(pi*np.linspace(0,1,9))[None],n=m);yield from woven(q[2:-1],'goldwork',3.2,.035);yield cord_(q[:,-1]+m[:,-1]*.02,'metal',.062,5);yield cord_(q[:,0]+m[:,0]*.02,'metal',.055,5);yield cord_(q[-1],'metal',.045,4)
PANELS=((30,),(-30,),(66,),(-66,),(102,),(-102,))
def girdle(grand=0):
    """The gold belt that holds them: a cord on the seam, a small clasp at the head of every panel, a great one behind."""
    c=Cover(G,g_).add(basesheet(),oversheet(),sweepsheet(1),sweepsheet(-1),turned(1),turned(-1));b=np.linspace(16,344,83);yield cord_(np.array([c.on(x,9.95,.10)[0] for x in b]),'metal',.075,5);yield cord_(np.array([c.on(x,10.22,.10)[0] for x in b]),'metal',.040,4)
    for a,*_ in PANELS:
        q,e,d,o=c.on(a%360,10.15,.14);yield from jewel(q,o,.24,'metal','stone',(1,1.3))
        for f,l in((pi/2,.95),(pi/2-.7,.62),(pi/2+.7,.62)):k=np.linspace(0,1,7);yield from blade(q+(e*cos(f)+d*sin(f))*(.18+l*k)[:,None]+o*(.05*sin(pi*k))[:,None],o,np.interp(k,[0,.3,1],[.06,.14,.01]))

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
    """Seven blocks of crimson velvet, lined in black. Woven windows cover the ground, a black band and spires run round the edge, and the great device lies near the end."""
    p=pattern(length);q,m,s,k=p.rim();rows=np.r_[np.linspace(0,p.floor,26)[:-1],np.linspace(p.floor,p.L-15,56)[:-1],p.L-15+15*sin(np.linspace(0,1,20)*pi/2)];half=len(q)//2;Q=q[:half];vm=np.maximum.accumulate(Q[:,1]);wide=np.interp(rows,vm,Q[:,0]);wide=np.where(rows>=vm[-1],.02,wide);wide[0]=1.0;u=np.linspace(-1,1,53)[None];x=wide[:,None]*u;v=np.minimum(rows,vm[-1])[:,None]+0*u;c=p.at(x,v);n=p.face(x,v);yield 'ruby',piece(c,n,np.linspace(.01,.99,53)[None],p.light(x,v));l=p.base(x,v)+p.normal(x,v)*np.where(v<p.down+6,np.maximum(p.fold(x,v)-.45,-.05),-.05)[...,None];yield 'dark',piece(l,-p.normal(x,v),np.linspace(.01,.99,53)[None],.5)
    # The woven ground: a repeat of 5 pixels across, mirrored, as woven() does it.
    tri=lambda z:abs((z%2)-1)*.985+.0075;i=slice(3,-6);yield 'tonal',piece(p.at(x*.90,v,.05)[i],n[i],tri(x*.90/5.2)[i],tri(v/5.2)[i])
    def strip_(d0,d1,mat,width,lo,hi,V=(0,1),k=3,step=.95,off=.055):
        """A border along the outline, d0 to d1 pixels inside it, in whole repeats."""
        L=hi-lo;N=max(1,round(L/width));C=max(4,int(np.ceil(L/N/step)))
        for j in range(N):
            z=np.linspace(lo+L*j/N,lo+L*(j+1)/N,C+1);a=np.stack([np.interp(z,s,q[:,i]) for i in(0,1)],1);b=unit(np.stack([np.interp(z,s,m[:,i]) for i in(0,1)],1));d=np.linspace(d0,d1,k)[:,None,None];w=a[None]+b[None]*d;yield mat,piece(p.at(w[...,0],w[...,1],off),p.face(w[...,0],w[...,1]),np.linspace(0,1,C+1)[None],np.linspace(*V,k)[:,None])
    E=s[-1];yield cord_(p.at(q[::2,0],q[::2,1],.02),'metal',.095,5);yield from strip_(1.35,.12,'band',4.6,1.,E-1.);a=np.stack([q[::2]+m[::2]*1.42]);yield cord_(p.at(a[0,:,0],a[0,:,1],.05),'metal',.055,4)
    lo=np.interp(p.floor-6,Q[:,1],s[:half]);yield from strip_(4.6,1.45,'crest',7.2,lo,E-lo,(0,1),4)
    # The device, seen with its point towards her, and two smaller ones on the way.
    for v0,z in((p.L-21,17.),(p.L-44,10.5),(p.L-62,8.),(p.L-77,6.2)):
        if v0<p.floor+5:continue
        g=np.linspace(-.5,.5,21);w=np.stack(np.broadcast_arrays(g[None]*z,v0-g[::-1][:,None]*z),-1);yield 'device',piece(p.at(w[...,0],w[...,1],.06),p.face(w[...,0],w[...,1]),(g+.5)[None],(.5+g)[:,None])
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
    """The drapery behind, edged like the train, under a great clasp of gold blades."""
    for i,p in enumerate(bustlesheets()):
        yield from G.lined(p,'ruby','dark',base=.55,grand=g_,gap=.2,up=((.10,.30),));n=facing_(p);w=np.minimum(.95,.28*lengths(p)[-1]);e=onto(p,(w,w*.5,.03),.055,n);yield from trim(e,'band',3.4,(0,1),np.broadcast_to(n[-2],e.shape));yield cord_(e[0],'metal',.045,4);yield cord_(e[-1],'metal',.062,5);h=np.minimum(1.9,.36*lengths(p)[-1]);u=onto(p,(w,w+h*.5,w+h),.05,n);yield from trim(u,'crest',4.8,(0,1),np.broadcast_to(n[-4],u.shape))
    c=Cover(G,g_).add(*bustlesheets());q,e,d,o=c.on(180,10.9,.30,3);o=unit(o*[1,0,1]+[0,-.1,0]);d=np.array([0,1.,0]);d=unit(d-o*(d@o));e=np.cross(d,o);yield from jewel(q,o,.42,'metal','stone',(1,1.4));k=np.linspace(0,1,9)
    for s in(-1,1):
        for a,l,z in((-.15,2.5,.36),(.30,2.0,.30),(-.55,1.7,.28),(.85,1.35,.22)):yield from blade(q-o*.05+(e*s*cos(a)+d*sin(a))*(.30+l*k)[:,None]+o*(.10*sin(pi*k)-.13*(l*k)**1.6*.6)[:,None]-d*(.10*l*k**2)[:,None],o,z*np.interp(k,[0,.28,.65,1],[.35,1,.7,.03]))
    yield from blade(q+d*(.45+2.3*k)[:,None]+o*(.06*sin(pi*k))[:,None],o,.30*np.interp(k,[0,.28,.65,1],[.35,1,.7,.03]))

# ---------------------------------------------------------------- arms
#        reach, front and back, root radius, root height, drop to the point, fall in front and behind
BLADES=((5.70,2.75,1.00,-.05,.20,1.95),(4.75,2.70,1.40,1.05,1.90,2.05),(3.55,2.35,1.55,2.60,2.75,1.75))
def bladesheet(side,j,cols=33,rows=11):
    """One layer of the shoulder: slender, drawn out to a single point over the arm, with a small point in front and behind."""
    X,Z,r0,y0,down,fall=BLADES[j];u=np.linspace(-1,1,cols)[None];k=np.linspace(0,1,rows)[:,None];a=u*1.50;main=np.clip(1-abs(u)/.52,0,1);small=np.clip(1-abs(abs(u)-.74)/.26,0,1);S=np.maximum(main**1.35,.42*small**1.3)
    Rr=np.hypot(X*cos(a),Z*sin(a))*(.60+.40*S);r=r0+(Rr-r0)*k;y=y0+down*k**1.4*cos(a)**2+fall*k**1.2*abs(sin(a))**1.6-(.40+.05*j)*sin(pi*k**1.1)*(1-.45*abs(sin(a)))-.55*S*k**5*cos(a)**4
    ridge=.16*np.exp(-(u/.13)**2)*sin(pi*np.clip(k*.9+.05,0,1));p=np.stack(np.broadcast_arrays(side*(5.95+r*cos(a)),y-ridge,-r*sin(a)),-1);n=normals(p,False);n=n*np.sign((n*(p-[side*6.4,5.2,0])).sum());return p,n,S
def shoulder(side=1):
    for name,m in capped(side,'velvet',.12,.52):v=m.vertices;d=np.clip((5.2-v[:,0]*side)/1.9,0,1);v[:,0]+=side*.85*d;v[:,1]+=.95*d*(v[:,1]<2);yield name,m
def petals(side=1):
    """Three bladed layers, one under the other down the arm: velvet above, black beneath, a worked border and a gold edge."""
    for j in(2,1,0):
        p,n,S=bladesheet(side,j);k=np.linspace(0,1,len(p))[:,None];u=np.linspace(-1,1,p.shape[1])[None];yield lit(p,'velvet',.18+.48*k**.7*(.66+.34*S)+.12*np.exp(-(u/.10)**2),n=n);q=p-n*(.08*np.minimum(1,.35+k))[...,None];yield lit(q,'bronze',.74-.34*k,n=-n)
        rim=np.concatenate([p[2:,0],p[-1,1:-1],p[2:,-1][::-1]]);rn=np.concatenate([n[2:,0],n[-1,1:-1],n[2:,-1][::-1]]);yield cord_(rim-rn*.04,'metal',.066,5);e=onto(p,(.62,.34,.06),.050,n)[:,2:-2];yield from trim(e,'thorn',1.9,(.02,.98),np.broadcast_to(n[-1,2:-2],e.shape));yield cord_(onto(p,(.72,),.05,n)[0,2:-2],'metal',.028,4)
        c=p.shape[1]//2;z=len(p);yield 'metal',uv(tube(p[2:,c]+n[2:,c]*.03,np.linspace(.03,.062,z-2),5),None,(.45,.95));tip=p[-1,c];d=unit(p[-1,c]-p[-3,c]);g=np.linspace(0,1,7)
        for f in(1,-1):yield from blade(tip+d*(-.30+.80*g)[:,None]+n[-1,c]*.03*f,n[-1,c]*f,np.interp(g,[0,.35,1],[.05,.17,.01]))
        yield from gem(p[-2,c]+n[-2,c]*.09,n[-2,c],.115)
        for i in(4,p.shape[1]-5):yield from gem(p[-1,i]-unit(p[-1,i]-p[-3,i])*.10+n[-1,i]*.05,n[-1,i],.075)
        if j<2:
            for s in(-1,1):b=slice(c+s*6-2,c+s*6+3);yield 'crest',piece(p[3:9,b]+n[3:9,b]*.05,n[3:9,b],np.linspace(.255,.495,5)[None],np.linspace(.34,.99,6)[:,None])
def sleeve(side=1):
    """A close crimson sleeve to the wrist. A band above the elbow, a long pointed cuff of gold and black below."""
    y=np.r_[1.2,1.55,1.9,np.linspace(2.5,10.15,17)];yield from deeper(sleeve_(side,y,.15,'velvet',None,'dark',.52,.035,n=33,cap=None),('velvet',),1.25,.56,.02);a=np.linspace(0,TAU,29)-pi/2;ax=(5.95*side,0)
    for y0,y1,o in((4.95,5.55,.215),):p=armat(side,a[None],np.array([y0,(y0+y1)/2,y1])[:,None],np.array([o,o+.02,o])[:,None]);yield from trim(p,'band',3.4,(0,1),outwards(p,True,ax))
    # The cuff: black satin, its edge in points, the longest on the back of the hand.
    b=np.linspace(0,TAU,37)[None]-pi/2;k=np.linspace(0,1,8)[:,None];g=.5+.5*cos(b-pi/2);tip=1.15*g**3+.18*abs(cos(3*(b-pi/2)))**3;top=8.30-1.15*g**4;y=top+(10.05+tip-top)*k;p=armat(side,b,np.minimum(y,11.4),.20+.13*k**2+.03*sin(pi*k));p[...,1]=y;n=outwards(p,True,ax);yield lit(p,'dark',.50+.12*cos(2*b),True,ax);yield lit(p-n*.05,'ruby',.42,n=-n)
    for q in(p[0],p[-1]):yield cord_(q+n[0]*.02,'metal',.062,5,closed=True)
    for d in((.62,.34,.06),):e=onto(p,d,.045,n);yield from trim(e,'thorn',2.4,(.02,.98),np.broadcast_to(n[-2],e.shape))
    c=18 if side>0 else 18;c=int(np.argmax(g[0]));yield from gem(p[0,c]+n[0,c]*.10+[0,.12,0],n[0,c],.15)
    m=np.linspace(0,1,11);q=armat(side,np.full(11,pi/2),7.35+m*4.05,.36);yield from blade(q,(side,0,0),.24*np.interp(m,[0,.25,.6,1],[.1,1,.65,.02]))
    for f in(-1,1):q=armat(side,pi/2+f*(.10+.75*m**1.2),8.0+m*2.35-.25*sin(pi*m),.32);yield from blade(q,unit(q-[5.95*side,0,0]*np.array([1,0,1])-q*[0,1,0]),.15*np.interp(m,[0,.25,.6,1],[.1,1,.65,.02]))
def hanging(side=1):
    """A long panel falls from the upper arm: velvet outside, black satin within, drawn out to a point."""
    u=np.linspace(-1,1,13)[None];k=np.linspace(0,1,23)[:,None];half=.62+.62*sin(pi*np.clip(k*1.02,0,1))**.8;end=1-.17*abs(u)**1.4;y=5.25+14.2*k*end;f=pleat(TAU*1.6*u+.9)*.16*ease(k*3);out=1.36+.75*ease(k*1.6)-.10*k;z=.55+1.05*ease(k*1.4)+half*u*(1-.72*ease((k-.55)/.45)**2)
    p=np.stack(np.broadcast_arrays(side*(5.95+out-.20*u*u+f),y,z),-1);n=normals(p,False);n=n*np.sign(side*n[...,0].sum());yield lit(p,'velvet',.52+.9*f-.05*abs(u),n=n);yield lit(p-n*.07,'dark',.50+.6*f,n=-n)
    rim=np.concatenate([p[:,0],p[-1,1:-1],p[:,-1][::-1]]);yield cord_(rim,'metal',.052,5)
    for j in((0,1,2),(12,11,10)):q=np.stack([p[2:-1,i]+n[2:-1,i]*.045 for i in j]);yield from trim(q,'thorn',2.4,(.0,1.),np.stack([n[2:-1,i] for i in j]))
    b=p[14:21,4:9]+n[14:21,4:9]*.05;yield 'crest',piece(b,n[14:21,4:9],np.linspace(.255,.495,5)[None],np.linspace(.99,.34,7)[:,None])
    yield from gem(p[-1,6]+[0,.10,0],(side,0,0),.12);yield drop(p[-1,6]+[0,.42,0],.13,'stone')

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
