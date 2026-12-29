package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import java.lang.reflect.*;
import java.util.*;
import java.util.concurrent.*;

/** Nothing piles up: work nobody waits for is dropped, every store has a limit and is empty after a world was left. Also what faces and shoes must know that belong to no outfit. */
public class LoadCheck {
 @SuppressWarnings("unchecked") static <T> T field(Class<?> c,String n)throws Exception{Field f=c.getDeclaredField(n);f.setAccessible(true);return (T)f.get(null);}
 static Look look(int i){var ids=Catalog.ids();Look l=Look.preset(ids.get(i%ids.size()));l.edit("bodice").x=.001f*(1+i);return l;}
 static void quiet(ExecutorService e)throws Exception{e.submit(()->{}).get(60,TimeUnit.SECONDS);}
 public static void main(String[] a)throws Exception{
  // Three hundred looks at once, like somebody who leafs through the salon. Only the last one is still wanted.
  Map<String,Future<Composer.Made>> made=field(Composer.class,"made");Map<String,Long> asked=field(Composer.class,"asked");Set<String> failed=field(Composer.class,"failed");ExecutorService bench=field(Composer.class,"bench");
  int keep=Composer.class.getDeclaredField("KEEP")!=null?(Integer)field(Composer.class,"KEEP"):0;long t=System.nanoTime();var first=new ArrayList<Future<Composer.Made>>();
  for(int i=0;i<300;i++){Composer.get(look(i),false);synchronized(made){first.add(made.get(Composer.key(look(i))));}}
  Look last=look(299);Composer.Made got=null;while((got=Composer.get(last,false))==null){Thread.sleep(5);assert System.nanoTime()-t<60e9:"The look that is wanted never came";}
  double wait=(System.nanoTime()-t)/1e9;int sewn=0;for(var f:first)if(f!=null&&f.isDone()&&!f.isCancelled()&&f.get()!=null)sewn++;quiet(bench);
  assert got.wardrobe.parts.length>10&&sewn<200:sewn+" of 300 looks were sewn";synchronized(made){assert made.size()<=keep+1:made.size()+" looks are kept";}assert asked.size()<=1:asked.size()+" looks are still waited for";
  // A look that cannot be made is told once and then left alone.
  Look bad=look(1);synchronized(made){made.put(Composer.key(bad),CompletableFuture.failedFuture(new IllegalStateException("on purpose")));}var err=System.err;var told=new java.io.ByteArrayOutputStream();System.setErr(new java.io.PrintStream(told,true));
  try{for(int i=0;i<200&&failed.isEmpty();i++){assert Composer.get(bad,false)==null;Thread.sleep(10);}for(int i=0;i<50;i++)assert Composer.get(bad,false)==null;}finally{System.setErr(err);}
  assert failed.size()==1&&told.toString().split("could not be made",-1).length==2:"told "+told;boolean thrown=false;synchronized(made){made.put(Composer.key(bad),CompletableFuture.failedFuture(new IllegalStateException("on purpose")));}try{Composer.get(bad,true);}catch(RuntimeException e){thrown=true;}assert thrown;
  Composer.clear();assert made.isEmpty()&&asked.isEmpty()&&failed.isEmpty();

  // Shadows of gowns that were taken off again are not worked out.
  Map<Set<Mesh>,?> done=field(Shade.class,"done");Map<?,?> waits=field(Shade.class,"asked");ExecutorService worker=field(Shade.class,"worker");t=System.nanoTime();Shade s=new Shade();
  for(int i=0;i<120;i++){String id=Catalog.ids().get(i%Catalog.ids().size());s.begin();for(var p:Catalog.mixed(id)?Composer.dress(id):Composer.whole(id))if(i%3!=p.slot%3)s.wear(p.mesh,p.slot,p.alpha);s.finish();synchronized(done){assert done.size()<=24;}}
  quiet(worker);double shade=(System.nanoTime()-t)/1e9;assert waits.size()<=1:waits.size()+" shadows are still waited for";Shade.clear();assert done.isEmpty()&&waits.isEmpty();
  Shade.plain=true;s.begin();for(var p:Composer.whole("rose"))s.wear(p.mesh,p.slot,p.alpha);s.finish();Shade.plain=false;assert done.isEmpty():"A small picture began shadows";

  // Pictures that were read ahead have a limit as well.
  Map<Object,Object> ahead=field(Weave.class,"ahead");for(int i=0;i<40;i++)ahead.put(new Atelier.Sheet(new net.minecraft.resources.ResourceLocation("finest_fashion","x"+i),"s"),new Object());assert ahead.size()==Weave.AHEAD:ahead.size();ahead.clear();

  // A face of its own blinks, and the body takes on its skin. Dyes for skin and eyes reach dark and light portraits alike.
  Map<String,List<Catalog.Asset>> assets=field(Catalog.class,"assets");var own=new TreeMap<String,Catalog.Asset>();for(var l:assets.values())for(var q:l)if(Catalog.single(q.outfit()))own.put(q.id(),q);
  int faces=0,shoes=0;
  for(var q:own.values()){
   if(q.slot().equals("face")){
    var skin=Catalog.complexion(q.outfit());assert skin!=null&&Catalog.entry(q.outfit()).cloths.get(15)!=null:q+" cannot blink";Look l=Look.preset("rose");l.edit("face").from=q.outfit();var m=Composer.make(l);// The mod moves the picture from the first place to the last to close the eyes.
    boolean blinks=false;for(var p:m.wardrobe.parts)if(p.component.equals("face")){float most=0;for(int j=3;j<p.mesh.v.length;j+=8)most=Math.max(most,Math.max(p.mesh.v[j],p.mesh.v[j+1]));blinks|=most<=.25f;}assert blinks:q+" is not in the first place";
    l=Look.preset("rose");l.edit("face").from=q.outfit();l.edit("face").dye.put(2003,0x8d5a3c);blinks=false;for(var p:Composer.make(l).wardrobe.parts)if(p.component.equals("face"))blinks|=p.shut!=null;assert blinks:q+" does not close its dyed eyes";faces++;
   }
   if(q.slot().equals("shoes")){
    Look l=Look.preset("rose");l.edit("shoes").from=q.outfit();float h=Couturier.heel(l,Gear.NONE);boolean shut=Catalog.trait("closed",Set.of()).contains(q.outfit())||!Couturier.HEELS.containsKey(q.outfit());assert Couturier.OPEN.contains(q.outfit())!=shut;float low=-99;int quads=0,all=0;for(var p:Wardrobe.source(q.outfit()).parts)all+=p.mesh.index.length;for(var p:Composer.make(l).wardrobe.parts)if(p.component.equals("shoes"))for(int j=1;j<p.mesh.v.length;j+=8)low=Math.max(low,p.mesh.v[j]*16);for(var p:Composer.make(l).wardrobe.parts)if(p.component.equals("shoes"))quads+=p.mesh.index.length;assert quads==all:q+" lost a part of its shaft";
    assert Math.abs(low-24-h)<.12:q+" has soles at "+low+" and heels of "+h;shoes++;
   }
  }
  System.out.printf(Locale.ROOT,"PASS LoadCheck: 300 looks asked, %d sewn, the last one after %.1f s; 120 shadows in %.1f s; %d faces, %d shoes of no outfit%n",sewn,wait,shade,faces,shoes);
  System.exit(0);
 }
}
