"""Reusable Anok profile. Portrait, closed head, neck and shoulders, bare arms, and the finger-wave hairstyle."""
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

# ---------------------------------------------------------------- textiles
TOP,TALL=-8.1,8.24   # Portrait tile: X runs -4..4 and Y is measured down from y=-8.

def portrait(n,color,closed):
    v,u=np.mgrid[:n,:n]/(n-1)
    X=(u-.5)*8;Y=v*TALL+TOP+8;a=abs(X)
    skin=rgb(color);base=np.ones((n,n,1))*skin
    def paint(c,t):
        nonlocal base
        c=rgb(c) if isinstance(c,str) else c
        base=base+(c-base)*np.clip(t,0,1)[...,None]
    def spot(x,y,w,h,turn=0):
        dx,dy=a-x,Y-y;c,s=cos(turn),sin(turn)
        return exp(-((dx*c+dy*s)/w)**2-((dy*c-dx*s)/h)**2)
    def cut(t):return np.clip(.5+t*46,0,1)
    # Broad planes. Everything fades to the plain skin colour before the seam.
    paint('#8d5a3c',.42*spot(0,2.25,1.75,.95))
    paint('#2f1a14',.34*spot(3.15,3.0,.75,1.5))
    paint('#2c1712',.52*spot(2.75,5.95,1.25,.34,-.62))
    paint('#2f1913',.34*spot(2.2,7.25,1.3,.5,-.5))
    paint('#a4683d',.62*spot(2.62,4.98,.86,.25,-.42))
    paint('#d39a62',.40*spot(2.72,4.86,.46,.10,-.42))
    paint('#7c4d35',.40*spot(0,7.45,.62,.34))
    # Nose: lit bridge and tip, soft sides, wings and nostrils.
    paint('#2f1a14',.42*spot(.43,4.75,.17,.75)+.30*spot(.36,3.95,.2,.4))
    paint('#a06a46',.62*spot(0,4.72,.125,.92)+.55*spot(0,5.42,.21,.16))
    paint('#e0ae80',.42*spot(0,5.36,.09,.08))
    paint('#8a573a',.45*spot(.50,5.52,.13,.13))
    paint('#271310',.72*exp(-((np.hypot((a-.45)/1.0,(Y-5.53)/1.0)-.235)/.042)**2)*ease((a-.48)/.14)*ease((Y-5.36)/.2))
    paint('#1a0b09',.88*spot(.27,5.735,.135,.052,.22))
    paint('#2a1511',.50*spot(0,5.86,.42,.075))
    paint('#2a1511',.26*spot(0,6.08,.055,.13));paint('#8d5b40',.22*spot(.13,6.08,.05,.14))
    # Full mouth: dark liner, muted centre and a wet highlight.
    half=1.03;q=np.clip(a/half,0,1)
    line=6.615+.030*cos(5.2*a)-.045*q**3
    upper=line-.315*(1-q**1.75)**.95+.075*bell(a,.15)-.02*bell(a-.27,.17)
    lower=line+.415*(1-q**2.15)**.92
    inside=cut(half-a)
    paint('#2b1411',.45*spot(0,7.16,.55,.09))
    lip=inside*cut(Y-upper)*cut(lower-Y)
    paint('#4a2426',lip);low=inside*cut(Y-line)*cut(lower-Y)
    paint('#74403d',low*.85);paint('#a8706a',low*.55*spot(0,6.83,.50,.13))
    rim=np.minimum(abs(Y-upper),abs(Y-lower))
    paint('#220f10',lip*.78*exp(-(rim/.06)**2));paint('#220f10',lip*.55*ease((q-.62)/.38))
    paint('#e9c3b7',low*.62*(spot(.20,6.79,.15,.035)+.5*spot(.46,6.77,.12,.022)))
    paint('#8c5850',inside*cut(line-Y)*cut(Y-upper)*.40*spot(.22,6.44,.2,.05))
    paint('#120607',inside*cut(.024*(1-q**6)-abs(Y-line)))
    # Smoky sockets with a restrained bronze lid.
    c=(a-1.72)/.96;mid=4.36-.135*c
    paint('#20100d',.74*spot(1.85,4.10,1.08,.40,-.16))
    paint('#20100d',.42*spot(1.80,4.66,.86,.13,-.12))
    paint('#a96f3c',.62*spot(1.68,3.86,.62,.115,-.14));paint('#e2aa68',.34*spot(1.58,3.88,.3,.05,-.14))
    paint('#c98d55',.42*spot(.80,4.42,.10,.12))
    hi=mid-.405*(1-abs(np.clip(c+.06,-1,1))**2.3);lo=mid+.225*(1-np.clip(c,-1,1)**2)
    width=cut((1-abs(c))*.96)
    paint('#120808',width*cut(.026-abs(Y-(hi-.165-.03*c)))*.75)
    if closed:
        lid=mid+.155*(1-np.clip(c,-1,1)**2)
        paint('#6e4224',width*cut(Y-hi)*cut(lid-Y));paint('#c4854a',width*cut(Y-hi)*cut(lid-Y)*.72*spot(1.70,4.30,.55,.12,-.14))
        edge=lid
    else:
        eye=width*cut(Y-hi)*cut(lo-Y)
        paint(rgb('#e4d8ce')*np.clip(.66+.5*(Y-hi)/.3,.5,1)[...,None],eye)
        dx,dy=a-1.735,Y-4.305;r=np.hypot(dx,dy)/.372;th=np.arctan2(dy,dx)
        iris=np.ones((n,n,1))*rgb('#3a2012')
        glow=np.clip((dy+.12)*2.6,0,1)*(.75+.25*cos(17*th))
        iris=iris+(rgb('#a06a35')-iris)*glow[...,None]
        for tone,t in (('#150a07',np.clip((r-.80)*5,0,1)*.92),('#070303',cut(.44-r)),('#120808',.6*np.clip(1-(Y-hi)*5,0,1))):
            iris=iris+(rgb(tone)-iris)*t[...,None]
        paint(iris,eye*cut((1-r)*.372))
        side=np.sign(X)
        for x,y,s,o in ((-.11,-.10,.062,1),(.12,.13,.030,.6)):paint('#fff8ee',eye*o*cut(s-np.hypot(dx*side-x,dy-y)))
        paint('#1b0d0b',width*cut(.030-abs(Y-lo))*.9)
        paint('#c99a7c',eye*.5*spot(.86,4.47,.05,.05))
        edge=hi
    # Lash line, lifted wing and separated outer lashes.
    paint('#0c0506',cut(.052+.030*c-abs(Y-edge))*cut((1.02-abs(c))*.9))
    t=(a-2.42)/.72;wing=(4.21 if not closed else 4.30)-.36*t
    paint('#0c0506',cut(.062*(1-t)-abs(Y-wing))*cut(a-2.42)*cut(3.14-a))
    for j in range(6):
        x0=1.62+.21*j;k=(x0-1.72)/.96
        y0=4.36-.135*k+(.155*(1-k*k) if closed else -.405*(1-abs(k+.06)**2.3))
        s=1 if closed else -1;run=np.clip((a-x0)/.16,0,1)
        paint('#0c0506',cut(.020*(1-run)-abs(Y-(y0+s*(.02+.17*run))))*cut(a-x0)*cut(x0+.16-a)*.9)
    # Arched, tapering brows with fine hair strokes.
    p=np.clip((a-.70)/2.52,0,1)
    arch=3.52-.50*sin(np.clip(p/.66,0,1)*pi/2)**1.35+.36*np.clip((p-.66)/.34,0,1)**1.4
    thick=np.interp(p,[0,.12,.5,.72,1],[.055,.105,.105,.070,.010])
    hair=.86+.14*cos(46*a+22*Y)
    paint('#150a09',cut((thick-abs(Y-arch))*.8)*cut((a-.70)*.35)*cut(3.22-a)*hair*np.clip(.55+p*3,0,.96))
    paint('#8d5b3b',.30*exp(-((Y-arch-.21)/.07)**2)*ease((p-.35)/.3)*(p<1))
    # Fine pores, then an exact match to the skin tile along the outer edge.
    base*=1+np.random.default_rng(81).normal(0,.010,(n,n,1))
    # The jaw narrows, so follow the real edge of the face panel.
    edge=skull(np.full(n,EDGE),Y[:,0]-8)[:,0][:,None]
    t=np.clip(ease((a-np.minimum(2.45,edge-.95))/.80)+ease((.55-Y)/.5),0,1)[...,None]
    base=base*(1-t)+skin*t
    return np.dstack((base,X*0+255)).clip(0,255).astype('uint8')

