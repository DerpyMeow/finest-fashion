"""The hairstyles of 3.4.4: one head of hair instead of many strands. It takes the place of `tresses` for everything that hangs or is combed.

The owner loves the hair of the older outfits and of 2.7.0, and called the thin strands of 3.4.0 straw. What those older ones do, and what every style here does:
* Few broad locks. Half a lock is one to two pixels wide. It wraps the head like a cloth, so neighbours overlap and touch, and no ground shows between them.
* Neighbours move together. One wave runs through all of the hair (`flow`), a little later from lock to lock.
* Three depths, not more: broad ones below that close the shape, the locks one sees, and a few slimmer ones on top.
* Ends belong together. Two or three locks lean to one tip (`gathered`), and the shape below them ends before they do.
* Fine hair is in the picture. The strands of the picture run on from lock to lock, and no margin is painted dark.
Model pixels, Y down, -Z forward, angles in degrees round the head: 0 in front, 90 at her left, 180 behind."""
import numpy as np
from numpy import sin,cos,pi
from .core import TAU,Mesh,grid,unit,path
from .materials import rgb
from .atelier import onhead,ease,bell
from .styles import MID,HALF,normal,line,at,rooted,both
from .tresses import napes,_noise,run,even,frame,way,cap,BROW,chain,mirrored,rope,plait,ball,tie,bun,scroll,cloud,mass,tuft,onpath,LIGHT

# ------------------------------------------------------------------ picture
def textile(kind,color='#ffffff',res=504,deep='#404040',lit='#ffffff',shadow=None,seed=0,style='straight',gleam=1.,rich=.9):
    """Left half: the hair in the light. Right half: the same hair a little deeper. Strands run from root (top) to tip without any lock drawn into them.
    A lock takes a window of it, so two neighbours never show the same strands. There is one wide soft gloss at .30 and a faint one at .70."""
    w=res//2;y,x=np.mgrid[:res,:w];x=(x+.5)/w;y=(y+.5)/res;C,D,L=rgb(color),rgb(deep),rgb(lit);out=[]
    for down in(0,1):
        k=seed*97+down*31+5;q=x+.010*sin(TAU*(.9*y+.3))+.005*sin(TAU*(2.3*y+3*x))
        tone_=.50*_noise(q,16,k)+.42*_noise(q+.02*y,37,k+1)+.34*_noise(q,80,k+2)+.26*_noise(q,150,k+3)
        if style=='coil':a=TAU*(15*y+2.4*x)+1.6*_noise(q,21,k+4);tone_=.75*tone_+.34*sin(a)
        b=1+.105*rich/.6*tone_;b*=.74+.26*ease(y/.15);b*=1-.055*down;j=.030*_noise(q,30,k+5)+.018*_noise(q,90,k+6)
        shine=(.34*bell(y-.30-j,.105)+.13*bell(y-.70+j,.13))*(.72+.42*_noise(q,44,k+7)+.22*_noise(q,110,k+8))*(1-.18*down)*gleam*.88
        i=np.where(b[...,None]<.62,D*(b[...,None]/.62),D+(C-D)*((b[...,None]-.62)/.38));i=i+(L-i)*np.clip(shine+.10*rich*ease((y-.55)/.45)*np.clip(tone_,0,1),0,.6)[...,None];out.append(i)
    i=np.concatenate(out,1);i=np.concatenate([i,np.repeat(i[:,-1:],res-i.shape[1],1)],1);return np.dstack((i,np.full((res,res),255))).clip(0,255).astype('uint8')

# ------------------------------------------------------------------ one lock
FULL=(.42,.78,.98,1.05,1.05,1.05,1.04,1.03,1.02,1.,.96,.88,.74,.52,.24)   # a lock that ends like a brush
SOFT=(.42,.78,.98,1.05,1.04,1.02,.98,.91,.79,.60,.38,.18)             # a shorter, slimmer one
HEM=(.42,.78,.98,1.05,1.05,1.05,1.04,1.03,1.02,1.01,1.,.98,.93,.82,.60,.32)    # a soft, nearly level hem
CUT=(.42,.80,1.,1.05,1.05,1.03,1.02,1.,1.,.99,.97)              # a level hem
TIP=(.42,.78,.98,1.05,1.05,1.03,.98,.91,.82,.71,.58,.44,.29,.13)   # a long soft taper
LEAF=(.08,.45,.85,1.05,1.08,1.,.84,.60,.32,.04)
WIDE=(.60,.85,1.,1.05,1.05,1.03,1.,.96,.90,.82)
SPAN=.115                                                        # how much of the picture one pixel of hair takes
# A lock begins a little across the parting and dips into it. The two sides then meet in one clean line, with no blunt root beside it.
PART,DIP,RISE=-.12,.40,.9
def height(p):
    """How far a place lies out from the head."""
    q=(np.asarray(p,float)-MID)/HALF;r=(abs(q)**3.6).sum(-1,keepdims=True)**(1/3.6);return (r-1)*np.linalg.norm(q/r*HALF,axis=-1,keepdims=True)
def thin(q,w,step,reach):
    s=np.linspace(0,1,len(q));d=np.diff(q,axis=0);L=np.linalg.norm(d,axis=1);u=unit(d+1e-9);a=np.r_[0,np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1))];W=np.interp(s,np.linspace(0,1,len(w)),w)
    c=np.r_[0,(np.minimum(a,step)/step+L/reach+abs(np.diff(W))/(.40*max(W.max(),1e-6))).cumsum()];n=int(np.clip(np.ceil(c[-1])+1,7,len(q)));return np.interp(np.linspace(0,c[-1],n),c,s)
