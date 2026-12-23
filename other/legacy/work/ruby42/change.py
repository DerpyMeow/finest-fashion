from pathlib import Path
s=Path('../ruby41/train.py').read_text().replace('  coords=np.stack','  if tile==0: V=.022+.978*V\n  coords=np.stack')
i=s.index('out=io.BytesIO()')
s=s[:i]+'''# Raised jewelry is embedded in the cloth mesh, with the same transformations and light.
def stone(slot,p,n,across,size,pearl):
 across=unit(across-n*np.dot(n,across))
 down=unit(np.cross(across,n))
 parts=[]
 def add(a,b,c,d,color,norm):
  uv=[(color+.5)/16,.005]
  for x in [a,b,c,d]:parts.append([*(x/16),*uv,*norm])
 depth=.68 if pearl else 1.28
 up=p+.014*n
 for j in range(4):
  def radial(t):
   return size*(cos(t)*across+sin(t)*down*depth)
  a=radial(j*pi/2);b=radial((j+1)*pi/2)
  normal=unit(n*.63+unit(a+b)*.74)
  a1=up+a*.76+n*size*.30;b1=up+b*.76+n*size*.30
  add(up+a,up+b,b1,a1,1 if j>1 else 0,normal)
  top=up+n*size*.99
  add(a1,b1,top,top,[6,7,5,7][j] if pearl else [3,2,5,4][j],unit(n+.82*unit(a+b)))
 pieces[slot].append((np.array(parts),np.arange(len(parts)).reshape(-1,4)))
for slot,chunk,cols in [(13,0,41),(14,0,37),(14,3,35),(15,0,33)]:
 for panel in range(2):
  v=pieces[slot][chunk+panel][0].reshape(-1,cols,8)
  # stitching just above the finished hems
  for j in range(2,cols-2,4):
   a=v[-1,j];b=v[-2,j]
   delta=b[:3]-a[:3]
   u=min(.57,.23/(16*np.linalg.norm(delta)))
   x=a*(1-u)+b*u
   if abs(x[0])<.18 and x[2]<0:continue
   pearl=(j//4+panel)%3==1
   stone(slot,x[:3]*16,unit(x[5:]),v[-1,j+1,:3]-v[-1,j-1,:3],.113 if pearl else .128,pearl)
  if slot==15:
   # Anchor each brooch at the actual position of the upper strand's rosette.
   for U in [1/3,2/3]:
    uu=v[0,:,3]*2-1; j=np.searchsorted(uu,U)-1
    t=(U-uu[j])/(uu[j+1]-uu[j])
    strip=v[:,j]*(1-t)+v[:,j+1]*t
    vv=strip[:,4]*2
    k=np.clip(np.searchsorted(vv,.704),1,len(strip)-1)
    w=np.clip((.704-vv[k-1])/(vv[k]-vv[k-1]),0,1)
    x=strip[k-1]*(1-w)+strip[k]*w
    stone(slot,x[:3]*16,unit(x[5:]),v[k,j+1,:3]-v[k,j,:3],.198,False)
''' +s[i:]
s=s.replace('depth=.68 if pearl','depth=1.0 if pearl')
Path('train.py').write_text(s)
s=Path('../ruby41/Rudbeckia.java').read_text()
s=s.replace('  double x,y,z;float yaw;', '''  // Track angular displacement missed by each hem, even on a stationary turn.
  final Spring skirtTurn=new Spring(),drapeTurn=new Spring(),trainTurn=new Spring();
  void follow(Spring a,float change,float stiffness,float drag,float limit){
   float old=a.value;
   a.value=clamp(old+change,-limit,limit);
   a.advance(0,stiffness,drag);
   a.prev=old;
  }
  double x,y,z;float yaw;''').replace('train.reset();','skirtTurn.reset();drapeTurn.reset();trainTurn.reset();train.reset();')
s=s.replace('   spin.advance(twist','''   float spinStep=p.m_20159_()?0:clamp(delta*.017453293f,-.49f,.49f);
   follow(skirtTurn,spinStep,.265f,.38f,.36f);
   follow(drapeTurn,spinStep,.182f,.47f,.48f);
   follow(trainTurn,spinStep,.116f,.566f,.59f);
   spin.advance(twist''')
s=s.replace('  float trainLag,','  float topTurn,midTurn,hemTurn;\n  float trainLag,')
s=s.replace('    sweepLag=clamp','''    topTurn=movement.skirtTurn.at(f);
    midTurn=movement.drapeTurn.at(f);
    hemTurn=movement.trainTurn.at(f);
    sweepLag=clamp''')
s=s.replace('       float yaw=thetaRear*hip;', '''       // Keep the gathered waist fixed. Most of the extra sweep occurs beyond the hips.
       float response=slot==15?topTurn:slot==14?midTurn:hemTurn;
       float radial=ease((z-.15f)/.78f);
       float layer=mix(midTurn,response,.49f+.49f*radial);
       float lag=mix(topTurn,layer,.42f+.58f*radial);
       float yaw=(lag+walk*.18f)*hip;''')
s=s.replace('       float sy=yaw*(1-yaw*yaw/6),cy=1-yaw*yaw*(.5f-yaw*yaw/24);','''       float sq=yaw*yaw;
       float sy=yaw*(1-sq*(1f/6-sq/120)),cy=1-sq*(.5f-sq*(1f/24-sq/720));''')
Path('Rudbeckia.java').write_text(s)
