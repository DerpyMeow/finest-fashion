from pathlib import Path
s=Path('../vv101/VVCheck.java').read_text().replace('1000000','2000000').replace('125000','250000')
s=s.replace('int expected=count(2)','int expected=(Events.wearingCurls()?Dress.crimsonMeshes[15].index.length:0)+count(2)')
s=s.replace('render("redstill");','''assert Events.gloves&&Events.wearingCurls()&&!Events.crimsonGrand;
  render("redstill");
  System.out.println("Classic vertices "+emitted);
  var first=Dress.outfitMesh(1);var hand=Dress.outfitMesh(3);
  Events.gloveKey.clicks++;step();assert !Events.gloves&&Dress.outfitMesh(3)!=hand;render("bare");
  Events.hairKey.clicks++;step();assert !Events.wearingCurls()&&Dress.outfitMesh(1)==Dress.meshes[1];render("oldhair");
  Events.hairKey.clicks++;Events.gloveKey.clicks++;step();assert Events.gloves&&Dress.outfitMesh(1)==first;''')
s=s.replace('step();render(null);assert Events.grand','step();render("redgrand");assert Events.crimsonGrand&&Events.grand')
s=s.replace('assert !Events.crimson&&Events.wearingGrand()', 'assert !Events.wearingCurls();Events.hairKey.clicks++;step();assert Events.wearingCurls();render("firstcurls");Events.hairKey.clicks++;step();assert !Events.wearingCurls();assert !Events.crimson&&Events.wearingGrand()')
s=s.replace('assert Events.crimson;render(null);','''assert Events.crimson&&Events.crimsonGrand&&Events.gloves;render(null);
  Events.styleKey.clicks++;step();assert !Events.crimsonGrand;
  p.run=true;for(int j=0;j<30;j++){p.z+=.287;step();render(j==29?"classicrun":null);}
  Events.gloveKey.clicks++;step();render("barerun");''')
Path('VVCheck.java').write_text(s)
p=Path('Render.java');s=Path('../vv101/Render.java').read_text().replace('"redstill","redstill","redstill","redstill","redrun","redrun","redrun","redturn"','"redstill","bare","redgrand","redgrand","redrun","redrun","redturn","oldhair"').replace('0,90,135,180,0,84,135,177','0,52,97,179,0,84,143,0').replace('double center=1','double center=(i==2||i==5||i==6)?6:1')
p.write_text(s)