def lock(q,w,t=0,flat=.34,out=None,cut=False,twist=0.,ribs=.10,sides=None,polish=.35,step=.24,reach=2.4,shine='head',wrap=True,u=None):
    """A broad lock along finished points. Over the head it follows the round of the head from edge to edge, further down it bends round her back.
    Its face is one vault with a few shallow ribs that wander, so it catches light like combed hair and not like a tube."""
    q=np.asarray(q,float);w=np.atleast_1d(np.asarray(w,float));w=np.r_[w,w] if len(w)==1 else w;s=np.linspace(0,1,len(q));k=thin(q,w,step,reach) if step else s;Q=np.stack([np.interp(k,s,x) for x in q.T],1)
    if out is not None and np.ndim(out)==2 and len(out)==len(s):out=np.stack([np.interp(k,s,x) for x in np.asarray(out,float).T],1)
    q,s=Q,k;W=np.interp(s,np.linspace(0,1,len(w)),w);B=W.max();tan=unit(np.gradient(q,axis=0));o=normal(q) if out is None else np.broadcast_to(unit(np.asarray(out,float)),q.shape);o=unit(o-tan*(o*tan).sum(-1,keepdims=True)+1e-9);e=np.cross(tan,o);L=run(q)
    if twist:b=twist*ease(s)[:,None];e,o=e*cos(b)+o*sin(b),o*cos(b)-e*sin(b)
    if shine=='wind':f=np.clip((o*LIGHT).sum(-1),-.4,1);v=.30+.34*(1-ease((f+.4)/1.4));a_=ease(s/.10);z_=ease((s-.86)/.14);v=(.06+(v-.06)*a_)*(1-z_)+.97*z_
    else:
        j=np.where(o[:,1]>-.42)[0];g=float(np.clip(s[j[0]] if len(j) and j[0]>0 else .22,.08,.55));v=np.interp(s,[0,g,1],[.02,.30,1.])
    if cut:q=np.vstack([q,q[-1]+tan[-1]*.10,q[-1]+tan[-1]*.13]);e=np.vstack([e,e[-1:],e[-1:]]);o=np.vstack([o,o[-1:],o[-1:]]);W=np.r_[W,W[-1]*.96,W[-1]*.90];v=np.r_[v*.97,.985,1];L=np.r_[L,L[-1]+.1,L[-1]+.13];thick=np.r_[np.ones(len(s)),.45,.03]
    elif W[-1]>.06*B:
        # The end is round, like that of a brush, and thins out.
        h=min(.75,.55*W[-1]+.12);f=np.array([.35,.65,.86,.97,1.]);q=np.vstack([q,q[-1]+tan[-1]*(h*f)[:,None]]);e=np.vstack([e,np.repeat(e[-1:],5,0)]);o=np.vstack([o,np.repeat(o[-1:],5,0)]);W=np.r_[W,W[-1]*np.array([.93,.75,.50,.24,.04])];v=np.r_[v*.96,.965,.975,.985,.995,1.];L=np.r_[L,L[-1]+h*f];thick=np.r_[np.ones(len(s)),.90,.72,.48,.24,.04]
    else:thick=np.ones(len(q))
    thick=thick*(.45+.55*ease(L/5.5) if out is None else 1.)
    # Towards the tip the hair gets thin and flat, so an end lies on its neighbour instead of standing beside it like a finger.
    if not cut:thick=thick*(1-.62*ease((L/L[-1]-.62)/.36))
    m=sides or(11 if B>1.15 else 9 if B>.7 else 7 if B>.34 else 5);a=np.sin(np.linspace(-1,1,m)*pi/2*.94)/np.sin(pi/2*.94);a=.55*a+.45*np.linspace(-1,1,m);seed=float(abs(q[-1]*[3.7,5.3,2.9]).sum()+abs(q[0]*[1.9,.7,4.1]).sum())
    z=np.maximum(0,1-abs(a)**2.5)**.62*(1+.16*sin(seed)*a)[None]
    if m>=9:
        n=2.2 if B<1.15 else 3.1;z=z*(1-ribs*(1-abs(a)**3)*(.5+.5*cos(TAU*n*.5*a[None]+seed+.55*sin(L*.33+seed)[:,None])))
    z=np.broadcast_to(z,(len(q),m))*flat*np.minimum(1.,.30+.70*W/B)[:,None]*thick[:,None]*(W[:,None]**.80*B**.02)
    # In a bend the inner edge comes no nearer to the middle of the bend than a fifth of the way, or the lock would fold over itself.
    tan=np.vstack([tan,np.repeat(tan[-1:],len(q)-len(tan),0)]);ds=np.maximum(np.gradient(L),1e-3)[:,None];K=np.gradient(tan,axis=0)/ds;K=(K*e).sum(-1);K=np.convolve(np.r_[K[:1],K[:1],K,K[-1:],K[-1:]],[.1,.2,.4,.2,.1],'valid');A=W[:,None]*a;lim=.80/np.maximum(abs(K)[:,None],1e-3);A=np.where(A*np.sign(K)[:,None]>0,np.sign(A)*lim*np.tanh(abs(A)/lim),A)
    p=q[:,None]+A[...,None]*e[:,None]
    if wrap and out is None:
        # On the head every point of the lock keeps the distance its middle has. Below, the edges fall back round her as far as a circle would.
        on=1-ease((q[:,1:2]+5.2)/2.2);hd=onhead(p,height(q)[:,None]);R=np.clip(np.hypot(q[:,0],q[:,2]-.3),3.6,6.)[:,None];bow=p-o[:,None]*(A**2/(2*R))[...,None]*.85;p=hd*on[...,None]+bow*(1-on[...,None]);O=unit(normal(p)*on[...,None]+unit(o[:,None]+e[:,None]*(A/R)[...,None])*(1-on[...,None]))
    else:O=np.broadcast_to(o[:,None],p.shape)
    front=p+O*z[...,None];back=(p-O*(.10*flat*W[:,None]*thick[:,None])[...,None])[:,[-1,m//2,0]]
    r=np.concatenate([front,back[:,1:2],front[:,:1]],1);G=grid(r,True,True);V=G.vertices;c=(p-O*(.35*W)[:,None,None]);d=np.concatenate([front-c,-O[:,m//2:m//2+1],front[:,:1]-c[:,:1]],1).reshape(-1,3)
    if (V[:,5:]*d).sum()<0:V[:,5:]*=-1;G.faces=G.faces[:,::-1]
    V[:,5:]=unit(V[:,5:]*(1-polish)+polish*unit(d+1e-9))
    x0=(seed*.6180339)%1 if u is None else u;x=x0+SPAN*np.ones(len(q))[:,None]*np.concatenate([a,[0],a[:1]])[None]*B;x=abs((x%2)-1)
    V[:,3]=.003+(t+.006+.984*x.ravel())*.4922;V[:,4]=.01+.98*np.repeat(np.clip(v,0,1),m+2);return 'hair',G
def on(q,lift):return onhead(q,np.asarray(lift,float).reshape(-1,1) if np.ndim(lift) else lift)
def hug(pts,w,t=0,lift=.12,shape=SOFT,flat=.32,sink=.25,**k):
    """A lock that stays on the head. pts: rough places. It grows out of the scalp and lies down again at its end."""
    q=even(path(np.asarray(pts,float),64),5);u=np.linspace(0,1,64);return lock(onhead(q,(lift*np.minimum(1,u*4)-sink*(1-ease(run(q)/.8)))[:,None]),np.array(shape)*w,t,flat,**k)

# ------------------------------------------------------------------ hair that hangs
def flow(q,wave,length,phase=0.,top=-4.4,grow=6.,deep=.28,a=0.,late=.9):
    """The one wave of a hairstyle. late: how much later it comes from her left round to her right, in radians for half a turn."""
    tan,o,e=frame(q);y=q[:,1];g=wave*ease((y-top)/grow);B=TAU*(y-top)/length+phase+late*a/180;return q+e*(g*sin(B))[:,None]+o*(deep*g*cos(B))[:,None]
def gathered(Q,n=3,pull=.32,since=.55,seed=0):
    """Two or three neighbours lean to one tip. Whoever stands in the middle of a group stays where they are."""
    r=np.random.default_rng(seed);i=0;u=np.linspace(0,1,len(Q[0]))
    while i<len(Q):
        m=n if r.random()<.55 else max(2,n-1);G=Q[i:i+m];c=G[len(G)//2] if len(G)>2 else sum(G)/len(G)
        for j,q in enumerate(G):Q[i+j]=q+(c-q)*[1,.0,1]*(pull*ease((u-since)/(1-since))**1.2)[:,None]
        i+=m
    return Q
def turn(q,by,since=.72):
    """The last stretch rolls in (below zero) or out."""
    u=np.linspace(0,1,len(q));o=normal(q);z=ease((u-since)/(1-since))**1.3;return q+o*(by*z)[:,None]+np.array([0,-1.,0])*(.45*abs(by)*z**2.2)[:,None]
def hairline(p=0.,n=4,w=.74,t=0,peak=-7.45,reach=4.2,low=-4.7,lift=.10,sides=(-1,1),seed=0):
    """The brow of parted hair: a few broad locks that leave the parting side by side, sweep over the forehead and run out at the temples. The lowest is the hairline."""
    for s in sides:
        d=s*reach-p;far=np.clip(abs(d)/4.2,.55,1.5)
        for i in range(n):
            up=.42*i;q=[[p+.02*s,-9.0+.03*i,-3.35+.62*i],[p+d*.13,peak-.50-up*.80,-4.05+.24*i],[p+d*.32,peak+.05-up*.98,-4.25+.10*i],[p+d*.56,peak+.66-up,-4.2+.12*i],[p+d*.80,peak+1.50-up*.95,-3.9+.22*i],[p+d*.97,low-.50-.36*i,-3.2+.38*i],[p+d*1.03,low+.55-.40*i,-2.2+.48*i]]
            yield hug(q,w*far**.35*(1-.06*i),int(i==1),lift+.07*i,(.30,.62,.92,1.04,1.05,1.0,.86,.66,.46,.26),flat=.30,sink=.16)
def seam(p):
    """The parting itself: a flat strip deep between the two sides, so one never looks through. It runs out into the crown."""
    yield hug([[p,-9.1,-3.2],[p,-9.2,-2.],[p,-9.2,-.4],[p*.8,-9.2,1.2]],.34,1,-.06,(.5,.9,1.,1.,.8,.4,.05),flat=.12,sink=.3)
def drop(p,ends,w,t=0,lay=0,vol=0.,wave=0.,length=7.,phase=0.,late=.9,top=-4.4,grow=6.,end=0.,since=.72,group=3,pull=.32,shape=FULL,cut=False,z=(-3.2,2.6),spread=.55,seed=0,flat=.34,vary=.12,uneven=.35,front=None,stray=.18,lift=.10,crown=True,deep=.28,under=0.,down=0.,**k):
    """Broad locks from a parting at p to a list of (angle, end), side by side in one depth. Those behind root across the crown, not in one point.
    end: how far the tips roll out, below zero in. spread: how wide the roots behind lie."""
    r=np.random.default_rng(seed+len(ends)*7);Q=[]
    for i,(a,y1) in enumerate(ends):
        s=1 if a>=0 else -1;f=abs(a)/180;zz=z[0]+(z[1]-z[0])*np.clip((f-.30)/.70,0,1)**.8;x=p+s*(PART+spread*max(0,(f-.62)/.38)*(1-f)*2.6)
        q=way((x,-9.2,zz),a,y1+(0 if cut else uneven*r.uniform(-1,1)),lay,vol,lift=lift,**({} if front is None else dict(front=front)))
        if vol>.12 and lift<=.2:h=height(q);c_=(1-ease((q[:,1]+9.4)/5.2))[:,None];q=q+onhead(q,h*(1-.62*c_)+.10*c_*(1+.5*(i%2)+1.7*lay))-onhead(q,h)
        u=np.linspace(0,1,len(q));q=q-normal(q)*(DIP*(1-ease(run(q)/RISE)))[:,None]
        if under:u=np.linspace(0,1,len(q));q=q-normal(q)*(under*ease((u-.52)/.48))[:,None]
        if down:q=q-normal(q)*(down*ease((np.linspace(0,1,len(q))-.55)/.45))[:,None]
        if wave:q=flow(q,wave,length,phase,top,grow,deep,a,late)
        if stray:tan,o,e=frame(q);u=np.linspace(0,1,len(q));g=stray*ease((y1+1)/9)*ease((q[:,1]+3)/6);h=a*.021+lay*2.3+phase;q=q+e*(g*sin(TAU*.62*u+h))[:,None]
        if end:q=turn(q,end*(1+.15*r.uniform(-1,1)),since)
        Q.append(q)
    if group and not cut:Q=gathered(Q,group,pull,seed=seed+3)
    order=sorted(range(len(Q)),key=lambda i:(i%2,i))
    for i in order:
        a=ends[i][0];W=w*(1+vary*r.uniform(-1,1));q=Q[i]
        if i%2:q=q+normal(q)*(.16*W*np.minimum(1,np.linspace(0,1,len(q))*6))[:,None]
        yield lock(q,np.array(CUT if cut else shape)*W*(1.16 if i%2 and not cut else 1),t,flat,cut=cut,**k)
def core(p,lo,hi,f,vol=0.,short=2.,n=15,rows=20,wave=0.,length=7.,phase=0.,late=.9,top=-4.4,grow=6.,z=(-3.2,2.6),both_=True,draw=.75):
    """What lies under the locks: a closed shape a good deal shorter than they are, drawn in towards its hem. It is never seen as a sheet."""
    for s in((-1,1) if both_ is True else(both_,)):
        R=[]
        for a in np.linspace(lo,hi,n):
            g=a/180;q=way((p+s*.1,-9.2,z[0]+(z[1]-z[0])*np.clip((g-.30)/.70,0,1)**.8),s*a,f(a)-short-2.2*ease((lo+34-a)/34),-1,vol)
            if wave:q=flow(q,wave,length,phase,top,grow,.28,s*a,late)
            u=np.linspace(0,1,96);q=q-normal(q)*(draw*ease((u-.55)/.45))[:,None];R.append(q[np.linspace(0,95,rows).round().astype(int)])
        q=np.array(R).transpose(1,0,2);o=normal(q);x=np.tile(abs(((np.arange(n)*.09+.3*s)%2)-1),rows)
        for d,g in((1,q),(-1,q-o*.05)):
            m=grid(g);v=m.vertices
            if (v[:,5:]*o.reshape(-1,3)).sum()*d<0:v[:,5:]*=-1;m.faces=m.faces[:,::-1]
            v[:,3]=.003+(1.006+.984*x)*.4922;v[:,4]=np.repeat(np.interp(np.linspace(0,1,rows),[0,.25,1],[.05,.30,.92]),n);yield 'hair',m
def nape(top=-3.7,lo=110,w=.86,n=5):
    """Short hair that lies close at the nape under a bob: broad locks that overlap and end in one soft low edge, not in points."""
    for k in(1,0):
        for s in(-1,1):
            for i,a in enumerate(np.linspace(lo+(0 if k else 5),178-(0 if k else 6),n+k)):e=line(a)-.02+.05*(i%2);yield hug([at(s*a,top),at(s*(a+.6),(top+e)/2),at(s*(a+1.4*(180-a)/60),e)],w*(1.12 if k else 1),1 if k else 0,.03*(1-k)+.03*(i%2)*(1-k),(.8,1.,1.04,1.04,1.02,.96,.84,.60),flat=.16)
def crown(p=0.,a0=34,n=5,w=1.15,y=-3.6,lift=.06,t=0,z=(-3.3,2.5),a1=176,to=9.):
    """The hair of the crown, combed from the parting to the ears and the nape. It belongs to the head, so nothing opens when the lengths swing.
    a0: where the first lock ends. Before 72 it ended on the brow like a badly cut fringe; the hairline and the temples have that place."""
    a0=max(a0,72);yield from drop(p,both(a0,a1,n,lambda a:min(to,max(y,float(line(a))-.1))),w,t,0,0.,group=0,stray=0,shape=WIDE,z=z,lift=lift,vary=.08,uneven=0,under=.62)

STYLES={}
def style(key,name,color,deep,lit,tex='straight',**k):
    def wrap(f):STYLES[key]=dict(name=name,color=color,deep=deep,lit=lit,tex=tex,make=f,more=k);return f
    return wrap

# ------------------------------------------------------------------ what many styles share
def fringed(y=-4.5,arch=.2,w=1.0,n=6,part=0.,wide=3.3,t=0,lift=.16,root=-1.5,curve=0.,uneven=.16):
    """A full soft fringe: broad overlapping locks that thin out into each other just above the brows. No row of separate ends."""
    for k in(1,0):
        X=np.linspace(-wide,wide,n+k)
        for i,x in enumerate(X):
            g=sin(2.1*i+.7*k);e=y+arch*(abs(x)/wide)**2.4-.10*k+uneven*g;q=np.array([[part+x*.26,-9.2,root],[part*.6+x*.58,-9.1,-2.7],[x*.84,-8.2,-3.95],[x*.97+.05*g,-6.5,-4.25],[x+curve*(1 if x>0 else -1)+.16*g,e-.3,-4.25]])
            yield hug(q,w*(1.10 if k else 1+.10*g),1 if k else t,.05+(lift+.08*(i%2))*(1-k),(.40,.75,.95,1.04,1.05,1.03,1.0,.95,.86,.66),flat=.28)
def temples(p=0.,y=-1.6,w=1.05,n=3,lift=.14,sides=(-1,1),t=0,lead=0.):
    """The broad locks beside the face: from the parting along the hairline and down before the ear. The first covers the corner of the brow."""
    for s in sides:
        for i in range(n):
            j=n-1-i;yield hug([[p+(.06+.34*w)*s,-9.2,-3.1+.9*j],[p+(s*2.0-p)*.7,-8.9,-3.8+.9*j],[s*3.1,-7.5-.10*j,-4.1+.8*j-.1*lead],[s*3.95,-5.9+.05*j,-3.55+.75*j-.2*lead],[s*4.35,-4.0,-2.5+.7*j-.35*lead],[s*4.45,y-.7*j,-1.3+.65*j-.6*lead]],w*(1-.06*i),t if i!=1 else 1,lift+.08*i,FULL)
def beside(p,y,w=.95,n=3,vol=.25,a0=60,a1=86,seed=0,step=1.1,end=0.,t=0,**k):
    """What falls in front of the shoulders: three locks on each side that belong together, the inner one shortest."""
    k={'uneven':.2,'pull':.55,**k}
    for s in(-1,1):yield from drop(p,[(s*a,y-step*(n-1-i)+(.5 if s>0 else 0)) for i,a in enumerate(np.linspace(a0,a1,n))],w,t,.6,vol=vol,front=True,group=3,seed=seed+(s>0),end=end,**k)

# ---------------------------------------------------------------- the first three
@style('smoothwaves','Golden Smooth Waves','#e7c88f','#a57a42','#fff2d4')
def _():
    # Long calm waves. One slow bend runs from the shoulder to the hem, the ends gather to a few soft tips. A full soft fringe closes the brow.
    f=lambda a:11.2-2.0*((180-a)/90)**2;w=dict(wave=.85,length=7.6,top=-3.8,grow=6.5,phase=.6,late=.7,pull=.4)
    return dict(head=lambda:chain(cap(),crown(0,60,5,1.25),fringed(-4.5,.12)),
        fringe=lambda:beside(0,6.0,.80,2,.35,64,80,**{**w,'wave':.40}),
        hair=lambda:chain(core(0,86,180,f,.3,2.2,**{k:v for k,v in w.items() if k!='pull'}),drop(0,both(88,180,5,lambda a:f(a)-.7),1.80,1,0,vol=.30,seed=1,**w),drop(0,both(91,176,5,f),1.45,0,1,vol=.45,seed=2,**w),drop(0,both(104,166,3,lambda a:f(a)-1.4),.85,0,2.4,vol=.55,seed=5,group=2,**w)))
@style('glass','Long Centre-Parted Sheen','#4b3022','#23140d','#9a6c4e',gleam=1.25)
def _():
    f=lambda a:12.4-1.8*((180-a)/90)**2;w=dict(wave=.20,length=13.,top=-2.,grow=8.,phase=.4,uneven=.35,pull=.38,shape=HEM)
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),seam(0.),crown(0,48,5,1.25),temples(0.)),
        fringe=lambda:beside(0,4.2,.85,3,.2,62,84,**w),
        hair=lambda:chain(core(0,92,180,f,.0,1.9,wave=.2,length=13.),drop(0,both(88,180,5,lambda a:f(a)-.35),1.75,1,0,vol=.1,seed=1,**w),drop(0,both(90,175,5,f),1.55,0,1,vol=.2,seed=2,**w),drop(0,both(108,160,2,lambda a:f(a)-1.8),.95,0,2.0,vol=.25,seed=4,group=0,**w)))
@style('feather','Feathered Layers with a Curtain Fringe','#a9713f','#5d3718','#e5b97f')
def _():
    L=dict(wave=.30,length=9.,top=-3.,grow=7.,phase=.5)
    fr=lambda:(hug([[s*.12,-9.2,-2.3+.3*i],[s*(1.2+.1*i),-8.8,-3.75],[s*(2.4+.1*i),-7.3,-4.3],[s*(3.5+.1*i),-5.6+.1*i,-4.0],[s*(4.35+.1*i),-4.0+.6*i,-3.0],[s*(4.75+.1*i),-2.9+.9*i,-1.8]],w,t,.18+.13*i,SOFT) for s in(-1,1) for i,(w,t) in enumerate(((1.1,1),(.95,0),(.55,0))))
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),seam(0.),crown(0,50,5,1.2),fr()),
        fringe=lambda:beside(0,3.0,.90,3,.45,60,86,end=.4),
        hair=lambda:chain(core(0,94,180,lambda a:8.4,.05,2.0,wave=.22,length=9.),drop(0,both(88,180,5,lambda a:8.4-.8*((180-a)/90)**2),1.85,1,0,vol=.25,end=.3,seed=1,uneven=.45,pull=.25,shape=HEM,**L),drop(0,both(92,175,5,lambda a:6.9-.6*((180-a)/90)**2),1.45,0,1,vol=.42,end=.35,seed=2,shape=TIP,down=.05,**L),drop(0,both(94,170,4,lambda a:3.9),1.30,0,1.8,vol=.52,end=.3,seed=4,shape=TIP,down=.04,**L),drop(0,both(102,162,3,lambda a:.4),1.0,0,2.6,vol=.58,end=.2,seed=6,group=2,shape=TIP,down=.02,**L)))

