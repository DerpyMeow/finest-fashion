import numpy as np
import pathlib, json,struct,subprocess,shutil
path=pathlib.Path('sim/dev/mian/ronova/client/look')
for p in pathlib.Path('/tmp/ronova-inspect/').glob('DressSim*.class'):
    shutil.copy(p,path)
for name in ['dress','veil']:
    data=json.load(open('assets/ronova/meshes/custom_'+name+'.json'))
    verts=np.array(data[name]['v']).reshape(-1,8)
    with open('sim/'+name+'.bin','wb') as f:
        f.write(struct.pack('>ii',len(verts),len(data['bones'])))
        f.write((verts[:,:3]*16).astype('>f4').tobytes())
        f.write(verts[:,5:].astype('>f4').tobytes())
        for b in data['bones']:
            f.write(struct.pack('>i3f',b['parent'],*b['head']))
        for w in data[name]['w']:
            f.write(struct.pack('>i'+'f'*len(w),len(w),*w))
subprocess.run(['java','-m','jdk.compiler/com.sun.tools.javac.Main','-cp','build:sim','-d','sim','Motion.java'],check=True)
subprocess.run(['java','-cp','build:sim','Motion','movement'],check=True)
subprocess.run(['java','-cp','build:sim','Motion'],check=True)
for name in ['dress','veil']:
    for frame in ['initial','idle','walk']:
        v=np.fromfile('sim/'+name+frame+'.xyz',dtype='>f4').reshape(-1,3)
        print(name,frame,v.min(0).round(1),v.max(0).round(1))
