from pathlib import Path
s=Path('../part1/Verdict.java').read_text().replace('import dev.mian.ronova.platform.Services;', 'import dev.mian.ronova.platform.Services;\nimport dev.mian.ronova.net.*;')
s=s.replace(' public ResourceLocation id()', ''' public static final ResourceLocation GESTURE=Ronova.id("decree_gesture");
 static void signal(ServerPlayer p,int phase){
  if(!p.m_213877_())RonovaNetworking.sendFxAround(p,p,new AbilityFxPayload(GESTURE,p.m_19879_(),p.m_20182_(),new Vec3(phase,0,0)));
 }
 public ResourceLocation id()''')
s=s.replace('ready.put(id,clock+6);','signal(p,1);ready.put(id,clock+6);').replace('pending.put(id,mark);','pending.put(id,mark);signal(p,0);').replace('pending.remove(id);if(p.m_6084_()','pending.remove(id);signal(p,1);if(p.m_6084_()').replace('   message(p,m.m_6084_()?', '   signal(p,m.m_6084_()?1:2);\n   message(p,m.m_6084_()?')
Path('Verdict.java').write_text(s)
