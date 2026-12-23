from pathlib import Path
s=Path('revision5.py').read_text()
s=s.replace('x+=side*(sin(t*pi)*.16+t**2*(.32+1.53*u))','''x+=side*(sin(t*pi)*.16+t**2*(.32+1.53*u)+.354*(1-np.exp(-t*12))*np.exp(-((t-.18)/.45)**2)*(1-.72*u**3))''')
s=s.replace('yp=y+r*(.58*k**2+.6*k**7)','''yp=y+r*(.58*k**2+.53*k**7)
            x+=u**7*.24*max(0,1-((v-5.5)/5)**4)''')
s=s.replace('[(4.25,-8.33,3.59,.005),(4.59,-7.85,3.43,.56)','[(3.31,-8.11,3.29,.005),(4.28,-7.68,3.43,.56)').replace('(4.84,-6.53,3.35,.9)','(4.74,-6.53,3.35,.9)').replace('4.78,-7.71','4.36,-7.71').replace('(4.92,-7.06','(4.75,-7.06').replace('4.91,-5.3','5.02,-5.3')
s=s.replace('x+=side*(1.68-1.58*t)','''# Open out the wing eye while keeping the tip, base and feather roots.
                core=np.exp(-((abs(x)-24.0)/7.9)**2)
                y+=(y-.53)*.172*core
                x+=side*(1.68-1.58*t+1.57*core*np.tanh((abs(x)-23.3)/4.45))''')
s=s.replace('[(16.85,2.54,8.46,.01),(20.21,2.96,8.68,.11),(23.26,3.67,8.56,.32)', '[(16.85,2.54,8.46,.01),(20.21,3.08,8.68,.11),(23.26,3.67,8.56,.32)')
Path('model.py').write_text(s)
s=Path("Materials.fifth").read_text()
s=s.replace('0xffe4a3,0xffce7d,0xffa954','0xffebae,0xffd782,0xffab55')
s=s.replace('0xfbb449,0xffeb95,0xfffbdf,0xe6a643,0xffce5d','0xf2ba58,0xffec9f,0xfff9dc,0xe4a946,0xffcc5e')
s=s.replace('0xa7753d,0xffc875,0xffe5a3,0xfffbe2,0xfad886,0xffeec0,0xb67946','0xae7c46,0xf0c982,0xffe9ae,0xfffbe2,0xfad886,0xffeec0,0xb67946')
Path("Materials.java").write_text(s)