def textile(kind,color,res):
    if kind in ('an_face','an_blink'):return portrait(res,color,kind=='an_blink')
    y,x=np.mgrid[:res,:res]/res;X=x*TAU;Y=y*TAU;c=rgb(color)
    rng=np.random.default_rng(120);noise=rng.normal(0,1,(res,res))
    if kind=='an_skin':
        img=c*(1+.018*cos(X)*cos(Y)+.010*noise)[...,None]
    elif kind=='an_scalp':
        img=c*(.86+.10*cos(31*X)+.06*cos(74*X)+.02*noise)[...,None]
    elif kind in ('an_wave','an_curl'):
        # Columns cross a ribbon and rows follow it. Bronze sits on the raised crest only.
        strand=.055*cos(9*X+.5*sin(3*Y))+.045*cos(21*X+sin(2*Y))+.04*cos(43*X)+.02*cos(80*X)
        crest=bell(x-.46-.05*sin(3*Y),.17)
        bend=.35+.65*(.5+.5*cos(6*Y+1.2*x))**2
        fine=.62+.38*cos(26*X+.8*sin(4*Y))
        img=c*(.52+.62*sin(pi*x)**.8+strand)[...,None]
        img+=(crest*bend*fine)[...,None]*(np.array([88,58,38]) if kind=='an_wave' else np.array([92,60,40]))
        img+=(bell(x-.43,.05)*bend**2)[...,None]*[56,45,37]
    else:raise ValueError('Unknown Anok material '+kind)
    return np.dstack((img,y*0+255)).clip(0,255).astype('uint8')