# ------------------------------------------------------------------ the others that hang
def kept(k,b,settle=False,without=0):
    """A part of the style as 2.7.0 had it: knots, twists and curls that were good stay what they are.
    without: so many of the last ones are left out, thin hairs that lay on the crown."""
    from . import tresses as T
    def f():
        T.NOW.clear()
        L=list(T.STYLES[k]['make']()[b]())
        for m,g in L[:len(L)-without]:
            # Beside the crown no hair stands off by itself like a wire: whatever is loose up there comes down to the others.
            v=g.vertices.copy();q=v[:,:3];h=height(q)[:,0];on_=1-ease((q[:,1]+6.4)/2.2);# The lock comes down as a whole. Pressed point by point, locks that cross would end in one place and flicker.
            d=np.exp(-((q[:,None]-q[None])**2).sum(2)/1.2);mid=(d@h)/d.sum(1);lim=.40+.55*np.tanh(np.maximum(mid-.40,0)/1.1);H=h+np.minimum(0,lim-mid)*on_
            if settle:v[:,:3]=np.where((mid>.40)[:,None]&(on_>0)[:,None],onhead(q,H[:,None]),q)
            yield m,Mesh(v,g.faces)
    return f
def fall(p,f,w=(1.75,1.5,.92),n=(5,5,3),vol=(.12,.24,.34),less=(.45,0,1.7),a=88,short=2.0,seed=0,first=None,last=180,**k):
    """The hair behind: a closed shape, a broad depth, the depth one sees, and a few slimmer locks on top. All of it moves in one bend."""
    c={x:k[x] for x in('wave','length','phase','late','top','grow') if x in k}
    yield from core(p,a+4,last,f,vol[0]-.1,short,**c)
    for j in range(3):
        if n[j]:yield from drop(p,both(a+(0,3,14)[j],last-(0,4,20)[j],n[j],lambda x,j=j:f(x)-less[j]),w[j],int(j==0),j*1.05,vol=vol[j],seed=seed+j+1,**(k if j<2 else {**k,'group':2}))
