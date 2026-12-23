from pathlib import Path
old=Path('../v3/model.py').read_text().splitlines(keepends=True)
v=Path('../v4/model.py').read_text().splitlines(keepends=True)
def take(a,b):return ''.join(v[a-1:b])
s=take(1,787)+take(796,831)+'''    def h(p,m=hair,**kw):blade('clip',p,m,s,**kw)
'''+''.join(old[451:456])+''.join(old[289:291])+take(853,867).replace('range(4)','range(3)').replace('u=j/3','u=j/2').replace('5.42+1.09*u,.43','5.18+.87*u,-.26')+take(874,875)+take(884,886)+take(891,895)+'\n'+take(906,len(v))
s=s.replace('    # Clip geometry includes','''    # Keep the ornament relief close to the matching face of each cuboid.
    for key in ['clasp','sleeveL','sleeveR','bootL','bootR']:
        vs=np.array(parts[key]['v']).reshape(-1,8)
        xyz=vs[:,:3]*16
        norm=vs[:,5:]
        def compress(axis,center,extent,amount):
            delta=xyz[:,axis]-center
            extra=np.maximum(np.abs(delta)-extent,0.)
            xyz[:,axis]-=np.sign(delta)*extra*(1-amount)
            norm[extra>0,axis]/=amount
        if key=='clasp':
            compress(2,0,2.035,.205)
            # Tuck the lower hip pieces in without moving the simulated skirt.
            compress(0,0,3.94,.48)
        elif key.startswith('sleeve'):
            side=1 if key.endswith('L') else -1
            compress(2,0,2.03,.225)
            compress(0,side*.5,1.54,.29)
            compress(1,4.,6.03,.56)
        else:
            compress(2,0,2.03,.25)
            compress(0,0,2.025,.26)
        vs[:,:3]=xyz/16
        vs[:,5:]=unit(norm)
        parts[key]['v']=vs.round(6).flatten().tolist()
    # Clip geometry includes''')
Path('model.py').write_text(s)
p=Path('package_mod.py')
p.write_text(p.read_text().replace('Celestial-V4','Celestial-V5'))
