"""Ten fans. Each has a leaf or blades of its own, its own sticks and its own handle.
A folding fan is drawn open. Its meshes keep the angle in x (-1 to 1, FULL radians each way), the distance from the pivot in y and the depth in z: the mod turns every point about the pivot to open and close it.
Nothing but the outer guards may lie further in front than z = -.12, because the mod keeps that depth for the guards.
A screen fan does not fold. Its leaf belongs to the handle, and only the stone at the pivot is on the folding bone."""
import numpy as np
from numpy import sin,cos,pi
from .modern import TAU,unit,tube,uv,orb,normals,drop
from .atelier import ease,bell,ramp,grainy,cutout
from .couturiere import Thread
from .materials import rgb
from .modern import piece,cord_
FULL=1.207;FRONT=np.array([0,0,-1.])
# ------------------------------------------------------------------ building
def sheet(a,r,z,mat,u,v):
    a,r,z=np.broadcast_arrays(*(np.asarray(q,float) for q in(a,r,z)));return mat,piece(np.stack([a,-r,z],-1),FRONT,u,np.clip(v,.02,.98))
def leaf(mat,n,r0,r1,z=-.05,deep=.05,rows=7,art=True,v=None,steps=4,wave=0.):
    """A pleated leaf. r1: its outer edge, a number or a function of the angle."""
    a=np.linspace(-1,1,n*steps+1)[None];t=np.linspace(0,1,rows)[:,None];top=r1(a) if callable(r1) else r1;f=cos(a*pi*n);r=r0+(top-r0)*t;return sheet(a,r,z+deep*f*(.35+.65*t)+wave*sin(a*7)*t,mat,(a+1)*.49+.01,(t*.96+.02+0*a) if art else (v(a,t,f) if v else .52+.26*f+.12*t))
def blade(a,rows,z,mat,v=(.35,.85),turn=0.):
    """One stick. rows: distance from the pivot and half its width there, in pixels."""
    r,w=np.array(rows,float).T;x=np.linspace(-1,1,3)[None];return sheet(a+x*(w/(np.maximum(r,.12)*FULL))[:,None]+turn*r[:,None],r[:,None],z+.012*x*x,mat,.5+.46*x,v[0]+(v[1]-v[0])*(1-abs(x-.2)**1.4)+0*r[:,None])
def line(a,pts,w,mat,z=-.10,v=.7,closed=False):
    """A flat strip on a blade. pts: pixels sideways of the middle and pixels from the pivot."""
    p=np.array(pts,float);d=np.gradient(p,axis=0)
    if closed:d=(np.roll(p[:-1],-1,0)-np.roll(p[:-1],1,0));d=np.r_[d,d[:1]]
    d=unit(d);s=np.stack([-d[:,1],d[:,0]],-1)*w;q=np.stack([p-s,p,p+s],1);r=np.maximum(q[...,1],.12);return sheet(a+q[...,0]/(r*FULL),r,z+np.array([0,-.008,0])[None],mat,np.array([[.1,.5,.9]]),v+np.array([[-.2,.2,-.08]])+0*r)
def ring_(a,x,r,rx,ry,w,mat,z=-.10,n=17,**k):b=np.linspace(0,TAU,n);return line(a,np.stack([x+rx*sin(b),r+ry*cos(b)],-1),w,mat,z,closed=True,**k)
def bead(a,x,r,s,mat,z=-.06,facet=False):
    """A small stone or pearl on the folding part."""
    m,(p)=mat,orb([0,0,0],[s,s,min(s,.055)],8,5,facet);v=p.vertices;X=x+v[:,0];R=r-v[:,1];v[:,0]=a+X/(R*FULL);v[:,1]=-R;v[:,2]+=z;return m,p
def edge(r1,n,w,mat,z=-.10,a0=-1.,a1=1.,v=.7):
    a=np.linspace(a0,a1,n);r=r1(a) if callable(r1) else r1+0*a;k=np.array([[-1],[0],[1]]);return sheet(a[None],r[None]+w*k,z-.01*(1-k*k),mat,(a[None]+1)*.49+.01,v+np.array([[-.15],[.2],[-.05]]))
def guards(rows,mat,z=-.150):
    """The outer sticks. Each has its full shape, and in front of it a narrow core that covers the folded fan."""
    for s in(-1,1):yield blade(s,rows,-.119,mat);yield blade(s,[(r,min(w,.036*r*FULL)) for r,w in rows if r>.3],z,mat)
def folding(f):
    """Keeps the depth in front for the guards. What sits on a guard stays close to its middle, or it would stand out when the fan is shut."""
    for m,p in f():
        v=p.vertices;x=abs(v[:,0])
        if abs(x.mean()-1)<.03 and v[:,2].min()<-.122:v[:,0]=np.sign(v[:,0])*np.clip(x,.96,1.04)
        else:v[:,2]=np.maximum(v[:,2],-.122)
        yield m,p
def turned(y,r,mat,n=12,flat=1.,v=(.35,.95)):
    a=np.linspace(0,TAU,n+1)[None];y=np.asarray(y,float)[:,None];r=np.asarray(r,float)[:,None];p=np.stack([r*sin(a),y+0*a,-r*cos(a)*flat],-1);m=normals(p,True);m=m*np.sign((m*(p*[1,0,1])).sum());return mat,piece(p,m,a/TAU*.96+.02,v[0]+(v[1]-v[0])*(.5+.5*cos(a-.6)))
def rivet(body,stone,size=.17):
    yield body,uv(orb([0,0,0],[.24,.24,.20],10,6),None,(.35,.95));yield stone,orb([0,0,-.19],[size,size,.11],10,6,True)
def tassel(at,length,mat,cap,n=9,wide=.15):
    x,y,z=at;yield turned([y-.13,y-.09,y+.03,y+.12,y+.16],[.04,.10,.115,.10,.09],cap,10) if x==z==0 else (cap,uv(orb([x,y,z],[.12,.15,.12],8,6),None,(.4,.95)))
    for i in range(n):b=TAU*i/n;yield cord_(np.array([[x+.05*cos(b),y+.10,z+.05*sin(b)],[x+wide*.8*cos(b),y+.10+length*.45,z+wide*.8*sin(b)],[x+wide*cos(b+.2),y+.10+length,z+wide*sin(b+.2)]]),mat,.042,4,(.4,.95))
