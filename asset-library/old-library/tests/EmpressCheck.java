package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import static dev.finestfashion.Wardrobe.*;
import net.minecraftforge.client.event.*;
import net.minecraft.client.KeyMapping;

/** SV1: every setting, paired hairstyles, joined flounces in motion, floor limit, fan and return. */
public class EmpressCheck extends WardrobeCheck.Scenario {
 static final int START=GRAND|GLOVES|HAIR|HAT|VEIL;
 @Override int frame(){
  int size=super.frame();
  if(here()){
   // The stole is Ruby's mesh in its own black material. Thumbs join it while the hands hold the ends.
   boolean fur=(state()&OUTER)!=0;int stole=Dress.noirStole.index.length;
   assert d.furOn()==fur&&(fur?foreign>=stole&&foreign<stole+4000:foreign==0):"Foreign material vertices "+foreign;
   int t=tick%191;boolean shut=t==73||t==74||t==179||t==180;
   assert (shut?closedFace:openFace)==28*20*4&&(shut?openFace:closedFace)==0;
   assert alpha==0&&sparks==0&&d.tie==0;
  }
  return size;
 }
 static boolean here(){return current!=null&&ids[index].equals("empress");}
 void rest(int n){for(int i=0;i<n;i++){step();frame();}}
 Part part(int slot){for(var q:current.parts)if(q.slot==slot&&q.visible(state()))return q;throw new AssertionError("No part "+slot);}
 int[][] seams;
 /** Vertices that share a place in the resting gown. They belong to neighbouring strips. */
 int[][] seams(Mesh m){
  var first=new java.util.HashMap<Long,Integer>();var list=new java.util.ArrayList<int[]>();
  for(int i=0;i<m.weight.length;i++){
   long k=0;for(int c=0;c<3;c++)k=k*2097152+Math.round(m.v[8*i+c]*16*2000)+1000000;
   Integer j=first.putIfAbsent(k,i);if(j!=null)list.add(new int[]{j,i});
  }
  return list.toArray(new int[0][]);
 }
 /** Pose the gown alone. Strips must stay joined, unstretched and above the floor. */
 void cloth(String when){
  Part g=part(8);Mesh m=g.mesh;if(seams==null)seams=seams(m);
  assert seams.length>2500:"Strips share "+seams.length+" points";
  Events.before(new RenderLivingEvent.Pre<>());
  var pose=stack.m_85850_();float[] low={-99,0};
  d.panel(8,m,pose,pose,(x,y,z,r,gr,b,a,u,v,o,l,nx,ny,nz)->{low[0]=Math.max(low[0],y*16);low[1]=Math.max(low[1],z*16);},137,false,g);
  for(int[] s:seams)for(int c=0;c<3;c++)assert Math.abs(d.temp[6*s[0]+c]-d.temp[6*s[1]+c])*16<.02f:when+": strips separate";
  assert low[0]<24.35f:when+": hem at "+low[0];
  float worst=0;
  for(int q=0;q<m.index.length;q+=4)for(int e=0;e<4;e++){
   int a=m.index[q+e],b=m.index[q+(e+1&3)];float was=0,now=0;
   for(int c=0;c<3;c++){float w=(m.v[8*a+c]-m.v[8*b+c])*16,n=(d.temp[6*a+c]-d.temp[6*b+c])*16;was+=w*w;now+=n*n;}
   worst=Math.max(worst,(float)(Math.sqrt(now)-Math.sqrt(was)));
  }
  assert worst<1.1f:when+": cloth stretches "+worst;
  assert low[1]<32:when+": train reaches "+low[1];
  Events.after(new RenderLivingEvent.Post<>());
 }
 void verify(){
  Setup.layers(new EntityRenderersEvent.AddLayers());
  d=Events.active.get(EntityRenderersEvent.AddLayers.current);
  step();press(Events.toggle);frame();press(Events.outfitKey);
  for(int i=0;i<ids.length;i++){press(Events.outfitKey);if(here())break;}
  assert here()&&(ids.length==1||index==5&&ids[4].equals("accused")):"Catalog order";
  assert state()==START&&!Events.wearingFan()&&!current.couture&&current.rope==null&&!current.capelet&&current.fur;
  assert has(GRAND)&&has(GLOVES)&&has(OUTER)&&has(HAT)&&has(VEIL)&&has(FAN)&&has(HAIR);
  int plain=frame();press(Events.hairKey);assert frame()<plain:"Earrings";press(Events.hairKey);assert frame()==plain;
  // Same shape as the Crimson Noblewoman's stole, placed on a texture of its own.
  Mesh ruby=Dress.crimsonMeshes[18],noir=Dress.noirStole;assert java.util.Arrays.equals(ruby.index,noir.index)&&ruby.v!=noir.v;
  for(int i=0;i<ruby.v.length;i++){int c=i&7;assert c==3||c==4?Math.abs(noir.v[i]-4*ruby.v[i])<1e-5:noir.v[i]==ruby.v[i];}
  // All 64 geometry masks, standing and crouched. Hair always comes as one complete style.
  int peak=0;Events.Press[] keys={Events.styleKey,Events.hairKey,Events.gloveKey,Events.stoleKey,hat,veil};
  for(int bits=0;bits<64;bits++){
   for(int j=0;j<6;j++)if(((state()^bits)>>j&1)!=0)press(keys[j]);
   assert state()==bits;
   int[] seen=new int[20];
   for(var q:current.parts)if(q.visible(bits))seen[q.slot]++;
   boolean up=(bits&HAT)!=0;int ear=(bits&HAIR)!=0?1:0;
   int[] want={1,3-(up?0:1)+ear,2+((bits&VEIL)!=0?1:0),2,2,1,up?1:0,up?0:2,1,0,0,0,1,0,0,0,1,1,0,0};
   for(int slot=0;slot<20;slot++)assert seen[slot]==want[slot]:"Slot "+slot+" "+seen[slot]+" in "+bits;
   rest(3);{int own=(frame()-foreign)/4;peak=Math.max(peak,own);}assert peak<=65000:"Peak "+peak;
   p.crouch=true;rest(3);p.crouch=false;rest(1);
  }
  for(int j=0;j<6;j++)if(((state()^START)>>j&1)!=0)press(keys[j]);
  assert frame()==plain;
  for(int grand=1;grand>=0;grand--){
   seams=null;if(((state()&GRAND)!=0)!=(grand==1))press(Events.styleKey);
   rest(30);cloth("Idle");
   for(int i=0;i<40;i++){p.z+=.2;step();frame();cloth("Walk");}
   p.run=true;for(int i=0;i<40;i++){p.z+=.28;step();frame();cloth("Sprint");}
   assert d.grips[0]>.9f&&d.grips[1]>.9f:"Both hands lift the skirt";
   p.run=false;rest(20);
   for(int i=0;i<24;i++){p.f_20883_+=i<12?15:-20;step();frame();cloth("Turn");}
   for(int i=0;i<24;i++){p.x+=i<12?.2:-.2;step();frame();cloth("Strafe");}
   p.ground=false;for(int i=0;i<16;i++){p.y+=.3-.04*i;step();frame();cloth("Jump");}p.ground=true;
   p.crouch=true;for(int i=0;i<10;i++){step();frame();cloth("Crouch");}p.crouch=false;
   rest(40);cloth("Settled");
  }
  press(Events.styleKey);assert state()==START;
  // Stole on: both hands hold its ends in every movement, with both hairstyles. Off again: nothing is left of it.
  for(int style=0;style<2;style++){
   int before=frame();press(Events.stoleKey);
   for(int i=0;i<30;i++){p.z+=.2;step();frame();}
   p.run=true;for(int i=0;i<40;i++){p.z+=.28;step();frame();}assert d.furGrip[0]>.9f&&d.furGrip[1]>.9f:"Hands hold the stole";
   p.run=false;for(int i=0;i<24;i++){p.f_20883_+=i<12?15:-20;step();frame();}
   p.crouch=true;rest(8);p.crouch=false;rest(12);
   press(Events.fanKey);for(int i=0;i<4;i++){press(Events.poseKey);rest(14);assert d.carry==1;}press(Events.fanKey);rest(20);
   press(Events.stoleKey);rest(3);assert frame()==before&&d.furGrip[0]==0&&d.furGrip[1]==0:"Stole leaves no trace";press(hat);
  }
  assert state()==START;
  // Four fan poses with both hairstyles, then a run with the other hand on the skirt.
  press(Events.fanKey);
  for(int style=0;style<2;style++){
   for(int i=0;i<4;i++){press(Events.poseKey);rest(14);assert d.carry==1&&d.amount>=0;p.crouch=true;rest(4);assert Events.wearingFan();p.crouch=false;rest(2);}
   p.run=true;for(int i=0;i<20;i++){p.z+=.28;step();frame();}
   int held=d.arm>0?0:1;assert d.carry==1&&d.grips[held]==0&&d.grips[1-held]>.9f:"One hand each";
   p.run=false;rest(16);press(hat);
  }
  press(Events.poseKey);int saved=state(),pose=Events.wearingPose();
  for(int i=0;i<ids.length+2;i++){press(Events.outfitKey);frame();}
  assert here()&&state()==saved&&Events.wearingPose()==pose:"Settings are remembered";
  press(Events.fanKey);press(Events.toggle);
  Events.before(new RenderLivingEvent.Pre<>());assert !d.masked:"Normal skin returns";
  System.out.println("Empress passed blink, 64 settings standing and crouched, joined flounces in 8 movements with both skirts, both grips, 4 fan poses with both hairstyles and return. Peak without fan "+peak+" quads");
 }
 public static void main(String[] args){new EmpressCheck().verify();}
}
