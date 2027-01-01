package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import java.util.*;

/**
 * The handbags: five that share a file, and those that are assets by themselves. No preset brings one, what is chosen survives being saved, and in every way of moving the bag stays with its wearer,
 * can be seen, moves without jumps, and gives way to whatever the hands really hold. A blow with it changes nothing but the picture.
 */
public class HandbagCheck extends KneeCheck {
 static final String[] MOVES={"idle","walk","runway","turning","leap","landing","crouch","climb","ride","saddle","swim","glide"};
 static final String[] GOWNS={"violet","winter","rosempress","couturiere","verdant","reverie","mourning","blossom","accused","scarletregent","mayfaircheck"};
 /** The Minou Bow is small and slips almost under these two wide gowns. 2.1.1 shows the same. It must not get worse. */
 static final Set<String> SMALL=Set.of("couturiere channoir crossbody swim","reverie channoir shoulder saddle");
 /** Which piece is watched. */
 int slot(){return Purse.SLOT;}
 void item(boolean main,boolean held){var s=main?p.main:p.off;s.empty=!held;}
 /** What of the bag is seen best from in front, from either side or from behind, square pixels, and how far its middle is from the hips. */
 double[] seen(){
  Loom l=Avatar.at.loom;double best=0,far=0;int points=0;double[] m=new double[3];
  for(int view=0;view<4;view++){
   Arrays.fill(leg,99);Arrays.fill(body,99);
   // First the piece itself, then of everything else only what lies round it.
   for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh!=null&&c.slot==slot())paint(leg,c,view);}
   round(leg);
   for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null)continue;
    if(c.slot!=slot())paint(body,c,view);
    if(view==0&&c.slot==slot())for(int i=0;i<c.mesh.weight.length;i++){for(int k=0;k<3;k++)m[k]+=c.data[i*6+k]*16;points++;}}
   int n=0;for(int i=0;i<leg.length;i++)if(leg[i]<body[i])n++;best=Math.max(best,n*CELL*CELL/.75);frame(0,W-1,0,H-1);
  }
  if(points==0)return new double[]{0,99};for(int k=0;k<3;k++)m[k]/=points;far=Math.sqrt(m[0]*m[0]+(m[1]-11)*(m[1]-11)+m[2]*m[2]);
  return new double[]{best,far};
 }
 /** The furthest step of any point of the bag between two frames, pixels. */
 float[] last={};double step20(){
  Loom l=Avatar.at.loom;int n=0;for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh!=null&&c.slot==slot())n+=c.mesh.weight.length*3;}
  float[] now=new float[n];int o=0;for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh!=null&&c.slot==slot())for(int i=0;i<c.mesh.weight.length;i++)for(int k=0;k<3;k++)now[o++]=c.data[i*6+k]*16;}
  double w=0;if(last.length==n)for(int i=0;i<n;i+=3)w=Math.max(w,Math.sqrt(Math.pow(now[i]-last[i],2)+Math.pow(now[i+1]-last[i+1],2)+Math.pow(now[i+2]-last[i+2],2)));last=now;return w;
 }
 static List<Object> note(){return Avatar.self.purse.note(Avatar.self.look);}
 void still(){p.run=p.crouch=p.climb=p.ride=p.swim=p.glide=false;p.seat=null;p.ground=true;p.f_20911_=false;}
 @Override void verify(){
  // Saving and choosing.
  for(String id:Catalog.ids())assert Purse.kind(Look.preset(id))==null&&!Look.preset(id).text().contains("handbag"):id+" brings a handbag";
  assert Purse.KINDS.size()>=5&&Catalog.OPTIONS.get("handbag").equals(List.copyOf(Purse.KINDS.keySet())):"a handbag without measures, or measures without a handbag: "+Catalog.OPTIONS.get("handbag")+" "+Purse.KINDS.keySet();
  var houses=new HashSet<String>();for(var k:Purse.KINDS.values()){houses.add(k.house());assert k.ways().contains(k.usual());assert !Purse.parts(k.id()).isEmpty();int q=0;for(var x:Purse.parts(k.id())){for(float v:x.mesh.v)assert Float.isFinite(v):k.id()+" has a broken point";for(int j=3;j<x.mesh.v.length;j+=8)assert x.mesh.v[j]>=-.001&&x.mesh.v[j]<=1.001&&x.mesh.v[j+1]>=-.001&&x.mesh.v[j+1]<=1.001:k.id()+" leaves its page";double g=ArmorCheck.turned(x.mesh);assert g>.97:k.id()+" "+x.limb+" is lit from the wrong side in shader packs "+g;q+=x.mesh.index.length/4;}assert q>1500&&q<30000:k.id()+" has "+q+" quads";}
  assert houses.size()==Purse.KINDS.size();for(var k:Purse.KINDS.values()){int limbs=0;for(var x:Purse.parts(k.id())){assert x.limb>=0&&x.limb<4&&x.component.equals("handbag"):k.id()+" has a piece without a place";limbs|=1<<x.limb;}assert (limbs&1)!=0&&((limbs&8)!=0)==(k.eyeX()>0)&&(k.grip()==0||(limbs&2)!=0||k.id().equals("channoir")):k.id()+" is not made as it is measured";assert !k.words().isBlank()&&!k.words().contains("null");}
  for(String id:List.of("violet","rosempress"))for(var k:Purse.KINDS.values())for(int way=0;way<6;way++){
   Look l=Look.preset(id);l.edit("handbag").from=k.id();l.edit("handbag").dye.put(0,0x336699);l.edit("handbag").size=1.1f;l.carry=way;l.arm=way%3;l.strap=.7f+way*.1f;l.strike=way%2==1;
   Look m=Look.parse(l.text(),true);assert m.equals(l)&&m.carry==l.carry&&m.arm==l.arm&&Math.abs(m.strap-l.strap)<.006&&m.strike==l.strike&&m.piece("handbag").dye.equals(l.piece("handbag").dye):"lost while saving: "+l.text();
   int w=Purse.way(m,k);assert k.ways().contains(w):k.id()+" is carried in a way it was not made for";}
  assert Purse.kind(Look.parse("{\"finest_fashion\":1,\"base\":\"violet\",\"components\":{\"handbag\":{\"from\":\"violet\"}},\"bag\":{\"carry\":\"mouth\",\"strap\":99,\"arm\":7}}",true))==null:"an outfit is no handbag";
  com.mojang.blaze3d.vertex.PoseStack.real=true;
  Atelier.on=true;Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();
  int share=Integer.getInteger("share",0),of=Integer.getInteger("of",1),n=0,frames=0;double least=99,jump=0;String thin="",where="";var bad=new ArrayList<String>();String only=System.getProperty("look");
  for(String id:GOWNS)if(Catalog.known(id))for(var k:Purse.KINDS.values())for(int way:k.ways()){
   if(n++%of!=share||only!=null&&!only.equals(id))continue;String s=id+" "+k.id()+" "+Look.CARRIES[way];
   Look l=Look.preset(id);l.state=l.state&~(Look.FAN|Look.OUTER);l.edit("handbag").from=k.id();l.carry=way;l.arm=n%3;l.strap=new float[]{1,.7f,1.4f}[n/3%3];l.strike=n%2==0;
   Avatar.self.look=l;Avatar.self.shown=null;Avatar.self.change(true);still();p.f_20883_=0;p.x=p.y=p.z=0;item(true,false);item(false,false);Events.motion.reset(p);Avatar.self.gait.reset();for(int i=0;i<30;i++)step();
   for(String m:MOVES){
    double low=99;last=new float[0];
    for(int t=0;t<30;t++){act(m,t);show(0,p.run?1:m.equals("walk")?.8f:0);frames++;double j=step20();if(t>18&&j>jump){jump=j;where=s+" "+m;}if(t>12&&t%5==0){var q=seen();low=Math.min(low,q[0]);if(q[1]>15)bad.add(s+" "+m+": the bag is "+q[1]+" px away from her");}}
    if(low<least){least=low;thin=s+" "+m;}if(low<(SMALL.contains(s+" "+m)?1.5:2.2))bad.add(String.format("%s %s: only %.1f square px of the bag are seen",s,m,low));
   }
   // Things in the hands come first.
   still();Runnable wait=()->{for(int i=0;i<60;i++)step();show(0,0);};wait.run();boolean hung=way==Purse.SHOULDER||way==Purse.CROSS;
   for(int held=0;held<4;held++){item(true,(held&1)!=0);item(false,(held&2)!=0);wait.run();var q=note();int is=(Integer)q.get(0),side=(Integer)q.get(1);
    if(hung)assert is==way:s+" leaves the shoulder for an item";else if(held==3)assert is==Purse.ELBOW:s+" is in a hand that holds something";else if(is!=Purse.ELBOW)assert !(side<0&&(held&1)!=0)&&!(side>0&&(held&2)!=0):s+" shares a hand with an item";}
   // A blow: only an empty fist, and only when wanted.
   item(true,false);item(false,false);wait.run();for(int i=0;i<4;i++){p.f_20911_=true;p.blow=i/6f;step();show(0,0);}var q=note();boolean hits=(Float)q.get(5)>.3f;assert hits==l.strike:s+(hits?" strikes although it should not":" does not strike");
   if(hits)assert (Integer)q.get(0)==Purse.HAND&&(Integer)q.get(1)==-1:s+" strikes with the wrong hand";p.f_20911_=false;p.blow=0;for(int i=0;i<90;i++)step();show(0,0);q=note();assert (Float)q.get(5)==0&&(hung?(Integer)q.get(0)==way:true):s+" does not go back after a blow";
   item(true,true);wait.run();for(int i=0;i<4;i++){p.f_20911_=true;p.blow=i/6f;step();show(0,0);}assert (Float)note().get(5)==0:s+" strikes instead of the tool";p.f_20911_=false;p.blow=0;item(true,false);
   Avatar.self.look=Look.preset(id);Avatar.self.shown=null;Avatar.self.change(true);step();show(0,0);for(int b=0;b<Avatar.at.loom.used;b++)assert Avatar.at.loom.bolts.get(b).mesh==null||Avatar.at.loom.bolts.get(b).slot!=Purse.SLOT:"the bag stays after it is put away";
  }
  for(String s:bad)System.out.println(s);
  System.out.printf("Handbags: %d frames, least seen %.1f square px (%s), largest step %.1f px (%s)%n",frames,least,thin,jump,where);assert bad.isEmpty():bad.size()+" bags are lost";
 }
 public static void main(String[] a){new HandbagCheck().verify();}
}
