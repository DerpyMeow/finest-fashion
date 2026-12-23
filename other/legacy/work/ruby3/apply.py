from pathlib import Path
def src(path):return Path(path).read_text()
s=src('../ruby2/Rudbeckia.java')
s=s.replace('e.register(Events.poseKey);','e.register(Events.poseKey);e.register(Events.stoleKey);')
s=s.replace('static boolean worn,fan;', '''static final KeyMapping stoleKey=new KeyMapping("key.rudbeckia.stole",78,"key.categories.rudbeckia");
  static boolean worn,fan,stole;''')
s=s.replace('worn=false;fan=false;','worn=false;fan=false;stole=false;')
s=s.replace('   while(poseKey','   while(stoleKey.m_90859_())if(worn)stole=!stole;\n   while(poseKey')
s=s.replace('  int hand,delay;', '''  int hand,delay;
  float run,oldRun;
  final float[] grip=new float[2],was=new float[2];''')
s=s.replace('   back.reset();','   run=oldRun=grip[0]=grip[1]=was[0]=was[1]=0;\n   back.reset();')
s=s.replace('   oldCarry=carry;',src('controls')+'   oldCarry=carry;')
s=s.replace('float[] weight,flow,edge;','float[] weight,flow,edge,gather;').replace('   v=new float[n*8];','   gather=(slot==5||slot==8)?new float[n*6]:null;\n   v=new float[n*8];')
s=s.replace('    float u=switch(slot)',src('weights')+'    float u=switch(slot)').replace('new Mesh[11]','new Mesh[12]')
s=s.replace('   if(carry>0)positionHand();','''   run=ease(mix(m.oldRun,m.run,f))*soft;
   open*=1-run;veil*=1-run;wave*=1-run;
   for(int i=0;i<2;i++){
    float available=relax[i]?soft:0;
    grips[i]=ease(mix(m.was[i],m.grip[i],f))*available;
    if((i==0?1:-1)==arm)grips[i]=min(grips[i],1-carry);
   }''')
s=s[:s.index('  void positionHand()')]+src('hand')+s[s.index('   float sx=5.95f'):]
s=s.replace('  void drawFan(',src('drape')+'  void drawFan(')
s=s.replace('   animate(who,partial,time,speed);','').replace('   float move=', '   animate(who,partial,time,speed);\n   float move=')
s=s.replace('     draw(k,stack.m_85850_()', '''     prepareArm(k-3);
     if(Events.stole)anchor(k-3,stack.m_85850_(),root);
     draw(k,stack.m_85850_()''')
s=s.replace('  }\n  void draw(int slot','   if(Events.stole)stole(root,buf,light);\n  }\n  void draw(int slot')
s=s.replace('float blend=side==arm?carry:0;', 'float blend=amount;')
s=s.replace('    mat.transformPosition(x,y,z,p);','''    if(mesh.gather!=null&&(grips[0]>0||grips[1]>0)){
     int a=i*6;float[] g=mesh.gather;
     float grip=mix(grips[1],grips[0],g[a+3]);
     float sign=x<0?-1:1;
     x+=sign*grip*g[a]/16;
     y-=grip*(g[a+1]+g[a+4]*walk*sign*4)/16;
     z-=grip*g[a+2]/16;
    }
    mat.transformPosition(x,y,z,p);''')
# Retain hem dynamics on the moving back but reduce drift near the hands.
s=s.replace('      float pull=outer?', '''      float hold=mesh.gather[i*6+5]*mix(grips[1],grips[0],mesh.gather[i*6+3]);
      float pull=outer?''').replace('      float theta=(outer?', '      pull*=1-.32f*hold;\n      float theta=(outer?')
Path('Rudbeckia.java').write_text(s)
