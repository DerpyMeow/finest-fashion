"""Finds places where a lower layer of a skirt comes through the one above it, and the dents that lay it closer to the body there.

  layers.py                     every outfit in both forms, the places found
  layers.py OUTFIT --dents DIR  also works out the dents and writes a recipe for every asset that needs them to DIR/ID.json

The dents go into the recipe of the lower asset (asset.py recipe ID FILE), see dented() in creation-engine/asset.py. Nothing is changed by this tool."""
import argparse,json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;LIB=HERE.parents[1];sys.path.insert(0,str(HERE.parent/'creation-engine'))
from asset import dented
NA,NY,Y0,DY=720,150,9.5,.1
# Folds of these gowns are laid through each other on purpose. They were looked at and stay as they are.
WOVEN={'royal','emerald','couturiere','celestial','promenade'}
LOWER={'underskirt':0,'skirt':1,'overskirt':2,'drapery':3}
def splat(v,q,m=12):
    """The farthest cloth in every direction (half a degree) and height (a tenth of a pixel)."""
    H=np.full((NY,NA),-1.);t=(np.arange(m)+.5)/m;P=v[q]
    for A,B,C in((0,1,2),(0,2,3)):
        for u in t:
            w=t[t<=1-u+1e-9];p=(P[:,A][:,None]*(1-u-w)[None,:,None]+P[:,B][:,None]*u+P[:,C][:,None]*w[None,:,None]).reshape(-1,3)
            r=np.hypot(p[:,0],p[:,2]);a=((np.degrees(np.arctan2(p[:,0],-p[:,2]))%360)*2).astype(int)%NA;y=((p[:,1]-Y0)/DY).astype(int);k=(y>=0)&(y<NY);np.maximum.at(H,(y[k],a[k]),r[k])
    return H
def islands(M):
    seen=np.zeros_like(M);out=[]
    for y,x in zip(*np.where(M)):
        if seen[y,x]:continue
        st=[(y,x)];seen[y,x]=1;c=[]
        while st:
            a,b=st.pop();c.append((a,b))
            for d,e in((1,0),(-1,0),(0,1),(0,-1)):
                p,q=a+d,(b+e)%NA
                if 0<=p<NY and M[p,q] and not seen[p,q]:seen[p,q]=1;st.append((p,q))
        out.append(np.array(c))
    return out
def middle(x):
    """Middle and half width of directions given in half degrees, also across the front."""
    b=np.sort(np.unique(x));g=np.diff(np.append(b,b[0]+NA));k=int(g.argmax());lo=b[(k+1)%len(b)];w=NA-g[k];return ((lo+w/2)%NA)/2,w/4
def places(L):
    """L: (asset, panel, points, quads). Yields lower, upper, cells, direction, half width, height, half height and depth.
    A large place is no accident but cloth that was laid that way, and so are the panels of one asset among each other."""
    H=np.array([splat(v,q) for _,_,v,q in L]);top=H.argmax(0)
    for i in range(len(L)):
        for j in range(len(L)):
            both=(H[i]>0)&(H[j]>0)
            if L[i][0]==L[j][0] or both.sum()<300 or (H[j]>H[i])[both].mean()<.8:continue
            over=np.where(both,H[i]-H[j],-9)
            for c in islands((top==i)&(over>0)&(over<1.0)):
                y=c[:,0]*DY+Y0
                if not 6<=len(c)<=300 or y.mean()<10.4:continue
                s=set(map(tuple,c));edge=[top[p,q%NA] for a,b in s for p,q in((a+1,b),(a-1,b),(a,b+1),(a,b-1)) if 0<=p<NY and (p,q%NA) not in s and both[p,q%NA]]
                if not edge or np.mean(np.array(edge)==j)<.6:continue
                a,w=middle(c[:,1]);yield i,j,len(c),a,w,(y.min()+y.max())/2,(y.max()-y.min())/2,float(over[c[:,0],c[:,1]].max())
