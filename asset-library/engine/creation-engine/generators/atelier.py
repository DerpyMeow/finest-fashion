"""Shared workroom for the three gowns of TO1. Nothing here is used by an earlier outfit.

Gown holds a skirt shape. The other helpers yield (material, Mesh) pairs, so an outfit chooses its own cloth names."""
import numpy as np
from numpy import sin,cos,pi
from .core import TAU,Mesh,grid,path,unit,tube,orb,seal
from .winter import lathe,boot
from .penelope import lock,head
from .accused import torso,put
from .empress import bell,ease,limb,shoulder,bare,ARM,thumb
from .couturiere import Thread,pleat,uv,shift,around,thin,taper
from .drape import shade,normals
from .materials import rgb
from . import court

# ---------------------------------------------------------------- textiles
def ramp(v,stops):
    k=np.linspace(0,1,len(stops));c=np.array([rgb(s) for s in stops]);return np.stack([np.interp(v,k,c[:,i]) for i in range(3)],-1)
def grainy(res,seed):
    rng=np.random.default_rng(seed);g=rng.normal(0,1,(res,res));return rng,(g+np.roll(g,1,1)+np.roll(g,2,1)+np.roll(g,1,0))/4
def cutout(work,thread,petal,light,edge=.34):
    """Needlework on nothing. Kinds that end in _vine are drawn as cutouts, so they never need sorting."""
    res=work.res;cover=np.maximum.reduce([work.silver,.95*(work.rose>.5),work.light])
    rim=np.clip(cover-np.minimum.reduce([np.roll(cover,q,(0,1)) for q in ((2,0),(-2,0),(0,2),(0,-2))]),0,1)
    img=rgb(thread)*np.ones((res,res,1));img=img+(rgb(petal)-img)*(work.rose*(1-work.silver))[...,None]
    img=img*(1-edge*rim)[...,None];img=img+(rgb(light)-img)*np.clip(work.light,0,1)[...,None]
    return np.dstack((img,np.where(cover>.42,255,0))).clip(0,255).astype('uint8')

def modern_():
    from .modern import textile
    return textile
def vesper_():
    from .vesper import textile
    return textile
def season_():
    from .season import textile
    return textile
