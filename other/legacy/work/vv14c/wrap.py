from pathlib import Path
exec(Path('crimson.py').read_text().split('def lathe(')[0])
# closed velvet roll from one hem round the shoulders to the opposite hem
# location, half width and depth, elbow following, free sway, rear contact
controls=np.array([
 [0,7.57,2.93,1.54,.48,0,0,1],
 [2.85,7.24,2.81,1.50,.52,.014,0,.98],
 [4.62,6.58,2.47,1.50,.65,.20,0,.72],
 [6.50,5.86,2.21,1.43,.81,.66,0,.36],
 [7.81,5.49,1.25,1.46,.91,.96,0,.07],
 [8.12,5.47,-.55,1.70,1.01,1,0,0],
 [7.86,5.51,-2.38,1.93,1.17,.97,0,0],
 [6.91,5.90,-3.91,2.09,1.32,.91,.01,0],
 [5.56,6.81,-4.88,1.95,1.23,.82,.03,0],
 [4.86,8.18,-4.96,1.59,.93,.63,.09,0],
 [4.89,9.67,-4.69,1.49,.88,.48,.22,0],
 [5.70,11.51,-4.38,1.72,1.01,.29,.42,0],
 [6.97,13.41,-3.96,1.95,1.22,.15,.65,0],
 [7.99,15.17,-3.71,1.89,1.15,.04,.84,0],
 [8.34,16.41,-3.77,1.47,.93,0,.94,0],
 [8.33,17.18,-3.67,.88,.64,0,.99,0],
 [8.30,17.47,-3.63,.36,.30,0,1,0],
 [8.28,17.52,-3.61,.008,.008,0,1,0]])
t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(controls[:,:3],axis=0),axis=1))]
path=CubicSpline(t,controls[:,:3],bc_type=((1,[1,0,0]),(1,[-.12,.98,.1])))
props=PchipInterpolator(t,controls[:,3:])
samples=np.interp(np.linspace(0,len(t)-1,76),np.arange(len(t)),t)
rows=[];weights=[];u=np.array([0,1.,0])
for j,dist in enumerate(samples):
 cen=path(dist);tan=unit(path(dist,1))
 u=unit(u-tan*np.dot(u,tan));v=np.cross(tan,u)
 w,h,anchor,free,back=props(dist)
 # align folds with the hanging ends
 if j%5==0:print(j,cen.round(1),u.round(2),v.round(2))
 a=np.linspace(0,2*pi,33)
 ph=.63*sin(.55*dist)+.80*free
 relief=1+.069*np.cos(5*a+ph)+.038*np.sin(8*a+.72*dist)+.034*np.cos(3*a-.39*dist)-.087*np.exp(-((np.cos(a*3+ph*.74)+1)/.15)**2)
 row=cen+u[None,:]*(w*np.cos(a)*relief)[:,None]+v[None,:]*(h*np.sin(a)*relief)[:,None]
 # Lay the soft inner return on the outer elbow rather than through the sleeve
 fit=np.clip((j-10)/6,0,1)*np.clip((33-j)/7,0,1)
 row[:,0]+=fit*np.maximum(0,7.55-row[:,0])*.86
 # A broad, pleated pelt opens below the wrist and turns softly at the tips
 blend=np.clip((j-38)/15,0,1)
 row[:,0]+=blend*(.22*(row[:,0]-cen[0])-.55*np.sin(free*3.1))
 row[:,1]+=blend*(1.64*free+.27*np.sin(3*a+.30*dist)*min(1,w))
 row[:,2]-=blend*(.44+.14*np.sin(3*a-.47*dist))
 # Lush outer roll, concave waist, and flared panels with a scalloped fall.
 sleeve=np.exp(-((j-28)/8)**2)
 tail=np.clip((j-40)/11,0,1)
 waist=np.exp(-((j-40)/4)**2)
 depth=row[:,2]-cen[2]
 roll=(row[:,0]-cen[0])
 row[:,0]+=(.24*sleeve+.135*tail)*roll-.17*tail+.32*sleeve-.38*waist
 row[:,1]+=.18*sleeve*(row[:,1]-cen[1])+tail*(.43*np.cos(3*a-.18*dist)*min(1,w)+.32*free)
 row[:,2]+=np.minimum(depth,0)*(.38*sleeve+.28*tail)-.31*tail-.32*waist
 row[:,2]-=tail*.29*(1+np.cos(4*a+.3*dist))*np.maximum(0,np.sin(a))
 rows.append(row);weights.append(np.tile([anchor,free,back],(len(a),1)))
