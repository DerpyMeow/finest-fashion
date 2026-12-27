package stress;
import java.lang.management.*;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import net.minecraft.client.Minecraft;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.*;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.lwjgl.opengl.*;

/**
 * A helper mod that measures, never part of Finest Fashion. stress.py starts it in a game folder of its own.
 * plan.txt holds one step per line, see stress.py. Every step writes one line "STRESS name key=value ...".
 * Names of the game are written as Forge 47 for 1.20.1 has them at run time.
 */
@Mod("finest_stress")
public final class Stress{
 public Stress(){net.minecraftforge.common.MinecraftForge.EVENT_BUS.register(Stress.class);}
 static final Minecraft mc=Minecraft.m_91087_();static final ConcurrentLinkedQueue<FutureTask<?>> jobs=new ConcurrentLinkedQueue<>();
 static int stage;static volatile boolean on;static long last,began,alloc0;static Thread render;
 static final int MAX=400000;static final long[] gap=new long[MAX],cpu=new long[MAX],gpu=new long[MAX];static int n,g;static final int[] q=new int[32];static int qi,qo;static long bytes;static long[] gc0;static double t0;
 static Class<?> k(String s)throws Exception{return Class.forName("dev.finestfashion."+s);}
 static Field f(Class<?> c,String s)throws Exception{var x=c.getDeclaredField(s);x.setAccessible(true);return x;}
 static Method m(Class<?> c,String s,Class<?>... p)throws Exception{var x=c.getDeclaredMethod(s,p);x.setAccessible(true);return x;}
 static void log(String s){System.out.println("STRESS "+s);System.out.flush();}
 static void stop(Throwable t){t.printStackTrace();log("FAIL "+t);Runtime.getRuntime().halt(3);}
 static <T> T run(Callable<T> c)throws Exception{var t=new FutureTask<>(c);jobs.add(t);return t.get(180,TimeUnit.SECONDS);}
 static com.sun.management.ThreadMXBean threads(){return (com.sun.management.ThreadMXBean)ManagementFactory.getThreadMXBean();}

