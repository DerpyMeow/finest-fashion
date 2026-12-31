"""The fifty hairstyles of `styles`, worked out anew as sculpted hair. Cut, parting, length and names are those of `styles`; every lock is new.

What makes the difference, and what every style here relies on:
* A lock is no ribbon. Its face is a low vault with a groove or two, one shoulder higher than the other, and its width breathes along the way.
* The picture is calm. Fine strands run from root to tip, roots and margins lie deeper, and there is one gloss. `gloss` puts it where the lock turns from the
  crown to the side, or, on what winds, where it faces the light. The light of the game does the rest.
* Locks lie in depths: a closed mass below (`veil`), broad locks over it, a few narrow ones on top. No two neighbours share width, length or bend.
* Hair begins in fine roots along the hairline (`roots`), not at the edge of a cap.
Model pixels, Y down, -Z forward, angles in degrees round the head: 0 in front, 90 at her left, 180 behind."""
import numpy as np
from numpy import sin,cos,pi
from .core import TAU,Mesh,grid,unit,path,orb
from .materials import rgb
from .atelier import onhead,ease,bell
from .tailor import braid as plaited_
from .styles import MID,HALF,normal,line,at,rooted,spreads,both
LIGHT=unit(np.array([.18,-.90,-.40]));COLS=3

# ------------------------------------------------------------------ picture
def _noise(x,n,seed):
    """Smooth random values, n of them across."""
    r=np.random.default_rng(seed).uniform(-1,1,n+3);t=np.clip(x,0,1)*n;i=t.astype(int);f=t-i;f=f*f*(3-2*f);return r[i]*(1-f)+r[i+1]*f
def textile(kind,color='#ffffff',res=504,deep='#404040',lit='#ffffff',shadow=None,seed=0,style='straight',gleam=1.,rich=0.):
    """Left half: the hair in the light. Right half: the same hair one tone deeper. Each half holds three locks side by side, y runs from root to tip.
    The gloss lies at a height of .30 and a fainter one at .72. rich: how much the strands differ from each other in tone, and the tips from the roots (since 3.4)."""
    w=res//(2*COLS);y,x=np.mgrid[:res,:w];x=(x+.5)/w;y=(y+.5)/res;C,D,L=rgb(color),rgb(deep),rgb(lit);out=[]
    for down in(0.,.5):
        for c in range(COLS):
            k=seed*97+c*13+int(down*10);q=x+.018*sin(TAU*(1.1*y+.31*c))+.007*sin(TAU*(2.7*y+.2*c)+3*x);m=2*x-1
            fine=.050*_noise(q,11,k)+.046*_noise(q,26,k+1)+.040*_noise(q,48,k+2)
            groove=sum(a*np.exp(-((q-g)/z)**2) for g,z,a in GROOVES[c]);edge=1-.36*abs(m)**3.6;root=.60+.40*ease(y/.17);tip=1+.05*ease((y-.80)/.2)
            if style=='coil':
                # Tight coils: the strands wind, so the light breaks on them.
                a=TAU*(17*y+.8*x);wob=1.5*_noise(q,7,k+11)+1.2*_noise((y*1.3+.2*x)%1,9,k+12);fine=(1-.55*rich)*(.055*sin(a+wob+1.2*sin(TAU*x*1.5+c))+.03*sin(2.7*a+5*x+c))+(.8+.5*rich)*fine;shine=.30*(.35+.65*np.clip(sin(a+1.2+wob+1.1*sin(TAU*x*1.5+c)),0,1)**2)*(.45+.55*bell(y-.32,.26))*np.clip(1-m*m,0,1)
            elif style in('rope','plait') and c==WOUND:
                X=np.clip((x-.05)/.90,0,1);wob=.10*_noise(q,9,k+5)
                if style=='plait':
                    # The third picture is a thin plait. Its strands cross in the middle of the face, x=0, and run back to the sides; `rope` counts its turns the same way.
                    f=(y-.01)/.98*TURNS-1.05*X;d=abs(cos(pi*f));fine=.10*sin(TAU*5*f+3*wob)*(.5+.5*d)+.06*_noise((f*.37)%1,60,k+6)+.03*_noise(q,30,k+7);cleft=np.exp(-(d/.26)**2);mid=np.exp(-(X/.10)**2);groove=.42*cleft+.16*mid*(1-cleft);shine=.42*np.clip(d-.55,0,1)*bell(X-.34,.22)*(.55+.45*bell(y-.30,.22))
                else:
                    # Matted hair: bundles that lie across each other in both directions, no groove that runs all the way, no smooth gloss.
                    f=26*y+1.6*X+wob*4+.8*_noise((y*1.7+.3*x)%1,14,k+8);g=17*y-2.3*X+wob*5+.9*_noise((y*2.3+.6*x)%1,11,k+9);d=np.maximum(abs(cos(pi*f)),.92*abs(cos(pi*g)));fine=.07*sin(TAU*3*f)+.07*sin(TAU*3.4*g)+.09*_noise((x*.7+y*3.1)%1,90,k+6)+.05*_noise(q,40,k+7);groove=.42*np.exp(-(d/.42)**2);shine=.16*bell(y-.32,.22)*np.clip(1-X*X,0,1)*d
                edge=1-.30*X**2.4
            else:
                j=.030*_noise(q,9,k+3)+.022*_noise(q,30,k+4);strands=np.clip(.62+.55*_noise(q,13,k+7)+.35*_noise(q,40,k+8),0,1.15);arc=.045*m*m
                shine=(.50*bell(y-.30-arc-j,.062)+.20*bell(y-.33-arc-2*j,.125)+.15*bell(y-.72+arc-2*j,.085))*strands*(1-.55*m*m)
            b=np.clip((1-groove)*edge*root*tip*(1.0+fine),0,1.16);b*=1-.17*(down>0);i=np.where(b[...,None]<.5,D*(b[...,None]/.5),D+(C-D)*((b[...,None]-.5)/.5));i=i+(L-i)*np.clip(shine*gleam*(1-.5*(down>0)),0,.62)[...,None]
            if rich:
                # Hair is never of one tone: whole strands are lighter or darker from some height on, and the ends have seen more sun.
                h=y+.10*_noise(q,17,k+21);tone_=.62*_noise(q,7,k+22)*ease((h-.10)/.35)+.55*_noise(q,19,k+23)+.35*_noise(q,37,k+24)*ease((h-.35)/.4);up=np.clip(tone_,0,1)*.30+.13*ease((h-.55)/.45);dn=np.clip(-tone_,0,1)*.34;i=i+(L-i)*(rich*up*(1-.35*(down>0)))[...,None];i=i*(1-rich*dn)[...,None]+D*(rich*dn*.55)[...,None]
            out.append(i)
    i=np.concatenate(out,1);i=np.concatenate([i,np.repeat(i[:,-1:],res-i.shape[1],1)],1);return np.dstack((i,np.full((res,res),255))).clip(0,255).astype('uint8')
# Where the grooves of the three pictures lie, how wide and how deep they are. The meshes have theirs in the same places.
GROOVES=(((.40,.030,.20),(.76,.022,.12)),((.62,.032,.20),(.24,.022,.13)),((.30,.026,.16),(.70,.026,.17)))

WOUND=2;TURNS=28  # which picture of three is the wound one in the styles of plaits and locs, and how many turns of a thin plait it holds

# ------------------------------------------------------------------ locks
def tone(m,t,c=0):
    """Puts a mesh whose u runs across a lock onto one of the pictures."""
    v=m.vertices;v[:,3]=.0025+(t*COLS+c+.05+.90*np.clip(v[:,3],0,1))*(.995/(2*COLS));v[:,4]=.01+.98*np.clip(v[:,4],0,1);return 'hair',m
def pick(q,w):
    """Which of the three pictures a lock gets. It follows from its place, so the same lock is always the same."""
    q=np.asarray(q);return int(np.floor(abs(float((q[-1]*[3.7,5.3,2.9]).sum()+(q[0]*[1.9,.7,4.1]).sum()+7*np.max(w)))*4))%NOW.get('cols',COLS)
SECTION={10:((-1,-.80,-.48,-.18,.18,.48,.80,1),(.42,-.42)),8:((-1,-.62,-.20,.22,.64,1),(.35,-.35)),5:((-1,-.38,.38,1),(0,))}
def section(sides,c,flat):
    f,b=SECTION[10 if sides>=7 else 8 if sides>=6 else 5];f=np.array(f,float);b=np.array(b,float);z=np.maximum(0,1-abs(f)**2.3)**.60*(1+(.16,-.18,.05)[c]*f)
    if sides>=6:z=z*(1-sum(1.15*a*np.exp(-(((f+1)/2-g)/.085)**2) for g,_,a in GROOVES[c]))
    return np.r_[f,b,f[:1]],np.r_[z*flat,0*b-.34*flat,z[:1]*flat]
def gloss(q,o,how):
    """Height on the picture for each step of the way."""
    n=len(q);s=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];L=max(s[-1],1e-6);s=s/L
    if how=='wind':
        # Where a winding lock faces the light, there it shines. Its two ends keep root and tip.
        f=np.clip((o*LIGHT).sum(-1),-.4,1);v=.30+.34*(1-ease((f+.4)/1.4));k=ease(s/.10);z=ease((s-.86)/.14);return (.06+(v-.06)*k)*(1-z)+.97*z
    if how=='along':return s
    k=np.where(o[:,1]>-.42)[0];g=float(np.clip(s[k[0]] if len(k) and k[0]>0 else .30,.10,.62));r=min(.8/L,g*.5);return np.interp(s,[0,r,g,1],[0,.15,.30,1])
def thin(q,w,step=.40,reach=3.4):
    """Leaves a way as many points as it needs: more where it bends or changes its width, few where it runs straight. Returns the points and where they lay."""
    s=np.linspace(0,1,len(q));d=np.diff(q,axis=0);L=np.linalg.norm(d,axis=1);u=unit(d+1e-9);a=np.r_[0,np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1))];W=np.interp(s,np.linspace(0,1,len(w)),w);c=np.r_[0,(np.minimum(a,step)/step+L/reach+abs(np.diff(W))/(.46*max(W.max(),1e-6))).cumsum()];n=int(np.clip(np.ceil(c[-1])+1,6,len(q)));k=np.interp(np.linspace(0,c[-1],n),c,s)
    return np.stack([np.interp(k,s,x) for x in q.T],1),k
def strand(q,w,t=0,flat=.40,sides=7,out=None,blunt=False,polish=.30,twist=0.,shine='head',col=None,breathe=.05,step=.40,whole=False):
    """A sculpted lock along finished points. It lies on whatever is under it and is closed at its end.
    A broad one of the fifty styles is not one body: `parted` lays narrower locks on it (whole=True: it stays one)."""
    q=np.asarray(q,float);w=np.atleast_1d(np.asarray(w,float));s=np.linspace(0,1,len(q))
    if NOW and not whole and shine=='head' and len(q)>16 and w.max()>=NOW['least'] and run(q)[-1]>2.6:return parted(q,w,t,flat,sides,out,blunt,polish,twist,col,breathe,step)
    if len(q)>16 and step:
        k=s;q,s=thin(q,w,step)
        if out is not None and np.ndim(out)==2 and len(out)==len(k):out=np.stack([np.interp(s,k,x) for x in np.asarray(out,float).T],1)
    tan=unit(np.gradient(q,axis=0));o=normal(q) if out is None else np.broadcast_to(unit(np.asarray(out,float)),q.shape);o=unit(o-tan*(o*tan).sum(-1,keepdims=True));e=np.cross(tan,o)
    if twist:b=twist*ease(s)[:,None];e,o=e*cos(b)+o*sin(b),o*cos(b)-e*sin(b)
    c=pick(q,w) if col is None else col;W=np.interp(s,np.linspace(0,1,len(w)),w);W=W*(1+breathe*sin(TAU*1.6*s+2.1*c+q[-1,0]));v=gloss(q,o,shine)
    if blunt:
        # A cut end thins out over the last bit and is closed, so its edge stays soft without looking torn.
        q=np.vstack([q,q[-1]+tan[-1]*.10,q[-1]+tan[-1]*.13]);e=np.vstack([e,e[-1:],e[-1:]]);o=np.vstack([o,o[-1:],o[-1:]]);W=np.r_[W,W[-1]*.80,W[-1]*.05];v=np.r_[v*.97,.985,1]
    elif max(W[0],W[-1])>.07*W.max():
        # No lock is open like a sleeve: what does not end in a point is closed, and sinks a little.
        for j in(0,-1):
            if W[j]>.07*W.max():p=q[j]+(tan[j]*W[j]*.22*(1 if j else -1))-o[j]*W[j]*flat*.5;q=np.insert(q,len(q) if j else 0,p,0);e=np.insert(e,len(e) if j else 0,e[j],0);o=np.insert(o,len(o) if j else 0,o[j],0);W=np.insert(W,len(W) if j else 0,W[j]*.04);v=np.insert(v,len(v) if j else 0,v[j])
    a,z=section(sides if W.max()>.52 else min(sides,6),c,flat);thick=np.minimum(1,.35+.65*W/max(W.max(),1e-6))
    r=q[:,None]+W[:,None,None]*(a[None,:,None]*e[:,None]+(z[None]*thick[:,None])[...,None]*o[:,None]);m=grid(r,True,True);p=m.vertices;d=(r-q[:,None]+.10*W[:,None,None]*o[:,None]).reshape(-1,3)
    if (p[:,5:]*d).sum()<0:p[:,5:]*=-1;m.faces=m.faces[:,::-1]
    p[:,5:]=unit(p[:,5:]*(1-polish)+polish*unit(d+1e-9));p[:,3]=np.tile((a+1)/2,len(q));p[:,4]=np.repeat(v,len(a));return tone(m,t,c)
# How the locks of the style in work part. Empty for everything else that borrows a lock from here, so nothing else changes.
NOW={}
PARTS=dict(least=.50,riders=1.7,core=.90,stray=.10,open=.35,sway=.45,fine=.42,seed=0,curls=.34,twin=.62,lag=.62,hem=.55,small=.38)
def joined(parts):
    """Several locks as one mesh."""
    V=[];F=[];n=0
    for _,m in parts:V.append(m.vertices);F.append(m.faces+n);n+=len(m.vertices)
    return 'hair',Mesh(np.concatenate(V),np.concatenate(F))
def parted(q,w,t,flat,sides,out,blunt,polish,twist,col,breathe,step):
    """Combed hair falls apart into strands: over a broad lock run one to three narrower ones, half sunk into it. Each begins and ends somewhere else, strays a little,
    and lets go of the others towards its tip. The lock itself bends aside at its end, so no row of ends stands like a comb."""
    k=NOW;n=len(q);u=np.linspace(0,1,n);r=np.random.default_rng(int(abs(np.round(q[0]*31+q[-1]*17,1)).sum()*10+1000*w.max()+k['seed']));W=np.interp(u,np.linspace(0,1,len(w)),w);B=w.max();L=run(q)[-1]
    tan=unit(np.gradient(q,axis=0));o=normal(q) if out is None else np.broadcast_to(unit(np.asarray(out,float)),q.shape);o=unit(o-tan*(o*tan).sum(-1,keepdims=True));e=np.cross(tan,o)
    if twist:b=twist*ease(u)[:,None];e,o=e*cos(b)+o*sin(b),o*cos(b)-e*sin(b)
    loose=min(1.,L/9)
    if not blunt:q=q+e*(k['sway']*loose*r.uniform(-1,1)*B*ease((u-.68)/.32)**1.5)[:,None]
    K=dict(flat=flat,sides=sides,out=out,blunt=blunt,polish=polish,twist=twist,breathe=breathe,step=step,whole=True);P=[strand(q,w*k['core'],t,col=col,**K)];m=int(k['riders']*min(1.4,(B/.75)**.7)+r.random());side=1 if r.random()<.5 else -1
    for j in range(m):
        side=-side;x=side*r.uniform(.22,.66) if j<2 else r.uniform(-.2,.2);a,z=(r.uniform(.03,.20),1.) if blunt else (r.uniform(.03,.26),r.uniform(.80,1.));f=u*(z-a)+a;at_=lambda v:np.interp(f,u,v);O=np.stack([at_(c) for c in o.T],1);E=np.stack([at_(c) for c in e.T],1);C=np.stack([at_(c) for c in q.T],1);H=at_(W)*k['core'];p=r.uniform(0,TAU);wide=B*k['fine']*r.uniform(.62,1.15)
        lie=flat*H*np.maximum(0,1-abs(x)**2.3)**.6;go=0. if blunt else k['open']*loose*side*r.uniform(.2,1.)*B
        c=C+E*(x*H+k['stray']*B*loose*sin(TAU*(.55+.5*r.random())*u+p)*ease(u/.25)+go*ease((u-.55)/.45)**1.4)[:,None]+O*(lie*.80-.28*wide*(1-ease(u/.16))+.05*B*loose*(1+sin(p+4*u))*ease((u-.3)/.4))[:,None]
        P.append(strand(c,np.array((.10,.62,1.,1.05,1.04,1.02,1.,.98,.95) if blunt else (.05,.55,.95,1.06,1.05,1.,.90,.72,.46,.20,.02))*wide,t if r.random()<.72 else int(not t),flat=.62,sides=5,out=O,blunt=blunt,polish=polish,breathe=.09,step=.85,col=int(r.integers(NOW.get('cols',COLS))),whole=True))
    return joined(P)
POINT=(.30,.72,.98,1.06,1.08,1.05,1.0,.92,.78,.52,.24,.02);BLUNT=(.35,.80,1.,1.05,1.05,1.03,1.,.98,.95);SOFT=(.26,.70,1.,1.06,1.05,1.,.93,.80,.58,.30,.03);TIP=(.30,.74,1.,1.06,1.06,1.04,1.,.97,.92,.80,.55,.05);LEAF=(.10,.45,.85,1.05,1.08,1.,.84,.60,.32,.03);LAID=(.30,.80,1.,1.04,1.04,1.02,1.,.96,.88);HEM=(.35,.82,1.,1.05,1.05,1.03,1.,.97,.90,.76,.54,.22);SCALLOP=(.32,.82,1.,1.04,1.04,1.02,1.,.96,.88,.72,.46,.12)
def run(q):
    """How far each point of a way lies from its beginning, in pixels."""
    return np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]
def hug(pts,w,t=0,lift=.10,n=20,shape=SOFT,flat=.36,start=0.,sink=0.,**k):
    """A lock that stays on the head all the way. pts: rough places, they are laid on the head. sink: how deep it begins under the skin, so it seems to grow out of it."""
    n=48;q=even(path(np.asarray(pts,float),n),4);s=np.linspace(0,1,n);return strand(onhead(q,(start+lift*np.minimum(1,s*4)-sink*(1-ease(run(q)/.6)))[:,None]),np.array(shape)*w,t,flat,**k)
def wisp(pts,w,t=0,n=18,**k):n=36;q=path(np.asarray(pts,float),n);return strand(q,np.array(LEAF)*w,t,**{**dict(flat=.5,sides=6),**k})
def frame(q):
    tan=unit(np.gradient(q,axis=0));o=normal(q);o=unit(o-tan*(o*tan).sum(-1,keepdims=True));return tan,o,np.cross(tan,o)
def rope(q,r,t=0,turns=1.1,strands=2,deep=.24,sides=8,per=5,tip=.35,start=.7,n=None,fuzz=0.,seed=0,chevron=False):
    """A twist, a loc or a thin plait: one cord whose surface winds. turns: windings for each pixel of length. fuzz: how uneven it is."""
    q=np.asarray(q,float);L=np.linalg.norm(np.diff(path(q,60),axis=0),axis=1).sum();n=n or int(max(12,L*turns*per));q=path(q,n);s=np.linspace(0,1,n)[:,None];tan,o,e=frame(q);g=np.random.default_rng(seed+int(abs(q[-1].sum())*50));f=g.uniform(0,6,3)
    if NOW and fuzz and not chevron:lump=_noise(s,max(2,int(L*.8)),int(g.integers(9999)))+.6*_noise(s,max(3,int(L*2.1)),int(g.integers(9999)))
    else:lump=sin(TAU*(1.7*s*L/3)+f[0])+.6*sin(TAU*(3.1*s*L/3)+f[1])
    a=np.linspace(0,TAU,sides+1)[None];u=1+fuzz*lump;R=r*u*np.interp(s,[0,.02,.07,.9,.985,1],[.02,start,1,.9,tip,.02])*(1+deep*(z:=abs(cos((1.05*abs((a-pi/2+pi)%TAU-pi) if chevron else strands/2*a)-pi*turns*L*s))**.8)-deep*.5);p=q[:,None]+R[...,None]*(cos(a)[...,None]*e[:,None]+sin(a)[...,None]*o[:,None]);m=grid(p,True,True);d=(p-q[:,None]).reshape(-1,3)
    if (m.vertices[:,5:]*d).sum()<0:m.vertices[:,5:]*=-1;m.faces=m.faces[:,::-1]
    v=m.vertices;x=np.tile(abs(((a[0]/TAU*2+.5)%2)-1),n);v[:,3]=x;z=ease(z/.55)
    if 'cols' not in NOW:v[:,4]=(gloss(q,o,'head')[:,None]*z+.015*(1-z)).ravel();return tone(m,t,pick(q,r))
    v[:,4]=np.repeat(np.minimum(1,turns*L*s[:,0]/TURNS) if chevron else gloss(q,o,'head'),sides+1);return tone(m,t,WOUND)
def coil(q,r,w,turns,t=0,n=None,sides=6,grow=(.5,1,1,.7),phase=0.,flat=.75):
    """A curl that winds like a spring round its path."""
    n=int(turns*24+20);q=path(np.asarray(q,float),n);s=np.linspace(0,1,n);tan,o,e=frame(q);b=TAU*turns*s+phase;R=r*np.interp(s,np.linspace(0,1,len(grow)),grow);c=q+(R*cos(b))[:,None]*e+(R*sin(b))[:,None]*o
    return strand(c,np.interp(s,[0,.08,.8,1],[.5,1,.9,.08])*w,t,flat,sides,out=c-q+1e-6,shine='wind',step=.5)
