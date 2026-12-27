package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import static dev.finestfashion.Wardrobe.*;
import net.minecraftforge.client.event.*;
import net.minecraft.client.KeyMapping;
import org.joml.Vector3f;

/** PV3: every setting, the rope pose and its fallbacks, fan memory and return. */
public class AccusedCheck extends WardrobeCheck.Scenario {
 @Override int frame(){
  int size=super.frame();
  if(current!=null&&ids[index].equals("accused")){
   assert foreign==0:"Foreign material vertices "+foreign;
   int t=tick%191;boolean shut=t==73||t==74||t==179||t==180;
   assert (shut?closedFace:openFace)==28*20*4&&(shut?openFace:closedFace)==0;
   assert sparks==0&&!d.furOn();
  }
  return size;
 }
 void rest(int n){for(int i=0;i<n;i++){step();frame();}}
 /** The connector must start inside one knot and end inside the other. */
 void joined(){
  assert d.tie==1&&d.amount==1&&d.carry==0;
  Vector3f a=d.knots[0],b=d.knots[1];
  float gap=16*(float)Math.sqrt((a.x-b.x)*(a.x-b.x)+(a.y-b.y)*(a.y-b.y)+(a.z-b.z)*(a.z-b.z));
  assert gap>.4f&&gap<4.5f:"Wrists "+gap+" apart";
  var cords=new java.util.ArrayList<float[]>();
  Events.before(new RenderLivingEvent.Pre<>());
  d.m_6494_(stack,type->(x,y,z,r,g,bl,al,u,v,o,l,nx,ny,nz)->{if(u<.25f&&v>=.75f)cords.add(new float[]{x,y,z});},137,p,tick,p.run?1:0,.5f,tick,0,0);
  Events.after(new RenderLivingEvent.Post<>());
  // The connector is drawn last. Compare its ends with the separately posed knots only.
  int loop=current.rope.mesh.index.length,wraps=cords.size()-loop;
  assert wraps>2000:"Wraps missing "+wraps;
  float[] near={9,9};float low=-99,high=-99;
  for(int i=0;i<cords.size();i++){
   float[] c=cords.get(i);
   if(i<wraps){near[0]=Math.min(near[0],far(c,a));near[1]=Math.min(near[1],far(c,b));high=Math.max(high,c[1]);}
   else low=Math.max(low,c[1]);
  }
  assert near[0]<.32f&&near[1]<.32f:"Rope ends float "+near[0]+" "+near[1];
  assert low>high:"The loop hangs below both wraps";
 }
 static float far(float[] c,Vector3f q){return 16*(float)Math.sqrt((c[0]-q.x)*(c[0]-q.x)+(c[1]-q.y)*(c[1]-q.y)+(c[2]-q.z)*(c[2]-q.z));}
 static boolean here(){return current!=null&&ids[index].equals("accused");}
 void apart(String why){assert d.tie==0:why;}
 void verify(){
  Setup.layers(new EntityRenderersEvent.AddLayers());
  d=Events.active.get(EntityRenderersEvent.AddLayers.current);
  step();press(Events.toggle);frame();press(Events.outfitKey);
  for(int i=0;i<ids.length;i++){press(Events.outfitKey);if(ids[i].equals("accused"))break;}
  assert ids[index].equals("accused")&&index==4&&state()==HAIR&&!Events.wearingFan();
  int plain=frame();
  assert current.rope!=null&&has(OUTER)&&!has(GLOVES)&&!has(HAT)&&!has(VEIL);
  for(int i=0;i<index;i++)assert new Wardrobe(ids[i]).rope==null:"Rope leaked into "+ids[i];
  for(Events.Press k:new Events.Press[]{Events.gloveKey,hat,veil}){press(k);assert frame()==plain;press(k);}
  // All 64 geometry masks, standing and crouched.
  int peak=0;Events.Press[] keys={Events.styleKey,Events.hairKey,Events.gloveKey,Events.stoleKey,hat,veil};
  for(int bits=0;bits<64;bits++){
   for(int j=0;j<6;j++)if(((state()^bits)>>j&1)!=0)press(keys[j]);
   assert state()==bits;
   int[] seen=new int[19];
   for(var part:current.parts)if(part.visible(state()))seen[part.slot]++;
   boolean on=(bits&OUTER)!=0;
   int[] want={1,1,4,on?2:1,on?2:1,2,1,2,0,0,0,0,1,0,0,0,1,1,on?1:0};
   for(int slot=0;slot<19;slot++)assert seen[slot]==(slot==1?2:want[slot]):"Slot "+slot+" "+seen[slot];
   rest(12);if(on)joined();else apart("Rope off");
   peak=Math.max(peak,frame()/4);assert peak<=65000&&alpha==0;
   p.crouch=true;rest(8);apart("Crouch");assert alpha==0;p.crouch=false;rest(2);
  }
  for(int j=0;j<6;j++)if(((state()^HAIR)>>j&1)!=0)press(keys[j]);
  rest(12);apart("Off");assert frame()==plain;
  // Walking keeps the hands joined. Turning, strafing and reversing cannot separate the ends.
  press(Events.stoleKey);rest(12);joined();
  for(int i=0;i<40;i++){p.z+=i<20?.2:-.13;p.x+=i%20<10?.1:-.1;p.f_20883_+=i<20?14:-17;step();frame();joined();}
  rest(6);
  // Every fallback releases the pose, hides the rope, then resumes.
  Runnable[] start={()->p.run=true,()->p.crouch=true,()->p.ride=true,()->p.ground=false,()->p.using=true,()->p.main.empty=false};
  Runnable[] stop={()->p.run=false,()->p.crouch=false,()->p.ride=false,()->p.ground=true,()->p.using=false,()->p.main.empty=true};
  String[] name={"Sprint","Crouch","Ride","Jump","Use item","Held item"};
  for(int i=0;i<start.length;i++){
   start[i].run();float was=d.tie;int with=frame();
   for(int k=0;k<14;k++){if(p.run)p.z+=.28;step();frame();assert d.tie<=was+1e-5f&&was-d.tie<.62f:name[i]+" jumps";was=d.tie;}
   apart(name[i]);assert count<with:name[i]+" keeps rope";
   if(i==0)assert d.grips[0]>.5f&&d.grips[1]>.5f:"Normal skirt lift";
   stop[i].run();for(int k=0;k<34;k++){step();frame();assert d.tie>=was-1e-5f;was=d.tie;}
   joined();
  }
  // Stepping down a ledge is too brief to release it.
  p.ground=false;step();step();p.ground=true;step();frame();joined();
  // The rope hides the chosen fan, remembers pose and returns it.
  press(Events.stoleKey);rest(14);press(Events.fanKey);press(Events.poseKey);press(Events.poseKey);rest(20);
  assert d.carry==1&&alpha>0&&Events.wearingPose()==2;
  press(Events.stoleKey);
  for(int i=0;i<24;i++){step();frame();assert d.carry==0||d.tie==0:"Fan and rope share a hand";}
  joined();assert alpha==0&&Events.wearingFan()&&Events.wearingPose()==2;
  int saved=state();
  for(int i=0;i<ids.length+2;i++){press(Events.outfitKey);frame();if(!here()&&!muff())apart("Another outfit");}
  assert ids[index].equals("accused")&&state()==saved&&Events.wearingPose()==2;
  rest(14);joined();
  press(Events.toggle);press(Events.toggle);frame();assert d.tie<.1f:"Re-equipped";rest(14);joined();
  press(Events.stoleKey);
  for(int i=0;i<30;i++){step();frame();assert d.carry==0||d.tie==0:"Fan and rope share a hand";}
  assert d.carry==1&&alpha>0&&Events.wearingPose()==2;
  for(int i=0;i<4;i++){press(Events.poseKey);rest(12);assert d.carry==1&&alpha>0;p.crouch=true;rest(3);assert alpha>0;p.crouch=false;}
  System.out.println("Accused passed blink, 64 settings standing and crouched, joined rope while moving, "+start.length+" fallbacks, fan memory and return. Peak without fan "+peak+" quads");
 }
 public static void main(String[] args){new AccusedCheck().verify();}
}