def textile(kind,color='#ffffff',res=504,deep='#404040',lit='#ffffff',shadow=None,to=None,accent='#ffffff',petal='#ffffff',style=None,seed=0,cells=None):
    from . import faces,gala
    if kind in ('at_face','at_blink'):return faces.portrait(res,color,kind=='at_blink',faces.STYLES[style])
    if kind.startswith('at_art_'):return gala.paint(kind,color,res,deep,lit,accent,petal)
    if kind=='at_sheet_vine':
        # Four small cloths share one tile. Each has its own padding, see cells().
        from .needle import textile as stitched_
        h=res//2;tiles=[np.pad((vesper_() if k['kind'].startswith('vq_') else stitched_ if k['kind'].startswith('nd_') else modern_() if k['kind'].startswith('md_') else season_() if k['kind'].startswith('sn_') else textile)(res=h-8,**k),((4,4),(4,4),(0,0)),mode='edge') for k in cells]
        while len(tiles)<4:tiles.append(tiles[-1])
        return np.concatenate([np.concatenate(tiles[:2],1),np.concatenate(tiles[2:4],1)])
    y,x=np.mgrid[:res,:res]/res;X=x*TAU;Y=y*TAU;c=rgb(color);rng,grain=grainy(res,310+seed+sum(map(ord,kind)))
    weave=.010*cos(TAU*96*x)*cos(TAU*96*y)+.011*grain
    def out(img,alpha=255):return np.dstack((img,np.full_like(x,alpha))).clip(0,255).astype('uint8')
    if kind=='at_cloth':
        # y is the light level of the fold. With a second color, x runs from one to the other along the length.
        drift=.018*sin(3*X+4*Y)+.014*sin(11*X-3*Y+1)+.010*sin(29*X+2*Y)
        def sheet(m):
            m=rgb(m);d=rgb(deep);l=rgb(lit);s=rgb(shadow) if shadow else d*.72
            k=[0,.20,.52,.82,1.];q=np.array([s,d,m,m+(l-m)*.55,l]);return np.stack([np.interp(y,k,q[:,i]) for i in range(3)],-1)
        img=sheet(color)
        if to:
            far=rgb(to);f=ease((x-.12)/.70)[...,None];img=img*(1-f)+(far*(.70+.36*ease(y*1.1))[...,None])*f
        return out(img*(1+drift+weave)[...,None])
    if kind=='at_hair':
        # Soft fibre with a broad glint wherever a lock bends.
        a=X+.07*sin(3*Y+X);fibre=.050*cos(9*a+.5*sin(2*Y))+.038*cos(23*a+sin(Y))+.027*cos(47*a+.6*Y)+.016*cos(83*a)
        side=.5+.5*cos(2*a+.35*sin(2*Y));shine=sum(w*bell(y-q-.022*sin(2*a+q*9),s) for q,s,w in ((.13,.055,.85),(.37,.060,.70),(.62,.055,.6),(.84,.045,.4)))
        img=rgb(deep)+(c-rgb(deep))*np.clip(.36+.60*side+2.4*fibre,0,1.2)[...,None]
        return out(img+(rgb(lit)-img)*np.clip(shine*(.30+.35*side+.12*cos(13*a)),0,.75)[...,None])
    if kind=='at_petal':
        # y: root to rolled tip. x: across. The left half is the petal, the right half a leaf.
        u=(x*2)%1;m=abs(u-.5)*2;vein=.045*cos(u*TAU*7+.8*sin(Y))*(1-.5*y)
        img=rgb(deep)+(c-rgb(deep))*ease(y*1.55)[...,None];img=img+(rgb(lit)-img)*np.clip(ease((y-.5)/.5)*.8+.22*m**3,0,1)[...,None]
        leaf=rgb(accent)*(.70+.34*y+.18*bell(m,.10)-.08*cos(u*TAU*5+6*y))[...,None]
        return out(np.where((x<.5)[...,None],img*(1+vein-.10*bell(m,.07))[...,None],leaf))
    if kind=='at_metal':
        link=.5+.5*cos(TAU*32*y);cut=.5+.5*cos(3*X+.6);img=c*(.68+.28*link+.14*cut)[...,None]
        return out(img+(rgb(lit)-img)*(.85*(link*cut)**4)[...,None])
    if kind=='at_plate':
        # Smooth cast ornament: soft light along the roll and engraved lines.
        img=ramp(np.clip(.52+.40*cos(X-.6)+.06*cos(TAU*9*y+2*sin(X)),0,1),[deep,color,color,lit]);return out(img*(1+.02*grain)[...,None])
    if kind=='at_gem':
        f=.5+.5*cos(5*X+2*Y);g=.5+.5*cos(3*Y-4*X);img=c*(.72+.30*f+.16*g)[...,None]
        return out(img+(rgb(lit)-img)*(.9*(f*g)**3)[...,None])
    if kind=='at_leather':
        soft=.92+.11*cos(2*X+.5)+.05*cos(5*X+2*Y);img=c*(soft+.03*grain)[...,None]
        return out(img+(rgb(lit)-img)*(.34*bell(x-.36-.03*sin(2*Y),.055)+.20*bell(x-.70+.03*sin(3*Y),.045))[...,None])
    if kind=='at_lace_vine':
        # Six scallops to a repeat. y runs from the sewn edge to the scallops.
        u=6*x%1-.5;r=np.hypot(u,(y-.70)*1.65);a=np.arctan2((y-.70)*1.65,u);edge=.90+.085*cos(TAU*u)
        petals=.5+.5*cos(8*a);hole=(r>.15)&(r<.27+.07*petals)&(petals>.42)
        net=np.maximum(abs(cos(TAU*(24*x+7*y))),abs(cos(TAU*(24*x-7*y))));open_=(net<.80)&(y>.16)&(y<.42)
        bud=np.hypot(u,(y-.40)*1.5);open_&=bud>.15
        slot=(bell(y-.09,.022)>.5)&(((x*36)%1)<.45)
        thread=bell(y-edge+.035,.018)+bell(r-.33,.03)+bell(r-.10,.025)+bell(bud-.13,.02)+bell(y-.15,.012)+bell(y-.45,.012)+bell(y-.02,.02)
        img=c*(.88+.05*cos(TAU*48*y)-.10*bell(y,.2))[...,None];img=img-(img-rgb(deep))*np.clip(.42*np.roll(np.clip(thread,0,1),(3,2),(0,1)),0,1)[...,None]
        img=img+(rgb(lit)-img)*np.clip(thread,0,1)[...,None]
        return np.dstack((img,np.where((y<edge)&~hole&~open_&~slot,255,0))).clip(0,255).astype('uint8')
    if kind=='at_feather_vine':
        # x from shaft to vane edge, y from quill to tip. Barbs part into locks near the edge.
        s=y*26+x*3.2;barb=.5+.5*cos(TAU*s);lockd=.5+.5*cos(TAU*(y*7+x*.8)+1.4*sin(TAU*y*3))
        reach=(.80+.20*lockd)*np.clip(1.12-.10*y,0,1);keep=(x<reach*.80)|((x<reach)&(barb>.40))
        img=rgb(deep)+(c-rgb(deep))*(.45+.38*barb+.25*(1-x))[...,None];img=img+(rgb(lit)-img)*np.clip(bell(x,.05)+.35*lockd*x,0,1)[...,None]
        return np.dstack((img,np.where(keep,255,0))).clip(0,255).astype('uint8')
    if kind=='at_trim_vine':
        # Scalloped braid. A small bow sits in every second scallop.
        t=Thread(res,12.,3.,53+seed)
        for i in range(8):
            u=1.5*i;p=[[u,.55],[u+.18,1.35],[u+.75,1.75],[u+1.32,1.35],[u+1.5,.55]]
            t.stroke(p,[.13,.20,.25,.20,.13]);t.stroke([[q[0],q[1]+.42] for q in p[1:4]],[.05,.09,.05]);t.crystal(u,.50,.20)
            for d in (-1,1):t.stroke([[u+.75,.95],[u+.75+d*.42,.62],[u+.75+d*.46,1.10],[u+.75,.95]],[.08,.15,.15,.06],'rose' if i%2 else 'silver')
            t.dot(u+.75,.95,.13,'light');t.stroke([[u+.75,2.0],[u+.75,2.55]],[.07,.14])
        t.stroke([[0,.20],[6,.20],[12,.20]],[.15,.15]);return cutout(t,color,petal,lit)
    if kind=='at_vine':
        # Flowers and scrolls. y = 0 is the dense edge.
        t=Thread(res,13.,6.5,97+seed)
        for i in range(52):t.crystal((i+.5)*13/52,.15,.075 if i%2 else .055)
        t.stroke([[0,.36],[4,.34],[9,.37],[13,.36]],[.030,.030])
        for k in range(7):
            u=.95+k*13/7;j=k%3;f=-1 if k%2 else 1
            t.flower(u,1.20+.20*(j-1),[.64,.48,.56][j],.4*k+seed)
            t.scroll(u+.48,1.22,-.45-.3*(j==1),1.9,f,.058);t.scroll(u-.30,1.50,3.6+.3*j,1.45,-f,.050,3);t.scroll(u-.05,1.80,1.25+.25*j,2.0-.15*j,-f*.9,.052,5)
            if j!=1:t.flower(u+.30,3.05+.3*j,.42,k);t.scroll(u+.40,3.3,1.0+.2*j,1.7,f*.9,.046,4)
            if j==0:t.flower(u-.2,4.7,.32,k);t.scroll(u-.1,4.9,1.6,1.05,-f,.040,3)
            for i in range(7):t.crystal(u+t.rng.uniform(-.8,.8),1.6+4.3*t.rng.random()**1.4,.036+.026*t.rng.random())
        return cutout(t,color,petal,lit)
    if kind=='at_damask_vine':
        # Tone-on-tone sprays with room between them, equal in every direction.
        t=Thread(res,13.,13.,61+seed)
        for i in range(4):
            for j in range(4):
                u=1.6+3.25*i+1.6*(j%2);v=1.6+3.25*j;f=1 if (i+j)%2 else -1;b=.7*i+1.9*j
                t.flower(u%13,v,.62 if (i+j)%3 else .46,b)
                for q in range(3):t.scroll(u%13+.35*cos(b+q*2.1),v+.35*sin(b+q*2.1),b+q*2.1,1.5-.2*q,f*(1-.3*q),.055,4)
        return cutout(t,color,petal,lit)
    if kind=='at_wrap_vine':
        # Woven wrap: open flower net above a scalloped floral border.
        u=8*x%1-.5;r=np.hypot(u,(y-.80)*3.0);a=np.arctan2((y-.80)*3.0,u);pet=.5+.5*cos(6*a);edge=.955+.040*cos(TAU*u)
        net=np.maximum(abs(cos(TAU*(20*x+20*y))),abs(cos(TAU*(20*x-20*y))))
        t=Thread(res,13.,8.,15+seed)
        for k in range(18):
            q=.8+13*((k*.381966)%1);w=.8+4.6*(k+.5)/18;t.flower(q%13,w,.44,k);t.scroll(q%13+.3,w+.1,.7*k,1.3,.9 if k%2 else -.9,.055,4)
        motif=np.maximum.reduce([t.silver,t.rose>.5,t.light]);band=(y>.64)
        hole=band&(r>.17)&(r<.27+.08*pet)&(pet>.45);gap=(~band)&(net<.84)&(motif<.4)
        stitch=np.clip(bell(y-edge+.018,.010)+bell(y-.645,.008)+bell(r-.12,.03)+bell(r-.37,.03)+motif,0,1)
        img=c*(.86+.04*cos(TAU*60*y))[...,None];img=img+(rgb(deep)-img)*(.5*np.roll(stitch,(3,2),(0,1)))[...,None];img=img+(rgb(lit)-img)*stitch[...,None]
        return np.dstack((img,np.where((y<edge)&~hole&~gap,255,0))).clip(0,255).astype('uint8')
    raise ValueError('Unknown cloth '+kind)

