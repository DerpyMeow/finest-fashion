package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import static dev.finestfashion.Wardrobe.*;
import net.minecraftforge.client.event.*;
import net.minecraft.client.KeyMapping;

/** RC1: every setting, unchanged inherited face and hair, one drapery field in motion, floor limit, grips, fan and return. */
public class CouturiereCheck extends WardrobeCheck.Scenario {
 static final int START=GRAND|HAIR|OUTER|HAT;
 static boolean here(){return current!=null&&ids[index].equals("couturiere");}
 void rest(int n){for(int i=0;i<n;i++){step();frame();}}
 int silk;double prints;
 /** Vertices and texture places drawn from the shared original sheet: face and hair. */
 void inherited(){
  silk=0;prints=0;
  Events.before(new RenderLivingEvent.Pre<>());
  d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,o,l,nx,ny,nz)->{if(type==Dress.silk){silk++;prints+=u*3+v*7+u*v*11;}},137,p,tick,p.run?1:0,.5f,tick,0,0);
  Events.after(new RenderLivingEvent.Post<>());
 }
 void until(int phase){while(tick%191!=phase)step();}
 /** All drapery panels in one pose. They must keep their shape, stay above the floor and keep covering the lining. */
 void cloth(String when){
  float limit=when.equals("Turn")||when.equals("Sprint")?1.6f:1.2f;
  Events.before(new RenderLivingEvent.Pre<>());
  var pose=stack.m_85850_();float[] low={-99,-99};
  for(var g:current.parts)if((g.slot==5||g.slot==8)&&g.visible(state())){
   Mesh m=g.mesh;d.panel(g.slot,m,pose,pose,(x,y,z,r,gr,b,a,u,v,o,l,nx,ny,nz)->{low[0]=Math.max(low[0],y*16);low[1]=Math.max(low[1],z*16);},137,false,g);
   float worst=0;
   for(int q=0;q<m.index.length;q+=4)for(int e=0;e<4;e++){
    int a=m.index[q+e],b=m.index[q+(e+1&3)];float was=0,now=0;
    for(int c=0;c<3;c++){float w=(m.v[8*a+c]-m.v[8*b+c])*16,n=(d.temp[6*a+c]-d.temp[6*b+c])*16;was+=w*w;now+=n*n;}
    worst=Math.max(worst,(float)(Math.sqrt(now)-Math.sqrt(was)));
   }
   assert worst<limit:when+": cloth stretches "+worst+" in slot "+g.slot;stretch=Math.max(stretch,worst);
  }
  assert low[0]<24.35f:when+": hem at "+low[0];
  assert low[1]<32:when+": train reaches "+low[1];
  hem=Math.max(hem,low[0]);reach=Math.max(reach,low[1]);
  Events.after(new RenderLivingEvent.Post<>());
 }
 float hem,reach,stretch;
 void verify(){
  Setup.layers(new EntityRenderersEvent.AddLayers());
  d=Events.active.get(EntityRenderersEvent.AddLayers.current);
  step();press(Events.toggle);frame();press(Events.outfitKey);
  assert Events.crimson&&current==null&&Events.crimsonCurls;
  until(30);inherited();int whole=silk;double open=prints;until(73);inherited();double shut=prints;assert shut!=open;
  int locks=0;for(int slot:new int[]{1,6,7})locks+=Dress.crimsonMeshes[slot].index.length;
  for(int i=0;i<ids.length;i++){press(Events.outfitKey);if(here())break;}
  assert here()&&index<ids.length:"In the catalog";
  if(ids.length>1)assert ids[index-1].equals("empress")&&index==6:"Catalog order";
  assert Catalog.card(ids[index]).person()==0&&Catalog.card(ids[index]).title().startsWith("The Rose Couturi"):"Listed under Rudbeckia";
  assert state()==START&&!Events.wearingFan()&&!current.couture&&current.rope==null&&!current.capelet&&!current.fur&&!current.replaces(0);
  assert has(GRAND)&&has(GLOVES)&&has(OUTER)&&has(HAT)&&has(VEIL)&&has(FAN)&&!has(HAIR);
  // Same face and blink as the Crimson Noblewoman. The hat swaps her waves for the updo and nothing remains of either.
  until(30);inherited();assert silk==whole-locks:"Face only below the hat "+silk;
  press(hat);until(30);inherited();assert silk==whole&&Math.abs(prints-open)<1e-6:"Original waves "+silk+" of "+whole;
  until(73);inherited();assert silk==whole&&Math.abs(prints-shut)<1e-6:"Original blink";
  press(hat);until(30);
  int plain=frame();press(Events.hairKey);assert state()==START&&frame()==plain;
  int peak=0;Events.Press[] keys={Events.styleKey,null,Events.gloveKey,Events.stoleKey,hat,veil};
  for(int k=0;k<32;k++){
   int bits=HAIR|(k&1)|(k>>1)<<2;
   for(int j=0;j<6;j++)if(((state()^bits)>>j&1)!=0)press(keys[j]);
   assert state()==bits;
   int[] seen=new int[20];
   for(var q:current.parts)if(q.visible(bits))seen[q.slot]++;
   boolean up=(bits&HAT)!=0;int lace=(bits&GLOVES)!=0?1:0;
   int[] want={0,(up?3:0)+((bits&OUTER)!=0?1:0),2+((bits&VEIL)!=0?1:0),3+lace,3+lace,1,up?1:0,up?1:0,4,0,0,0,1,0,0,0,1,1,0,0};
   for(int slot=0;slot<20;slot++)assert seen[slot]==want[slot]:"Slot "+slot+" "+seen[slot]+" in "+bits;
   rest(3);assert foreign==0&&sparks==0&&alpha>0;peak=Math.max(peak,frame()/4);assert peak<=65000:"Peak "+peak;
   p.crouch=true;rest(3);p.crouch=false;rest(1);
  }
  for(int j=0;j<6;j++)if(((state()^START)>>j&1)!=0)press(keys[j]);
  assert frame()==plain;
  for(int grand=1;grand>=0;grand--){
   if(((state()&GRAND)!=0)!=(grand==1))press(Events.styleKey);
   rest(30);cloth("Idle");
   for(int i=0;i<40;i++){p.z+=.2;step();frame();cloth("Walk");}
   p.run=true;for(int i=0;i<40;i++){p.z+=.28;step();frame();cloth("Sprint");}
   assert d.grips[0]>.9f&&d.grips[1]>.9f:"Both hands lift the drapery";
   p.run=false;rest(20);
   for(int i=0;i<24;i++){p.f_20883_+=i<12?15:-20;step();frame();cloth("Turn");}
   for(int i=0;i<24;i++){p.x+=i<12?.2:-.2;step();frame();cloth("Strafe");}
   p.ground=false;for(int i=0;i<16;i++){p.y+=.3-.04*i;step();frame();cloth("Jump");}p.ground=true;
   p.crouch=true;for(int i=0;i<10;i++){step();frame();cloth("Crouch");}p.crouch=false;
   rest(40);cloth("Settled");
  }
  press(Events.styleKey);assert state()==START;
  press(Events.fanKey);
  for(int style=0;style<2;style++){
   for(int i=0;i<4;i++){press(Events.poseKey);rest(14);assert d.carry==1;p.crouch=true;rest(4);p.crouch=false;rest(2);}
   p.run=true;for(int i=0;i<20;i++){p.z+=.28;step();frame();}
   int held=d.arm>0?0:1;assert d.carry==1&&d.grips[held]==0&&d.grips[1-held]>.9f:"One hand each";
   p.run=false;rest(16);press(hat);
  }
  press(Events.poseKey);int saved=state(),pose=Events.wearingPose();
  for(int i=0;i<ids.length+2;i++){press(Events.outfitKey);frame();}
  assert here()&&state()==saved&&Events.wearingPose()==pose:"Settings are remembered";
  press(Events.fanKey);press(Events.toggle);
  Events.before(new RenderLivingEvent.Pre<>());assert !d.masked:"Normal skin returns";
  System.out.printf("Couturiere passed original face, blink and waves, 32 settings standing and crouched, drapery in 8 movements with both skirts, both grips, 4 fan poses with both hairstyles and return. Peak without fan %d quads, lowest hem %.2f, longest reach %.1f, largest stretch %.2f%n",peak,hem,reach,stretch);
 }
 public static void main(String[] args){new CouturiereCheck().verify();}
}
