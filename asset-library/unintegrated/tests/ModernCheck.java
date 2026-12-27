package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import static dev.finestfashion.Wardrobe.*;
import net.minecraftforge.client.event.*;
import net.minecraft.client.KeyMapping;

/** The wide gowns and the winter coats, one per run (-Dlook=id). Every setting, drapery in motion, floor limit, grips, fan, wrap and return. */
public class ModernCheck extends WardrobeCheck.Scenario {
 /** The ten outfits of 2.1: suits, evening gowns and bridal gowns. */
 static final String[] NAMES={"maison","olive","ermine","peony","camellia","glacier","gobelin","chapel","swan","organza"};
 static final int FIRST=20;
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
 void press(int bit){press(new Events.Press[]{Events.styleKey,Events.hairKey,Events.gloveKey,Events.stoleKey,hat,veil}[bit]);}
 void check(int n){
  id=NAMES[n];hem=reach=stretch=0;
  while(current!=null)press(Events.outfitKey);
  for(int i=0;i<ids.length;i++){press(Events.outfitKey);if(here())break;}
  assert here()&&index==FIRST+n:"Catalog order "+id+" "+index;
  Catalog.Card card=Catalog.card(id);int start=card.defaults();
  assert !card.title().equals(id)&&java.util.List.of("couture","evening","bridal").contains(card.mood()):"Catalog entry";
  assert state()==start&&!Events.wearingFan():"Starts as the card says "+state();
  boolean floor=n>1&&n!=4;assert current.close&&(current.cut>0)==floor:"Cut";
  boolean bouquet=n>6;assert (current.rope!=null)==bouquet&&current.bouquet==bouquet;
  rest(20);int plain=frame(),peak=0;java.util.List<Integer> keys=new java.util.ArrayList<>();for(int j=0;j<6;j++)if(has(1<<j))keys.add(j);
  assert has(HAIR)&&has(FAN)&&(!floor||has(GRAND));
  for(int bits=0;bits<1<<keys.size();bits++){
   for(int j=0;j<keys.size();j++)if((state()>>keys.get(j)&1)!=(bits>>j&1))press((int)keys.get(j));
   int s=state();int[] seen=new int[20];for(var q:current.parts)if(q.visible(s))seen[q.slot]++;
   assert seen[2]>0&&seen[3]>0&&seen[4]>0&&seen[5]>0&&seen[12]>0&&seen[1]+seen[6]+seen[7]>0&&seen[16]==1&&seen[17]==1:id+" slots in "+s;
   assert !bouquet||seen[18]==((s&OUTER)!=0?1:0):"Bouquet in "+s;
   rest(3);assert foreign==0:"Foreign texture "+foreign+" in "+s;assert sparks==0:"Sparks "+sparks+" in "+s;peak=Math.max(peak,frame()/4);
   p.crouch=true;rest(3);p.crouch=false;rest(1);
  }
  assert peak<=95000:id+" peak "+peak;
  for(int j:keys)if(((state()^start)>>j&1)!=0)press(j);
  rest(20);assert frame()==plain&&state()==start:"Back to the start "+state();
  for(int grand=1;grand>=0;grand--){
   if(has(GRAND)&&((state()&GRAND)!=0)!=(grand==1))press(Events.styleKey);
   rest(30);cloth("Idle");
   for(int i=0;i<40;i++){p.z+=.2;step();frame();cloth("Walk");}
   p.run=true;for(int i=0;i<40;i++){p.z+=.28;step();frame();cloth("Sprint");}
   p.run=false;rest(20);
   for(int i=0;i<24;i++){p.f_20883_+=i<12?15:-20;step();frame();cloth("Turn");}
   for(int i=0;i<24;i++){p.x+=i<12?.2:-.2;step();frame();cloth("Strafe");}
   p.ground=false;for(int i=0;i<16;i++){p.y+=.3-.04*i;step();frame();cloth("Jump");}p.ground=true;
   p.crouch=true;for(int i=0;i<10;i++){step();frame();cloth("Crouch");}p.crouch=false;
   rest(40);cloth("Settled");
  }
  if(((state()^start)&GRAND)!=0)press(Events.styleKey);assert state()==start;
  press(Events.fanKey);rest(20);assert Events.wearingFan()&&d.carry==1;
  if(bouquet)assert (state()&OUTER)==0:"Fan and bouquet are not held at once";
  for(int i=0;i<4;i++){press(Events.poseKey);rest(14);assert d.carry==1;}
  int saved=state(),pose=Events.wearingPose();
  for(int i=0;i<ids.length+2;i++){press(Events.outfitKey);frame();}
  assert here()&&state()==saved&&Events.wearingPose()==pose:"Settings are remembered";
  press(Events.fanKey);
  System.out.printf("%s passed %d settings standing and crouched, cloth in 8 movements with both skirts, 4 fan poses. Peak %d quads, lowest hem %.2f, longest reach %.1f, largest stretch %.2f%n",id,1<<keys.size(),peak,hem,reach,stretch);
 }
 void verify(){
  setup();check(java.util.Arrays.asList(NAMES).indexOf(System.getProperty("look")));
  press(Events.toggle);Events.before(new RenderLivingEvent.Pre<>());assert !d.masked:"Normal skin returns";
 }
 public static void main(String[] args){new ModernCheck().verify();}
}