def spring(q,r,w,turns,t=0,phase=0.,sides=6,start=.0,grow=None,n=None,end=1.,flat=.46,loose=.12):
    """A ringlet: a lock wound round an axis, always facing outwards. No turn is like the last: radius and pace wander, and the end opens."""
    n=int(turns*24+30);q=path(np.asarray(q,float),n);s=np.linspace(0,1,n);tan,o,e=frame(q);z=np.clip((s-start)/(1-start),0,1);b=TAU*turns*(z+.035*sin(TAU*1.3*z+phase))+phase;k=ease((s-start)/.18);R=r*k*(np.interp(s,np.linspace(0,1,len(grow)),grow) if grow is not None else 1-.38*ease((s-.78)/.22))*(1+loose*sin(TAU*1.9*z+1.7*phase))
    f=cos(b)[:,None]*e+sin(b)[:,None]*o;c=q+R[:,None]*f;ax=unit(f*k[:,None]+o*(1-k)[:,None]+1e-6);W=np.interp(s,[0,.07,.18,.70,.88,.96,1],[.35,.85,1,1.02,.72,.36,.03])*w;main=strand(c,W,t,flat,sides,out=ax,shine='wind',step=.46)
    g=np.random.default_rng(int(abs(np.round(q[-1]*23,1)).sum()*10+100*w)) if NOW else None
    if not NOW or w<NOW['curls'] or g.random()>NOW['twin']:return main
    # Of the hair wound together one or two strands lie on top, a little before or behind the lock, closer or wider in their own rhythm, and leave it before the end.
    # Where the lock still lies on the head they lie beside each other like combed hair.
    P=[main]
    for j in range(2 if w>=NOW['curls']*1.85 else 1):
        d=1 if (j+g.random()<.6) else -1;b2=b+NOW['lag']*d*(1+.35*sin(TAU*1.4*z+g.uniform(0,6)));f2=cos(b2)[:,None]*e+sin(b2)[:,None]*o;R2=R*(1.04+.10*sin(TAU*1.1*z+g.uniform(0,6)))+(flat*w*.42+.30*w*ease((s-.80)/.20))*k;wide=w*NOW['fine']*g.uniform(.75,1.1)
        c2=q+R2[:,None]*f2+(e*d*g.uniform(.30,.60)*w+o*flat*w*.62)*((1-k)*ease(s/.10))[:,None]+tan*(g.uniform(-.10,.45)*w*ease((s-.75)/.25))[:,None];m=int(n*g.uniform(.84,1.))
        P.append(strand(c2[:m],np.interp(np.linspace(0,1,m),[0,.12,.25,.70,.9,1],[.04,.5,1,1,.55,.02])*wide,t if g.random()<.6 else int(not t),.60,5,out=unit(f2*k[:,None]+o*(1-k)[:,None]+1e-6)[:m],shine='wind',step=.74,col=int(g.integers(NOW.get('cols',COLS)))))
    return joined(P)
def plait(q,w,t=(0,1,0),count=6,out=None,n=60,sides=7,ends=(.6,.35),flat=.70):
    """A braid whose strands shine where they come to the top and lie dark where they go under."""
    if out is not None and np.ndim(out)==2 and len(out)!=n:out=path(np.asarray(out,float),n)
    Q=path(np.asarray(q,float),n);O=normal(Q) if out is None else np.broadcast_to(unit(np.asarray(out,float)),Q.shape);j=0
    for m,p in plaited_(np.asarray(q,float),w,[str(i) for i in t],count,out,n,sides,flat,ends):
        v=p.vertices.reshape(n,-1,8);c=v[:,:-1,:3].mean(1);h=((c-Q)*O).sum(-1);h=(h-h.min())/max(1e-6,np.ptp(h));u=v.shape[1];v[...,3]=np.tile(abs((np.linspace(0,2,u)+.5)%2-1),(n,1));v[...,4]=(.30+.40*(1-ease(h)))[:,None];yield tone(p,int(m),j%COLS);j+=1
def ball(c,size,t=1,seg=12,rings=8):
    m=orb(c,size,seg,rings);v=m.vertices;v[:,3]=abs((v[:,3]*6)%2-1);v[:,4]=.45+.2*v[:,4];return tone(m,t)
def tie(c,o,r,w=.16,t=1,rounds=3):
    """Hair wound round the place where a tail begins."""
    o=unit(np.asarray(o,float));e=unit(np.cross(o,[.3,1.,.2]));d=np.cross(o,e);a=np.linspace(0,TAU,21)
    for k in range(rounds):
        k=k-(rounds-1)/2;f=cos(a)[:,None]*e+sin(a)[:,None]*d;yield strand(np.asarray(c)+o*(k*w*1.3+.08*w*sin(a+k))[:,None]+r*(1+.05*k)*f,[w],t,.8,6,out=f,shine='wind',breathe=0)

# ------------------------------------------------------------------ on the head
def cap(t=1,off=-.10,low=0.,rows=11,cols=96,bump=.045,brow=.62):
    """The ground: a closed layer of combed hair over the whole scalp. Whatever lies above it, no gap ever shows skin.
    Its lower edge lies under the skin and its surface has fine ridges, so the hairline is where the ridges come out: soft and uneven, never a cut edge."""
    a=np.linspace(0,360,cols+1);k=np.r_[0,.035,.075,np.linspace(.16,1,rows-3)][:,None];b=np.radians(a);l=line(a)+low+brow*ease((cos(b)-.15)/.45)+.05*sin(b*17+1)+.04*sin(b*29);y=l+(-9.17-l)*k**.8;r=np.sqrt(np.clip(1-ease((k-.55)/.45)**1.2,0,1))*np.ones_like(l)
    p=onhead(np.stack([4.32*sin(b)*np.maximum(r,.004),y,.25-4.22*cos(b)*np.maximum(r,.004)],-1),(off-.34*(1-ease(k/.085))+bump*sin(b*24)*(1-k)*(k>0))[...,None]);m=grid(p,True);v=m.vertices
    if (v[:,5:]*normal(v[:,:3])).sum()<0:v[:,5:]*=-1;m.faces=m.faces[:,::-1]
    v[:,3]=np.tile(abs((np.linspace(0,36,cols+1)%2)-1),rows);f=ease((np.degrees(np.arccos(np.clip(cos(b),-1,1)))-88)/14);v[:,4]=((.22+.18*k)*(1-f)+(.93-.52*k)*f).ravel();return tone(m,t)
def seam(p,z0=-3.7,z1=3.):
    """The parting itself: a narrow lock that lies in it, so one never looks through between the two sides."""
    yield hug([[p,-9.1,z0+.5],[p,-9.2,-2.],[p,-9.2,0.],[p,-9.2,z1]],.20,1,.05,20,LAID,flat=.6,sink=.4)
def down(a,n=3,long=1.,w=.10,t=0,seed=0):
    """A few loose hairs before the ear, too fine to be a lock."""
    r=np.random.default_rng(seed+int(abs(a)));s=np.sign(a)
    for i in range(n):b=a+s*(5*i+r.uniform(-1,1));A=at(b,line(b)-.15);yield wisp([A,A*[1.012,1,1.01]+[s*.02,.45*long,-.10],A*[1.015,1,1.01]+[-s*.03,.95*long,-.05-.1*i],A*[1.0,1,1.0]+[-s*.06,(1.45+.2*i)*long,.10]],w*r.uniform(.8,1.2),t,10,sides=5)
def temple(p=0.,n=3,y=-2.6,w=.62,lift=.14,t=0,lead=0.,out=0.,sides=(-1,1)):
    """The locks that frame the face: from the parting along the hairline, down the temple before the ear and back under the lengths. The first lies highest and runs lowest.
    lead: how far forward they lie, out: how far they stand off."""
    for s in sides:
        for i in range(n):
            j=n-1-i;g=sin(2.9*i+s);yield hug([[p+.06*s,-9.2,-3.1+.75*j],[p+(s*2.0-p)*.7,-8.85,-3.9+.75*j],[s*3.1,-7.35-.12*j,-4.2+.7*j-.1*lead],[s*4.0,-5.7+.1*j,-3.5+.62*j-.25*lead],[s*4.4,-4.1+.1*g,-2.5+.62*j-.4*lead],[s*4.45,y-.6*j+.25*g,-1.3+.6*j-.7*lead]],w*(1-.12*(i==n-1))*(1+.10*g),t if i!=1 else 1,lift+.09*i+out*.1,26,POINT,flat=.42)
def hairline(p=0.,n=6,w=.50,t=0,peak=-7.45,reach=4.2,low=-4.7,lift=.09,sides=(-1,1),seed=0):
    """The brow of parted hair: fine locks that leave the parting, sweep over the forehead and run out at the temples. Each lies a little over the one below it.
    The lowest one is the hairline, high at the parting and lower toward the temple. Goes with cap(brow=BROW), whose own edge then lies hidden under it."""
    r=np.random.default_rng(seed+n)
    for s in sides:
        d=s*reach-p;far=np.clip(abs(d)/4.2,.55,1.5)
        for i in range(n):
            f=i/(n-1);g=r.uniform(-1,1);up=.30*i;q=[[p+.05*s,-9.15,-3.15+.42*i],[p+d*.10,peak-.62-up*.72,-4.0+.18*i],[p+d*.30,peak+.02+.10*g-up*.95,-4.25+.06*i],[p+d*.55,peak+.62-up+.08*g,-4.2+.08*i],[p+d*.80,peak+1.45-up*.95,-3.9+.18*i],[p+d*.97,low-.55-.30*i,-3.2+.32*i],[p+d*1.03,low+.45-.34*i+.2*g,-2.2+.40*i]]
            yield hug(q,w*far**.35*(1+.18*g)*(1-.10*f),1 if i%3==1 else t,lift+.055*i,26,LAID if i==0 else SOFT,flat=.40,sink=.12)
BROW=-.12
def even(q,rounds=14):
    """The same way with points at even distances and without the kink where two parts of it meet. A way that stalls or turns back for a moment would fold the lock over itself."""
    def spread(q):s=run(q);return np.stack([np.interp(np.linspace(0,s[-1],len(q)),s,x) for x in q.T],1)
    q=spread(q)
    for _ in range(rounds):q[1:-1]=.25*q[:-2]+.5*q[1:-1]+.25*q[2:]
    return spread(q)
def way(root,a,y1,lay=0,vol=0.,n=26,lift=.10,narrow=0.,front=None,free=-3.9,lean_=0.,bow=1.):
    """The way of a lock from its root over the head, down past the ear and on to y1."""
    s=1 if a>=0 else -1;b=abs(a);front=b<86 if front is None else front;root=np.asarray(root,float);W=at(a,free);h=np.linspace(0,1,9)[:,None];g=root*(1-h)+W*h
    mid=np.linalg.norm((g-MID)/HALF,axis=1,keepdims=True);g=g+np.array([0,-1.,0])*np.clip(.55-mid,0,1)*3;H=onhead(g,.03+.19*max(lay,0)*ease(h*3.2)+(lift+.05*lay)*ease(h*1.5)+vol*bow*.6*sin(pi*np.clip(h*.62,0,1))**1.4)
    if y1>free+.4:
        y=np.linspace(free,y1,10)[1:];k=(ease((y+2.6+NOW.get('early',0))/(4.2+NOW.get('early',0))) if not front else ease((y+3.4)/4.4)*ease((y1+.9)/1.4));x0,z0=H[-1,0],H[-1,2];f=np.clip((y-free)/max(1e-6,y1-free),0,1)
        if front:x1=s*(3.55+.75*(b-55)/35);z1=-3.95-.25*(b<70)
        else:x1=np.clip(abs(x0)*1.06,0,4.75+.5*vol)*np.sign(x0)*(1-narrow);z1=.35+4.75*np.sqrt(1-min(.80,(x1/5.3)**2))
        X=x0+(x1-x0)*k;Z=z0+(z1-z0)*k+(0 if front else .55*ease((y-1)/8));q=path(np.vstack([H,np.stack([X+lean_*ease(f),y,Z],1)]),96);y=q[:,1];r=1+((vol*.24)*bell(y+1.2-1.8*(y1>3),4.5)+.05*lay)*ease((y+7.2)/7.6);q[:,0]*=r;q[:,2]=.3+(q[:,2]-.3)*r
        for _ in range(3):q[1:-1]=.25*q[:-2]+.5*q[1:-1]+.25*q[2:]
    else:
        q=H.copy();q[:,1]+=(y1-free)*ease(np.linspace(0,1,9));q[:]=onhead(q,.03+.19*max(lay,0)*ease(h*3.2)+(lift+.05*lay)*ease(h*1.5)+vol*.6*sin(pi*np.clip(h*.62,0,1))**1.4+vol*.35*h)
    return even(q if len(q)==96 else path(q,96))
def waved(c,wave,length,phase,y1,grow=3.6):
    tan,o,e=frame(c);y=c[:,1];top=NOW.get('waves_from',max(-6.8,min(-4.,y1-6)));g=wave*ease((y-top)/NOW.get('waves_grow',grow));B=TAU*(y-top)/length+phase;return c+e*(g*sin(B))[:,None]+o*(.45*g*cos(B))[:,None]
def hang(root,a,y1,w,t=0,lay=0,vol=0.,wave=0.,length=6.,phase=0.,end='',tip=None,n=26,curl=0.,turn=3.,sides=7,flat=.40,seat=0.,drift=None,hook=1.,swirl=None,**k):
    """A lock from its root over the head, down past the ear and on to y1, in one sweep.
    vol: how far it stands off, wave and length: soft waves, curl and turn: a spiral, end: 'in' or 'out', hook: how strongly. drift: how far it strays on its way."""
    c=way(root,a,y1,lay,vol,n,**k);y=c[:,1];u=np.linspace(0,1,len(c));long=ease((y1+1)/9)
    if drift is None:drift=0 if tip is BLUNT else .30
    if wave:c=waved(c,wave,length,phase,y1)
    if drift*long>0:
        tan,o,e=frame(c);p=a*.37+lay*2.1+w*9;g=drift*long*ease((y+3)/6);c=c+e*(g*sin(TAU*.75*u+p))[:,None]+o*(.5*g*sin(TAU*1.1*u+1.7*p))[:,None]
    if end:
        o=normal(c);z=ease((u-.76)/.24)**1.25;m=(1. if end=='out' else -.85)*(.95+.35*w)*hook;c=c+o*(m*z)[:,None]+np.array([0,-1.,0])*(.55*abs(m)*z**2.4)[:,None]
    if curl:
        st=float(np.interp(-4.4+seat,np.maximum.accumulate(y),u));return spring(c,curl,w,turn,t,phase,sides=sides,start=float(np.clip(st+.05*sin(a*1.7+3*lay),.16,.8)))
    return strand(c,np.array(tip if tip is not None else POINT)*w,t,flat,sides,blunt=tip is BLUNT,twist=0 if swirl is None else swirl)
def curtain(p,ends,w,lay=0,t=0,z=(-3.2,3.2),jitter=None,seed=0,vary=.16,**k):
    """Locks from the whole length of a parting to a list of (angle, end). They fan out from it without crossing. t: tone, one for all of a depth. Every fourth one lies deeper."""
    r=np.random.default_rng(seed+len(ends))
    if jitter is None:jitter=0. if k.get('tip') is BLUNT or max(e for _,e in ends)<1 else .55
    for i,(a,y1) in enumerate(ends):
        f=abs(a)/180;zz=z[0]+(z[1]-z[0])*np.clip((f-.28)/.72,0,1)**.9;s=1 if a>=0 else -1;kk=dict(k)
        for x in('phase','turn','wave','vol'):
            if callable(kk.get(x)):kk[x]=kk[x](i)
        yield hang(rooted(p+s*.10*(f<.95),zz),a,y1+jitter*r.uniform(-1,1),w*(1+vary*r.uniform(-1,1)),t if t else int(i%4==3),lay+.35*(i%2),**kk)
def veil(p,lo,hi,f,vol=0.,wave=0.,length=6.,phase=0.,short=.9,n=18,cols=15,lay=-1,z=(-3.2,3.2),end='',both_=True,**k):
    """The closed mass under loose lengths. Between two locks one looks onto hair, never through it."""
    rag=NOW.get('hem',0.) if short>.6 and hi-lo>40 else 0.
    if rag:cols=int(cols*1.5)
    for s in((-1,1) if both_ is True else (both_,)):
        rows=[]
        for i,a in enumerate(np.linspace(lo,hi,cols)):
            g=a/180;y=f(a)-short+rag*(.75*(-1)**i+.6*sin(2.3*i+s));c=way(rooted(p+s*.1*(g<.95),z[0]+(z[1]-z[0])*np.clip((g-.28)/.72,0,1)**.9),s*a,y,lay,vol,n,**k)
            if wave:c=waved(c,wave,length,phase,f(a)-short)
            c=c[np.linspace(0,95,n).round().astype(int)]
            if end:u=np.linspace(0,1,n);c=c+normal(c)*((1 if end=='out' else -.8)*.8*ease((u-.78)/.22)**1.3)[:,None]
            rows.append(c)
        q=np.array(rows).transpose(1,0,2);o=normal(q);u=np.tile(abs((np.linspace(0,cols*.75,cols)%2)-1),n)
        for m_,g in((1,q),(-1,q-o*.05)):
            m=grid(g);v=m.vertices
            if (v[:,5:]*o.reshape(-1,3)).sum()*m_<0:v[:,5:]*=-1;m.faces=m.faces[:,::-1]
            v[:,3]=u;yield tone(m,1)
def blunt(y=-4.45,n=9,w=.62,wide=3.55,arch=.25,t=0,lay=0,root=-1.6,part=0.,uneven=.07,seed=0):
    """A straight fringe, cut level above the brows: a closed layer below, over it locks of uneven width whose ends still make one line."""
    r=np.random.default_rng(seed+n)
    for k in(1,0):
        X=np.linspace(-wide,wide,n+k);X=X+(r.uniform(-.13,.13,n+k)*(abs(X)<wide-.1) if not k else 0)
        for i,x in enumerate(X):
            e=y+arch*(abs(x)/wide)**2.5-.12*k+(0 if k else r.uniform(-uneven,uneven));q=np.array([[part+x*.30,-9.2,root],[part*.6+x*.62,-9.1,-2.6],[x*.88,-8.1,-3.9],[x*.98,-6.6,-4.2],[x,e,-4.2]]);u=np.linspace(0,1,48)
            q=onhead(path(q,48),(.05+(.17*(1-k)+.10*lay)*np.minimum(1,u*3)+.05*(1-k)*sin(pi*u))[:,None]);yield strand(q,np.array(BLUNT)*w*(1.12 if k else r.uniform(.86,1.18)),1 if k else t,.34,7,blunt=True)
def layered(tips,part=0.,w=.55,t=0,lift=.18,root=-1.4,shape=SCALLOP,under=True,z=-4.35,n=22):
    """A fringe of overlapping locks from one parting. tips: x, y, bow to the side and width of each end. They lie in two depths and part from each other before they end."""
    order=list(range(1,len(tips),2))+list(range(0,len(tips),2))
    if under:
        for x in np.linspace(tips[0][0]*.86,tips[-1][0]*.86,10):y=np.interp(x,[q[0] for q in tips],[q[1] for q in tips])-.34-.42*abs(sin(2.3*x+1));yield hug([[part+.15*(x-part),-9.2,root],[part+.55*(x-part),-9.0,-3.0],[x*.96,-7.4,-4.2],[x,y,z]],.60,1,.05,14,HEM)
    for j in order:
        x,y,b,k=tips[j];d=x-part;l=lift+.09*(j%2);q=path(np.array([[part+.10*d,-9.2,root+.3],[part+.42*d,-9.1,-2.9],[part+.76*d-.2*b,-8.0,-4.0],[x*.98-.45*b,-6.6,z],[x-.45*b,y-.95,z],[x+.35*b,y,z+.12]]),48);u=np.linspace(0,1,48)
        yield strand(onhead(q,(l*np.minimum(1,u*3)*(1-.25*u)+.05*ease((u-.8)/.2))[:,None]),np.array(shape)*w*k,t if j%3 else 1 if j%2 else t,.40,7)
def sweep(p,x1,y1,n=6,w=.70,t=0,lift=.16,drop=1.1,z0=-3.0,point=True,start=0.,vary=.2):
    """Hair laid from a parting at p across the brow to the temple at x1. Each lock lies a little lower than the one before."""
    s=1 if x1>p else -1
    for i in range(n):
        f=i/max(1,n-1);g=sin(2.3*i+.6);q=np.array([[p+.05*s,-9.15,z0+2.4*f],[p+(x1-p)*(.30+.04*f),-8.75+.05*f+.10*g,-3.35+1.5*f],[p+(x1-p)*(.62+.10*f),-7.55-.9*f+.14*g,-4.1+1.3*f],[p+(x1-p)*(.90+.05*f),-6.2-.9*f+.12*g,-4.0+1.7*f],[x1,y1-drop*f,-3.4+2.0*f],[x1+.12*s,y1+.9-drop*f+.22*g,-2.7+2.1*f]]);yield hug(q,w*(1-.05*f)*(1+vary*sin(3.9*i+1)),t if i%3 else 1,lift+.26*(1-f),24,SOFT if point else BLUNT,start=start)
