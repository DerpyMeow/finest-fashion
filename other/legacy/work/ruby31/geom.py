from pathlib import Path
s=Path('../ruby2/gown.py').read_text()
s=s.replace('(.12,1.39),(.41,1.81),(.82,2.03),(1.46,2.22),(2.11,2.16)','(-.26,.96),(.04,1.47),(.63,1.86),(1.38,2.12),(2.11,2.09)')
s=s.replace('[(.03,.015,.015),(.12,1.63,1.48),(.44,1.92,1.81),(.68,2.056,1.97)]','[(-.51,.015,.015),(-.43,.68,.61),(-.17,1.26,1.19),(.19,1.69,1.54),(.59,1.93,1.83)]')
s=s.replace('def save():',Path('stole').read_text()+'\ndef save():').replace(',"fan","pin"]: ',',"fan","pin",W]: ').replace(',"fan","pin"]:',',"fan","pin",W]:')
s=s.replace('   print(key,len(v),len(q))','''   if key in ('left','right'):
    side=1 if key=='left' else -1
    u=np.clip((2.81-v[:,1])/3.21,0,1)**1.6
    v[:,0]-=side*.79*u
    v[:,1]+=.14*(side*v[:,0]-5.36)*u
    v[:,5]-=side*.14*v[:,6]*u
    v[:,5:]=unit(v[:,5:])
   print(key,len(v),len(q))''')
Path('gown.py').write_text(s)
