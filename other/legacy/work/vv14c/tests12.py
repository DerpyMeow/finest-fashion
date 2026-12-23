from pathlib import Path
s=Path('../vv11/VVCheck.java').read_text().replace('   assert emitted==expected', '''   if(Events.wearingStole())expected+=Dress.crimsonMeshes[18].index.length;
   if(d.carry>.02f)expected+=Dress.crimsonMeshes[16].index.length+Dress.crimsonMeshes[17].index.length;
   assert emitted==expected''').replace('assert !Events.wearingFan()&&!Events.wearingStole()&&!Events.wearingGrand();','assert !Events.wearingGrand();').replace('   assert d.carry==0;','')
s=s.replace('Events.styleKey.clicks++;Events.stoleKey.clicks++;Events.fanKey.clicks++;','''assert !Events.wearingStole()&&!Events.wearingFan();
  Events.stoleKey.clicks++;step();render("stoleonly");
  Events.fanKey.clicks++;
  for(int j=0;j<15;j++){step();render(null);}
  assert d.carry==1&&Events.wearingPose()==0;
  for(int i=0;i<4;i++){
   for(int j=0;j<12;j++){step();render(null);}
   assert Events.wearingPose()==i;render("velvet"+i);
   Events.poseKey.clicks++;
  }
  step();Events.poseKey.clicks++;step();
  Events.styleKey.clicks++;
  for(int j=0;j<14;j++){step();render(null);}
  assert d.open==1;
  ''')
s=s.replace('assert d.grips[0]==1&&d.grips[1]==1;', '''assert d.grips[0]+d.grips[1]==1&&d.carry==1;
  p.off.empty=false;p.main.empty=false;step();render(null);assert d.carry==0;p.off.empty=true;p.main.empty=true;''')
s=s.replace('p.crouch=true;', '''for(int j=0;j<24;j++){step();render(null);}
  p.crouch=true;''')
s=s.replace('assert !Events.wearingCurls();Events.hairKey','assert Events.wearingPose()==0;assert !Events.wearingCurls();Events.hairKey')
s=s.replace('Events.styleKey.clicks++;step();assert !Events.crimsonGrand;', '''assert Events.wearingPose()==1&&Events.wearingFan()&&Events.wearingStole();
  Events.stoleKey.clicks++;step();
  for(int j=0;j<15;j++){step();render(null);}render("fanonly");
  Events.fanKey.clicks++;step();for(int j=0;j<12;j++){step();render(null);}
  assert !Events.wearingFan()&&!Events.wearingStole()&&d.carry==0;
  Events.styleKey.clicks++;step();assert !Events.crimsonGrand;''')
Path('VVCheck.java').write_text(s)
s=Path('../vv11/Render.java').read_text().replace('"redstill","bare","redgrand","redgrand","redrun","redrun","redturn","oldhair"','"velvet1","velvet0","redgrand","redgrand","redrun","velvet2","stoleonly","redstill"').replace('0,52,97,179,0,84,143,0','0,48,97,179,0,0,142,0').replace('i==2||i==5||i==6','i==2||i==6')
Path('Render.java').write_text(s)