def gather(T,w=.72,n=15,lift=.12,lay=0,t=0,lo=0,hi=180,bend=0.,over=-9.3,low=0.,end=.55,sag=.08,seed=0):
    """Hair drawn from the hairline on all sides to one place at the back or on top: a closed layer, broad locks over it, and here and there a narrow one that lies on top."""
    T=np.asarray(T,float);r=np.random.default_rng(seed+n)
    for k,N,W,l in((1,n+1,1.12,0),(0,n,1.,.13),(2,max(4,n//2),.42,.24)):
        for i,a in enumerate(np.linspace(lo+(5 if k==2 else 0),hi-(7 if k==2 else 0),N)):
            for s in((1,) if a in(0,180) else(-1,1)):
                g=0 if k==1 else r.uniform(-1,1);A=at(s*(a+(2.2*g if 4<a<176 else 0)),line(a)+.12+low);h=np.linspace(0,1,7)[:,None];q=A*(1-h)+T*h;c=ease((70-a)/40)
                q=q+c*np.array([0,1.,0])*(np.minimum(0,over-q[:,1:2]))*sin(pi*h)**.8*ease((T[1]+9.3)/2.5);m=np.linalg.norm((q-MID)/HALF,axis=1,keepdims=True);q=q+unit(A-MID)*np.clip(.6-m,0,1)*5
                q[:,1]+=(bend*(a>60)+sag*g)*sin(pi*h[:,0]);u=np.linspace(0,1,48)[:,None]
                q=path(q,48);yield strand(onhead(q,(-.24*(1-ease(run(q)/.6))[:,None]+.02+(lift+l+.10*lay)*np.minimum(1,u*4)*(1-.3*u))),np.array([.80,.96,1.02,1.04,.98,.80,end])*w*W*(1+.14*g),1 if k==1 else t,.28,7 if k<2 else 6)
def napes(top=-3.6,lo=112,w=.50,n=5,lift=.05,first=.8):
    """Short hair at the nape: it lies in, gets thinner downwards and ends in points of uneven length, so under a bob there is hair and no dark ground."""
    for k in(1,0):
        for s in(-1,1):
            for i,a in enumerate(np.linspace(lo+(0 if k else 4),178-(0 if k else 5),n+k)):
                g=sin(2.9*i+1.7*s);e=line(a)+.12+.16*g;yield hug([at(s*a,top),at(s*(a+.6),(top+e)/2),at(s*(a+1.6*(180-a)/60),e)],w*(1.15 if k else 1+.16*g),1 if k else int(i%4==2),lift*(1-.6*k)+.05*(i%2)*(1-k),12,(first,1.,1.04,1.,.86,.60,.30,.04))
def fall(p,T,n=8,w=.80,wide=3.7,z=.2,lift=.12,t=0,lo=-1.,hi=1.):
    """The back of the head: locks that run from the parting over the crown and down to a place at the nape."""
    T=np.asarray(T,float)
    for k in(1,0):
        for i,f in enumerate(np.linspace(lo,hi,n+k)):
            g=sin(2.7*i+1)*(1-k);x=wide*f+.12*g;yield hug([[p+(x-p)*.12,-9.2,z-.3*abs(f)],[p+(x-p)*.72,-9.15,z+1.6*(1-.6*abs(f))],[x,-7.7,3.6-.9*f*f],[x*.96,-5.2,4.4-.8*f*f],T+[x*.20,-.25+.1*g,.0]],w*(1.15 if k else 1+.18*g),1 if k else int(i%4==2),.03+(lift+.05*(i%2))*(1-k),24,(.4,.9,1.,1.04,1.04,1.,.9,.6))
def bun(c,o,R=1.7,turns=2.6,w=None,t=0,high=.85,core=True,phase=0.,lean=0.):
    """A coil of hair wound to a dome. Three locks run side by side and slip over each other, so one reads the winding, and the last end is tucked under."""
    o=unit(np.asarray(o,float));e=unit(np.cross(o,[.2,1.,.3]) if abs(o[1])<.9 else np.cross(o,[1.,0,.2]));d=np.cross(o,e);c=np.asarray(c,float);w=w or R*.36;n=int(turns*40);s=np.linspace(0,1,n)
    if core:yield ball(c+o*R*.12,[R*.60]*3,1,14,8)
    for j,(z,k,l) in enumerate(((0.,1.,.0),(.36,.60,.05),(-.34,.55,.03))):
        b=TAU*turns*s+phase+.10*j;r=(R-w*.7)*(1-s)**.75+.05;h=high*R*(.12+.88*s**.8)+l*R*.6;r=np.maximum(.03,r+z*w*(1-.4*s))*(1+.03*sin(2*b+j));q=c+(r*cos(b))[:,None]*e+(r*sin(b))[:,None]*d+(h-.10*abs(z)*w)[:,None]*o;f=unit((r*cos(b))[:,None]*e+(r*sin(b))[:,None]*d+(.55*R*(.3+s))[:,None]*o)
        yield strand(q,np.interp(s,[0,.06,.8,1],[.25,1,.95,.3])*w*k,t if j<2 else 1,.70,7,out=f,shine='wind',step=.34)
        if NOW and j==0:
            g=np.random.default_rng(int(abs(c.sum()*100))+NOW['seed'])
            for x in(-.42,.10,.50):
                a,z=sorted((g.uniform(0,.30),g.uniform(.72,1.)));i=slice(int(a*n),int(z*n));v=np.linspace(0,1,i.stop-i.start);side=np.cross(unit(np.gradient(q,axis=0)),f);y=x*w*(1-.35*s)+.10*w*sin(TAU*(1.3*s*turns)+g.uniform(0,6));yield strand((q+side*y[:,None]+f*(.70*w*(1-abs(y/w)**2.3)**.6*.86*np.interp(s,[0,.06,.8,1],[.25,1,.95,.3]))[:,None])[i],np.interp(v,[0,.15,.8,1],[.05,1,.9,.05])*w*.26*g.uniform(.8,1.2),int(g.random()<.35),.8,5,out=f[i],shine='wind',step=.6)
            for _ in range(2):
                b=g.uniform(0,TAU);d_=cos(b)*e+sin(b)*d;t_=-sin(b)*e+cos(b)*d;p=c+d_*R*.86+o*R*.34*high;yield strand(path(np.array([p-t_*R*.3-d_*.2,p+d_*.10,p+t_*R*.45+d_*R*.20+o*R*.14,p+t_*R*.80+d_*R*.34+o*R*g.uniform(-.05,.30)]),20),np.array(LEAF)*w*.13,0,.8,5,out=d_,whole=True)
def tail(T,o,y1,n=12,R=.55,w=.62,out_=2.2,spread=1.6,wave=0.,length=6.,end='',tip=None,curl=0.,turn=3.,lean_=0.,back=5.6,seed=0,phase=.8,rise=.6,x1=0.,sides=7,m=96,uneven=.8,drift=.22,t=0,crest=0.):
    """A tail of locks: it leaves the head along o, bends over and falls. crest: how far the locks part from each other at the top of the bend. The inner ones are shorter and fill it, the outer ones differ in width and end one after the other."""
    T=np.asarray(T,float);o=unit(np.asarray(o,float));e=unit(np.cross(o,[0,1.,.01]) if abs(o[1])<.95 else np.array([1.,0,0]));d=np.cross(o,e);r=np.random.default_rng(seed)
    for lay in(1,0):
        for i in range(n-3*lay):
            b=TAU*(i+.5*lay)/(n-3*lay);k=(.55 if lay else 1.)*r.uniform(.92,1.08);P=T+(e*cos(b)+d*sin(b))*R*k*.8;up=o*out_*(1+.12*sin(b*2))+np.array([0,-1.,0])*rise*(1+.5*sin(b)*(1 if d[1]<0 else -1));X=x1+cos(b)*spread*k*(1 if e[0]>0 else -1);Z=back+sin(b)*.62*spread*k*(1 if d[2]>0 else -1)*.8;e1=y1+uneven*r.uniform(-1,1)-.7*lay
            f=np.linspace(0,1,8)[1:];y0=min((P+up)[1]+1.2,e1-1.5);fan=(e*cos(b)+d*sin(b))*crest*k;q=np.vstack([P,P+up*.55+fan*.6,P+up+fan+np.array([0,.25,0]),np.stack([(P+up)[0]+(X-(P+up)[0])*ease(f*1.3)+lean_*f,y0+(e1-y0)*f,(P+up)[2]+(Z-(P+up)[2])*ease(f*1.4)],1)]);c=even(path(q,m),5);u=np.linspace(0,1,m);p=r.uniform(0,6)
            if wave:g=wave*ease((u-.12)/.3);B=TAU*(c[:,1])/length+phase+.5*sin(p);c=c+np.stack([g*sin(B),0*u,.4*g*cos(B)],1)
            if drift:g=drift*ease((u-.3)/.4);c=c+np.stack([g*sin(TAU*.8*u+p),0*u,.6*g*sin(TAU*1.1*u+2*p)],1)
            ox=unit(c-np.stack([0*u+x1*u+T[0]*(1-u)+lean_*u,c[:,1],np.interp(u,[0,.3,1],[T[2],back,back])-.8],1)+1e-6);W=w*r.uniform(.78,1.2)
            if curl:yield spring(c,curl,W,turn*r.uniform(.9,1.1),lay,TAU*r.random(),sides=sides,start=.12)
            else:
                if end:z=ease((u-.80)/.20);c=c+ox*(z*(1. if end=='out' else -.9))[:,None]+[0,-.4,0]*(z**2)[:,None]
                yield strand(c,np.array(tip if tip is not None else (.45,.9,1.05,1.1,1.1,1.05,1.,.9,.72,.42,.03))*W,1 if lay else int(i%4==3) if not t else t,.44,sides,out=ox,blunt=tip is BLUNT)
def roped(root,a,y1,r,t,lay,front,turns=.9,strands=3,deep=.20,vol=.25,sides=7,tip=.55,fuzz=0.,drift=.25,per=4.2,**k):
    """A plait, a twist or a loc that starts at the parting and hangs like a lock."""
    c=way(root,a,y1,lay,vol,front=front);u=np.linspace(0,1,len(c));tan,o,e=frame(c);p=a*.41+lay*1.9;c=c+e*(drift*ease((c[:,1]+3)/5)*sin(TAU*.7*u+p))[:,None];return rope(c,r,t,turns,strands,deep,sides,per,tip,fuzz=fuzz,**k)
def mass(c,size,free=None,t=1,dent=.10,power=2.4,cols=44,rows=17,top=-1.55,low=1.55,seed=0):
    """A closed rounded body under coils, a little uneven."""
    c=np.asarray(c,float);S=np.asarray(size,float);a=np.linspace(0,TAU,cols+1);b=np.linspace(top,low,rows)[:,None];g=np.stack([cos(b)*sin(a),sin(b)+0*a,-cos(b)*cos(a)],-1);k=(abs(g/S)**power).sum(-1,keepdims=True)**(-1/power);p=c+g*(k+dent*(sin(7*a+3*b+seed)*cos(6*b-3*a))[...,None]);m=grid(p,True);v=m.vertices
    if (v[:,5:]*(v[:,:3]-c)).sum()<0:v[:,5:]*=-1;m.faces=m.faces[:,::-1]
    v[:,3]=np.tile(abs((np.linspace(0,24,cols+1)%2)-1),rows);v[:,4]=.35+.3*abs((v[:,4]*4%2)-1);return tone(m,t)
def tuft(p,o,r,w,turns,t,ax,phase,sides=6,long=2.0,taper=.45):
    """One coil of textured hair, rooted at p below the surface and turned towards o."""
    s=np.linspace(0,1,int(turns*7)+4);x=unit(np.cross(ax,[.3,.2,1.]));y=np.cross(ax,x);B=TAU*turns*s+phase;rr=r*(1-taper*s);c=p-o*.5*r-ax*r*.9+ax*(r*long*s)[:,None];f=x*cos(B)[:,None]+y*sin(B)[:,None];return strand(c+f*rr[:,None],np.interp(s,[0,.15,.75,1],[.5,1,.9,.06])*w,t,.62,sides,out=unit(f+o*.5),shine='wind',polish=.45)
def cloud(size,count=250,seed=0,r=.42,w=.17,turns=1.7,face=-6.35,low=-.9,center=(0,-5.0,.55),power=2.4,skip=None,fade=None,reach=.95,sides=6,sizes=(.75,1.35),groups=14,ground=True,swirl=.55):
    """Coiled hair that stands free of the head in a rounded mass. The coils belong to groups: those of one group lean the same way and stand a little out together,
    so the surface has hills and valleys instead of an even grain. Their size varies between the two values of sizes. The ground below the curls is closed."""
    c=np.asarray(center,float);S=np.asarray(size,float);rng=np.random.default_rng(seed);i=np.arange(count*2)+.5;v=1-2*i/(count*2);b=i*2.399963;D=np.stack([np.sqrt(1-v*v)*sin(b),v,-np.sqrt(1-v*v)*cos(b)],1)
    def place(D,off=0.):
        k=(abs(D/(S+(off[...,None] if np.ndim(off) else off)))**power).sum(-1,keepdims=True)**(-1/power);return c+D*k
    def free(p):
        f=(p[...,2]<-2.2)&(p[...,1]>face)&(abs(p[...,0])<4.15);return ~(f|(p[...,1]>low+.9*(p[...,2]>2.5)))&(True if skip is None else ~skip(p))
    if ground:
        a=np.linspace(0,TAU,57);h=np.linspace(0,1,17)[:,None];deg=np.degrees(a);z=abs(((deg+180)%360)-180);lo=np.where(z<52,face-.55,np.interp(z,[52,70,95,180],[face+.9,low-1.9,low-.35,low-.1]))
        e=np.clip((lo-c[1])/S[1],-.97,.97);ph=np.arcsin(e)[None]+(-pi/2+.02-np.arcsin(e)[None])*h;g=np.stack([cos(ph)*sin(a),sin(ph),-cos(ph)*cos(a)],-1);u=np.sin(9*a+7*ph)*np.cos(11*ph-4*a);p=place(g,-.42+.10*u);inner=onhead(p[:1]*[.98,1,.98],-.25);p=np.concatenate([inner,p]);m=grid(p,True)
        if (m.vertices[:,5:]*(m.vertices[:,:3]-c)).sum()<0:m.vertices[:,5:]*=-1;m.faces=m.faces[:,::-1]
        m.vertices[:,3]=np.tile(abs((np.linspace(0,26,57)%2)-1),18);m.vertices[:,4]=.36+.3*abs((m.vertices[:,4]*4%2)-1);yield tone(m,1)
    G=np.arange(groups)+.5;gv=1-2*G/groups;gb=G*2.399963;GD=np.stack([np.sqrt(1-gv*gv)*sin(gb),gv,-np.sqrt(1-gv*gv)*cos(gb)],1);GA=unit(rng.normal(size=(groups,3)));GH=rng.uniform(-1,1,groups)
    P=place(D);ok=free(P);n=0
    for d,p in zip(D[ok],P[ok]):
        o=unit((p-c)/S**2);near=GD@d;g=int(np.argmax(near));second=np.partition(near,-2)[-2];rim=ease((near[g]-second)/.10);j=rng.uniform(-1,1,4);k=sizes[0]+(sizes[1]-sizes[0])*(.5+.5*j[2])*(.6+.4*rim);T=GA[g]-o*(GA[g]@o);ax=unit(unit(T+1e-6)*swirl+unit(np.cross(o,[.1,1.,.2]))*j[0]*.45+o*.45*reach+np.array([0,.25,0]))
        k=k*(1 if fade is None else fade(p));yield tuft(p+o*(.12*GH[g]-.16*(1-rim))*r/.4,o,r*k,w*k*(1+.15*j[1]),turns*(1+.25*j[3]),0 if rim>.35 or n%2 else 1,ax,j[3]*3,sides);n+=1
    if NOW:
        # Between them grow small ones, singly and at every angle. They stand out a little further, so neither the surface nor the outline has one grain.
        few=int(count*NOW['small']);i=np.arange(few*2)+.5;v=1-2*i/(few*2);b=i*2.399963+1.1;D=np.stack([np.sqrt(1-v*v)*sin(b),v,-np.sqrt(1-v*v)*cos(b)],1);P=place(D);ok=free(P)
        for d,p in zip(D[ok],P[ok]):
            o=unit((p-c)/S**2);j=rng.uniform(-1,1,4);ax=unit(unit(np.cross(o,rng.normal(size=3))+1e-6)+o*(.75+.5*j[0]));k=(.50+.10*j[2])*(1 if fade is None else fade(p));yield tuft(p+o*(.10+.16*j[1])*r/.4,o,r*k,w*k*.86,turns*(1.25+.3*j[3]),0,ax,j[3]*3,5,long=2.6,taper=.6)
def scroll(q,r,t=0,turns=1.6,sides=20,ends=.72,lay=.34,out=None):
    """A roll: a broad sheet of hair wound to a scroll. Its edge lies on the last turn and its ends are open spirals with depth."""
    q=path(np.asarray(q,float),13);n=len(q);d=unit(q[-1]-q[0]);e=unit(np.cross(d,[0,1.,0]) if out is None else np.asarray(out,float)-d*(np.asarray(out,float)@d));f=np.cross(d,e);s=np.linspace(0,1,n)[:,None];m=int(sides*turns)+1;a=np.linspace(0,TAU*turns,m)[None];R=r*np.interp(s,[0,.12,.5,.88,1],[.86,1,1.05,1,.86])*(1-lay*a/(TAU*turns))*(1+.022*sin(5*a+4*s))
    p=q[:,None]+R[...,None]*(cos(a)[...,None]*e+sin(a)[...,None]*f)
    for w,g in((1,p),(-1,p-(p-q[:,None])*.05)):
        g=grid(g);v=g.vertices
        if (v[:,5:]*(p-q[:,None]).reshape(-1,3)).sum()*w<0:v[:,5:]*=-1;g.faces=g.faces[:,::-1]
        h=unit((p-q[:,None]).reshape(-1,3));v[:,3]=np.repeat(abs((np.linspace(0,3,n)%2)-1),m);v[:,4]=.30+.36*(1-ease((np.clip((h*LIGHT).sum(-1),-.4,1)+.4)/1.4))+.10*(w<0);yield tone(g,t if w>0 else 1)
    # The edge of the sheet and the rims of both ends are locks, so nowhere paper shows.
    yield strand(p[:,0],np.array([.4,1,1,1,.4])*r*.16,t,.8,6,out=unit(p[:,0]-q))
    for i in(0,-1):yield strand(p[i],np.interp(np.linspace(0,1,m),[0,.1,.8,1],[.5,1,.9,.3])*r*.13,t,.9,6,out=unit(p[i]-q[i]),shine='wind')

def ring(c,r,w,t=0):
    """A lock round a horizontal roll that lies along Z."""
    b=np.linspace(0,TAU*.98,40)+1.;o=np.stack([cos(b),sin(b),0*b],1);return strand(np.asarray(c)+r*o,np.array([.4,1.,1.05,1.,.4])*w,t,.34,6,out=o,shine='wind')

# ------------------------------------------------------------------ the fifty
STYLES={}
def style(key,name,color,deep,lit,tex='straight',parts=None,**k):
    """parts: how its locks part, where that differs from PARTS."""
    def wrap(f):STYLES[key]=dict(name=name,color=color,deep=deep,lit=lit,tex=tex,make=f,parts=parts or {},more={'rich':.6,**k});return f
    return wrap
def chain(*g):
    for x in g:
        if isinstance(x,tuple):yield x
        else:yield from x
def mirrored(parts):
    for m,p in parts:v=p.vertices.copy();v[:,[0,5]]*=-1;yield m,Mesh(v,p.faces[:,::-1].copy())
def slick(p=0.,a0=30,a1=180,n=11,y=-4.2,w=.80,lay=0,lift=.0,t=0,z=(-3.4,3.3),**k):
    """Combed from the parting down to the ears and the nape, for hair that goes on elsewhere."""
    yield from curtain(p,both(a0,a1-3,n,lambda a:max(y,line(a)+.0)),w,lay,t,z,lift=lift,tip=POINT,n=16,**k)
def onpath(pts,n=34,wave=.0,length=5.,phase=0.,hold=.42):
    """Rough points, laid on the head for the first part of the way and free after it."""
    n=96;q=path(np.asarray(pts,float),n);u=np.linspace(0,1,n);k=ease((u-hold)/.14)[:,None];h=onhead(q,.16);c=h*(1-k)+q*k
    if wave:tan,o,e=frame(c);L=np.r_[0,np.linalg.norm(np.diff(c,axis=0),axis=1).cumsum()];g=wave*ease((u-.62)/.2);B=TAU*L/length+phase;c=c+e*(g*sin(B))[:,None]+o*(.5*g*cos(B))[:,None]
    return c

# ---- fifteen that hang long and loose
@style('hime','Court Lady Straight Cut','#2a2224','#120d0f','#6a5a5e',parts=dict(riders=1.9,stray=.05))
def _():
    # Three straight lengths, each cut level: brow, cheek and waist. Only widths and depths differ, never the hem.
    cheek=lambda:chain((hang((s*1.3,-9.1,-1.9+.55*i),s*a,-.75+.04*(i%2),w,t,1+i%2,vol=.12,front=True,tip=BLUNT) for s in(-1,1) for i,(a,w,t) in enumerate(((59,.50,0),(65,.66,0),(72,.58,1),(79,.68,0),(85,.46,0)))),veil(0,58,86,lambda a:-.75,short=.12,cols=6,lay=0,front=True))
    return dict(head=lambda:chain(cap(),blunt(-4.5,9,.60),slick(0,58,92,4,-4.4,.78)),fringe=cheek,hair=lambda:chain(veil(0,88,180,lambda a:9.8,short=.10,cols=16),curtain(0,both(89,180,9,lambda a:9.8),.92,1,0,tip=BLUNT,vary=.22,n=26),curtain(0,both(95,174,5,lambda a:9.74),.40,2,0,tip=BLUNT,vary=.3,n=26,seed=3)))
@style('glass','Long Centre-Parted Sheen','#4b3022','#23140d','#9a6c4e',gleam=1.25)
def _():
    # Broad sheets that each go their own way a little and fall together in a shallow point behind.
    f=lambda a:12.4-2.3*((180-a)/90)**2;D=lambda i:(.35,.7,.45,.9)[i%4]
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),seam(0.),slick(0,66,94,3,-2.4,.90),temple(0.,3,-1.6)),fringe=lambda:chain(curtain(0,((67,-1.6),(-68,-1.4),(75,1.2),(-76,.8),(84,3.6),(-83,4.0)),.60,1,0,front=True,vary=.22),(x for s in(-1,1) for x in down(s*62,2,1.,.08))),hair=lambda:chain(veil(0,88,180,f,short=1.3),curtain(0,both(90,180,7,f),1.16,1,0,n=32,vary=.24,jitter=.45,swirl=.25),curtain(0,both(97,171,5,lambda a:f(a)-1.5),.66,2,0,n=30,seed=2,vary=.3,jitter=.9),curtain(0,both(108,160,3,lambda a:f(a)-3.8),.34,3,0,n=28,seed=5,vary=.3,jitter=1.2)))
@style('oneside','Screen Waves over One Shoulder','#c79a5b','#7d5527','#f3dcaa')
def _():
    def over():
        # Everything is brought round the nape to her left and falls before the shoulder as one mass: a closed layer, eight broad bends over it, three narrow ones on top.
        for lay,n in((0,7),(1,8),(2,4)):
            for i in range(n):
                f=(i+.3*(lay==2))/(n-1+.6*(lay==2));g=sin(2.7*i+lay);y=9.2-2.6*abs(f-.45)+.5*g-.6*(lay==0)-1.5*(lay==2);q=onpath([[-1.9,-9.2,-1.5+4*f],[-3.7,-7.9,.2+3*f],[-3.5,-5.0,2.3+1.8*f],[-1.2,-2.5+.4*f,4.5+.2*f],[2.5,-1.6+.5*f,4.1],[5.0,-.3+.3*f,1.6+.4*f],[5.3-.3*f,2.2,-2.0-.7*f],[4.7-1.7*f,.5*y+1.3,-3.9],[4.1-1.5*f+.2*g,y,-4.0]],42,.50+.08*g,4.6+.25*g,.5*f+.25*lay);yield strand(q+unit(q-[2.0*f,0,.3])*[1,.0,1]*(.34*lay+.13*(i%2)),np.array(POINT)*(1.10,.86,.42)[lay],int(lay==0),.40)
    fr=lambda:(hang((-1.7,-9.2,-3.0+.5*i),a,y,w,t,l,vol=.95+.1*l,wave=.62,length=4.7,phase=.9+.05*i,front=True,n=36) for i,(a,y,w,t,l) in enumerate(((63,5.2,.92,1,0),(72,6.8,1.02,0,1),(82,7.6,1.0,0,1),(88,6.0,.9,1,0),(77,4.4,.52,0,2),(67,3.4,.40,0,2))))
    return dict(head=lambda:chain(cap(brow=BROW),hairline(-1.9),seam(-1.9),curtain(-1.9,both(66,176,9,lambda a:-3.5+(1.9 if a>0 else 1.0)*(abs(a)>100)),.88,0,0,z=(-3.4,3.3),lift=0,tip=SOFT),temple(-1.9,2,-4.8,.7,sides=(-1,)),sweep(-1.9,4.15,-4.5,7,.86,lift=.40,drop=.6),(hug([at(-a,line(a)+.1),at(-(a+22),-6.0+.75*i),at(-(a+52),-4.6+.62*i),at(-(a+80),-3.3+.35*i)],.66,int(i==1),.34-.07*i,20,LAID,sink=.22) for i,a in enumerate((58,70,82,95)))),fringe=fr,hair=over)
