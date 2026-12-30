package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import java.nio.file.*;
import java.util.*;

/** Looks as data: exact presets, saving and reading, damaged input, and every component on another outfit. */
public class LookCheck extends WardrobeCheck.Scenario {
 static Look trip(Look l){Look r=Look.parse(l.text(),true);assert r!=null&&r.text().equals(l.text()):l.text();return r;}
 void verify()throws Exception{
  // Presets start as their recipes say, and no preset counts as changed.
  for(String id:Wardrobe.ids){
   if(id.equals("obsidian"))continue;
   assert Catalog.card(id).defaults()==Wardrobe.source(id).flags:id+" starts with "+Wardrobe.source(id).flags+", the catalog says "+Catalog.card(id).defaults();
   var list=Catalog.entry(id).panels;assert list.size()==Wardrobe.source(id).parts.length:"Components of "+id;
   for(var c:Catalog.entry(id).panels)assert Look.SLOT.contains(c.slot()):c.slot();
  }
  for(String id:Catalog.ids()){Look l=Look.preset(id);assert(!l.altered()||!Catalog.colors(id).isEmpty())&&!l.custom():id+" is not as it comes";trip(l);}
  // Everything a look can hold survives a trip through its text.
  Random r=new Random(7);
  for(int i=0;i<400;i++){
   var ids=Catalog.ids();Look l=Look.preset(ids.get(r.nextInt(ids.size())));l.id=i%3==0?"":"look"+i;l.name="Äbtissin "+i;l.state=r.nextInt(256);l.pose=r.nextInt(4);l.idle=r.nextInt(2);l.ride=r.nextInt(2);l.measured=r.nextInt(2)==0;l.carriage=r.nextInt(3)==0?ids.get(r.nextInt(ids.size())):null;if(l.base.equals(l.carriage))l.carriage=null;l.walk=r.nextInt(2);l.sprint=r.nextInt(2);l.mood=r.nextInt(4);l.visor=r.nextInt(3);l.armor=r.nextBoolean();
   for(int k=r.nextInt(8);k>0;k--){String slot=Look.SLOTS[r.nextInt(Look.SLOTS.length)];var kinds=Catalog.OPTIONS.getOrDefault(slot,ids);var p=l.edit(slot);p.from=r.nextInt(4)==0?Look.NONE:kinds.get(r.nextInt(kinds.size()));if(p.from.equals(l.base))p.from=null;p.locked=r.nextInt(5)==0;if(r.nextInt(3)==0){p.wide=1.1f;p.high=.9f;p.yaw=12;p.roll=-7;}p.style=r.nextInt(3)-1;p.size=(60+r.nextInt(90))/100f;p.x=r.nextInt(300)/100f;p.dye.put(r.nextInt(16),r.nextInt(0x1000000));}
   l.tidy();trip(l);
  }
  // Nothing from outside may stop the game or slip through unchecked.
  String good=Look.preset("winter").text();
  for(String bad:new String[]{null,"","{","[]","null","7","{\"finest_fashion\":0}","{\"base\":\"winter\"}","{\"finest_fashion\":1,\"base\":"+"[".repeat(5000),"x".repeat(Look.LIMIT+1)})assert Look.parse(bad,true)==null:bad;
  for(int i=0;i<4000;i++){char[] c=good.toCharArray();for(int k=0;k<3;k++)c[r.nextInt(c.length)]=(char)(32+r.nextInt(95));Look l=Look.parse(new String(c),true);if(l!=null){assert Catalog.known(l.base)&&l.state>=0&&l.state<256;trip(l);}}
  var notes=new Look.Notes();
  Look odd=Look.parse("{\"finest_fashion\":9,\"id\":\"../../x\",\"name\":\"A\\u00a7c\\nB\",\"base\":\"lost\",\"switches\":1e9,\"components\":{\"skirt\":{\"from\":\"gone\",\"size\":90,\"move\":[1e30,0,0],\"dye\":{\"3\":\"#zzzzzz\",\"4\":\"#102030\"}},\"wings\":{\"from\":\"winter\"}}}",true,notes);
  assert odd!=null&&odd.id.isEmpty()&&odd.name.equals("AcB")&&notes.size()==4:odd+" "+notes;
  assert odd.piece("skirt").size==1.5f&&odd.piece("skirt").x==3&&odd.piece("skirt").dye.size()==1&&odd.piece("wings")==null;
  // The wardrobe of a player.
  Trunk t=new Trunk();Look own=Look.preset("rose");own.id="abcd1234";own.edit("skirt").from="winter";assert t.save(own);t.worn=Trunk.key(own);t.favorites.add("my:abcd1234");Look a=Look.preset("winter");a.state^=Look.GRAND;t.adjust(a);
  Trunk u=Trunk.parse(t.text());assert u.text().equals(t.text())&&u.look(u.worn).equals(own)&&u.look("winter").equals(a)&&u.rotation.contains("my:abcd1234");
  u.delete("abcd1234");assert u.worn.isEmpty()&&!u.rotation.contains("my:abcd1234")&&u.favorites.isEmpty();
  for(int i=0;i<200;i++){Look l=own.copy();l.id="look"+i;t.save(l);}assert t.saved.size()==Trunk.MOST;assert Trunk.parse(t.text()).saved.size()==Trunk.MOST;
  assert !t.lists("{")&&t.lists("{\"rotation\":[\"none\",\"winter\",\"winter\",\"nobody\"],\"favorites\":[]}")&&t.rotation.equals(List.of("none","winter")):t.rotation;
  Trunk old=Closet.migrate(List.of("worn sapphire","sapphire 21 2","nobody 1 1","rose x 1"));assert old.adjusted.size()==1&&old.look("sapphire").state==21&&old.look("sapphire").pose==2;
  // Every outfit takes every component of every other outfit and still moves.
  Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();Events.worn=true;
  int made=0,pieces=0;
  for(String base:Catalog.ids()){
   var all=new ArrayList<>(Catalog.ids());Collections.shuffle(all,r);
   Look l=Look.preset(base);l.state|=Look.GRAND;
   for(String slot:Look.SLOTS)for(String from:all)if(!from.equals(base)&&Composer.offers(from,slot)){l.edit(slot).from=from;break;}
   for(Look one:List.of(l,only(base,"hair",all.get(0).equals(base)?all.get(1):all.get(0)),only(base,"skirt",all.get(0).equals(base)?all.get(1):all.get(0)),only(base,"headwear",Look.NONE))){
    one.tidy();Avatar.self.look=one;Avatar.self.shown=null;Avatar.self.change(true);assert Wardrobe.current.composed;
    p.run=made%2==0;for(int i=0;i<3;i++){step();draw();}made++;pieces+=Wardrobe.current.parts.length;
   }
  }
  // Any piece can be left away, and all of them together. Every jacket goes over every bodice, and a wooden figure wears whatever a living one does.
  for(String base:Catalog.ids()){
   var some=new ArrayList<Look>();Look none=Look.preset(base);
   for(String slot:Look.SLOTS)if(!Catalog.OPTIONS.containsKey(slot)||slot.equals("hosiery")||slot.equals("nails")){if(!slot.equals("face")){none.edit(slot).from=Look.NONE;some.add(only(base,slot,Look.NONE));}}
   some.add(none);Look feet=Look.preset(base);for(String slot:new String[]{"skirt","underskirt","overskirt","drapery","flourish","bow"})feet.edit(slot).from=Look.NONE;some.add(feet);
   for(String from:Catalog.ids())if(!from.equals(base)&&Composer.offers(from,"jacket"))some.add(only(base,"jacket",from));
   for(Look one:some)for(int wood=0;wood<2;wood++){one.tidy();one.wood=wood;Avatar.self.look=one;Avatar.self.shown=null;Avatar.self.change(true);p.run=false;step();draw();made++;}
  }
  Avatar.self.wear(null);assert !Events.worn;
  // Three figures share the table without disturbing each other.
  Avatar x=new Avatar(),y=new Avatar();x.look=Look.preset("winter");x.change(true);y.look=Look.preset("violet");y.change(true);
  assert x.dressed()&&y.dressed()&&!Avatar.self.dressed()&&Avatar.at==Avatar.self;x.with(()->{assert Wardrobe.current==x.outfit():Wardrobe.current+" "+x.outfit();});y.with(()->{assert Wardrobe.current==y.outfit();});
  Avatar z=new Avatar();z.look=Look.preset("winter");z.change(true);
  assert z.outfit().parts.length==x.outfit().parts.length&&z.outfit().parts[0].mesh==x.outfit().parts[0].mesh&&z.outfit().parts[0].swing!=x.outfit().parts[0].swing;
  System.out.println("Looks passed: "+made+" mixed looks with "+pieces+" panels");
 }
 static Look only(String base,String slot,String from){Look l=Look.preset(base);l.edit(slot).from=from;return l;}
 void draw(){
  int[] n={0};d.masked=true;
  d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,overlay,light,nx,ny,nz)->{assert Float.isFinite(x+y+z+u+v+nx+ny+nz)&&Math.abs(nx*nx+ny*ny+nz*nz-1)<.01&&u>=0&&u<=1&&v>=0&&v<=1:Avatar.at.look.text()+" wood "+Avatar.at.look.wood+" at "+x+" "+y+" "+z+" uv "+u+" "+v+" normal "+nx+" "+ny+" "+nz;assert Math.abs(x)<4&&y>-3&&y<4&&z>-5&&z<(Train.worn(Wardrobe.current)==null?5:12):x+" "+y+" "+z;n[0]++;},137,p,tick,p.run?1:0,.5f,tick,0,0);
  d.masked=false;assert n[0]>1000;
 }
 public static void main(String[] a)throws Exception{new LookCheck().verify();}
}
