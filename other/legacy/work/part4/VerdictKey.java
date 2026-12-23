package dev.mian.ronova.client;
import com.mojang.blaze3d.platform.InputConstants;
import dev.mian.ronova.ability.Verdict;
import dev.mian.ronova.net.AbilityRequestPayload;
import dev.mian.ronova.platform.Services;
import net.minecraft.client.*;
public final class VerdictKey {
 static KeyMapping key,thread,collect;
 static boolean collectHeld;
 static boolean threadHeld;
 static boolean held;
 public static void install(){
  var bus=Services.Client.HOOKS;
  key=bus.registerKey(new KeyMapping("key.ronova.celestial_decree",InputConstants.Type.KEYSYM,86,"key.category.ronova.ronova"));
  thread=bus.registerKey(new KeyMapping("key.ronova.mortality_threads",InputConstants.Type.KEYSYM,66,"key.category.ronova.ronova"));
  collect=bus.registerKey(new KeyMapping("key.ronova.souls",InputConstants.Type.KEYSYM,72,"key.category.ronova.ronova"));
  bus.onClientTick(VerdictKey::tick);
 }
 static void tick(Minecraft mc){
  if(collect!=null){
   boolean press=collect.m_90859_(),prior=collectHeld;collectHeld=collect.m_90857_();
   while(collect.m_90859_()){}
   if(press&&!prior&&mc.f_91074_!=null&&mc.f_91080_==null&&ClientRonovaStatus.is(mc.f_91074_))
    CameraAim.send(mc,new AbilityRequestPayload(dev.mian.ronova.ability.Harvest.COLLECT,false));
  }
  if(thread!=null){
   boolean pressed=thread.m_90859_(),prior=threadHeld;threadHeld=thread.m_90857_();
   while(thread.m_90859_()){}
   if(pressed&&!prior&&mc.f_91074_!=null&&mc.f_91080_==null&&ClientRonovaStatus.is(mc.f_91074_))
    CameraAim.send(mc,new AbilityRequestPayload(Verdict.THREAD,false));
  }
  boolean down=key.m_90857_(),was=held;held=down;
  if(!key.m_90859_())return;
  while(key.m_90859_()){}
  if(was)return;
  if(mc.f_91074_==null||mc.f_91080_!=null||!ClientRonovaStatus.is(mc.f_91074_))return;
  CameraAim.send(mc,new AbilityRequestPayload(Verdict.ID,false));
 }
}
