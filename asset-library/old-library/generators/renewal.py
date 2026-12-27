"""New work sewn onto the two oldest gowns. Their frozen meshes stay as they are; laces, frills, cords and flounces are fitted to them here.

The pieces use the pictures those gowns already have, so every dye of the old cloth reaches the new parts as well."""
import struct,numpy as np
from numpy import sin,cos,pi
from .core import TAU,Mesh,join,tube,unit,grid,orb
from .finish import Relief,laced,facing,level,heading
from .atelier import strip,twosided,bow,frame,jewel,beads
from .couturiere import pleat,uv
from .empress import ease,bell
from .figure import fold

VIOLET='face skin hair hair_light plum brown cream lilac gold pearl gem brownband plumband silver goldband closed'.split()
CRIMSON='fur skin satin satin_light velvet night fringe trim gold pearl gem ribbon silk silk_dark band foil'.split()
def old(name):
    import foundation
    return {k:Mesh(np.asarray(v,float)*[16,16,16,1,1,1,1,1],np.asarray(f,int)) for k,(v,f,_) in foundation.slots(name,(foundation.RESOURCES/(name+'.bin')).read_bytes()).items()}
def gathered(S,y,drop,count,mat,lo=0,hi=1,off=.10,flare=.40,depth=.20,rows=5,base=.58,trim=None,wave=None,seed=0):
    """A flounce set on a line round the skirt. y: a height or a function of the turn."""
    s=np.linspace(0,1,count*6+1)[None];t=np.linspace(0,1,rows)[:,None];a=lo+(hi-lo)*s;y0=y(a) if callable(y) else y+0*a;z=np.random.default_rng(seed).uniform(0,TAU,3);ph=TAU*count*(s+.006*sin(TAU*3*s+z[0]))+.3*t*sin(TAU*4*s+z[1]);f=pleat(ph)*(.8+.25*sin(TAU*5*s+z[2]))
    h=np.minimum(y0+drop*t+.06*f*t,23.70);p=S(a+0*t,h,off+flare*t**1.3+depth*(.5+.5*f)*ease(t/.5));q=p.copy()
    for name,m in twosided(p,mat,np.clip(base+.24*f*(.3+.7*t)-.12*(1-t),.05,.95),.03):yield name,m
    if trim:
        for e in trim[1]:yield trim[0],uv(tube(p[e]+unit(p[e]*[1,0,1])*.03,trim[2],4),None,(.45,.92))
def frilled(S,y,up,count,mat,off=.12,lo=0,hi=1,depth=.12,rows=4,base=.62,tip=None):
    """A small standing frill along a neckline. It leans outwards."""
    s=np.linspace(0,1,count*6+1)[None];t=np.linspace(0,1,rows)[:,None];a=lo+(hi-lo)*s;y0=y(a);f=pleat(TAU*count*s);p=S(a+0*t,y0+0*t,off+.16*t+depth*(.5+.5*f)*t);p[...,1]=y0-up*t
    for name,m in twosided(p,mat,np.clip(base+.22*f*t,.05,.95),.02):yield name,m
    if tip:yield tip,uv(tube(p[-1],.030,4),None,(.5,.95))

def violet():
    m=old('vespers');B=Relief([m[2]],14);K=Relief([m[5],m[8]],2);G=Relief([m[5],m[13],m[14],m[15]],2)
    y=lambda a:np.interp(abs((a+.5)%1-.5),[0,.12,.25,.38,.5],[2.35,1.75,1.05,1.05,1.05])
    yield 'violet_back','bodice',2,0,0,list(laced(B,2.2,9.0,'plum','lilac','gold','gold',(.026,.034),8,'gold',.70,.16,3,.036))
    def bones():
        for s in (-1,1):
            for w0,w1 in ((.115,.075),(.165,.120)):h=np.linspace(1.6,9.1,17);yield 'gold',uv(tube(B(.5+s*np.interp(h,[1.6,9.1],[w0,w1]),h,.07),.034,4),None,(.4,.9))
            # A narrow ruched border stands beside the plastron.
            h=np.linspace(2.3,8.9,61);w=np.interp(h,[2.3,5,8.9],[.112,.090,.060]);f=pleat(TAU*h*2.6);q=np.stack([B(s*(w+d),h,.10+o+.07*f*k) for d,o,k in ((-.012,.02,1),(0,.16,.5),(.012,.02,1))]);yield 'lilac',level(facing(q),.60+.24*np.stack([f,.5+.3*f,f]))
            yield 'pearl',beads(B(s*w[::4],h[::4],.30),23,.060,'pearl')[1]
    yield 'violet_front','bodice',2,0,0,list(bones())
    def hem(S,grand):
        yield from gathered(S,22.05,1.62,46,'plumband',flare=.34,depth=.20,seed=1,base=.60,trim=('gold',(-1,),.045))
        yield from gathered(S,20.95,1.30,52,'lilac',off=.34,flare=.44,depth=.16,seed=2,base=.62,trim=('gold',(0,),.050))
    yield 'violet_flounce','flourish',5,0,1,list(hem(K,0));yield 'violet_flounce','flourish',5,1,0,list(hem(G,1))