def shared(parts,table):
    """Point material names at real tiles. table: name -> tile, or (sheet, cell number) for a quarter of an at_sheet_vine tile."""
    def wrapped(f):
        def run(**k):
            for mat,m in f(**k):
                to=table.get(mat,mat)
                if not isinstance(to,str):
                    to,i=to;v=m.vertices
                    # The sheet is 504 pixels wide; a cell has 244 inner pixels after its 4 pixel padding.
                    v[:,3]=(252*(i%2)+4.5+243*v[:,3])/504;v[:,4]=(252*(i//2)+4.5+243*v[:,4])/504
                yield to,m
        return run
    return {k:wrapped(f) for k,f in parts.items()}

# ---------------------------------------------------------------- gown
class Gown:
    """A skirt shape. rows: height, half width, front depth, back depth. tail: how far the back runs out, practical and grand."""
    def __init__(self,rows,tail=(.5,6.),wide=(.75,.30,.50),slim=(.55,.20,.90)):
        self.y,self.x,self.f,self.b=np.array(rows,float).T;self.tail=tail;self.wide=wide;self.slim=slim;self._land={}
    def envelope(self,turn,y,grand=0):
        a=TAU*np.asarray(turn,float);y=np.asarray(y,float);w=grand*np.clip((y-14)/9.8,0,1)**1.3;s=(1-grand)*np.clip((y-15)/8.8,0,1)
        k=[np.interp(y,self.y,q)+self.wide[i]*w-self.slim[i]*s for i,q in enumerate((self.x,self.f,self.b))]
        e=.82+.16*np.clip((y-9)/6,0,1);sx=np.sign(sin(a))*abs(sin(a))**e;cz=np.sign(cos(a))*abs(cos(a))**e
        rear=np.maximum(0,-cos(a));d=np.clip((y-13)/10.7,0,1);tail=(self.tail[0]+(self.tail[1]-self.tail[0])*grand)*rear**1.8*d**1.9
        return np.stack(np.broadcast_arrays(k[0]*sx,y,-np.where(cos(a)>0,k[1],k[2])*cz+tail),-1)
    def surface(self,turn,y,off,grand=0):
        """A point off pixels away from the gown, at right angles to it. Every layer uses this, so all move together."""
        turn,y,off=np.broadcast_arrays(np.asarray(turn,float),np.asarray(y,float),np.asarray(off,float));h=.004;j=.06;E=self.envelope
        n=unit(np.cross(E(turn+h,y,grand)-E(turn-h,y,grand),E(turn,y+j,grand)-E(turn,y-j,grand)))
        p=E(turn,y,grand);n=np.where((n*unit(p*[1,0,1])).sum(-1,keepdims=True)<0,-n,n)
        p=p+unit(n+[0,.06,0])*off[...,None];p[...,1]=np.minimum(p[...,1],23.72);return p
    def frame(self,turn,y,off,grand=0):
        """Point, direction to the wearer's left, direction down the cloth, and outward."""
        g=lambda t,h:self.surface(np.array(t),np.array(h),np.array(off),grand)
        c=g(turn,y);side=unit(g(turn+.004,y)-g(turn-.004,y));down=g(turn,y+.1)-g(turn,y-.1);down=unit(down-side*(down@side));out=np.cross(side,down)
        if out@(c*[1,0,1])<0:out=-out
        return c,side,down,out
    def land(self,p,grand=0):
        """How far points lie outside the bare gown, measured level from the body axis."""
        if grand not in self._land:
            h=np.linspace(8.5,24,156);b=np.linspace(-pi,pi,721);t=np.linspace(0,1,1441);R=[]
            for y in h:
                e=self.envelope(t,y,grand);a=np.arctan2(e[:,0],-e[:,2]);o=np.argsort(a);R.append(np.interp(b,a[o],np.hypot(e[:,0],e[:,2])[o],period=TAU))
            self._land[grand]=np.array(R)
        a=(np.arctan2(p[...,0],-p[...,2])+pi)/TAU*720;y=np.clip((p[...,1]-8.5)*10,0,154.99);i=np.clip(a.astype(int),0,719);j=y.astype(int);f=a-i;g=y-j;R=self._land[grand]
        r=(R[j,i]*(1-f)+R[j,i+1]*f)*(1-g)+(R[j+1,i]*(1-f)+R[j+1,i+1]*f)*g;return np.hypot(p[...,0],p[...,2])-r
    def under(self,mat,grand=0,level=.42,off=-.16):
        """Opaque foundation. Nothing can be seen through the skirt, whatever the layers above it do."""
        for k in range(4):
            turn=np.linspace(k/4,(k+1)/4,17)[None];y=np.r_[np.linspace(8.95,23.2,10),23.7][:,None]
            m=grid(self.surface(turn,y,off-.6*(y>23.5),grand));m.vertices[:,4]=level+.08*cos(23*TAU*np.broadcast_to(turn,(11,17)).ravel());yield mat,m
    def lined(self,p,mat,lining=None,closed=False,base=.56,gap=.17,up=((.07,.20),(.20,.75)),inner=.74,grand=0,u=None):
        """Cloth with a real inside. The lowest edge turns under in a thin fold and runs back to the layer below."""
        v=shade(p,closed,base);n=normals(p,closed);k=len(p)-1;down=unit(p[-1]-p[-2]);flat=unit(p*[1,0,1])
        back=[p[-1]+down*.05-n[-1]*.05,p[-1]+down*.02-n[-1]*gap*.8];light=[v[-1],np.full(p.shape[1],inner)]
        for w,g in up:
            r=k*(1-w);i=int(r);f=r-i;j=min(i+1,k);at=p[i]*(1-f)+p[j]*f;here=self.land(at[None],grand)[0]
            # Folds have steep sides. The lining runs behind the lowest fold near by, or it would come out through the next one.
            m=np.pad(here,2,mode="wrap" if closed else "edge");low=np.min([m[x:x+len(here)] for x in range(5)],0);off=here-low+np.minimum(g,np.maximum(.03,.6*low))
            # At an open side it lies against the cloth.
            if not closed:e=np.minimum(np.arange(len(here)),np.arange(len(here))[::-1]);off=np.minimum(off,np.array([.03,.12])[np.minimum(e,1)]+99*(e>1))
            back.append(at-flat[i]*off[:,None]);light.append(np.full(p.shape[1],inner-.5*w))
        back=np.array(back);back=shift(back,np.maximum(0,.02-self.land(back,grand)));light=np.array(light)
        def close(q):return np.concatenate([q,q[:,:1]],1) if closed else q
        if lining is None:sheets=[(mat,np.concatenate([p,back]),np.concatenate([v,light]))]
        else:sheets=[(mat,np.concatenate([p,back[:1]]),np.concatenate([v,light[:1]])),(lining,back,light)]
        for name,q,w in sheets:
            q=close(q);w=close(w);m=grid(q,closed);m.vertices[:,4]=w.ravel()
            if u is not None and name==mat:m.vertices[:,3]=np.resize(np.interp(np.linspace(0,1,len(q)),np.linspace(0,1,len(u)),u)[:,None]*np.ones(q.shape[1]),q.shape[0]*q.shape[1])
            yield name,m
    def fall(self,lo,hi,top,line,count,depth,lift,cols,rows,seed=0,grand=0,ends=(.05,.05),belly=.15,uneven=.35,keep=.06,pool=0,rise=.45):
        """A length of cloth gathered along its top edge. Folds of unequal width run down it and open towards the hem.

        lo, hi: degrees round the body, numbers or functions of the share fallen. line: a height, or (degrees, height) points of the lower edge.
        ends: share of the width over which each side sinks to the layer below. Returns the points and that side weight."""
        z=np.random.default_rng(seed).uniform(0,TAU,8);s=np.linspace(0,1,cols)[None];t=np.linspace(0,1,rows)[:,None]
        lo_=lo(t) if callable(lo) else lo;hi_=hi(t) if callable(hi) else hi;a=lo_+(hi_-lo_)*s
        if np.ndim(line)==0:y1=np.full_like(s,line)
        else:L=np.array(line,float);q=path(np.c_[L,0*L[:,:1]],200);y1=np.interp(a[-1:],q[:,0],q[:,1])
        ph=TAU*count*(s+uneven/count*(sin(TAU*s*max(1,count*.23)+z[0])*.9+sin(TAU*s*max(1,count*.41)+z[1])*.55)+.012*t*sin(TAU*2.1*s+z[2]))
        fold=pleat(ph)*(.74+.30*sin(TAU*s*max(1,count*.31)+z[3])+.14*sin(TAU*s*1.3+z[4]));crease=.18*pleat(2.3*ph+z[5])*(1-t)**.8+.07*pleat(2*ph+z[6])*t
        y=top+(y1-top)*t+.10*t**3*fold*(np.ndim(line)>0);side=np.ones_like(s)
        if ends[0]:side=side*ease(np.minimum(1,s/ends[0]))
        if ends[1]:side=side*ease(np.minimum(1,(1-s)/ends[1]))
        off=keep+(lift+belly*sin(pi*t**.8)+depth*(fold+crease))*ease(np.minimum(1,t/rise))*side
        if pool:off=off+pool*np.exp(-((t-.95)/.07)**2)*(1+.6*sin(TAU*s*count*.6+z[7]))-.4*np.clip((t-.96)/.04,0,1)
        p=self.surface((a+.8*t*side*sin(ph)*min(1,8/count))/360,y,off,grand)
        return shift(p,np.maximum(0,keep*.8-self.land(p,grand))),side[0]
    def swag(self,lo,hi,top,line,hips,lift,deep,cols,rows,seed=0,grand=0,belly=.35,ends=(.05,.05),fine=.05,tuck=0,rest=.9):
        """Satin gathered at a few points. Folds start in the gathers and widen as they fall. hips: (degrees, height, folds)."""
        rng=np.random.default_rng(seed);s=np.linspace(0,1,cols)[None];t=np.linspace(0,1,rows)[:,None];a=lo+(hi-lo)*s
        def edge(l):
            if np.ndim(l)==0:return np.full_like(s,l)
            L=np.array(l,float);q=path(np.c_[L,0*L[:,:1]],160);return np.interp(a[0],q[:,0],q[:,1])[None]
        y0=edge(top);y1=edge(line);y=y0+(y1-y0)*(1-(1-t)**1.15);fold=0;total=0
        for d0,h0,count in hips:
            dx=(a-d0)*pi/180*np.interp(y,self.y,self.x);dy=y-h0+.8;d=np.hypot(dx,dy);th=np.arctan2(dx,np.maximum(dy,-.4*d));z=rng.uniform(0,TAU,4)
            ph=count*(th+.16*sin(3.1*th+z[0])+.07*sin(7.3*th+z[1]))+z[2]+.05*d*sin(2*th+z[3]);size=np.minimum(1,d/4)*(.78+.30*sin(2.3*th+z[1])+.18*sin(5.1*th+z[0]))
            w=1/(d+.25)**2.4;fold=fold+w*(size*pleat(ph)+fine*np.exp(-(d/4.5)**2)*pleat(2*ph+1)*ease(np.minimum(1,d/2.5)));total=total+w
        side=ease(np.minimum(1,s/ends[0]))*ease(np.minimum(1,(1-s)/ends[1]));off=.10+lift*ease(np.minimum(1,t/.34))+belly*sin(pi*t**.8)+deep*fold/total*np.minimum(1,t/.12)
        # A tucked length turns under and comes to rest on the skirt, so it reads as gathered silk with air inside.
        off=off+(np.minimum(off,rest+.25*(off-off.mean(1,keepdims=True)))-off)*tuck*ease(np.clip((t-.60)/.40,0,1))
        a,y,off=np.broadcast_arrays(a,y,off);return self.surface(a/360,y,.04+np.maximum(off-.04,.10*np.minimum(1,t/.1))*side,grand),side[0]
    def flounce(self,mat,lining,top,drop,off,count,seed=0,grand=0,n=132,rows=9,level=.6):
        """Gathered band that covers the join of bodice and skirt. drop: function of the angle in degrees."""
        z=np.random.default_rng(seed).uniform(0,TAU,4);s=(np.arange(n)/n)[None];t=np.linspace(0,1,rows)[:,None];side=sin(TAU*s)**2
        ph=TAU*(count*s+.42*sin(TAU*2*s+z[0])+.22*sin(TAU*5*s+z[1]))+.5*t*sin(TAU*3*s);fold=pleat(ph)*(.75+.35*sin(TAU*3*s+z[2]));d=drop((360*s+180)%360-180)
        o=.27+(off*ease(t/.75)+.10*sin(pi*t))*(1-.35*side)+.20*np.minimum(1,t/.8)*fold;p=self.surface(s+.0035*t*sin(ph),top+d*t-.10*t**3*fold,o,grand)
        yield from self.lined(p,mat,lining,True,level,.14,((.25,.18),(.6,.25)),grand=grand)

def strip(p,mat,width,reverse=False,v=(0,1)):
    """Lay a repeating trim over rows of points. width: length of one repeat."""
    a=np.r_[0,np.linalg.norm(np.diff(p,axis=1),axis=2).mean(0).cumsum()];start=0;p=np.asarray(p,float)
    while start<len(a)-1:
        stop=min(max(start+1,int(np.searchsorted(a,a[start]+width,'right'))-1),len(a)-1);m=grid(p[:,start:stop+1],reverse=reverse);k=stop-start+1
        # Whole repeats only: a cut motif would show at the join.
        m.vertices[:,3]=np.tile(np.linspace(0,1,k) if stop<len(a)-1 else np.clip((a[start:stop+1]-a[start])/width,0,1),len(p));m.vertices[:,4]=np.repeat(np.linspace(*v,len(p)),k);yield mat,m;start=stop
def stitched(p,mat,rows,cols,gap,v,closed=False,width=13.):
    n=normals(p,closed);return strip((p+n*gap)[rows[0]:rows[1],cols[0]:cols[1]],mat,width,v=v)

# ---------------------------------------------------------------- ribbons, flowers, ornament
def frame(out,up=(0,-1,0)):
    """Right-handed directions for a decoration that faces out: along, down, out."""
    o=unit(np.asarray(out,float));u=np.asarray(up,float);u=unit(u-o*(u@o));return np.cross(o,u),-u,o
def twosided(p,mat,level=None,gap=.035,back=None):
    """Thin cloth that is lit correctly on both faces."""
    n=normals(p,False)
    for name,q,r in ((mat,p+n*gap/2,False),(back or mat,p-n*gap/2,True)):
        m=grid(q,reverse=r)
        if level is not None:m.vertices[:,4]=np.clip(np.broadcast_to(level,p.shape[:2]),0,1).ravel()
        yield name,m
def loop(c,axes,w,h,deep,mat,lift=0,curl=0,seed=0,n=21,rows=9,inside=None,tip=0):
    """One loop of a bow, a ribbon that leaves the knot, turns and comes back behind itself.

    axes: along, down and out. w: reach, h: half width of the ribbon, deep: how far the loop stands open. tip pulls the end to a point."""
    e,d,o=axes;t=np.linspace(0,1,n)[:,None];v=np.linspace(-1,1,rows)[None];b=TAU*t
    x=w*(.5-.5*cos(b))**.80;z=deep*sin(b)*(.35+.65*(.5-.5*cos(b)));open_=.20+.80*ease((.5-.5*cos(b))/.62);z0=np.random.default_rng(seed).uniform(0,TAU,3)
    crease=pleat(2.4*pi*v+z0[0])*.055*h*(1.4-open_)+.04*h*pleat(1.5*pi*v+z0[1])
    y=h*open_*v*(1-.10*tip*abs(v)*(x/w))+lift*(x/w)**1.4+curl*(x/w)**2*v;x=x*(1+.10*sin(2.2*v+z0[2])+tip*.22*(v*.5+.5))
    p=np.asarray(c,float)+e*x[...,None]+d*y[...,None]+o*(z+crease*np.sign(z+1e-9))[...,None]
    # Closed towards the knot, lit on the crest and darker where the cloth is gathered.
    level=np.clip(.40+.34*(x/w/1.1)+.20*pleat(2.4*pi*v+z0[0])*(1.2-x/w)+.10*cos(b),.12,.95)
    # The outer face keeps the main cloth on both sides of a mirrored bow.
    m=grid(p);out=((p-p.mean((0,1))).reshape(-1,3)*m.vertices[:,5:]).sum(-1).mean()>0;a,b=(mat,inside or mat) if out else (inside or mat,mat)
    yield from twosided(p,a,level,.03,b)
def ribbon(q,side,w,mat,back=None,cut=.5,wave=.10,rows=5,n=22,fold=.06):
    """Hanging tail. q: guide points, side: direction across it, w: half widths along it. The end has a swallow cut."""
    c=path(q,n);t=np.linspace(0,1,n);tan=unit(np.gradient(c,axis=0));s=np.asarray(side,float);s=np.broadcast_to(s,c.shape) if s.ndim==1 else path(s,n)
    s=unit(s-tan*(s*tan).sum(-1,keepdims=True));o=np.cross(tan,s);v=np.linspace(-1,1,rows);W=np.interp(t,np.linspace(0,1,len(w)),w);turn=wave*sin(TAU*1.3*t+1)
    p=c[:,None]+s[:,None]*(W[:,None]*v)[...,None]+o[:,None]*(fold*cos(2.6*v)[None]+W[:,None]*v*turn[:,None])[...,None]
    p=p+tan[:,None]*(cut*W[:,None]*(abs(v)-.5)*ease((t-.8)/.2)[:,None])[...,None]
    for name,m in twosided(p,mat,.58+.16*cos(2.6*v)[None]+.18*turn[:,None]/max(.01,abs(wave)),.03,back):m.vertices[:,3]=np.repeat(t,rows);yield name,m
def knot(c,axes,w,h,d,mat):
    e,dn,o=axes;a,b=np.meshgrid(np.linspace(0,TAU,17),np.linspace(-1.5,1.5,7));r=1+.05*cos(5*a);p=np.asarray(c,float)+e*(w*sin(b)*r)[...,None]+dn*(h*cos(b)*sin(a)*r)[...,None]+o*(d*cos(b)*cos(a)*r)[...,None]
    m=grid(p,True);k=((m.vertices[:,:3]-c)*m.vertices[:,5:]).sum(-1).mean()
    if k<0:m=grid(p,True,True)
    m.vertices[:,4]=np.clip(.56+.18*cos(5*a),0,1).ravel();yield mat,m
def bow(c,axes,w,h,mat,deep=.35,tails=(),lift=.15,seed=0,inside=None,tip=0,n=21,rows=7,uneven=.08):
    """Two unequal loops, a pleated knot and tails given as (along, down, half width)."""
    e,d,o=axes
    for s in (-1,1):
        k=1+uneven*s;yield from loop(np.asarray(c)+o*.04,(e*s,d,o),w*k,h*(2-k),deep,mat,lift*(1+.5*s*uneven*4),.05*h,seed+s+1,n,rows,inside,tip)
    for x,y,r in tails:
        q=[np.asarray(c),np.asarray(c)+e*x*.35+d*y*.35+o*.10,np.asarray(c)+e*x*.8+d*y*.7+o*.06,np.asarray(c)+e*x+d*y+o*.04];yield from ribbon(q,e,[r*.35,r*.8,r,r*1.1],mat,inside,n=11,rows=4)
    yield from knot(np.asarray(c)+o*.10,axes,h*.34,h*.42,max(.10,deep*.62),mat)

def flower(c,out,size,rings,mat,core='metal',turn=0,seed=0,seeds=4,rows=4,cols=None):
    """rings: (petals, reach, how far open, width, curl) from the outside in. Every petal differs a little."""
    cols=cols or (4 if size>1.15 else 3)
    c=np.asarray(c,float);f=unit(np.asarray(out,float));u=unit(np.cross(f,[.3,1,.2]));w=np.cross(f,u);rng=np.random.default_rng(seed)
    for k,(count,reach,open_,width,curl) in enumerate(rings):
        for i in range(count):
            b=turn+TAU*(i+.5*(k%2))/count+rng.uniform(-.10,.10);R=size*reach*rng.uniform(.88,1.08);d=u*cos(b)+w*sin(b);e=np.cross(f,d)
            s=np.linspace(-1,1,cols)[None];t=np.linspace(0,1,rows)[:,None];wide=R*width*np.clip(sin(pi*(.12+.74*t)),0,1)**.65;lean=rng.uniform(-.12,.12)
            p=c+d*(R*(.06+.94*t*open_+.18*sin(pi*t)*(1-open_))*(1-.10*s*s*t))[...,None]+e*(wide*s+R*lean*t*t)[...,None]+f*(R*((1-open_)*.95*t+.26*sin(pi*t)-curl*t**3+.20*s*s*t)+.05*size*k)[...,None]
            yield mat,uv(grid(p),(.03,.47),(.04+.10*k/len(rings),.98))
    for i in range(seeds):
        b=2.4*i;r=size*.12*np.sqrt(i/max(1,seeds-1));yield core,orb(c+u*r*cos(b)+w*r*sin(b)+f*size*(.24-.3*r/size),np.ones(3)*size*(.085 if seeds>1 else .15),5,3)
ROSE=((6,1.,.86,.62,.30),(5,.80,.62,.62,.16),(4,.60,.34,.66,.02),(3,.42,.12,.70,-.05))
DAISY=((11,1.,.94,.20,.10),(9,.72,.80,.22,-.04))
MUM=((13,1.,.96,.17,.20),(12,.86,.80,.17,-.05),(10,.66,.60,.18,-.16),(7,.44,.34,.20,-.2))
PEONY=((7,1.,.90,.50,.22),(6,.80,.66,.50,.08),(5,.58,.40,.52,-.04))
BUD=((5,1.,.90,.52,.18),(5,.68,.55,.50,.02))
def leaf(c,d,out,size,mat,wide=.30):
    d=unit(np.asarray(d,float));f=np.asarray(out,float);f=unit(f-d*(f@d));e=np.cross(f,d);s=np.linspace(-1,1,3)[None];t=np.linspace(0,1,5)[:,None]
    p=np.asarray(c,float)+d*(size*t*(1+0*s))[...,None]+e*(size*wide*s*np.clip(sin(pi*(.06+.90*t)),0,1))[...,None]+f*(size*(.18*sin(pi*t)+.10*s*s))[...,None]
    return mat,uv(grid(p),(.53,.97))
def curl(c,axes,start,angle,length,turnby,r,mat,n=20,sides=5,rise=.10,flat=.7):
    """A cast scroll in the plane of the axes. It thins as it closes on itself."""
    e,d,o=axes;t=np.linspace(0,1,n);b=angle+turnby*t**1.7;step=length/(n-1)*(1.25-.80*t);x=start[0]+np.r_[0,(step*cos(b))[:-1].cumsum()];y=start[1]+np.r_[0,(step*sin(b))[:-1].cumsum()]
    p=np.asarray(c,float)+e*x[:,None]+d*y[:,None]+o*(rise*(1+.5*sin(pi*t)))[:,None];yield mat,tube(p,np.interp(t,[0,.2,.7,.94,1],[r*.45,r,r*.75,r*.55,r*.8]),sides,flat)
    yield mat,orb(p[-1],np.ones(3)*r*1.35,6,4)
def beads(q,n,r,mat='metal',sides=5,closed=False):
    p=path(q,n) if not closed else np.asarray(q,float);k=np.arange(len(p));return mat,tube(p,r*(.50+.62*(k%2)),sides,closed=closed)
def jewel(c,out,r,rim,stone,shape=(1,1)):
    e,d,o=frame(out);c=np.asarray(c,float)
    for mat,k,z,s in ((rim,1.30,0,.55),(stone,.98,.34,.62)):
        m=orb([0,0,0],[k*r*shape[0],k*r*shape[1],k*r*s],10,5,mat==stone);v=m.vertices;R=np.stack([e,d,-o]);v[:,:3]=v[:,:3]@R+c+o*r*z;v[:,5:]=v[:,5:]@R;yield mat,m
def band(mat,y0,y1,off=.05,n=57,wave=0,rows=4):
    """Ribbon closed round the neck. The chin hides anything higher than 0."""
    a=np.linspace(0,TAU,n)[None];y=np.linspace(0,1,rows)[:,None];o=off+.05*sin(pi*y)
    h=y0+(y1-y0)*y+wave*cos(a);sx=np.sign(sin(a))*abs(sin(a))**.72;cz=np.sign(cos(a))*abs(cos(a))**.72;q=torso(a/TAU,h,0)
    # The neck is a rounded square that widens into the shoulders. The ribbon clears both.
    r=np.maximum(np.hypot(2.10*sx,1.85*cz),np.hypot(q[...,0],q[...,2]))+o;k=np.hypot(sx*2.1,cz*1.85);p=np.stack(np.broadcast_arrays(2.1*sx/k*r,h,-1.85*cz/k*r),-1)
    m=grid(p,True);m.vertices[:,4]=np.clip(.55+.12*cos(3*a)+0*y,0,1).ravel();return p,(mat,m)
def on_cloth(p,deg,y):
    """Nearest point of a finished drape, with its frame. Ornaments sit on the real folds instead of an average height."""
    n=normals(p,False);a=np.degrees(np.arctan2(p[...,0],-p[...,2]));d=(abs((a-deg+180)%360-180)*.16)**2+(p[...,1]-y)**2;d[:,[0,-1]]=1e9;i,j=np.unravel_index(np.argmin(d),d.shape)
    o=n[i,j];o=o if o@(p[i,j]*[1,0,1])>0 else -o;down=unit(p[min(i+1,len(p)-1),j]-p[i-1,j]);down=unit(down-o*(down@o));side=np.cross(down,o);return p[i,j],side,down,o
def drop(c,r,mat):return mat,orb(c,[r*.62,r*1.25,r*.62],6,4,True)
def plume(q,side,width,mat='feather',n=26,droop=.25,quill='quill'):
    """Feather: two curved vanes on a fine shaft. The barbs are cut from the texture."""
    c=path(q,n);t=np.linspace(0,1,n);tan=unit(np.gradient(c,axis=0));s=np.asarray(side,float);s=unit(s-tan*(tan@s)[:,None]);o=np.cross(tan,s)
    w=width*np.interp(t,[0,.10,.35,.70,.92,1],[.10,.45,.90,1.,.72,.12])
    for k in (-1,1):
        u=np.linspace(0,1,5)[None];p=c[:,None]+s[:,None]*(k*w[:,None]*u)[...,None]-o[:,None]*(droop*w[:,None]*u**2)[...,None]+tan[:,None]*(.30*w[:,None]*u**1.5)[...,None]
        m=grid(p,reverse=k>0);m.vertices[:,3]=np.tile(u[0],n);m.vertices[:,4]=np.repeat(t,5);yield mat,m
    if quill:yield quill,tube(c+o*.02,np.interp(t,[0,1],[.055,.012]),4)

# ---------------------------------------------------------------- hair
def ringlet(q,width,turns,mat,n=46,sides=15,strands=2,deep=.36,phase=0):
    n=round(n*.88);sides=round(sides*.87)
    """A substantial sausage curl. The lock is wound round its own axis, so a groove climbs it like a spiral."""
    c=path(q,n);t=np.linspace(0,1,n);tan=unit(np.gradient(c,axis=0));r=np.array([0,0,1.]);us=[]
    for v in tan:r=unit(r-(r@v)*v);us.append(r)
    u=np.array(us);v=np.cross(tan,u);w=np.interp(t,np.linspace(0,1,len(width)),width);a=np.linspace(0,TAU,sides+1)[None]
    f=strands*(a-TAU*turns*t[:,None])+phase;ridge=1-deep*(.5+.5*cos(f))**3.2-.10*(.5+.5*cos(f+1.2));R=w[:,None]*ridge
    p=c[:,None]+u[:,None]*(R*cos(a))[...,None]+v[:,None]*(R*sin(a))[...,None];m=grid(p,True,True)
    # Fibre follows the winding.
    m.vertices[:,3]=((a*0+.5+.5*cos(f/2))).ravel().clip(0,1);m.vertices[:,4]=np.clip(.10+.80*(.5+.5*sin(f+2.2*t[:,None])),0,1).ravel();yield mat,m
def onhead(p,off=0):
    """Nearest place on the rounded box of the head, off pixels out."""
    c=np.array([0,-4.55,.25]);s=np.array([4.32,4.62,4.22]);q=(np.asarray(p,float)-c)/s;r=(abs(q)**3.6).sum(-1,keepdims=True)**(1/3.6);return c+q/r*(s+off)
def drawn(a,b,width,mat,off=.18,bend=(0,0,0),n=22,flat=.30,sides=8):
    """A broad lock that hugs the head on its way from the hairline to a tie."""
    t=np.linspace(0,1,9)[:,None];p=onhead(np.asarray(a)*(1-t)+np.asarray(b)*t+np.asarray(bend)*sin(pi*t),off*sin(pi*t)**.5-.06);m=p[4]-[0,-4.55,.25];return mat,lock(p,width,n,np.cross(p[6]-p[2],m),flat,0,sides)
def scalped(mat='wine'):
    """The plain head for loose hair. Everything behind the hairline takes the hair color, so no parting shows skin."""
    for m,p in head():
        p=thin(p)
        if m!='skin':yield m,p;continue
        c=p.vertices[p.faces][:,:,:3].mean(1);h=(c[:,1]<-5.2)&(c[:,2]>-1.6)|(c[:,1]<-.6)&(c[:,2]>.9)
        for name,k in ((m,~h),(mat,h)):
            if k.any():ids,f=np.unique(p.faces[k],return_inverse=True);yield name,Mesh(p.vertices[ids].copy(),f.reshape(-1,4))
def flip(parts):
    """The same pieces for the other side of the head."""
    for m,p in parts:v=p.vertices.copy();v[:,[0,5]]*=-1;yield m,Mesh(v,p.faces[:,::-1])
def combed():
    """Hair drawn back from the face to the crown, without a knot. Reuses the court scalp."""
    for m,p in court.scalp():
        if len(p.vertices)==81*32:
            i=np.arange(81*32).reshape(32,81)[:,::2].ravel();a=np.arange(41*32).reshape(32,41)[:-1,:-1].ravel();q=np.stack((a,a+41,a+42,a+1),1);p=Mesh(p.vertices[i],q if np.array_equal(p.faces[0],[0,81,82,1]) else q[:,::-1])
        v=p.vertices
        if m=='skin' and len(v)>150:v[:,2]*=1-.13*np.clip((v[:,1]+2.2)/1.4,0,1)*(v[:,2]>.5)
        if m=='skin' and len(v)==112:v[:,0]*=1-.42*np.clip((v[:,2]+1.6)/2.6,0,1)
        yield m,thin(p)
    yield 'wine',orb([0,-8.15,2.45],[2.55,1.05,2.12],20,8)
def fringe(part,tips,under,rise=0,mat=('berry','wine')):
    """Broad overlapping front locks from one parting. tips: x, y, bow and width of every end."""
    for x,y in under:
        d=x-part;t=min(1,abs(x)/3.7);q=[[part+.12*d,-8.78,-.5],[part+.42*d,-8.93+.16*t*t,-2.25+.35*t],[part+.72*d,-8.36+.2*t*t,-3.52+.42*t*t],[part+.93*d,-7.2,-4.02+.48*t**3],[x,-5.95,-4.14+.46*t**3],[x+.05,y,-4.00+.44*t**3]]
        yield mat[1],lock(q,[.3,.66,.88,.98,1.,.94,.70,.36,.02],18,flat=.20,sides=8)
    for i in list(range(1,len(tips),2))+list(range(0,len(tips),2)):
        x,y,bow_,wide=tips[i];d=x-part;t=min(1,abs(x)/3.7);k=sin(2.3*i+.7);l=.10*(i%2)
        q=[[part+.10*d,-8.90,-.40],[part+.37*d,-9.12-rise+.20*t*t,-2.20+.35*t],[part+.68*d,-8.58-rise*.6+.22*t*t,-3.68-l*.6+.46*t*t],[part+.90*d-.25*bow_,min(-7.42+.08*t,y-3.0),-4.32-l+.50*t**3],
           [x-.62*bow_,min(-6.20,y-2.25),-4.50-l+.50*t**3],[x-.88*bow_,y-1.55,-4.46-l+.46*t**3],[x-.52*bow_,y-.62,-4.29-.5*l+.44*t**3],[x+.62*bow_,y+.35,-4.10+.46*t**3]]
        m=lock(q,np.array([.20,.45,.62,.71,.74,.75,.71,.63,.50,.33,.16,.005])*wide,28,flat=.30,twist=.14*k,sides=9,polish=.42);v=m.vertices;f=np.clip((-v[:,1]-4.3)/2.2,0,1)
        v[:,5:]=unit(v[:,5:]+f[:,None]*np.array([x*.10,-.46,-.80]));yield mat[0],m
def temples(mats=('honey','flax')):
    from .couturiere import temples as t
    for m,p in t():yield {'honey':mats[1],'flax':mats[0]}[m],p
def sweeps(mat='berry',down=False):
    """Overlapping locks from the parting over the ear to the back of the crown. They cover the join of fringe and scalp."""
    for s in (-1,1):
        for j in range(4):
            f=j/3;q=[[.50+.5*f,-8.95,-1.5+1.2*f],[2.2+.35*f,-8.70,-2.75+1.5*f],[3.45+.25*f,-7.55+.15*f,-3.25+1.6*f],[4.18+.10*f,-6.0-.55*f,-2.75+1.75*f],[4.42-.05*f,-5.0-1.3*f,-1.35+1.9*f],[4.20-.25*f,-5.55-1.35*f,.75+1.5*f],[3.30-.4*f,-6.6-.6*f,2.35+.7*f],[2.1-.4*f,-6.9-.2*f,2.3+.3*f]]
            if down:
                # For loose hair the same locks run behind the ear and join the lengths.
                q[4:]=[[4.50-.05*f,-4.6-.9*f,-1.0+1.5*f],[4.50-.10*f,-2.9-.7*f,.5+1.6*f],[4.45-.15*f,-1.1-.4*f,1.3+1.7*f],[4.40-.2*f,.6,1.7+1.9*f]]
            yield mat,lock(np.array(q)*[s,1,1],[.20,.58,.72,.74,.70,.62,.44,.05],20,[0,0,1],.36,-.35*s,7)

# ---------------------------------------------------------------- arms, wrap, fan
def puff(side,y0,y1,size,mat,count=11,seed=0,n=67,inner=.55):
    """Small gathered sleeve that starts below the shoulder. Both ends draw in to the arm, so it needs no lining."""
    cx=5.95*side;a=np.linspace(0,TAU,n)[None];t=np.linspace(0,1,15)[:,None];z=np.random.default_rng(seed).uniform(0,TAU,4)
    y=y0+(y1-y0)*(t+.05*sin(TAU*t))-.16*sin(a)*side*(1-t);ph=count*a+1.0*sin(2*a+z[0])+.7*sin(3*a+z[1])+.5*sin(pi*t)*sin(2*a+z[2]);fold=pleat(ph)*(.75+.3*sin(2*a+z[3]))
    full=np.clip(sin(pi*(.03+.94*t)),0,1)**.62;off=.10+size*full*(1+.10*sin(2*a+z[1]))+.17*fold*(.55+.45*full)*np.minimum(1,8*t*(1-t)+.35);off=off*(1-inner*np.maximum(0,-side*sin(a))**1.5)
    r=[np.interp(y,ARM[:,0],ARM[:,i]) for i in (1,2)];p=np.stack(np.broadcast_arrays(cx+(r[0]+off)*around(sin(a)),y,-(r[1]+off)*around(cos(a))),-1);m=grid(p,True)
    m.vertices[:,4]=np.clip(.55+.22*fold+.16*full-.18*(1-full),.05,.97).ravel();yield mat,m
def cloth_cuff(side,y0,layers,mat,lining,seed=0,n=49,lean=.2):
    """Gathered satin ruffle with a lining. layers: (length, flare, folds). A negative length stands up."""
    cx=5.95*side;a=np.linspace(0,TAU,n)[None];rng=np.random.default_rng(seed);t=np.linspace(0,1,6)[:,None];rx,rz=[np.interp(y0,ARM[:,0],ARM[:,i])+.12 for i in (1,2)]
    for k,(length,flare,count) in enumerate(layers):
        z=rng.uniform(0,TAU,4);ph=count*a+1.2*sin(2*a+z[0])+.7*sin(3*a+z[1]);fold=pleat(ph)*(.75+.3*sin(2*a+z[2]));hang=1-lean*cos(a)+.12*sin(3*a+z[3])
        off=(.03+.05*k+flare*(.15*t+.85*t**1.4)*(1+.30*fold))*(1-.42*np.maximum(0,-side*sin(a)));y=y0+length*t*hang-.12*t*fold
        p=np.stack(np.broadcast_arrays(cx+(rx+off)*around(sin(a)),y,-(rz+off)*around(cos(a))),-1);v=np.clip(.46+.30*t+.20*fold*(.4+.6*t),.05,.97);m=grid(p,True,length<0);m.vertices[:,4]=v.ravel();yield mat,m
        q=np.stack(np.broadcast_arrays(cx+(rx+off-.05-.03*t)*around(sin(a)),y-.03*np.sign(length),-(rz+off-.05-.03*t)*around(cos(a))),-1);m=grid(q[:,::2],True,length>0);m.vertices[:,4]=np.clip(.62-.15*(fold*np.ones_like(t))[:,::2],0,1).ravel();yield lining,m
def fitted(side,rows,off,mat,n=28,v=None):
    """Smooth sleeve on the arm profile. off: a number or a function of height."""
    cx=5.95*side;y=np.asarray(rows,float)[:,None];a=np.linspace(0,TAU,n+1)[None];o=off(y) if callable(off) else off
    r=[np.interp(np.minimum(y,11.98),ARM[:,0],ARM[:,i])+o for i in (1,2)];p=np.stack(np.broadcast_arrays(cx+r[0]*around(sin(a)),y,-r[1]*around(cos(a))),-1);m=grid(p,True)
    m.vertices[:,4]=np.clip(np.repeat(np.linspace(.62,.50,len(p)) if v is None else v,n+1),0,1);return mat,m
def glove(side,start,mat='glove',edge=True):
    """Short fitted glove. Small creases gather at the wrist."""
    s=side;cx=5.95*s;y=np.r_[start,np.linspace(start+.08,11.4,26),11.6,11.75,11.88,11.95,12.03];a=np.linspace(0,TAU,29)[None];r=np.stack([np.interp(np.minimum(y,11.98),ARM[:,0],ARM[:,i]) for i in (1,2)],1)[:,:,None]
    crease=(.050*bell(y-9.25,.75)+.010*(y<11))[:,None]*(cos(6.3*y[:,None]+.9*sin(a+.6)+.8*sin(2*a))+.35*cos(11*y[:,None]-1.6*sin(a)));off=(.085-.04*ease((y-11.5)/.5))[:,None]+crease
    yield mat,grid(put([cx+(r[:,0]+off)*around(sin(a)),y[:,None],-(r[:,1]+off)*around(cos(a))],2),True);yield mat,thumb(s,cx,.05)
    if edge:
        q=np.linspace(0,TAU,29);rx,rz=[np.interp(start,ARM[:,0],ARM[:,i])+.07 for i in (1,2)];yield mat,tube(put([cx+rx*around(sin(q)),start+0*q,-rz*around(cos(q))],1),.05,5,closed=True)
def cuff(side,y0,layers,mat,lining,seed=0,n=55,lean=.35,accent=None):
    """Gathered lace at the elbow or wrist. layers: (length, flare, folds). It hangs longer behind the arm and has a cloth inside."""
    cx=5.95*side;a=np.linspace(0,TAU,n);rng=np.random.default_rng(seed);rx,rz=[np.interp(y0,ARM[:,0],ARM[:,i])+.14 for i in (1,2)]
    for k,(length,flare,count) in enumerate(layers):
        z=rng.uniform(0,TAU,4);t=np.linspace(0,1,6)[:,None];ph=count*a+1.1*sin(2*a+z[0])+.6*sin(3*a+z[1]);fold=(pleat(ph)*(.75+.3*sin(2*a+z[2])))[None];hang=1+lean*(-cos(a))[None]*.5+lean*.5*side*sin(a)[None]*side
        off=flare*t**.8*(1+.05*k)+.30*flare*t**.9*fold+.05*k;y=y0-.18*k+length*t*hang-.10*t*fold
        inner=np.maximum(0,-side*sin(a))[None];off=off*(1-.45*inner)
        p=np.stack([cx+(rx+off)*around(sin(a)),y,-(rz+off)*around(cos(a))],-1)
        m=grid(p,True);m.vertices[:,3]=np.tile(np.linspace(0,1,n)*3%1.0001,6).clip(0,1);m.vertices[:,4]=np.repeat(np.linspace(0,1,6),n)
        # Three whole repeats go round. Each is its own strip, so no motif is squeezed at the join.
        w=(n-1)//3
        for i in range(3):q=grid(p[:,i*w:(i+1)*w+1]);q.vertices[:,3]=np.tile(np.linspace(0,1,w+1),6);q.vertices[:,4]=np.repeat(np.linspace(0,1,6),w+1);q.vertices[:,5:]=m.vertices[:,5:].reshape(6,n,3)[:,i*w:(i+1)*w+1].reshape(-1,3);yield mat,q
        if k==0 and lining:
            c=np.stack([cx+(rx+off*.86-.05)*around(sin(a)),y0+(y-y0)*.86,-(rz+off*.86-.05)*around(cos(a))],-1)[:, ::2];q=grid(c,True,True);q.vertices[:,4]=.55+.12*np.tile(fold[0][::2],6);yield lining,q
def wrap(mat,edge,room=0,drop=0,lining=None,bows=None):
    """Light open stole. It rests off the shoulders, crosses the upper arms and ends in two points in front.

    The runtime ties everything beyond the shoulder to the arm, so it follows the fan and the dress lift. room: space over the sleeve."""
    R=room;D=drop
    rows=[[[1.95,4.9+D,-3.62],[2.95,3.6,-3.36],[4.35,2.35,-2.72],[6.25+R*.7,1.72,-1.72-R*.6],[7.45+R,1.62,0],[6.35+R*.7,1.66,1.72+R*.6],[4.30,1.85,2.62],[2.2,2.15,2.92],[0,2.30,2.98]],
          [[2.10,5.6+D,-3.72],[3.05,4.45,-3.55],[4.50,3.25,-3.00],[6.50+R*.7,2.75,-1.98-R*.7],[7.85+R,2.70,0],[6.60+R*.7,2.72,1.98+R*.7],[4.45,2.80,2.92],[2.3,3.05,3.18],[0,3.20,3.26]],
          [[2.25,6.4+D,-3.78],[3.20,5.45,-3.70],[4.70,4.35,-3.25],[6.70+R*.7,3.95,-2.20-R*.7],[8.15+R,3.95,0],[6.80+R*.7,3.92,2.20+R*.7],[4.60,3.95,3.18],[2.4,4.15,3.46],[0,4.35,3.56]],
          [[2.45,7.3+D,-3.86],[3.40,6.5,-3.84],[4.90,5.45,-3.45],[6.85+R*.7,5.05,-2.38-R*.7],[8.35+R,5.10,0],[6.95+R*.7,5.00,2.38+R*.7],[4.75,5.00,3.40],[2.5,5.20,3.74],[0,5.45,3.86]]]
    n=61;guide=np.array([path(r,n) for r in rows]);p=np.stack([path(c,10) for c in guide.transpose(1,0,2)],1);u=np.linspace(0,1,n)[None];t=np.linspace(0,1,10)[:,None]
    fold=(.05+.13*t)*sin(TAU*9*u+.6*sin(TAU*2*u)+.5*t);p[...,0]+=fold*sin(pi*u);p[...,2]-=fold*cos(pi*u);p[...,1]+=.06*sin(TAU*5*u)*t
    for s in (-1,1):
        q=p*[s,1,1]
        for i in range(3):
            c=slice(20*i,20*i+21);m=grid(q[:,c],reverse=s<0);m.vertices[:,3]=np.tile(np.linspace(0,1,21),10);m.vertices[:,4]=np.repeat(np.linspace(0,1,10),21);yield mat,m
            if lining:
                m=grid((p-unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))*-.05)[:,c]*[s,1,1],reverse=s>0);m.vertices[:,4]=.6;yield lining,m
        yield edge,tube(q[0],.05,5);yield edge,tube(q[:,0],.045,4)