# ---------------------------------------------------------------- head
# y, half width, front depth, rear depth. Defined cheekbones over a tapering jaw.
SKULL=np.array([[-8.1,1.7,1.8,1.7],[-7.5,2.75,2.95,2.7],[-6.5,3.44,3.62,3.36],[-5.2,3.72,3.82,3.62],[-4.0,3.76,3.86,3.5],[-3.0,3.66,3.9,3.2],
                [-2.1,3.20,3.9,2.7],[-1.3,2.60,3.86,2.05],[-.7,2.05,3.80,1.45],[-.25,1.55,3.68,.85],[.02,1.12,3.42,.35],[.12,.75,3.0,-.2]])
def curve(table,y):
    """Smooth monotone reading of a profile table."""
    k=np.interp(y,table[:,0],np.arange(len(table)));n=len(table)
    i=np.clip(k.astype(int),0,n-2);s=(k-i)[...,None]
    m=np.gradient(table[:,1:],axis=0);p=table[:,1:]
    return np.moveaxis(p[i]*(1-s)**2*(1+2*s)+p[i+1]*s*s*(3-2*s)+s*(1-s)*((1-s)*m[i]-s*m[i+1]),-1,0)
def relief(x,y):
    """Shallow bridge, tip, lips, sockets and cheekbones in front of the skull."""
    a=abs(x);Y=y+8
    return (.17*bell(a,.30)*ease((Y-3.6)/1.2)*ease((5.75-Y)/.4)+.30*bell(a,.34)*bell(Y-5.42,.34)+.10*bell(a-.46,.2)*bell(Y-5.55,.2)
            +.13*bell(a,.75)*bell(Y-6.62,.36)-.035*bell(a,.8)*bell(Y-6.62,.05)-.13*bell(a-1.7,.8)*bell(Y-4.35,.42)
            +.07*bell(a-1.7,1.0)*bell(Y-3.35,.3)+.11*bell(a-2.5,.7)*bell(Y-5.0,.5)+.09*bell(a,.7)*bell(Y-7.55,.35))
