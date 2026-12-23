package dev.mian.ronova.client;
import com.mojang.blaze3d.platform.InputConstants;
import dev.mian.ronova.ability.Verdict;
import dev.mian.ronova.net.AbilityRequestPayload;
import dev.mian.ronova.platform.Services;
import net.minecraft.client.*;
public final class VerdictKey {
 static KeyMapping key;
 static boolean held;
 public static void install(){
  var bus=Services.Client.HOOKS;
  key=bus.registerKey(new KeyMapping("key.ronova.celestial_decree",InputConstants.Type.KEYSYM,86,"key.category.ronova.ronova"));
  bus.onClientTick(VerdictKey::tick);
 }
 static void tick(Minecraft mc){
  boolean down=key.m_90857_(),was=held;held=down;
  if(!key.m_90859_())return;
  while(key.m_90859_()){}
  if(was)return;
  if(mc.f_91074_==null||mc.f_91080_!=null||!ClientRonovaStatus.is(mc.f_91074_))return;
  CameraAim.send(mc,new AbilityRequestPayload(Verdict.ID,false));
 }
}