def parted(p=0.,a0=48,**k):return chain(cap(brow=BROW),hairline(p),seam(p),crown(p,a0,5,1.25),temples(p,**k))
@style('hime','Court Lady Straight Cut','#2a2224','#120d0f','#6a5a5e')
def _():
    # Three straight lengths, each with one full edge that turns in a little: brow, cheek and waist.
    c=dict(cut=True,stray=.05,end=-.22,since=.90)
    return dict(head=lambda:chain(cap(),crown(0,58,5,1.25),fringed(-4.45,.2,uneven=.03)),
        fringe=lambda:drop(0,both(60,86,3,lambda a:-.72),1.05,0,1,vol=.15,front=True,**c),
        hair=lambda:chain(core(0,90,180,lambda a:9.8,.0,.5,draw=.25),drop(0,both(89,180,6,lambda a:9.72),1.5,1,0,vol=.05,seed=1,**c),drop(0,both(90,174,5,lambda a:9.8),1.55,0,1,vol=.12,seed=2,**c)))
@style('oneside','Screen Waves over One Shoulder','#c79a5b','#7d5527','#f3dcaa')
def _():
    def over():
        # Everything is brought round the nape to her left and falls before the shoulder as one mass in three depths.
        for lay,n,w in((0,4,1.45),(1,4,1.25),(2,2,.75)):
            Q=[]
            for i in range(n):
                f=(i+.35*(lay==2))/(n-1+.7*(lay==2));y=8.6-1.6*abs(f-.45)-.5*(lay==0)-1.4*(lay==2);q=onpath([[-1.9,-9.2,-1.5+4*f],[-3.7,-7.9,.2+3*f],[-3.5,-5.2,2.3+1.8*f],[-1.2,-3.0+.7*f,4.5+.2*f],[2.5,-2.0+.8*f,4.1],[5.0,-.5+.4*f,1.6+.4*f],[5.3-.3*f,2.2,-2.0-.7*f],[4.6-1.7*f,.5*y+1.3,-3.9],[3.9-1.4*f,y,-4.0]],42,.50,5.0,.35*f);Q.append(q+unit(q-[2.0*f,0,.3])*[1,.0,1]*(.40*lay+.14*(i%2)))
            for q in gathered(Q,2,.35,.75,lay):yield lock(q,np.array(FULL)*w,int(lay==0),.36,wrap=False)
    # On her right the hair is combed back over the ear in four pieces that lie on each other like tiles, as it always was.
    tuck=lambda:(hug([at(-a,float(line(a))+.1),at(-(a+22),-6.0+.75*i),at(-(a+52),-4.6+.62*i),at(-(a+80),-3.3+.35*i)],.82,int(i==1),.40-.07*i,SOFT,sink=.22) for i,a in enumerate((58,70,82,95)))
    # A second depth behind gives the crown its height. It starts below the first, so the parting stays one line.
    fuller=lambda:(hug([[-1.6+.45*(i-3),-9.25,1.0],at(180+(i-3)*21,-8.1),at(180+(i-3)*24,-6.2),at(180+(i-3)*24,-4.4),at(180+(i-3)*24,-2.6)],1.55,i%2,.40+.06*(i%2),(.6,.95,1.05,1.06,1.05,1.),flat=.26,sink=.45) for i in(1,3,5,0,2,4,6))
    w=dict(wave=.62,length=5.0,top=-3.4,grow=5.)
    return dict(head=lambda:chain(cap(brow=BROW),hairline(-1.9),seam(-1.9),crown(-1.9,60,6,1.2,-3.5),fuller(),temples(-1.9,-4.6,.80,2,sides=(-1,)),tuck(),swept(-1.9,4.15,-4.5)),
        fringe=lambda:drop(-1.7,[(64,5.6),(73,7.0),(82,7.8)],1.05,0,1,vol=.75,front=True,group=3,**w),hair=over)
