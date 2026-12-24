package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import static dev.finestfashion.Wardrobe.*;
import net.minecraftforge.client.event.*;
import net.minecraft.client.KeyMapping;

/** Exercise each Rose Princess outfit combination plus reversible movement and accessories. */
public class RoseCheck extends WardrobeCheck.Scenario {
 void verify(){
  Setup.layers(new EntityRenderersEvent.AddLayers());
  d=Events.active.get(EntityRenderersEvent.AddLayers.current);
  step(); assert !Events.worn;
  press(Events.toggle);frame();press(Events.outfitKey);frame();
  for(int i=0;i<ids.length;i++){press(Events.outfitKey);if(ids[i].equals("rose"))break;}
  assert ids[index].equals("rose") && state()==(HAIR|VEIL);
  int initial=frame();assert alpha>0;
  press(veil);int noVeil=frame();assert alpha==0&&initial>noVeil;
  press(veil);assert frame()==initial;
  Events.Press[] keys={Events.styleKey,Events.hairKey,Events.gloveKey,veil};
  int[] flags={GRAND,HAIR,GLOVES,VEIL};
  for(int k=0;k<16;k++){
   int bits=(k&7)|((k&8)<<2);
   for(int j=0;j<4;j++)if(((state()^bits)&flags[j])!=0)press(keys[j]);
   assert state()==bits&&!d.furOn();
   int[] seen=new int[18];
   for(var part:current.parts)if(part.visible(state()))seen[part.slot]++;
   assert seen[1]==1+((bits&HAIR)==0?0:1);
   assert seen[2]==2&&seen[3]==1&&seen[4]==1&&seen[5]==1&&seen[8]==1;
   assert seen[6]==((bits&HAIR)==0?0:1)&&seen[7]==seen[6]+((bits&VEIL)==0?0:2);
   assert seen[12]==1&&seen[16]==1&&seen[17]==1;
   frame();assert (alpha>0)==((bits&VEIL)!=0);
   p.crouch=true;step();frame();p.crouch=false;step();
  }
  p.run=true;
  for(int i=0;i<23;i++){p.z+=.28;p.f_20883_+=5;step();frame();}
  assert d.grips[0]>.1f&&d.grips[1]>.1f;
  press(Events.fanKey);press(Events.poseKey);
  for(int i=0;i<24;i++){p.z+=.28;p.f_20883_-=6;step();frame();}
  assert d.carry>.9f&&Math.min(d.grips[0],d.grips[1])<.1f&&Math.max(d.grips[0],d.grips[1])>.1f;
  p.run=false;for(int i=0;i<36;i++)step();frame();
  assert d.grips[0]==0&&d.grips[1]==0;
  press(veil);frame();assert alpha>0;
  int saved=state();int pose=Events.wearingPose();
  for(int i=0;i<ids.length+2;i++){press(Events.outfitKey);frame();}
  assert ids[index].equals("rose")&&saved==state()&&pose==Events.wearingPose();
  press(Events.toggle);assert !Events.worn;
  System.out.println("Rose passed 16 settings upright and crouched, both sprint grips, veil, fan and catalog restoration");
 }
 public static void main(String[] args){new RoseCheck().verify();}
}
