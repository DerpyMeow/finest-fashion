package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import static dev.finestfashion.Wardrobe.*;
import net.minecraftforge.client.event.*;
import net.minecraft.client.KeyMapping;

public class CelestialCheck extends WardrobeCheck.Scenario {
 @Override int frame(){
  int size=super.frame();
  if(current!=null&&ids[index].equals("celestial")){
   assert current.replaces(0)&&foreign==0:"Foreign material vertices "+foreign;
   int t=tick%191;
   boolean shut=t==73||t==74||t==179||t==180;
   assert (shut?closedFace:openFace)==28*20*4&&(shut?openFace:closedFace)==0:"Portrait tiles "+openFace+" / "+closedFace;
  }
  return size;
 }
 void verify(){
  Setup.layers(new EntityRenderersEvent.AddLayers());
  d=Events.active.get(EntityRenderersEvent.AddLayers.current);
  step();assert !Events.worn;
  press(Events.toggle);frame();press(Events.outfitKey);frame();
  for(int i=0;i<ids.length;i++){press(Events.outfitKey);if(ids[i].equals("celestial"))break;}
  assert ids[index].equals("celestial")&&state()==(HAIR|GLOVES|HAT|VEIL);
  tick=73;frame();double first=brilliance;int inlays=sparks;
  tick=96;frame();assert sparks==inlays&&sparks==16*(14+4*(10+9+16))&&Math.abs(brilliance-first)>0.01;
  int gown=frame();press(Events.stoleKey);assert frame()==gown&&!d.furOn();press(Events.stoleKey);
  int peak=0;
  Events.Press[] keys={Events.styleKey,Events.hairKey,Events.gloveKey,hat,veil};
  int[] flag={GRAND,HAIR,GLOVES,HAT,VEIL};
  for(int k=0;k<32;k++){
   int bits=(k&7)+2*(k&24);
   for(int j=0;j<5;j++)if(((state()^bits)&flag[j])!=0)press(keys[j]);
   assert state()==bits&&!d.furOn();
   int[] seen=new int[18];
   for(var part:current.parts)if(part.visible(state()))seen[part.slot]++;
   for(int slot:new int[]{0,4,6,7,12,16,17})assert seen[slot]==1;
   assert seen[3]==2&&seen[5]==2&&seen[8]==5&&seen[9]==0;
   assert seen[1]==4+((bits&HAT)>0?1:0);
   assert seen[2]==3+((bits&VEIL)>0?1:0);
   peak=Math.max(peak,frame()/4);assert peak<=65000&&alpha==0&&sparks==inlays;
   p.crouch=true;step();frame();assert alpha==0;p.crouch=false;step();
  }
  p.run=true;
  for(int i=0;i<25;i++){p.z+=.28;p.f_20883_+=6;step();frame();}
  assert d.grips[0]>.1f&&d.grips[1]>.1f;
  press(Events.fanKey);press(Events.poseKey);
  for(int i=0;i<24;i++){p.z+=.28;p.f_20883_-=6;step();frame();}
  assert d.carry>.9f&&Math.min(d.grips[0],d.grips[1])<.1f&&Math.max(d.grips[0],d.grips[1])>.1f;
  p.run=false;for(int i=0;i<36;i++)step();frame();
  assert d.grips[0]==0&&d.grips[1]==0;
  for(int i=0;i<4;i++){
   press(Events.poseKey);for(int j=0;j<13;j++)step();
   p.crouch=true;step();int dressed=frame();assert alpha>0&&sparks==inlays;
   press(veil);int bare=frame();assert dressed>bare&&alpha>0;
   press(veil);assert frame()==dressed&&!d.furOn();p.crouch=false;
  }
  int saved=state(),pose=Events.wearingPose();
  for(int i=0;i<ids.length+2;i++){press(Events.outfitKey);frame();}
  assert ids[index].equals("celestial")&&state()==saved&&Events.wearingPose()==pose;
  press(Events.toggle);assert !Events.worn;
  System.out.println("Celestial passed blink, star pulses, 32 settings standing and crouched, both grips, fan poses and return. Peak without fan "+peak+" quads");
 }
 public static void main(String[] args){new CelestialCheck().verify();}
}
