"""Textiles for the couture and winter collection: wool, fur, damask, openwork lace, colored embroidery and woven bands.

Cloth tiles follow atelier: y is the light level of a fold and x runs along the length. Kinds that end in _vine are cutouts."""
import numpy as np
from numpy import sin,cos,pi
from .core import TAU
from .materials import rgb
from .empress import bell,ease
from .couturiere import Thread
from .atelier import ramp,grainy,cutout

def levels(y,color,deep,lit,shadow):
    m=rgb(color);d=rgb(deep);l=rgb(lit);s=rgb(shadow) if shadow else d*.72;k=[0,.20,.52,.82,1.];q=np.array([s,d,m,m+(l-m)*.55,l]);return np.stack([np.interp(y,k,q[:,i]) for i in range(3)],-1)
def arabesque(res,seed,style='baroque'):
    """A closed repeat of leafy scrolls round large blossoms. Used woven and as an overlay."""
    t=Thread(res,13.,13.,seed)
    for i,j in ((0,0),(1,0),(0,1),(1,1)):
        u=3.25+6.5*i;v=3.25+6.5*j;f=1 if (i+j)%2 else -1;t.flower(u,v,1.15,.3*f+i,6 if style=='baroque' else 5);t.flower(u,v,.55,.9*f,5)
        for k in range(4):
            a=pi/4+k*pi/2+.18*f;t.scroll(u+.95*cos(a),v+.95*sin(a),a,3.3,f*(1.05 if k%2 else -1.05),.125,6);t.scroll(u+.8*cos(a+.55),v+.8*sin(a+.55),a+.65,2.0,-f*1.1,.085,4)
        for k in range(4):b=k*pi/2;t.leaf(u+1.15*cos(b),v+1.15*sin(b),b,1.25);t.dot(u+2.55*cos(b),v+2.55*sin(b),.13,'silver')
    for i,j in ((0,0),(1,0),(0,1),(1,1)):
        u=3.25+6.5*i;v=3.25+6.5*j;f=1 if (i+j)%2 else -1
        for k in range(4):
            b=k*pi/2;p=u+2.5*cos(b);q=v+2.5*sin(b)
            for d in (-1,1):
                for ox in (-13,0,13):
                    for oy in (-13,0,13):
                        if -2<p+ox<15 and -2<q+oy<15:t.scroll(p+ox,q+oy,b+d*1.25,1.9,-d*1.15,.105,4);t.leaf(p+ox,q+oy,b+d*.5,.85)
    for i,j in ((0,0),(1,0),(0,1),(1,1)):
        u=6.5*i;v=6.5*j
        for du in (0,13):
            for dv in (0,13):
                if abs(u+du-6.5)<=7 and abs(v+dv-6.5)<=7:
                    t.flower(u+du,v+dv,.72,.5,5)
                    for k in range(4):b=k*pi/2+pi/4;t.leaf(u+du+.6*cos(b),v+dv+.6*sin(b),b,1.0)
    return t
