"""Paints the surfaces of the dressing chamber. Everything is drawn from numbers, no outside pictures."""
import numpy as np
from .armory import noise,blur
TAU=2*np.pi
N=512
def rgb(h):h=h.lstrip('#');return np.array([int(h[i:i+2],16) for i in (0,2,4)],float)/255
def ease(a):a=np.clip(a,0,1);return a*a*(3-2*a)
def step(a,w):return np.clip(a/w+.5,0,1)
def mix(a,b,t):t=np.asarray(t);t=t[...,None] if t.ndim==2 else t;return a+(b-a)*t
def plane(n=N,m=None):
    m=m or n;y,x=np.mgrid[0:m,0:n];return (x+.5)/n,(y+.5)/m
def light(h,deep=1.):
    """Shading of a relief lit from the upper left. Wraps round, so tiles join."""
    gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0)
    return 1+np.clip((gx*.62+gy*.78)*deep,-.5,.5)
def flat(color,n=N,m=None):return np.ones((m or n,n,3))*rgb(color)

class Canvas:
    """A picture that is painted stroke by stroke. Coordinates in pixels."""
    def __init__(s,img,wrap=False):s.i=img;s.h,s.w=img.shape[:2];s.wrap=wrap
    def spot(s,x,y,r,f):
        """f(dx,dy) -> color, alpha for a window round a point."""
        places=[(x,y)]
        if s.wrap:places+=[(x+a*s.w,y+b*s.h) for a in (-1,0,1) for b in (-1,0,1) if (a or b)]
        for x,y in places:
            x0,x1=max(0,int(x-r)-1),min(s.w,int(x+r)+2);y0,y1=max(0,int(y-r)-1),min(s.h,int(y+r)+2)
            if x0>=x1 or y0>=y1:continue
            gy,gx=np.mgrid[y0:y1,x0:x1];c,a=f(gx+.5-x,gy+.5-y);a=np.clip(a,0,1)[...,None]
            s.i[y0:y1,x0:x1]=s.i[y0:y1,x0:x1]*(1-a)+c*a
    def petal(s,x,y,l,w,ang,dark,bright,alpha=1.,tip=.55,edge=None,full=.75):
        ca,sa=np.cos(ang),np.sin(ang)
        def f(dx,dy):
            u=(dx*ca+dy*sa)/l;v=(-dx*sa+dy*ca)/w
            k=np.clip(u,0,1);prof=np.sin(np.pi*k**tip)**full
            d=prof-np.abs(v);a=step(d*w,1.6)*(u>0)*(u<1)*alpha
            t=np.clip(k*.9+.18*v+.05*np.cos(v*7),0,1)[...,None]
            c=dark+(bright-dark)*t
            if edge is not None:c=c+(edge-c)*(np.clip(1-d*3.2,0,1)[...,None]*.5)
            return c,a
        s.spot(x,y,max(l,w)*1.05,f)
    def rose(s,x,y,r,color,seed=0,alpha=1.):
        g=np.random.default_rng(seed);c=rgb(color) if isinstance(color,str) else color;dark=c*np.array([.62,.50,.52]);pale=c*.55+.45
        for ring,(n,l,w,t) in enumerate(((6,1.,.56,.0),(5,.82,.52,.4),(5,.62,.42,.9),(4,.44,.34,.2),(3,.28,.25,.7))):
            for k in range(n):
                a=t+TAU*(k+g.uniform(-.12,.12))/n;q=.10*r*(ring<4)
                s.petal(x+q*np.cos(a),y+q*np.sin(a),r*l*g.uniform(.92,1.06),r*w,a,dark+(c-dark)*(.15+.11*ring),pale+(c-pale)*(.1+.14*ring),alpha,.80,pale,.42)
        s.spot(x,y,r*.13,lambda dx,dy:(dark*.9,step(r*.11-np.hypot(dx,dy),1.5)*alpha))
    def leaf(s,x,y,l,a,color='#7f8f66',alpha=1.):
        c=rgb(color) if isinstance(color,str) else color;s.petal(x,y,l,l*.26,a,c*.62,c*1.08+.05,alpha,.72)
        s.line([(x,y),(x+l*.92*np.cos(a),y+l*.92*np.sin(a))],l*.018+.35,c*.55,.6*alpha)
    def line(s,pts,w,color,alpha=1.):
        c=rgb(color) if isinstance(color,str) else color;pts=np.asarray(pts,float)
        for p,q in zip(pts[:-1],pts[1:]):
            m=(p+q)/2;r=np.hypot(*(q-p))/2+w+1;d=q-p;l=max(1e-6,d@d)
            def f(dx,dy,p=p,d=d,l=l,m=m):
                x=dx+m[0]-p[0];y=dy+m[1]-p[1];t=np.clip((x*d[0]+y*d[1])/l,0,1);return c,step(w-np.hypot(x-t*d[0],y-t*d[1]),1.2)*alpha
            s.spot(m[0],m[1],r,f)
    def dot(s,x,y,r,color,alpha=1.):
        c=rgb(color) if isinstance(color,str) else color;s.spot(x,y,r+1,lambda dx,dy:(c*(1.12-.3*(dx+dy)[...,None]/max(r,1)*.5),step(r-np.hypot(dx,dy),1.3)*alpha))
    def spray(s,x,y,size,a,color,green='#8a9870',seed=0,alpha=1.):
        """A small branch: stem, leaves, one rose, buds."""
        g=np.random.default_rng(seed);t=np.linspace(0,1,14);bend=g.uniform(-.7,.7)
        px=x+size*np.cumsum(np.cos(a+bend*t))/14;py=y+size*np.cumsum(np.sin(a+bend*t))/14
        s.line(np.stack((px,py),1),size*.010+.5,rgb(green)*.72,alpha)
        for k in range(3,13,2):
            for side in (-1,1):s.leaf(px[k],py[k],size*g.uniform(.15,.23),a+bend*t[k]+side*g.uniform(.6,1.0),rgb(green)*g.uniform(.85,1.12),alpha)
        s.rose(px[-1],py[-1],size*.19,color,seed,alpha)
        for k in (5,9):
            b=a+bend*t[k]+g.choice((-1,1))*.95;q=(px[k]+size*.24*np.cos(b),py[k]+size*.24*np.sin(b));s.line([(px[k],py[k]),q],size*.007+.4,rgb(green)*.7,alpha);s.rose(*q,size*.075,color,seed+k,alpha)

