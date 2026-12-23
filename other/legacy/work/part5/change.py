from pathlib import Path
s=Path('../part2/Verdict.java').read_text().replace(' record Sentence(ServerPlayer caster,ServerLevel level,Mob target,long due){}',''' public static final ResourceLocation THREAD=Ronova.id("mortality_thread"),LIGHT=Ronova.id("verdict_light");
 final boolean weaving;
 public Verdict(){this(false);}
 private Verdict(boolean b){weaving=b;}
 record Sentence(ServerPlayer caster,ServerLevel level,List<Mob> targets,long due){}
 static final Map<UUID,Sentence> chosen=new HashMap<>();
 static final Map<UUID,Long> tap=new HashMap<>();
 static void light(ServerPlayer p,int op,Mob m){
  if(p.m_213877_())return;
  RonovaNetworking.sendFxAround(p,p,new AbilityFxPayload(LIGHT,p.m_19879_(),m==null?p.m_20182_():m.m_20182_(),new Vec3(op,m==null?0:m.m_19879_(),0)));
 }''').replace('return ID;', 'return weaving?THREAD:ID;').replace('Abilities.register(new Verdict());','Abilities.register(new Verdict());Abilities.register(new Verdict(true));').replace('pending.clear();','chosen.clear();tap.clear();pending.clear();').replace('forget(ServerPlayer p){','forget(ServerPlayer p){chosen.remove(p.m_20148_());tap.remove(p.m_20148_());')
s=s[:s.index(' public void cast(')]
Path('Verdict.java').write_text(s)
s=Path('../part1/VerdictKey.java').read_text().replace('static KeyMapping key;', 'static KeyMapping key,thread;\n static boolean threadHeld;').replace('  bus.onClientTick','  thread=bus.registerKey(new KeyMapping("key.ronova.mortality_threads",InputConstants.Type.KEYSYM,66,"key.category.ronova.ronova"));\n  bus.onClientTick')
s=s.replace('  boolean down=key.', '''  if(thread!=null){
   boolean pressed=thread.m_90859_(),prior=threadHeld;threadHeld=thread.m_90857_();
   while(thread.m_90859_()){}
   if(pressed&&!prior&&mc.f_91074_!=null&&mc.f_91080_==null&&ClientRonovaStatus.is(mc.f_91074_))
    CameraAim.send(mc,new AbilityRequestPayload(Verdict.THREAD,false));
  }
  boolean down=key.''')
Path('VerdictKey.java').write_text(s)
s=Path('../part2/DecreePose.java').read_text().replace('handlers.put(Verdict.GESTURE','Threads.install(handlers);\n  handlers.put(Verdict.GESTURE').replace('clear(){poses.clear();','clear(){Threads.clear();poses.clear();')
s=s.replace('if(level!=world){clear();world=level;}','if(level!=world){poses.clear();world=level;}')
Path('DecreePose.java').write_text(s)
