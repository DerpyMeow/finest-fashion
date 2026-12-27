package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.world.entity.HumanoidArm;

/** First person draws the same arm panels as third person, in every setting of every outfit. */
public class ArmCheck extends WardrobeCheck.Scenario {
 int seen;
 RenderArmEvent arm(HumanoidArm side,AbstractClientPlayer who){
  seen=0;
  var e=new RenderArmEvent(stack,type->(x,y,z,r,g,b,a,u,v,o,l,nx,ny,nz)->{
   assert Float.isFinite(x+y+z)&&Math.abs(nx*nx+ny*ny+nz*nz-1)<.002&&u>=0&&u<=1&&v>=0&&v<=1&&l==137&&o==655360;
   // Violet, Crimson and generated outfits each keep their own texture.
   assert type==(Wardrobe.current!=null?type==Wardrobe.current.transparent?type:Wardrobe.current.solid:Events.crimson?Dress.crimsonFabric:Dress.silk);
   seen++;
  },137,who,side);
  Events.arm(e);assert stack.depth==0;return e;
 }
 int expected(int slot){
  if(Wardrobe.current==null)return Dress.outfitMesh(slot).index.length;
  int n=Wardrobe.current.replaces(slot)?0:Dress.outfitMesh(slot).index.length;
  for(var part:Wardrobe.current.parts)if(part.slot==slot&&part.visible(Wardrobe.state())&&!(part.wrap&&d.tie<=0))n+=part.mesh.index.length;
  return n;
 }
 void verify(){
  Setup.layers(new EntityRenderersEvent.AddLayers());
  d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();
  assert !arm(HumanoidArm.RIGHT,p).isCanceled()&&seen==0:"The normal skin arm stays without an outfit";
  press(Events.toggle);
  assert !arm(HumanoidArm.RIGHT,new net.minecraft.client.player.LocalPlayer()).isCanceled()&&seen==0:"Only the wearer";
  int views=0;
  for(int outfit=Wardrobe.VIOLET;outfit<Wardrobe.ids.length;outfit++){
   assert Wardrobe.worn()==outfit;
   for(int bits=0;bits<16;bits++){
    int kept=Couture.active()?Wardrobe.current.flags:-1;
    for(int j=0;j<4;j++)if((bits>>j&1)!=0)Wardrobe.flip(new int[]{Wardrobe.GLOVES,Wardrobe.OUTER,Wardrobe.GRAND,Wardrobe.FAN}[j]);
    for(int k=0;k<14;k++)step();
    frame();double body=sum;int size=count;
    for(int slot=3;slot<5;slot++){
     assert arm(slot==3?HumanoidArm.LEFT:HumanoidArm.RIGHT,p).isCanceled();
     assert seen>400&&seen==expected(slot):"Outfit "+outfit+" arm "+slot+" "+seen;views++;
    }
    // Drawing the first-person arm leaves the third-person model untouched.
    frame();assert count==size&&sum==body;
    // A three-way setting does not return after a second press.
    if(kept>=0){Wardrobe.current.flags=kept;Wardrobe.current.walk=false;continue;}
    for(int j=0;j<4;j++)if((bits>>j&1)!=0)Wardrobe.flip(new int[]{Wardrobe.GLOVES,Wardrobe.OUTER,Wardrobe.GRAND,Wardrobe.FAN}[j]);
   }
   press(Events.outfitKey);
  }
  press(Events.toggle);assert !arm(HumanoidArm.LEFT,p).isCanceled();
  System.out.println("First-person arms passed "+views+" views across all outfits");
 }
 public static void main(String[] a){new ArmCheck().verify();}
}
