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
 rows.append(row);weights.append(np.tile([anchor,free,back],(len(a),1)))
rows=np.array(rows);weights=np.array(weights)
# join at center back without a hard edge
other=rows[:0:-1]*[-1,1,1];other[:, :,1]-=.34*weights[:0:-1,:,1]
other[:,:,0]+=.22*weights[:0:-1,:,1]
surface=np.concatenate([other,rows]);weights=np.concatenate([weights[:0:-1],weights])
grid(18,surface,0,wrap=True,sgn=-1)
vert,quads=P[18][0];vert[:,:3]/=16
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
