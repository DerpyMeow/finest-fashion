"""Shared sculpted hair for Rudbeckia: a complete crown that holds without a hat, and loose lengths that leave from under it."""
import numpy as np
from numpy import sin,cos,pi
from .core import TAU
from .penelope import lock
from .atelier import combed,onhead
from .tailor import recolor,lean,swept,braid,tresses,waved,GOLDEN

def top(mats=('flax','honey'),end=-6.9,lift=.20):
    """Broad locks combed from the brow over the top of the head and down to the back, where a plait or the lengths take over.
    They close the hollow round the crown, so nothing pinned there stands free."""
    for layer,xs,w in ((0,(-3.3,-1.65,0,1.65,3.3),1.18),(1,(-2.5,-.8,.85,2.45),1.02)):
        for i,x in enumerate(xs):
            t=np.linspace(0,1,13);z=-3.0+7.4*np.minimum(1,t/.72);y=-9.2+(end+9.2)*np.clip((t-.55)/.45,0,1)**1.3
            q=onhead(np.stack([x*(.80+.24*sin(pi*t*.8)),y,z],1),((lift+.16*layer)*sin(pi*np.clip(t*.86+.10,0,1))**.5)[:,None])
            yield mats[(i+layer)%len(mats)],lock(q,np.array([.10,.62,.95,1.04,1.06,1.04,1.,.94,.80,.50])*w,20,(1,0,0),.30,.06*sin(2.3*i+layer),7,.42)
def open_scalp():
    """The combed ground without what only a bare updo needs: its own head, the pad under a knot and the hair drawn up from the nape."""
    for m,p in combed():
        v=p.vertices
        if m=='skin' or m=='wine' or len(p.faces)<200 and v[:,2].max()>4.0 and v[:,1].max()>-1.7 or len(p.faces) in (196,270):continue
        yield m,p
def drawn_back():
    """Everything behind the brow for loose hair."""
    yield from recolor(open_scalp(),GOLDEN);yield from lean(swept());yield from top()
def low():
    """Without the locks over the top, for a head under a bonnet."""
    yield from recolor(open_scalp(),GOLDEN);yield from lean(swept())
def crown():
    """Hair drawn back from the face on all sides."""
    yield from drawn_back()
def plaited():
    """The same with one plait from temple to temple, lying in the hair."""
    yield from crown()
    t=np.linspace(-1,1,13);yield from braid(onhead(np.stack([4.45*sin(t*1.75),-6.55-.45*cos(t*pi/2),.3+4.5*cos(t*1.75)],1),.30),.74,('honey','flax','honey'),8,n=80)
def curls():
    """Two tendrils frame the face, a long one and a short one at each side."""
    for s in (-1,1):
        for q,w,m,k in (([[3.55,-6.6,-3.35],[4.05,-5.2,-3.45],[4.10,-3.4,-3.35],[3.95,-1.6,-3.45],[4.10,.2,-3.65],[3.85,1.9+.4*s,-3.80]],.40,'flax',.4),([[3.75,-6.2,-2.5],[4.30,-4.6,-2.55],[4.48,-2.9,-2.45],[4.40,-1.4,-2.65],[4.35,-.1,-2.95]],.34,'honey',2.)):
            yield from waved(np.array(q)*[s,1,1],w,m,.24,1.9,k+s,36,.46,8,(0,0,1))
def waves(long=0.):
    """Loose lengths in three layers that share one wave and turn in at the ends."""
    e=long
    yield from tresses([(x,z,y+e,1.24,0) for x,z,y in ((-4.2,2.2,5.6),(-3.0,3.8,7.4),(-1.5,4.35,8.2),(0,4.5,8.6),(1.5,4.35,8.0),(3.0,3.8,7.2),(4.2,2.2,5.4))],('honey','flax'),.44,6.6,.7)
    yield from tresses([(x,z,y+e,w,2.3) for x,z,y,w in ((-4.7,1.3,6.4,.92),(-3.7,3.3,8.8,1.10),(-2.2,4.3,10.3,1.18),(-.7,4.65,9.2,1.14),(.85,4.65,10.7,1.20),(2.35,4.3,9.5,1.16),(3.75,3.3,8.5,1.06),(4.7,1.3,6.0,.90))],('flax','honey','flax'),.58,6.6,.7,1.6,34)
    yield from tresses([(-1.45,4.75,8.0,.66,3.7),(1.6,4.75,7.6,.62,3.7),(-3.1,4.0,7.0,.54,3.5)],('honey','flax'),.58,6.6,.7,1.9,32)
parts=dict(crown=crown,low=low,top=top,plaited=plaited,curls=curls,waves=waves)
