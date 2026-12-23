from pathlib import Path
def patch(name,pairs):
 s=Path('../part4/'+name).read_text()
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 Path(name).write_text(s)
patch('Verdict.java',[('Abilities.register(new Harvest());','Abilities.register(new Harvest());Abilities.register(new Reversal(true));Abilities.register(new Reversal(false));')])
patch('Harvest.java',[('static void register(){','static void register(){Reversal.events();'),('if(deaths.size()<96','if(!Reversal.returned(m)&&deaths.size()<96'),('static void reset(){','static void reset(){Reversal.reset();'),('static void forget(ServerPlayer p){','static void forget(ServerPlayer p){Reversal.forget(p);'),('static void tick(){','static void tick(){Reversal.tick();'),('String gone=','Reversal.forget(p);String gone='),('items.add(best.kind);','Reversal.forget(p);items.add(best.kind);')])
patch('VerdictKey.java',[('static KeyMapping key,thread,collect;','static KeyMapping key,thread,collect,echo,restore;\n static boolean echoHeld,restoreHeld;'),('  bus.onClientTick','''  echo=bus.registerKey(new KeyMapping("key.ronova.echo",InputConstants.Type.KEYSYM,74,"key.category.ronova.ronova"));
  restore=bus.registerKey(new KeyMapping("key.ronova.reversal",InputConstants.Type.KEYSYM,75,"key.category.ronova.ronova"));
  bus.onClientTick'''),(' static void tick(Minecraft mc){',''' static boolean press(Minecraft mc,KeyMapping k,boolean held,boolean shade){
  if(k==null)return false;
  boolean tap=k.m_90859_(),down=k.m_90857_();while(k.m_90859_()){}
  if(tap&&!held&&mc.f_91074_!=null&&mc.f_91080_==null&&ClientRonovaStatus.is(mc.f_91074_))
   CameraAim.send(mc,new AbilityRequestPayload(shade?dev.mian.ronova.ability.Reversal.ECHO:dev.mian.ronova.ability.Reversal.RESTORE,false));
  return down;
 }
 static void tick(Minecraft mc){
  echoHeld=press(mc,echo,echoHeld,true);
  restoreHeld=press(mc,restore,restoreHeld,false);''')])
patch('compile',[('Threads.java','Reversal.java')])
patch('pack.py',[('Part-4','Part-5'),('len(patch)==7','len(patch)==8'),('data["key.ronova.souls"]="Claim Soul / Release Soul"','data["key.ronova.echo"]="Summon / Dismiss Spectral Echo";data["key.ronova.reversal"]="Reversal of Fate (Consuming Soul)"'),('len(changed)==4','4<=len(changed)<=7')])
patch('check',[('Part-4','Part-5')])
