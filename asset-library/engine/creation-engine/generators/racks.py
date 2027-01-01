"""The gowns on the racks of the salon: a light copy of every outfit, taken from its finished meshes.

A copy keeps the outline by angle and height, and one small picture of what the outside looks like. It has about a thousand quads
where the outfit itself has forty thousand, and it is still recognized at once. The salon hangs it up, stands it on a dress form or
lays it over the arm of the stylist."""
import hashlib,io,os,struct,tempfile,zlib
import numpy as np
from pathlib import Path
from .core import TAU,unit
from .materials import encoded
HERE=Path(__file__).parent
CELL,COLS,ROWS=256,4,11
SIDES,LEVELS,ARM,JOINTS=40,30,12,9
Y0,Y1=.0,23.6
PX=.9375/16

def picture(b):
    """Opens a PNG of eight bits. Only what the files of this project use."""
    w,h,_,kind=struct.unpack('>IIBB',b[16:26]);n={2:3,6:4}[kind];pos=8;data=b''
    while pos<len(b):
        size,tag=struct.unpack('>I4s',b[pos:pos+8])
        if tag==b'IDAT':data+=b[pos+8:pos+8+size]
        pos+=12+size
    raw=np.frombuffer(zlib.decompress(data),np.uint8).reshape(h,w*n+1);mode=raw[:,0];out=np.zeros((h,w,n),np.uint8);up=np.zeros((w,n),np.uint8)
    for i in range(h):
        row=raw[i,1:].reshape(w,n)
        if mode[i]==0:up=row
        elif mode[i]==1:up=np.cumsum(row,0,dtype=np.uint8)
        elif mode[i]==2:up=row+up
        else:
            r=row.astype(int).tolist();u=up.astype(int).tolist();q=[0]*n;c=[0]*n;line=[]
            for x in range(w):
                a=u[x];s=r[x];new=[]
                for k in range(n):
                    if mode[i]==3:g=(q[k]+a[k])>>1
                    else:
                        p=q[k]+a[k]-c[k];d1,d2,d3=abs(p-q[k]),abs(p-a[k]),abs(p-c[k]);g=q[k] if d1<=d2 and d1<=d3 else a[k] if d2<=d3 else c[k]
                    new.append((s[k]+g)&255)
                line.append(new);q=new;c=a
            up=np.array(line,np.uint8)
        out[i]=up
    return out if n==4 else np.dstack((out,np.full((h,w),255,np.uint8)))
def panels(data):
    """Slot and mesh of everything an outfit shows by default, in model pixels."""
    magic,_,defaults,_,n=struct.unpack_from('>4sIBBH',data);pos=12;assert magic==b'RW01'
    for _ in range(n):
        slot,on,off,_=struct.unpack_from('>BBBB',data,pos);v,f=struct.unpack_from('>ii',data,pos+32);pos+=40
        p=np.frombuffer(data,'>f4',v*8,pos).reshape(-1,8).astype(float);pos+=v*32;q=np.frombuffer(data,'>u2',f*4,pos).reshape(-1,4).astype(int);pos+=f*8
        if defaults&on==on and not defaults&off:p[:,:3]*=16;yield slot&63,p,q