def skull(a,y,off=0):
    a,y=np.broadcast_arrays(np.asarray(a,float),np.asarray(y,float))
    w,f,b=curve(SKULL,y);front=cos(a)>0
    x=(w+off)*power(sin(a),np.where(front,.66,.80))
    z=np.where(front,-(f+off)*abs(cos(a))**.66,(b+off)*abs(cos(a))**.80)
    return put([x,y,z-relief(x,y)*ease(cos(a)*3)])
def brow_point(x,y,off=0):
    """A point on the front of the face at a given x and height."""
    w=curve(SKULL,np.asarray(y,float))[0]
    a=np.arcsin(np.clip(abs(np.asarray(x)/w),0,.995)**(1/.66))*np.sign(x)
    p=skull(a,y);p[...,2]-=off
    return p
EDGE=1.10
def _head():
    # Even steps along the section, so the rounded corners never stretch.
    fine=np.linspace(-pi,pi,20001);p=skull(fine,-4.);s=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    lo,hi=np.interp([-EDGE,EDGE],fine,s);step=np.interp(np.linspace(lo,hi,45),s,fine)
    rest=np.interp((np.linspace(hi,lo+s[-1],33)[1:])%s[-1],s,fine)
    a=np.r_[step,np.where(rest<EDGE-1e-6,rest+TAU,rest)]
    y=np.r_[np.linspace(-8.1,-5.2,10)[:-1],np.linspace(-5.2,-.3,38),-.16,-.04,.06,.12]
    m=grid(skull(a[None],y[:,None]),True)
    # Round normals up under the chin so the closing patch does not show.
    return m,len(a),len(y)
def face():
    m,w,h=_head()
    p=patch(m,w,cols=slice(0,45));v=p.vertices
    v[:,3]=np.clip(v[:,0]/8+.5,0,1);v[:,4]=np.clip((v[:,1]-TOP)/TALL,0,1)
    yield 'portrait',p
def head():
    m,w,h=_head()
    yield 'skin',patch(m,w,cols=slice(44,w))
    rim=m.vertices.reshape(h,w,8)
    for row,s in ((rim[-1,:,:3],.07),(rim[0,:,:3],-.12)):
        c=row[:-1].mean(0);t=np.linspace(0,.985,6)[:,None,None]
        p=row[None]+(c-row[None])*t;p[...,1]+=s*(1-(1-t[...,0])**2)
        yield 'skin',facing(grid(p,True),[0,-4,0])
    for s in (-1,1):
        # Ear: shell, raised helix, inner fold and lobe.
        c=np.array([s*3.78,-3.72,.32])
        yield 'skin',orb(c,[.24,.86,.52],14,10)
        q=np.linspace(-.35,4.3,22)
        yield 'skin',tube(put([c[0]+s*(.17+.10*sin(q*.7)),c[1]-.10-.80*cos(q-.5)*(1-.1*q/4),c[2]+.06+.50*sin(q-.5)]),[.07,.12,.13,.12,.06],7)
        yield 'skin',tube(put([c[0]+s*.23+0*q,c[1]-.05-.44*cos(q-.2),c[2]+.02+.24*sin(q-.2)]),[.03,.075,.07,.02],6)
        yield 'skin',orb(c+[s*.06,.80,-.05],[.17,.24,.22],10,7)

# ---------------------------------------------------------------- body
# y, half width, front, rear, roundness. Shoulders slope into the arm caps.
TRUNK=np.array([[-2.0,1.50,1.32,1.72,1],[-1.0,1.44,1.28,1.68,1],[-.3,1.50,1.30,1.70,1],[.12,1.80,1.42,1.80,.98],[.42,2.75,1.56,1.90,.95],[.68,4.05,1.70,1.92,.92],
                [1.05,5.15,1.86,1.96,.90],[1.6,5.52,2.12,2.12,.84],[2.4,5.12,2.45,2.28,.78],[3.2,4.56,2.66,2.32,.74],[4.2,4.22,2.72,2.28,.72],[5.4,3.86,2.56,2.18,.72],
                [6.8,3.42,2.30,2.08,.72],[8.0,3.24,2.18,2.08,.73],[9.2,3.46,2.30,2.30,.75],[10.6,3.90,2.56,2.70,.78],[11.8,4.10,2.70,2.90,.80],[13.2,4.05,2.72,2.90,.82]])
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
def neck():
    """Neck, collarbones, chest and shoulders. Continues below every neckline in this profile."""
    y=np.r_[np.linspace(-2,-.3,6)[:-1],np.linspace(-.3,2.0,21),np.linspace(2.0,4.6,8)[1:]]
    yield 'skin',grid(trunk(evenly(np.linspace(0,1,73))[None],y[:,None]),True)
