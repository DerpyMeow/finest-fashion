package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import static dev.finestfashion.Wardrobe.*;
import net.minecraftforge.client.event.*;
import net.minecraft.client.KeyMapping;

/** TO1: Sapphire Aristocrat, Porcelain Duchess and Rosé Empress. Every setting, drapery in motion, floor limit, grips, fan, wrap and return. */
public class GalaCheck extends WardrobeCheck.Scenario {
 static final String[] NAMES={"sapphire","porcelain","rosempress"};
 static final int[] START={GRAND|HAIR|GLOVES|HAT|VEIL,GRAND|HAIR|GLOVES|HAT|VEIL,GRAND|HAIR|HAT|VEIL},PERSON={4,0,5};
 String id;float hem,reach,stretch;int silk;double prints;
 boolean here(){return current!=null&&ids[index].equals(id);}
 void rest(int n){for(int i=0;i<n;i++){step();frame();}}
 void until(int phase){while(tick%191!=phase)step();}
 void inherited(){
  silk=0;prints=0;
  Events.before(new RenderLivingEvent.Pre<>());
  d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,o,l,nx,ny,nz)->{if(type==Dress.silk){silk++;prints+=u*3+v*7+u*v*11;}},137,p,tick,p.run?1:0,.5f,tick,0,0);
  Events.after(new RenderLivingEvent.Post<>());
 }
 void cloth(String when){
  float limit=when.equals("Turn")||when.equals("Sprint")?1.8f:1.35f;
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
   assert worst<limit:id+" "+when+": cloth stretches "+worst+" in slot "+g.slot;stretch=Math.max(stretch,worst);
  }
  assert low[0]<24.35f:id+" "+when+": hem at "+low[0];
  assert low[1]<32:id+" "+when+": train reaches "+low[1];
  hem=Math.max(hem,low[0]);reach=Math.max(reach,low[1]);
  Events.after(new RenderLivingEvent.Post<>());
 }
 void setup(){
  Setup.layers(new EntityRenderersEvent.AddLayers());
  d=Events.active.get(EntityRenderersEvent.AddLayers.current);
  step();press(Events.toggle);frame();press(Events.outfitKey);
 }
 void check(int n){
  id=NAMES[n];hem=reach=stretch=0;
  while(current!=null)press(Events.outfitKey);
  while(!Events.crimson)press(Events.outfitKey);
  until(30);inherited();int whole=silk;double open=prints;until(73);inherited();double shut=prints;assert shut!=open;
  int locks=0;for(int slot:new int[]{1,6,7})locks+=Dress.crimsonMeshes[slot].index.length;
  for(int i=0;i<ids.length;i++){press(Events.outfitKey);if(here())break;}
  assert here()&&index==7+n:"Catalog order "+id;
  assert Menu.person(index)==PERSON[n]&&!Menu.title(index).equals(id):"Menu entry";
  assert state()==START[n]&&!Events.wearingFan()&&!current.couture&&!current.fur&&current.rope==null&&current.capelet;
  assert current.gala&&current.waves==(n==1)&&current.replaces(0)==(n!=1);
  for(int bit:new int[]{GRAND,HAIR,GLOVES,OUTER,HAT,VEIL,FAN})assert has(bit):id+" lacks "+bit;
  until(30);inherited();
  if(n==1){
   // Rudbeckia keeps her own face, blink and waves. The updo replaces only the hair.
   assert silk==whole&&Math.abs(prints-open)<1e-6:"Original waves "+silk+" of "+whole;
   until(73);inherited();assert Math.abs(prints-shut)<1e-6:"Original blink";
   press(Events.hairKey);until(30);inherited();assert silk==whole-locks:"Face only below the updo "+silk;press(Events.hairKey);
  }else assert silk==0:"New characters draw nothing of the old face";
  int plain=frame(),peak=0,none=0;KeyMapping[] keys={Events.styleKey,Events.hairKey,Events.gloveKey,Events.stoleKey,hat,veil};
  for(int bits=0;bits<64;bits++){
   for(int j=0;j<6;j++)if(((state()^bits)>>j&1)!=0)press(keys[j]);
   assert state()==bits;
   int[] seen=new int[20];for(var q:current.parts)if(q.visible(bits))seen[q.slot]++;
   boolean own=n!=1||(bits&HAIR)==0;
   assert seen[0]==(n==1?0:1)&&seen[9]==((bits&OUTER)!=0?1:0)&&seen[5]>0&&seen[8]>0&&seen[12]==1&&seen[16]==1&&seen[17]==1:id+" slots in "+bits;
   assert (seen[7]>0)==own&&(seen[6]>0)==(own&&(n!=0||(bits&HAIR)!=0)):id+" hair in "+bits;
   rest(3);assert foreign==0&&sparks==0:"Foreign texture";if(n!=1)assert silk==0;peak=Math.max(peak,frame()/4);
   p.crouch=true;rest(3);p.crouch=false;rest(1);
  }
  assert peak<=65000:id+" peak "+peak;
  for(int j=0;j<6;j++)if(((state()^START[n])>>j&1)!=0)press(keys[j]);
  assert frame()==plain;
  for(int grand=1;grand>=0;grand--){
   if(((state()&GRAND)!=0)!=(grand==1))press(Events.styleKey);
   if(grand==1)press(Events.stoleKey);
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
   if(grand==1)press(Events.stoleKey);
  }
  press(Events.styleKey);assert state()==START[n];
  press(Events.fanKey);
  for(int style=0;style<4;style++){
   for(int i=0;i<4;i++){press(Events.poseKey);rest(14);assert d.carry==1;p.crouch=true;rest(4);p.crouch=false;rest(2);}
   p.run=true;for(int i=0;i<20;i++){p.z+=.28;step();frame();}
   int held=d.arm>0?0:1;assert d.carry==1&&d.grips[held]==0&&d.grips[1-held]>.9f:"One hand each";
   p.run=false;rest(16);press(style%2==0?Events.hairKey:Events.stoleKey);
  }
  press(Events.poseKey);int saved=state(),pose=Events.wearingPose();
  for(int i=0;i<ids.length+2;i++){press(Events.outfitKey);frame();}
  assert here()&&state()==saved&&Events.wearingPose()==pose:"Settings are remembered";
  press(Events.fanKey);
  System.out.printf("%s passed 64 settings standing and crouched, drapery in 8 movements with both skirts, both grips, 4 fan poses with each hairstyle and wrap. Peak %d quads, lowest hem %.2f, longest reach %.1f, largest stretch %.2f%n",id,peak,hem,reach,stretch);
 }
 void verify(){
  setup();for(int n=0;n<3;n++)check(n);
  press(Events.toggle);Events.before(new RenderLivingEvent.Pre<>());assert !d.masked:"Normal skin returns";
 }
 public static void main(String[] args){new GalaCheck().verify();}
}
