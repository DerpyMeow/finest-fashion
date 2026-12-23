from pathlib import Path
p=Path('model.py')
s=Path('../v2/model.py').read_text()
s=s.replace('def uv(material,x,y):','''def uv(material,x,y):
    if material==15:return [.998,.998]
    if material==16:material=15''')
s=s[:s.index('    h([(.12,-5.21,5.81')]+s[s.index('ranges={}'):];s=s[:s.index('    # Small back clasp')]+s[s.index('def bodice'):];s=s[:s.index('    # The slim skin')]+s[s.index('    # Arched crown'):]
s=s.replace('    facet(\'clip\',(0,-4.33,5.56),(.81,1.04,.32),gold,star=.51)','    scalp()')
s=s.replace('        regalia(s)','        regalia(s)\n        nape(s)')
s=s.replace('    hair_detail(s,main,inner,twist,ribbon)','    hair_detail(s,main,inner,twist,ribbon)\n    blendLocks(s,main,inner,twist,ribbon)')
s=s.replace('def assemble():',Path('hair.py').read_text()+'\n\ndef assemble():')
s=s.replace('    for i,w in enumerate(parts[\'veil\'][\'w\']):','''    # Bury the exposed strip ends inside the continuous crown.
    for i,w in enumerate(parts['veil']['w']):''')
s=s.replace('        seq[i*8:i*8+3]=', '''        if p[1]<-1.3:
            t=np.clip((-1.3-p[1])/3.3,0,1)
            p[2]-=t*.72
            p[0]*=(1-.054*t)
        seq[i*8:i*8+3]=''')
s=s.replace('    # Clip geometry includes', '''    # Reference proportions in player pixels. The wing's paired ribbons sit above the blue panels.
    for name,sections in ranges.items():
        start=0
        data=np.array(parts[name]['v']).reshape(-1,8)
        for end,part in sections:
            a=data[start:end,:3]
            x,y,z=(a*16).T.copy()
            side=np.sign(x)
            if part==1:
                t=np.clip((abs(x)-10)/35,0,1)
                x+=side*(1.68-1.58*t)
                y+=.56+3.37*np.sin(t*1.34)
            if part==2:
                x=side*(16.85+(abs(x)-17.16)*1.075)
                y=10.79+1.07*(y-7.19)
                z-=1.13
            if part==4:
                y=-15.28+.89*(y+16.87)
                x*=1.055
            if part==3:
                x-=side*.06
                y+=.27
            a[:]=np.column_stack([x,y,z])/16
            start=end
        parts[name]['v']=data.round(6).flatten().tolist()
    # Clip geometry includes''')
# Scale the floating headdress just enough to keep an air gap over the fitted one.
s=s.replace('-15.28+.89','-15.79+.89')
# Restore long unbroken blue panels with a narrower ivory outer rim.
s=s.replace('    skirt_detail(s,gate,inner,fringe)','    skirt_detail(s,gate,inner,fringe)')
s=s.replace('(17,14.4,13.67,2.97),(20.63,18.64,18.03,2.37),(22.84,23.41,23,.01)',
            '(16.83,14.85,13.67,3.28),(20.36,19.12,18.03,2.82),(21.35,25.06,23,.004)')
s=s.replace('(14.71,12.69,10.22,1.06)','(14.71,12.69,10.22,.94)').replace('(20.99,14.68,13.83,1.59)','(20.99,14.68,13.83,1.29)')
s=s.replace('panel(outer,lining,back=lining','panel(outer,plume,back=lining')
s=s.replace('        (20.72,22.07,17.16,.66),(20.23,23.47,20.63,.002)','        (20.72,22.07,17.16,.66),(21.35,25,22.97,.002)')
s=s.replace('(20.72,22.07,17.16,.66),(20.23,23.47,20.63,.002)','(20.52,21.97,17.85,1.06),(21.35,25,22.97,.002)')
s=s.replace('(22.71,22.67,22.41,.003)','(21.33,24.9,22.98,.003)').replace('(22.83,23.22,23.18,.01)','(21.35,25,23.18,.01)').replace('(22.84,23.19,23.17,.01)','(21.35,25,23.17,.01)')
s=s.replace('    # The central golden fork', '    # The central golden fork')
p.write_text(s)
p=Path('CelestialMotion.in')
s=Path('../v2/CelestialMotion.in').read_text().replace('x=side*17.16; y=7.19; z=8.2;', 'x=side*16.85; y=10.79; z=7.07;')
s=s.replace('x=side*10; y=5; z=8;','x=side*11.68; y=5.56; z=8;').replace('y=-16.5; z=1.5;','y=-15.79; z=1.5;')
p.write_text(s)
