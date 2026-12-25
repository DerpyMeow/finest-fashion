package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import static dev.finestfashion.Wardrobe.*;
import net.minecraftforge.client.event.*;
import net.minecraft.client.KeyMapping;

public class PenelopeCheck extends WardrobeCheck.Scenario {
 @Override int frame(){
  int size=super.frame();
  if(current!=null&&ids[index].equals("emerald")){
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
  for(int i=0;i<ids.length;i++){press(Events.outfitKey);if(ids[i].equals("emerald"))break;}
  assert ids[index].equals("emerald")&&state()==HAIR;
  tick=73;frame();tick=76;frame();
  Events.Press[] keys={Events.styleKey,Events.hairKey,Events.gloveKey,Events.stoleKey};
  for(int bits=0;bits<16;bits++){
   for(int j=0;j<4;j++)if(((state()^bits)&(1<<j))!=0)press(keys[j]);
   assert state()==bits&&!d.furOn();
   int[] seen=new int[18];
   for(var part:current.parts)if(part.visible(state()))seen[part.slot]++;
   for(int slot:new int[]{0,3,4,5,6,7,12,16,17})assert seen[slot]==1;
   assert seen[8]==3&&seen[9]==((bits&OUTER)!=0?2:0);
   frame();assert (alpha>0)==((bits&OUTER)!=0);
   assert count/4<=80000;
   p.crouch=true;step();frame();assert (alpha>0)==((bits&OUTER)!=0);p.crouch=false;step();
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
   p.crouch=true;step();int dressed=frame(),lace=alpha;
   press(Events.stoleKey);int bare=frame();assert dressed>bare&&lace>alpha&&alpha>0;
   press(Events.stoleKey);assert frame()==dressed&&!d.furOn();p.crouch=false;
  }
  int saved=state(),pose=Events.wearingPose();
  for(int i=0;i<ids.length+2;i++){press(Events.outfitKey);frame();}
  assert ids[index].equals("emerald")&&state()==saved&&Events.wearingPose()==pose;
  press(Events.toggle);assert !Events.worn;
  System.out.println("Penelope passed blink, separate textures, all 16 fittings with capelet toggles upright and crouched, sprint grip, four fan poses and restoration");
 }
 public static void main(String[] args){new PenelopeCheck().verify();}
}