def lining():
    """Opaque modest slip from the bust to the thigh."""
    y=np.linspace(3.3,13.2,17)
    yield 'underdress',grid(trunk(evenly(np.linspace(0,1,49))[None],y[:,None],.035),True)

ARM=np.array([[.66,.08,.10],[.71,.42,.46],[.86,.76,.82],[1.15,1.03,1.09],[1.7,1.21,1.25],[2.4,1.23,1.27],[3.4,1.13,1.18],[4.6,1.03,1.07],[5.6,.99,1.02],[6.6,.98,1.01],[7.8,.89,.92],[8.8,.77,.81],[9.4,.73,.77]])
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
    y=np.r_[.66,.71,.86,1.05,np.linspace(1.3,5.4,12)]
    yield 'skin',limb(np.column_stack((y,curve(ARM,y).T)),5.95*side)
def forearm(side=1):
    s=side;cx=5.95*s;y=np.linspace(5.4,9.4,11)
    arm=np.vstack((np.column_stack((y,curve(ARM,y).T)),HAND[1:]))
    yield 'skin',limb(arm,cx)
    yield 'skin',thumb(s,cx)

# ---------------------------------------------------------------- finger waves
CENTER=np.array([0,-4.45,-.05])
def cap(d,off=0):
    """Close scalp surface along unit directions, with a compact fullness low at the back."""
    d=unit(np.asarray(d,float));p=2.45
    y=np.where(d[...,1]<0,4.02,4.0)
    r=(abs(d[...,0]/3.86)**p+abs(d[...,1]/y)**p+abs(d[...,2]/np.where(d[...,2]<0,3.86,4.0))**p)**(-1/p)
    low=np.array([0,.32,.95]);low/=np.linalg.norm(low)
    r=r+.62*exp(-((1-d@low)/.20)**1.4)
    return CENTER+d*(r+off)[...,None]
def comb(u,v):
    """Directions of the combed field. u runs hairline to nape, v from the right ear over the crown to the left."""
    u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float));s=np.sign(v);k=abs(v)
    # Hairline: rounded forehead, recessed temple, then a sideburn before the ear.
    keys=np.array([0,1,2,3,4,5,6,7])/6
    x=np.interp(k,keys,[0,.92,1.86,2.72,3.34,3.72,3.86,3.92]);y=np.interp(k,keys,[-6.72,-6.78,-6.74,-6.36,-5.65,-4.75,-3.62,-2.9]);z=np.interp(k,keys,[-3.75,-3.72,-3.45,-2.95,-2.35,-1.85,-1.42,-1.15])
    front=unit(put([s*x,y,z])-CENTER)
    x=np.interp(k,keys,[0,.45,.9,1.35,1.8,2.25,2.65,2.95]);y=np.interp(k,keys,[-1.75,-1.75,-1.78,-1.85,-1.95,-2.1,-2.3,-2.5]);z=np.interp(k,keys,[3.6,3.55,3.45,3.3,3.05,2.7,2.2,1.6])
    back=unit(put([s*x,y,z])-CENTER)
    # Two more stations carry the path over the crown, or above the ear at the sides.
    x=np.interp(k,keys,[0,1.0,1.95,2.75,3.35,3.75,3.95,4.0]);y=np.interp(k,keys,[-8.6,-8.55,-8.25,-7.6,-6.75,-5.8,-4.95,-4.3]);z=np.interp(k,keys,[-1.5,-1.45,-1.3,-1.1,-.85,-.55,-.2,.1])
    one=unit(put([s*x,y,z])-CENTER)
    x=np.interp(k,keys,[0,.85,1.65,2.35,2.95,3.35,3.6,3.7]);y=np.interp(k,keys,[-6.7,-6.6,-6.3,-5.75,-5.05,-4.35,-3.75,-3.3]);z=np.interp(k,keys,[3.35,3.3,3.15,2.9,2.55,2.15,1.75,1.4])
    two=unit(put([s*x,y,z])-CENTER)
    t=np.clip(u,0,1)*3;i=np.minimum(t.astype(int),2);r=(t-i)[...,None]
    P=np.stack([2*front-one,front,one,two,back,2*back-two]);g=lambda n:np.take_along_axis(P,(i+n)[None,...,None],0)[0]
    a,b,c,e=g(0),g(1),g(2),g(3)
    return unit(.5*(2*b+(c-a)*r+(2*a-5*b+4*c-e)*r*r+(3*b-a-3*c+e)*r**3))
