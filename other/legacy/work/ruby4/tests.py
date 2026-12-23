from pathlib import Path
s=Path('../ruby31/Check.java').read_text()
s=s.replace('static int tick,emitted,total,base,blink;','static int tick,emitted,total,base,blink,extra; static boolean grand=Boolean.getBoolean("grand");')
s=s.replace('Dress.meshes[8].index.length&&u','(Events.grand?0:Dress.meshes[8].index.length)&&u')
s=s.replace('assert emitted==(fan?total:base)+','assert emitted==(fan?total:base)+(Events.grand?extra:0)+')
s=s.replace('data=new float[(total+', '''extra=-Dress.meshes[8].index.length;
  for(int i=13;i<=15;i++)extra+=Dress.meshes[i].index.length;
  data=new float[(total+extra+''')
s=s.replace('Events.toggle.clicks=1;step();\n  for(int i=0;i<191;', '''Events.toggle.clicks=1;step();assert !Events.grand;
  if(grand){Events.styleKey.clicks++;step();assert Events.grand;}
  for(int i=0;i<191;''')
s=s.replace('assert blink==4;', 'assert blink==4;shot("still");')
s=s.replace('  p.f_20911_=true;', '''  int prev=Events.pose;Events.styleKey.clicks++;step();render(true);
  assert Events.grand!=grand&&Events.fan&&Events.pose==prev;
  Events.styleKey.clicks++;step();render(true);assert Events.grand==grand;
  p.f_20911_=true;''')
s=s.replace('p.run=false;float lo=0;', 'p.run=false;float lo=0;')
s=s.replace('assert lo<0&&Math.abs(d.trail)<.002;', '''assert lo<0&&Math.abs(d.trail)<.002;
  if(grand){
   assert Math.abs(d.trainLag)<.005;
   for(int i=0;i<5;i++){p.f_20883_+=23;step();render(false);}
   assert d.sweepLag>0;shot("turn");
   for(int i=0;i<42;i++){step();render(false);}
   assert Math.abs(d.sweepLag)<.002;
  }''')
s=s.replace('p.f_20883_=179;step();','p.f_20883_=179;step();')
s=s.replace('Events.worn&&Events.fan;', 'Events.worn&&Events.fan&&!Events.grand;')
s=s.replace('!Events.fan&&!Events.worn;', '!Events.fan&&!Events.worn&&!Events.grand;')
s=s.replace('f.writeInt(emitted);f.writeInt(emitted/4);f.writeInt(1);','''f.writeInt(emitted);f.writeInt(emitted/4);f.writeInt(Events.stole?1536:0);
   for(int i=13;i<16;i++)f.writeInt(Events.grand?Dress.meshes[i].index.length/4:0);''')
s=s.replace('  System.out.println("PASS:', '  System.out.println("Grand "+grand+" base count="+(base+(grand?extra:0)));\n  System.out.println("PASS:')
Path('Check.java').write_text(s)
s=Path('../ruby31/Render.java').read_text().replace('static BufferedImage atlas,skin;', 'static BufferedImage atlas,skin,fabric;').replace('var paint=mesh.material==0?skin:atlas;', 'var paint=mesh.material==0?skin:mesh.material==1?atlas:fabric;').replace('if(mesh.material==0){','if(mesh.material!=1){')
s=s.replace('var im=new BufferedImage(1280,920,1);','''fabric=ImageIO.read(new File("out/assets/rudbeckia/textures/grand.png"));
    var im=new BufferedImage(1560,860,1);''').replace('{"stole","run","both","fanrun","stolefan","stolecover","both","item"}','{"still","still","still","still","run","both","stolefan","turn"}')
s=s.replace('tex=in.readInt();','tex=in.readInt(),heavy=in.readInt(),silk=in.readInt(),sheer=in.readInt();')
s=s[:s.index('      int limit=')]+'''      int end=m-tex;int seam=end-sheer-silk-heavy;
      meshes.add(new Mesh(p,Arrays.copyOf(q,seam),1));
      meshes.add(new Mesh(p,Arrays.copyOfRange(q,seam,end),3));
      if(tex>0)meshes.add(new Mesh(p,Arrays.copyOfRange(q,end,m),0));
    }
 int i=frame; double angle=new double[]{0,90,135,180,0,84,135,177}[i];
 double scale=12.4;double center=(i==1||i==5)?8:4;
 g.drawImage(view(390,430,angle,3,scale,0,7.3,center),(i%4)*390,i/4*430,null);
'''+s[s.index(' in.close();'):]
Path('Render.java').write_text(s)
