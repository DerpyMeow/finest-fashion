from pathlib import Path
s=Path('../v3/model.py').read_text()
def replace(start,end,body):
    global s
    a=s.index(start); b=s.index(end,a)
    s=s[:a]+body+s[b:]
replace('    # Raised cuirass','    h([(.34,-7.65','')
replace('    # Side locks, fringe','    h([(.91,-2.57','')
replace('def bodice','def surface','')
replace('    # Very fine face-framing','def blendLocks','')
replace('    facet(\'clasp\',(0,3.17','    blade(\'clip\',[(-.49','    jewels()\n')
replace('    # Star at the sternum','    # Pre-shape','')
s=s.replace('def assemble():','\n'.join(Path(x+'.part').read_text() for x in ['armor','torso','locks'])+'\ndef assemble():')
s=s.replace('diadem(s);bodice(s)','diadem(s);cuirass(s);enamelwork(s);coiffure(s)')
s=s.replace("for k in ['wing','wing_glow','eye_core']},","for k in ['wing','wing_glow','eye_core','sleeveR','sleeveL','bootR','bootL']},")
s=s.replace('x-=side*.06','x=side*(9.17+1.64*(abs(x)-7.7))\n                z-=3.27').replace('y+=.27','y+=.53')
s=s.replace('x+=u**7*.24','x+=u**7*.064')
replace('                x+=side*(sin(t*pi)','                z=z+t*t','''                x+=side*(.062*sin(t*pi)+t*t*(.045+.79*u)-.41*t**1.18*(1-u))
                y=y*(1-t)+(-.45-.82*sin(u*3.14)+u*1.48+.61*cos(6.3*u*3))*t
''')
s=s.replace('z=z+t*t*(.29+1.93*u)','z=z+t*t*(.24+1.44*u)')
s=s.replace("        seq[i*8:i*8+3]=[round(x/16,6) for x in p]",'''        if p[1]>-.65 and p[2]<29:
            spread=np.clip((abs(p[0])-5.6)/5,0,1)*np.clip((p[1]+.65)/4,0,1)
            p[0]*=1-.09*spread*np.exp(-((p[2]-14)/8)**2)
        seq[i*8:i*8+3]=[round(x/16,6) for x in p]''')
Path('model.py').write_text(s)
s=Path('../v3/CelestialMotion.in').read_text().replace('x=side*7.7; y=6.88; z=1;','x=side*9.17; y=7.41; z=-2.27;')
Path('CelestialMotion.in').write_text(s)
