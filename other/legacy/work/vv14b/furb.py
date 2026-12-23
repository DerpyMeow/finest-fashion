from pathlib import Path
s=Path('../vv14a/wrap.py').read_text().replace('vert=np.concatenate(data)',Path('layer').read_text()+'\nvert=np.concatenate(data)')
s=s.replace(' rows.append(row);',''' # Lush outer roll, concave waist, and flared panels with a scalloped fall.
 sleeve=np.exp(-((j-28)/8)**2)
 tail=np.clip((j-40)/11,0,1)
 waist=np.exp(-((j-40)/4)**2)
 depth=row[:,2]-cen[2]
 roll=(row[:,0]-cen[0])
 row[:,0]+=(.24*sleeve+.135*tail)*roll-.17*tail+.32*sleeve-.38*waist
 row[:,1]+=.18*sleeve*(row[:,1]-cen[1])+tail*(.43*np.cos(3*a-.18*dist)*min(1,w)+.32*free)
 row[:,2]+=np.minimum(depth,0)*(.38*sleeve+.28*tail)-.31*tail-.32*waist
 row[:,2]-=tail*.29*(1+np.cos(4*a+.3*dist))*np.maximum(0,np.sin(a))
 rows.append(row);''')
s=s.replace('size=rng.uniform(.57,1.06)','size=rng.uniform(.72,1.19)').replace('width=rng.uniform(.15,.32)','width=rng.uniform(.17,.36)')
Path('wrap.py').write_text(s)