def raster(meshes,sheet,turn,wide,high,y0,y1,axis=0.):
    """Outermost radius and color by angle and height round an upright axis."""
    far=np.zeros(wide*high);col=np.zeros((wide*high,3));th,tw=sheet.shape[:2]
    for p,q in meshes:
        c=p[q];size=np.maximum(np.linalg.norm(c[:,1,:3]-c[:,0,:3],axis=1),np.linalg.norm(c[:,2,:3]-c[:,1,:3],axis=1))
        for lo,hi,s in ((0,.35,3),(.35,.9,7),(.9,2.,14),(2.,99,30)):
            g=c[(size>=lo)&(size<hi)]
            if not len(g):continue
            t=(np.arange(s)+.5)/s
            for a in t:
                for b in t:
                    x=(g[:,0]*(1-a)+g[:,1]*a)*(1-b)+(g[:,3]*(1-a)+g[:,2]*a)*b;X,Z=x[:,0]-axis,x[:,2];r=np.hypot(X,Z);i=((x[:,1]-y0)/(y1-y0)*high).astype(int);j=(np.arctan2(X,-Z)/TAU*wide+wide/2).astype(int)%wide
                    tex=sheet[np.clip((x[:,4]*th).astype(int),0,th-1),np.clip((x[:,3]*tw).astype(int),0,tw-1)];ok=(i>=0)&(i<high)&(tex[:,3]>110);k=i[ok]*wide+j[ok];r=r[ok];o=np.argsort(r);k=k[o];r=r[o];C=tex[ok][o,:3]
                    best=r>far[k];far[k[best]]=r[best];col[k[best]]=C[best]
    far=far.reshape(high,wide);col=col.reshape(high,wide,3)
    # Small holes take the color beside them.
    for _ in range(80):
        gap=far<=0
        if not gap.any():break
        total=np.zeros_like(far);w=np.zeros_like(far);cs=np.zeros_like(col)
        for d,ax in ((1,1),(-1,1),(1,0),(-1,0)):
            f=np.roll(far,d,ax)
            if ax==0:f[0 if d>0 else -1]=0
            m=f>0;total+=f*m;w+=m;cs+=np.roll(col,d,ax)*m[...,None]
        fill=gap&(w>0);far[fill]=(total/np.maximum(w,1))[fill];col[fill]=(cs/np.maximum(w,1)[...,None])[fill]
    return far,col
def shaded(far,col,scale):
    """Folds are painted in, since the light copy is too coarse to bend the light itself."""
    soft=far.copy()
    for _ in range(14):soft=(np.roll(soft,2,1)+np.roll(soft,-2,1)+2*soft)/4
    dx=np.roll(far,-1,1)-np.roll(far,1,1);k=1+np.clip((far-soft)*.42,-.42,.24)-np.clip(dx*scale,-.16,.16);return np.clip(col*k[...,None],0,255)
def smaller(far,rows,cols):
    h,w=far.shape;y=np.linspace(0,h-1,rows).astype(int);x=(np.linspace(0,1,cols)*w).astype(int)
    q=far.copy()
    for _ in range(3):q=(np.roll(q,1,1)+np.roll(q,-1,1)+2*q)/4
    return np.stack([np.mean([q[np.clip(i+d,0,h-1)] for d in (-2,-1,0,1,2)],0) for i in y])[:,x%w]
def copy(meshes,sheet):
    """Radii of body and sleeves and the picture of one outfit."""
    body=[m[1:] for m in meshes if m[0] in(2,5,8,13,14,15)];arms=[[m[1:] for m in meshes if m[0]==s] for s in(3,4)]
    pic=np.zeros((CELL,CELL,3));f,c=raster(body,sheet,0,CELL,192,Y0,Y1);pic[:192]=shaded(f,c,.10);radii=[smaller(f,LEVELS,SIDES+1)]
    for k,a in enumerate(arms):
        if not a:radii.append(np.zeros((JOINTS,ARM+1)));continue
        f,c=raster(a,sheet,0,128,64,.3,9.4,5.95*(1-2*k));f=np.minimum(f,3.4);pic[192:,k*128:(k+1)*128]=shaded(f,c,.10);radii.append(smaller(f,JOINTS,ARM+1))
    return radii,pic.astype(np.uint8)
def classic(name):
    import foundation
    from . import renewal
    parts=foundation.slots('vespers' if name=='violet' else 'crimson',(foundation.RESOURCES/(('vespers' if name=='violet' else 'crimson')+'.bin')).read_bytes());use={2:2,3:3,4:4,5:5,8:8} if name=='violet' else {2:2,9:3,10:4,5:5,8:8}
    out=[(to,np.asarray(parts[k][0],float)*[16,16,16,1,1,1,1,1],np.asarray(parts[k][1],int)) for k,to in use.items()]
    out+=[(bone,m.vertices,m.faces) for n,_,bone,on,_,m in renewal.panels() if n.startswith(name) and not on]
    return out,picture((foundation.RESOURCES/'textures'/(('vespers' if name=='violet' else 'crimson')+'.png')).read_bytes())
