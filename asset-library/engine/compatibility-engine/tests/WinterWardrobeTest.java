package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import static dev.finestfashion.Wardrobe.*;
import net.minecraftforge.client.event.*;
import net.minecraft.client.KeyMapping;

/** Check the shipped winter catalog, in addition to the generic probe. */
public class WinterWardrobeTest extends WardrobeCheck.Scenario {
 void verify(){
  Setup.layers(new EntityRenderersEvent.AddLayers());
  d=Events.active.get(EntityRenderersEvent.AddLayers.current);
  step(); assert !Events.worn;
  press(Events.toggle);frame();
  press(Events.outfitKey);frame();
  for(int i=0;i<ids.length;i++){press(Events.outfitKey);if(current.winter)break;}
  assert current.winter && state()==(HAIR|OUTER|GLOVES|HAT);
  Events.Press[] keys={Events.styleKey,Events.hairKey,Events.gloveKey,Events.stoleKey,hat};
  int max=0;
  for(int k=0;k<32;k++){
   int bits=k^(k>>1);
   for(int j=0;j<5;j++)if(((state()^bits)&(1<<j))!=0)press(keys[j]);
   assert state()==bits&&!d.furOn();
   int[] seen=new int[18];
   for(var part:current.parts)if(part.visible(state()))seen[part.slot]++;
   // Front, closed back and one crown: the full one without the bonnet, the flat one under it.
   assert seen[1]==((bits&HAT)==0?0:1)+((bits&HAIR)==0?0:3);
   assert seen[2]==((bits&OUTER)==0?1:4);
   assert seen[3]==1&&seen[4]==1&&seen[5]==1;
   assert seen[6]==seen[7]&&seen[7]==((bits&HAIR)==0?0:1);
   assert seen[12]==1&&seen[16]==1&&seen[17]==1;
   p.crouch=true; frame();p.crouch=false;
   max=Math.max(max,frame()/4);
  }
  press(Events.hairKey);press(Events.stoleKey);press(Events.styleKey);
  p.run=true;
  for(int i=0;i<22;i++){p.z+=.28;p.f_20883_+=4;step();frame();}
  assert d.grips[0]>.1f&&d.grips[1]>.1f;
  press(Events.fanKey);press(Events.poseKey);
  for(int i=0;i<22;i++){p.z+=.28;step();frame();}
  assert d.carry>.9f&&Math.min(d.grips[0],d.grips[1])<.1f&&Math.max(d.grips[0],d.grips[1])>.1f;
  p.run=false;
  int saved=state();int pose=Events.wearingPose();
  for(int i=0;i<ids.length+2;i++){press(Events.outfitKey);frame();}
  assert current.winter&&saved==state()&&pose==Events.wearingPose();
  press(Events.toggle);assert !Events.worn;
  System.out.println("Winter passed 32 loadouts upright and crouched, sprint grips, fan and return. Peak upright quads without fan: "+max);
 }
 public static void main(String[] args){new WinterWardrobeTest().verify();}
}
