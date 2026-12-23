from pathlib import Path
s=Path('../ruby3/gown.py').read_text()
s=s[:s.index('def band(s,t)')]+'''# Smooth square arch measured against the side locks and fringe roots
arch=CubicSpline([0,.21,.39,.55,.72,.87,1],np.array([[0,-8.81],[1.84,-8.77],[3.34,-8.52],[4.24,-7.88],[4.62,-6.88],[4.71,-5.49],[4.67,-4.02]]),bc_type=((1,[9,0]),(1,[-.64,10])))
def band(s,t):
 x,y=arch(abs(s))
 return [np.sign(s)*(x+.078*t*abs(s)),y-.79*t*(1-abs(s)**2),-2.78+2.11*t+.39*(1-s*s)]
'''+s[s.index('grid(H,[[band'):]
s=s[:s.index('# continuous stole')]+Path('drape31').read_text()+'\n'+s[s.index('def save()'):]
s=s.replace('"pin",W]:','"pin",W,L]:')
s=s.replace('    u=np.clip((2.81-v[:,1])/3.21,0,1)**1.6','''    v=v.copy()
    # Reduce both puff radii. Preserve the V2 cuffs and unchanged forearm below the seam.
    y=v[:,1]
    k=np.interp(y,[-1,1.4,2.6,3.25,4.18,4.82,5.36,5.55,6.0],[.86,.81,.795,.775,.724,.768,.874,.95,1])
    center=5.95*side
    v[:,0]=center+(v[:,0]-center)*k
    v[:,2]*=k
    u=np.clip((2.81-v[:,1])/3.21,0,1)**1.6''')
s=s.replace('   print(key,len(v),len(q))','''   if key==W:
    assert len(wrapWeights)==len(v)
    v[:,3:5]=np.clip(v[:,3:5],0,1)
   print(key,len(v),len(q))''')
s=s.replace('save()\n','save()\n') if False else s
s=s.replace("q.astype('>u2').tobytes())","q.astype('>u2').tobytes())\n   if key==W:stream.write(np.array(wrapWeights,dtype='>f4').tobytes())")
Path('gown.py').write_text(s)