def plaster():
    x,y=plane();h=noise(N,5,1)*.6+noise(N,23,2)*.25
    return mix(rgb('#efe5d0'),rgb('#d9c8a8'),np.clip(h*.55+.1,0,1))*light(h,1.1)[...,None]
def damask():
    """Ivory silk wallpaper with a tone-in-tone palmette, thin gold veins and small dusty roses."""
    img=flat('#eee1ca');x,y=plane();h=np.zeros((N,N))
    def palmette(cx,cy,s,flip=1):
        dx=(x-cx+.5)%1-.5;dy=((y-cy+.5)%1-.5)*flip;out=np.zeros_like(x)
        for k in range(-4,5):
            a=k*.34;l=s*(1-.055*k*k*.5);u=(-dy+s*.42)*np.cos(a)+dx*np.sin(a);v=dx*np.cos(a)-(-dy+s*.42)*np.sin(a)
            t=np.clip(u/l,0,1);out=np.maximum(out,step(s*.085*np.sin(np.pi*t**.6)-np.abs(v),.006)*(u>0)*(u<l))
        r=np.hypot(dx,dy*.82);ring=step(.012-np.abs(r-s*1.12),.006)*(dy<s*.75);return np.maximum(out,ring*.8)
    h=np.maximum(palmette(.5,.27,.17),palmette(0,.77,.17));fine=(np.sin(TAU*(x*64+y*64))*.5+.5)
    img=mix(img,rgb('#d8bf94'),h*.62)*(1-.035*fine[...,None]*(1-h[...,None]))*light(blur(h,1),.35)[...,None]
    c=Canvas(img,True)
    for i,(cx,cy) in enumerate(((.5,.60),(0,.10))):
        for s in (-1,1):
            t=np.linspace(0,1,20);px=(cx+s*(.02+.21*np.sin(t*2.6)))*N;py=(cy+.16-.42*t)*N;c.line(np.stack((px,py),1),1.3,'#c9a45c',.8)
            for k in range(3,19,4):c.leaf(px[k],py[k],24,-np.pi/2+s*(.9-.1*k),'#a9ab86',.75)
            c.rose(px[-1],py[-1],15,'#d9a3a0',i*7+s+3,.92)
        c.rose(cx*N,(cy+.13)*N,25,'#cf9391',i+20,.95)
    return c.i