def briar(res,w,h,seed,plan,leafy=1.):
    """Roses, buds and leaves in three separate threads: petals, foliage and stems. plan: (x, y, size)."""
    y,x=np.mgrid[:res,:res]/res;x=x*w;y=y*h;rng=np.random.default_rng(seed);petal=np.full((res,res),-1.);rose=np.zeros((res,res));leaf=np.zeros((res,res));stem=Thread(res,w,h,seed);tone=np.zeros((res,res))
    for i,(u,v,r) in enumerate(plan):
        for k in range(5 if r>.45 else 3):
            a=2.399*k+seed+i;lx=u+1.32*r*cos(a);ly=v+1.32*r*sin(a);l=(.85+.35*rng.random())*max(r,.42)*leafy
            for ox in (-w,0,w):
                dx=x-lx-ox;dy=y-ly;p=dx*cos(a)+dy*sin(a);q=-dx*sin(a)+dy*cos(a);s=np.clip((p/l+.75)/1.5,0,1);wide=l*.40*sin(pi*s)**.8*(1+.10*cos(s*34));on=(abs(q)<wide)&(p>-.75*l)&(p<.75*l);leaf[on]=1;tone[on]=(.62+.30*(q>0)+.25*bell(q/l,.035)-.12*bell(((s*6+abs(q)/l*2)%1)-.5,.12))[on]
        for ox in (-w,0,w):
            dx=x-u-ox;dy=y-v;d=np.hypot(dx,dy)/r;a=np.arctan2(dy,dx);edge=.92+.10*cos(5*a+i)+.04*cos(11*a);on=d<edge
            # Petals wind inward, each a light rim over a dark throat.
            spiral=(d*3.2-a/TAU*1.0+.35*sin(3*a+i)*d)%1;level=.30+.55*spiral**1.6+.22*d-.18*bell(d,.22);rose[on]=1;petal[on]=np.clip(level,0,1)[on]
    for i in range(len(plan)-1):
        (a,b,r),(c,d,_)=plan[i],plan[i+1]
        if abs(a-c)<w*.45:stem.stroke([[a,b],[(a+c)/2+.25*(d-b),(b+d)/2-.25*(c-a)+.3],[c,d]],[.05,.07,.05]);m=((a+c)/2,(b+d)/2+.2);stem.scroll(*m,1.2+i,1.1,(-1)**i*1.2,.045,3)
    return petal,rose,leaf,tone,stem.silver
def lily(t,x,y,z,up=1):
    """A heraldic lily of our own: three petals, a clasp and a foot. up=1: its tip points to y = 0."""
    s=-up*z;t.stroke([[x,y+.42*s*-1],[x,y+.05*s],[x,y+.62*s],[x,y+1.0*s]],[.07*z,.17*z,.15*z,.02*z])
    for d in(-1,1):t.stroke([[x+d*.05*z,y-.05*s],[x+d*.20*z,y+.42*s],[x+d*.52*z,y+.66*s],[x+d*.70*z,y+.40*s],[x+d*.54*z,y+.24*s]],[.05*z,.10*z,.13*z,.10*z,.05*z]);t.stroke([[x+d*.05*z,y-.12*s],[x+d*.26*z,y-.34*s],[x+d*.40*z,y-.26*s]],[.05*z,.07*z,.04*z])
    t.stroke([[x-.24*z,y-.08*s],[x+.24*z,y-.08*s]],[.055*z,.055*z]);t.dot(x,y+.35*s,.07*z,'light')
def relief(motif,on,out,color,deep,lit,light,grain):
    """Metal thread with a lit and a shaded side, so flat lace looks raised."""
    soft=motif
    for _ in range(3):soft=(soft*2+sum(np.roll(soft,q,(0,1)) for q in((1,0),(-1,0),(0,1),(0,-1))))/6
    side=np.roll(soft,(2,2),(0,1))-np.roll(soft,(-2,-2),(0,1));res=len(motif);y,x=np.mgrid[:res,:res]/res;twist=.5+.5*cos(TAU*(62*x+62*y));img=rgb(color)*(.86+.12*twist+.03*grain)[...,None]
    img=img+(rgb(lit)-img)*np.clip(-1.15*side+.30*light,0,.9)[...,None];img=img+(rgb(deep)-img)*np.clip(1.15*side+.50*(motif<.40),0,.85)[...,None];return out(img,np.where(on,255,0))