def looped(mat,y0,y1,w,r=.04):
    """A closed loop of cord below the pivot."""
    b=np.linspace(0,TAU,21);yield mat,uv(tube(np.stack([w*sin(b),(y0+y1)/2-(y1-y0)/2*cos(b),.02+.05*sin(2*b)],-1),r,5,closed=True),None,(.4,.95))
def disc(edge_,cy,mat,back,z=-.03,thick=.06,rings=6,n=48,dome=.0,art=True):
    """A stiff leaf with two sides. edge_(b): its outline, 0 at the top."""
    b=np.linspace(0,TAU,n+1)[None];k=np.linspace(0,1,rings)[:,None]**.8;e=edge_(b);x=e*sin(b);y=e*cos(b);m=float(abs(e).max());zz=z-dome*(1-k*k);p=np.stack(np.broadcast_arrays(x*k,cy-y*k,zz),-1)
    yield mat,piece(p,FRONT,.5+.49*x*k/m,.5+.49*y*k/m);q=p+[0,0,thick+2*dome*0];yield back,piece(q,-FRONT,.5-.49*x*k/m,(.5+.49*y*k/m) if art else .55+.1*k+0*b)
def outline(edge_,cy,r,mat,z=0.,n=64,sides=6):b=np.linspace(0,TAU,n+1);e=edge_(b);return mat,uv(tube(np.stack([e*sin(b),cy-e*cos(b),z+0*b],-1),r,sides,closed=True),None,(.35,.98))
# ------------------------------------------------------------------ painting
def brush(x,y,pts,w):
    """How near each place is to a line drawn with a brush: 1 in the middle of the stroke."""
    p=np.array(pts,float);w=np.broadcast_to(np.asarray(w,float),len(p));o=np.zeros_like(x)
    for a,b,u,v in zip(p[:-1],p[1:],w[:-1],w[1:]):
        d=b-a;t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/max(1e-9,d@d),0,1);o=np.maximum(o,ease((1.15-np.hypot(x-a[0]-t*d[0],y-a[1]-t*d[1])/(u+(v-u)*t))/.35))
    return o
def bent(pts,n=24):
    p=np.array(pts,float);t=np.linspace(0,1,len(p));s=np.linspace(0,1,n);o=[]
    for i in(0,1):o.append(np.interp(s,t,p[:,i]))
    q=np.stack(o,-1)
    for _ in range(3):q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    return q