def wood(base='#8a5f3c',dark='#4a2c19',seed=3,rings=9):
    x,y=plane();warp=noise(N,3,seed)*1.2+blur(noise(N,7,seed+1),6)*.12
    g=np.sin(TAU*(x*rings+warp*1.5))*.5+.5;fine=noise(N,120,seed+2,2);long=np.repeat(np.repeat(noise(N,48,seed+4,2)[::16],16,0),1,1);long=blur(long,2)
    t=np.clip(.22+.34*g**2+.25*long+.12*fine,0,1);return mix(rgb(base),rgb(dark),t)*light(g*.12+fine*.10,1.0)[...,None]
def parquet():
    """Herringbone of oak staves. The pattern repeats after one tile."""
    img=np.zeros((N,N,3));w=N//8;src=wood('#a5774a','#5b3820',11,5);src2=wood('#94683f','#4e2f1b',17,6)
    yy,xx=np.mgrid[0:N,0:N];g=np.random.default_rng(5);tone=g.uniform(.80,1.10,4096)
    a=(xx//w);b=(yy//w);k=(a-b)%8
    # Eight cells long pattern: four cells lie, four cells stand.
    lie=k<4;along=np.where(lie,k*w+xx%w,(7-k)*w+yy%w);across=np.where(lie,yy%w,xx%w)
    ident=np.where(lie,((a-k)%8)*8+b%8,64+((b-(7-k))%8)*8+a%8)
    j=(across*3+ident*37)%N;i=(along+ident*61)%N
    img=np.where((ident%2)[...,None]==0,src[i,j],src2[i,j])*tone[ident][...,None]
    gap=np.minimum(np.minimum(across,w-1-across),np.minimum(along,4*w-1-along));return img*(1-.55*np.clip(1-gap/2.2,0,1))[...,None]*(1+.05*np.clip(1-np.abs(gap-4)/2,0,1))[...,None]
def velvet(color='#c08a8b',seed=7):
    n=noise(N,70,seed,3);m=noise(N,6,seed+1);return flat(color)*(.86+.20*n+.12*m)[...,None]
def gilt():
    n=noise(N,14,21);f=noise(N,90,22,2);c=mix(rgb('#a67a36'),rgb('#e9cd86'),np.clip(.35+.5*n+.2*f,0,1));return c*light(n*.35+f*.2,1.2)[...,None]
def stone():
    n=noise(N,7,31);f=noise(N,60,32,3);return mix(rgb('#d9cdb8'),rgb('#b5a58c'),np.clip(n*.6+f*.25,0,1))*light(f*.5+n*.4,1.3)[...,None]
def window():
    """Old leaded panes with a pale garden behind them."""
    x,y=plane();n=noise(N,4,41);sky=mix(rgb('#fff6e2'),rgb('#f6dfc4'),np.clip(y*1.2,0,1))
    trees=ease((y-.50+.20*n)/.22);img=mix(sky,rgb('#cfcaa0'),trees*.55);img=mix(img,rgb('#a9b487'),ease((y-.72+.12*noise(N,9,42))/.2)*.55)
    c=Canvas(img);g=np.random.default_rng(4)
    for k in range(46):c.rose(g.uniform(0,N),g.uniform(.74,1.0)*N,g.uniform(5,12),('#e4aeb0','#f2d5cc','#d38d92')[k%3],k,.55)
    u=(x*5+y*7)%1;v=(x*5-y*7)%1;d=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))
    cell=(np.floor(x*5+y*7)*13+np.floor(x*5-y*7)*7)%5;img=c.i*(.93+.028*cell)[...,None];img*=(1+.05*(noise(N,30,43)-.5))[...,None]
    return mix(img,rgb('#5b5248'),step(.045-d,.03))