def fingerwaves():
    # Dark underlayer, set just inside the hairline.
    u,v=np.meshgrid(np.linspace(0,1,49),np.linspace(.018,1,27))
    m=facing(grid(cap(comb(v,2*u-1),.09)),CENTER)
    yield 'scalp',m
    n=25;rows=46
    for i in range(n):
        q=2*i/(n-1)-1;k=sin(2.4*i+.6)
        t=np.linspace(0,1,rows);w=np.linspace(-1,1,7)
        # Neighbouring ribbons share one rhythm, so every crest nests against the next.
        phase=TAU*(3.55*t+.42*abs(q))+(.55 if q>0 else 0)+.18*k
        swing=(.046+.036*ease(t*5))*sin(phase)*ease(t*7)*(1-.35*t)
        wide=1.28/(n-1)*(1+.16*cos(phase+1.1))*np.clip(.30+t*9,0,1)*np.interp(t,[0,.9,1],[1,1,.55])
        T,W=np.meshgrid(t,w,indexing='ij')
        across=q*.95+swing[:,None]+wide[:,None]*W
        lean=.022*cos(phase)[:,None]*W
        rise=(.10+.25*(.5+.5*cos(phase-.5)))*np.clip(t*10,.12,1)*np.interp(t,[0,.93,1],[1,1,.3])*(1+.12*k)
        profile=(1-abs(W)**2.4)**.75*(1+.28*W)
        d=comb(np.clip(T+lean,0,1),across)
        yield 'wave',facing(grid(cap(d,.05+rise[:,None]*profile)),CENTER)
def babyhairs():
    """Small set curls along the forehead and temples, joined to the waves behind them."""
    def strand(points,width,n=34):
        p=path(points,n);p=brow_point(p[:,0],p[:,1],.045)
        yield 'curl',lock(p,width,n,[0,0,1],.62,sides=6)
    def spiral(x,y,r,turns,start,hand):
        t=np.linspace(0,1,20);a=start+hand*TAU*turns*t;rr=r*(1-.80*t)
        return np.column_stack((x+rr*cos(a),y+rr*sin(a)))
    # The larger curl lies left of centre. The rest are quieter and uneven.
    for x,y,r,turns,start,hand,root in ((.92,-6.38,.37,1.35,-1.9,1,(.45,-7.05)),(-.52,-6.52,.28,1.2,-1.2,-1,(-.15,-7.1)),(-1.98,-6.24,.31,1.25,-1.3,-1,(-1.62,-7.0)),(2.22,-6.16,.27,1.2,-1.9,1,(1.85,-6.85))):
        q=spiral(x,y,r,turns,start,hand)
        yield from strand(np.vstack(([root],[(np.array(root)+q[0])/2],q)),[.16,.17,.15,.125,.10,.04],46)
    for s in (-1,1):
        for x,y,k in ((2.98,-6.0,.75),(3.30,-5.25,.65),(3.50,-4.5,.55)):
            t=np.linspace(0,1,7)
            yield from strand(np.column_stack((s*(x+.36-.62*k*sin(1.9*t)+.05*sin(TAU*t)),y-.45+.95*t)),[.15,.17,.14,.09,.01],20)
parts=dict(face=face,head=head,neck=neck,lining=lining,shoulder=shoulder,forearm=forearm,fingerwaves=fingerwaves,babyhairs=babyhairs)
