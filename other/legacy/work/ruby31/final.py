from pathlib import Path
p=Path('gown.py')
s=p.read_text()
s=s.replace('  for i in range(6):grid(k,np.array(rows)[:,8*i:8*i+9],mauve if i%2 else satin)','''  if j==0:
   # Build the shoulder cap from the same rim as the fabric.
   rim=rows[1]
   top=[]
   for h,vv in [(.006,-.51),(.47,-.42),(.78,-.245),(1,.04)]:
    top.append(np.stack([x+(rim[:,0]-x)*h,vv+(rim[:,1]-.04)*h**2,rim[:,2]*h],axis=1))
   for i in range(3):grid(k,np.array(top)[:,16*i:16*i+17],lace)
   rows=rows[1:]
  for i in range(6):grid(k,np.array(rows)[:,8*i:8*i+9],mauve if i%2 else satin)''')
s='\n'.join(l for l in s.splitlines() if not l.startswith(' lathe(k,[(-.42'))
p.write_text(s)
p=Path('Rudbeckia.java')
s=p.read_text()
s=s.replace('  final float[] grips=', '''  final org.joml.Quaternionf incline=new org.joml.Quaternionf();
  final float[] grips=''')
s=s.replace('   PoseStack.Pose root=stack.m_85850_();','')
s=s.replace('   float move=min(1,abs(speed));','''   boolean bend=run>0&&relax[0]&&relax[1];
   if(bend){
    stack.m_85836_();
    stack.m_252880_(0,.62f,0);
    stack.m_252781_(incline.rotationX(run*.047f));
    stack.m_252880_(0,-.62f,0);
   }
   try{
   PoseStack.Pose root=stack.m_85850_();
   float move=min(1,abs(speed));''')
s=s.replace('   if(Events.stole)stole(root,buf,light);','   if(Events.stole)stole(root,buf,light);\n   }finally{if(bend)stack.m_85849_();}')
s=s.replace('    mat.transformPosition(x+dx,y+dy,z+dz,p);','''    float armLift=(s==arm?carry*(.7f+.3f*open):0)+grips[s>0?0:1]*.56f;
    float tuck=armLift*follow*ease((-z*16-.18f)/1.44f)*(1-ease((y*16-6.94f)/1.56f));
    dx+=s*.064f*tuck;dy+=.033f*tuck;dz-=.03f*tuck;
    mat.transformPosition(x+dx,y+dy,z+dz,p);''')
p.write_text(s)
