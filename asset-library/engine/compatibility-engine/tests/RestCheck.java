package dev.finestfashion;
import com.google.gson.*;
import java.util.*;

/** Saved looks of the outfits that rest since 2.2, the identities of assets in saved looks, and the measures the library adds. */
public class RestCheck {
 static final String[] GONE={"maison","olive","ermine","peony","camellia","glacier","gobelin","chapel","swan","organza"};
 static String old(String id,String name,String base,String more){return "{\"finest_fashion\":1,"+(id.isEmpty()?"":"\"id\":\""+id+"\",")+"\"name\":\""+name+"\",\"base\":\""+base+"\",\"switches\":211"+more+"}";}
 static float[] span(List<Wardrobe.Part> list,String slot){float lo=99,hi=-99;for(var p:list)if(p.component.equals(slot))for(int j=0;j<p.mesh.v.length;j+=8){lo=Math.min(lo,p.mesh.v[j]);hi=Math.max(hi,p.mesh.v[j]);}return new float[]{lo,hi};}
 public static void main(String[] a)throws Exception{
  int looks=0;
  for(String g:GONE){
   var r=Catalog.retired(g);assert r!=null&&!Catalog.known(g)&&!Catalog.source(g):g;for(String h:r.heirs())assert Catalog.known(h):h;String heir=r.heirs().get(0);
   // The outfit itself: its heir as designed, but as wide and with the fan as it was.
   var n=new Look.Notes();Look l=Look.parse(old("",r.title(),g,""),true,n);assert l.base.equals(heir)&&l.name.equals(Catalog.card(heir).title())&&g.equals(n.base)&&n.rested.contains(r.title()):l.text();
   int keep=Look.GRAND|Look.FAN;assert (l.state&keep)==(211&keep)&&(l.state&~keep)==(Catalog.card(heir).defaults()&~keep);
   // An own look with colors, measures, a bag, stockings and a piece of another outfit.
   n=new Look.Notes();l=Look.parse(old("abcd1234","Sunday",g,",\"carriage\":\""+g+"\",\"components\":{\"skirt\":{\"dye\":{\"5\":\"#112233\"},\"move\":[1,0,0],\"locked\":true},\"face\":{\"dye\":{\"2001\":\"#446688\",\"3\":\"#111111\"}},\"handbag\":{\"from\":\"birdkin\",\"dye\":{\"1\":\"#222222\"}},\"hosiery\":{\"from\":\"net\"},\"bodice\":{\"from\":\"winter\",\"dye\":{\"2\":\"#333333\"}},\"gloves\":{\"from\":\"-\"}}"),true,n);
   assert l.id.equals("abcd1234")&&l.name.equals("Sunday")&&l.piece("skirt")==null&&l.piece("face").dye.keySet().equals(Set.of(2001))&&l.piece("handbag").dye.size()==1&&l.piece("hosiery").from.equals("net")&&l.piece("bodice").dye.size()==1&&l.piece("gloves").from.equals("-"):l.text();
   assert l.carriage==null||l.carriage.equals(heir);looks++;assert !l.text().contains("\""+g+"\"");
   // Every piece of it on another outfit.
   for(String slot:Look.SLOTS){
    if(Catalog.OPTIONS.containsKey(slot))continue;n=new Look.Notes();
    l=Look.parse(old("abcd1234","Mixed","sapphire",",\"components\":{\""+slot+"\":{\"from\":\""+g+"\",\"dye\":{\"2\":\"#112233\"},\"size\":1.2}}"),true,n);
    var q=l.piece(slot);String h=Catalog.heir(r,slot);assert n.base==null&&n.rested.size()==1;
    if(h==null||h.equals("sapphire"))assert q==null:l.text();else assert q.from.equals(h)&&q.dye.isEmpty()&&!q.placed()&&!Composer.pick(l,slot).isEmpty()||slot.equals("stole")||slot.equals("sleeves")||slot.equals("hair")&&q.from.equals(h):g+" "+slot+" "+l.text();
    assert Look.parse(l.text(),true).text().equals(l.text());assert Composer.make(l).wardrobe.parts.length>10;looks++;
   }
  }
  // Who takes a place, by name.
  assert Catalog.heir(Catalog.retired("swan"),"veil").equals("rose")&&Catalog.heir(Catalog.retired("swan"),"handpiece").equals("blossom")&&Catalog.heir(Catalog.retired("maison"),"jacket")==null&&Catalog.heir(Catalog.retired("olive"),"collar").equals("mourning");
  // A whole wardrobe. Changes to a preset that rests must not become changes of another one.
  String mine="{\"finest_fashion\":1,\"base\":\"violet\",\"switches\":9}",heirs="{\"finest_fashion\":1,\"base\":\"rosempress\",\"switches\":1}";
  String box="{\"finest_fashion_wardrobe\":2,\"worn\":\"swan\",\"looks\":["+old("abcd1234","Sunday","swan","")+"],\"presets\":["+mine+","+heirs+","+old("","The Swan Vow","swan","")+","+old("","The Olive Promenade","olive","")+",{\"finest_fashion\":1,\"base\":\"not_yet_made\",\"switches\":77}],\"rotation\":[\"swan\",\"winter\",\"my:abcd1234\"],\"favorites\":[\"olive\",\"rose\"]}";
  Trunk t=Trunk.parse(box);
  assert t.worn.equals("rosempress")&&t.look("rosempress").state==1&&t.look("violet").state==9&&t.adjusted.keySet().equals(Set.of("violet","rosempress")):t.text();
  assert t.saved.get("abcd1234").base.equals("rosempress")&&t.saved.get("abcd1234").name.equals("Sunday")&&t.rotation.subList(0,Catalog.ids().size()).equals(Catalog.ids())&&t.rotation.get(t.rotation.size()-1).equals("my:abcd1234")&&t.favorites.equals(Set.of("rose"))&&t.rested.size()==2:t.text()+t.rested;
  // The player hears of it once, also through a server, and afterwards nothing of it is left in the text.
  Trunk u=Trunk.parse(t.text());assert u.rested.equals(t.rested);u.rested.clear();String clean=u.text();for(String g:GONE)assert !clean.contains("\""+g+"\"");assert Trunk.parse(clean).rested.isEmpty()&&Trunk.parse(clean).text().equals(clean);
  assert Trunk.parse("{\"finest_fashion_wardrobe\":2,\"worn\":\"\",\"rotation\":[\"swan\",\"olive\"],\"favorites\":[]}").rotation.equals(Catalog.ids());
  assert Trunk.parse("{\"finest_fashion_wardrobe\":2,\"worn\":\"\",\"rotation\":[],\"known\":[\"violet\"],\"favorites\":[]}").rotation.isEmpty();
  // An older game on a new server wears such an outfit.
  var n=new Look.Notes();Look worn=Look.parse(old("","The Swan Vow","swan",""),true,n);assert t.wear(worn,n)&&t.look("rosempress").state==1&&t.worn.equals("rosempress");

  // Every place of every preset has its asset, and the text of a look names it.
  int named=0;
  for(String id:Catalog.ids())for(String slot:Look.SLOTS)for(int state=0;state<8;state++){
   if(Catalog.OPTIONS.containsKey(slot))continue;Look l=Look.preset(id);l.state=l.state&~7|state;var at=l.asset(slot);boolean has=Catalog.has(id,slot);
   if(at!=null){assert at.slot().equals(slot)&&Catalog.asset(at.id()).contains(at);named++;}else assert !has||Catalog.asset(id,slot,true,true,1)==null||Catalog.asset(id,slot,false,false,0)==null:id+" "+slot+" "+state;
   if(!has)assert Composer.pick(l,slot).isEmpty():id+" wears an unnamed "+slot;
  }
  Look l=Look.preset("violet");l.id="abcd1234";l.edit("skirt").from="crimson";l.state|=Look.GRAND;String grand=l.asset("skirt").id();assert l.text().contains("\"asset\":\""+grand+"\"");l.state&=~Look.GRAND;assert !l.asset("skirt").id().equals(grand);
  // The identity finds its asset under a name nobody knows, but never in the wrong place.
  String moved="{\"finest_fashion\":1,\"base\":\"violet\",\"components\":{\"skirt\":{\"from\":\"somebody_else\",\"asset\":\""+grand+"\"}}}";assert Look.parse(moved,true).source("skirt").equals("crimson");
  assert Look.parse(moved.replace("\"skirt\"","\"fan\""),true).piece("fan")==null&&Look.parse(moved.replace(grand,"5-2-9999"),true).piece("skirt")==null;

  // Scarlet Regent was dressed anew in 2.4. Looks of 2.3 keep their colors, on the new gown and on its plain pieces.
  if(Catalog.known("scarletregent")&&!Catalog.asset("5-2-62").isEmpty()){
   String red="\"6\":\"#112233\",\"5\":\"#445566\",\"132\":\"#778899\"",old="{\"finest_fashion\":1,\"base\":\"BASE\",\"components\":{\"skirt\":{FROM\"dye\":{"+red+",\"10\":\"#aabbcc\"}},\"earrings\":{\"dye\":{\"132\":\"#778899\"}}}}";
   Look o=Look.parse(old.replace("BASE","scarletregent").replace("FROM",""),true);var cloths=Catalog.entry("scarletregent").cloths;var d=o.piece("skirt").dye;int quarters=0;
   for(var c:d.entrySet()){String name=cloths.get(c.getKey()).name();if(name.startsWith("cloths_")){quarters++;assert !name.endsWith("4")&&(c.getValue()>>16)<(c.getValue()&255):name;}else assert c.getValue()==(name.equals("velvet")?0x445566:name.equals("trims_1")?0x778899:name.equals("brocade")?0xaabbcc:-1):name;}
   assert quarters==3&&d.size()==6&&Look.parse(o.text(),true).text().equals(o.text()):o.text();
   var drops=o.piece("earrings").dye;assert drops.size()==1&&cloths.get(drops.firstKey()).name().equals("trims_1");
   boolean drawn=false;for(var c:Composer.pick(o,"earrings"))drawn=true;assert drawn;
   for(String plain:new String[]{"5-2-60","5-2-61"}){
    o=Look.parse(old.replace("BASE","rose").replace("FROM","\"from\":\"scarletregent\",\"asset\":\""+plain+"\","),true);
    assert o.asset("skirt").id().equals(plain)&&o.source("skirt").equals(Catalog.asset(plain).get(0).outfit()):o.text();var own=Catalog.entry(o.source("skirt")).cloths;var names=new TreeMap<String,Integer>();
    for(var c:o.piece("skirt").dye.entrySet())if(own.containsKey(c.getKey()))names.put(own.get(c.getKey()).name(),c.getValue());
    assert names.equals(Map.of("cloths",0x112233,"trims_1",0x778899,"brocade",0xaabbcc)):names;assert Look.parse(o.text(),true).text().equals(o.text())&&!Composer.pick(o,"skirt").isEmpty():o.text();
    Composer.make(o);
   }
   // The refined gown of 2.5 must number its cloths as 2.4 did. Looks of 2.4 keep every dye on the cloth they had it on.
   o=Look.parse("{\"finest_fashion\":1,\"base\":\"scarletregent\",\"cloths\":24,\"components\":{\"skirt\":{\"dye\":{\"125\":\"#010203\",\"13\":\"#040506\",\"137\":\"#070809\",\"159\":\"#0a0b0c\",\"12\":\"#0d0e0f\"}},\"earrings\":{\"dye\":{\"141\":\"#101112\"}},\"bodice\":{\"dye\":{\"5\":\"#131415\"}},\"underskirt\":{\"dye\":{\"125\":\"#161718\"}}}}",true);
   var kept=new TreeMap<String,Integer>();for(String slot:new String[]{"skirt","earrings","bodice","underskirt"})for(var c:o.piece(slot).dye.entrySet())kept.put(slot+" "+cloths.get(c.getKey()).name(),c.getValue());
   assert kept.equals(new TreeMap<>(Map.of("skirt cloths_2",0x010203,"skirt brocade",0x040506,"skirt threads_2",0x070809,"skirt petals_4",0x0a0b0c,"skirt guipure",0x0d0e0f,"earrings trims_2",0x101112,"bodice velvet",0x131415,"underskirt cloths_2",0x161718))):kept;
   assert Look.parse(o.text(),true).text().equals(o.text()):o.text();for(String slot:new String[]{"skirt","bodice","underskirt"}){boolean reached=false;for(var c:Composer.cloths(Composer.pick(o,slot)))reached|=o.piece(slot).dye.containsKey(c.number());assert reached:slot;}
   // What was dyed since then stays where it is.
   o=Look.preset("scarletregent");for(int c:cloths.keySet())o.edit("drapery").dye.put(c,c);while(o.piece("drapery").dye.size()>24)o.piece("drapery").dye.pollLastEntry();assert Look.parse(o.text(),true).text().equals(o.text());
   o=Look.preset("scarletregent");o.edit("skirt").dye.put(6,0x112233);assert o.text().contains("\"cloths\":24")&&Look.parse(o.text(),true).text().equals(o.text())&&!Look.preset("rose").text().contains("cloths");
  }

  // A measure of the library moves a piece before the player does, and only beside what it names.
  var f=Catalog.class.getDeclaredField("fittings");f.setAccessible(true);@SuppressWarnings("unchecked") var rules=(Map<String,List<Catalog.Fitting>>)f.get(null);
  l=Look.preset("sapphire");l.edit("headwear").locked=true;String hat=l.asset("headwear").id(),necklace=l.asset("necklace").id(),type=necklace.substring(0,necklace.lastIndexOf('-'));float[] before=span(List.of(Composer.make(l).wardrobe.parts),"headwear"),none={0,0,0},one={1,1,1};
  for(String beside:new String[]{"*",necklace,type,"preset sapphire","preset winter","9-9"}){
   rules.put(hat,List.of(new Catalog.Fitting(beside,new float[]{1.6f,0,0},one,none)));float[] now=span(List.of(Composer.make(l).wardrobe.parts),"headwear");float want=beside.equals("preset winter")||beside.equals("9-9")?0:.1f;
   assert Math.abs(now[0]-before[0]-want)<1e-4&&Math.abs(now[1]-before[1]-want)<1e-4:beside+" moved by "+(now[0]-before[0]);
  }
  rules.clear();
  System.out.println("Resting outfits passed: "+looks+" old looks, "+named+" named places, "+Catalog.sources().size()+" sources");
 }
}
