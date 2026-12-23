package dev.mian.ronova.client;
import net.minecraft.client.*;
public class KeyTest{
 public static void main(String[] args){
  Minecraft mc=new Minecraft();mc.f_91074_=new net.minecraft.client.player.LocalPlayer();
  KeyMapping k=VerdictKey.key=new KeyMapping("",null,86,"");
  k.down=true;k.clicks=1;VerdictKey.tick(mc);assert CameraAim.sent==1;
  k.clicks=4;VerdictKey.tick(mc);assert CameraAim.sent==1;
  k.down=false;VerdictKey.tick(mc);k.down=true;k.clicks=1;VerdictKey.tick(mc);assert CameraAim.sent==2;
  k.down=false;VerdictKey.tick(mc);mc.f_91080_=new net.minecraft.client.gui.screens.Screen();
  k.clicks=1;VerdictKey.tick(mc);assert CameraAim.sent==2;
  System.out.println("Tap, hold suppression, repeat tap and UI guard OK");
 }
}
