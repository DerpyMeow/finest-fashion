from pathlib import Path
import json
s=Path('../vv101/Rudbeckia.java').read_text()
s=s.replace('e.register(Events.outfitKey);','e.register(Events.outfitKey);e.register(Events.hairKey);e.register(Events.gloveKey);')
s=s.replace('  static boolean worn,','''  static final KeyMapping hairKey=new KeyMapping("key.rudbeckia.hair",72,"key.categories.rudbeckia");
  static final KeyMapping gloveKey=new KeyMapping("key.rudbeckia.glove",85,"key.categories.rudbeckia");
  static boolean gloves=true,crimsonGrand,firstCurls,crimsonCurls=true;
  static boolean wearingCurls(){return crimson?crimsonCurls:firstCurls;}
  static boolean worn,''').replace('stole=false;pose=0;','stole=false;pose=0;firstCurls=crimsonGrand=false;crimsonCurls=gloves=true;')
s=s.replace('while(styleKey.m_90859_())if(worn&&!crimson)grand=!grand;', '''while(styleKey.m_90859_())if(worn){if(crimson)crimsonGrand=!crimsonGrand;else grand=!grand;}
   while(hairKey.m_90859_())if(worn){if(crimson)crimsonCurls=!crimsonCurls;else firstCurls=!firstCurls;}
   while(gloveKey.m_90859_())if(worn&&crimson)gloves=!gloves;''')
s=s.replace('for(int part:new int[]{2,3,4,5,8,12})list[part]=new Mesh(f,part);','''for(int part:new int[]{2,3,4,5,8,12,1,6,7,9,10,13,14,15}){
     int bone=switch(part){case 9,10 -> part-6;case 13 -> 5;case 14 -> 8;case 15 -> 1;default -> part;};
     list[part]=new Mesh(f,bone);
    }''')
s=s.replace('   return Events.crimson&&crimsonMeshes[slot]!=null?crimsonMeshes[slot]:meshes[slot];','''   if(slot==1||slot==6||slot==7)return Events.wearingCurls()?crimsonMeshes[slot]:meshes[slot];
   if(!Events.crimson)return meshes[slot];
   if((slot==3||slot==4)&&!Events.gloves)return crimsonMeshes[slot+6];
   if(Events.crimsonGrand&&(slot==5||slot==8))return crimsonMeshes[slot==5?13:14];
   return crimsonMeshes[slot]!=null?crimsonMeshes[slot]:meshes[slot];''')
s=s.replace('    buf=buffers.m_6299_(silk);\n    float tick','''    if(Events.wearingCurls()){
     Mesh drops=crimsonMeshes[15];
     var earringBuffer=buffers.m_6299_(crimsonFabric);
     for(int i:drops.index){
      int j=i*8;float[] v=drops.v;
      head.m_252922_().transformPosition(v[j],v[j+1],v[j+2],p);
      head.m_252943_().transform(v[j+5],v[j+6],v[j+7],n);n.normalize();
      earringBuffer.m_5954_(p.x,p.y,p.z,1,1,1,1,v[j+3],v[j+4],655360,light,n.x,n.y,n.z);
     }
    }
    buf=buffers.m_6299_(silk);
    float tick''')
# Tail follow through in Grand; avoid height clipping by using a shallower pitch at the long end
s=s.replace('float response=Events.crimson?midTurn:', 'float response=Events.crimson?(Events.crimsonGrand?mix(midTurn,hemTurn,ease((z-.35f)/.83f)):midTurn):')
s=s.replace('float h=y-.68f,back=z-.282f;', 'float h=y-.68f,back=z-.282f;')
s=s.replace('float sq=yaw*yaw;', '''if(Events.crimson&&Events.crimsonGrand){
        float tail=ease((z-.4f)/.83f);
        pitch*=1-.46f*tail;
        yaw=clamp(yaw,-.43f,.43f);
       }
       float sq=yaw*yaw;''')
s=s.replace('dx=wind*(.58f+y)', 'dx=wind*(.58f+y)').replace('+.32f*wind*x+lean*.55f;', '''+.32f*wind*x+lean*.55f;
      if(Events.wearingCurls()){
       float ends=ease((y-.04f)/.73f);
       dx+=ends*(.31f*lateral-.16f*twist+.036f*x*wind);
       dz+=ends*(.38f*trail+.08f*abs(twist)+.12f*lean);
      }''')
Path('Rudbeckia.java').write_text(s)
p=Path('out/assets/rudbeckia/lang/en_us.json')
lang=json.loads(p.read_text())
lang.update({'key.rudbeckia.glove':'Toggle opera gloves (Crimson)','key.rudbeckia.hair':'Switch hair (Braided curls / Pearl headpiece)'})
p.write_text(json.dumps(lang,indent=2))
p=Path('out/META-INF/mods.toml')
p.write_text(p.read_text().replace('5.0.1','5.1.0').replace('on Outfit I. V toggles','for each outfit. H switches hairstyles. U toggles Crimson gloves. On Outfit I, V toggles'))
p=Path('package.py');p.write_text(p.read_text().replace('VV1.0.1-Forge','VV1.1-Forge'))
