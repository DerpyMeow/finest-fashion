from pathlib import Path
import json
p=Path('Rudbeckia.java')
s=Path('../ruby422/Rudbeckia.java').read_text()
s=s.replace('e.register(Events.styleKey);','e.register(Events.styleKey);e.register(Events.outfitKey);')
s=s.replace('  static boolean worn,fan,stole,grand;','''  static final KeyMapping outfitKey=new KeyMapping("key.rudbeckia.outfit",74,"key.categories.rudbeckia");
  static boolean worn,fan,stole,grand,crimson;
  static boolean wearingGrand(){return grand&&!crimson;}
  static boolean wearingFan(){return fan&&!crimson;}
  static boolean wearingStole(){return stole&&!crimson;}''')
s=s.replace('worn=false;grand=false;','worn=false;crimson=false;grand=false;')
s=s.replace('   while(styleKey.m_90859_())if(worn)grand=!grand;', '''   while(outfitKey.m_90859_())if(worn){crimson=!crimson;motion.reset(p);}
   while(styleKey.m_90859_())if(worn&&!crimson)grand=!grand;''')
s=s.replace('if(worn)fan=!fan','if(worn&&!crimson)fan=!fan').replace('if(worn)stole=!stole','if(worn&&!crimson)stole=!stole').replace('if(worn&&fan)pose=','if(worn&&wearingFan())pose=')
# suppress existing outfit accessories while wearing crimson; preserve their toggle values.
s=s.replace('Events.fan&&','Events.wearingFan()&&').replace('if(Events.stole)','if(Events.wearingStole())')
s=s.replace('   veil=clamp(veil+(Events.pose==2?', '   veil=clamp(veil+(Events.wearingFan()&&Events.pose==2?') if False else s
s=s.replace('  static Mesh[] load(){','''  static Mesh[] wardrobe(){
   try(var f=new DataInputStream(new BufferedInputStream(Rudbeckia.class.getResourceAsStream("/assets/rudbeckia/crimson.bin")))){
    Mesh[] list=new Mesh[16];
    for(int part:new int[]{2,3,4,5,8,12})list[part]=new Mesh(f,part);
    if(f.read()!=-1)throw new IOException("Trailing outfit data");
    return list;
   }catch(IOException ex){throw new UncheckedIOException(ex);}
  }
  static Mesh[] load(){''')
s=s.replace('static final Mesh[] meshes=Mesh.load();','''static final Mesh[] meshes=Mesh.load();
  static final Mesh[] crimsonMeshes=Mesh.wardrobe();
  static Mesh outfitMesh(int slot){
   return Events.crimson&&crimsonMeshes[slot]!=null?crimsonMeshes[slot]:meshes[slot];
  }''')
s=s.replace('  final ModelPart[] parts;', '''  static final RenderType crimsonFabric=RenderType.m_110458_(new ResourceLocation("rudbeckia","textures/crimson.png"));
  final ModelPart[] parts;''')
s=s.replace('6*java.util.Arrays.stream(meshes).mapToInt(m->m.weight.length).max().orElseThrow()', '6*max(java.util.Arrays.stream(meshes).mapToInt(m->m.weight.length).max().orElseThrow(),java.util.Arrays.stream(crimsonMeshes).filter(java.util.Objects::nonNull).mapToInt(m->m.weight.length).max().orElseThrow())')
s=s.replace('Mesh m=meshes[12];','Mesh m=outfitMesh(12);').replace('Mesh mesh=meshes[slot];','Mesh mesh=outfitMesh(slot);')
s=s.replace('VertexConsumer buf=buffers.m_6299_(silk);','VertexConsumer buf=buffers.m_6299_(silk);')
# Acquire the current buffer immediately before each garment/head group, avoiding a stale VertexConsumer.
s=s.replace('    draw(2,body,null,buf,light,false);','    VertexConsumer garment=buffers.m_6299_(Events.crimson?crimsonFabric:silk);\n    draw(2,body,null,garment,light,false);')
s=s.replace('draw(5,body,root,buf,light,false);if(!Events.grand)draw(8,body,root,buf,light,false);','draw(5,body,root,garment,light,false);if(!Events.wearingGrand())draw(8,body,root,garment,light,false);')
s=s.replace('    float tick=time%191f;', '    buf=buffers.m_6299_(silk);\n    float tick=time%191f;')
s=s.replace('     draw(k,stack.m_85850_(),root,buf,light,false);','     buf=buffers.m_6299_(Events.crimson?crimsonFabric:silk);\n     draw(k,stack.m_85850_(),root,buf,light,false);')
s=s.replace('if(carry>.02f&&(k==3?1:-1)==arm)','if(!Events.crimson&&carry>.02f&&(k==3?1:-1)==arm)')
s=s.replace('if(shoulderDrop==0)legs(root,buf,light,stride,move,who);','if(shoulderDrop==0)legs(root,buffers.m_6299_(Events.crimson?crimsonFabric:silk),light,stride,move,who);')
s=s.replace('if(Events.grand){','if(Events.wearingGrand()){')
# Motion setup shared with the Crimson dress, still keep Grand geometry only for Outfit I.
s=s.replace('   if(Events.wearingGrand()){\n    var movement=','   if(Events.wearingGrand()||Events.crimson){\n    var movement=')
s=s.replace('if(slot==5&&Events.grand&&z>0)','if(slot==5&&Events.wearingGrand()&&z>0)')
s=s.replace('boolean outer=slot==8||slot>=13;','boolean outer=!Events.crimson&&(slot==8||slot>=13);')
s=s.replace('if(Events.grand)theta=','if(Events.wearingGrand()||Events.crimson)theta=')
s=s.replace('      if(Events.wearingGrand()){','      if(Events.wearingGrand()||Events.crimson){')
s=s.replace('float softness=slot==15?','float softness=Events.crimson?.42f:slot==15?')
s=s.replace('float follow=slot==15?','float follow=Events.crimson?.48f:slot==15?')
s=s.replace('float response=slot==15?','float response=Events.crimson?midTurn:slot==15?')
s=s.replace('if(!Events.grand)base.m_252943_()', 'if(!Events.wearingGrand()&&!Events.crimson)base.m_252943_()')
# ensure hands can lift the dress even if original fan remains toggled
p.write_text(s)
p=Path('out/assets/rudbeckia/lang/en_us.json');j=json.loads(p.read_text());j['key.rudbeckia.outfit']='Switch outfit (Aristocrat / Crimson)';p.write_text(json.dumps(j,indent=2))
p=Path('out/META-INF/mods.toml');p.write_text(p.read_text().replace('version="4.2.2"','version="5.0.0"').replace('Vespers','Wardrobe').replace('G switches between Classic and Grand.', 'J switches outfits. G switches between Classic and Grand on Outfit I.'))
p=Path('package.py');p.write_text(p.read_text().replace('Rudbeckia-4.2.2-Forge-1.20.1.jar','Rudbeckia-VV1.0-Forge-1.20.1.jar').replace('len(files)==15','len(files)==17'))