def paint(kind,color,res,deep,lit,accent,petal):
    name=kind[3:].replace('_vine','');y,x=np.mgrid[:res,:res]/res;rng,grain=grainy(res,410+sum(map(ord,name)));c,D,L,A,P=(rgb(q) for q in(color,deep,lit,accent,petal))
    def mix(img,col,m):return img+(col-img)*np.clip(m,0,1)[...,None]
    def out(img,al=255):return np.dstack((img,np.broadcast_to(np.asarray(al,float),x.shape))).clip(0,255).astype('uint8')
    if name=='moon':
        # Plum blossom before the moon, painted on silk.
        X,Y=(x-.5)*2,(y-.5)*2;d=np.hypot(X-.36,Y-.38);img=ramp(np.clip(.62+.22*Y+.10*sin(3*X+Y*2)-.18*(np.hypot(X,Y)>.93),0,1),[deep,color,lit]);img=mix(img,L,.85*ease((.34-d)/.03));img=mix(img,L,.30*bell(d-.36,.10));img=img*(1+.02*cos(TAU*110*x)*cos(TAU*110*y)+.014*grain)[...,None]
        for h,s in((-.62,.10),(-.74,.13)):img=mix(img,c*.80+D*.2,.42*ease((h+s*sin(3.1*X+9*s)-Y)/.10))
        B=[([(-1.,-.62),(-.66,-.30),(-.34,-.22),(-.05,.08),(.28,.16),(.52,.42)],[.060,.050,.042,.032,.020,.008]),([(-.62,-.29),(-.60,.05),(-.40,.34),(-.42,.62)],[.034,.028,.016,.007]),([(-.05,.08),(-.06,.34),(.10,.60)],[.022,.015,.006]),([(-.34,-.22),(.02,-.36),(.40,-.30),(.66,-.42)],[.030,.022,.014,.006]),([(.28,.16),(.56,.06),(.78,.14)],[.016,.011,.005])]
        for p,w in B:q=bent(p);ww=np.interp(np.linspace(0,1,24),np.linspace(0,1,len(w)),w);img=mix(img,A*.55,brush(X,Y,q,ww));img=mix(img,A*1.25,.6*brush(X,Y,q+[-.006,.012],ww*.35))
        for i,(u,v,r) in enumerate([(-.60,.02,.10),(-.44,.36,.12),(-.42,.62,.075),(-.06,.33,.11),(.10,.60,.085),(-.20,-.05,.10),(.26,.17,.12),(.50,.42,.09),(.03,-.36,.11),(.38,-.30,.095),(.66,-.42,.07),(.58,.06,.10),(.79,.14,.06),(-.80,-.40,.085),(-.68,.24,.06)]):
            dx,dy=X-u,Y-v;q=np.hypot(dx,dy)/r;a=np.arctan2(dy,dx)+i;rim=.66+.34*abs(cos(2.5*a))**.6;m=ease((rim-q)/.10);tone=np.clip(.45+.55*q/rim,0,1);f=ramp(tone,[petal,lit]);img=img+(f*(1-.12*bell(sin(2.5*a+pi/2*0),.18))[...,None]-img)*m[...,None];img=mix(img,A,.75*bell(q-.02,.13)+.6*bell(q-.36,.05)*(cos(9*a)>.72))
        return out(img)
    if name=='vellum':
        # Three landscapes in gilt frames. The outer edge of the leaf is y = 1.
        X=x*9.9;H=y*2.2;img=ramp(np.clip(.55+.12*sin(X*1.3)+.10*grain+.10*(H-1.1),0,1),[deep,color,lit])
        def view(cx,cy,w,h,seed):
            u=(X-cx)/w;v=(H-cy)/h;d=np.hypot(u,v)**1.0;d=(abs(u)**2.6+abs(v)**2.6)**(1/2.6);r=np.random.default_rng(seed);k=ease((1-d)/.04)
            sky=ramp(np.clip((v+.2)/1.1,0,1),['#f4e3c8','#cfdcdf','#8fb0c4']);cl=sum(np.exp(-((u-a)/.30)**2-((v-b)/.10)**2) for a,b in((-.45,.55),(.25,.68),(.62,.42)));sky=mix(sky,rgb('#fff6e6'),.65*cl)
            for lv,amp,col,f in((.16,.13,'#9db4b4',2.6),(.02,.12,'#7f9d8e',3.7),(-.16,.09,'#5f7f63',5.1)):
                e=lv+amp*sin(f*u+seed)+amp*.5*sin(2.3*f*u+2*seed);sky=mix(sky,rgb(col)*(1+.08*grain)[...,None],ease((e-v)/.03))
            water=ease((-.34+.03*sin(5*u)-v)/.03);sky=mix(sky,ramp(np.clip(.5+.3*sin(40*v+3*u)*.3-(v+.7),0,1),['#7f9fae','#bcd0d2']),water);bank=ease((-.66+.10*sin(2*u+seed)-v)/.04);sky=mix(sky,rgb('#6b7448')*(1+.16*grain)[...,None],bank)
            for tx,ty,s in((-.72,-.10,.30),(-.52,-.22,.22),(.74,-.12,.32),(.50,-.28,.16)):
                sky=mix(sky,rgb('#4b3a28'),brush(u,v,[(tx,ty-.42),(tx+.02,ty)],[.018,.010]))
                for _ in range(16):a,b=r.uniform(0,TAU),r.uniform(0,1)**.5;q=np.hypot(u-tx-s*.55*b*cos(a),(v-ty-s*.55*b*sin(a)*.8))/(s*.26);sky=mix(sky,rgb('#4f6b3c')*(.75+.5*(b*sin(a)*.5+.5)),.8*ease((1-q)/.4))
            if w>1.5:
                # A small round temple by the water.
                for q in np.linspace(-.10,.10,5):sky=mix(sky,rgb('#f3ead6'),((abs(u-.08-q)<.010)&(v>-.36)&(v<-.02)).astype(float))
                sky=mix(sky,rgb('#e6d9be'),((abs(u-.08)<.13)&(abs(v+.37)<.025)).astype(float));sky=mix(sky,rgb('#e6d9be'),((abs(u-.08)<.13)&(abs(v)<.028)).astype(float));sky=mix(sky,rgb('#a9805a'),ease((.16-np.hypot((u-.08)*1.25,np.maximum(v-.02,-9))+0*u)/.02)*(v>.02))
            return sky,k,bell(d-1.03,.030)+.55*bell(d-1.12,.014)
        gold=np.zeros_like(x)
        for a in((4.95,1.10,2.35,.84,3),(1.45,1.08,.86,.70,5),(8.45,1.08,.86,.70,8)):s,k,g=view(*a);img=img+(s-img)*k[...,None];gold=np.maximum(gold,g)
        t=Thread(res,9.9*1.4,2.2*1.4,33)
        for q in(3.45,10.4):
            for s in(-1,1):t.scroll(q,1.5,s*1.57,1.4,.9*s,.055,4);t.scroll(q,1.5,s*1.57,1.1,-1.1*s,.045,3)
            t.flower(q,1.5,.30,.3)
        for q in(.35,13.5):t.flower(q,1.5,.26);t.scroll(q,1.8,1.57,.9,.8,.045,3);t.scroll(q,1.2,-1.57,.9,.8,.045,3)
        g=np.clip(np.maximum.reduce([t.silver,.9*t.rose,gold,bell(y-.055,.012),bell(y-.935,.014),.7*bell(y-.972,.007)]),0,1);img=img*(1-.28*np.clip(np.roll(g,(3,2),(0,1))-g,0,1))[...,None];return out(mix(img,A*(.92+.10*grain+.22*np.roll(g,(-1,-1),(0,1))*g)[...,None],g))
    if name=='point':
        # Needle lace whose edge runs out in nine deep points.
        t=Thread(res,18.,6.4,57);u=x*18;v=y*6.4;s=(u%2)-1;low=4.35+1.75*(1-abs(s))**.85
        for k in range(9):
            q=1+2*k;t.flower(q,4.25,.62,.3*k,6);t.flower(q,4.25,.28,.8*k);t.dot(q,5.45,.10,'light');t.leaf(q-.28,5.0,1.95,.42);t.leaf(q+.28,5.0,1.2,.42);t.flower(q+1,2.75,.40,.5*k);t.scroll(q-.1,3.5,-2.2,1.3,.9,.060,3);t.scroll(q+.1,3.5,-.94,1.3,-.9,.060,3);t.flower(q,1.55,.30,.2*k);t.leaf(q-.45,1.1,-2.3,.35);t.leaf(q+.45,1.1,-.8,.35)
        X=u*2.4;Y=v*2.4;hexed=np.maximum.reduce([abs(cos(pi*X)),abs(cos(pi*(X*.5+Y*.866))),abs(cos(pi*(X*.5-Y*.866)))]);net=hexed>.975
        cord=np.maximum.reduce([bell(v-low+.10,.075),.9*bell(v-low+.34,.035),bell(v-.16,.10),bell(v-.52,.035)]);pic=(np.hypot(((u*3.2)%1-.5)/3.2*1.4,v-low-.02)<.10);m=np.clip(np.maximum.reduce([t.silver,.95*(t.rose>.5),cord,1.*pic]),0,1);on=((m>.42)|net)&(v<low+.11)
        img=ramp(np.clip(.42+.5*m-.35*np.clip(np.roll(m,(3,2),(0,1))-m,0,1)+.03*grain+.05*cos(TAU*70*(x+y)),0,1),[deep,color,lit]);return out(img,np.where(on,255,0))
    if name=='stars':
        # Fine net with worked stars, thicker towards the edge.
        net=np.maximum(abs(cos(TAU*(26*x+11*y))),abs(cos(TAU*(26*x-11*y))));m=np.zeros_like(x);r=np.random.default_rng(6);pts=[]
        for _ in range(900):
            u,v=r.uniform(.02,.98),r.uniform(.06,.94)
            if r.random()<.25+.75*v and all(np.hypot((u-a)*3.1,v-b)>.13 for a,b,_ in pts):pts.append((u,v,r.uniform(.026,.046)))
        for u,v,s in pts:
            dx,dy=(x-u)*3.1,y-v;d=np.hypot(dx,dy);k=d<s*1.6;a=np.arctan2(dy,dx);m=np.maximum(m,np.where(k,ease((s*(.42+.58*abs(cos(2.5*a))**3)-d)/.008),0))
        m=np.maximum.reduce([m,bell(y-.975,.018),bell(y-.93,.007),bell(y-.02,.02)]);on=(net>.935)|(m>.45);img=ramp(np.clip(.4+.3*y+.05*grain,0,1),[deep,color,color]);return out(mix(img,L*(.94+.08*grain)[...,None],m),np.where(on,255,0))
    if name=='eye':
        # One tail feather of a peacock. Its quill is x = .5 and its tip y = 1.
        X=(x-.5)*2;q=y;w=np.interp(q,[0,.12,.40,.62,.80,.94,1],[.10,.34,.52,.80,.96,.62,.06]);s=q-.34*abs(X);barb=.5+.5*cos(TAU*(40*s+1.5*np.sign(X)));loose=ease((abs(X)/np.maximum(w,.02)-.35)/.5)*(np.hypot(X/.62,(q-.77)/.20)>1);on=(abs(X)<w*(.95+.05*cos(TAU*13*s)))&((barb>.50*loose))
        img=ramp(np.clip(.30+.45*barb+.25*sin(5*q+1)+.05*grain,0,1),[deep,color,accent]);d=np.hypot(X/.60,(q-.77)/.17);heart=np.hypot(X/.24,(q-.735)/.075)+.35*np.clip((q-.735)/.05,0,1)*bell(X,.09)
        for e,col in((1.,A),(.86,D*1.2),(.80,P),(.62,rgb('#1f8f93'))):img=mix(img,col*(.86+.24*barb)[...,None],ease((e-d)/.05))
        img=mix(img,rgb('#152457')*(.9+.4*barb)[...,None],ease((1-heart)/.12));img=mix(img,L,.8*bell(X,.018+.02*(1-q))*(q<.60));return out(img,np.where(on,255,0))
    if name=='plume':
        # Half an ostrich plume: x from the quill to the edge, y from the root to the tip. Long loose barbs hang together in locks.
        s=y*15-x*(1.6+1.2*y);k=np.floor(s);g=s-k;h=(np.sin(k*12.9898)*43758.5)%1;reach=.80+.20*h;lock=sin(pi*g)**.6;fine=.5+.5*cos(TAU*(y*88-x*9+.6*sin(5*x+k)));on=(x<reach*(.55+.45*lock))&((fine>.30*ease((x-.45)/.4))|(x<.35))
        img=ramp(np.clip(.20+.52*y+.26*lock*(.35+.65*x)+.14*fine-.26*bell(x-.10,.09)*(y<.9)+.10*(h-.5),0,1),[deep,color,lit]);return out(img,np.where(on,255,0))
    if name=='shell':
        # One rib of a scallop: x across it, y from the hinge to the rim.
        X=(x-.5)*2;band=.5+.5*sin(TAU*(5.5*y**1.7+.16*X*X)+.5*sin(9*y));img=ramp(np.clip(.18+.75*y+.10*band-.10*X*X,0,1),[deep,petal,color,lit]);img=img*(.93+.10*band*y-.17*abs(X)**3+.02*grain)[...,None];img=mix(img,L,.55*bell(X+.18,.16)*(.4+.6*y));return out(mix(img,A,.35*bell(y-.93,.03)))
    if name=='glass':
        # A lancet window: leaded panes, a rose at the head.
        X=(x-.5)*2;r=np.random.default_rng(21);U=X;V=y*4.6;lead=np.maximum.reduce([bell(abs(U)-.52,.035),*(bell(V-(h+.10*np.cos(U*pi)),.035) for h in(.55,1.15,1.75,2.35,2.95)),bell(np.hypot(U,V-3.72)-.58,.045),bell(np.hypot(U,V-3.72)-.20,.035)]);an=np.arctan2(V-3.72,U);inside=np.hypot(U,V-3.72)<.58;lead=np.maximum(lead,.95*bell(sin(3*an),.13)*inside*(np.hypot(U,V-3.72)>.20));dia=np.maximum(bell((U+V*1.0)%.6-.3,.030),bell((U-V*1.0)%.6-.3,.030))*(abs(U)<.52)*(V<2.95);lead=np.maximum(lead,.9*dia)
        cell=(np.floor((U+V)/.6-.5)+2*np.floor((U-V)/.6-.5))%3;cols=np.stack([c,A,P]);img=cols[cell.astype(int)];side=abs(U)>.52;img=np.where(side[...,None],D*1.15,img);img=np.where(inside[...,None],np.where((np.hypot(U,V-3.72)<.20)[...,None],L,cols[(np.floor(an/(pi/3))%3).astype(int)]),img);glow=.72+.38*sin(2.6*V+U*2)*.5+.22*(1-abs(U))+.05*grain;return out(mix(img*glow[...,None],rgb('#2a2118'),np.clip(lead,0,1)))
    raise KeyError(kind)