def textile(kind,color='#ffffff',res=504,deep='#404040',lit='#ffffff',shadow=None,accent='#ffffff',petal='#ffffff',style='',seed=0,count=12):
    y,x=np.mgrid[:res,:res]/res;X=x*TAU;Y=y*TAU;c=rgb(color);rng,grain=grainy(res,910+seed+sum(map(ord,kind)))
    def out(img,alpha=255):return np.dstack((img,np.broadcast_to(np.asarray(alpha,float),x.shape))).clip(0,255).astype('uint8')
    if kind=='nd_wool':
        # Milled wool: a soft diagonal under short loose fibre.
        twill=.022*cos(TAU*(58*x+58*y))*(.6+.4*cos(TAU*(5*x-3*y)));nap=.006*cos(TAU*(5*x+3*y))*cos(TAU*(4*y-2*x));fuzz=grain*.040+.03*np.clip(rng.normal(0,1,(res,res))-1.9,0,1)
        return out(levels(y,color,deep,lit,shadow)*(1+twill+nap+fuzz)[...,None])
    if kind=='nd_velvet':
        crush=.05*sin(3*X+2.1*sin(Y)+1)*sin(2*Y+1.3*sin(2*X))+.03*sin(7*X-3*Y);return out(levels(y,color,deep,lit,shadow)*(1+crush+.022*grain)[...,None])
    if kind in ('nd_stripe','nd_pinstripe'):
        # Woven stripes run along the cloth. count: how many cross its width.
        s=(x*count)%1;wide=.34 if kind=='nd_stripe' else .16;m=ease((wide/2+.02-abs(s-.5))/.04);thin=ease((.018-abs(((s+.5)%1)-.5))/.012)*(kind=='nd_stripe');img=levels(y,color,deep,lit,shadow);q=levels(y,accent,rgbhex(rgb(accent)*.62),rgbhex(np.minimum(255,rgb(accent)*1.22+10)),rgbhex(rgb(accent)*.42))
        return out((img+(q-img)*np.clip(m+.7*thin,0,1)[...,None])*(1+.016*grain+.012*cos(TAU*90*y))[...,None])
    if kind in ('nd_damask','nd_damask_vine'):
        t=arabesque(res,71+seed);
        if kind=='nd_damask_vine':return cutout(t,color,petal,lit,.18)
        ground=(1+.05*cos(TAU*126*(x+y))+.03*grain)[...,None];w=np.maximum.reduce([t.silver,.92*t.rose]);w=np.clip(np.maximum.reduce([w]+[np.roll(w,q,(0,1)) for q in ((3,0),(-3,0),(0,3),(0,-3),(2,2),(-2,-2),(2,-2),(-2,2))]),0,1);edge=np.clip(w-np.minimum.reduce([np.roll(w,q,(0,1)) for q in ((2,1),(-1,-2))]),0,1)
        img=c*ground;thread=(rgb(petal)*(.90+.10*cos(TAU*63*(x-y)))[...,None]);img=img+(thread-img)*w[...,None];img=img*(1-.34*edge)[...,None];return out(img+(rgb(lit)-img)*(.55*np.clip(t.light,0,1)*w)[...,None])
    if kind=='nd_lace_vine':
        # style chantilly: roses in open net with uneven scallops. point: Venetian points. edge: narrow tulle with a corded border.
        if style=='chantilly':
            u=x*12;t=Thread(res,12.,8.,41+seed);border=lambda q:6.95+.62*abs(sin(pi*q/3+.3))**.7+.20*abs(sin(pi*q/1.0))
            for k in range(4):
                q=1.5+3*k;t.flower(q,5.55+.25*(k%2),.95,.4*k,6);t.flower(q,5.55+.25*(k%2),.42,.9*k);t.flower(q+1.5,4.35-.3*(k%2),.62,.2*k)
                for d in (-1,1):t.scroll(q+d*.7,5.1,-1.2 if d>0 else pi+1.2,2.1,d*1.05,.085,5);t.scroll(q+d*.55,6.1,.5 if d>0 else pi-.5,1.3,-d*1.1,.075,3);t.leaf(q+d*.75,6.35,1.57-d*.5,.75)
                t.scroll(q+1.5,3.8,-1.57+.4*(-1)**k,2.3,.9*(-1)**k,.060,5);t.flower(q+.4,2.0+.3*(k%2),.34,k);t.dot(q-.6,1.3,.10,'silver')
            low=border(u);Y0=y*8;net=np.maximum(abs(cos(TAU*(19*x+13*y))),abs(cos(TAU*(19*x-13*y))));mesh=(net>.86)&(Y0<low);cord=bell(Y0-low+.12,.085)+bell(Y0-low+.42,.04)+bell(Y0-.12,.12)+.8*bell(Y0-.55,.05)
            for k in range(4):
                for q,v,rad,n in ((1.5+3*k,5.55+.25*(k%2),1.0,6),(3.*k+3,4.35-.3*(k%2),.62,5)):
                    for ox in (-12,0):
                        dx=u-q-ox;dy=Y0-v;d=np.hypot(dx,dy)/rad;a=np.arctan2(dy,dx);rim=.78+.22*abs(cos(n*a/2+k))
                        inside=d<rim;t.silver[inside]=0;t.rose[inside]=0
                        cord=cord+bell(d-rim+.05,.065)+(bell(d-.24,.07)+bell(d-.5*rim,.035)+.9*bell(sin(n*a/2+k),.13)*(d>.24))*inside
            motif=np.maximum.reduce([t.silver,.95*(t.rose>.5),np.clip(cord,0,1)]);on=((motif>.42)|mesh)&(Y0<low)
        elif style=='point':
            s=(5*x)%1-.5;low=.74+.20*np.sqrt(np.clip(1-(s*2)**2,0,1));r=np.hypot(s*1.1,(y-.60)*1.5);a=np.arctan2((y-.60)*1.5,s*1.1);pet=.5+.5*cos(6*a);ring=bell(r-.27,.022)+bell(r-.10,.022)+bell(y-low+.03,.018)+bell(y-.32,.012)+bell(y-.03,.03)+bell(y-.14,.012)
            bars=(np.maximum(abs(cos(TAU*(22*x+9*y))),abs(cos(TAU*(22*x-9*y))))>.88);hole=((r>.125)&(r<.25)&(pet>.40))|((r>.29)&~bars&(y>.33))|((y>.16)&(y<.31)&(((x*30)%1)<.55));motif=np.clip(ring,0,1);on=(y<low)&(~hole|(motif>.45))
        else:
            q=.86+.09*abs(cos(TAU*4.5*x))**.6;net=np.maximum(abs(cos(TAU*(27*x+14*y))),abs(cos(TAU*(27*x-14*y))));dots=np.zeros_like(x)
            for k in range(3):dots=dots+bell(np.hypot(((x*9+.5*(k%2))%1-.5)*1.1,(y-.22-.18*k)*9/1.6),.13)
            motif=np.clip(bell(y-q+.035,.026)+bell(y-q+.11,.010)+(dots>.5)+bell(y-.02,.03),0,1);on=(y<q)&((net>.88)|(motif>.42))
        shade_=np.clip(.45*np.roll(motif,(3,2),(0,1)),0,1);img=c*(.88+.05*cos(TAU*52*y)+.02*grain)[...,None];img=img+(rgb(deep)-img)*(shade_*(1-motif))[...,None];img=img+(rgb(lit)-img)*(motif*.85)[...,None];return out(img,np.where(on,255,0))
    if kind in ('nd_briar_vine','nd_briar'):
        # Stitched roses. _vine is a border whose dense edge is y = 0, the plain kind covers cloth evenly.
        if kind=='nd_briar_vine':plan=[(.9,.95,.72),(2.4,1.5,.50),(3.7,.90,.62),(5.2,1.35,.78),(6.8,.85,.50),(7.9,1.7,.60),(9.4,1.0,.74),(10.9,1.5,.52),(12.1,.95,.60)];w,h=13.,6.5;plan+=[(1.9,2.8,.34),(4.4,2.7,.38),(6.1,3.0,.30),(8.7,2.9,.38),(11.6,2.8,.32),(3.1,3.9,.24),(7.4,4.2,.24),(10.3,4.0,.26)]
        else:
            w=h=13.;plan=[]
            for i in range(4):
                for j in range(4):plan.append((1.6+3.25*i+(j%2)*.9,1.6+3.25*j+.35*(i%2),.78 if (i+j)%2 else .52))
        p,r,l,tone,stem=briar(res,w,h,5+seed,plan);img=rgb(accent)*(.75+.35*0)*np.ones((res,res,1));img=img*(1-.0*stem[...,None]);img=np.where((l>0)[...,None],rgb(accent)*(tone*(1+.10*cos(TAU*70*(x+y))))[...,None],img);img=np.where((r>0)[...,None],ramp(p,[deep,color,lit])*(1+.05*cos(TAU*80*x))[...,None],img)
        on=(r>0)|(l>0)|(stem>.4)
        if kind=='nd_briar_vine':return out(img,np.where(on,255,0))
        ground=rgb(petal)*(1+.03*grain+.03*cos(TAU*80*y))[...,None];return out(np.where(on[...,None],img,ground))
    if kind=='nd_fur':
        # Dense guard hair over a dark undercoat. y runs from the skin to the tips.
        # Plush: thousands of short hairs that lie almost the same way, over soft uneven tufts.
        def soft(sx,sy,k):
            n=np.random.default_rng(k).normal(0,1,(res,res));f=np.fft.fftfreq(res);n=np.fft.ifft2(np.fft.fft2(n)*np.exp(-2*(pi*sx*f[None])**2-2*(pi*sy*f[:,None])**2)).real;return n/n.std()
        l=np.clip(.50+.105*soft(1.1,9,seed+1)+.085*soft(2.4,15,seed+2)+.075*soft(9,11,seed+3)+.05*soft(30,30,seed+4),0,1);return out(ramp(l,[deep,color,lit]))
    if kind=='nd_tuft_vine':
        # Tufts for the outline of a fur edge: single hairs from a closed root.
        k=(x*46);i=np.floor(k);h=np.modf(sin(i*12.9898)*43758.5)[0]%1;clump=.5+.5*cos(TAU*x*7+1.5*sin(TAU*x*3));reach=.42+.34*clump+.24*h;s=abs(k-i-.5-.55*(y**1.5)*sin(i*3.1));on=(y<.22)|((s<.46*(1-(y/reach)**2.2))&(y<reach));l=np.clip(.46+.26*y/reach+.22*(h-.5),0,1);return out(ramp(l,[deep,color,lit]),np.where(on,255,0))
    if kind=='nd_band':
        # Woven trimming. x is one repeat along it. style lattice, key or braid.
        rib=.5+.5*cos(TAU*70*x);img=levels(np.clip(.55+.25*sin(pi*y)+.03*grain,0,1),color,deep,lit,shadow)*(.94+.08*rib)[...,None];edge=bell(y-.07,.03)+bell(y-.93,.03)
        if style=='lattice':d=np.minimum(abs(((x*5+y*2)%1)-.5),abs(((x*5-y*2)%1)-.5));work=bell(d,.075)*(y>.12)*(y<.88);knots=bell(np.hypot(((x*5+.25)%.5-.25)*1.7,((y*2+.25)%.5-.25)),.05)
        elif style=='key':
            u=(x*6)%1;b=lambda a,q:ease((.045-abs(a-q))/.02);v=(y-.16)/.68;work=np.maximum.reduce([b(v,.03),b(u,.08)*(v>0)*(v<.95),b(v,.95)*(u>.08)*(u<.70),b(u,.70)*(v>.30)*(v<.95),b(v,.30)*(u>.36)*(u<.70),b(u,.36)*(v>.30)*(v<.66)]);knots=0*x
        else:w1=.5+.20*sin(TAU*8*x);w2=.5-.20*sin(TAU*8*x);work=bell(y-w1,.055)+bell(y-w2,.055);knots=bell(y-.5,.03)*(cos(TAU*16*x)>.4)
        m=np.clip(work+edge+knots,0,1);img=img*(1-.35*np.roll(m,(3,2),(0,1)))[...,None];return out(img+(rgb(accent)*(.86+.22*sin(pi*y))[...,None]-img)*m[...,None])
    if kind=='nd_key_vine':
        # Applied geometric piping, three parallel cords that step at the corners. One repeat.
        t=Thread(res,12.,6.,3)
        for k,o in enumerate((0,.55,1.1)):t.stroke([[-.5,1+o],[3,1+o],[3.01,1+o],[4.2,2.6+o*.7],[4.21,2.6+o*.7],[7.8,2.6+o*.7],[7.81,2.6+o*.7],[9,1+o],[9.01,1+o],[12.5,1+o]],[.11]*10)
        return cutout(t,color,petal,lit,.2)
    if kind=='nd_guipure_vine':
        # Heavy metal lace. y runs from the sewn edge to the scallops. Three scallops to a repeat, a lily in each and a rosette between them.
        W,H=12.,4.5;t=Thread(res,W,H,17+seed);u=x*W;v=y*H;low=lambda q:3.10+1.18*np.clip(1-abs((q%4)/2-1)**2.1,0,1)**.62
        for k in range(-1,4):
            c0=4*k+2;lily(t,c0,2.98,1.42)
            for d in(-1,1):
                t.scroll(c0+d*.32,3.45,(-.35 if d>0 else pi+.35),1.75,-d*1.05,.135,3);t.scroll(c0+d*2.0,.80,(pi/2+d*.75),1.55,-d*1.0,.110,3);t.stroke([[c0+d*.18,2.55],[c0+d*.85,2.15],[c0+d*1.45,2.35]],[.09,.10,.07])
            t.flower(4*k,1.92,.60,.3,6);t.dot(4*k,1.92,.17,'light');t.dot(c0,.88,.20,'silver');t.dot(4*k,2.92,.15,'silver')
        edge=low(u);cord=bell(v-edge+.16,.115)+bell(v-edge+.52,.05)+bell(v-.16,.13)+.9*bell(v-.52,.055);pic=np.clip(1.3-np.hypot(((u*1.5)%1-.5)/1.5,v-edge-.03)/.13,0,1);motif=np.clip(np.maximum.reduce([t.silver,.95*(t.rose>.4),cord,pic*(v>edge-.1)]),0,1)
        bars=np.maximum(abs(cos(TAU*(9*x+7*y))),abs(cos(TAU*(9*x-7*y))));on=((motif>.40)|((bars>.955)&(v<edge)&(v>.2)))&(v<edge+.17);return relief(motif,on,out,color,deep,lit,t.light,grain)
    if kind=='nd_scroll_vine':
        # A wavy stem with a scroll in every bend, for seams, sleeves and rolls. Two waves to a repeat.
        W,H=12.,4.;t=Thread(res,W,H,23+seed);q=np.linspace(-1,13,57);t.stroke(np.c_[q,2+.82*sin(TAU*q/6)],[.115]*2)
        for k in range(-1,6):
            f=1 if k%2 else -1;c0=1.5+3*k;t.flower(c0,2+f*.10,.58,.3+.5*pi*(f<0),5);t.dot(c0,2+f*.10,.17,'light')
            for d in(-1,1):t.scroll(c0+d*1.05,2-f*.10,(pi/2 if f>0 else -pi/2)+d*f*-.25,1.75,-d*f*1.75,.10,2)
            for a,l in((-.55,.80),(0,1.0),(.55,.80)):t.leaf(c0+.25*sin(a),2-f*(.88+.06*cos(a)),-f*pi/2+a,l)
            t.dot(c0+1.5,2+f*1.15,.14,'silver');t.dot(c0+1.5,2-f*1.15,.14,'silver')
        motif=np.clip(np.maximum(t.silver,.95*(t.rose>.4)),0,1);return relief(motif,motif>.40,out,color,deep,lit,t.light,grain)
    if kind=='nd_crest_vine':
        # Lilies and palmettes that grow from a border into plain cloth. y = 0 is the border.
        W,H=12.,6.;t=Thread(res,W,H,29+seed)
        for k in range(-1,5):
            c0=1.5+3*k
            if k%2:
                t.stroke([[c0,-.1],[c0,1.2],[c0,3.1]],[.12,.10,.08]);lily(t,c0,4.15,1.75,-1)
                for d in(-1,1):t.scroll(c0,.55,(pi/2-d*.75),2.6,-d*1.35,.115,4);t.leaf(c0+d*.12,2.0,pi/2-d*.8,.95)
            else:
                t.stroke([[c0,-.1],[c0,1.4]],[.11,.08]);t.flower(c0,1.75,.62,.2,6);t.dot(c0,1.75,.18,'light')
                for a in(-.75,0,.75):t.leaf(c0+.45*sin(a),1.95+.45*cos(a),pi/2-a,.95)
                for d in(-1,1):t.scroll(c0+d*.1,.35,(pi/2-d*1.05),1.7,-d*1.2,.095,3)
                t.dot(c0,3.35,.12,'silver');t.dot(c0,3.8,.08,'silver')
        motif=np.clip(np.maximum(t.silver,.95*(t.rose>.4)),0,1);return relief(motif[::-1],motif[::-1]>.40,out,color,deep,lit,t.light[::-1],grain[::-1])[::-1]
    if kind=='nd_orphrey':
        # An embroidered band between two cords: scrolls and rosettes in metal thread on dark satin.
        W,H=12.,2.3;t=Thread(res,W,H,31+seed)
        for k in range(-1,5):
            c0=3*k;t.flower(c0,1.15,.60,.0,6);t.dot(c0,1.15,.18,'light');lily(t,c0+1.5,1.15,.72,1 if k%2 else -1)
            for d in(-1,1):t.scroll(c0+d*.62,1.15,(-.95 if d>0 else pi+.95),1.15,d*1.75,.10,1);t.scroll(c0+d*.62,1.15,(.95 if d>0 else pi-.95),1.15,-d*1.75,.10,1)
        v=y*H;cord=bell(v-.15,.11)+bell(v-H+.15,.11);motif=np.clip(np.maximum.reduce([t.silver,.95*(t.rose>.4),cord]),0,1);ground=rgb(accent)*(.94+.08*cos(TAU*70*(x+y))+.03*grain)[...,None]
        im=relief(motif,motif>.40,out,color,deep,lit,t.light,grain)[...,:3].astype(float);rim=np.clip(np.roll(motif,(3,2),(0,1))-motif,0,1);g=ground*(1-.45*rim)[...,None];return out(np.where((motif>.40)[...,None],im,g))
    if kind=='nd_ogee_vine':
        # Woven court pattern: lilies in pointed frames of leaves, half a step apart. Closed in both directions.
        W=H=13.;t=Thread(res,W,H,37+seed)
        for i in range(-1,3):
            for j in range(-1,5):
                cx=6.5*i+3.25*(j%2);cy=3.25*j
                lily(t,cx,cy+.40,1.38)
                for d in(-1,1):
                    q=np.linspace(0,1,9);t.stroke(np.c_[cx+d*(3.25*(q-.17*sin(TAU*q)))/1.0*1.0,cy-3.25+0*q+3.25*q+.0][1:-1],[.06,.095,.06]);t.leaf(cx+d*1.35,cy-2.05,(.9 if d>0 else pi-.9),.95);t.leaf(cx+d*2.1,cy-1.1,(.2 if d>0 else pi-.2),.75)
                t.dot(cx,cy-2.45,.20,'silver');t.dot(cx,cy+1.75,.10,'silver')
        return cutout(t,color,petal,lit,.18)
    raise ValueError('Unknown cloth '+kind)
def rgbhex(v):return '#%02x%02x%02x'%tuple(int(np.clip(q,0,255)) for q in v)
