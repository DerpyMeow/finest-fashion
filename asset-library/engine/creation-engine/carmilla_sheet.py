"""Pictures of Carmilla's design without the game. python carmilla_sheet.py WHAT OUT.png [game|studio]

WHAT: form (her body in a plain suit), face (three views of the head), front, back, side, quarter, bust, train"""
import sys,time
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent;sys.path[:0]=[str(here),str(here.parent/'compatibility-engine')]
from sketch import View,draw,save
from generators.carmilla import form,head,measures as M
from generators.materials import rgb
def plain(c):return np.array([[[*rgb(c),255]]]).astype('uint8')
def cloths(shut=False):return dict(face=head.paint(shut=shut),skin=plain(head.SKIN),lash=plain('#170a10'),nail=plain('#5e0f1b'),suit=plain('#2a2126'))
def person(suit=True,pose=True):
    out=list(form.body())+list(head.head())
    if suit:out+=list(form.fitted())
    for s in(-1,1):
        limb=[('skin',form.sheet(form.arm(s),.5,closed=True)),*form.hand(s)];out+=[(n,form.bend(m,s)) if pose else (n,m) for n,m in limb]
        if suit:out+=[('suit',form.leg(s)),('suit',form.foot(s))]
    return out
def place(parts,tex):return [(tex[n],m.vertices,m.faces) for n,m in parts]
def main():
    what,file=sys.argv[1:3];light=sys.argv[3] if len(sys.argv)>3 else 'studio';t=time.time();tex=cloths('shut' in what);mid=(0,M.CROWN+12*M.CM,0)
    P=place(person(),tex)
    if what.startswith('face'):img=draw(P,[View(y,p,mid,60,5.6) for y,p in((0,0),(38,3),(90,0))],620,760,light)
    elif what=='form':img=draw(P,[View(y,3,(0,9.6,0),90,20.) for y in(0,35,90,180)],430,1000,light,floor=24.)
    elif what=='hand':img=draw(P,[View(y,3,(4.0,11.6,-1.),60,5.) for y in(20,90,250)],500,600,light)
    save(file,img);print(file,f'{time.time()-t:.1f} s',sum(len(f) for _,_,f in P),'quads')
if __name__=='__main__':main()
