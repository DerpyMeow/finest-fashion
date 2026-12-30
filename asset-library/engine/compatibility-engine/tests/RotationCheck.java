package dev.finestfashion;
import java.util.*;

/** The two outfit keys: every preset exactly once in both directions, whatever wardrobe an older version left behind, and what the player took out stays out. */
public class RotationCheck {
 static String words(Collection<String> l){return "[\""+String.join("\",\"",l)+"\"]";}
 static String box(String worn,String more){return "{\"finest_fashion_wardrobe\":2,\"worn\":\""+worn+"\""+more+"}";}
 static final String OWN="{\"finest_fashion\":1,\"id\":\"abcd1234\",\"name\":\"Mine\",\"base\":\"winter\",\"switches\":0}";
 static void ready(boolean on)throws Exception{var f=Closet.class.getDeclaredField("ready");f.setAccessible(true);f.setBoolean(null,on);}
 /** Goes all the way round with the real method of the keys and gives what was worn after every press. */
 static List<String> walk(Trunk t,int step,int presses)throws Exception{Closet.trunk=t;var way=new ArrayList<String>();for(int i=0;i<presses;i++){Closet.cycle(step);way.add(t.worn.isEmpty()?"none":t.worn);}return way;}
 static void round(Trunk t,List<String> want,String what)throws Exception{
  int n=want.size();for(int step:new int[]{1,-1}){t.worn="";var way=walk(t,step,2*n);
   assert new HashSet<>(way.subList(0,n)).equals(new HashSet<>(want))&&new HashSet<>(way.subList(0,n)).size()==n:what+" "+step+" "+way;
   assert way.subList(0,n).equals(way.subList(n,2*n)):what+" does not come round "+way;
   for(int i=1;i<n;i++)assert Math.floorMod(want.indexOf(way.get(i))-want.indexOf(way.get(i-1)),n)==Math.floorMod(step,n):what+" leaves the order "+way;}
 }
 public static void main(String[] a)throws Exception{
  ready(true);net.minecraft.client.Minecraft.m_91087_().f_91074_=null;var ids=Catalog.ids();int n=ids.size();assert n==new HashSet<>(ids).size()&&n>=43;
  round(new Trunk(),ids,"new wardrobe");round(Trunk.parse(new Trunk().text()),ids,"written and read");
  // What 3.3.0 and everything before left behind: the presets of the day the wardrobe was begun.
  for(int old:new int[]{1,2,10,22,26,n-1}){Trunk t=Trunk.parse(box("violet",",\"rotation\":"+words(ids.subList(0,old))+",\"favorites\":[\"rose\"]"));assert t.renewed&&t.dated&&t.rotation.equals(ids)&&t.worn.equals("violet")&&t.favorites.equals(Set.of("rose"));round(t,ids,"older wardrobe with "+old);
   Trunk u=Trunk.parse(t.text());assert !u.renewed&&!u.dated&&u.rotation.equals(ids):"It would start again with every visit";}
  // Own looks, their colors, changed presets and the own skin stay. What cannot be read is left out, doubles count once, outfits that rest do not come back.
  var turn=new ArrayList<>(List.of("none","violet","violet","swan","maison","nobody","","my:abcd1234","my:gone5678","winter"));
  Trunk t=Trunk.parse(box("my:abcd1234",",\"looks\":["+OWN+"],\"presets\":[{\"finest_fashion\":1,\"base\":\"violet\",\"switches\":9}],\"rotation\":"+words(turn)));
  var want=new ArrayList<String>();want.add("none");want.addAll(ids);want.add("my:abcd1234");assert t.rotation.equals(want)&&t.worn.equals("my:abcd1234")&&t.look("violet").state==9:t.text();round(t,want,"own look and own skin");
  for(String bad:new String[]{"[]","null","7","\"violet\"","{}","[[1],{\"a\":2},null,\"rose\"]","[3,true]"}){t=Trunk.parse(box("rose",",\"rotation\":"+bad));assert t!=null&&t.worn.equals("rose"):bad;round(t,ids,"unreadable "+bad);}
  t=Trunk.parse(box("",""));round(t,ids,"nothing at all");
  // From now on: what the player takes out stays out, and only what is new joins, beside its neighbours.
  t=Trunk.parse(new Trunk().text());t.rotation.removeAll(List.of("rose",ids.get(n-1)));var less=List.copyOf(t.rotation);t=Trunk.parse(t.text());assert !t.renewed&&t.rotation.equals(less);round(t,less,"two taken out");
  t=new Trunk();t.lists("{\"rotation\":[\"winter\",\"none\",\"violet\"],\"favorites\":[]}");t=Trunk.parse(t.text());assert t.rotation.equals(List.of("winter","none","violet"));round(t,t.rotation,"an order of her own");
  t=new Trunk();t.lists("{\"rotation\":[],\"favorites\":[]}");t=Trunk.parse(t.text());assert t.rotation.isEmpty();Closet.trunk=t;Closet.cycle(1);assert t.worn.isEmpty();
  for(int i:new int[]{0,5,n-1}){var known=new ArrayList<>(ids);String fresh=known.remove(i);var mine=new ArrayList<>(known);mine.remove("rose");t=Trunk.parse(box("",",\"rotation\":"+words(mine)+",\"known\":"+words(known)));
   assert t.renewed&&!t.dated&&t.rotation.contains(fresh)&&!t.rotation.contains("rose")&&t.rotation.size()==n-1&&(i==0||t.rotation.get(t.rotation.indexOf(fresh)-1).equals(ids.get(i-1).equals("rose")?ids.get(i-2):ids.get(i-1))):fresh+" "+t.rotation;}
  t=Trunk.parse(box("",",\"looks\":["+OWN+"],\"rotation\":[\"my:abcd1234\"],\"known\":[\"violet\"]"));assert t.rotation.equals(List.of("my:abcd1234")):"She wants none of the presets";
  // A preset that is not in the list, or a look that is gone: the next key begins at the start, the other one at the end.
  t=new Trunk();t.rotation.remove("rose");t.worn="rose";assert walk(t,1,1).equals(List.of(ids.get(0)));t.worn="rose";assert walk(t,-1,1).equals(List.of(ids.get(n-1)));
  // A server of 3.3.0 does not note the presets. The order on this computer counts then.
  Trunk here=new Trunk();here.rotation.clear();here.rotation.addAll(List.of("winter","rose"));t=Trunk.parse(box("",",\"looks\":["+OWN+"],\"rotation\":[\"violet\"]"));assert t.dated;t.turn(here);assert t.rotation.equals(List.of("winter","rose","my:abcd1234")):t.rotation;
  // The most a wardrobe may hold still leaves a place for every preset.
  t=new Trunk();for(int i=0;i<Trunk.MOST;i++){var l=Look.parse(OWN.replace("abcd1234",String.format("abcd%04d",i)),true);assert t.save(l);}t.rotation.add("none");t=Trunk.parse(t.text());assert t.rotation.size()==n+Trunk.MOST+1;Trunk s=new Trunk();s.saved.putAll(t.saved);assert s.lists(t.lists())&&s.rotation.equals(t.rotation);
  System.out.println("rotation ok: "+n+" presets, each once in both directions");
 }
}
