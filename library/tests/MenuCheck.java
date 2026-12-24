package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import net.minecraft.client.gui.components.Button;

/** Clicks every menu button on every outfit and compares each item with its key. */
public class MenuCheck extends WardrobeCheck.Scenario {
 static final int[] BIT=Menu.BITS;
 net.minecraft.client.gui.screens.Screen screen(){return net.minecraft.client.Minecraft.m_91087_().f_91080_;}
 Button find(String text){
  for(Object o:screen().widgets)if(o instanceof Button b&&b.f_93624_&&((net.minecraft.network.chat.Component)b.message).text().startsWith(text))return b;
  throw new AssertionError("No button "+text);
 }
 int items(){int n=0;for(int b:BIT)if(Wardrobe.on(b))n|=b;return n;}
 void verify(){
  Setup.layers(new EntityRenderersEvent.AddLayers());
  d=Events.active.get(EntityRenderersEvent.AddLayers.current);
  step();assert screen()==null;press(Events.menuKey);assert screen() instanceof Menu&&!Events.worn&&!screen().m_7043_();
  for(Object o:screen().widgets){Button b=(Button)o;assert b.x+b.w<=320&&b.y+b.h<=240:"Off a small screen";}
  assert !find("Gloves").f_93623_&&!find("No outfit").f_93623_;
  var keys=new net.minecraft.client.KeyMapping[]{Events.styleKey,Events.hairKey,Events.gloveKey,Events.stoleKey,Wardrobe.hat,Wardrobe.veil,Events.fanKey,Wardrobe.extra};
  int clicks=0;
  for(int person=0;person<Menu.PEOPLE.length;person++){
   if(Menu.outfits(person).isEmpty())continue;
   find(Menu.PEOPLE[person]).click();assert Events.worn&&Menu.person(Wardrobe.worn())==person;
   for(int outfit:Menu.outfits(person)){
    find(Menu.title(outfit)).click();assert Wardrobe.worn()==outfit&&!find(Menu.title(outfit)).f_93623_;frame();
    if(Couture.active()){
     Wardrobe w=Wardrobe.current;
     for(int i=0;i<=BIT.length;i++){
      String name=Menu.label(i).split(":")[0]+":";int flags=w.flags;boolean walk=w.walk,hold=w.hold;
      int turns=i<BIT.length&&(BIT[i]==Wardrobe.GRAND||BIT[i]==Wardrobe.HAT)?3:2;
      var seen=new java.util.HashSet<String>();
      for(int k=0;k<turns;k++){
       assert seen.add(Menu.label(i)):"Repeated "+Menu.label(i);
       find(name).click();int after=w.flags;boolean a=w.walk,b=w.hold;frame();clicks++;
       for(int r=1;r<turns;r++)find(name).click();
       press(i==BIT.length?Events.poseKey:keys[i]);assert w.flags==after&&w.walk==a&&w.hold==b:"Key and button differ";
      }
      assert w.flags==flags&&w.walk==walk&&w.hold==hold;
     }
     continue;
    }
    for(int i=0;i<BIT.length;i++){
     Button b=find(Menu.label(i).split(":")[0]+":");int before=items();
     assert b.f_93623_==Wardrobe.has(BIT[i]);
     // A coat has hands for the muff or the fan.
     int other=BIT[i]==Wardrobe.FAN?Wardrobe.OUTER:BIT[i]==Wardrobe.OUTER?Wardrobe.FAN:0;
     if(Wardrobe.muff()&&(before&other)!=0){
      b.click();assert items()==(before^BIT[i]^other):"Muff and fan together";frame();Wardrobe.flip(other);assert items()==before;press(keys[i]);assert items()==(before^BIT[i]^other);Wardrobe.flip(other);assert items()==before;clicks+=2;continue;
     }
     b.click();
     assert items()==(b.f_93623_?before^BIT[i]:before);frame();
     int after=items();b.click();assert items()==before;
     if(b.f_93623_){press(keys[i]);assert items()==after:"Key and button differ";press(keys[i]);clicks+=2;}
    }
    if(!Wardrobe.on(Wardrobe.FAN))find("Fan:").click();
    for(int k=0;k<4;k++){int pose=Events.wearingPose();find("Fan pose").click();assert Events.wearingPose()==(pose+1)%4;step();frame();}
    find("Fan:").click();assert !find("Fan pose").f_93623_;
   }
  }
  // Settings belong to each outfit and survive any jump.
  for(int a=Wardrobe.VIOLET;a<Wardrobe.ids.length;a++)for(int b=Wardrobe.VIOLET;b<Wardrobe.ids.length;b++){
   if(a==b||Menu.person(a)==3||Menu.person(b)==3)continue;
   Menu.wear(a);Wardrobe.flip(Wardrobe.GRAND);int mine=items();
   Menu.wear(b);int other=items();Wardrobe.flip(Wardrobe.HAIR);
   Menu.wear(a);assert items()==mine;Menu.wear(b);assert items()==(Wardrobe.current!=null&&Wardrobe.current.paired?other:other^Wardrobe.HAIR);Wardrobe.flip(Wardrobe.HAIR);
   Menu.wear(a);Wardrobe.flip(Wardrobe.GRAND);
  }
  find("No outfit").click();assert !Events.worn;find("Done").click();assert screen()==null;
  System.out.println("Menu passed "+clicks+" item clicks, all outfit jumps, fan poses, removal and closing");
 }
 public static void main(String[] a){new MenuCheck().verify();}
}
