package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import java.util.*;

/**
 * The umbrellas. No preset brings one, an old look has none, what is chosen survives being saved. Open or closed, in either hand and in every way of
 * moving it stays in the hand, moves without jumps, keeps out of her head and out of the ground, and gives way to whatever the hands really hold.
 */
public class UmbrellaCheck extends HandbagCheck {
 static final String[] WITH={"violet","winter","rosempress","couturiere","celestial","mourning","empress","porcelain","sovereign","ivorypromenade","mayfaircheck","scarletregent"};
 static final Set<String> NEVER=Set.of("climb","swim","glide");
 @Override int slot(){return Parasol.SLOT;}
 static List<Object> now(){return Avatar.self.parasol.note(Avatar.self.look);}
 static float share(){return (Float)now().get(2);}
 static int side(){return (Integer)now().get(0);}
 void wear(Look l){Avatar.self.look=l;Avatar.self.shown=null;Avatar.self.change(true);}
 void wait(int n){for(int i=0;i<n;i++)step();show(0,0);}
 int drawn(int slot){int n=0;Loom l=Avatar.at.loom;for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh!=null&&c.slot==slot)n+=c.mesh.weight.length;}return n;}
 /** The picture ends above her shoulders, so an open umbrella is looked at further down. */
 double[] looked(boolean open){
  Loom l=Avatar.at.loom;float d=open?22/16f:0;for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh!=null)for(int i=1;i<c.mesh.weight.length*6;i+=6)c.data[i]+=d;}
  var q=seen();for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh!=null)for(int i=1;i<c.mesh.weight.length*6;i+=6)c.data[i]-=d;}return q;
 }
 String place="";
 /** Points of the umbrella inside her head, and how far it and her shoes reach down. */
 double[] inside(){
  Loom l=Avatar.at.loom;double[] lo={99,99,99},hi={-99,-99,-99},r={0,-99,-99};
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null||c.slot!=1)continue;float[] v=c.mesh.v;
   for(int i=0;i<c.mesh.weight.length;i++)if(Math.abs(v[i*8])<4.3/16&&Math.abs(v[i*8+2])<4.3/16&&v[i*8+1]>-8.3/16&&v[i*8+1]<0)for(int k=0;k<3;k++){double x=c.data[i*6+k]*16;lo[k]=Math.min(lo[k],x);hi[k]=Math.max(hi[k],x);}}
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null||c.slot!=slot())continue;for(int i=0;i<c.mesh.weight.length;i++){boolean in=true;for(int k=0;k<3;k++){double x=c.data[i*6+k]*16,m=(lo[k]+hi[k])/2,h=(hi[k]-lo[k])/2*.8;in&=Math.abs(x-m)<h;}if(in&&r[0]++==0)place=String.format(" (its point %.1f %.1f %.1f)",c.mesh.v[i*8]*16,c.mesh.v[i*8+1]*16,c.mesh.v[i*8+2]*16);r[1]=Math.max(r[1],c.data[i*6+1]*16);}}
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null||c.slot!=12)continue;for(int i=1;i<c.mesh.weight.length*6;i+=6)r[2]=Math.max(r[2],c.data[i]*16);}
  return r;
 }
 @Override void verify(){
  List<String> kinds=Catalog.sources().stream().filter(o->Composer.offers(o,"umbrella")).toList();assert !kinds.isEmpty():"no umbrella in this JAR";
  for(String id:Catalog.ids()){assert !Parasol.worn(Look.preset(id))&&!Look.preset(id).text().contains("umbrella")&&!Look.preset(id).text().contains("parasol"):id+" brings an umbrella";assert !Parasol.worn(Look.parse("{\"finest_fashion\":1,\"base\":\""+id+"\"}",true));}
  for(String o:kinds)for(int shade=0;shade<3;shade++)for(int hand=0;hand<3;hand++){
   Look l=Look.preset("violet");l.edit("umbrella").from=o;l.edit("umbrella").dye.put(0,0x336699);l.edit("umbrella").size=1.1f;l.shade=shade;l.grasp=hand;l.edit("handbag").from="chenille";
   Look m=Look.parse(l.text(),true);assert m.equals(l)&&m.shade==shade&&m.grasp==hand&&Parasol.worn(m)&&m.piece("umbrella").dye.equals(l.piece("umbrella").dye)&&Purse.kind(m)!=null:"lost while saving: "+l.text();assert m.copy().equals(l);}
  Look odd=Look.parse("{\"finest_fashion\":1,\"base\":\"violet\",\"components\":{\"umbrella\":{\"from\":\"rose\"}},\"parasol\":{\"carry\":\"mouth\",\"hand\":7}}",true);assert !Parasol.worn(odd)&&odd.shade==0&&odd.grasp==0:"an outfit is no umbrella";
  com.mojang.blaze3d.vertex.PoseStack.real=true;Atelier.on=true;Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();
  int share=Integer.getInteger("share",0),of=Integer.getInteger("of",1),n=0,frames=0,tight=0;double least=99,jump=0,low=-99,yield=0;String thin="",where="",deep="";var bad=new ArrayList<String>();var close=new TreeMap<String,Integer>();String only=System.getProperty("look");if(System.getProperty("kind")!=null)kinds=List.of(System.getProperty("kind"));
  for(String id:WITH)for(int shade=0;shade<3;shade++)for(int form=0;form<2;form++){
   if(!Catalog.known(id)||n++%of!=share||only!=null&&!only.equals(id))continue;String kind=kinds.get(n%kinds.size());int hand=(List.of(WITH).indexOf(id)+shade+form)%3;String s=kind.substring(1)+" "+id+" "+Look.SHADES[shade]+" "+Look.ARMS[hand]+(form==1?" grand":"");
   Look l=Look.preset(id);l.state=l.state&~(Look.FAN|Look.OUTER|Look.GRAND)|form*Look.GRAND|(form==1?0:Look.HAIR);l.edit("umbrella").from=kind;l.shade=shade;l.grasp=hand;wear(l);
   still();p.f_20883_=0;p.x=p.y=p.z=0;item(true,false);item(false,false);Events.motion.reset(p);Avatar.self.gait.reset();Avatar.self.parasol.reset();for(int i=0;i<30;i++)step();
   for(String m:MOVES){
    double seen=99;last=new float[0];boolean none=NEVER.contains(m)||shade==2&&(m.equals("ride")||m.equals("saddle"));
    for(int t=0;t<30;t++){act(m,t);show(0,p.run?1:m.equals("walk")?.8f:0);frames++;double j=step20();if(t>18&&j>jump){jump=j;where=s+" "+m;}
     if(t>12&&t%5==0){
      if(none){assert drawn(Parasol.SLOT)==0:s+" "+m+": it is not put away";continue;}
      var q=looked(shade<2);seen=Math.min(seen,q[0]);if(q[1]>30)bad.add(s+" "+m+": it is "+q[1]+" px away from her");
      var in=inside();if(in[0]>0)bad.add(s+" "+m+": "+(int)in[0]+" points in her head"+place);if(!m.equals("leap")&&in[1]-in[2]>low){low=in[1]-in[2];deep=s+" "+m;}yield=Math.max(yield,Avatar.self.parasol.yields());if(Avatar.self.parasol.tight()){tight++;close.merge(s+" "+m,1,Integer::sum);}}}
    if(!none){if(seen<least){least=seen;thin=s+" "+m;}if(seen<4)bad.add(String.format("%s %s: only %.1f square px are seen",s,m,seen));}
   }
   // Things in the hands come first. With both hands full there is no umbrella, and it comes back.
   still();
   for(int held=0;held<4;held++){item(true,(held&1)!=0);item(false,(held&2)!=0);wait(60);if(held==3)assert share()==0&&drawn(Parasol.SLOT)==0:s+" is held by full hands";else{assert share()==1:s+" does not come back";assert !(side()<0&&(held&1)!=0)&&!(side()>0&&(held&2)!=0):s+" shares a hand with an item";}}
   item(true,false);item(false,false);wait(60);if(hand>0)assert side()==(hand==1?1:-1):s+" is in the wrong hand";
   // A bag takes the other hand or hangs on an arm, a fan the other hand.
   l.edit("handbag").from="chenille";l.carry=Purse.HAND;l.arm=1+n%2;wear(l);wait(60);var b=note();assert share()==1&&((Integer)b.get(0)!=Purse.HAND||(Integer)b.get(1)!=side()):s+": bag and umbrella share a hand";assert drawn(Purse.SLOT)>0;
   l.pieces.remove("handbag");l.carry=l.arm=0;l.state|=Look.FAN;wear(l);wait(60);assert share()==1&&side()!=Avatar.self.actor.hand():s+": fan and umbrella share a hand";l.state&=~Look.FAN;wear(l);wait(60);
   // While she fights it is away, and it comes back.
   for(int i=0;i<4;i++){p.f_20911_=true;p.blow=i/6f;step();show(0,0);}p.f_20911_=false;p.blow=0;wait(12);assert share()==0:s+" is still there after a blow";wait(90);assert share()==1:s+" does not come back after a blow";
   wear(Look.preset(id));step();show(0,0);assert drawn(Parasol.SLOT)==0:"it stays after it is put away";
  }
  for(String s:bad)System.out.println(s);if(!close.isEmpty())System.out.println("Close to her: "+close);
  System.out.printf("Umbrellas: %d frames, least seen %.1f square px (%s), largest step %.1f px (%s), lowest %.1f below the shoes (%s), leaned %.2f, no free place in %d%n",frames,least,thin,jump,where,low,deep,yield,tight);if(low>.3)bad.add("in the ground");assert bad.isEmpty():bad.size()+" umbrellas are not right";
 }
 public static void main(String[] a){new UmbrellaCheck().verify();}
}
