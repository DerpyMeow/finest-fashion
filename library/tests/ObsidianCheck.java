package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import static dev.finestfashion.Wardrobe.*;
import net.minecraftforge.client.event.*;
import net.minecraft.client.KeyMapping;

/** AV1: every valid geometry state, reserved values, controls, blink, train motion, both poses and isolation. */
public class ObsidianCheck extends WardrobeCheck.Scenario {
 float low,back;
 float[] last;
 @Override int frame(){
  int size=super.frame();
  if(Couture.active()){
   assert foreign==0&&alpha==0&&sparks==0&&!d.furOn()&&d.carry==0:"Another outfit leaked in";
   int t=tick%191;boolean shut=t==73||t==74||t==179||t==180;
   assert (shut?closedFace:openFace)==current.single(0,null).index.length&&(shut?openFace:closedFace)==0:"Blink tiles";
  }
  return size;
 }
 /** Vertex positions of the shown train, for floor and continuity checks. */
 float[] train(){
  var list=new java.util.ArrayList<float[]>();low=back=-99;
  Events.before(new RenderLivingEvent.Pre<>());
  d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,o,l,nx,ny,nz)->list.add(new float[]{x*16,y*16,z*16}),137,p,tick,p.run?1:0,.5f,tick,0,0);
  Events.after(new RenderLivingEvent.Post<>());
  float[] all=new float[list.size()*3];int n=0;
  for(float[] q:list){for(float c:q)all[n++]=c;low=Math.max(low,q[1]);back=Math.max(back,q[2]);}
  return all;
 }
 float jump(float[] now){
  float far=0;if(last!=null&&last.length==now.length)for(int i=0;i<now.length;i++)far=Math.max(far,Math.abs(now[i]-last[i]));
  last=now;return far;
 }
 void rest(int n){for(int i=0;i<n;i++)step();frame();}
 void set(int flags){current.flags=flags;}
 Couture flow(){return Events.motion.flow;}
 void stroll(int n){for(int i=0;i<n;i++){p.z+=.2;step();}frame();}
 void verify(){
  Setup.layers(new EntityRenderersEvent.AddLayers());
  d=Events.active.get(EntityRenderersEvent.AddLayers.current);
  step();press(Events.toggle);frame();
  int[] before=new int[ids.length+2];
  while(!(current!=null&&ids[index].equals("obsidian"))){before[worn()+2]=state();press(Events.outfitKey);}
  final int start=Couture.GLOVES|Couture.TEARS|Couture.NECKLACE|Couture.EARRINGS;
  assert index==5&&index==ids.length-1&&state()==start&&!current.walk&&!current.hold;
  for(int i=0;i<index;i++)assert !new Wardrobe(ids[i]).couture:"Couture controls leaked into "+ids[i];
  // Reserved selector values fall back, and valid ones are left alone.
  int legal=0;
  for(int raw=0;raw<256;raw++){
   int v=Couture.valid(raw);boolean ok=(raw&3)!=3&&(raw&12)!=12;
   assert Couture.train(v)<3&&Couture.hood(v)<3&&(v&240)==(raw&240)&&(!ok||v==raw);if(ok)legal++;
  }
  assert legal==144;
  // Each key changes its own item only. Two selectors return after three presses.
  KeyMapping[] keys={Events.styleKey,Wardrobe.hat,Events.gloveKey,Events.hairKey,Wardrobe.veil,Events.stoleKey};
  int[] owns={3,12,Couture.GLOVES,Couture.TEARS,Couture.NECKLACE,Couture.EARRINGS};
  for(int raw=0;raw<256;raw++){
   if(Couture.valid(raw)!=raw)continue;
   for(int k=0;k<keys.length;k++){
    set(raw);int turns=k<2?3:2;
    for(int i=1;i<=turns;i++){press(keys[k]);assert ((state()^raw)&~owns[k])==0&&Couture.valid(state())==state();assert (state()==raw)==(i==turns);}
   }
  }
  // All geometry, standing and crouched. Exactly one train and at most one hood.
  int peak=0;
  for(int raw=0;raw<256;raw++){
   if(Couture.valid(raw)!=raw)continue;
   set(raw);int[] seen=new int[20];int quads=0;
   for(var part:current.parts)if(part.visible(raw)){seen[part.slot]++;quads+=part.mesh.index.length/4*(part.slot==12?2:1);}
   int hood=Couture.hood(raw)==2?0:1;
   int[] want=new int[20];want[0]=1;want[1]=3+((raw&Couture.EARRINGS)!=0?1:0)+((raw&Couture.TEARS)!=0?1:0);
   want[2]=3+((raw&Couture.NECKLACE)!=0?1:0);want[3]=want[4]=2;want[5]=3;want[12]=1;want[19]=hood+1;
   for(int s=0;s<20;s++)assert seen[s]==want[s]:"State "+raw+" slot "+s+" has "+seen[s];
   step();assert frame()/4==quads:"Drawn "+count/4+" expected "+quads;peak=Math.max(peak,quads);
   p.crouch=true;step();frame();p.crouch=false;step();
  }
  assert peak<=65000;
  // Anchors match the shapes: fixed sheath, bending throat, and a rim where the holding hand expects it.
  float rim=99;int still=0;
  for(var part:current.parts){
   float[] v=part.mesh.v,a=part.fit;if(a==null)continue;
   int n=v.length/8;float top=99,high=0,seam=0;
   for(int i=0;i<n;i++)top=Math.min(top,v[8*i+1]*16);
   for(int i=0;i<n;i++){
    float x=v[8*i]*16,y=v[8*i+1]*16,z=v[8*i+2]*16;
    if(part.slot==5){if(y<10.7f){still++;assert a[6*i]<.001f&&a[6*i+1]==0:"The sheath moves at "+y;}}
    else if(part.on==0&&part.off==0){high=Math.max(high,a[2*i]);if(y>.3f){seam++;assert a[2*i]==0:"Throat leaves the chest";}}
    else if(part.off!=0)rim=Math.min(rim,(float)Math.sqrt(Math.pow(x-Couture.RIM_X,2)+Math.pow(y-Couture.RIM_Y,2)+Math.pow(z-Couture.RIM_Z,2)));
   }
   if(part.slot==Couture.HOOD&&part.on==0&&part.off==0)assert high==1&&seam>20:"Throat";
  }
  assert rim<.45f:"Rim is "+rim+" from the hand target";assert still>50;
  // Trains share one front. Each is clearly longer than the last, and none sinks below the floor.
  float[] reach=new float[3];
  for(int t=0;t<3;t++){set(start&~3|t);Events.motion.reset(p);rest(3);train();reach[t]=back;assert low<=24:"Below the floor "+low;}
  assert reach[1]>reach[0]+8&&reach[2]>reach[1]+12:"Trains "+java.util.Arrays.toString(reach);
  // A sharp turn sweeps the long train within its limits, without a snap, then it settles.
  set(start|Couture.RUNWAY);Events.motion.reset(p);rest(3);last=null;jump(train());float widest=0;
  for(int i=0;i<100;i++){
   if(i<8)p.f_20883_+=22;
   step();float moved=jump(train());assert moved<16:"Train jumps "+moved+" at "+i;assert low<=24:"Floor "+low;
   for(Spring b:flow().bend)widest=Math.max(widest,Math.abs(b.value));
  }
  assert widest>.15f&&widest<.75f:"Bend "+widest;
  rest(120);for(Spring b:flow().bend)assert Math.abs(b.value)<.03f:"Never settles "+b.value;
  p.f_20883_=0;Events.motion.reset(p);rest(3);
  p.run=true;last=null;for(int i=0;i<40;i++){p.z+=.28;step();float moved=jump(train());assert moved<16:"Sprint jumps "+moved;assert low<=24.1f+.047f*back:"Sprint floor "+low;}
  assert d.grips[0]>.9f&&d.grips[1]>.9f&&d.amount>.9f:"Skirt lift";p.run=false;rest(30);
  // Runway walk: engages while strolling forward and yields to everything else.
  press(Events.fanKey);assert current.walk&&!Events.wearingFan();rest(20);assert flow().walking==0;
  stroll(16);assert flow().walking==1&&flow().holding==0;
  Runnable[] begin={()->p.run=true,()->p.crouch=true,()->p.ride=true,()->p.ground=false,()->p.using=true,()->p.wet=true,()->p.climb=true,()->p.f_20911_=true};
  Runnable[] end={()->p.run=false,()->p.crouch=false,()->p.ride=false,()->p.ground=true,()->p.using=false,()->p.wet=false,()->p.climb=false,()->p.f_20911_=false};
  String[] name={"Sprint","Crouch","Ride","Jump","Use item","Swim","Climb","Attack"};
  for(int i=0;i<begin.length;i++){
   begin[i].run();float was=flow().walking;
   for(int k=0;k<14;k++){p.z+=.2;step();frame();assert was-flow().walking<.36f;was=flow().walking;}
   assert was==0:name[i]+" keeps the runway walk";
   end[i].run();stroll(18);assert flow().walking==1:name[i]+" does not resume";
  }
  for(int i=0;i<14;i++){p.z-=.2;step();}assert flow().walking==0:"Backwards";
  for(int i=0;i<14;i++){p.x+=.2;step();}assert flow().walking==0:"Sideways";
  // Hood pose: idle, raised hood and a free hand only. Both preferences may stay on.
  press(Events.poseKey);assert current.hold;rest(26);assert flow().holding==1&&flow().walking==0;
  frame();assert flow().reach>.99f;
  double posed=sum;press(Events.poseKey);rest(12);assert flow().holding==0;frame();assert Math.abs(sum-posed)>1:"The arm never moved";press(Events.poseKey);rest(26);
  for(int i=0;i<begin.length;i++){
   begin[i].run();float was=flow().holding;for(int k=0;k<12;k++){step();frame();assert was-flow().holding<.36f;was=flow().holding;}
   if(i>0)assert was==0:name[i]+" keeps the hood pose";
   end[i].run();rest(26);assert flow().holding==1:name[i]+" does not resume";
  }
  stroll(20);assert flow().holding==0&&flow().walking==1;rest(30);assert flow().holding==1&&flow().walking==0;
  p.main.empty=false;rest(26);assert flow().holding==1&&flow().side==1:"The other hand is free";
  p.off.empty=false;rest(4);assert flow().holding==0:"Both hands full";p.main.empty=p.off.empty=true;rest(40);assert flow().holding==1;
  press(Wardrobe.hat);rest(12);assert flow().holding==0:"Lowered hood";press(Wardrobe.hat);rest(12);assert flow().holding==0&&current.hold;press(Wardrobe.hat);rest(26);assert flow().holding==1;
  press(Events.gloveKey);frame();press(Events.gloveKey);
  // Settings are remembered. Other outfits keep their own state, and transient poses are cleared.
  set(Couture.EXTENDED|Couture.LOWERED|Couture.TEARS);int kept=state();
  for(int i=0;i<ids.length+2;i++){
   press(Events.outfitKey);frame();
   if(Couture.active())continue;
   assert flow().holding==0&&flow().walking==0;
   if(Events.crimson)assert state()==before[worn()+2]:"Settings changed on "+worn();
  }
  assert Couture.active()&&state()==kept&&current.walk&&current.hold;
  press(Events.toggle);press(Events.toggle);frame();assert state()==kept;
  press(Events.outfitKey);assert !Events.crimson:"Violet follows the last entry";
  System.out.println("Obsidian passed 144 states standing and crouched, reserved values, blink, "+begin.length+" fallbacks for both poses, train sweep and settling. Trains reach "+java.util.Arrays.toString(reach)+". Peak "+peak+" quads");
 }
 public static void main(String[] a){new ObsidianCheck().verify();}
}