def painting():
    """A walled rose garden at dusk, in the manner of an old tapestry cartoon."""
    x,y=plane();n=noise(N,5,51);img=mix(rgb('#e9c9a4'),rgb('#8f9a94'),ease(1-y*1.9));img=mix(img,rgb('#f3dcb4'),np.exp(-((x-.62)**2*9+(y-.42)**2*30))*.9)
    for k,(h,c) in enumerate(((.46,'#8c958a'),(.55,'#717f69'),(.66,'#55664c'))):img=mix(img,rgb(c),step(y-h+.07*np.sin(x*7+k*2)+.10*(noise(N,8+5*k,52+k)-.5),.01))
    # A small castle.
    for a,w,t in ((.52,.05,.36),(.585,.07,.40),(.655,.045,.33)):img=mix(img,rgb('#b9a68d')*(.9+.2*(x-a)[...,None]*8),step(w/2-np.abs(x-a),.004)*(y>t)*(y<.56));img=mix(img,rgb('#7d5a55'),step((y-t+.075)*.42-np.abs(x-a),.005)*(y<=t)*(y>t-.075))
    c=Canvas(img);g=np.random.default_rng(9)
    for k in range(120):c.leaf(g.uniform(0,N),g.uniform(.66,1.02)*N,g.uniform(12,28),g.uniform(-2.6,-.5),rgb('#61734f')*g.uniform(.7,1.2),.8)
    for k in range(60):c.rose(g.uniform(0,N),(.68+.34*g.uniform(0,1)**.8)*N,g.uniform(6,17),('#d9989a','#efd3c6','#b9666f','#f3e6d2')[k%4],k,.95)
    return c.i*light(noise(N,110,58,2)*.35,1)[...,None]*(1-.35*np.clip(((x-.5)**2+(y-.5)**2)*2.2,0,1))[...,None]
def marble():
    n=noise(N,4,61)*1.8+noise(N,13,62)*.6;v=np.exp(-np.abs(np.sin(TAU*(n*.9)))*9);return mix(rgb('#f1ebe0'),rgb('#c3b3a2'),v*.55)
def linen():
    """Ivory silk with scattered rose sprays, for the screen, cushions and drapes."""
    x,y=plane();img=flat('#f0e6d6')*(1-.03*(np.sin(TAU*x*128)*.5+.5)*(np.sin(TAU*y*128)*.5+.5))[...,None];c=Canvas(img,True)
    for k,(a,b,d) in enumerate(((.20,.42,-1.1),(.70,.92,-2.0),(.72,.36,-1.2),(.22,.93,-1.9))):c.spray(a*N,b*N,125,d,('#d39a9a','#c98488')[k%2],'#97a07e',k+3,.92)
    return c.i
def books():
    img=flat('#3a2418');c=['#7a3b3a','#8c6a45','#4f5a49','#a07a5a','#5b4358','#9b8765','#6e4a3a','#41505a'];g=np.random.default_rng(3);yy,xx=np.mgrid[0:N,0:N]
    for row in range(2):
        a=0;k=0
        while a<N-10:
            w=int(g.uniform(20,44));w=min(w,N-a);h=int(g.uniform(.74,.95)*N/2);y1=(row+1)*N//2-6;y0=y1-h;u=(xx[y0:y1,a:a+w]-a)/w
            col=rgb(c[int(g.integers(8))])*(1-.75*(2*u-1)**4)[...,None]*(.9+.2*noise(N,40,70)[y0:y1,a:a+w])[...,None];t=(yy[y0:y1,a:a+w]-y0)/h
            for q in (.12,.17,.72,.77,.88):col=mix(col,rgb('#d9b56a'),step(.010-np.abs(t-q),.008)*.85)
            img[y0:y1,a:a+w]=col;a+=w;k+=1
    return img