 @SubscribeEvent public static void tick(TickEvent.ClientTickEvent e){
  if(e.phase!=TickEvent.Phase.START)return;render=Thread.currentThread();
  if(mc.f_91074_==null){
   if(stage==0&&mc.f_91080_ instanceof net.minecraft.client.gui.screens.TitleScreen){stage=1;org.lwjgl.glfw.GLFW.glfwHideWindow(mc.m_91268_().m_85439_());
    mc.m_231466_().m_233157_("stress",new LevelSettings("stress",GameType.CREATIVE,false,net.minecraft.world.Difficulty.PEACEFUL,true,new GameRules(),WorldDataConfiguration.f_244649_),new WorldOptions(1L,false,false),a->a.m_175515_(Registries.f_256729_).m_123013_(WorldPresets.f_226438_).m_247748_());}
   if(stage<2)return;
  }else if(stage==1){stage=2;var t=new Thread(()->{try{Thread.sleep(6000);plan();log("DONE");run(()->{mc.m_91395_();return null;});}catch(Throwable x){stop(x);}},"stress plan");t.setDaemon(true);t.start();}
  for(FutureTask<?> j;(j=jobs.poll())!=null;)j.run();
 }
 @SubscribeEvent public static void draw(TickEvent.RenderTickEvent e){
  if(stage<2)return;long now=System.nanoTime();
  if(e.phase==TickEvent.Phase.START){
   if(on&&last!=0&&n<MAX)gap[n]=now-last;last=now;began=now;alloc0=threads().getThreadAllocatedBytes(Thread.currentThread().getId());
   if(q[0]==0)GL15.glGenQueries(q);
   while(qo<qi&&(qi-qo>14||GL15.glGetQueryObjecti(q[(qo%16)*2+1],GL15.GL_QUERY_RESULT_AVAILABLE)!=0)){long a=GL33.glGetQueryObjecti64(q[(qo%16)*2],GL15.GL_QUERY_RESULT),b=GL33.glGetQueryObjecti64(q[(qo%16)*2+1],GL15.GL_QUERY_RESULT);if(on&&g<MAX)gpu[g++]=b-a;qo++;}
   GL33.glQueryCounter(q[(qi%16)*2],GL33.GL_TIMESTAMP);
  }else if(began!=0){GL33.glQueryCounter(q[(qi%16)*2+1],GL33.GL_TIMESTAMP);qi++;if(on&&n<MAX){cpu[n++]=now-began;bytes+=threads().getThreadAllocatedBytes(Thread.currentThread().getId())-alloc0;}}
 }
 static long[] gc(){long c=0,t=0;for(var b:ManagementFactory.getGarbageCollectorMXBeans()){c+=b.getCollectionCount();t+=b.getCollectionTime();}return new long[]{c,t};}
 static void start()throws Exception{run(()->{n=g=0;bytes=0;last=0;gc0=gc();t0=System.nanoTime();on=true;return null;});}
 static String ms(long[] a,int c,double p){if(c==0)return "-";long[] b=Arrays.copyOf(a,c);Arrays.sort(b);return String.format(Locale.ROOT,"%.2f",b[(int)Math.min(c-1,p*c)]/1e6);}
 static void end(String name)throws Exception{
  run(()->{on=false;return null;});int c=Math.max(1,n-1);long[] x=Arrays.copyOfRange(gap,1,Math.max(2,n)),y=gc();int slow=0,bad=0;for(int i=0;i<c;i++){if(x[i]>50e6)slow++;if(x[i]>16.7e6)bad++;}
  log(name+String.format(Locale.ROOT," frames=%d sec=%.1f gap50=%s gap95=%s gap99=%s worst=%s over16=%d over50=%d cpu50=%s cpu99=%s gpu50=%s gpu99=%s allocKBperFrame=%.0f gc=%d gcMs=%d ",n,(System.nanoTime()-t0)/1e9,ms(x,c,.5),ms(x,c,.95),ms(x,c,.99),ms(x,c,.99999),bad,slow,ms(cpu,n,.5),ms(cpu,n,.99),ms(gpu,g,.5),ms(gpu,g,.99),bytes/1024./Math.max(1,n),y[0]-gc0[0],y[1]-gc0[1])+state(false));
 }
 static int size(String c,String name){try{var o=f(k(c),name).get(null);return o instanceof Collection<?> l?l.size():((Map<?,?>)o).size();}catch(Exception e){return -1;}}
 /** Memory of heap, process and graphics card, and how full the caches of the mod are. */
 static String state(boolean clean)throws Exception{
  if(clean){for(int i=0;i<3;i++){System.gc();Thread.sleep(250);}}
  return run(()->{int free=GL.getCapabilities().GL_NVX_gpu_memory_info?GL11.glGetInteger(0x9049)/1024:-1,err=GL11.glGetError();var r=Runtime.getRuntime();var os=(com.sun.management.OperatingSystemMXBean)ManagementFactory.getOperatingSystemMXBean();int waiting=0;
   try{var o=(Map<?,?>)f(k("Shade"),"done").get(null);synchronized(o){for(var v:o.values())if(v instanceof Future<?> w&&!w.isDone())waiting++;}}catch(Exception e){waiting=-1;}
   return String.format(Locale.ROOT,"heapMB=%d processMB=%d vramFreeMB=%d looks=%d shades=%d shadesWaiting=%d hung=%d dyes=%d shelf=%d others=%d glError=%d",(r.totalMemory()-r.freeMemory())>>20,os.getCommittedVirtualMemorySize()>>20,free,size("Composer","made"),size("Shade","done"),waiting,size("Weave","hung"),size("Dye","slots"),size("Wardrobe","shelf"),size("Avatar","others"),err);});
 }
 static Object look(String t)throws Exception{return t.startsWith("{")?m(k("Look"),"parse",String.class,boolean.class).invoke(null,t,false):m(k("Look"),"preset",String.class).invoke(null,t);}
 static Object self()throws Exception{return f(k("Avatar"),"self").get(null);}
 static void wear(String t)throws Exception{run(()->{m(k("Avatar"),"wear",k("Look")).invoke(self(),look(t));return null;});}
 static void ready()throws Exception{long end=System.nanoTime()+60_000_000_000L;while(!run(()->{m(k("Avatar"),"refresh").invoke(self());return (boolean)m(k("Avatar"),"finished").invoke(self());})){if(System.nanoTime()>end)throw new Exception("A look never became ready");Thread.sleep(20);}}
 static Object figure()throws Exception{return f(k("Salon"),"figure").get(null);}
 static void command(String s)throws Exception{var v=mc.m_91092_();v.m_18691_(()->v.m_129892_().m_230957_(v.m_129893_().m_81324_(),s)).get(60,TimeUnit.SECONDS);}
 static void plan()throws Exception{
  var ids=(List<?>)List.of(Files.readString(Path.of("presets.txt")).trim().split("\\s+"));
  for(String line:Files.readAllLines(Path.of("plan.txt"))){
   if(line.isBlank())continue;String[] a=line.trim().split(" +");String name=a[0]+(a.length>1?"_"+a[1].substring(0,Math.min(24,a[1].length())):"");
   switch(a[0]){
    case "camera"->run(()->{mc.f_91066_.m_92157_(net.minecraft.client.CameraType.values()[Integer.parseInt(a[1])]);return null;});
    case "size"->run(()->{var w=mc.m_91268_();f(w.getClass(),"f_85361_").setInt(w,Integer.parseInt(a[1]));f(w.getClass(),"f_85362_").setInt(w,Integer.parseInt(a[2]));mc.m_5741_();return null;});
    case "command"->command(line.trim().substring(8));
    case "bare"->{run(()->{m(k("Avatar"),"wear",k("Look")).invoke(self(),(Object)null);return null;});}
    case "wear"->{wear(a[1]);ready();Thread.sleep(2500);}
    case "sleep"->Thread.sleep(Long.parseLong(a[1]));
    // seconds
    case "watch"->{start();Thread.sleep((long)(1000*Double.parseDouble(a[2])));end(name);}
    // rounds, milliseconds between two presets
    case "cycle"->{int r=Integer.parseInt(a[1]);for(int i=0;i<r;i++){start();for(Object id:ids){wear((String)id);Thread.sleep(Long.parseLong(a[2]));}ready();end("cycle_"+(i+1));}}
    case "state"->log(name+" "+state(true));
    // a row of figures, each in another preset: how many
    case "crowd"->{int c=Integer.parseInt(a[1]);for(int i=0;i<c;i++){String id=(String)ids.get(i%ids.size());String t=run(()->(String)m(k("Look"),"text").invoke(look(id)));
      command("summon finest_fashion:mannequin "+(i%5*2-4)+".5 ~ "+(6+i/5*2)+".5 {Look:\""+t.replace("\\","\\\\").replace("\"","\\\"")+"\",Rotation:[180f,0f]}");}Thread.sleep(500);}
    case "clear"->{command("kill @e[type=finest_fashion:mannequin]");Thread.sleep(1500);}
    case "salon"->{run(()->{f(k("Taste"),"stylist").setBoolean(null,true);m(k("Salon"),"open",Object.class).invoke(null,(Object)null);return null;});Thread.sleep(4000);}
    case "leave"->{run(()->{mc.m_91152_(null);return null;});Thread.sleep(500);}
    // rounds, milliseconds between two choices
    case "choose"->{int r=Integer.parseInt(a[1]);for(int i=0;i<r;i++){start();for(Object id:ids){run(()->{m(k("Salon"),"choose",k("Look")).invoke(mc.f_91080_,look((String)id));return null;});Thread.sleep(Long.parseLong(a[2]));}end("choose_"+(i+1));}}
    // looks of a file, one per line, milliseconds between two
    case "mixed"->{var l=Files.readAllLines(Path.of("looks.txt"));start();for(String t:l){run(()->{m(k("Salon"),"choose",k("Look")).invoke(mc.f_91080_,look(t));return null;});Thread.sleep(Long.parseLong(a[1]));}end(name);}
    // asks for the portraits of all presets and looks, as somebody who scrolls through the wardrobe
    case "portraits"->{var all=new ArrayList<Object>();for(Object id:ids)all.add(run(()->look((String)id)));for(String t:Files.readAllLines(Path.of("looks.txt")))all.add(run(()->look(t)));var get=m(k("Portraits"),"get",k("Look"));start();int made=0;long stop=System.nanoTime()+120_000_000_000L;
      for(Object l:all){while(run(()->get.invoke(null,l))==null&&System.nanoTime()<stop)Thread.sleep(15);made++;}end("portraits_"+made);}
    case "reload"->{run(()->mc.m_91391_()).get(120,TimeUnit.SECONDS);Thread.sleep(4000);}
    case "quit"->{run(()->{mc.f_91073_.m_7462_();mc.m_91399_();mc.m_91152_(new net.minecraft.client.gui.screens.TitleScreen());return null;});Thread.sleep(3000);}
    default->throw new Exception("Unknown step: "+line);
   }
  }
 }
}
