s=open('train.v1').read().replace(' p[:,:,0]*=side',''' x,y,z=p.transpose(2,0,1)
 def ease(t):
  t=t.clip(0,1)
  return t*t*(3-2*t)
 # Keep the belt and wrists clear, compress gathers over the lining only at the waist.
 x*=1-(.22*ease((y-9.5)/1.16)+.08)*ease((14.33-y)/2.58)*ease((3.6-z)/3.3)
 z-=ease(z/3.1)*ease((16.28-y)/3.94)*np.maximum(z-(3.95+.20*(y-10)),0)*.79
 p[:,:,0]*=side''')
open('train.py','w').write(s)
s=open('initial').read().replace('    mat.transformPosition(x+dx,y+dy,z+dz,p);','''    // Feed the hanging ends around the fuller hips, leaving both elbow loops fixed.
    if(Events.grand){
     float hip=ease((y*16-8.3f)/6.05f)*ease((abs(x)*16-4.4f)/2.4f);
     dx+=s*hip*(.186f+.028f*run);
     dz+=hip*(.038f+.026f*run);
    }
    mat.transformPosition(x+dx,y+dy,z+dz,p);''')
open('Rudbeckia.java','w').write(s)