def blooms():
    """Quarters: blush petal, ivory petal, leaf, wax."""
    h=N//2;x,y=plane(h);out=np.zeros((N,N,3))
    vein=.5+.5*np.cos((x-.5)*70*(1.1-.5*y));out[:h,:h]=mix(rgb('#b9686f'),rgb('#eab9b4'),np.clip(y*1.15,0,1))*(.95+.07*vein)[...,None]
    out[:h,h:]=mix(rgb('#d8b48e'),rgb('#fbf1e2'),np.clip(y*1.6,0,1))*(.96+.05*vein)[...,None]
    side=np.abs(((np.abs(x-.5)*9-y*8)%1)-.5);out[h:,:h]=mix(rgb('#4f6343'),rgb('#8da073'),np.clip(.25+.6*side+.3*np.abs(x-.5),0,1));out[h:,h:]=mix(rgb('#fbf3df'),rgb('#ecd9b4'),y)
    return out
def small():
    """Quarters: flame, embers, dark iron, mirror."""
    h=N//2;x,y=plane(h);out=np.zeros((N,N,3))
    out[:h,:h]=mix(mix(rgb('#ff9c3a'),rgb('#fff1b8'),ease((y-.1)*1.7)),rgb('#6f8fd6'),ease((y-.88)/.12)*.6)
    n=noise(N,12,81)[:h,:h];out[:h,h:]=mix(rgb('#2b120b'),rgb('#ff7a2a'),np.clip(n*1.9-.6,0,1))
    out[h:,:h]=mix(rgb('#2f2a27'),rgb('#5d534a'),noise(N,30,82)[:h,:h]);out[h:,h:]=mix(rgb('#cfc7b8'),rgb('#f4eee2'),np.clip(.5+.5*np.sin((x+y*.6)*9+noise(N,4,83)[:h,:h]*4),0,1))
    return out
def rug(n=1024):
    """A round Aubusson rug: rose wreath, scrolls and a medallion, on ivory and faded rose."""
    x,y=plane(n);dx=x-.5;dy=y-.5;r=np.hypot(dx,dy)*2;a=np.arctan2(dy,dx);img=mix(rgb('#ecdfc8'),rgb('#e6d2bd'),noise(n,9,91))
    img=mix(img,rgb('#c4908c'),step(r-.70,.004)*step(.93-r,.004));img=mix(img,rgb('#a56f70'),step(r-.93,.004)*step(.965-r,.004));img=mix(img,rgb('#d8bd8a'),step(.006-np.abs(r-.70),.004)+step(.006-np.abs(r-.93),.004)+step(.004-np.abs(r-.60),.003))
    s=.5+.5*np.cos(a*24);img=mix(img,rgb('#d8bd8a'),step(.010-np.abs(r-(.735+.030*s)),.005)*.9)
    img=mix(img,rgb('#d3aaa0'),step(.30+.035*np.cos(a*8)-r,.004));img=mix(img,rgb('#d8bd8a'),step(.006-np.abs(r-(.30+.035*np.cos(a*8))),.004))
    c=Canvas(img)
    for k in range(16):
        t=TAU*k/16
        for side in (-1,1):
            q=np.linspace(0,1,12);ang=t+side*(.03+.15*q);rad=(.835+.045*np.sin(q*np.pi*1.4)*side)*n/2;c.line(np.stack((n/2+rad*np.cos(ang),n/2+rad*np.sin(ang)),1),1.8,'#e6cf9c',.9)
        c.rose(n/2*(1+.83*np.cos(t)),n/2*(1+.83*np.sin(t)),25,('#f1ddcf','#e9c3b8')[k%2],k)
    for k in range(20):
        t=TAU*k/20;px,py=n/2*(1+.475*np.cos(t)),n/2*(1+.475*np.sin(t))
        for j in range(5):c.leaf(px,py,38,t+j*1.26+.4,'#8d9a78',.95)
    for k in range(20):
        t=TAU*k/20;px,py=n/2*(1+.475*np.cos(t)),n/2*(1+.475*np.sin(t));c.rose(px,py,(29,20)[k%2],('#c57f82','#e0aca4','#f0d9c8')[k%3],k+30)
    for k in range(8):c.spray(n/2+30*np.cos(TAU*k/8),n/2+30*np.sin(TAU*k/8),100,TAU*k/8,'#b96f75','#89966f',k+60)
    c.rose(n/2,n/2,46,'#b8666e',99)
    weave=(np.sin(TAU*x*340)*.5+.5)*(np.sin(TAU*y*340)*.5+.5);return c.i*(.93+.09*weave)[...,None]*light(noise(n,60,92,2)*.3,.8)[...,None]