@style('feather','Feathered Layers with a Curtain Fringe','#a9713f','#5d3718','#e5b97f')
def _():
    # The curtain opens at the parting, rolls over the brows and runs out at the cheekbones. Behind it four lengths, each lighter and more curved than the one below.
    fr=lambda:(hug([[s*.12,-9.2,-2.5+.1*i],[s*(1.1+.12*i),-8.75,-3.9],[s*(2.2+.15*i),-7.2,-4.35],[s*(3.3+.12*i),-5.5+.1*i,-4.1],[s*(4.25+.12*i),-4.1+.42*i,-3.2],[s*(4.95+.16*i),-3.35+.62*i,-2.1]],w,t,.18+.13*(i%3),26,LEAF if i>3 else POINT) for s in(-1,1) for i,(w,t) in enumerate(((.66,1),(.60,0),(.50,0),(.40,1),(.26,0),(.20,0))))
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),seam(0.),slick(0,62,94,4,-2.6,.82),fr()),fringe=lambda:chain(curtain(0,((64,2.2),(-65,2.9),(72,.6),(-71,1.1),(80,2.6),(-81,2.2)),.62,1,0,vol=.7,end='out',front=True,hook=.6),curtain(0,((69,1.6),(-68,1.2),(77,.4),(-78,1.9)),.42,2,0,vol=.6,end='out',hook=.45,tip=LEAF)),hair=lambda:chain(veil(0,88,180,lambda a:8.6,vol=.2,short=1.6),curtain(0,both(90,180,7,lambda a:8.7-.8*((180-a)/90)**2),.98,1,0,vol=.3,end='out',hook=.7,jitter=.6),curtain(0,both(93,173,6,lambda a:5.4),.74,2,0,vol=.75,end='out',jitter=.7,seed=2),curtain(0,both(91,166,5,lambda a:2.2),.60,3,0,vol=1.0,end='out',hook=1.15,jitter=.7,seed=4),curtain(0,both(96,158,3,lambda a:-.4),.42,4,0,vol=1.15,end='out',hook=1.2,jitter=.5,seed=6)))
@style('siren','Siren Waves','#8e4a2c','#4a1f10','#d98d60',parts=dict(riders=1.4,stray=.13,open=.45))
def _():
    # One slow swell runs through all of it, a little later towards the back. Depth comes from a second swell below that is half a beat behind.
    f=lambda a:12.4-2.5*((180-a)/90)**2;w=lambda g,l:dict(wave=g,length=l);P=lambda d:lambda i:.4+d+.10*sin(1.7*i)
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0.7),seam(.7),slick(.7,66,94,3,-2.4,.9),temple(.7,3,-1.8)),fringe=lambda:chain(curtain(.7,((63,6.0),(-64,5.4),(72,7.6),(-73,7.2),(82,8.4),(-83,8.6)),.84,1,0,vol=.45,front=True,phase=P(.0),n=38,jitter=.3,**w(.66,5.8)),curtain(.7,((67,3.2),(-69,4.0),(77,5.6),(-79,4.8)),.36,2,0,vol=.6,front=True,phase=P(.25),n=34,jitter=.5,**w(.62,5.8))),hair=lambda:chain(veil(.7,88,180,f,vol=.3,short=1.2,phase=1.2,n=30,**w(.45,5.8)),curtain(.7,both(90,180,8,f),1.10,1,0,vol=.4,n=42,phase=P(.0),**w(.68,5.8)),curtain(.7,both(95,172,5,lambda a:f(a)-1.6),.62,2,0,vol=.6,n=40,phase=P(.35),seed=3,jitter=.9,**w(.72,5.8)),curtain(.7,both(103,160,3,lambda a:f(a)-4.4),.34,3,0,vol=.75,n=34,phase=P(.6),seed=5,jitter=1.2,**w(.66,5.8))))
@style('ringlets','Long Ringlet Fall','#6b4128','#34190c','#b98258',parts=dict(twin=.50,riders=1.5))
def _():
    # Few and large. Every ringlet has its own bore, its own pace and its own end; between them lies one closed layer of soft waves.
    r=np.random.default_rng(11);R=r.uniform(-1,1,(80,4));k=iter(range(80))
    def set_(rows):
        for a,y,b,l in rows:
            g=R[int(abs(a)*3+l*17+(a<0)*7)%80];yield hang(rooted(.1*np.sign(a),-3+6*abs(a)/180),a+2*g[3],y+.8*g[0],.66*(1+.18*g[1])*b,int(g[2]>.55),l,vol=.35+.3*l,curl=.50*b*(1+.20*g[1]),turn=(y+5.5)/(2.45+.35*g[2]),phase=pi*g[3],front=abs(a)<86,n=int(26+3.2*(y+5)),sides=6,drift=.3,seat=-1.)
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),seam(0.),slick(0,66,94,3,-2.8,.86),temple(0,3,-2.4)),fringe=lambda:set_(((63,.2,.72,1),(-64,.9,.72,1),(72,2.6,.95,1),(-73,2.0,.98,1),(82,3.8,.9,0),(-83,4.2,.9,0))),hair=lambda:chain(veil(0,88,180,lambda a:6.4,vol=.25,wave=.4,length=3.4,short=1.2,n=24),set_([(s*a,y,b,0) for s in(-1,1) for a,y,b in((92,6.6,1.),(106,7.4,1.12),(121,7.6,1.),(136,8.0,1.15),(151,7.8,1.02),(166,8.2,1.1))]+[(180,8.4,1.1,0)]),set_([(s*a,y,b,1) for s in(-1,1) for a,y,b in((98,4.6,.95),(114,5.4,.86),(130,5.0,1.0),(145,6.0,.84),(160,5.4,.96),(174,5.8,.8))]),set_([(s*a,y,b,2) for s in(-1,1) for a,y,b in((103,2.0,.62),(138,2.6,.6),(163,1.6,.64))])))
@style('mane','Lioness Coils','#3a241a','#170c08','#7c5540','coil',parts=dict(twin=.20,riders=1.2,small=.12))
def _():
    # Four lengths of coils over closed hair. They come in groups of three that share a direction, one large, one middling, one fine, so the mass has hills instead of an even grain.
    def side(front):
        r=np.random.default_rng(5)
        for lay,(n,y) in enumerate(((8,3.4),(7,2.0),(7,.2),(6,-1.8))):
            for s in(-1,1):
                for i,a in enumerate(np.linspace(66,178,n)):
                    g=r.uniform(-1,1,5);k=(1.25,1.0,.80)[(i+2*lay)%3]
                    if (a<88)!=front:continue
                    yield hang((s*.3,-9.2,-3+6*a/180),s*(a+2.5*g[0]),y+.55*g[1],.60*k,int((i+lay)%4==3),lay*.8,vol=.55+.28*lay,curl=.40*k*(1+.12*g[2]),turn=(y+6.2)/(1.75*k)*(1+.10*g[3]),phase=3*g[4],front=front,sides=5,seat=-5.5,flat=.55,drift=.4)
    return dict(head=lambda:chain(cap(),cloud((5.35,5.1,5.0),80,3,.50,.25,face=-6.1,low=-2.4,center=(0,-5.0,.55),groups=16,sizes=(.7,1.4),sides=5)),fringe=lambda:side(True),hair=lambda:chain(veil(0,100,180,lambda a:3.0,vol=.5,wave=.3,length=2.6,short=1.,n=20),side(False)))
@style('boxbraids','Long Box Braids','#2b1d18','#100907','#6d4e40','plait',parts=dict(cols=2,riders=1.))
def _():
    # Sections of the scalp are not all alike, so neither are the braids: three thicknesses, uneven ends, each with its own small swing. Every braid stands on a little knot of its own.
    def b(lo,hi,front):
        r=np.random.default_rng(2)
        for lay,n in((0,9),(1,5)):
            for s in(-1,1):
                for i,a in enumerate(np.linspace(lo,hi,n if not front else 3)):
                    g=r.uniform(-1,1,4);R=(.40,.31,.35,.44,.33)[(i+2*lay+(s>0))%5];y=9.0-1.5*lay+.75*g[0]-(2.4+.9*g[1] if front else 0);yield roped(rooted(-1.2+s*.15,-3.0+6*a/180),s*(a+5.3*lay+1.6*g[2]),y,R,int((i+lay)%3==2),lay,front,1.35-.9*(R-.31),2,.34,.22+.12*lay,5,.42,.03,.45,3.3,chevron=True)
    def rows_():
        # The braids that start at the hairline run back over the crown before they fall.
        for s in(-1,1):
            for i in range(4):yield rope(onhead(path(np.array([[-1.2+.22*s,-9.2,-3.3+.85*i],[-1.2+s*(1.5+.2*i),-8.7,-3.85+.85*i],[s*(3.0+.2*i),-7.0,-3.8+.85*i],[s*4.2,-5.2+.12*i,-2.8+.8*i],[s*4.4,-3.6,-1.7+.7*i]]),30),.22+.05*(i%2)),(.36,.30,.34,.29)[i],i%2,1.3,2,.34,6,3.6,fuzz=.03,tip=.8,chevron=True)
    return dict(head=lambda:chain(cap(brow=BROW),hairline(-1.2),curtain(-1.2,both(66,177,8,lambda a:-3.4),.86,0,1,lift=0,tip=SOFT),seam(-1.2),rows_()),fringe=lambda:b(66,84,True),hair=lambda:chain(veil(-1.2,90,180,lambda a:6.8,short=1.5,cols=13,n=14),b(92,178,False)))
@style('locs','Half-Tied Long Locs','#4a3124','#20120c','#8d684f','rope',parts=dict(cols=2,riders=1.))
def _():
    # Every loc has its own thickness, swells and thins along the way and ends rounded. The upper half is drawn to a knot of its own locs and falls over the rest.
    def b(lo,hi,front):
        r=np.random.default_rng(8)
        for lay,n in((0,8),(1,7)):
            for s in(-1,1):
                for i,a in enumerate(np.linspace(lo,hi,n if not front else 2)):
                    g=r.uniform(-1,1,4);R=.42*(1+.24*g[0]);yield roped(rooted(s*.3,-3.0+6*a/180),s*(a+4*lay+2*g[1]),8.0-1.5*lay+1.0*g[2]-(3 if front else 0),R,int(g[3]>.35),lay,front,.36,2,.10,.33,7,.86,.13,.55,9.)
    T=(0,-6.6,4.75)
    def top():
        for i,a in enumerate(np.linspace(8,96,7)):
            for s in(-1,1):A=at(s*a,line(a)+.1);yield rope(onhead(path(np.array([A,A*[.95,1,.6]+[0,-1.9,.0],[A[0]*.7,-9.0,1.4],[s*(.8+.12*(i%3)),-7.8,3.9],[s*.25,-6.7,4.6]]),30),.24+.12*(i%2)),.40+.06*sin(2.3*i+s),int(i%3==1),.36,2,.10,7,fuzz=.10,tip=.8)
    def tail_():
        for i,(x,y,R) in enumerate(((-1.9,3.9,.38),(-1.25,5.2,.47),(-.55,4.4,.40),(.05,5.9,.48),(.7,4.7,.38),(1.3,5.5,.46),(1.95,4.2,.41))):yield rope(np.array([[x*.1,-6.6,4.8],[x*.5,-6.8+.1*(i%2),6.0+.15*(i%3)],[x,-5.2,6.45+.2*abs(x)-.1*(i%2)],[x*1.25,-1.5,6.2+.12*(i%2)],[x*1.35+.2*sin(i),2.0,6.1],[x*1.3-.1*sin(i),y,6.0]]),R,int(i%3==1),.36,2,.10,7,9.,tip=.86,fuzz=.13,seed=i)
    wrap=lambda:(rope(np.asarray(T)+np.array([0,.0,.28])+np.stack([.70*cos(b_:=np.linspace(0,TAU*1.02,22)),.70*sin(b_)*.95,.12*sin(b_*2+k)+.30*k-.15],1),.24,k,.5,2,.10,6,tip=.8) for k in(0,1))
    return dict(head=lambda:chain(cap(),slick(0,95,180,6,-4.0,lift=0),top(),wrap()),fringe=lambda:b(76,84,True),hair=lambda:chain(veil(0,90,180,lambda a:5.6,short=1.5,cols=13,n=14),b(92,178,False),tail_()))
@style('twistcrown','Rope-Twist Crown with Loose Waves','#b5803f','#6a4117','#ecc78a',parts=dict(riders=1.4))
def _():
    def crown_():
        # Two thick strands wound round each other on each side. They take in hair on their way and grow until they cross behind; there each loses itself in the lengths.
        for s in(-1,1):
            t=np.linspace(0,1,13);b=np.radians(24+158*t);q=onhead(np.stack([s*4.4*sin(b),-7.5+1.75*t-.45*sin(pi*t),.25-4.4*cos(b)],1),(.92+.16*sin(pi*t))[:,None]);L=11.5;u=np.linspace(0,1,90);c=path(q,90);tan,o,e=frame(c)
            for j in(0,1):
                p=TAU*5.2*u+pi*j;R=.40*np.interp(u,[0,.12,.6,.92,1],[.25,.7,1.05,.9,.3]);yield strand(c+e*(R*cos(p))[:,None]+o*(R*sin(p)*.8)[:,None],np.interp(u,[0,.06,.2,.75,.94,1],[.12,.42,.72,.95,.7,.1])*.62,int(j),.72,7,out=o+.35*(e*cos(p)[:,None]+o*sin(p)[:,None]),shine='wind')
    feed=lambda:(hug([at(s*a,line(a)+.15),at(s*(a+9),line(a)-1.0),at(s*(a+20),-7.35+.012*a)],.44+.08*sin(3*i),int(i%3==1),.10,16,LAID,sink=.2) for s in(-1,1) for i,a in enumerate((26,36,47,58,69,80,92)))
    f=lambda a:8.8-1.6*((180-a)/90)**2;w=dict(wave=.58,length=5.0);P=lambda d:lambda i:1.+d+.14*sin(2.1*i)
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),slick(0,34,180,11,-6.6,.80),feed(),crown_()),fringe=lambda:chain((hang((s*4.0,-7.1,-1.6),s*a,y,k,t,1,vol=.25,front=True,phase=1.+.3*s,**w) for s in(-1,1) for a,y,k,t in((74,1.4,.40,0),(82,3.0,.52,0),(78,-.4,.24,1))),),hair=lambda:chain(veil(0,87,180,f,vol=.2,short=1.2,n=26,phase=1.6,**dict(wave=.4,length=5.)),curtain(0,both(90,180,7,f),1.08,1,0,vol=.3,phase=P(0),**w),curtain(0,both(96,172,5,lambda a:f(a)-1.6),.66,2,0,vol=.5,phase=P(.35),seed=2,jitter=.9,**w),curtain(0,both(104,158,3,lambda a:f(a)-3.8),.36,3,0,vol=.65,phase=P(.6),seed=6,jitter=1.1,**w)))
@style('halfknot','Half-Up Top Knot','#d8b27a','#8d6433','#fbe9c4')
def _():
    T=(0,-9.35,1.2)
    wr=lambda:tie((0,-9.45,1.2),(0,-1,.12),.92,.17,1,2)
    # The knot is wound loosely: a coil, one strand thrown across it and two short ends that have slipped out.
    knot=lambda:chain(bun((0,-9.6,1.2),(0,-1,.12),1.75,2.3,high=.95),(strand(path(np.array(q,float),40),np.array(SOFT)*k,t,.62,7,out=path(np.array(q,float),40)-[0,-10.0,1.2]) for q,k,t in(([[-1.5,-9.9,.4],[-.7,-11.0,.2],[.5,-11.25,1.1],[1.4,-10.4,2.2],[1.2,-9.6,2.6]],.46,0),([[1.3,-10.0,.3],[1.75,-10.7,.5],[2.35,-10.9,1.0]],.22,0),([[-.9,-10.2,2.6],[-1.4,-10.8,3.1],[-1.6,-10.7,3.8]],.20,1))))
    return dict(head=lambda:chain(cap(),gather(T,w=.74,n=10,hi=112,over=-9.4),slick(0,104,180,7,-3.6,lift=0),wr(),knot()),fringe=lambda:(wisp([[s*3.9,-6.3,-3.3],[s*(4.35+.1*i),-5.0,-3.5],[s*(4.5+.1*i),-3.0+.4*i,-3.5+.2*i],[s*4.3,-.8-1.2*i,-3.7],[s*(4.1-.2*i),1.0-2.2*i+.3*s,-3.9]],(.32,.18)[i],i) for s in(-1,1) for i in(0,1)),hair=lambda:chain(veil(0,86,180,lambda a:7.,short=1.,vol=.1),curtain(0,both(88,180,7,lambda a:7.2),1.08,1,0,end='in',vol=.15,hook=.7),curtain(0,both(94,170,5,lambda a:6.0),.64,2,0,end='in',vol=.3,hook=.6,seed=3,jitter=.8),curtain(0,both(101,160,3,lambda a:3.6),.34,3,0,vol=.4,seed=4,jitter=1.2)))
@style('wetback','Slicked-Back Long Hair','#1f1c22','#0a090c','#6e6b7a',gleam=1.15,parts=dict(riders=2.,stray=.05,fine=.36))
def _():
    def back_():
        # Combed straight back with a wide comb: low ridges of uneven breadth, all in one direction, over a closed layer.
        r=np.random.default_rng(6)
        for k in(1,0):
            for i,x in enumerate(np.linspace(-3.45,3.45,9+3*(1-k))):
                g=r.uniform(-1,1);x=x+.12*g*(1-k);yield hug([[x,line(np.degrees(np.arctan2(x,4)))+.30+.08*g,-4.1],[x*1.02,-8.7,-2.6],[x*1.05,-9.4,.2],[x*1.05,-8.4,3.2],[x*1.0,-5.6,4.6],[x*.96,-3.6,4.6]],.70*(1.1 if k else 1+.28*g),1 if k else int(i%4==2),.04+.13*(1-k),24,(.8,.95,1,1,1,1,1,1,.9),flat=.32,sink=.24)
    side=lambda:(hug([at(s*a,line(a)+.12),at(s*(a+18),line(a)-.8),at(s*(a+46),-4.8+.1*i),at(s*(a+72),-3.2)],.60*(1+.15*sin(2*i)),int(i==2),.14+.05*(i%2),18,(.8,.95,1,1,1,.95,.8),sink=.24) for i,a in enumerate((56,66,76,86,95)) for s in(-1,1))
    return dict(head=lambda:chain(cap(),back_(),side(),(x for s in(-1,1) for x in down(s*74,2,.8,.07))),fringe=lambda:iter(()),hair=lambda:chain(veil(0,108,180,lambda a:10.8,short=1.2,cols=12,narrow=.28),curtain(0,both(107,180,6,lambda a:11.0-.7*((180-a)/72)**2),1.06,1,0,narrow=.28,vary=.22),curtain(0,both(114,170,4,lambda a:10.0),.60,2,0,narrow=.30,jitter=1.,seed=3),curtain(0,both(124,162,2,lambda a:7.0),.30,3,0,narrow=.32,jitter=1.4,seed=5)))
@style('shag','Long Wolf Shag','#574238','#2a1c16','#9d8070',parts=dict(open=.55,sway=.6))
def _():
    # Short over long. The crown is full and cut to points of its own length, the middle lets go of the head, the ends below are thin. No lock is parallel to the next, yet all follow the head.
    fr=lambda:layered([(-3.75,-3.7,.35,.8),(-3.1,-4.35,.30,1.),(-2.45,-4.7,.18,.85),(-1.75,-4.5,.22,1.05),(-1.05,-4.95,.05,.8),(-.3,-4.65,-.10,1.),(.45,-5.0,-.05,.85),(1.15,-4.55,-.2,1.05),(1.85,-4.8,-.15,.8),(2.5,-4.4,-.3,1.),(3.15,-4.3,-.25,.85),(3.75,-3.6,-.4,.8)],w=.68,lift=.20,root=-1.6)
    crown_=lambda:curtain(0,both(58,176,8,lambda a:-1.9),.62,2,0,vol=.85,jitter=.8,tip=LEAF,seed=2)
    return dict(head=lambda:chain(cap(),fr(),curtain(0,both(64,176,7,lambda a:-3.4),.82,0,1,vol=.3,tip=SOFT),crown_()),fringe=lambda:chain(curtain(0,both(63,84,3,lambda a:.5),.42,1,0,vol=.6,jitter=1.2,seed=3,front=True,end='out',hook=.6,tip=LEAF),curtain(0,both(67,82,2,lambda a:-1.2),.28,2,1,vol=.8,jitter=.6,seed=8,end='out',hook=.6,tip=LEAF)),hair=lambda:chain(veil(0,88,180,lambda a:6.0,vol=.35,short=2.,n=16),curtain(0,both(90,180,8,lambda a:8.2),.60,1,0,vol=.35,jitter=1.6,seed=1,wave=.22,length=5.2,tip=LEAF,vary=.3),curtain(0,both(92,176,8,lambda a:3.8),.52,2,0,vol=.75,jitter=1.3,seed=2,end='out',hook=.6,tip=LEAF,vary=.3),curtain(0,both(91,168,7,lambda a:-.2),.46,3,0,vol=1.05,jitter=.8,seed=5,end='out',hook=.7,tip=LEAF,vary=.3)))