rows=np.array(rows);weights=np.array(weights)
# join at center back without a hard edge
other=rows[:0:-1]*[-1,1,1];other[:, :,1]-=.34*weights[:0:-1,:,1]
other[:,:,0]+=.22*weights[:0:-1,:,1]
surface=np.concatenate([other,rows]);weights=np.concatenate([weights[:0:-1],weights])
grid(18,surface,0,wrap=True,sgn=-1)
vert,quads=P[18][0]
# Overlapping guard tufts, compressed at elbow, following the nap toward each tip.
normals=vert[:,5:].reshape(surface.shape)
rng=np.random.default_rng(145)
data=[vert];faces=[quads];ws=[weights.reshape(-1,3)]
offset=len(vert)
for side in [-1,1]:
 for i in range(16,74,2):
  for k in range(9):
   row=75+side*(i+rng.uniform(-.85,.85))
   col=(k*32/9+rng.uniform(-.87,.87)+i*.66)%32
   r=int(row); c=int(col);a=row-r;b=col-c
   def on(arr):
    line=arr[r]*(1-a)+arr[r+1]*a
    return line[c]*(1-b)+line[c+1]*b
   n=unit(on(normals));root=on(surface)
   if n[2]>.53 and i<51:continue
   along=unit(surface[r+1,c]-surface[r-1,c])*side
   across=unit(np.cross(n,along))
   flow=unit(along+across*rng.uniform(-.32,.32)+[0,.42,0])
   size=rng.uniform(.72,1.19)*(.80 if i<34 else 1)
   width=rng.uniform(.17,.36)*min(1,(78-i)/12)
   lift=rng.uniform(.13,.32)*(.80 if i<34 else 1)
   patch=[]
   for t,d,h in [(0,.92,-.079),(.51,.81,.56*lift),(1,.026,lift)]:
    patch.append([root+flow*size*t+across*width*d*sg+n*(h-.052*abs(sg)*d) for sg in [-1,0,1]])
   grid(91,patch,0,x=np.clip((col+np.array([-.8,0,.8]))/32,0,1),y=np.clip((row+side*np.array([0,1.2,2.4]))/150,0,1))
   vtx,idx=P[91].pop()
   vtx[:,5:]=unit(.82*n+.18*vtx[:,5:])
   data.append(vtx);faces.append(idx+offset);offset+=len(vtx)
   ws.append(np.tile(on(weights),(9,1)))
# Fanned bands of guard hair. Each overlaps the short undercoat and takes
# weights from the surface beneath it, keeping the contact line continuous.
def sample(m,j,k):
 r=int(j); c=int(k)%32; f=j-r; g=k-int(np.floor(k))
 return ((1-g)*m[r,c]+g*m[r,c+1])*(1-f)+((1-g)*m[r+1,c]+g*m[r+1,c+1])*f
for sign in [-1,1]:
 for start,stop,nlayers,phase in [(16,29,7,.3),(24,37,8,1.7),(31,40,6,.5),(40,52,7,1.1),(46,59,8,2.6),(53,66,9,1.1),(60,72,7,2.1)]:
  for i in range(nlayers):
   center=phase+32*i/nlayers
   st=start+rng.uniform(-1.6,1.6);end=stop+rng.uniform(-1.8,1.6)
   if sample(normals,75+sign*(st+end)*.5,center)[2]>.38:continue
   slope=rng.uniform(-1,1.4);height=rng.uniform(.26,.47)
   band=[];uv=[];ns=[];masses=[]
   for f,width,growth in [(0,.82,-.15),(.23,1,.47),(.49,.91,.86),(.76,.66,1),(.92,.40,.93),(1,.045,.70)]:
    r=75+sign*(st+(end-st)*f);seg=[]
    for a in [-1,-.52,0,.52,1]:
     k=center+width*a*2.6+slope*f+1.14*sin(f*pi)
     normal=unit(sample(normals,r,k))
     point=sample(surface,r,k)+normal*(height*growth*(1-.88*a*a)-.087*a*a)
     point[1]+=.36*f*f
     seg.append(point)
     uv.append([.005+.237*(.5+.095*a+.13*sin(center)),.003+.243*r/150])
     masses.append(sample(weights,r,k));ns.append(normal)
    band.append(seg)
   grid(92,band,0,sgn=-sign)
   vtx,idx=P[92].pop()
   vtx[:,3:5]=uv;vtx[:,5:]=unit(np.array(ns)*.67+.33*vtx[:,5:])
   data.append(vtx);faces.append(idx+offset);offset+=len(vtx);ws.append(np.array(masses))

vert=np.concatenate(data);quads=np.concatenate(faces);weights=np.concatenate(ws)
assert len(vert)<65536 and quads.max()<len(vert)
vert[:,:3]/=16

assert np.isfinite(vert).all() and np.min(np.linalg.norm(vert[:,5:],axis=1))>.99
payload=struct.pack('>ii',len(vert),len(quads))+vert.astype('>f4').tobytes()+quads.astype('>u2').tobytes()+weights.astype('>f4').tobytes()
parts=Path('../vv12/counts').read_text().splitlines()
src=Path('../vv12/out/assets/rudbeckia/crimson.bin').read_bytes()
p=0
for j,line in enumerate(parts):
 slot,n,q=map(int,line.split()[:3]);length=8+n*32+q*8+(12*n if slot==18 else 0)
 assert struct.unpack_from('>ii',src,p)==(n,q)
 if slot==18:
  Path('out/assets/rudbeckia/crimson.bin').write_bytes(src[:p]+payload+src[p+length:])
  parts[j]=f'18 {len(vert)} {len(quads)}'
  Path('counts').write_text('\n'.join(parts)+'\n')
 p+=length
assert p==len(src)
