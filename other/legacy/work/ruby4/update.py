from pathlib import Path
import json
s=Path('../ruby31/Rudbeckia.java').read_text()
s=s.replace('e.register(Events.stoleKey);','e.register(Events.stoleKey);e.register(Events.styleKey);')
s=s.replace('static boolean worn,fan,stole;', '''static final KeyMapping styleKey=new KeyMapping("key.rudbeckia.style",71,"key.categories.rudbeckia");
  static boolean worn,fan,stole,grand;''')
s=s.replace('worn=false;fan=false;','worn=false;grand=false;fan=false;').replace('worn=!worn;motion.reset(p);','worn=!worn;grand=false;motion.reset(p);')
s=s.replace('   while(fanKey','   while(styleKey.m_90859_())if(worn)grand=!grand;\n   while(fanKey')
s=s.replace('  double x,y,z;float yaw;', '''  final Spring train=new Spring(),sweep=new Spring(),sway=new Spring();
  double x,y,z;float yaw;''')
s=s.replace('   hand=delay=0;', '''   train.reset();sweep.reset();sway.reset();
   hand=delay=0;''')
s=s.replace('   int h=freeHand(p);','''   train.advance(trail,.078f,.662f);
   sweep.advance(twist,.083f,.607f);
   sway.advance(lateral,.092f,.61f);
   int h=freeHand(p);''')
s=s.replace('slot==5||slot==8','slot==5||slot==8||slot>=13').replace('case 5,8 ->','case 5,8,13,14,15 ->').replace('new Mesh[13]','new Mesh[16]')
s=s.replace('  final ModelPart[] parts;', '''  static final ResourceLocation grandTexture=new ResourceLocation("rudbeckia","textures/grand.png");
  static final RenderType satin=RenderType.m_110458_(grandTexture), organza=RenderType.m_110473_(grandTexture);
  final ModelPart[] parts;''')
s=s.replace('draw(5,body,root,buf,light,false);draw(8,','draw(5,body,root,buf,light,false);if(!Events.grand)draw(8,')
s=s.replace('  float wind,walk,','  float trainLag,sweepLag,sideLag,billow,flutter;\n  float wind,walk,')
s=s.replace('   if(Events.stole)stole(root,','''   if(Events.grand){
    var movement=Events.motion;
    float f=clamp(partial,0,1);
    trainLag=clamp(movement.train.at(f)/16,-.2f,.44f);
    sweepLag=clamp(movement.sweep.at(f),-.44f,.44f);
    sideLag=clamp(movement.sway.at(f)/16,-.24f,.24f);
    billow=(.0025f+.014f*move)*(float)sin(time*.16f);
    flutter=(.0034f+.018f*move)*(float)sin(time*.22f+.8f);
    stack.m_85836_();
    try{
     parts[2].m_104299_(stack);
     PoseStack.Pose waist=stack.m_85850_();
     VertexConsumer heavy=buffers.m_6299_(satin);
     draw(13,waist,root,heavy,light,false);
     draw(14,waist,root,heavy,light,false);
     draw(15,waist,root,buffers.m_6299_(organza),light,false);
    }finally{stack.m_85849_();}
   }
   if(Events.stole)stole(root,''')
s=s.replace('      boolean outer=slot==8;','      boolean outer=slot==8||slot>=14;')
s=s.replace('      float turnX=','''      float overhang=slot<13?0:ease((z-.19f)/.92f);
      if(slot>=13){
       float follow=slot==13?.78f:slot==14?.46f:.32f;
       theta+=overhang*clamp(sweepLag-theta,-.18f,.18f)*follow;
       theta=clamp(theta,-.5f,.5f);
       pull+=overhang*clamp(trainLag-pull,-.09f,.09f)*follow;
       flow=min(1.41f,flow);
      }
      float turnX=''')
s=s.replace('      base.m_252943_().transform(v[j+5]+theta', '''      if(slot>=13){
       float softness=slot==13?.15f:slot==14?.62f:1;
       float lag=clamp(sideLag-lateral,-.12f,.12f);
       float wave=(billow*edge+flutter*x)*softness;
       dx+=overhang*(lag*.67f+wave+.23f*wind*softness);
       dz+=overhang*(.072f*softness*max(0,trainLag)+wave*.85f);
       dy-=overhang*(max(0,pull)*(.22f+.16f*softness)+abs(theta)*.085f+wave);
       dy=min(dy,(1.484f-y)/max(.03f,w));
      }
      base.m_252943_().transform(v[j+5]+theta''')
s=s.replace('if(slot!=5&&slot!=8)','if(slot!=5&&slot!=8&&slot<13)')
Path('Rudbeckia.java').write_text(s)
for file in ['out/META-INF/mods.toml','package.py']:
 p=Path(file)
 p.write_text(Path('../ruby31',file).read_text().replace('3.1.0','4.0.0').replace('len(files)==14','len(files)==15').replace('K toggles the gown.', 'K toggles Rudbeckia. G switches between Classic and Grand.'))
p=Path('out/assets/rudbeckia/lang/en_us.json')
d=json.loads(p.read_text())
d["key.rudbeckia.style"]="Switch gown style (Classic / Grand)"
p.write_text(json.dumps(d))