def tapestry(n=1024):
    """A thousand flowers round a rose tree, on faded rose."""
    img=mix(rgb('#b98685'),rgb('#a87374'),noise(n,6,101));c=Canvas(img);g=np.random.default_rng(12);spots=[]
    for k in range(900):
        x,y=g.uniform(20,n-20),g.uniform(20,n-20)
        if any((x-a)**2+(y-b)**2<62**2 for a,b in spots):continue
        spots.append((x,y));kind=k%4;col=('#f0dcc8','#e6b9ae','#d9c08e','#c9d0b2')[kind]
        for j in range(4):c.leaf(x,y+14,g.uniform(16,26),-np.pi/2+(j-1.5)*.75,rgb('#6f7f5d')*g.uniform(.85,1.2),.95)
        if kind<2:c.rose(x,y,g.uniform(9,14),col,k)
        else:
            for j in range(5):c.petal(x,y,12,5,TAU*j/5+k,rgb(col)*.8,rgb(col),1,.6)
            c.dot(x,y,3,'#d8b25e')
    # The tree.
    t=np.linspace(0,1,30);c.line(np.stack((n/2+18*np.sin(t*5),n*.90-n*.42*t),1),9,'#5f4634')
    for k in range(260):
        a=g.uniform(0,TAU);r=n*.25*np.sqrt(g.uniform(0,1));c.leaf(n/2+r*np.cos(a),n*.36+r*np.sin(a)*1.05,g.uniform(22,40),g.uniform(0,TAU),rgb('#64785a')*g.uniform(.7,1.25))
    for k in range(64):
        a=k*2.399;r=n*.245*np.sqrt((k+.5)/64);c.rose(n/2+r*np.cos(a),n*.36+r*np.sin(a)*1.05,g.uniform(17,29),('#e9b7b0','#f5e4d2','#c9777c')[k%3],k+200)
    img=c.i;x,y=plane(n);d=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))
    img=mix(img,rgb('#e3d0ae'),step(.060-d,.003));c=Canvas(img)
    for k in range(40):
        q=(k+.5)/40*4;e=int(q);f=(q-e)*n;p=[(f,.032*n),(n-.032*n,f),(n-f,n-.032*n),(.032*n,n-f)][e];c.rose(*p,13,('#c58084','#dfaaa2')[k%2],k+400)
    img=mix(c.i,rgb('#b08a4a'),step(.003-np.abs(d-.062),.002)+step(.003-np.abs(d-.004),.002));return img*(.90+.12*(np.sin(TAU*x*256)*.5+.5)*(np.sin(TAU*y*300)*.5+.5))[...,None]
NAMES=('plaster','damask','oak','walnut','parquet','velvet','gilt','stone','window','painting','marble','linen','books','blooms','small','cream')
def job(name):
    if name=='oak':return wood()
    if name=='walnut':return wood('#6b442b','#33200f',13,7)
    if name=='cream':return velvet('#e9dcc4',9)
    return globals()[name]()
def sheet():
    """3072 x 2048: sixteen tiles, the rug and the tapestry."""
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as pool:got=dict(zip(NAMES+('rug','tapestry'),pool.map(job,NAMES+('rug','tapestry'))))
    out=np.zeros((2048,3072,3))
    for k,n in enumerate(NAMES):out[k//4*N:k//4*N+N,k%4*N:k%4*N+N]=got[n]
    out[:1024,2048:]=got['rug'];out[1024:,2048:]=got['tapestry'];return (np.clip(out,0,1)*255+.5).astype(np.uint8)