# ------------------------------------------------------------------ three of silk and paint
def moon():
    e=lambda b:2.02+0*b;cy=-3.36
    yield from disc(e,cy,'painting','silk',art=False);yield outline(e,cy,.095,'lacquer');yield 'lacquer',uv(tube(np.array([[0,-5.35,.075],[0,-3.3,.075],[0,-1.3,.06]]),.055,6),None,(.35,.95))
    # A mount shaped like a cloud, on both sides.
    for z in(-.10,.10):
        for x,y,s in((0,-1.60,.24),(-.27,-1.44,.17),(.27,-1.44,.17)):yield 'gold',uv(orb([x,y,z],[s,s,.05],10,5),None,(.4,.98))
    yield turned([-1.50,-1.36,-1.24,-1.15,-1.0,-.4,.3,1.1,1.75,1.85,1.95,2.05,2.10],[.10,.17,.17,.11,.12,.13,.15,.14,.12,.17,.17,.10,.01],'lacquer')
    for y in(-1.18,1.80):yield turned([y-.06,y-.03,y+.03,y+.06],[.12,.18,.18,.12],'gold')
    yield 'jade',orb([0,2.17,0],[.14,.13,.14],10,6,True);yield from tassel((0,2.36,0),.62,'tassel','gold')
def moonpin():yield bead(0,0,.30,.10,'jade',-.02)
def tiers():
    n=22;s1=lambda a:5.10+.22*abs(cos(a*pi*n/2+pi/2*0));s2=lambda a:3.62+.18*abs(cos(a*pi*n/2))
    yield leaf('silk',n,2.55,s1,.02,.045,5,False,wave=.0);yield edge(lambda a:s1(a)-.09,n*4+1,.045,'braid',-.045);yield edge(4.78,n*2+1,.030,'braid',-.045);yield leaf('under',n,1.62,s2,-.065,.030,5,False);yield edge(lambda a:s2(a)-.07,n*4+1,.040,'braid',-.108)
    for a in np.linspace(-1,1,n//2+1):yield blade(a,[(.05,.05),(.6,.085),(1.1,.11),(1.45,.07),(1.75,.05),(2.9,.02)],-.112,'ebony')
    yield from guards([(.05,.10),(.7,.13),(1.3,.16),(1.7,.10),(3.4,.085),(5.0,.10),(5.24,.04)],'ebony')
def tierhold():
    yield from rivet('gold','stone');yield from looped('ribbon',.12,1.05,.20,.045)
    for s in(-1,1):t=np.linspace(0,1,9);yield 'ribbon',uv(tube(np.stack([s*(.05+.34*t)+.05*sin(7*t),1.0+1.75*t-.15*s*t,.04*cos(5*t)],-1),.075,6,flat=.30),None,(.35,.95))
    yield 'ribbon',uv(orb([0,1.05,0],[.12,.10,.10],8,6),None,(.4,.9))
def vellum():
    n=18;yield leaf('painting',n,3.02,5.24,-.045,.035,6)
    for i,a in enumerate(np.linspace(-1,1,n+1)[1:-1]):
        yield blade(a,[(.05,.04),(.45,.09),(.80,.125),(1.05,.06),(1.35,.13),(1.75,.19),(2.05,.085),(2.35,.17),(2.75,.15),(3.05,.04),(5.1,.012)],-.070-.02*(i%2),'pearlshell');yield bead(a,0,1.75,.055,'gold',-.095);yield ring_(a,0,2.42,.075,.14,.018,'gold',-.105,9)
    yield from guards([(.05,.09),(.5,.13),(.95,.18),(1.25,.10),(1.75,.21),(2.2,.12),(2.8,.19),(3.6,.11),(4.6,.13),(5.15,.10),(5.32,.03)],'pearlshell')
    for s in(-1,1):
        for r,q in((.95,.07),(1.75,.09),(2.8,.08),(4.6,.055)):yield bead(s,0,r,q,'gold',-.165)
def vellumhold():
    yield from rivet('gold','stone',.15);t=np.linspace(0,1,15);yield 'gold',uv(tube(np.stack([.16*sin(TAU*t),.50-.32*cos(TAU*t),.02+0*t],-1),.045,6,closed=True),None,(.4,.98));yield 'gold',uv(tube(np.array([[0,.80,.02],[0,1.05,.02]]),.035,5),None,(.4,.9))
    for y,s in((1.18,.12),(1.45,.10),(1.68,.085)):yield 'pearl',orb([0,y,.02],[s,s,s],10,7)
    yield drop([0,2.22,.02],.20,'stone')
# ------------------------------------------------------------------ three of openwork
def brise():
    n=17;W=1.02/n
    for i,a in enumerate(np.linspace(-1,1,n)[1:-1]):
        z=-.100+.030*(i%2);w=lambda r:W*r*FULL*.96
        # The frame of the blade ends in an ogee.
        for s in(-1,1):yield line(a,[(s*w(r),r) for r in(1.0,1.8,2.8,3.8,4.55)]+[(s*w(4.55)*.80,4.85),(s*w(4.55)*.30,5.05),(0,5.30)],.034,'wood',z)
        yield blade(a,[(.05,.05),(.5,.05),(1.0,.075)],z,'wood')
        for r in(1.35,1.95,2.62,3.42,4.30):yield line(a,[(-w(r),r),(0,r+.04),(w(r),r)],.030,'wood',z)
        for r0,r1 in((1.35,1.95),(1.95,2.62),(2.62,3.42)):
            m=(r0+r1)/2;q=w(m);yield line(a,[(0,r0+.03),(q*.92,m),(0,r1),(-q*.92,m),(0,r0+.03)],.022,'wood',z,closed=True);yield bead(a,0,m,.050,'wood',z)
        b=np.linspace(0,TAU,25);q=w(3.86)*.86;yield line(a,np.stack([q*(.62+.38*cos(3*b)**2)*sin(b),3.86+.36*(.62+.38*cos(3*b)**2)*cos(b)],-1),.024,'wood',z,closed=True);yield bead(a,0,3.86,.07,'wood',z);yield ring_(a,0,4.70,.10,.15,.024,'wood',z,11)
    # The ribbon runs over one blade and under the next.
    a=np.linspace(-1,1,n*6+1)[None];k=np.array([[-1],[0],[1]]);yield sheet(a,4.08+.085*k*0+.20*0+.085*k,-.085-.030*cos(a*pi*(n-1)/2*1.),'ribbon',(a+1)*.49+.01,.62+.2*cos(a*pi*(n-1)/2)-.12*k*k)
    yield from guards([(.05,.10),(.6,.14),(1.3,.12),(2.6,.17),(3.9,.21),(4.6,.23),(5.0,.13),(5.36,.03)],'wood')
    for s in(-1,1):
        for r in(1.7,2.6,3.5,4.4):yield ring_(s,0,r,.09,.16,.026,'gold',-.165,11)
def brisehold():
    yield from rivet('gold','wood',.14);yield from looped('ribbon',.10,.75,.15);yield from tassel((0,.98,0),1.15,'ribbon','gold',11,.17)
def vandyke():
    n=18;yield leaf('lace',n,1.90,5.42,-.045,.045,8)
    for i,a in enumerate(np.linspace(-1,1,n//2+1)[1:-1]):
        yield blade(a,[(.05,.045),(.5,.06),(1.1,.085),(1.55,.06),(2.0,.045),(3.6,.024),(4.5,.010)],-.108,'ebony')
        for r in(.80,1.05,1.30,1.55,1.80):yield bead(a,0,r,.028,'silver',-.085)
    yield from guards([(.05,.09),(.8,.13),(1.7,.13),(3.0,.10),(4.3,.085),(4.75,.03)],'ebony')
    for s in(-1,1):
        t=np.linspace(0,1,25);yield line(s,np.stack([.055*sin(TAU*3*t),.7+3.4*t],-1),.018,'silver',-.170)
def vandykehold():
    yield from rivet('silver','stone',.13)
    for i in range(13):
        t=(i+.5)/13;yield 'jet',orb([.30*sin(TAU*t)*(1-.2*cos(TAU*t)),1.02-.86*cos(TAU*t),.03],[.075]*3,8,5,True)
    yield drop([0,2.28,.03],.21,'jet')
def starlit():
    n=20;r1=lambda a:4.50+.86*cos(a*pi/2)**2+.10*cos(a*pi*5)**2;yield leaf('net',n,1.75,r1,-.045,.035,7);yield edge(lambda a:r1(a)-.03,101,.050,'silver',-.090)
    for i,a in enumerate(np.linspace(-1,1,n//2+1)[1:-1]):
        top=float(r1(a));yield blade(a,[(.05,.04),(.5,.07),(1.0,.05),(1.6,.075),(1.9,.03),(top-.15,.014)],-.108,'silver')
        for s in(-1,1):t=np.linspace(0,1,9);yield line(a,np.stack([s*.17*sin(pi*t),.65+1.05*t],-1),.018,'silver',-.100)
        yield bead(a,0,1.18,.055,'stone',-.062,True);yield bead(a,0,top-.03,.085,'stone',-.062,True)
    r=np.random.default_rng(4)
    for i in range(46):a=r.uniform(-.95,.95);h=2.2+(float(r1(a))-2.6)*r.uniform(0,1)**.7;yield bead(a,0,h,r.uniform(.025,.045),'stone',-.050,True)
    e=float(r1(1.));yield from guards([(.05,.08),(.6,.12),(1.2,.09),(2.0,.12),(3.2,.08),(e-.1,.09),(e+.1,.03)],'silver')
def starhold():
    yield from rivet('silver','stone')
    for s,l in((-1,1.35),(1,1.0),(0,1.75)):
        t=np.linspace(0,1,7);yield 'silver',uv(tube(np.stack([s*.20*t,.15+l*t,.02+0*t],-1),.024,4),None,(.4,.95));x,y=s*.20,.15+l+.20;b=np.linspace(0,TAU,11)[None];q=np.where(np.arange(11)%2==0,.24,.10)[None];k=np.array([[1.],[.02]]);p=np.stack([x+q*k*sin(b),y-q*k*cos(b),.02-.06*(1-k)+0*b],-1);yield 'silver',piece(p,FRONT,b/TAU*.9+.05,.60+.30*(1-k)+0*b);yield 'silver',piece(p*[1,1,-1]+[0,0,.04],-FRONT,b/TAU*.9+.05,.60+.30*(1-k)+0*b)
# ------------------------------------------------------------------ two of feathers and shell
def plumes():
    n=9
    def plume(a,r0,r1,w,z,lean,mat='plume'):
        t=np.linspace(0,1,15)[:,None];W=w*np.interp(t,[0,.12,.35,.72,.92,1],[.10,.55,.92,1.,.78,.20]);r=r0+(r1-r0)*(1-(1-t)**1.25);m=lean*.55*ease((t-.45)/.55)**2
        for s in(-1,1):
            u=np.linspace(0,1,5)[None];R=np.maximum(.3,r+.34*W*u**1.4*(1-1.5*ease((t-.7)/.3))-.10*(t>.95));X=m+s*W*u;yield sheet(a+X/(R*FULL),R,z+.10*u*u+.05*ease((t-.75)/.25),mat,u,t*.98+.01)
        yield sheet(a+(m+.022*np.array([[-1,1]])*(1.1-t))/(r*FULL),r,z-.012,'quill',np.array([[.3,.7]]),.6+0*r)
    for i in range(n-1):a=-1+(2*i+2)/n;yield from plume(a,1.7,5.32,.98,.16,.2*np.sign(a))
    for i in range(n):a=-1+(2*i+1)/n;yield from plume(a,1.45,5.0+.12*cos(a*pi/2),.86,.0,.5*a)
    for i in range(n-1):a=-1+(2*i+2)/n;yield from plume(a*.97,1.15,3.05,.52,-.085,.3*a,'down')
    for i in range(n+1):yield blade(-1+2*i/n if 0<i<n else (-.985 if i==0 else .985),[(.05,.06),(.5,.10),(1.0,.15),(1.5,.17),(1.85,.10),(2.0,.03)],-.108,'shell')
    yield from guards([(.05,.10),(.6,.15),(1.3,.19),(2.2,.15),(3.2,.12),(3.6,.04)],'shell')
def plumehold():
    yield from rivet('gold','stone');yield turned([.18,.26,.40,.60,1.1,1.45,1.55,1.62],[.10,.16,.12,.13,.15,.13,.16,.05],'shell');yield from looped('gold',1.55,2.10,.16,.035);yield from tassel((0,2.18,0),.62,'plumecord','gold')
def scallop():
    n=11
    for i in range(n):
        a=-1+(2*i+1)/n;t=np.linspace(0,1,13)[:,None];x=np.linspace(-1,1,9)[None];w=1.10/n;top=5.02+.24*cos(a*pi/2);r=.42+(top-.42)*t+.26*np.sqrt(np.clip(1-x*x,0,1))*ease((t-.6)/.4);yield sheet(a+x*w*(.62+.38*ease(t/.25)),r,.10-.20*np.sqrt(np.clip(1-.96*x*x,0,1))*(.35+.65*t)+.03*(i%2),'shell',.5+.48*x,t*.96+.02+0*x)
        q=np.linspace(-1,1,9);yield line(a,np.stack([q*w*top*FULL*.98,top+.26*np.sqrt(1-q*q)-.015],-1),.030,'gold',-.095);yield bead(a,0,top+.22,.075,'pearl',-.060)
        yield bead(a,0,1.42,.050,'pearl',-.060)
    yield edge(1.42,61,.055,'gold',-.075)
    yield from guards([(.05,.08),(.7,.13),(1.42,.19),(2.4,.16),(3.8,.15),(4.7,.17),(5.1,.05)],'gold')
def scallophold():
    # The hinge has two ears, like that of a shell.
    x=np.linspace(-1,1,17)[None];k=np.linspace(0,1,5)[:,None];p=np.stack(np.broadcast_arrays(.62*x,-.30+.52*k*(1-.55*abs(x)),-.17-.07*(1-x*x)*(1-k)),-1);yield 'shell',piece(p,FRONT,.5+.48*x,.75-.5*k+0*x);yield 'shell',piece(p*[1,1,-1],-FRONT,.5+.48*x,.75-.5*k+0*x);yield 'pearl',orb([0,-.02,-.25],[.16,.16,.10],10,7)
    for i,s in enumerate((.09,.10,.12,.10,.09,.12,.15)):yield 'pearl',orb([.05*sin(i*1.4),.42+.27*i,.02],[s]*3,10,7)
    yield 'gold',uv(tube(np.array([[0,.15,.02],[0,1.2,.02],[0,2.2,.02]]),.025,4),None,(.4,.9));yield drop([0,2.62,.02],.17,'pearl')
# ------------------------------------------------------------------ two for the court
def peacock():
    cy=-2.05
    def feather(b,l,w,z,side):
        t=np.linspace(0,1,11)[:,None];x=np.linspace(-1,1,5)[None];d=.45+(l-.45)*t;o=.06*sin(pi*t)*(1-x*x);X=w*x;p=np.stack([d*sin(b)+X*cos(b),cy-d*cos(b)+X*sin(b),z*side-o*side+.07*t*side+0*X],-1);return 'eye',piece(p,FRONT*side,.5+.485*x,t*.97+.015)
    for z,B,l,w in((.02,np.linspace(-1.62,1.62,11),3.40,.66),(.07,np.linspace(-1.46,1.46,10),2.75,.58),(.12,np.linspace(-1.75,1.75,9),2.02,.50)):
        for b in B:
            f=1-.22*ease((abs(b)-.6)/1.1)
            for side in(1,-1):yield feather(b,l*f,w,-z,side)
    # A gilt cartouche with a great stone holds the quills, before and behind.
    for side in(1,-1):
        for r,m,z in((.74,'gold',.15),(.56,'enamel',.19)):
            b=np.linspace(0,TAU,33)[None];k=np.linspace(0,1,5)[:,None];e=r*(1+.06*cos(8*b)*(r>.7));p=np.stack(np.broadcast_arrays(e*k*sin(b),cy-e*k*cos(b)*1.12,-side*(z+.09*np.sqrt(1-k*k*.98))),-1);n=unit(np.stack(np.broadcast_arrays(.5*k*sin(b),-.5*k*cos(b),-side*1.),-1));yield m,piece(p,n,b/TAU*.9+.05,.92-.5*k+.15*cos(b-.7)*k)
        yield 'stone',orb([0,cy,-side*.29],[.30,.36,.14],12,7,True)
        for i in range(12):b=TAU*i/12;yield 'pearl',orb([.65*sin(b),cy-.73*cos(b),-side*.21],[.075]*3,8,5)
    yield turned([-1.36,-1.28,-1.12,-1.0,-.90,-.2,.4,1.2,1.62,1.72,1.86,1.98,2.06],[.10,.22,.24,.13,.14,.16,.18,.15,.13,.20,.21,.12,.01],'gold',14)
    for i in range(3):
        t=np.linspace(0,1,31);b=TAU*(t*2.2+i/3);r=.165;yield 'enamel',uv(tube(np.stack([r*sin(b),-.75+2.2*t,-r*cos(b)],-1),.030,4),None,(.4,.95))
    yield 'stone',orb([0,2.20,0],[.15,.17,.15],10,6,True)
    for s in(-1,1):
        t=np.linspace(0,1,13);q=np.stack([s*(.10+.16*t),1.80+1.05*t,.03*sin(6*t)],-1);yield 'gold',uv(tube(q,.026,4),None,(.4,.95));yield 'pearl',orb(q[-1],[.10,.11,.10],8,6)
def peacockpin():yield bead(0,0,.30,.10,'stone',-.02,True)
def cathedral():
    n=13
    for i in range(n):
        a=-1+(2*i+1)/n;z=-.070+.025*(i%2);w=.98/n;tall=4.95+.30*cos(a*pi/2);R=np.linspace(0,1,10);r=1.35+(tall-1.35)*R;spring=.72;k=np.where(R<spring,1.,np.sqrt(np.clip(1-np.clip((R-spring)/(1-spring),0,1)**1.7,0,1)));half=w*np.interp(r,[1.35,tall],[1,1])*r*FULL*k*.97
        x=np.linspace(-1,1,5)[None];yield sheet(a+x*(half/(r*FULL))[:,None],r[:,None],z,'glass',.5+.48*x,R[:,None]*.96+.02+0*x)
        for s in(-1,1):yield line(a,np.stack([s*half,r],-1),.045,'gold',z-.018)
        yield line(a,[(-w*1.35*FULL,1.35),(0,1.30),(w*1.35*FULL,1.35)],.05,'gold',z-.018)
        yield blade(a,[(.05,.05),(.5,.06),(.9,.09),(1.35,.10)],z-.018,'gold');yield ring_(a,0,1.02,.075,.12,.022,'gold',z-.024,9);yield bead(a,0,tall+.10,.075,'gold',-.060);yield bead(a,0,tall+.24,.042,'pearl',-.070)
        # Small crockets climb the arch.
        for s in(-1,1):
            for j in(7,8):yield bead(a,s*(half[j]+.05),r[j]+.03,.045,'gold',-.065)
    yield from guards([(.05,.10),(.6,.15),(1.3,.17),(1.4,.24),(2.2,.13),(3.6,.13),(4.3,.20),(4.8,.12),(5.36,.02)],'gold')
    for s in(-1,1):
        for r,q in((1.4,.09),(3.0,.06),(4.3,.085)):yield bead(s,0,r,q,'stone',-.165,True)
def cathedralhold():
    yield from rivet('gold','stone',.18);y=[.20,.28,.36,.52,.60,1.05,1.12,1.26,1.40,1.48,1.62,1.70];r=[.08,.18,.12,.13,.20,.20,.13,.22,.13,.18,.10,.01];yield turned(y,r,'gold',8)
    for i in range(4):b=TAU*(i+.5)/4;yield 'glassstone',orb([.17*sin(b),.83,-.17*cos(b)],[.07,.17,.07],6,5,True)
    yield from looped('gold',1.66,2.02,.12,.030);yield 'gold',uv(tube(np.array([[0,2.02,.02],[0,2.62,.02]]),.034,5),None,(.4,.95));yield 'gold',uv(tube(np.array([[-.17,2.20,.02],[.17,2.20,.02]]),.034,5),None,(.4,.95));yield 'pearl',orb([0,2.74,.02],[.10,.11,.10],8,6)
# ------------------------------------------------------------------
def c(color,deep,lit_,shadow=None,kind='at_cloth'):return dict(kind=kind,color=color,deep=deep,lit=lit_,**(dict(shadow=shadow) if shadow else {}))
def art(name,color,deep,lit_,accent,petal):return dict(kind='fn_'+name,color=color,deep=deep,lit=lit_,accent=accent,petal=petal)
def gem(color,deep,lit_='#ffffff'):return dict(kind='at_gem',color=color,deep=deep,lit=lit_)
GOLD=c('#c9a55a','#7a5a26','#f3dfa6',kind='at_plate');SILVER=c('#bfc2c9','#666a73','#f6f8fb',kind='at_plate');PEARL=dict(kind='pearl',color='#f4eee4')
FANS=dict(
 moon=("Plum Blossom Moon Fan",moon,moonpin,dict(painting=art('moon','#e9e2cd','#b9b294','#fbf7e8','#4a3327','#d98a97'),silk=c('#e6dfc9','#b3aa8d','#faf6e6','#9a9175'),lacquer=c('#3a1c18','#1c0c0a','#7c4a40','#120706'),gold=GOLD,jade=gem('#6fa287','#33604a','#d8f0e0'),tassel=c('#6fa287','#39604c','#a9cfb9','#264637')),dict(painting='silk',silk='silk',lacquer='lacquer',tassel='satin')),
 tiers=("Two-Tier Pleated Silk Fan",tiers,tierhold,dict(silk=c('#8f7fae','#54476f','#c9bde0','#3c3252'),under=c('#d9cfe8','#a094b8','#f7f2fd','#857a9d'),braid=c('#5b4a7c','#33284a','#9585b8','#231b35'),ebony=c('#231d28','#0f0c12','#5d5466','#09070b'),ribbon=c('#a997c9','#6b5b8c','#dcd0ef','#4d4069'),gold=GOLD,stone=gem('#8a6cc0','#432c70','#e6dbff')),dict(silk='silk',under='silk',braid='satin',ebony='lacquer',ribbon='satin')),
 vellum=("Three-Vignette Vellum Fan",vellum,vellumhold,dict(painting=art('vellum','#efe2c4','#cdb98f','#fbf3df','#b98f45','#a9654f'),pearlshell=c('#e9e6df','#b3b3b4','#ffffff','#9aa0a6'),gold=GOLD,stone=gem('#7fa0b8','#3b5668','#e3f1fa'),pearl=PEARL),dict(painting='linen',pearlshell='pearl')),
 brise=("Pierced Sandalwood Fan",brise,brisehold,dict(wood=c('#c69a6b','#84603a','#ecccA3'.lower(),'#6a4b2b'),ribbon=c('#7d9a83','#4a6350','#b7cdbb','#364a3b'),gold=GOLD),dict(wood='lacquer',ribbon='satin')),
 vandyke=("Vandyke Needle Lace Fan",vandyke,vandykehold,dict(lace=art('point_vine','#2b2730','#121015','#6d6677','#000000','#000000'),ebony=c('#1d1a1c','#0b0a0b','#575055','#060506'),silver=SILVER,stone=gem('#a62c3e','#4f0d18','#ffd3d8'),jet=gem('#2a2830','#0a090c','#b9b5c6')),dict(lace='linen',ebony='lacquer')),
 starlit=("Starlit Net Fan",starlit,starhold,dict(net=art('stars_vine','#2f4468','#1a2844','#dfe8f5','#000000','#000000'),silver=SILVER,stone=gem('#cfe0f6','#7389ad')),dict(net='linen')),
 plumes=("Ostrich Plume Fan",plumes,plumehold,dict(plume=art('plume_vine','#e3c6b6','#a07a69','#fff6ef','#000000','#000000'),down=art('plume_vine','#f3e3d8','#b89482','#ffffff','#000000','#000000'),quill=c('#d9bfa8','#9b8069','#f6e6d6'),shell=c('#8a5a2f','#3d2412','#d29b5c','#281608'),gold=GOLD,stone=gem('#d98f5c','#7d4118','#ffe6cc'),plumecord=c('#cfae9b','#93705c','#f0d9cb')),dict(plume='fur',down='fur',shell='lacquer',plumecord='satin')),
 scallop=("Scallop Shell Fan",scallop,scallophold,dict(shell=art('shell','#f0c9b8','#c58a7d','#fff4ea','#c98a6a','#e6a898'),gold=GOLD,pearl=PEARL),dict(shell='pearl')),
 peacock=("Peacock Court Screen",peacock,peacockpin,dict(eye=art('eye_vine','#2f7a4e','#12382b','#d9c58a','#b7a04a','#8a5a2a'),gold=GOLD,enamel=c('#1d4f78','#0c2740','#5f9cc9','#081a2c'),stone=gem('#2a6fb0','#0d2f57','#d6ecff'),pearl=PEARL),dict(eye='fur',enamel='lacquer')),
 cathedral=("Cathedral Window Fan",cathedral,cathedralhold,dict(glass=art('glass','#2c4f9c','#4a1a48','#f7e3a0','#a3243a','#2f7f6a'),gold=GOLD,stone=gem('#a3243a','#4d0a16','#ffd0d6'),glassstone=gem('#2c4f9c','#10234f','#cfe0ff'),pearl=PEARL),dict(glass='gem')))
parts={k:(v[1] if k in('moon','peacock') else (lambda f=v[1]:folding(f))) for k,v in FANS.items()}|{k+'_hold':v[2] for k,v in FANS.items()}
def recipes():
    R={}
    for k,(n,f,h,m,s) in FANS.items():
        stiff=k in('moon','peacock');R[k]=dict(type='8-2',name=n,pieces=[dict(id='fan',kind='fans',part=k+'_hold' if stiff else k,bone='fan'),dict(id='handle',kind='fans',part=k if stiff else k+'_hold',bone='handle')],materials=m,surfaces=s)
    return R