def uncovered(old,new):
    """Large places where the dents show another cloth than before. A dent at an open edge can press a layer below its own lining, as it did to the front of sapphire in 2.7.1, so each of them needs a look."""
    A,B=(np.array([splat(v,q) for _,_,v,q in L]) for L in (old,new));was,now=A.argmax(0),B.argmax(0)
    for c in islands((was!=now)&(A.max(0)>0)&(B.max(0)>0)):
        if len(c)<45:continue
        y,x=c[len(c)//2];yield was[y,x],now[y,x],len(c),middle(c[:,1])[0],c[:,0].mean()*DY+Y0
def outfits():
    out={}
    for f in sorted((LIB/'asset-storage/lower-body').glob('*/*/*.json')):
        d=json.loads(f.read_text(encoding='utf8'))
        if d.get('type') in LOWER and (f.parent/'reproduce/recipe.json').is_file():
            grand=any(p['name'].endswith('_grand') for p in d['panels']);r=json.loads((f.parent/'reproduce/recipe.json').read_text(encoding='utf8'))
            out.setdefault((r.get('outfit') or d['name'],'grand' if grand else 'day'),[]).append((LOWER[d['type']],d['id'],f))
    return out
def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);p.add_argument('outfit',nargs='?');p.add_argument('--dents',type=Path);o=p.parse_args();total=0
    for (name,form),L in outfits().items():
        if o.outfit and o.outfit.lower() not in str(name).lower():continue
        P=[]
        for _,i,f in sorted(L):
            z=np.load(f.with_suffix('.npz'));P+=[(i,n[:-9],z[n][:,:3].astype(float),z[n[:-9]+'.faces'].astype(int)) for n in z.files if n.endswith('.vertices')]
        if len(P)<2 or name in WOVEN:continue
        new={};rest=P;found=list(places(P));seen=found
        for i,j,n,a,w,y,h,d in found:print(f'{name}, {form}: {P[i][0]} {P[i][1]} through {P[j][0]} {P[j][1]}, {a:.0f} degrees, height {y:.1f}, {n} cells, {d:.2f} px')
        total+=sum(x[2] for x in found)
        for _ in range(8 if o.dents else 0):
            if not seen:break
            for i,j,n,a,w,y,h,d in seen:
                l=new.setdefault(P[i][0],{}).setdefault(P[i][1],[]);b=[round(float(x),2) for x in(a,y,w+3.5,h+.6,d+.10)]
                old=next((x for x in l if abs((x[0]-b[0]+180)%360-180)<x[2] and abs(x[1]-b[1])<x[3]),None)
                if old:old[4]=round(old[4]+d+.06,2);old[2]=max(old[2],b[2]);old[3]=max(old[3],b[3])
                else:l.append(b)
            rest=[(i,n,dented(v,new.get(i,{}).get(n,[])),q) for i,n,v,q in P];seen=list(places(rest))
        if o.dents and new:
            print(f'   after the dents: {sum(x[2] for x in seen)} cells left, deepest {max(x[4] for v in new.values() for l in v.values() for x in l):.2f} px')
            for i,j,n,a,y in uncovered(P,rest):print(f'   look here: {P[j][0]} {P[j][1]} shows instead of {P[i][0]} {P[i][1]}, {a:.0f} degrees, height {y:.1f}, {n} cells')
            o.dents.mkdir(parents=True,exist_ok=True)
            for i,d in new.items():
                f=next(f for _,k,f in L if k==i);r=json.loads((f.parent/'reproduce/recipe.json').read_text(encoding='utf8'))
                for n,l in d.items():r.setdefault('dents',{}).setdefault(n,[]).extend(l)
                (o.dents/(i+'.json')).write_text(json.dumps(r,indent=1,ensure_ascii=False),encoding='utf8',newline='\n')
    print(total,'cells of a lower layer lie above the one that should cover it')
if __name__=='__main__':main()