def kept_at(name,data,png,folder):
    # The two oldest gowns are read from the baseline and dressed by renewal.py. Everything that has a say in it counts.
    import foundation,shelf
    made=(shelf.code(HERE/'racks.py')+''.join(shelf.content(f) for f in sorted(foundation.RESOURCES.rglob('*')) if f.is_file())).encode();src=made+name.encode()+(data or b'')+(png or b'');return made,folder/(hashlib.sha256(src).hexdigest()[:24]+'.npz')
def job(a):
    name,data,png,folder=a;kept=kept_at(*a)[1]
    if kept.is_file():
        with np.load(kept) as z:return name,[z['a'],z['b'],z['c']],z['p']
    m,sheet=classic(name) if data is None else (list(panels(data)),picture(png));r,p=copy(m,sheet);t=kept.with_suffix('.new.npz');np.savez(t,a=r[0],b=r[1],c=r[2],p=p);os.replace(t,kept);return name,r,p

# ---------------------------------------------------------------------- hanging them up
GENERIC=np.interp(np.linspace(Y0,Y1,LEVELS),[0,1.2,3,8.8,9.8,12,16,20,23.6],[2.2,3.6,3.7,2.9,3.4,5.6,8.2,10,11.2])
def shape(radii,mode):
    """Points [metres], normals and picture places of one garment round its own hook. mode: rail, front or form."""
    sheets=[];a=np.linspace(0,TAU,SIDES+1)-np.pi;y=np.linspace(Y0,Y1,LEVELS);r=radii[0].copy();free=np.clip((y-9.6)/14,0,1)[:,None]
    # A gown without its wearer falls together. The hips sink in and the hem hangs in long soft folds.
    if mode!='form':r=r*(1-.36*np.clip((y-9.)/3.,0,1)[:,None])+.55*free*np.cos(a*9)[None]
    x=r*np.sin(a);z=-r*np.cos(a);z=z*{'rail':.235,'front':.38,'form':.96}[mode];x=x*{'rail':.80,'front':.78,'form':.96}[mode]
    sheets.append((np.stack((x,np.broadcast_to(y[:,None],x.shape),z),2),(0,0,1,.75)))
    b=np.linspace(0,TAU,ARM+1)-np.pi;h=np.linspace(.3,9.4,JOINTS);t=((h-.3)/9.1)[:,None]
    for k,s in enumerate((1,-1)):
        r=radii[1+k]
        if not r.any():continue
        x=r*np.sin(b);z=-r*np.cos(b)
        if mode=='form':X=s*5.35+x*.9;Z=z*.9
        else:X=s*(4.0-.4*t)*.92+x*.62;Z=z*{'rail':.33,'front':.5}[mode]+.4
        sheets.append((np.stack((X,np.broadcast_to(h[:,None],x.shape)+.35,Z),2),(k*.5,.75,(k+1)*.5,1)))
    P=[];N=[];T=[];Q=[];n0=0
    for p,(u0,v0,u1,v1) in sheets:
        p=p*[PX,-PX,-PX];rows,cols=p.shape[:2];n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0))+1e-12);n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1]);c=p.mean(1,keepdims=True)
        if (n*(p-c)).sum()<0:n=-n
        e=.6/CELL;u,v=np.meshgrid(np.linspace(u0+e,u1-e,cols),np.linspace(v0+e,v1-e,rows));g=np.arange(rows*cols).reshape(rows,cols)[:-1,:-1].ravel();q=np.stack((g,g+cols,g+cols+1,g+1),1)+n0
        P.append(p.reshape(-1,3));N.append(n.reshape(-1,3));T.append(np.stack((u,v),2).reshape(-1,2));Q.append(q);n0+=rows*cols
    return np.concatenate(P),np.concatenate(N),np.concatenate(T),np.concatenate(Q)