@style('pinned','Pinned-Side Spiral Curls','#7a2f2a','#3a100f','#c96f60',parts=dict(twin=.40,riders=1.4))
def _():
    # Her left side lies in four flat twists that end behind the ear. Over to the right go large spirals: no two have the same bore or pace, and the longest sit behind.
    def tw():
        for i in range(4):
            q=onhead(path(np.array([at(38+15*i,line(38+15*i)+.2),[4.0-.1*i,-7.3+1.1*i,-1.0+.5*i],[3.8,-6.6+1.1*i,1.8],[2.6,-5.9+1.0*i,3.8]]),60),.22);u=np.linspace(0,1,60);tan,o,e=frame(q)
            for j in(0,1):p=TAU*3.6*u+pi*j+i;R=.24;yield strand(q+e*(R*cos(p))[:,None]+o*(R*sin(p)*.7)[:,None],np.interp(u,[0,.15,.8,1],[.25,.85,1,.5])*.36,j,.70,6,out=o+.3*e*cos(p)[:,None],shine='wind')
    def vol(front):
        r=np.random.default_rng(19)
        for l,(y,n) in enumerate(((6.8,9),(4.6,9),(2.2,7))):
            for i,a in enumerate(np.linspace(58,186,n)):
                g=r.uniform(-1,1,5);k=(1.12,.86,1.0,.78)[(i+l)%4];Y=y-(a<88)*1.6+.7*g[0]
                if (a<88)==front:yield hang(rooted(2.4,-3.0+6*a/180),-(a+2*g[1]),Y,.68*k,int(g[2]>.5),l*.8,vol=.75+.42*l,curl=.50*k*(1+.12*g[3]),turn=(Y+5.8)/(2.3*k),phase=3*g[4],front=front,sides=6,drift=.4,seat=-.8)
    over=lambda:(hug([[2.4,-9.2,z],[1.0,-9.5,z-.2],[-1.8,-9.2,z-.4],[-4.0,-7.0,z-.2],[-4.5,-4.9,z+.2]],.86*(1+.16*sin(2.2*i)),int(i%3==2),.38+.10*(i%2),20,flat=.42) for i,z in enumerate(np.linspace(-3.0,3.2,7)))
    beh=lambda:(hang(rooted(2.4,3.),a,y,.62*k,t,1,vol=.4,curl=.46*k,turn=(y+5.8)/(2.25*k),phase=2.1*i,front=False,sides=7) for i,(a,y,k,t) in enumerate(((168,6.4,1.1,0),(155,5.4,.9,0),(142,5.9,1.05,1),(130,4.4,.85,0))))
    return dict(head=lambda:chain(cap(brow=BROW),hairline(2.4),seam(2.4),tw(),over(),sweep(2.4,-4.2,-4.8,5,.76,lift=.42)),fringe=lambda:vol(True),hair=lambda:chain(veil(2.4,86,180,lambda a:4.6,vol=.6,both_=-1,short=1.2,wave=.35,length=3.,n=22),veil(2.4,126,180,lambda a:4.6,both_=1,cols=8,vol=.2,short=1.2,wave=.35,length=3.,n=22),vol(False),beh()))
@style('blowout','Rolled Butterfly Blow-Out','#caa06a','#80582a','#f7dfb4',parts=dict(riders=1.5,open=.45))
def _():
    # Like wings folded over each other: broad pieces that lift at the root, turn away from the face and roll back in. Their tips always lie on the next piece.
    WING=(.30,.72,1.,1.08,1.10,1.06,1.,.90,.70,.40,.06)
    fl=lambda s,a,y,w,t,l,v,h=.8:hang(rooted(.2*s,-2.6),s*a,y,w,t,l,vol=v,end='out',front=a<88,hook=h,tip=WING)
    fr=lambda:(hug([[s*.1,-9.25,-2.4],[s*(1.3+.1*i),-9.05,-3.8],[s*(3.0+.15*i),-7.7,-4.15],[s*(4.2+.15*i),-6.0+.1*i,-3.55],[s*(4.95+.2*i),-4.7+.45*i,-2.5],[s*(5.45+.1*i),-4.1+.75*i,-1.2+.2*i]],w,t,.62-.17*i,24,WING,flat=.44) for s in(-1,1) for i,(w,t) in enumerate(((.92,0),(.74,0),(.46,1))))
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),seam(0.),slick(0,62,94,4,-2.4,.86),fr()),fringe=lambda:(fl(s,a,y+.2*s,w,t,l,v,h) for s in(-1,1) for a,y,w,t,l,v,h in((67,-1.6,.60,1,2,1.15,.6),(73,.6,.80,0,1,1.05,.8),(81,2.6,.86,0,1,1.0,.8),(84,4.6,.74,1,0,.8,.7),(77,-.2,.36,0,3,1.2,.6))),hair=lambda:chain(veil(0,87,180,lambda a:8.8,vol=.6,short=1.4,wave=.25,length=7.),curtain(0,both(90,180,7,lambda a:9.2),1.16,1,0,vol=.7,end='in',wave=.34,length=7.4,tip=WING),curtain(0,both(93,174,6,lambda a:6.0),.98,2,0,vol=1.0,end='out',wave=.28,length=7.,hook=.8,tip=WING,seed=2),curtain(0,both(92,168,5,lambda a:2.6),.86,3,0,vol=1.2,end='out',hook=.85,tip=WING,seed=4),curtain(0,both(98,160,3,lambda a:-.4),.50,4,0,vol=1.25,end='out',hook=.7,tip=WING,seed=6)))

# ---- ten of medium length
@style('lob','Collarbone Blunt Cut','#3b2a26','#1a100e','#84675c')
def _():
    # One line at the collarbone. It is made by broad masses that all end there, and gets its softness from their backs, not from a frayed hem.
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),seam(0.),slick(0,60,92,4,-2.4,.78),temple(0,2,-2.2,.60)),fringe=lambda:chain(veil(0,64,86,lambda a:.85,short=.35,cols=5,front=True),(hang((s*.15,-9.2,-3.1+.45*i),s*a,.9+.05*(i%2),w,t,1+.4*(i%2),vol=.12,front=True,tip=HEM,end='in',hook=.16) for s in(-1,1) for i,(a,w,t) in enumerate(((63,.62,1),(70,.80,0),(78,.66,0),(85,.78,0))))),hair=lambda:chain(veil(0,86,180,lambda a:.7,short=.30,cols=15),curtain(0,both(89,180,8,lambda a:.72),.98,1,0,tip=BLUNT,vary=.26,end='in',hook=.16),curtain(0,both(95,170,4,lambda a:.66),.44,2,0,tip=BLUNT,vary=.3,seed=3,end='in',hook=.16)))
@style('pageboy','Page-Boy with a Full Fringe','#d9b987','#95703f','#fdf0d2')
def _():
    # Smooth over the crown, then one round roll inwards all the way about. The fringe is full and slightly arched, and its locks lean a little towards the temples.
    FULL=(.40,.85,1.,1.05,1.06,1.06,1.05,1.,.92,.72)
    fr=lambda:chain((hug([[x*.25,-9.2,-1.5],[x*.6,-9.05,-3.1],[x*.95,-7.4,-4.2],[x,-4.45+.5*(abs(x)/3.6)**2.4,-4.2]],.74,1,.05,16,BLUNT) for x in np.linspace(-3.55,3.55,8)),(hug([[x*.28,-9.2,-1.5],[x*.62,-9.1,-3.0],[x*.93,-7.9,-4.1],[x*1.0,-6.0,-4.25],[x*1.03+.10*sin(5*x),-4.42+.5*(abs(x)/3.6)**2.4+.07*sin(7*x+1),-4.2]],w,t,.22+.05*(i%2),20,BLUNT,blunt=True) for i,(x,w,t) in enumerate(((-3.6,.50,0),(-2.95,.60,0),(-2.15,.66,0),(-1.35,.54,1),(-.65,.62,0),(.15,.70,0),(.95,.56,0),(1.65,.62,1),(2.4,.64,0),(3.1,.56,0),(3.65,.48,0)))))
    return dict(head=lambda:chain(cap(),fr(),slick(0,64,92,4,-3.0,.86)),fringe=lambda:chain(veil(0,58,86,lambda a:-.9,vol=.45,short=.7,cols=6,front=True),curtain(0,both(60,85,4,lambda a:-.85),.82,1,0,vol=.55,end='in',tip=FULL,vary=.2,hook=1.)),hair=lambda:chain(veil(0,85,180,lambda a:-.4,vol=.5,short=.7),curtain(0,both(88,180,8,lambda a:-.35),1.08,1,0,vol=.6,end='in',tip=FULL,vary=.24,hook=1.05),curtain(0,both(97,168,4,lambda a:-.5),.44,2,0,vol=.65,end='in',tip=FULL,vary=.3,seed=2,hook=1.)))
@style('sidewave','Deep-Parted Shoulder Waves','#6e4a33','#362014','#b98d6a')
def _():
    # The deep parting throws nearly all of it to her right, where it stands high at the root and dips over the brow. The other side lies close and is quieter.
    w=dict(wave=.58,length=4.0)
    return dict(head=lambda:chain(cap(brow=BROW),hairline(2.3),seam(2.3),slick(2.3,62,94,4,-2.6,.86),sweep(2.3,-4.25,-4.5,7,.84,lift=.50,drop=.8),temple(2.3,2,-2.4,.55,sides=(1,))),fringe=lambda:chain((hang(rooted(2.3,-3.0+.2*i),-a,y,k,t,l,vol=v,front=True,phase=.6+.06*i,**w) for i,(a,y,k,t,l,v) in enumerate(((59,-.2,.62,1,1,.9),(66,1.6,.92,0,1,.95),(74,2.6,.96,0,1,.9),(82,2.4,.86,1,0,.8),(70,.4,.34,0,2,1.05)))),(hang(rooted(2.4,-2.6),a,y,k,t,1,vol=.25,front=True,phase=.9,**w) for a,y,k,t in((72,.6,.60,0),(80,1.6,.70,0),(85,.2,.36,1)))),hair=lambda:chain(veil(2.3,86,180,lambda a:2.0,vol=.4,short=1.,wave=.4,length=4.,phase=1.4,n=24),curtain(2.3,both(89,180,7,lambda a:2.4),1.08,1,0,vol=.5,phase=lambda i:.6+.12*sin(2*i),jitter=.4,**w),curtain(2.3,both(95,172,5,lambda a:1.2),.62,2,0,vol=.72,phase=lambda i:.72+.12*sin(2*i),seed=2,jitter=.7,**w),curtain(2.3,both(102,160,3,lambda a:-.2),.34,3,0,vol=.85,phase=lambda i:.8+.1*i,seed=5,jitter=.8,**w)))
@style('curlshag','Curly Shag with Curled Fringe','#8f5b34','#4a2a13','#d6a06b',parts=dict(twin=.34,riders=1.5))
def _():
    # Three lengths of curls with their own bores. The fringe is made of loose open curls that end above the eyes at different heights.
    fr=lambda:(hang((x*.4,-9.2,-1.8),float(np.degrees(np.arctan2(x,4.1))),y,.46*k,t,1+.5*(i%2),vol=.45,curl=.36*k,turn=2.3,phase=p,sides=6,free=-4.9,seat=-2.4,drift=0) for i,(x,y,k,t,p) in enumerate(((-3.6,-4.0,1.,0,.4),(-2.75,-4.6,1.15,0,2.),(-1.9,-4.9,.85,1,3.6),(-1.05,-4.5,1.1,0,5.),(-.2,-4.95,.9,0,.9),(.65,-4.55,1.15,0,2.6),(1.5,-4.95,.85,1,4.2),(2.35,-4.6,1.1,0,5.7),(3.1,-4.7,.9,0,1.4),(3.75,-3.9,1.,0,3.))))
    def lay(front):
        r=np.random.default_rng(9)
        for l,(y,n) in enumerate(((2.6,8),(.6,7),(-1.8,6))):
            for i,a in enumerate(np.linspace(62,178,n)):
                for s in(-1,1):
                    g=r.uniform(-1,1,5);k=(1.12,.80,.96)[(i+l+(s>0))%3]
                    if (a<88)==front:yield hang(rooted(s*.2,-3+6*a/180),s*(a+3*g[0]),y+.55*g[1],.68*k,int(g[2]>.5),l*.8,vol=.55+.45*l,curl=.47*k*(1+.1*g[3]),turn=(y+6)/(2.15*k),phase=3*g[4],front=front,sides=6,seat=-3.2+.8*g[2],drift=.35,wave=.2,length=2.6)
    return dict(head=lambda:chain(cap(),slick(0,22,92,6,-4.0,.84),fr()),fringe=lambda:lay(True),hair=lambda:chain(veil(0,92,180,lambda a:2.0,vol=.55,short=1.,wave=.3,length=2.6,n=20),lay(False)))
@style('twistout','Shoulder Twist-Out','#2d1c15','#100806','#6b4837','coil')
def _():
    # Opened twists: every group is two soft strands that still wind round each other, swell in the middle and part at the end.
    def group(q,R,t,p):
        n=len(q);u=np.linspace(0,1,n);tan,o,e=frame(q);L=run(q)[-1];env=np.interp(u,[0,.1,.45,.8,1],[.25,.8,1.2,1.05,.75])
        for j in(0,1):
            b=TAU*L/4.6*u+p+pi*j;f=e*cos(b)[:,None]+o*sin(b)[:,None];yield strand(q+f*(R*.62*env)[:,None],np.interp(u,[0,.06,.3,.75,.93,1],[.3,.7,1,.95,.5,.04])*R*1.02,t if j==0 else 1-t if p>1.5 else t,.72,5,out=f+.4*o,shine='wind',step=.52)
    r=np.random.default_rng(3);P=[(s,l,i,a+2.5*r.uniform(-1,1),y+.6*r.uniform(-1,1),r.uniform(0,3),r.uniform(-1,1)) for l,(y,n) in enumerate(((1.0,8),(-.4,7),(-2.0,7),(-3.8,5))) for i,a in enumerate(np.linspace(60,177,n)) for s in(-1,1)]
    def b(front):
        for s,l,i,a,y,p,g in P:
            if (a<88)==front:yield from group(way(rooted(-1.0+s*.2,-3+6*a/180),s*a,y,l*.8,.55+.50*l,front=front),.46*(1+.22*g),int(g>.6),p)
    top=lambda:(x for i in range(5) for s in(-1,1) for x in group(onhead(path(np.array([[-1.0+.2*s,-9.2,-3+1.3*i],[-1+s*1.6,-9.1,-3.3+1.3*i],[-1*(s<0)*.4+s*(3.1),-7.9,-3.2+1.3*i],[s*4.5,-6.0+.2*i,-2.6+1.3*i]]),60),.48+.18*(i%2)),.46*(1+.15*sin(2.3*i+s)),int(i==2),1.1*i))
    return dict(head=lambda:chain(cap(),seam(-1.),slick(-1.0,48,177,8,-4.6),top()),fringe=lambda:b(True),hair=lambda:chain(veil(-1.,92,180,lambda a:.4,vol=.6,short=1.,n=16),b(False)))
@style('bouffant','Bouffant Flip','#a34a2a','#561d0c','#e69a72')
def _():
    # The lift sits behind the brow and runs down evenly to a collar of ends that turn up and out in one curve.
    FLIP=(.35,.80,1.,1.06,1.08,1.04,.96,.82,.58,.30,.03)
    top=lambda:(hug([[x*.9,-7.1,-4.0],[x,-9.0,-3.4],[x*1.05,-10.6,-.6],[x*1.02,-10.2,2.6],[x*.95,-7.2,4.9],[x*.95,-4.6,4.9]],w,t,l-.45*(abs(x)/3.8)**2,26,(.75,.95,1.05,1.05,1,.9,.6,.05),sink=.9,flat=.40) for x,w,t,l in((*((x,.86,1,.72) for x in np.linspace(-3.6,3.6,9)),*((x+.14*sin(4*i),.80*(1+.16*sin(2.6*i)),int(i%4==1),.92) for i,x in enumerate(np.linspace(-3.5,3.5,9))),(-2.4,.30,0,1.12),(-.7,.36,0,1.16),(1.3,.30,0,1.14),(2.7,.26,0,1.08))))
    return dict(head=lambda:chain(cap(),slick(0,58,176,8,-3.6,.86),top()),fringe=lambda:chain(curtain(0,both(63,85,3,lambda a:-.9),.84,1,0,z=(-1.6,3.2),vol=.22,lift=.02,end='out',tip=FLIP,hook=1.05),curtain(0,((68,-1.5),(-70,-1.4)),.36,2,0,z=(-1.4,3.2),vol=.45,end='out',tip=FLIP)),hair=lambda:chain(veil(0,86,180,lambda a:-.2,vol=.5,short=.5,end='out'),curtain(0,both(88,180,7,lambda a:.2),1.10,1,0,vol=.35,end='out',tip=FLIP,hook=1.15),curtain(0,both(94,172,5,lambda a:-.6),.74,2,0,vol=.5,end='out',tip=FLIP,hook=1.05,seed=3)))
@style('roundafro','Rounded Cloud Afro','#33211a','#130a07','#765242','coil',parts=dict(small=.26))
def _():return dict(head=lambda:chain(cap(),cloud((7.35,6.5,6.6),165,1,.68,.33,face=-6.2,low=-.6,center=(0,-6.1,.9),reach=1.05,groups=26,sizes=(.62,1.5),sides=5,skip=lambda p:((p[...,2]<-1.7)&(p[...,1]>-5.2+.55*(p[...,2]+4.2)))|((p[...,2]<.6)&(p[...,1]>-3.4)),fade=lambda p:.62+.38*ease((abs(p[2]+1.5)*(p[1]>-6.0)+(p[1]<=-6.0)*3)/2.5))),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('winged','Winged Mid-Length Sweep','#7b5a45','#3e2a1d','#c7a386')
def _():
    # Four wings on each side leave the parting, sweep back over the ears and close behind like feathers of one wing, each edge resting on the next.
    WING=(.35,.85,1.05,1.12,1.10,1.02,.88,.62,.32,.04)
    wing=lambda:(hug([[s*.1,-9.3,-3.0+1.0*i],[s*2.0,-9.4,-3.6+1.0*i],[s*4.0,-7.6,-3.3+1.0*i],[s*5.0,-5.6+.5*i,-2.0+1.0*i],[s*5.0,-4.6+.7*i,.0+.9*i],[s*4.5,-4.2+.85*i,2.2+.7*i]],w,t,.62-.10*i+.08*k,24,WING,flat=.44) for s in(-1,1) for k,i,w,t in((0,0,.92,0),(0,1,.86,0),(0,2,.90,1),(0,3,.82,0),(1,.5,.34,0),(1,1.6,.30,0)))
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),seam(0.),slick(0,70,177,8,-4.4,.88),wing()),fringe=lambda:iter(()),hair=lambda:chain(veil(0,92,180,lambda a:2.6,vol=.3,short=1.2),curtain(0,both(93,180,7,lambda a:3.0-.5*((180-a)/90)**2),1.02,1,0,vol=.35,end='out',tip=WING,hook=.8,jitter=.4),curtain(0,both(97,170,5,lambda a:1.2),.66,2,0,vol=.6,end='out',tip=WING,hook=.8,seed=2,jitter=.6)))
@style('twotwists','Twin-Twist Half-Up Waves','#e0b9a0','#a1705a','#fff0e2')
def _():
    # On each side two twists start at the temple, draw in hair from below and lie side by side until they meet in one small knot.
    def tw():
        for s in(-1,1):
            for i in(0,1):
                q=onhead(path(np.array([[s*1.2,-8.3,-3.9],[s*2.8,-8.5,-2.6],[s*4.0,-7.6,.0],[s*3.4,-6.9,2.9],[s*.42,-6.15,4.6]])+[0,.82*i,0],80),(.62+.66*ease(np.linspace(0,1.6,80))-.12*i)[:,None]);u=np.linspace(0,1,80);tan,o,e=frame(q)
                for j in(0,1):b=TAU*(4.4-.5*i)*u*s+pi*j+i;f=e*cos(b)[:,None]+o*sin(b)[:,None];yield strand(q+f*(.25*np.interp(u,[0,.15,.7,1],[.3,.8,1.1,.7]))[:,None],np.interp(u,[0,.12,.6,.9,1],[.2,.75,1.1,1.,.5])*.37,j,.72,6,out=o+.45*f,shine='wind',step=.42)
    knot=lambda:chain(tie((0,-5.85,5.45),(0,0,1),.70,.17,1,2),bun((0,-5.85,5.45),(0,0,1),.95,2.0,w=.36,high=.6))
    w=dict(wave=.50,length=4.4)
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),seam(0.),slick(0,62,92,3,-4.4,.80),tw(),knot()),fringe=lambda:chain((hang((s*3.6,-8.0,-2.2),s*a,y,k,t,1,vol=.25,front=True,phase=.9,**w) for s in(-1,1) for a,y,k,t in((68,-1.4,.26,0),(76,.4,.42,0),(83,1.8,.50,0)))),hair=lambda:chain(veil(0,86,180,lambda a:3.6,vol=.2,short=1.1,wave=.35,length=4.4,phase=1.5,n=22),curtain(0,both(88,180,7,lambda a:4.2),1.06,1,0,vol=.3,phase=lambda i:.2*sin(2*i),jitter=.5,**w),curtain(0,both(95,170,5,lambda a:2.8),.62,2,0,vol=.5,phase=lambda i:.4+.2*sin(2*i),seed=2,jitter=.8,**w),(hang((x*.6,-6.0,5.0),180-18*x,y,k,t,2.4,wave=.4,length=4.2,phase=p) for x,y,k,t,p in((-.75,2.0,.42,0,.3),(-.1,3.1,.58,0,.9),(.55,2.4,.46,1,.5),(.95,1.2,.26,0,1.3)))))
@style('shortlocs','Shoulder Locs Swept Aside','#5c4030','#2b1a11','#a07c60','rope',parts=dict(cols=2,riders=1.2))
def _():
    # The parting is far over. From there everything runs one way over the brow. The locs differ in thickness, and some fork a little below their roots.
    r=np.random.default_rng(12);P=[(s,l,i,a+2*r.uniform(-1,1),(1.2,.0,-1.6)[l]+.7*r.uniform(-1,1),r.uniform(-1,1)) for l,n in enumerate((9,8,6)) for i,a in enumerate(np.linspace(60,177,n)) for s in(-1,1) if not(s>0 and a<80)]
    b=lambda front:(roped(rooted(1.9+s*.15,-3+6*a/180),s*a,y,.44*(1+.24*g),int(g>.45),l*.8,front,.36,2,.10,.33+.35*l,7,.42,.07,.4,9.) for s,l,i,a,y,g in P if (a<88)==front)
    sw=lambda:(rope(onhead(path(np.array([[1.9,-9.2,-3.0+.9*i],[.2,-9.2,-3.8+.8*i],[-2.2,-8.0,-4.1+.7*i],[-3.9,-6.0-.1*i,-3.6+.7*i],[-4.65,-4.0+.4*i+.25*sin(3*i),-2.9+.7*i]]),30),.32+.20*(j%2)),.44*(1+.20*sin(2.7*i)),int(j%4==2),.36,2,.10,7,9.,tip=.45,fuzz=.07,seed=j) for j in range(8) for i in(j*.75,))
    return dict(head=lambda:chain(cap(),seam(1.9),slick(1.9,56,177,8,-4.0),sw()),fringe=lambda:b(True),hair=lambda:chain(veil(1.9,92,180,lambda a:.6,vol=.4,short=1.2,n=14),b(False)))