def fan(leafmat='fan',rib='metal',guard=None):
    """Sixteen curved pleats between slim ribs. The outer guards are rounded."""
    for i in range(16):
        u,t=np.meshgrid(np.linspace(0,1,6),np.linspace(0,1,6));a=-1+(i+u)/8;m=grid(put([a,-(1.78+t*(3.30+.13*sin(pi*u))),-.095*cos(u*TAU)],2),reverse=True);m.vertices[:,3]=(a.ravel()+1)*.5;yield leafmat,m
    def bar(a,z,rows):return uv(grid([[[a-w,-h,z],[a+w,-h,z]] for h,w in rows],reverse=True),None,(.485,.505))
    for a in np.linspace(-1,1,17):yield rib,bar(a,-.108,((.02,.018),(.50,.026),(.95,.034),(1.25,.018),(1.55,.028),(1.90,.010),(3.4,.0055),(4.95,.004)))
    for a in (-1,1):yield guard or rib,bar(a,-.116,((.01,.026),(.7,.036),(1.7,.025),(3.4,.018),(4.95,.016),(5.16,.005)))
def handle(body='metal',stone='gem',tassel='cloth'):
    yield body,lathe([[-.22,.04,.04],[0,.25,.22],[.32,.13,.11],[1.2,.10,.10],[1.40,.17,.15],[1.56,.02,.02]],12);yield stone,orb([0,.02,-.19],[.17,.17,.12],10,6,True)
    yield tassel,uv(tube([[0,1.5,0],[.06,1.9,.02],[0,2.45,.03]],[.05,.075,.03],6),None,(.45,.65));yield drop([0,2.62,.03],.17,stone)
def shoes(main,trim,stone):
    for m,p in boot():yield dict(deep=main,ivory=main,silver=trim,ice=stone)[m],p