def generic():return [np.repeat(GENERIC[:,None],SIDES+1,1),np.full((JOINTS,ARM+1),1.25),np.full((JOINTS,ARM+1),1.25)]
def filler(k):
    """A plain robe for a hook that is still free, in one of a few quiet colors."""
    g=np.random.default_rng(k);c=np.array([(118,84,92),(96,104,122),(134,120,98),(92,100,84),(120,96,112),(150,136,120)][k%6],float);u=np.linspace(0,TAU,CELL)[None];v=np.linspace(0,1,192)[:,None];f=np.cos(u*int(g.integers(9,15))+g.uniform(0,6))*(.25+.75*np.clip((v-.35)*3,0,1))
    pic=np.zeros((CELL,CELL,3));pic[:192]=c*(1+.20*f)[...,None]*(1-.3*np.exp(-((v-.41)/.016)**2))[...,None];pic[192:]=c*(.92+.12*np.cos(np.linspace(0,TAU*8,CELL)))[None,:,None];return generic(),np.clip(pic,0,255).astype(np.uint8)
def files(content,places,light):
    """racks.bin and racks.png. places: (x, top, z, degrees, mode, prop) of the hooks, light: what falls on a plain garment there.
    content: mesh file and picture of every outfit, or the light copy that assemble.py has made of it already."""
    from concurrent.futures import ProcessPoolExecutor
    folder=Path(tempfile.gettempdir())/'finest-fashion-racks';folder.mkdir(exist_ok=True)
    todo=[(n,None,None,folder) for n in('violet','crimson')]+[(n,*c[:2],folder) for n,c in content.items() if isinstance(c,tuple)]
    if all(kept_at(*a)[1].is_file() for a in todo):made=dict((n,(r,p)) for n,r,p in map(job,todo))
    else:
        with ProcessPoolExecutor(6) as pool:made=dict((n,(r,p)) for n,r,p in pool.map(job,todo))
    for n,c in content.items():
        if not isinstance(c,tuple):
            with np.load(io.BytesIO(c.bytes())) as z:made[n]=[z['a'],z['b'],z['c']],z['p']
    got=[(n,*made[n]) for n in('violet','crimson',*content) if n!='obsidian']
    if len(got)>len(places):raise ValueError('More outfits than hooks in the salon')
    names=[n for n,_,_ in got];sheet=np.zeros((ROWS*CELL,COLS*CELL,3),np.uint8);points=[];quads=[];head=[];count=0
    # Hooks that are still free carry a second piece of a gown that hangs elsewhere in the room. They have no name, so only the first one leaves the rail when it is worn.
    second=['winter','sapphire','celestial','rose','reverie','burgundy','couturiere','rosempress','empress','porcelain'];known={n:k for k,n in enumerate(names)};second=[known[n] for n in second if n in known]
    for i,(x,top,z,deg,mode,prop) in enumerate(places):
        k=i-len(got);r,p=got[i][1:] if k<0 else got[second[k]][1:] if k<len(second) else filler(i);sheet[i//COLS*CELL:i//COLS*CELL+CELL,i%COLS*CELL:i%COLS*CELL+CELL]=p;P,N,T,Q=shape(r,mode);full=len(shape(generic(),mode)[0]);L=light[i][:len(P)] if len(P)<=full else np.resize(light[i],(len(P),4))
        a=np.radians(deg);R=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]);P=P@R.T+[x,top,z];N=N@R.T;v=np.zeros(len(P),np.dtype([('p','<f4',3),('c','u1',4),('t','<f4',2),('m','<i2',2),('n','i1',4)]))
        v['p']=P;v['t']=(T+[i%COLS,i//COLS])/[COLS,ROWS];v['m'][:,0]=26+32*4;v['n'][:,:3]=np.rint(N*127);v['c']=L;points.append(v.tobytes());quads.append((Q+count).astype('<i4').tobytes());head.append((names[i] if i<len(got) else '',len(Q),x,top,z,deg,prop));count+=len(P)
    b=struct.pack('<4sii',b'FFR2',count,len(head))+b''.join(struct.pack('<24siffffi',n.encode(),q,x,t,z,d,g) for n,q,x,t,z,d,g in head)+b''.join(points)+b''.join(quads)
    return {'racks.bin':b,'racks.png':encoded(np.dstack((sheet,np.full(sheet.shape[:2],255,np.uint8))))}