def swept(p,x1,y1,n=4,w=1.05,lift=.30,z0=-3.0,t=0):
    """Hair laid from a deep parting over the brow to the other temple: four broad locks, each resting on the one below."""
    s=1 if x1>p else -1
    for i in range(n):
        f=i/(n-1);yield hug([[p,-9.25,z0+1.5*f],[p+(x1-p)*.30,-9.15,-3.35+1.6*f],[p+(x1-p)*.62,-8.15-.55*f,-4.15+1.2*f],[p+(x1-p)*.88,-6.5-.5*f,-4.1+1.2*f],[x1+.1*s,y1-.3*f,-3.0+1.2*f],[x1+.25*s,y1+1.3-.2*f,-1.7+1.1*f]],w*(1-.05*i),t if i!=1 else 1,lift*(1-.35*f)+.08*(i%2),FULL,flat=.36)
@style('siren','Siren Waves','#8e4a2c','#4a1f10','#d98d60')
def _():
    f=lambda a:12.4-2.2*((180-a)/90)**2;w=dict(wave=.86,length=6.9,top=-4.2,grow=6.,phase=.4,late=.8,pull=.3)
    return dict(head=lambda:parted(.7),fringe=lambda:beside(.7,7.4,.95,3,.35,62,84,**{**w,'wave':.55}),hair=lambda:fall(.7,f,vol=(.28,.40,.50),short=2.2,seed=3,**w))