# ---- ten short ones
@style('sidepixie','Long-Fringed Pixie','#b98a55','#6d4a22','#f0d3a2')
def _():
    # The head keeps its shape. Hair gets shorter from the crown down to the nape in three tapering rows, and only the fringe is long.
    row=lambda ys,n,w,l,sd:(hug([[2.0+(at(a,0)[0]-2.0)*.15,-9.2,(-3+6*abs(a)/180)],at(a*.98,-8.0),at(a,-6.2),at(a+4*g,y+.35*g)],w*(1+.22*g),int(g>.6),l+.05*(i%2),16,LEAF) for r in(np.random.default_rng(sd),) for i,a in enumerate(np.linspace(-178,176,n)) for g in(r.uniform(-1,1),) for y in(max(-9,min(line(a)+.35,ys)),) if abs(a)>44)
    nape=lambda:(hug([at(a,y-1.7),at(a*.997,y-.8),at(a*.99,y)],w,t,.02,10,(.4,1,1,.8,.4,.03)) for a,y,w,t in((-168,-.35,.42,0),(-154,-.5,.38,1),(-140,-.7,.40,0),(-127,-1.0,.36,0),(168,-.4,.40,1),(154,-.45,.42,0),(140,-.75,.36,0),(127,-1.05,.38,0),(180,-.25,.40,0)))
    side=lambda:(hug([at(s*62,-6.6),at(s*66,-5.2),at(s*(69+3*i),-3.9+.5*i),at(s*(71+4*i),-2.9+.55*i-.3*(i==2))],(.36,.30,.20)[i],i%2,.16,14,LEAF) for s in(-1,1) for i in range(3))
    fr=lambda:chain(sweep(2.0,-4.1,-4.0,7,.80,lift=.36,drop=.9),[hug([[2.0,-9.2,-2.8],[.2,-9.0,-3.9],[-2.2,-7.3,-4.3],[-3.8,-5.0,-3.9],[-4.2,-3.6,-3.2]],.30,0,.66,24,LEAF),hug([[2.0,-9.2,-2.4],[.5,-9.2,-3.5],[-1.9,-7.9,-4.2],[-3.4,-5.9,-4.0],[-3.9,-4.6,-3.8]],.22,1,.70,24,LEAF)],(hug([[2.0,-9.2,-2.9+.7*i],[2.9,-8.6,-3.6+.7*i],[3.8,-7.0,-3.3+.7*i],[4.3,-5.2,-2.5+.6*i]],.56,int(i==1),.18,16,LEAF) for i in range(3)))
    return dict(head=lambda:chain(cap(brow=BROW),hairline(2),seam(2.),row(-1.6,15,.62,.06,1),row(-3.0,17,.60,.17,2),row(-4.8,14,.54,.30,3),napes(-6.0,100,.56,7,.10,.1),side(),fr()),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('spiky','Tousled Crop','#5a4a45','#29201d','#a5928a',parts=dict(open=.55,sway=.6))
def _():
    # The hair turns round a whorl at the crown and is only then disarranged: whole tufts lean one way, a few cross them, and their tips are soft.
    def tufts():
        # Four rings of locks from the whorl outwards. Each lies on the head for most of its way and lets go only at the tip; the upper ones cover the roots of the lower.
        r=np.random.default_rng(21);W=np.array([.6,0,1.5])
        for ring_,(h0,h1,n,l) in enumerate(((.52,1.,17,.05),(.34,.86,16,.16),(.16,.68,13,.27),(.02,.46,9,.38))):
            for i in range(n):
                g=r.uniform(-1,1,5);a=-180+360*(i+.5*(ring_%2))/n+5*g[0];b=abs((a+180)%360-180)
                if ring_==0 and b<48:continue
                e=min(line(a)+.30,-3.0) if ring_==0 else min(line(a)-.1,-3.4);lean=16*sin(np.radians(2*a+40))+13*g[1]
                def P(h,d):
                    A=at(a+lean*d,e);v=np.array([W[0],-9.25,W[2]]);y=min(-4.3,e) if b<48 else e;t=h/.5;return v*(1-t)+np.array([A[0]*1.0,-9.1,W[2]*.2+A[2]*.8])*t if h<.5 else np.array([A[0],-9.1+(y+9.1)*(h-.5)/.5,A[2]])
                h=np.linspace(h0,h1+.06*g[2],6);q=path(np.array([P(min(1.,x),d) for x,d in zip(h,np.linspace(0,1,6)**1.5)]),40);u=np.linspace(0,1,40);k=(1.12,.84,.98,.66)[i%4]
                yield strand(onhead(q,(-.34*(1-ease(u/.22))+l*ease(u/.25)+(.34+.20*g[3])*ease((u-.55)/.45)**1.3)[:,None]),np.array([.55,.85,1.,1.05,1.,.88,.68,.40,.05])*.62*k,int(i%5==2),.36,7)
    fr=lambda:(hug([[x*.4+.5,-9.1,-2.0],[x*.75+.2,-8.7,-3.6],[x*.95,-7.2,-4.2],[x+b,y,-4.25]],w,t,l,16,LEAF) for x,y,b,w,t,l in((-3.4,-5.3,-.35,.50,0,.22),(-2.6,-5.9,-.5,.54,1,.30),(-1.7,-5.5,-.45,.46,0,.40),(-.8,-6.1,-.2,.56,0,.30),(.2,-5.6,-.45,.50,0,.42),(1.1,-6.0,-.1,.54,1,.30),(2.0,-5.6,.25,.48,0,.40),(2.8,-5.9,.3,.52,0,.28),(3.5,-5.1,.3,.44,0,.22)))
    return dict(head=lambda:chain(cap(),curtain(.4,both(50,177,10,lambda a:max(-3.4,line(a)+.1)),.66,0,1,lift=.02,tip=LEAF),napes(-4.4,108,.48,6,.06,.1),tufts(),fr()),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('frenchbob','Paris Bob','#241d1f','#0d090a','#6c5d62')
def _():
    # Cut at the mouth, a touch longer in front. The locks fall straight over the ear and bend in only at the end, and the nape is cut round.
    f=lambda a:-1.95+.30*ease((a-95)/70)
    return dict(head=lambda:chain(cap(),napes(-3.0),blunt(-4.25,9,.64,arch=.35,uneven=.11),slick(0,64,92,4,-3.0,.80)),fringe=lambda:chain(veil(0,56,87,lambda a:-1.95,vol=.35,short=.5,cols=7,front=True),(hang(rooted(s*.1,-3.2+.3*i),s*a,-1.95+y,w,t,1+.3*(i%2),vol=.45,tip=BLUNT,end='in',front=True,hook=.35) for s in(-1,1) for i,(a,w,t,y) in enumerate(((57,.58,0,.12),(64,.70,0,0),(72,.56,1,.03),(79,.72,0,0),(86,.60,0,.02))))),hair=lambda:chain(veil(0,85,180,f,vol=.3,short=.5),curtain(0,both(89,180,8,f),.92,1,0,vol=.42,tip=BLUNT,end='in',vary=.26,hook=.45),curtain(0,both(97,166,4,lambda a:f(a)-.10),.40,2,0,vol=.5,tip=BLUNT,end='in',vary=.3,seed=3,hook=.45)))
@style('aline','Swept A-Line Bob','#c9c2c4','#7f7a86','#ffffff')
def _():
    # The line rises from below the chin in front to the nape behind. Three stacked rows at the back carry the shape, so it is round there and flat at the sides.
    f=lambda a:.6-2.9*np.clip((a-60)/120,0,1)
    return dict(head=lambda:chain(cap(brow=BROW),hairline(-1.3),napes(-3.2),seam(-1.3),slick(-1.3,60,92,4,-3.0,.80),sweep(-1.3,4.15,-4.7,6,.76,lift=.32,drop=.7),temple(-1.3,2,-2.6,.55,sides=(-1,))),fringe=lambda:chain(veil(-1.3,58,87,f,vol=.2,short=.35,cols=7,front=True),curtain(-1.3,both(59,86,5,f),.74,1,0,vol=.28,tip=HEM,front=True,vary=.24),curtain(-1.3,((69,f(69)),(-73,f(73))),.30,2,0,vol=.32,tip=BLUNT,front=True)),hair=lambda:chain(veil(-1.3,85,180,f,vol=.35,short=.35,free=-4.3),curtain(-1.3,both(89,180,8,f),.92,1,0,vol=.45,tip=BLUNT,free=-4.3,vary=.24,end='in',hook=.4),curtain(-1.3,both(110,180,7,lambda a:f(a)-.7),.62,1.6,0,vol=.62,tip=LEAF,free=-4.4,vary=.26,end='in',hook=.3,seed=2),curtain(-1.3,both(118,177,6,lambda a:f(a)-1.5),.54,2.3,0,vol=.74,tip=LEAF,free=-4.6,vary=.28,end='in',hook=.3,seed=4)))
@style('fingerwave','Finger-Waved Crop','#3a2320','#180c0a','#94655c',parts=dict(least=.28,riders=1.3))
def _():
    # Each side is one sheet, laid in water waves by the fingers: four soft ridges run from the brow round to the nape, and the strands swing left and right between them.
    P=1.9;W=2.55
    def way_(s,z,t,off=0.):
        side=s*4.4;x=np.clip(t,0,1);g=np.clip((z+3.3)/6.9,0,1);q=np.stack([P+(side-P)*np.minimum(1,x*1.5),-9.2+(6.0+2.1*np.clip(g*1.25,0,1)-.9*(g<.12))*np.clip(x-.28,0,1)/.72,z+0*x],-1);q[...,2]+=.62*sin(TAU*W*x+.6+.5*g)*ease(x/.16)+.7*x*(1-g)-.2*x;c=.5+.5*cos(TAU*W*x+.6+.5*g+pi*.5);return onhead(q,(-.30*(1-ease((1-x)/.06))+.07+off+.30*c**1.6*ease(x/.16)*ease((1-x)/.10))[...,None]),c
    def sheet():
        for s in(1,-1):
            n,m=44,54;t=np.linspace(0,1,n)[:,None]*np.ones((1,m));z=(np.linspace(-3.55,3.75,m)[None]*np.ones((n,1)));q,c=way_(s,z,t);g=grid(q);v=g.vertices
            if (v[:,5:]*normal(v[:,:3])).sum()<0:v[:,5:]*=-1;g.faces=g.faces[:,::-1]
            v[:,3]=np.tile(abs((np.linspace(0,9,m)%2)-1),n);v[:,4]=(.31+.24*(1-c)*ease(t/.1)-.12*(1-ease(t/.12))).ravel();yield tone(g,0)
    def over():
        # Single locks ride on the sheet and break its evenness.
        for s in(1,-1):
            for i,z in enumerate((-3.35,-2.5,-1.35,-.2,1.05,2.2,3.3)):
                q,_c=way_(s,np.full(60,z),np.linspace(.02,.97,60),.045);yield strand(q,np.array([.3,.8,1.,1.,1.,.95,.8,.5,.05])*(.44,.22,.34,.18,.40,.24,.34)[i],int(i in(2,5)),.26,6)
    kiss=lambda:(strand(onhead(path(np.array([at(s*62,-4.9),at(s*60,-4.0),at(s*57,-3.35),at(s*52,-3.15),at(s*49.5,-3.55),at(s*52,-3.95),at(s*55,-3.75)]),44),(.02+.05*np.linspace(0,1,44))[:,None]),np.array([.7,1.,1.,.85,.6,.4,.05])*.24,0,.5,6) for s in(-1,1))
    def brow_():
        # Over the forehead the waves lie across: from the parting they dip towards the brow and rise again to the temple.
        for s,n in((-1,5),(1,3)):
            for i in range(n):
                u=np.linspace(0,1,48);x=P+(s*4.25-P)*np.minimum(1,u*1.12);y=-8.95+.42*i+(1.7+.36*i)*u**1.5+(.40*sin(TAU*(1.9 if s<0 else 1.1)*u+.5*i-.6)*ease(u/.15));z=-3.9+2.6*ease((u-.80)/.20)+.12*i;yield strand(onhead(np.stack([x,y,z],1),(.16+.10*(n-i)/n-.2*ease((u-.93)/.07))[:,None]),np.array([.35,.85,1.05,1.05,1.,.9,.5])*(.52,.44,.50,.40,.46)[i],int(i==3),.34,7)
    def rear():
        for i,x in enumerate(np.linspace(-3.3,3.3,8)):
            u=np.linspace(0,1,54);yield strand(onhead(np.stack([P*.4*(1-u)+x*(.55+.45*np.minimum(1,u*2))+.42*sin(TAU*2.05*u+.7)*ease(u/.2),-9.1+8.1*u**1.25,1.2+3.3*np.minimum(1,u*2.2)],1),(.10+.06*(i%2)-.25*ease((u-.93)/.07))[:,None]),np.array([.4,.9,1.05,1.05,1.05,1.,.85,.4])*(.60,.50,.56,.46)[i%4],int(i%3==2),.36,7)
    return dict(head=lambda:chain(cap(),sheet(),over(),brow_(),rear(),kiss()),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('twa','Tapered Short Coils','#2a1a14','#0e0705','#684a3b','coil',parts=dict(small=.30))
def _():
    # The coils are largest on top, become smaller towards the temples and end at the nape as a close, soft nap.
    k=lambda p:.52+.80*ease((-3.2-p[1])/5.2)
    return dict(head=lambda:chain(cap(off=-.02,bump=.05),cloud((4.70,5.2,4.65),180,6,.32,.215,1.4,-6.5,-.7,(0,-5.0,.35),reach=.7,fade=k,groups=24,sizes=(.75,1.35),sides=5,skip=lambda p:(p[...,1]>-4.7)&(abs(p[...,0])>3.1)&(p[...,2]<1.5))),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('curlbob','Round Curled Bob','#9c3f2f','#52190f','#e08a70',parts=dict(twin=.30,riders=1.3,seed=2))
def _():
    # Close to the head, as before. The roundness comes from four rows of curls that get tighter downwards; the lowest turn under.
    def lay(front):
        r=np.random.default_rng(14)
        for l,(y,n) in enumerate(((-.9,9),(-2.0,8),(-3.3,7),(-4.8,6))):
            for i,a in enumerate(np.linspace(56,177,n)):
                for s in(-1,1):
                    g=r.uniform(-1,1,5);k=(1.10,.86,1.0)[(i+l+(s>0))%3]
                    if (a<88)==front:yield hang(rooted(-1.4+s*.2,-3+6*a/180),s*(a+2.5*g[0]),y+.25*g[1],.76*k,int(g[2]>.55),l*.6,vol=.42+.20*l,curl=.42*k*(1+.08*g[3]),turn=2.5+.35*g[4],phase=3*g[3],front=False,sides=6,seat=-3.8+.6*g[2],drift=.15,wave=.18,length=2.4)
    return dict(head=lambda:chain(cap(),napes(-3.0),seam(-1.4),slick(-1.4,36,92,6,-4.6),(hang(rooted(-1.4,-2.6+.5*i),20+13*i,-5.6+.5*i+.15*sin(4*i),.54*(1+.15*sin(3*i)),int(i==2),1,vol=.42,curl=.36,turn=1.8,phase=1.3*i,sides=6,free=-5.6,seat=-3,drift=0) for i in range(5))),fringe=lambda:lay(True),hair=lambda:chain(veil(-1.4,90,180,lambda a:-1.4,vol=.4,short=.5,n=14),lay(False)))
@style('asym','Asymmetric Tucked Bob','#5b3a5c','#2a162b','#a87fa9')
def _():
    # Her left side goes behind the ear and shows it. All the weight hangs on her right, and the hem climbs from there round the nape.
    L=lambda lo,hi,n,l,t,v:((a,l,(i+t)%2,v) for i,a in enumerate(np.linspace(lo,hi,n)))
    tuck=lambda:(hug([[2.3,-9.2,-3.0+.8*i],[3.5,-8.1,-3.2+.8*i],at(66+7*i,-6.1+.1*i),at(84+6*i,-4.6+.15*i),at(103+5*i,-3.6+.25*i),at(120+4*i,-2.75+.2*i)],w,t,.16+.05*(i%2),18,TIP) for i,(w,t) in enumerate(((.60,0),(.66,0),(.54,1),(.64,0),(.56,0))))
    R=lambda a:1.15-.035*(86-a) if a<88 else -.4-1.9*(a-88)/92
    fr=lambda:chain(veil(2.2,58,87,lambda a:1.0,vol=.35,short=.4,cols=7,both_=-1,front=True),(hang(rooted(2.2,-3+.2*i),-a,R(a),w,t,1+.3*(i%2),vol=.45,tip=HEM,front=True,end='in',hook=.3) for i,(a,w,t) in enumerate(((58,.62,0),(66,.80,0),(74,.62,1),(80,.82,0),(87,.66,0)))),[hang(rooted(2.2,-2.6),-70,R(70)-.05,.28,0,2.2,vol=.5,tip=BLUNT,front=True)])
    back=lambda:chain(veil(2.2,85,180,R,vol=.3,short=.5,both_=-1),(hang(rooted(2.2,3.*(a/180)),-a,R(a),.92*(1+.2*sin(3*i)),int(i%4==2),1+.3*(i%2),vol=.4,tip=BLUNT,front=False,end='in',hook=.4) for i,a in enumerate(np.linspace(89,180,8))),(hang(rooted(2.2,3.*(a/180)),-a,R(a)-.1,.36,0,2.1,vol=.46,tip=BLUNT,front=False,end='in',hook=.4) for a in(101,127,152)),veil(2.2,118,180,lambda a:-2.25,vol=.1,short=.5,both_=1,cols=8),(hang(rooted(2.2,3.*(a/180)),a,-2.25+.25*(a<130),.80*(1+.18*sin(4*i)),int(i%3==1),1+.3*(i%2),vol=.2,tip=BLUNT,front=False,end='in',hook=.5) for i,a in enumerate(np.linspace(120,177,5))))
    return dict(head=lambda:chain(cap(brow=BROW),hairline(2.2),seam(2.2),napes(-3.0),(hang(rooted(2.2,-3+6*a/180),-a,-3.4,.80,1,0,tip=POINT) for a in(62,75,88)),(hang(rooted(2.2,-3+6*a/180),s*a,-3.4,.80,1,0,tip=POINT) for a in(125,142,158,174) for s in(-1,1)),sweep(2.2,-4.15,-4.1,7,.80,lift=.40,drop=.7),tuck()),fringe=fr,hair=back)
@style('softmullet','Soft Nape-Length Cut','#8d7a6a','#4b3c30','#d8c7b5')
def _():
    # As close to the head as before. The crown lies in broad petals, the nape in thin long ones, and between them the lengths change gradually.
    fr=lambda:layered([(-3.6,-4.7,.30,.85),(-2.85,-5.25,.28,1.),(-2.0,-5.5,.18,.85),(-1.2,-5.2,.20,1.05),(-.35,-5.65,-.05,.85),(.5,-5.3,-.15,1.),(1.35,-5.6,-.12,.85),(2.15,-5.2,-.25,1.05),(2.95,-5.2,-.25,.85),(3.6,-4.6,-.3,.85)],w=.92,lift=.20,root=-1.5,shape=SOFT)
    return dict(head=lambda:chain(cap(),slick(0,50,178,9,-3.4,.74),fr(),curtain(0,both(57,170,8,lambda a:-3.7),.76,1,0,vol=.35,jitter=1.0,tip=LEAF)),fringe=lambda:chain(curtain(0,((64,-2.2),(-65,-2.6),(73,-1.9),(-74,-2.3),(82,-2.7),(-83,-2.2)),.46,1,0,vol=.28,jitter=.2,tip=LEAF)),hair=lambda:chain(veil(0,112,180,lambda a:.6,short=1.,narrow=.15,cols=9,n=14),curtain(0,both(112,180,7,lambda a:2.4),.50,1,0,narrow=.15,jitter=.8,seed=3,end='out',hook=.45,tip=LEAF,vary=.3),curtain(0,both(118,172,4,lambda a:.7),.40,2,0,narrow=.12,jitter=.6,seed=7,end='out',hook=.45,tip=LEAF,vary=.3),curtain(0,both(98,176,7,lambda a:-1.2),.54,2,0,vol=.28,jitter=.5,seed=4,end='out',hook=.4,tip=LEAF)))
@style('garconne','Slicked Side-Parted Crop','#1d1a1c','#080708','#7a747c',gleam=1.15,parts=dict(riders=2.,stray=.05,fine=.36))
def _():
    # Combed flat with a sharp parting. The comb leaves low ridges, the ends go behind the ear, and at the nape the hair is short and lies in.
    big=lambda:(hug([[2.4,-9.3,-3.3+.62*i],[.6,-9.6,-3.7+.68*i],[-2.0,-9.1,-3.1+.70*i],[-4.1,-7.0,-2.3+.66*i],[-4.4,-5.0,-1.2+.6*i],[-4.2,-3.7+.12*i,-.1+.52*i]],w,t,.20+.10*(i%2)+.12*(i<3),22,LAID+(.25,)) for i,(w,t) in enumerate(((.60,0),(.74,0),(.50,1),(.70,0),(.62,0),(.46,1),(.72,0),(.58,0),(.66,0),(.50,1),(.60,0))))
    sm=lambda:(hug([[2.45,-9.2,-3.2+.8*i],[3.4,-8.4,-3.4+.8*i],[4.2,-6.6,-2.8+.75*i],[4.4,-5.0,-1.6+.7*i],[4.2,-3.7+.1*i,-.2+.6*i]],w,t,.12+.05*(i%2),18,LAID+(.25,)) for i,(w,t) in enumerate(((.52,0),(.62,0),(.46,1),(.60,0),(.56,0),(.48,0),(.58,1),(.5,0))))
    nape=lambda:(hug([at(a,-4.2),at(a*.998,-2.6),at(a*.99,y)],w,t,.05+.05*(i%2),12,LEAF) for i,(a,y,w,t) in enumerate(((-176,-.6,.56,0),(-160,-.75,.48,0),(-145,-.8,.52,1),(-130,-1.1,.46,0),(-115,-1.7,.46,0),(166,-.65,.50,1),(150,-.75,.52,0),(135,-1.0,.46,0),(119,-1.6,.48,0))))
    side=lambda:(hug([at(s*(58+4*i),-5.6),at(s*(64+4*i),-4.6),at(s*(69+4*i),-3.6+.15*i),at(s*(70+4*i),-2.9+.2*i)],(.30,.24)[i],i,.06,12,LEAF) for s in(-1,1) for i in(0,1))
    return dict(head=lambda:chain(cap(),seam(2.4),slick(2.4,60,178,9,-4.6,.66),nape(),side(),sm(),big()),fringe=lambda:iter(()),hair=lambda:iter(()))

# ---- ten that are gathered up
@style('ballet','High Ballet Bun','#4a3328','#22140d','#967562')
def _():
    # Drawn tight and smooth: low ridges, one coil laid flat, its end tucked under. A few short hairs at the temple and the nape are all that escapes.
    T=(0,-8.9,2.9);o=(0,-.80,.60);c=np.array([0,-9.25,3.2])
    base=lambda:tie(c-np.array([0,-.8,.6])*.12,o,1.82,.17,1,2)
    return dict(head=lambda:chain(cap(),gather(T,w=.72,n=15,lift=.05,seed=3),base(),bun(c,o,2.12,3.1,w=.66,high=.80),(x for s in(-1,1) for x in chain(down(s*66,2,.62,.055),(hug([at(s*a,-.75),at(s*(a-3),-1.5),at(s*(a-5),-2.4)],.10,0,.03,10,LEAF,sink=.15) for a in(150,164))))),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('frenchtwist','French Twist','#c08a5a','#744824','#f2cfa3')
def _():
    # Both sides are swept to the middle of the back. The left one ends there; the right one is laid over it, turned in on itself and tucked away, so an edge runs up beside the roll.
    def at_(t,a,k=1.):R=np.interp(t,[0,.10,.32,.70,.92,1],[.35,1.05,1.42,1.18,.72,.25])*(1-.13*a/TAU)*k;return np.stack([.15-.55*t+R*cos(a+.75),-1.35-7.55*t+0*a,4.55-1.35*ease((t-.62)/.38)+R*sin(a+.75)*.80],-1)
    def roll():
        n=15;m=33;t=np.linspace(0,1,n)[:,None];a=np.linspace(0,TAU*1.18,m)[None];p=at_(t,a,.93);g=grid(p,False,True);c=np.stack([.15-.55*t+0*a,p[...,1],4.5-1.35*ease((t-.62)/.38)+0*a],-1)
        if (g.vertices[:,5:]*(p-c).reshape(-1,3)).sum()<0:g.vertices[:,5:]*=-1;g.faces=g.faces[:,::-1]
        g.vertices[:,3]=abs((np.repeat(t[:,0],m)*9)%2-1);g.vertices[:,4]=np.tile(.30+.3*abs(np.linspace(-1,1,m)),n);yield tone(g,1)
        # The locks run round the roll, a little upwards, and disappear in the fold.
        for i,(t0,w,k) in enumerate(((.05,.46,1.),(.15,.62,1.02),(.27,.70,1.05),(.39,.58,1.),(.50,.68,1.04),(.62,.60,1.02),(.73,.54,1.04),(.83,.44,1.02),(.92,.36,1.),(.33,.22,1.12),(.57,.20,1.12))):
            a=np.linspace(0,TAU*1.12,60);q=at_(np.clip(t0-.17+.34*a/TAU+.012*sin(2*a+i),0,1),a,k);c=np.stack([.15-.55*t0+0*a,q[:,1],4.5-1.35*ease((t0-.62)/.38)+0*a],1);yield strand(q,np.array([.4,.9,1.,1.04,1.02,1.,.95,.7])*w,int(i in(3,7)),.36,7,out=q-c,shine='wind',step=.42)
        e=at_(np.linspace(.03,.97,24),np.full(24,TAU*1.17),1.02);yield strand(e,np.array([.3,.8,1,1.05,.9,.25])*.27,0,.8,6,out=(-.3,0,1))
        yield strand(path(np.array([[-.4,-8.5,3.3],[-.55,-9.05,3.0],[-.25,-9.3,2.6],[.1,-9.25,2.2]]),30),np.array([.5,1.,.9,.5,.05])*.42,0,.6,7);yield strand(path(np.array([[.1,-1.9,5.0],[.25,-1.35,4.9],[.2,-1.0,4.5]]),24),np.array([.6,1.,.7,.1])*.34,0,.7,6)
    side=lambda:(hug([at(s*a,line(a)+.22),at(s*(a+(172-a)*.40),(line(a)+.22)*.58+(-7.6+5.2*(a-40)/126)*.42-.25+.08*sin(3*i)),[s*2.1-.1,-7.6+5.2*(a-40)/126-.10,4.3],[s*.5-.1,-7.7+5.3*(a-40)/126,4.6]],.84*(1 if k else 1+.18*sin(2.6*i+s)),1 if k else int(i%4==2),.06+.13*(1-k)+.05*(i%2),22,(.8,.95,1,1,1,1,.9,.8),sink=.24,flat=.32) for s in(-1,1) for k in(1,0) for i,a in enumerate(np.linspace(46+5*k,166,9)))
    return dict(head=lambda:chain(cap(),gather((-.2,-8.0,4.3),w=.76,n=6,hi=52,over=-9.8,lift=.12,end=.3),side(),roll(),(x for s in(-1,1) for x in down(s*68,2,.8,.06))),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('gibson','Gibson Pouf','#7d5334','#3f2413','#c99a70')
def _():
    # The hair is rolled up and over a full cushion on all sides, softly and not quite evenly, and wound to a small knot on top. The nape stays smooth.
    def pouf():
        r=np.random.default_rng(4)
        for k,n,w in((1,24,1.22),(0,22,.96),(2,9,.30)):
            for i,a in enumerate(np.linspace(-172,172,n)):
                g=r.uniform(-1,1,3)*(k!=1);b=np.radians(a+3*g[0]);y0=line(np.degrees(b))+.22;H=ease((abs(np.degrees(b))-62)/62);b1=b+.05*g[2]*(k==0);b2=b+.13*sin(3*b)*(k!=1);q=np.stack([[4.15*sin(b),y0,.25-4.05*cos(b)],[(5.3-.75*H)*sin(b),y0-.6-1.0*H,.3-(5.1-.55*H)*cos(b)],[(5.9-.35*H+.10*g[1])*sin(b1),y0-2.0-2.0*H-.3*cos(b),.4-(5.7-.30*H)*cos(b1)],[5.2*sin(b2),-9.3-.5*cos(b)-.12*g[1],.6-5.0*cos(b2)],[3.2*sin(b),-10.7,.7-3.0*cos(b)],[1.3*sin(b),-10.75,.8-1.2*cos(b)]])
                c=path(q,56);c=(c-[0,-6,.5])*(1-.05*(k==1)+.028*(k==2)+.012*(i%2))+[0,-6,.5];c[0]=q[0];yield strand(c,np.array([.42,.88,1.05,1.1,1.,.75,.4])*w*(1+.18*g[2]),int(k==1 or (k==0 and i%5==2)),.30,7 if k<2 else 6,out=unit(c-[0,-6.6,.5]))
    core=lambda:[ball((0,-7.4,.6),(4.75,3.05,4.55),1,28,12)]
    return dict(head=lambda:chain(cap(),core(),pouf(),bun((0,-10.7,.8),(0,-1,.05),1.65,2.5),(strand(path(np.array(q,float),36),np.array(LEAF)*w,0,.6,6,out=path(np.array(q,float),36)-[0,-10.6,.8]) for q,w in(([[-1.3,-10.9,-.2],[-.4,-12.0,-.3],[.9,-12.0,.7],[1.5,-11.1,1.8]],.34),([[1.2,-10.9,2.0],[1.9,-11.3,2.4],[2.3,-10.9,3.0]],.17)))),fringe=lambda:(wisp([[s*3.9,-5.9,-3.4],[s*(4.35+.1*i),-4.8,-3.6],[s*4.35,-3.4+.5*i,-3.6],[s*(4.5-.25*i),-2.4+1.1*i-.2*s,-3.5]],(.22,.13)[i],i) for s in(-1,1) for i in(0,1)),hair=lambda:iter(()))
@style('victory','Victory Rolls','#8c2f22','#44100a','#dd7b63')
def _():
    # Two hollow scrolls lie along the head; one sees into them from the front. The sheet that forms them is closed, broad locks run round it, and at the nape a third roll closes the shape.
    def rolls():
        for s in(-1,1):
            c=np.array([s*2.35,-9.0,-1.35]);u=np.array([s*.62,-.78,0]);v=np.array([-s*.78,-.62,0]);yield from scroll([c+[0,.05,-1.9],c+[0,0,0],c+[0,.05,1.9]],1.52,0,1.65,22,out=-u)
            for k,(z,w,t) in enumerate(((-1.72,.44,0),(-1.05,.52,0),(-.35,.40,1),(.30,.54,0),(1.0,.44,0),(1.68,.42,0),(-.72,.18,0),(.64,.16,0))):
                b=np.linspace(0,TAU*1.42,70);r=(1.72+(.07 if k>5 else 0))*(1-.30*b/(TAU*1.6))*(1-.02*k%.04);q=c+(r*cos(b+pi))[:,None]*u+(r*sin(b+pi))[:,None]*v+np.stack([0*b,0*b+.03*z*z,z+.10*sin(1.3*b+k)],1);yield strand(q,np.array([.6,1.,1.03,1.,.95,.75,.2])*w,t,.42,7,out=unit(q-(c+np.array([0,0,1.])*z)),shine='wind')
    up_=lambda:(hug([at(s*a,line(a)+.22),at(s*a,-7.2),[s*(1.5+.32*i),-8.8,-3.2+.62*i],[s*(2.2+.05*i),-9.3,-2.5+.5*i]],.74*(1+.15*sin(2.7*i)),int(i%3==1),.14+.05*(i%2),18,(.8,.95,1.,1.,1.,.9,.7),sink=.24) for s in(-1,1) for i,a in enumerate((6,19,32,45,58,70,83)))
    def under_():
        t=np.linspace(0,1,60);a=np.radians(94+172*t);h=sin(pi*t)**.45
        for i,(b0,w,k) in enumerate((*((TAU*j/9,(.60,.48,.56)[j%3],1.) for j in range(9)),(1.9,.18,1.10),(3.4,.16,1.10))):
            b=b0+.55*sin(pi*t);r=.98*h*k;y=-1.75+.35*h+r*sin(b);R=.25*(1-h)+r*cos(b);yield strand(np.stack([(4.55+R)*sin(a),y,.25-(4.6+R)*cos(a)],1),np.array([.15,.8,1,1.03,1.03,1,.8,.15])*w,int(i%4==3),.42,7,out=unit(np.stack([sin(a)*cos(b),0*t+sin(b)+.01,-cos(a)*cos(b)],1)))
    return dict(head=lambda:chain(cap(),seam(0,-1.),slick(0,92,177,9,-1.6),up_(),rolls(),under_()),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('highpony','High Straight Ponytail','#2c2120','#120b0b','#7c6462')
def _():
    # Smooth at the head, full behind the wrap. The locks of the tail end one after the other, the inner ones first, so it runs out to a soft brush.
    T=(0,-9.0,3.0);o=(0,-.75,.66)
    return dict(head=lambda:chain(cap(),gather(T,w=.72,n=15,lift=.06,seed=2),tie(np.array(T)+np.array(o)*.45,o,.74,.20,0,3),(x for s in(-1,1) for x in down(s*66,2,.7,.055))),fringe=lambda:iter(()),hair=lambda:chain(tail(np.array(T)+np.array(o)*.5,o,6.9,12,.60,.72,1.35,1.30,crest=.62,rise=.10,tip=(.45,.95,1.06,1.1,1.1,1.08,1.05,1.,.90,.66,.05),back=6.3,uneven=.9),tail(np.array(T)+np.array(o)*.5,o,5.4,5,.72,.30,1.5,1.55,crest=.75,rise=.12,tip=LEAF,back=6.35,uneven=1.6,seed=9,drift=.3)))
@style('lowpony','Low Ribbon-Wrapped Tail','#b77d4c','#6b421f','#eec494')
def _():
    # A side parting, the front laid over the brow, everything taken low into the nape. A flat band of hair lies round it like a ribbon, its end tucked in from below.
    T=np.array([.0,-2.2,4.7]);o=(0,.25,1)
    band=lambda:chain(tie(T+[0,.15,.45],o,.66,.21,0,4),[strand(path(np.array([T+[-.55,.35,.75],T+[-.1,-.55,1.05],T+[.55,-.15,.95],T+[.62,.55,.6]]),30),np.array([.4,1.,1.,.8,.3])*.24,1,.6,6,out=(0,-.2,1))])
    return dict(head=lambda:chain(cap(brow=BROW),hairline(1.6),seam(1.6),slick(1.6,62,120,4,-4.6,.8),(hug([[1.5,-9.2,-2.9+.7*i],[-.5,-9.0,-3.7+.75*i],[-2.9,-7.7,-4.1+.85*i],[-4.2,-5.7+.15*i,-2.5+.85*i],[-4.4,-4.1+.12*i,.1+.6*i],[-3.3,-2.9,3.1]],.80*(1+.16*sin(2.3*i+1)),int(i==3),.40-.05*i,30,SOFT) for i in range(6)),(hug([[1.7,-9.2,-2.9+.8*i],[2.9,-8.7,-3.4+.8*i],[4.1,-6.8,-2.6+.8*i],[4.4,-4.6,-.8+.7*i],[3.4,-2.9+.05*i,3.0]],.66*(1+.16*sin(3*i)),int(i==2),.16+.05*(i%2),22,SOFT) for i in range(4)),fall(1.6,T,8,.84),gather(T,w=.74,n=9,lo=84,lift=.10),band()),fringe=lambda:(wisp([[4.1,-5.6,-3.0],[4.45,-4.2,-3.2],[4.35,-2.6+.6*i,-3.4],[4.2-.2*i,-1.2+1.3*i,-3.6]],(.30,.16)[i],i) for i in(0,1)),hair=lambda:chain(tail(T+[0,.2,.5],o,8.7,10,.55,.70,.9,1.25,wave=.50,length=4.8,back=5.7,rise=.0,uneven=.9),tail(T+[0,.2,.5],o,6.6,4,.68,.28,1.,1.5,wave=.55,length=4.8,back=5.8,rise=.0,uneven=1.7,seed=5,phase=1.1,tip=LEAF)))
@style('spacebuns','Twin Buns with a Fringe','#e4a7b4','#a4606f','#ffe6ea')
def _():
    # The two knots mirror each other in place and size, but each is wound its own way: one coil shows three turns, the other is crossed by a strand.
    def half(s):
        T=np.array([s*3.0,-8.7,.9]);o=np.array([s*.62,-.78,.12]);r=np.random.default_rng(7+s)
        for k in(1,0):
            for i,a in enumerate(np.linspace(44,176,10+k)):
                g=0 if k else r.uniform(-1,1);A=at(s*(a+2*g),line(a)+.20);h=np.linspace(0,1,6)[:,None];q=path(A*(1-h)+T*h,48);yield strand(onhead(q,(-.24*(1-ease(run(q)/.6))+.03+(.08+.13*(1-k)+.05*(i%2))*np.minimum(1,np.linspace(0,4,48)))[:,None]),np.array([.8,.95,1,1,.9,.6])*.76*(1+.15*g),1 if k else int(i%4==1),.27,7)
        for i,z in enumerate(np.linspace(-2.4,3.6,5)):yield hug([[s*.08,-9.3,z],[s*1.4,-9.4,z*.8+.2],T],.72*(1+.14*sin(3*i+s)),int(i==3),.14,12)
        for i,y in enumerate((-8.3,-7.2,-6.0,-4.8,-3.6,-2.4)):yield hug([[s*.06,y-.5,4.4],[s*1.3,y-1.0,4.4],[s*3.1,-7.3+.42*(y+8.3)*.5,3.3],T+[0,.1,.5]],.78*(1+.14*sin(3*i+s)),int(i%3==1),.18+.05*(i%2),20,LAID,sink=.2)
        yield from tie(T+o*.18,o,1.36,.17,1,2);yield from bun(T+o*.35,o,1.78,2.6 if s>0 else 2.2,phase=.4 if s>0 else 2.2)
        q=path(np.array([T+o*.7+[-1.3,-.2,-.9],T+o*1.6+[-.5,-.3,-.9],T+o*1.9+[.5,-.1,.2],T+o*1.1+[1.2,.1,1.1]]) if s<0 else np.array([T+o*.7+[.6,.2,1.4],T+o*1.0+[1.0,.3,1.9],T+o*.9+[1.0,.7,2.4]]),36);yield strand(q,np.array(LEAF)*(.40 if s<0 else .20),0,.55,6,out=q-(T+o*.4))
    fr=lambda:layered([(-3.5,-4.35,.12,.9),(-2.8,-4.6,.10,1.),(-2.05,-4.75,.05,.85),(-1.3,-4.62,.10,1.05),(-.5,-4.85,.0,.9),(.3,-4.66,-.05,1.),(1.05,-4.86,.0,.85),(1.8,-4.62,-.10,1.05),(2.55,-4.72,-.06,.85),(3.2,-4.5,-.12,1.),(3.75,-4.2,-.12,.7)],w=.64,lift=.18,root=-1.6)
    return dict(head=lambda:chain(cap(),fr(),seam(0,-1.5),half(1),half(-1)),fringe=lambda:(hang((s*2.,-9.,-2.),s*(60+8*i),y,(.48,.34,.18)[i],int(i==1),1+.3*i,front=True,vol=.1,tip=LEAF) for s in(-1,1) for i,y in enumerate((-1.0,-1.9,-.3+.2*s))),hair=lambda:iter(()))
@style('regency','Regency Curls','#a87447','#5e3a1b','#e7bd8c')
def _():
    # Order above, play below: a narrow plait holds the knot, and under it hang ringlets in three rows, longest in the middle, no two with the same bore.
    T=np.array([0,-7.9,4.1])
    casc=lambda:(spring(np.array([T+[x*.4,y0,0],T+[x*.8,y0-.5,1.0],T+[x,y0+.6,1.7],T+[x*1.05,y0+2.4+l,1.5],T+[x*1.0,y0+3.6+l,1.2]]),.40*k,.50*k,2.9/k,t,p,6,.1) for x,y0,l,k,t,p in((-1.95,.5,.0,.95,0,.3),(-1.2,.3,.9,1.08,0,2.1),(-.4,.2,1.6,1.15,0,4.0),(.42,.2,1.3,1.0,1,5.4),(1.15,.3,.9,1.12,0,1.2),(1.95,.5,.1,.92,0,3.1),(-1.55,-.4,-.9,.86,1,.8),(-.7,-.6,-.5,1.05,0,2.7),(.15,-.7,-.3,.9,0,4.6),(.9,-.6,-.6,1.05,0,.1),(1.6,-.4,-1.,.86,1,2.)))
    knot=lambda:chain([ball(T+[0,0,.3],(1.9,1.5,1.1))],(strand(path(np.array([T+[-1.7*s,.3,.6],T+[-1.0*s,-1.0,1.2],T+[.3*s,-1.25,1.35],T+[1.5*s,-.5,1.0],T+[1.7*s,.5,.4]]),40),np.array(LAID)*w,t,.6,7,out=(0,-.6,1)) for s,w,t in((1,.52,0),(-1,.44,1))))
    def temple_(s):
        for i,(a,y,k,t,p) in enumerate(((49,-4.2,.80,0,.4),(56,-3.1,1.,0,2.0),(64,-2.0,1.10,1,3.7),(73,-1.5,.90,0,5.1),(80,-2.6,.75,0,1.0))):yield hang((s*.6,-9.2,-2.8),s*a,y+.2*s*(-1)**i,.42*k,t,1+.3*(i%2),vol=.32,curl=.34*k,turn=3.1/k,phase=p+s,sides=6,free=-5.2,seat=-1.9,front=True,drift=0)
    band_=lambda:plait(onhead(np.stack([4.5*sin(b_:=np.radians(np.linspace(-150,150,17))),-8.0+.2*cos(b_),.25-4.3*cos(b_)],1),.30),.50,(0,1,0),11,None,104)
    return dict(head=lambda:chain(cap(),seam(0),gather(T,w=.76,n=12,lift=.10,seed=5),knot(),band_(),casc()),fringe=lambda:chain(temple_(1),temple_(-1)),hair=lambda:iter(()))
@style('pineapple','High Curly Puff','#4b2d20','#1e0f09','#916450','coil',parts=dict(riders=1.,small=.14))
def _():
    # The hair is brushed up tight, then let go: a round puff of coils in groups, fuller towards the front, with small ones escaping at the band.
    T=(0,-9.0,1.4)
    puff=lambda:cloud((4.25,2.95,3.95),80,4,.62,.31,1.55,face=99,low=99,center=(0,-11.6,1.2),power=2.1,reach=1.05,groups=18,sizes=(.65,1.4),sides=5)
    return dict(head=lambda:chain(cap(),gather(T,w=.72,n=15,lift=.05,seed=1),tie(np.array(T)+[0,-.25,0],(0,-1,.08),2.05,.20,1,2),puff()),fringe=lambda:chain((coil([at(s*56,-6.0),at(s*60,-5.3),at(s*66,-4.7)],.20,.17,1.6,0,18,5) for s in(-1,1)),(coil([at(s*68,-5.0),at(s*71,-4.4),at(s*74,-4.0)],.15,.12,1.3,1,18,5) for s in(-1,1))),hair=lambda:iter(()))
@style('pompadour','Powdered Rococo Pompadour','#e9e3da','#a89e96','#ffffff',parts=dict(riders=.8,curls=9))
def _():
    # High, but built: broad powdered pieces run up over a cushion and are folded in on top, three rolls lie at each side, and a few long curls fall from the back.
    def tower():
        r=np.random.default_rng(8)
        for k in(1,0,2):
            for i,a in enumerate(np.linspace(-180,166,(24,20,8)[k])):
                g=r.uniform(-1,1,3);a=a+(3*g[0] if k!=1 else 0);b=np.radians(a);c=cos(b);y0=line(a)+.20;q=np.stack([[4.15*sin(b),y0,.25-4.05*c],[4.9*sin(b),y0-1.6,.3-4.8*c],[(5.0+.08*g[1])*sin(b),-10.0,.6-4.9*c],[4.5*sin(b),-12.6,1.2-4.2*c],[3.0*sin(b),-14.2-.08*g[1],1.6-2.8*c],[1.0*sin(b),-14.5,1.8-.9*c]]);u=path(q,60);m=1-.045*(k==1)+.026*(k==2)+.012*(i%2)*(k==0);u=(u-[0,-9,1])*m+[0,-9,1];u[0]=q[0];yield strand(u,np.array([.75,.95,1.05,1.05,1.,.8,.35])*((.96*(1+.18*g[2])),1.25,.28)[k],int(k==1 or (k==0 and i%6==3)),.28,7 if k<2 else 6,out=unit(u-np.stack([0*u[:,0],np.clip(u[:,1],-11,-5),0*u[:,0]+.9],1)))
        yield from bun((0,-14.35,1.7),(0,-1,.15),1.05,1.9,w=.42,high=.45)
    side=lambda:(x for s in(-1,1) for j,(r,l) in enumerate(((.74,0.),(.70,.12),(.62,.22))) for x in chain(scroll(np.array([[s*(4.62+.1*j),-6.3+1.52*j,-.05+l],[s*(5.2+.1*j),-6.3+1.52*j,2.55+l]]),r,int(j==1),1.5,13,out=(-s*.4,.9,0)),(ring([s*(4.62+.1*j+.58*f),-6.3+1.52*j,-.05+l+2.6*f],r*1.05,.30,int(j==1)) for f in(.18,.5,.82))))
    fall=lambda:(hang((x*.5,-6,4.4),180-16*x,y,.64*k,t,i%2,curl=.48*k,turn=(y+6)/(2.4*k),phase=2.2*i,front=False,sides=7,drift=.3) for i,(x,y,k,t) in enumerate(((-2.4,3.4,.9,0),(-1.2,4.4,1.08,0),(0.05,5.2,1.0,1),(1.25,4.0,1.12,0),(2.4,3.6,.86,0))))
    return dict(head=lambda:chain(cap(),[ball((0,-10.2,1.0),(4.35,3.95,4.15),1,28,14)],gather((0,-6.2,4.6),w=.78,n=5,lo=120,lift=.12),(hug([at(s*a,line(a)+.2),at(s*(a+18),-6.5),[s*2.4,-8.4,4.2],[s*1.6,-9.6,4.2]],.84,int(i==2),.3+.05*(i%2),18,(.8,.95,1.,1.,1.,.9,.7),sink=.24) for s in(-1,1) for i,a in enumerate((104,122,140,158))),tower(),side()),fringe=lambda:iter(()),hair=fall)

# ---- five braided ones
@style('sidebraid','Heavy Braid over the Shoulder','#c49356','#76501f','#f5d9a5')
def _():
    # It begins flat at the parting, takes in hair on its way round the head, grows heavy and comes to rest before her left shoulder.
    def dutch():
        t=np.linspace(.16,1,11);q=onhead(np.stack([-2.2+5.4*t**1.3,-8.3+5.5*t**1.2-.9*sin(pi*t),-3.6+8.2*np.sin(t*2.1)*.98],1),(.20-.55*(1-ease((t-.16)/.16)))[:,None]);yield from plait(q,.92,(0,1,0),8,normal(q),76,7,(.25,.9))
    line_=lambda t:np.array([-2.2+5.4*t**1.3,-8.3+5.5*t**1.2-.9*sin(pi*t),-3.6+8.2*sin(t*2.1)*.98])
    # From the right and from the nape hair runs up into the plait, from the left it lies over the ear and reaches it at its thick end.
    right=lambda:(hug([[-2.1,-9.2,-3.0],[-3.3,-8.3,-3.4],[-4.2,-6.4,-2.6],[-4.5,-4.5,-.6],[-4.3,-3.6,1.6],[-2.6,-4.1,4.2],line_(.62)],.62,0,.07,26,LAID) if i<0 else hug([at(-a,line(a)+.2),(at(-(a+b),(line(a)+line_(t)[1])/2-.2)),line_(t)],.84*(1+.14*sin(3*i)),int(i%3==1),.13+.05*(i%2),20,LAID,sink=.22) for i,a,b,t in((-1,0,0,0),(0,58,18,.22),(1,70,24,.32),(2,82,28,.42),(3,95,30,.52),(4,109,30,.62),(5,124,28,.71),(6,140,26,.80),(7,157,20,.88)))
    left=lambda:chain((hug([[-1.9,-9.2,-2.8+4.4*f],[1.0,-9.15,-2.9+4.8*f],[3.8-.5*f,-7.4,-2.0+4.8*f],[4.4-1.0*f,-4.8,.3+3.8*f],[3.3,-2.9,3.8]],.84*(1+.15*sin(5*f)),int(i%3==2),.13+.05*(i%2),26,LAID) for i,f in enumerate(np.linspace(0,1,7))),(hug([at(a,line(a)+.2),at(a+14,line(a)-.5),[3.4,-2.8,3.7]],.66,int(i==1),.14,14,LAID,sink=.22) for i,a in enumerate((96,112,127))))
    drop_=lambda:plait(np.array([[3.0,-2.6,4.0],[4.4,-1.6,3.1],[5.2,-.3,1.0],[5.0,1.0,-1.6],[4.4,2.6,-3.6],[4.0,5.0,-4.2],[3.8,7.6,-4.2]]),1.24,(0,1,0),6,np.array([[.3,0,1],[.8,-.3,.6],[1,-.4,0],[.8,-.3,-.7],[.4,0,-1],[.2,0,-1],[.2,0,-1]]),78,8,(.9,.52))
    end=lambda:chain(tie((3.8,7.5,-4.2),(0,1,0),.56,.13,1,3),(wisp([[3.8+x*.3,7.5,-4.2+.1*z],[3.8+x*.95,8.3,-4.3+.2*z],[3.8+x*.7,y,-4.2+.2*z]],w,t,out=(0,0,-1)) for x,y,w,t,z in((-.75,9.2,.30,1,0),(-.3,9.9,.38,0,-1),(.15,9.5,.34,0,1),(.55,10.0,.36,1,-1),(.9,9.1,.26,0,0))))
    loose=lambda:(wisp([[s*4.0,-6.0,-3.0],[s*4.45,-4.6,-3.2],[s*4.4,-3.0,-3.4],[s*4.15,-1.6+.5*s,-3.6]],.22,0) for s in(-1,1))
    return dict(head=lambda:chain(cap(brow=BROW),hairline(-2),seam(-2.),sweep(-2.0,4.15,-4.8,5,.78,lift=.24,drop=.4),left(),right(),dutch()),fringe=lambda:chain(drop_(),end(),loose()),hair=lambda:iter(()))
@style('twinbraids','Twin Plaits','#5f3a26','#2d180d','#ad7c5b')
def _():
    # The same plan on both sides, but plaited by hand: the left one has a turn more and ends a little lower.
    def pair():
        for s,c,d in((-1,7,0.),(1,8,.35)):
            yield from plait(np.array([[s*3.6,-2.9,2.6],[s*4.7,-1.7,1.9],[s*5.1,-.4,.2],[s*4.7,1.2,-2.4],[s*4.2,3.2,-3.9],[s*4.0,6.6+d,-4.1]]),.98,(0,1,0),c,np.array([[s,0,.6],[s,-.2,.3],[s,-.4,-.1],[s*.7,-.3,-.8],[s*.4,0,-1],[s*.3,0,-1]]),72,7,(.8,.48))
            yield from tie((s*4.0,6.6+d,-4.1),(0,1,0),.46,.11,1,3)
            for i,(x,y,w) in enumerate(((-.6,8.0,.26),(-.2,8.6,.32),(.2,8.3,.28),(.6,7.9,.24))):yield wisp([[s*4.0+x*.3,6.6+d,-4.1],[s*4.0+x*.9,7.3+d,-4.2+.1*(i%2)],[s*4.0+x*.65,y+d,-4.1]],w,i%2,out=(0,0,-1))
            yield wisp([[s*4.0,-6.0,-3.1],[s*4.45,-4.7,-3.3],[s*4.4,-3.3,-3.4],[s*4.2,-2.1-.4*s,-3.5]],.18,0)
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),seam(0),temple(0,3,-3.2,.66),slick(0,72,104,4,-3.4,.8),(hug([[s*.08,-9.2+1.12*i,2.2+.55*min(i,4)],[s*1.6,-8.1+.82*i,3.4+.2*min(i,4)],[s*3.2,-5.6+.38*i,3.7],[s*3.7,-3.1,2.9]],.98*(1+.14*sin(3*i+s)),int(i%3==1),.16+.05*(i%2),20,LAID) for s in(-1,1) for i in range(7)),(hug([at(s*a,line(a)+.1),at(s*(a-12),-2.0),at(s*(a-28),-2.6)],.62,int(i==1),.14,14,(.8,.95,1.,1.,.8),sink=.2) for s in(-1,1) for i,a in enumerate((170,154,138))),tie((-3.75,-2.8,2.5),(-.8,.8,-.2),.62,.13,1,2),tie((3.75,-2.8,2.5),(.8,.8,-.2),.62,.13,1,2)),fringe=pair,hair=lambda:iter(()))
@style('halo','Halo Braid','#e2c08c','#9d7440','#fff2d2',parts=dict(riders=1.2))
def _():
    # The plait runs once round the head. Where its end meets its beginning, behind her left ear, the last strand is slipped under the first.
    b=np.radians(np.linspace(118,478,33));c=lambda:np.stack([4.4*sin(b),-8.0+1.5*(1-cos(b))/2,.25-4.3*cos(b)],1);q=lambda:onhead(c(),np.r_[.02,.10,np.full(29,.20),.30,.34][:,None])
    join=lambda:[strand(onhead(path(np.array([at(103,-7.1),at(112,-7.3),at(122,-7.0),at(131,-6.3),at(137,-5.6)]),34),(.62-.5*ease(np.linspace(0,1,34)))[:,None]),np.array(LEAF)*.46,0,.5,7)]
    under=lambda:(hug([at(s*a,line(a)+.2),at(s*(a+3),(line(a)-7.)/2),at(s*(a+6),-7.0)],.70*(1+.16*sin(3*i+s)),int(i%4==1),.12+.06*(i%2),16,(.8,.95,1.,1.03,1.,.9,.7),sink=.24) for s in(-1,1) for i,a in enumerate(np.linspace(56,172,9)))
    return dict(head=lambda:chain(cap(),gather((0,-8.6,1.0),w=.76,n=13,lift=.10,hi=180,seed=4),under(),plait(q(),.88,(0,1,0),19,normal(q()),176,7,(.7,.8)),join()),fringe=lambda:(wisp([[s*3.9,-6.0,-3.2],[s*(4.4+.08*i),-4.8,-3.3],[s*4.45,-3.2+.4*i,-3.1],[s*(4.3-.2*i),-2.0+1.0*i+.2*s,-3.3]],(.24,.13)[i],i) for s in(-1,1) for i in(0,1)),hair=lambda:iter(()))
@style('cornrows','Cornrows to a Low Knot','#3a251c','#140a07','#8a644e','plait',parts=dict(cols=2))
def _():
    # Every row is a raised plait on a clean line. They start fine at the hairline, get thicker, bend together at the back and are wound to one knot.
    T=np.array([0,-2.5,4.6]);R=lambda q,r,t:rope(onhead(q:=path(np.array(q,float),40),(-.10*(1-ease(run(q)/.8))+.16)[:,None]),r,t,1.35,2,.44,9,6.2,.8,start=.35,chevron=True)
    def rows_():
        for i,x in enumerate(np.linspace(-3.5,3.5,9)):
            k=abs(x)/3.5;y=line(np.degrees(np.arctan2(abs(x),3.6)))-.15;yield R([[x,y,-4.0],[x*1.06,-8.6+1.0*k,-2.4],[x*1.12,-9.3+1.8*k,.4],[x*1.05,-7.8+1.2*k,3.4],[x*.70,-5.0+.5*k,4.5],[x*.22,-2.9,4.6]],.38+.04*(i%2),0)
        for s in(-1,1):
            for i,a in enumerate((45,57,70,84,99)):yield R([at(s*a,line(a)+.15),at(s*(a+26),-6.9+.85*i),at(s*(a+56),-5.7+.72*i),T+[s*.5,0,0]],0.36+.03*(i%2),0)
    knot=lambda:chain([ball(T+[0,.05,.35],(1.45,1.35,.75),1)],(rope(T+np.array([0,.05,.55])+np.stack([(r_:=1.25*(1-.86*u))*cos(b:=TAU*2.5*u+j*pi),r_*sin(b)*.95,.15+.55*u],1),.36,j,1.0,2,.30,7,5.,.7,chevron=True) for j in(0,1) for u in(np.linspace(0,1,60),)))
    return dict(head=lambda:chain(cap(off=-.08,bump=.02),rows_(),knot()),fringe=lambda:iter(()),hair=lambda:iter(()))
@style('loops','Looped Court Braids','#93451f','#4a1c08','#dd8d5a')
def _():
    # Two plaits hang in loops beside the ears. Each leaves its small coil in front, swings down and comes back up behind it, and a turn of hair hides the place.
    lp=lambda s:plait(np.stack([s*(4.75+.45*sin((b:=np.linspace(0,TAU,17))/2)),-3.6+2.25*(1-cos(b)),1.1+1.25*sin(b)],1),.64,(0,1,0),11,(s,0,.05),104,7,(.8,.8))
    kn=lambda s:chain(tie((s*4.35,-3.7,1.1),(s,0,.1),.86,.15,1,2),bun((s*4.35,-3.9,1.1),(s,-.05,.1),.98,2.1,w=.36,phase=1.+s))
    return dict(head=lambda:chain(cap(brow=BROW),hairline(0),seam(0),temple(0,3,-3.2,.66),slick(0,72,100,4,-3.8,.8),(hug([[s*.08,-9.2+1.10*i,2.0+.6*min(i,4)],[s*1.9,-8.2+.82*i,3.2+.2*min(i,4)],[s*3.7,-6.0+.36*i,2.8],[s*4.3,-4.1,1.5]],.98*(1+.14*sin(3*i+s)),int(i%3==1),.16+.05*(i%2),20,LAID) for s in(-1,1) for i in range(7)),(hug([at(s*a,line(a)+.1),at(s*(a-22),-2.2),at(s*(a-50),-3.2)],.62,int(i==1),.14,14,(.8,.95,1.,1.,.8),sink=.2) for s in(-1,1) for i,a in enumerate((172,158,144))),kn(1),kn(-1)),fringe=lambda:chain(lp(1),lp(-1)),hair=lambda:iter(()))

# ---- the second hair of the four oldest gowns, 1-3-2, made anew in 3.4.3
@style('smoothwaves','Golden Smooth Waves','#e7c88f','#a57a42','#fff2d4',parts=dict(riders=1.3,stray=.10,open=.40,early=1.6,waves_from=-3.2,waves_grow=8.))
def _():
    # Smooth over the crown under a soft full fringe, then long shallow waves. They fall behind the shoulders in three depths and end in uneven points, and beside the face a slim lock falls in front of them.
    f=lambda a:10.9-2.1*((180-a)/90)**2;w=lambda g,l:dict(wave=g,length=l);P=lambda d:lambda i:.5+d+.55*sin(1.9*i)
    fr=lambda:layered([(-3.6,-3.95,.22,.85),(-2.9,-4.42,.18,1.),(-2.1,-4.66,.10,.85),(-1.3,-4.50,.12,1.05),(-.5,-4.80,.02,.88),(.3,-4.56,-.05,1.),(1.05,-4.80,-.02,.85),(1.8,-4.50,-.12,1.05),(2.55,-4.62,-.10,.85),(3.2,-4.28,-.18,1.),(3.75,-3.75,-.2,.75)],w=.68,lift=.20,root=-1.6)
    return dict(head=lambda:chain(cap(),fr(),slick(0,60,94,4,-2.6,.86)),fringe=lambda:chain(curtain(0,((62,4.4),(-63,5.0),(70,6.2),(-71,5.6)),.60,1,0,vol=.35,front=True,phase=P(.0),n=34,jitter=.3,**w(.44,7.4)),curtain(0,((66,2.4),(-67,3.2)),.30,2,0,vol=.5,front=True,phase=P(.3),n=30,jitter=.5,**w(.42,7.4))),
        hair=lambda:chain(veil(0,86,180,f,vol=.35,short=1.1,phase=1.2,n=30,**w(.36,7.4)),curtain(0,both(88,180,8,f),1.04,1,0,vol=.45,n=42,phase=P(.0),**w(.54,7.4)),curtain(0,both(93,173,6,lambda a:f(a)-1.7),.62,2,0,vol=.65,n=40,phase=P(.35),seed=3,jitter=.9,**w(.58,7.4)),curtain(0,both(101,163,4,lambda a:f(a)-4.6),.36,3,0,vol=.8,n=34,phase=P(.6),seed=5,jitter=1.2,**w(.52,7.4))))
def headband():
    """A curved band of gold from ear to ear, edged with pearls, with sapphires and pearls in turn. It lies on the hair and leaves the ears free."""
    from .finery import jewel,merged
    n=61;t=np.radians(np.linspace(-97,97,n));mid=lambda k:np.stack([4.6*sin(t),-4.55-4.75*cos(t),-1.35+1.15*cos(t)**2+k*(.52+.10*cos(t))],-1);rise=.50;o=normal(onhead(mid(0),rise))
    k=np.linspace(-1,1,7);p=np.stack([onhead(mid(x),rise+.10*(1-x*x)) for x in k]);m=grid(p);v=m.vertices
    if (v[:,5:]*normal(v[:,:3])).sum()<0:v[:,5:]*=-1;m.faces=m.faces[:,::-1]
    q=p-normal(p)*.16;b=grid(q);z=b.vertices
    if (z[:,5:]*normal(z[:,:3])).sum()>0:z[:,5:]*=-1;b.faces=b.faces[:,::-1]
    out=[('band',m),('band',b)]
    from .atelier import tube
    for x in(-1,1):
        e=onhead(mid(x),rise-.02);out.append(('gold',tube(e,.075,6)))
        L=np.r_[0,np.linalg.norm(np.diff(e,axis=0),axis=1).cumsum()];c=int(L[-1]/.31)
        for s in np.linspace(.12,L[-1]-.12,c):P=np.array([np.interp(s,L,e[:,i]) for i in range(3)]);out.append(('pearl',orb(P+normal(P[None])[0]*.10,[.10]*3,6,4)))
    e=onhead(mid(0),rise+.12);L=np.r_[0,np.linalg.norm(np.diff(e,axis=0),axis=1).cumsum()]
    for i,s in enumerate(np.linspace(.5,L[-1]-.5,17)):
        P=np.array([np.interp(s,L,e[:,j]) for j in range(3)]);O=normal(P[None])[0]
        if i%2:out.append(('pearl',orb(P+O*.05,[.15]*3,8,5)))
        else:out+=jewel(P,O,.25 if i!=8 else .34,'gold','gem')
    yield from merged(out)

MOVES=dict(fringe='sidecurl',hair='loose')
def _piece(key,bone):
    def f():
        NOW.update({**PARTS,**STYLES[key].get('parts',{})})
        try:yield from STYLES[key]['make']()[bone]()
        finally:NOW.clear()
    return f
parts={f'{k}_{b}':_piece(k,b) for k in STYLES for b in('head','fringe','hair')};parts['headband']=headband
def _banded():
    """The hair of the head with its band in one panel. The band uses the metal, the pearls and the stones of the outfit it came with."""
    yield from parts['smoothwaves_head']()
    for c,p in headband():yield dict(band='silver',gold='silver',pearl='pearls',gem='gems')[c],p
parts['smoothwaves_banded']=_banded
def recipes():
    """One entry for the recipe of every style. Empty parts are left out. Spans follow the real length, but short hair gets the span of longer hair:
    its ends then move less, and the bend is spread over the whole lock instead of folding it at the jaw."""
    out={}
    for k,s in STYLES.items():
        P=[]
        for b in('head','fringe','hair'):
            low=[p.vertices[:,1].max() for _,p in parts[f'{k}_{b}']()]
            if not low:continue
            e=dict(id=dict(head='crown',fringe='framing',hair='lengths')[b],kind='tresses',part=f'{k}_{b}',bone=b)
            if b!='head':e.update(motion=MOVES[b],span=[-3.8,round(float(max(max(low),3.2)),1)])
            P.append(e)
        out[k]=dict(type='1-3',name=s['name'],pieces=P,material=dict(kind='tr_hair',color=s['color'],deep=s['deep'],lit=s['lit'],**({} if s['tex']=='straight' else dict(style=s['tex'])),**s['more']))
    return out
