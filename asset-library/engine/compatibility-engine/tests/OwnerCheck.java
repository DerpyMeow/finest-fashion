package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import java.util.*;

/**
 * Five presets of 3.2.0 were described by the owner with looks saved in the salon. The preset as it comes and the saved look have to be the same
 * in every point that is drawn and in every color: with the switches the look has, with each switch turned, standing, walking and running.
 */
public class OwnerCheck extends WardrobeCheck.Scenario {
 static final String[] SAVED={
  "{\"finest_fashion\":1,\"name\":\"My Verdant Estate\",\"base\":\"verdant\",\"switches\":55,\"components\":{\"face\":{\"from\":\"a1_2_25\",\"asset\":\"1-2-25\"},\"hair\":{\"from\":\"a1_3_84\",\"asset\":\"1-3-84\",\"style\":1}}}",
  "{\"finest_fashion\":1,\"name\":\"My Crimson Noblewoman\",\"base\":\"crimson\",\"switches\":6,\"components\":{\"face\":{\"from\":\"a1_2_27\",\"asset\":\"1-2-27\"},\"hair\":{\"from\":\"a1_3_64\",\"asset\":\"1-3-64\",\"style\":1}}}",
  "{\"finest_fashion\":1,\"name\":\"My Celestial Duchess\",\"base\":\"celestial\",\"switches\":54,\"components\":{\"face\":{\"from\":\"a1_2_25\",\"asset\":\"1-2-25\",\"dye\":{\"2003\":\"#c08562\"}},\"hair\":{\"dye\":{\"2\":\"#b8955e\",\"3\":\"#b59d6b\"}}}}",
  "{\"finest_fashion\":1,\"name\":\"My Porcelain Duchess\",\"base\":\"porcelain\",\"switches\":55,\"components\":{\"face\":{\"from\":\"a1_2_26\",\"asset\":\"1-2-26\"},\"hair\":{\"from\":\"frost\",\"asset\":\"1-3-22\",\"style\":1}}}",
  "{\"finest_fashion\":1,\"name\":\"My Scarlet Regent, Stately\",\"base\":\"regentstately\",\"switches\":55,\"figure\":\"1-1-4\",\"components\":{\"face\":{\"from\":\"a1_2_28\",\"asset\":\"1-2-28\",\"dye\":{\"2003\":\"#774932\"}},\"fan\":{\"from\":\"a8_2_45\",\"asset\":\"8-2-45\"},\"hair\":{\"from\":\"a1_3_64\",\"asset\":\"1-3-64\",\"style\":1}}}"};
 /** Everything that is drawn in a few frames of three movements, and the colors of the dyed cloths. */
 List<String> seen(Look l){
  var out=new ArrayList<String>();
  for(String m:new String[]{"idle","walk","run"}){
   Avatar a=Avatar.self;a.look=l.copy();a.shown=null;a.change(true);tick=0;p.f_20883_=0;p.x=p.y=p.z=0;p.run=m.equals("run");p.ground=true;Events.motion.reset(p);a.gait.reset();a.gait.salt=1000;
   // The arms come from wherever the movement before left them. They get the time to arrive.
   for(int t=0;t<60;t++){step();draw();}
   for(int t=0;t<6;t++){step();draw();Loom w=Avatar.at.loom;for(int b=0;b<w.used;b++){var c=w.bolts.get(b);if(c.mesh==null)continue;int h=1;for(int i:c.mesh.index)for(int k=0;k<6;k++)h=h*31+Float.floatToIntBits(c.data[i*6+k]);out.add(m+t+" "+c.slot+" "+c.mesh.index.length+" "+Integer.toHexString(h));}}
   if(m.equals("idle"))for(var d:a.dyes()){var k=d.key;out.add(String.format("dye %06x %06x %x %x %x %d",k.color()&0xffffff,k.light()&0xffffff,k.eyes(),k.lips(),k.skin(),k.mood()));}
  }
  assert out.stream().filter(x->!x.startsWith("dye")).count()>200:l.base+" is not drawn: "+out;Collections.sort(out);return out;
 }
 void draw(){d.masked=true;Avatar.at.loom.key=null;Puppet.pose(d.parts,p,tick,p.run?1:.6f,tick);d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,o,l,nx,ny,nz)->{},137,p,tick,p.run?1:.6f,.5f,tick,0,0);d.masked=false;}
 void verify(){
  com.mojang.blaze3d.vertex.PoseStack.real=true;Atelier.on=true;Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();Events.worn=true;int frames=0;
  for(String text:SAVED){
   var notes=new Look.Notes();Look saved=Look.parse(text,false,notes),own=Look.preset(saved.base);assert notes.size()==0:saved.base+" is not read whole: "+notes;
   assert saved.state==own.state:saved.base+" has the switches "+own.state+", the saved look "+saved.state;assert saved.figure().equals(own.figure()):saved.base+" "+own.figure();
   assert own.name.equals(Catalog.card(saved.base).title())&&!own.name.startsWith("My "):own.name;
   for(String slot:Look.SLOTS){var a=saved.asset(slot);var b=own.asset(slot);assert (a==null?"":a.id()).equals(b==null?"":b.id()):saved.base+" "+slot+" "+a+" "+b;}
   for(int turn:new int[]{0,1,2,4,8,16,32,64,128}){
    // Turning the switch of the hairstyle gives the second one of the outfit. The saved look names its first by hand and keeps it.
    if(turn==2||turn==16&&Composer.paired(saved.base))continue;
    Look x=saved.copy(),y=own.copy();x.state^=turn;y.state^=turn;var a=seen(x);var b=seen(y);frames+=18;
    if(!a.equals(b)){var c=new ArrayList<>(a);b.forEach(c::remove);var e=new ArrayList<>(b);a.forEach(e::remove);throw new AssertionError(saved.base+" with switch "+turn+": the saved look alone has "+c.stream().limit(4).toList()+", the preset alone "+e.stream().limit(4).toList()+", "+c.size()+" and "+e.size()+" of "+a.size());}
   }
   Look second=own.copy();second.state&=~Look.HAIR;var h=second.asset("hair");assert h!=null&&!h.id().equals(own.asset("hair").id()):saved.base+" has lost its second hairstyle";
  }
  // A look that was saved under a name before 3.2 keeps its face and hairstyle, an adjusted preset takes the new ones, and new looks say what they mean.
  String[][] old={{"verdant","1-2-1","1-3-21"},{"crimson","1-2-1","1-3-1"},{"porcelain","1-2-1","1-3-1"},{"celestial","1-2-2",""},{"regentstately","1-2-3","1-3-40"}};
  for(String[] o:old)for(int turn=0;turn<2;turn++){
   String title=Catalog.card(o[0]).title();int state=Look.HAIR|(turn==0?Look.GRAND:0);
   Look l=Look.parse("{\"finest_fashion\":1,\"id\":\"abcd1234\",\"name\":\"Mine\",\"base\":\""+o[0]+"\",\"switches\":"+state+"}",true);
   assert l.asset("face").id().equals(o[1]):o[0]+" "+l.text();assert o[2].isEmpty()?l.own("hair"):l.asset("hair").id().equals(o[2]):o[0]+" "+l.text();assert Look.parse(l.text(),true).text().equals(l.text());seen(l);
   if(o[0].equals("regentstately"))assert l.asset("fan").id().equals("8-2-8"):l.text();
   Look n=Look.parse("{\"finest_fashion\":1,\"name\":\""+title+"\",\"base\":\""+o[0]+"\",\"switches\":"+state+"}",true);assert n.asset("face").id().equals(Look.preset(o[0]).asset("face").id())&&!n.altered():n.text();
   Look m=Look.preset(o[0]);m.id="abcd1234";m.name="Mine";assert Look.parse(m.text(),true).asset("hair").id().equals(m.asset("hair").id())&&Look.parse(m.text(),true).own("face"):m.text();
   Look s=Look.parse("{\"finest_fashion\":1,\"id\":\"abcd1234\",\"name\":\"Mine\",\"base\":\""+o[0]+"\",\"switches\":1}",true);boolean waves=o[0].equals("crimson");String second=Catalog.asset(o[0],"hair",true,false,0).id();
   // Crimson's second hairstyle was the golden one until 3.4.2. Looks of that time keep it, later ones wear the new one.
   assert waves?s.asset("hair").id().equals("1-3-2")&&!second.equals("1-3-2"):s.own("hair")&&s.asset("hair").id().equals(second):s.text();assert Look.parse(s.text(),true).text().equals(s.text());
   Look later=Look.parse("{\"finest_fashion\":1,\"id\":\"abcd1234\",\"name\":\"Mine\",\"base\":\""+o[0]+"\",\"switches\":1,\"since\":43}",true);assert later.own("hair")&&later.asset("hair").id().equals(second):later.text();
   if(waves){Look plain=Look.parse("{\"finest_fashion\":1,\"name\":\""+title+"\",\"base\":\"crimson\",\"switches\":1}",true);assert plain.own("hair")&&plain.asset("hair").id().equals(second):plain.text();}
  }
  Look v=Look.parse("{\"finest_fashion\":1,\"name\":\"Verdant Estate\",\"base\":\"verdant\",\"switches\":55,\"components\":{\"hair\":{\"dye\":{\"1\":\"#102030\",\"2\":\"#405060\"}}}}",true);
  assert v.asset("hair").id().equals("1-3-21")&&v.piece("hair").dye.equals(Map.of(0,0x102030,1,0x405060))&&v.own("face"):v.text();
  System.out.println("Owner's presets: "+SAVED.length+" the same as their saved looks, "+frames+" frames");
 }
 public static void main(String[] a)throws Exception{new OwnerCheck().verify();}
}
