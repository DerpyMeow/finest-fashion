from pathlib import Path
import json
p=Path('crimson.py')
s=Path('../vv101/crimson.py').read_text()
s=s[:s.index('# Small integrated beaded')] + "exec(Path('ornament.py').read_text())\n"+s[s.index('# Thin cap'):]
s=s.replace('y=2.02+.70*v','y=2.02+.91*v').replace('.11+.13*sin(pi*v)', '.145+.216*sin(pi*v)+.055*sin(3*pi*v+.4*cos(6*t))').replace('.58*(1-v)+.08*sin(8*t)*sin(pi*v)', '.66*(1-v)+.148*sin(5*t+.55)*sin(pi*v)')
s=s.replace('np.linspace(-pi,pi,65);rows=[]','np.linspace(-pi,pi,49);rows=[]').replace('np.linspace(0,1,17)','np.linspace(0,1,13)').replace('rows[:,j*8:j*8+9],cap','rows[:,j*6:j*6+7],cap').replace('rows[-1,j*16:j*16+17:2],deep,.044','rows[-1,j*12:j*12+13:2],deep,.044')
s=s.replace('y=.48+1.98*t+.27*outer+.06*cos(b)*t','y=.51+1.92*t+.38*outer+.14*cos(b)*t+.115*sin(3*b)*t').replace('r=1.34+.20*sin(pi*t)**.8-.10*t','r=1.35+.19*sin(pi*t)**.8-.11*t+.135*sin(4*pi*t+1.65*outer+.6*cos(b))*sin(pi*t)**.65')
s=s[:s.index(' # Temporary fitted')]+s[s.index(' # Broad, low'):]
s=s[:s.index(' # Small velvet cuff')]+''' # Independent arm sets, following the same elbow and wrist weights in every pose.
 P[k+6]=P[k].copy()
 for m,gloved in [(k,True),(k+6,False)]:
  mat=dark if gloved else skin
  lathe(m,[(2.85,1.137,1.114),(3.1,1.148,1.105),(4.3,1.125,1.095),(5.78,1.076,1.043),(6.22,1.095,1.07),(7.82,1.053,1.062),(9.36,.91,.92),(9.92,.89,.90),(10.32,.978,.93),(11.48,.93,.893),(11.87,.79,.81),(11.98,.015,.015)],mat,24,.66,center,reps=2)
  if gloved:
   lathe(m,[(2.81,1.138,1.109),(2.90,1.19,1.144),(3.18,1.174,1.14),(3.24,1.128,1.11)],belt,24,.7,center,reps=2)
   for y in [3.01,3.17]:
    lathe(m,[(y,1.192,1.16),(y+.031,1.19,1.16)],gold,24,.7,center)
   lathe(m,[(9.22,.96,.966),(9.4,.97,.99),(9.57,.944,.963)],belt,24,.7,center)
   for y in [9.24,9.51]:
    lathe(m,[(y,.98,.999),(y+.047,.98,.999)],gold,24,.7,center)
   cameo(m,center,9.39,-1.0,.244)
  for idx,(vs,qs) in enumerate(P[m]):
   vs=vs.copy();vs[:,0]+=s*.33
   P[m][idx]=(vs,qs)
''' + s[s.index('# Full length skirt'):]
# Curved trailing sweep follows a single surface for all three tiers.
s=s.replace('def skirt(a,y,extra=0,upper=False):','def skirt(a,y,extra=0,upper=False):')
s=s.replace(' return np.array([(x*(1+rib)+extra)*sin(u)', ''' if grand:
  rear=smooth((.25-cos(u))/1.25)
  drop=smooth((y-11.55)/12)
  c+=rear*(11.4*drop**1.8+.53*drop*cos(8*u))
  x*=1+.14*drop*rear
  yy+=rear*(1.19*sin(pi*drop)-.15*drop)
 return np.array([(x*(1+rib)+extra)*sin(u)''')
s=s.replace('   y=9.38+(hem_y-9.38)*v', '''   if grand:
    hem_y+=(2.45 if layer==0 else 3.35)*smooth((.12-cos(a))/1.12)
   y=9.38+(hem_y-9.38)*v''')
s=s.replace('   pt[2]+=.22*opening*max(-cos(a),0)','   pt[2]+=(.22+(.68 if grand else 0))*opening*max(-cos(a),0)')
s=s.replace('ext+=.15*smooth','ext+=.16*smooth')
s=s.replace('for idx in [4,9,14,20,30,78,88,94,99,104]:','for idx in [2,4,6,8,100,102,104,106]:')
s=s.replace('  grid(T,rows[:,lo:hi],7 if layer==0 else brocade)','  grid(T,rows[:,lo:hi],7 if layer==0 else brocade if j in (0,11,5,6) else 12)')
st=s.index('for p in range(18):');end=s.index('# Keep existing shoe')
s=s[:st]+'for grand in [False,True]:\n D,T=(13,14) if grand else (5,8)\n'+'\n'.join(' '+l for l in s[st:end].splitlines())+'\n'+s[end:]
s=s.replace('# Preserve the original archive',"exec(Path('couture.py').read_text())\n# Preserve the original archive").replace('for k in [B,A,R,D,T,L]:','for k in [B,A,R,5,8,L,1,6,7,9,10,13,14,15]:')
p.write_text(s)