@style('ringlets','Long Ringlet Fall','#6b4128','#34190c','#b98258')
def _():return dict(head=lambda:chain(cap(brow=BROW),hairline(0),crown(0,48,5,1.25),temples(0,y=-2.6)),fringe=kept('ringlets','fringe',True),hair=kept('ringlets','hair',True))
@style('pinned','Pinned-Side Spiral Curls','#7a2f2a','#3a100f','#c96f60')
def _():return dict(head=kept('pinned','head'),fringe=kept('pinned','fringe',True),hair=kept('pinned','hair',True))
@style('bouffant','Bouffant Flip','#a34a2a','#561d0c','#e69a72')
def _():
    # The lift behind the brow runs down evenly to a collar of broad ends that turn up and out in one curve.
    c=dict(since=.62,uneven=.10,stray=.0,shape=FULL,group=0)
    return dict(head=kept('bouffant','head',without=4),fringe=lambda:drop(0,both(62,86,3,lambda a:-1.3),1.15,0,1,vol=.30,front=True,end=1.0,lift=.4,**c),
        hair=lambda:chain(core(0,84,180,lambda a:-.05,.25,.4,draw=.5),drop(0,both(88,180,6,lambda a:-.6),1.45,1,0,vol=.25,end=1.0,seed=1,**c),drop(0,both(90,174,5,lambda a:-.85),1.5,0,1,vol=.36,end=1.2,seed=2,**c)))
@style('twistcrown','Rope-Twist Crown with Loose Waves','#b5803f','#6a4117','#ecc78a')
def _():
    f=lambda a:8.8-1.5*((180-a)/90)**2;w=dict(wave=.66,length=6.6,top=-3.6,grow=5.5,phase=1.,pull=.38)
    return dict(head=kept('twistcrown','head'),fringe=lambda:beside(0,2.8,.72,2,.25,74,85,**{**w,'wave':.5}),hair=lambda:fall(0,f,vol=(.15,.28,.42),seed=1,**w))
@style('halfknot','Half-Up Top Knot','#d8b27a','#8d6433','#fbe9c4')
def _():
    return dict(head=kept('halfknot','head'),fringe=kept('halfknot','fringe'),hair=lambda:fall(0,lambda a:7.4-.8*((180-a)/90)**2,vol=(.05,.18,.42),end=-.35,wave=.22,length=9.,uneven=.25,seed=2,shape=HEM,pull=.25,n=(5,5,2)))
@style('wetback','Slicked-Back Long Hair','#1f1c22','#0a090c','#6e6b7a',gleam=1.15)
def _():
    return dict(head=kept('wetback','head'),fringe=lambda:iter(()),hair=lambda:fall(0,lambda a:11.0-.9*((180-a)/72)**2,w=(1.6,1.35,.85),n=(4,4,2),vol=(-.05,.05,.12),a=106,short=2.2,shape=HEM,wave=.12,length=12.,uneven=.3,seed=5))
@style('shag','Long Wolf Shag','#574238','#2a1c16','#9d8070')
def _():
    L=dict(wave=.36,length=7.,top=-3.4,grow=6.,phase=.9)
    # Short over long. A full crown, a middle that lets go of the head a little, long ends. Broad locks, every tip lies on the next length.
    return dict(head=lambda:chain(cap(),crown(0,60,5,1.2),fringed(-4.3,.5,1.0,6,uneven=.24,curve=.25),drop(0,both(62,172,4,lambda a:-2.2),1.05,0,2.2,vol=.40,shape=SOFT,seed=2,group=2)),
        fringe=lambda:beside(0,1.6,.85,3,.45,62,86,end=.5,step=1.3),
        hair=lambda:chain(core(0,94,180,lambda a:7.4,.05,2.0,wave=.3,length=7.),drop(0,both(88,180,5,lambda a:8.2-.7*((180-a)/90)**2),1.65,1,0,vol=.2,seed=1,uneven=.55,pull=.25,shape=HEM,**L),drop(0,both(91,176,5,lambda a:5.0),1.35,0,1,vol=.40,end=.3,seed=2,uneven=.6,shape=TIP,down=.05,**L),drop(0,both(94,168,4,lambda a:1.4),1.15,0,1.9,vol=.50,end=.3,seed=5,uneven=.5,shape=TIP,down=.04,**L)))
@style('blowout','Rolled Butterfly Blow-Out','#caa06a','#80582a','#f7dfb4')
def _():
    L=dict(wave=.50,length=8.4,top=-3.4,grow=6.5,phase=.7)
    # Like wings folded over each other: broad pieces that lift at the root, turn away from the face and roll back in.
    fr=lambda:(hug([[s*.1,-9.25,-2.4],[s*(1.3+.1*i),-9.05,-3.8],[s*(3.0+.12*i),-7.7,-4.15],[s*(4.1+.12*i),-6.0+.1*i,-3.6],[s*(4.7+.12*i),-4.5+.4*i,-2.6],[s*(4.95+.1*i),-3.5+.75*i,-1.3]],w,t,.46-.12*i,FULL,flat=.40) for s in(-1,1) for i,(w,t) in enumerate(((1.15,0),(1.0,1))))
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),seam(0.),crown(0,54,5,1.25),fr()),
        fringe=lambda:chain(beside(0,4.4,1.0,2,.6,68,84,end=.5),beside(0,-.2,.9,2,.9,70,84,end=.6,seed=5)),
        hair=lambda:chain(core(0,94,180,lambda a:9.,.35,2.2,wave=.4,length=8.4),drop(0,both(88,180,5,lambda a:9.2-.8*((180-a)/90)**2),1.85,1,0,shape=HEM,pull=.25,vol=.50,end=-.45,seed=1,**L),drop(0,both(91,176,5,lambda a:7.0),1.6,0,1,vol=.66,end=.45,seed=2,shape=TIP,down=.05,**L),drop(0,both(92,170,4,lambda a:3.7),1.45,0,1.8,vol=.76,end=.4,seed=4,shape=TIP,down=.04,**L),drop(0,both(100,162,3,lambda a:.2),1.1,0,2.6,vol=.82,end=.3,seed=6,group=2,shape=TIP,down=.02,**L)))
@style('lob','Collarbone Blunt Cut','#3b2a26','#1a100e','#84675c')
def _():
    c=dict(cut=True,stray=.05,end=-.32,since=.80)
    return dict(head=lambda:parted(0,y=-2.2),fringe=lambda:drop(0,both(62,86,3,lambda a:.9),1.1,0,1,vol=.14,front=True,**c),
        hair=lambda:chain(core(0,90,180,lambda a:.3,.0,.4,draw=.3),drop(0,both(88,180,6,lambda a:.25),1.4,1,0,vol=.08,seed=1,**c),drop(0,both(90,174,5,lambda a:.72),1.5,0,1,vol=.16,seed=2,**c)))