def crimson():
    m=old('crimson');B=Relief([m[2]],8);K=Relief([m[5],m[8]],2);G=Relief([m[13],m[14]],2)
    yield 'crimson_back','bodice',2,0,0,list(laced(B,2.6,8.7,'velvet','night','gold','gold',(.020,.030),7,'gold',.72,.06,5,.034))
    def bones():
        for s in (-1,1):
            for w0,w1 in ((.105,.070),(.160,.115)):h=np.linspace(2.7,8.8,15);yield 'gold',uv(tube(B(.5+s*np.interp(h,[2.7,8.8],[w0,w1]),h,.06),.030,4),None,(.4,.9))
        # The chain belt goes on round the back.
        a=np.linspace(.10,.90,41);q=B(a,9.12+.10*abs(sin(TAU*4*a)),.16)
        for i,c in enumerate(q):yield 'gold',orb(c,[.17,.10,.17] if i%2 else [.10,.15,.10],7,5)
        for t in (.25,.5,.75):yield from ((k,g) for k,g in jewel(B(t,9.15,.26),unit(B(t,9.15)*[1,0,1]),.20,'gold','gem'))
    yield 'crimson_seams','bodice',2,0,0,list(bones())
    def hem(S,grand):
        yield from gathered(S,22.25,1.42,50,'satin',flare=.34,depth=.20,seed=4,base=.58,trim=('gold',(-1,),.045))
        yield from gathered(S,lambda a:21.35+.30*abs(sin(TAU*4*a)),1.15,54,'velvet',off=.24,flare=.42,depth=.15,seed=5,base=.60,trim=('gold',(0,),.040))
    yield 'crimson_flounce','flourish',5,0,1,list(hem(K,0));yield 'crimson_flounce','flourish',5,1,0,list(hem(G,1))

def panels():
    for names,make in((VIOLET,violet),(CRIMSON,crimson)):
        for name,slot,bone,on,off,parts in make():
            out=[]
            for mat,m in parts:i=names.index(mat);v=m.vertices.copy();v[:,3:5]=.03+.94*(np.mod(v[:,3:5],1.0001));v[:,3]=(i%4+v[:,3])/4;v[:,4]=(i//4+v[:,4])/4;out.append(Mesh(v,m.faces))
            yield name,slot,bone,on,off,join(out)
def encode():
    """An outfit file of its own and the names and places of its panels."""
    all=list(panels());out=[struct.pack('>4sIBBH',b'RW01',0,0,0,len(all))]
    for name,slot,bone,on,off,m in all:
        v=m.vertices.copy();v[:,:3]/=16;v[:,5:]=unit(v[:,5:]);step=np.array([32768.]*3+[65536.]*2+[1024.]*3);v=np.round(v*step)/step+0.;f=fold(v,m.faces)
        out.append(struct.pack('>BBBB7fii',bone,on,off,0,1,.19,.57,1,.65,0,1,len(v),len(f))+v.astype('>f4').tobytes()+f.astype('>u2').tobytes())
    return b''.join(out),[(s,n) for n,s,*_ in all]
def listing(names):return '\n'.join(['sheet renewal',*(f'p {i} {s} {n}' for i,(s,n) in enumerate(names))])+'\n'
if __name__=='__main__':
    b,n=encode();print(len(b),n)
