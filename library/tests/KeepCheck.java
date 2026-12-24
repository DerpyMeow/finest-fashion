package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import static dev.finestfashion.Wardrobe.*;
import net.minecraftforge.client.event.*;
import java.nio.file.*;

/** Saved choices. Run twice in one folder: -Dround=1 chooses and leaves, -Dround=2 is the next start of the game. */
public class KeepCheck extends WardrobeCheck.Scenario {
 void rest(int n){for(int i=0;i<n;i++){step();frame();}}
 void go(String id){for(int i=0;i<ids.length+2&&!(current!=null&&ids[index].equals(id));i++)press(Events.outfitKey);assert ids[index].equals(id);}
 void verify(){
  Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();
  Path file=Path.of("config/finest_fashion-wardrobe.txt");
  try{
   if(System.getProperty("round").equals("1")){
    assert !Files.exists(file):"Nothing is written before a choice";
    press(Events.toggle);rest(60);assert Events.worn;
    go("sapphire");press(extra);press(hat);go("frost");press(Events.fanKey);press(Events.poseKey);go("mourning");press(hat);rest(60);
    String text=Files.readString(file);assert text.startsWith("worn mourning\n")||text.startsWith("worn mourning\r"):text;
    assert !text.toLowerCase().contains("user")&&text.lines().allMatch(l->l.matches("worn [a-z]+|[a-z]+ [0-9]+ [0-3]")):text;
   }else{
    // Damaged and unknown lines are passed over.
    Files.writeString(file,Files.readString(file)+"removed_outfit 12 1\nfrost x y\n../bad 1 1\n");
    press(Events.toggle);rest(3);assert Events.worn&&ids[index].equals("mourning")&&(state()&HAT)==0:"Last outfit and its bonnet";
    go("sapphire");assert (state()&(HAT|EXTRA))==0:"Sash and hat stay off";go("frost");assert (state()&FAN)!=0&&(state()&OUTER)==0&&Events.wearingPose()==1:"Fan and pose";
    go("verdant");assert state()==(GRAND|HAIR|GLOVES|HAT|VEIL):"Untouched outfits keep their defaults";
   }
  }catch(java.io.IOException e){throw new AssertionError(e);}
  System.out.println("Saved choices, round "+System.getProperty("round")+" passed");
 }
 public static void main(String[] a){new KeepCheck().verify();}
}