@style('pageboy','Page-Boy with a Full Fringe','#d9b987','#95703f','#fdf0d2')
def _():
    # Smooth over the crown, then one round roll inwards all the way about.
    c=dict(end=-1.0,since=.66,shape=WIDE,uneven=.05,stray=.05,group=0)
    return dict(head=lambda:chain(cap(),crown(0,60,5,1.25,-3.,to=-1.25),fringed(-4.35,.45,uneven=.06)),fringe=lambda:drop(0,both(62,86,3,lambda a:-1.5),1.15,0,1,vol=.50,front=True,**c),
        hair=lambda:chain(core(0,88,180,lambda a:-1.05,.4,.5),drop(0,both(88,180,6,lambda a:-1.08),1.4,1,0,vol=.48,seed=1,**c),drop(0,both(90,174,5,lambda a:-1.05),1.5,0,1,vol=.60,seed=2,**c)))
@style('sidewave','Deep-Parted Shoulder Waves','#6e4a33','#362014','#b98d6a')
def _():
    f=lambda a:2.6-.4*((180-a)/90)**2;w=dict(wave=.50,length=5.8,top=-4.6,grow=4.6,phase=.6,late=.7,pull=.3)
    return dict(head=lambda:chain(cap(brow=BROW),hairline(2.3),seam(2.3),crown(2.3,60,5,1.2,-2.8),swept(2.3,-4.25,-4.5,4,1.1,.42),temples(2.3,-2.4,.8,2,sides=(1,))),
        fringe=lambda:chain(drop(2.3,[(-64,1.2),(-73,2.3),(-82,2.6)],1.1,0,1,vol=.75,front=True,**w),drop(2.4,[(74,1.0),(83,1.9)],.9,0,1,vol=.25,front=True,group=2,**w)),
        hair=lambda:fall(2.3,f,vol=(.32,.48,.60),less=(.4,0,1.2),short=1.4,seed=2,**w))
@style('winged','Winged Mid-Length Sweep','#7b5a45','#3e2a1d','#c7a386')
def _():
    wing=lambda:(hug([[s*.1,-9.3,-3.0+1.25*i],[s*2.0,-9.4,-3.6+1.25*i],[s*4.0,-7.6,-3.3+1.2*i],[s*4.8,-5.6+.5*i,-2.0+1.15*i],[s*4.8,-4.6+.7*i,.0+1.*i],[s*4.4,-4.0+.85*i,2.2+.7*i]],w,t,.52-.12*i,FULL,flat=.42) for s in(-1,1) for i,(w,t) in enumerate(((1.2,0),(1.15,1),(1.15,0))))
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),seam(0.),crown(0,72,5,1.25,-4.2),temples(0,-4.4,1.05,2),wing()),fringe=lambda:iter(()),
        hair=lambda:fall(0,lambda a:3.0-.5*((180-a)/90)**2,w=(1.6,1.4,1.05),vol=(.25,.40,.55),less=(0,.7,2.6),a=92,short=1.5,end=.5,uneven=.25,seed=2,shape=HEM,pull=.22))
@style('twotwists','Twin-Twist Half-Up Waves','#e0b9a0','#a1705a','#fff0e2')
def _():
    f=lambda a:5.6-.8*((180-a)/90)**2;w=dict(wave=.58,length=6.2,top=-3.6,grow=5.,phase=.8,pull=.38)
    return dict(head=kept('twotwists','head'),fringe=kept('twotwists','fringe'),hair=lambda:fall(0,f,vol=(.15,.28,.40),seed=4,short=1.7,**w))
@style('frenchbob','Paris Bob','#241d1f','#0d090a','#6c5d62')
def _():
    f=lambda a:-1.95+.30*ease((a-95)/70);c=dict(cut=True,stray=.0,end=-.50,since=.72)
    return dict(head=lambda:chain(cap(),nape(),fringed(-4.15,.35,uneven=.03),crown(0,60,5,1.2,-3.4,to=-3.2)),fringe=lambda:drop(0,both(59,86,3,lambda a:-1.9),1.1,0,1,vol=.34,front=True,**c),
        hair=lambda:chain(core(0,88,180,f,.2,.5,draw=.4),drop(0,both(88,180,6,lambda a:f(a)-.40),1.4,1,0,vol=.32,seed=1,**c),drop(0,both(90,174,5,f),1.5,0,1,vol=.42,seed=2,**c)))
@style('aline','Swept A-Line Bob','#c9c2c4','#7f7a86','#ffffff')
def _():
    # The line rises from below the chin in front to the nape behind. Two broad rows at the back make it round there.
    f=lambda a:.6-2.35*np.clip((a-60)/120,0,1);c=dict(end=-.42,since=.74,stray=.0,cut=True)
    return dict(head=lambda:chain(cap(brow=BROW),hairline(-1.3),nape(),seam(-1.3),crown(-1.3,58,5,1.2,-3.4,to=-3.2),swept(-1.3,4.15,-4.7,4,1.0,.26),temples(-1.3,-2.6,.85,2,sides=(-1,))),
        fringe=lambda:drop(-1.3,both(60,86,3,f),1.1,0,1,vol=.25,front=True,**c),
        hair=lambda:chain(core(-1.3,88,180,f,.20,.45,draw=.45),drop(-1.3,both(88,180,6,lambda a:f(a)-.50),1.45,1,0,vol=.34,seed=1,**c),drop(-1.3,both(90,176,6,f),1.55,0,1,vol=.44,seed=2,**c)))
@style('asym','Asymmetric Tucked Bob','#5b3a5c','#2a162b','#a87fa9')
def _():
    R=lambda a:1.15-.035*(86-a) if a<88 else -.4-1.9*(a-88)/92;c=dict(end=-.45,since=.75,stray=.0,cut=True)
    tuck=lambda:(hug([[2.3,-9.2,-3.0+1.2*i],[3.5,-8.1,-3.2+1.2*i],at(66+10*i,-6.1+.1*i),at(84+9*i,-4.6+.2*i),at(103+7*i,-3.6+.35*i),at(122+6*i,-2.75+.25*i)],1.0,int(i==1),.14+.05*(i%2),SOFT,sink=.35) for i in range(4))
    return dict(head=lambda:chain(cap(brow=BROW),hairline(2.2),seam(2.2),nape(),crown(2.2,64,5,1.2,-3.6,to=-3.4),swept(2.2,-4.15,-4.2,4,1.05,.34),tuck(),temples(2.2,-4.5,.95,2,sides=(1,))),
        fringe=lambda:drop(2.2,[(-a,R(a)) for a in(60,72,85)],1.15,0,1,vol=.42,front=True,**c),
        hair=lambda:chain(core(2.2,88,180,R,.25,.5,both_=-1),core(2.2,118,180,lambda a:-2.25,.1,.4,both_=1),drop(2.2,[(-a,R(a)-.40) for a in np.linspace(89,178,6)],1.4,1,0,vol=.35,seed=1,**c),drop(2.2,[(-a,R(a)) for a in np.linspace(94,172,5)],1.45,0,1,vol=.44,seed=2,**c),drop(2.2,[(a,-2.25+.2*(a<130)) for a in(124,140,157,174)],1.15,0,1,vol=.25,seed=3,**c)))
