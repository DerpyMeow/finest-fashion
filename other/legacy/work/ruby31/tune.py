from pathlib import Path
s=Path("java31.py").read_text()
s=s.replace("Path('Rudbeckia.java').write_text(s)",'''s=s.replace('      pull*=1-.32f*hold;',"""      pull*=1-.32f*hold;
      // Keep the moving front lining clear of the stride.
      float front=ease((-z*16-1.5f)/3.4f);
      pull*=1-front*(.19f+.275f*run);""")
s=s.replace('float dx=fall*(wind*.38f','float dx=fall*(wind*.38f')
Path('Rudbeckia.java').write_text(s)''')
Path("java31.py").write_text(s)
p=Path('attachment')
s=p.read_text().replace('float heelLift=max(0,s*rise);','float heelLift=max(0,-s*rise);').replace('float dz=s*sweep*(1.78f+.66f*run);','float strideZ=-s*sweep;\n    float dz=strideZ*(strideZ>0?1.76f+.72f*run:1.23f+.31f*run);').replace('1.17f+1.19f*run','1.06f+.94f*run').replace('heelLift*(-.19f-.11f*run)','heelLift*(.14f+.16f*run)*(.46f+.8f*strideZ)').replace('1.18f+.56f*run','.94f+.32f*run')
p.write_text(s)
p=Path('drape31')
s=p.read_text().replace('7.71+2.27*t+.49*sin(4.23*t)+u*(1.06+.94*t)','7.21+1.76*t+.45*sin(4.23*t)+u*(.82+.84*t)').replace('10.72*t+1.13*u*t','11.48*t+1.13*u*t').replace('lacePanel(ends','lacePanel(ends').replace('lacePanel(rows,weights,3,side)','lacePanel(rows,weights,2,side)')
s=s.replace('pt[1]+11.48*t','pt[1]+11.48*t').replace('-.56+3.63*t+1.84*t*t','-.66+2.96*t+1.57*t*t')
p.write_text(s)