@style('softmullet','Soft Nape-Length Cut','#8d7a6a','#4b3c30','#d8c7b5')
def _():
    return dict(head=lambda:chain(cap(),crown(0,56,5,1.15,-3.4),fringed(-4.9,.45,1.0,6,uneven=.2),drop(0,both(60,172,4,lambda a:-3.6),1.05,0,2,vol=.30,shape=SOFT,seed=2,group=2)),
        fringe=lambda:drop(0,[(66,-2.1),(-67,-2.4),(80,-2.3),(-81,-2.1)],.85,0,1,vol=.22,front=True,group=0),
        hair=lambda:chain(core(0,112,180,lambda a:1.6,-.05,1.8),drop(0,both(108,180,4,lambda a:2.3),1.40,1,0,vol=.05,end=.25,seed=3,uneven=.25,pull=.22,shape=HEM),drop(0,both(112,172,4,lambda a:.8),1.25,0,1,vol=.15,end=.35,seed=7,shape=HEM,pull=.25),drop(0,both(98,176,5,lambda a:-1.0),1.15,0,1.8,vol=.24,end=.2,seed=4,shape=TIP,down=.04)))

# ------------------------------------------------------------------ the back of the head under a low roll
def dyed(parts,light='berry',dark='wine'):
    """For the older recipes: they have one picture for each of two tones instead of one picture with two halves."""
    for _,g in parts:
        v=g.vertices.copy();x=(v[:,3]-.003)/.4922;t=x.mean()>1;v[:,3]=np.clip(x-t,.006,.994);yield (dark if t else light),Mesh(v,g.faces)
def closed(y=-2.9,z=4.55,w=1.12,lift=.15):
    """The whole back of the head as one calm surface. Broad locks leave the brow and the temples, pass over the crown and run together into the roll
    at the nape. There is no seat for a knot above it, so nothing stands up and nothing is empty."""
    from .atelier import scalped
    # Locks that cross at a low angle need short steps, or the seam between them gets teeth.
    calm=lambda *a,**k:hug(*a,step=.12,**k)
    # Of the plain head only the closed shell is needed, not the loose ends it has at the nape.
    for m,g in scalped():
        if m=='skin' or g.vertices[:,1].max()<.2:yield 'skin',g
    def run_():
        yield from chain(cap(brow=.30))
        X=np.linspace(-3.7,3.7,8)
        for k in(1,0):
            for i,x in enumerate(X if k else (X[1:]+X[:-1])/2):
                f=abs(x)/3.7;q=[[x*.92,-8.2,-3.5+.5*f],[x*.98,-9.1,-2.0],[x*1.03,-9.3,.4],[x*1.05,-8.5,2.9],[x*1.0,-6.8,4.3],[x*.72,-4.9,4.5],[x*.36,y-.6,z],[x*.20,y+.2,z]];yield calm(q,w*(1.12 if k else 1),int(k),lift*(1-k)+.05*(1-k)*(i%2),(.62,.9,1.02,1.05,1.05,1.,.86,.62,.40),flat=.30)
        for s in(-1,1):
            # Two broad ones close the corner of the brow between the fringe and the ear.
            for i in(1,0):yield calm([[s*(1.1+.3*i),-9.2,-3.3+.6*i],[s*2.7,-8.55,-4.05+.7*i],[s*3.75,-7.35,-3.95+.8*i],[s*4.3,-6.0+.1*i,-2.7+.7*i],[s*4.4,-4.9+.1*i,-.4+.5*i],[s*3.7,-4.0,2.6],[s*1.2,-3.2,z]],1.15,i,.34-.08*i,(.62,.95,1.05,1.05,1.,.85,.55,.30),flat=.34)
            for i,(a,h) in enumerate(((31,-8.0),(36,-7.2),(41,-6.3),(47,-5.4),(58,-4.7),(74,-4.1),(94,-3.3),(114,-2.4))):
                yield calm([at(s*a,h),at(s*(a+18),h-.55+.12*i),at(s*(a+42),h-.45+.2*i),[s*(2.3-.2*i),(h+y)/2-.1,z],[s*.5,y+.05*i,z]],(1.02-.04*i),int(i%3==1),.20+.05*(i%2),(.62,.95,1.05,1.05,1.,.85,.55,.30),flat=.32)
    yield from dyed(run_())
def behind():
    """The back of the head under half-up hair: broad locks from the roll on the crown down to the nape and round to the ears. It is always worn,
    so nothing opens between the combed sides and the waves, whatever lies over them."""
    def run_():
        for k in(1,0):
            X=np.linspace(-150,150,8+k)
            for i,a in enumerate(X):
                a=180+a*.62;yield hug([at(a,-8.7),at(a,-7.4),at(a,-5.8),at(a,-4.2),at(a,float(line(a))-.1)],1.45 if k else 1.3,k,.20*(1-k)+.05*(i%2)*(1-k)+.06,(.8,1.,1.04,1.05,1.04,1.,.9),flat=.24)
    yield from dyed(run_(),'flax','honey')
def lowcrown():
    """Combed hair from the parting over the crown, flat enough for the tightest bonnet. It stands in for a full crown under headwear, so a small comb leaves no hole."""
    def run_():
        for k in(1,0):
            for i,x in enumerate(np.linspace(-3.9,3.9,8+k)):yield hug([[x*.80,-8.9,-3.0],[x*.93,-9.2,-1.6],[x,-9.3,.4],[x*1.03,-8.6,2.9],[x*1.03,-7.2,4.2],[x*1.03,-5.6,4.5],[x*1.03,-4.4,4.5]],1.05 if k else .95,k,.04*(1-k)+.03*(i%2)*(1-k),(.62,.9,1.02,1.05,1.05,1.,.86),flat=.12,polish=.6)
    yield from dyed(run_(),'flax','honey')
# ------------------------------------------------------------------ what the recipes name
def _piece(k,b):
    def f():yield from STYLES[k]['make']()[b]()
    return f
parts={f'{k}_{b}':_piece(k,b) for k in STYLES for b in('head','fringe','hair')}
def _banded():
    """The smooth waves with the band of silver, pearls and stones they have always worn."""
    from .tresses import headband
    yield from _piece('smoothwaves','head')()
    names=dict(band='silver',gold='silver',pearl='pearls',gem='gems')
    for m,g in headband():yield names.get(m,m),g
parts.update(closed=closed,behind=behind,lowcrown=lowcrown,smoothwaves_banded=_banded)

MOVES=dict(fringe='sidecurl',hair='loose')
def recipes():
    """One entry for the recipe of every style. The spans follow the real length."""
    out={}
    for k,s in STYLES.items():
        P=[];made=s['make']()
        for b in('head','fringe','hair'):
            low=[p.vertices[:,1].max() for _,p in made[b]()]
            if not low:continue
            e=dict(id=dict(head='crown',fringe='framing',hair='lengths')[b],kind='manes',part=f'{k}_{b}',bone=b)
            if b!='head':e.update(motion=MOVES[b],span=[-3.8,round(float(max(max(low),3.2)),1)])
            P.append(e)
        out[k]=dict(type='1-3',name=s['name'],pieces=P,material=dict(kind='mn_hair',color=s['color'],deep=s['deep'],lit=s['lit'],**({} if s['tex']=='straight' else dict(style=s['tex'])),**s['more']))
    return out
