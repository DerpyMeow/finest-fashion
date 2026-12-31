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
 /** Seconds somebody looks at the title before a world is opened. */
 static final long TITLE=Long.getLong("stressTitle",0);static long titled;
 static int stage;static volatile boolean on;static long last,began,alloc0;static Thread render;
 static final int MAX=400000;static final long[] gap=new long[MAX],cpu=new long[MAX],gpu=new long[MAX];static int n,g;static final int[] q=new int[32];static int qi,qo;static long bytes;static long[] gc0;static double t0;
 static Class<?> k(String s)throws Exception{return Class.forName("dev.finestfashion."+s);}
 static Field f(Class<?> c,String s)throws Exception{var x=c.getDeclaredField(s);x.setAccessible(true);return x;}
 static Method m(Class<?> c,String s,Class<?>... p)throws Exception{var x=c.getDeclaredMethod(s,p);x.setAccessible(true);return x;}
 static void log(String s){System.out.println("STRESS "+s);System.out.flush();}
 static void stop(Throwable t){t.printStackTrace();log("FAIL "+t);Runtime.getRuntime().halt(3);}
 static <T> T run(Callable<T> c)throws Exception{var t=new FutureTask<>(c);jobs.add(t);return t.get(180,TimeUnit.SECONDS);}
 static com.sun.management.ThreadMXBean threads(){return (com.sun.management.ThreadMXBean)ManagementFactory.getThreadMXBean();}

 /** With -DstressSpikes=true: what the drawing thread did during frames longer than 40 ms, sampled every other millisecond. It costs a little itself, so times come from runs without it. */
 static final boolean SPIKES=Boolean.getBoolean("stressSpikes");static final List<long[]> spikes=Collections.synchronizedList(new ArrayList<>());static final ConcurrentLinkedQueue<Object[]> seen=new ConcurrentLinkedQueue<>();
 /** What the thread that makes the clothes is busy with, all the time and not only in slow frames. */
 static final Map<String,Integer> work=new ConcurrentHashMap<>();static Thread tailor;
 static void sample(){while(true)try{Thread.sleep(2);if(on){if(tailor==null)for(var t:Thread.getAllStackTraces().keySet())if(t.getName().equals("Finest Fashion tailor"))tailor=t;
   if(tailor!=null){String w="";int c=0;for(var x:tailor.getStackTrace())if(x.getClassName().startsWith("dev.finestfashion")&&c++<4)w+=" < "+x.getClassName().substring(18)+"."+x.getMethodName()+":"+x.getLineNumber();if(c>0)work.merge(w,1,Integer::sum);}}if(!on||render==null)continue;var s=render.getStackTrace();if(s.length==0)continue;String mine="";int found=0;for(var x:s)if(x.getClassName().startsWith("dev.finestfashion")&&found++<5)mine+=" < "+x.getClassName().substring(18)+"."+x.getMethodName()+":"+x.getLineNumber();
  if(mine.isEmpty())for(int i=1;i<Math.min(s.length,9);i++)mine+=" < "+s[i].getClassName().replaceAll(".*\\.","")+"."+s[i].getMethodName();
  seen.add(new Object[]{System.nanoTime(),s[0].getClassName().replaceAll(".*\\.","")+"."+s[0].getMethodName()+mine});}catch(InterruptedException e){return;}}
 /** Reads every picture back from the graphics card and compares all its sizes with the file. */
 static void pictures()throws Exception{
  var W=k("Weave");int good=0,bad=0;var read=m(W,"read",k("Atelier$Sheet"),net.minecraft.server.packs.resources.ResourceManager.class);
  for(Object s:List.copyOf((Collection<?>)f(W,"hung").get(null))){
   Object r=read.invoke(null,s,mc.m_91098_());int[][] all=(int[][])m(r.getClass(),"levels").invoke(r);var at=(net.minecraft.resources.ResourceLocation)f(s.getClass(),"image").get(s);
   mc.m_91097_().m_118506_(at).m_117966_();boolean same=true;
   for(int l=0;l<all.length;l++){int[] is=new int[all[l].length];org.lwjgl.opengl.GL11.glPixelStorei(org.lwjgl.opengl.GL11.GL_PACK_ALIGNMENT,4);org.lwjgl.opengl.GL11.glPixelStorei(org.lwjgl.opengl.GL11.GL_PACK_ROW_LENGTH,0);org.lwjgl.opengl.GL11.glGetTexImage(org.lwjgl.opengl.GL11.GL_TEXTURE_2D,l,org.lwjgl.opengl.GL11.GL_RGBA,org.lwjgl.opengl.GL11.GL_UNSIGNED_BYTE,is);if(!Arrays.equals(is,all[l])){same=false;log("  picture "+at+" size "+l+" differs");}}
   if(same)good++;else bad++;}
  log("pictures same="+good+" different="+bad+" rising="+((Map<?,?>)f(W,"rising").get(null)).size());
 }
 /** Two games on this computer, see duet.py. -DstressShare is the folder where they wait for each other, -DstressJoin the door the guest goes to. The door is open to this computer only, never to the network. */
 static final String SHARE=System.getProperty("stressShare","");static final int JOIN=Integer.getInteger("stressJoin",0);
 static volatile boolean trying;static int tries;
 static void join(){if(!Files.exists(Path.of(SHARE,"open")))return;stage=1;String at="127.0.0.1:"+JOIN;
  net.minecraft.client.gui.screens.ConnectScreen.m_278792_(mc.f_91080_,mc,net.minecraft.client.multiplayer.resolver.ServerAddress.m_171864_(at),new net.minecraft.client.multiplayer.ServerData("stress",at,false),false);}
 static void await(String name,int seconds)throws Exception{long end=System.nanoTime()+seconds*1_000_000_000L;while(!Files.exists(Path.of(SHARE,name))){if(System.nanoTime()>end)throw new Exception("Nobody said "+name);Thread.sleep(20);}}
 /** The look of the other player as this game shows it, or a word for why there is none. */
 static String other()throws Exception{return run(()->{var all=(Map<?,?>)f(k("Avatar"),"others").get(null);if(all.isEmpty())return "nobody";if(all.size()>1)return "several";var a=all.values().iterator().next();var l=f(k("Avatar"),"shown").get(a);return l==null?"bare":(String)m(k("Look"),"text").invoke(l);});}
 static void tell(){if(!SPIKES)return;var all=new HashMap<String,Integer>();var long_=new LinkedHashMap<long[],Map<String,Integer>>();int n=0;var list=List.copyOf(spikes);for(Object[] o;(o=seen.poll())!=null;){long at=(Long)o[0];for(long[] s:list)if(at>s[0]&&at<=s[1]){all.merge((String)o[1],1,Integer::sum);n++;if(s[1]-s[0]>150_000_000L)long_.computeIfAbsent(s,k->new HashMap<>()).merge((String)o[1],1,Integer::sum);break;}}
  long_.forEach((s,w)->{log("  frame of "+(s[1]-s[0])/1_000_000+" ms");w.entrySet().stream().sorted((a,b)->b.getValue()-a.getValue()).limit(8).forEach(e->log("      "+e.getValue()+" "+e.getKey()));});
  int busy=work.values().stream().mapToInt(x->x).sum();log("  tailor samples="+busy);work.entrySet().stream().sorted((a,b)->b.getValue()-a.getValue()).limit(24).forEach(e->log("    "+e.getValue()+e.getKey()));work.clear();
  spikes.clear();log("  spikes="+list.size()+" samples="+n);all.entrySet().stream().sorted((a,b)->b.getValue()-a.getValue()).limit(22).forEach(e->log("    "+e.getValue()+" "+e.getKey()));}

 @SubscribeEvent public static void tick(TickEvent.ClientTickEvent e){
  if(e.phase!=TickEvent.Phase.START)return;render=Thread.currentThread();
  if(mc.f_91074_==null){
   if(JOIN>0){if(stage==0&&mc.f_91080_ instanceof net.minecraft.client.gui.screens.TitleScreen)join();
    else if(!trying&&mc.f_91080_ instanceof net.minecraft.client.gui.screens.DisconnectedScreen d){
     // The very first connection of a fresh game sometimes loses the first message of Forge, with and without the mod. The next one works.
     if(tries++<1){log("turned away, trying again");stage=0;mc.m_91152_(new net.minecraft.client.gui.screens.TitleScreen());}else stop(new Exception("Turned away: "+d.m_142562_().getString()));}}
   else if(stage==0&&mc.f_91080_ instanceof net.minecraft.client.gui.screens.TitleScreen&&titled==0){titled=System.nanoTime();}
   else if(stage==0&&mc.f_91080_ instanceof net.minecraft.client.gui.screens.TitleScreen&&System.nanoTime()-titled>TITLE*1_000_000_000L){stage=1;log("enters after "+TITLE+" s at the title, rehearsal "+(Thread.getAllStackTraces().keySet().stream().anyMatch(t->t.getName().equals("Finest Fashion rehearsal"))?"still going":"over"));
    mc.m_231466_().m_233157_("stress",new LevelSettings("stress",GameType.CREATIVE,false,net.minecraft.world.Difficulty.PEACEFUL,true,new GameRules(),WorldDataConfiguration.f_244649_),new WorldOptions(1L,false,false),a->a.m_175515_(Registries.f_256729_).m_123013_(WorldPresets.f_226438_).m_247748_());}
   if(stage<2)return;
  }else if(stage==1){stage=2;var t=new Thread(()->{try{Thread.sleep(6000);plan();log("DONE");run(()->{mc.m_91395_();return null;});}catch(Throwable x){stop(x);}},"stress plan");t.setDaemon(true);t.start();if(SPIKES){var w=new Thread(Stress::sample,"stress samples");w.setDaemon(true);w.start();}}
  for(FutureTask<?> j;(j=jobs.poll())!=null;)j.run();
 }
 @SubscribeEvent public static void draw(TickEvent.RenderTickEvent e){
  if(e.phase==TickEvent.Phase.END){drawn++;try{shoot();}catch(Throwable t){stop(t);}}
  if(stage<2)return;long now=System.nanoTime();
  if(e.phase==TickEvent.Phase.START){
   if(on&&last!=0&&n<MAX){gap[n]=now-last;if(n>0&&gap[n]>50_000_000L&&!pressed.isEmpty())late.merge(touched+" "+pressed,1,Integer::sum);if(SPIKES&&n>0&&gap[n]>40_000_000L)spikes.add(new long[]{last,now});}last=now;began=now;alloc0=threads().getThreadAllocatedBytes(Thread.currentThread().getId());
   if(q[0]==0)GL15.glGenQueries(q);
   while(qo<qi&&(qi-qo>14||GL15.glGetQueryObjecti(q[(qo%16)*2+1],GL15.GL_QUERY_RESULT_AVAILABLE)!=0)){long a=GL33.glGetQueryObjecti64(q[(qo%16)*2],GL15.GL_QUERY_RESULT),b=GL33.glGetQueryObjecti64(q[(qo%16)*2+1],GL15.GL_QUERY_RESULT);if(on&&g<MAX)gpu[g++]=b-a;qo++;}
   GL33.glQueryCounter(q[(qi%16)*2],GL33.GL_TIMESTAMP);
  }else if(began!=0){GL33.glQueryCounter(q[(qi%16)*2+1],GL33.GL_TIMESTAMP);qi++;if(on&&n<MAX){cpu[n++]=now-began;bytes+=threads().getThreadAllocatedBytes(Thread.currentThread().getId())-alloc0;}}
 }
 /** A camera beside the wearer that goes along with them: from which side in the world, how steep, how far, how high it aims. */
 static volatile float[] orbit;
 @SubscribeEvent public static void side(net.minecraftforge.client.event.ViewportEvent.ComputeCameraAngles e)throws Exception{
  var o=orbit;if(o==null||mc.f_91074_==null)return;var p=mc.f_91074_.m_20318_((float)e.getPartialTick());double a=Math.toRadians(o[0]),b=Math.toRadians(o[1]);
  var put=net.minecraft.client.Camera.class.getDeclaredMethod("m_90584_",double.class,double.class,double.class);put.setAccessible(true);
  put.invoke(e.getCamera(),p.f_82479_+Math.sin(a)*Math.cos(b)*o[2],p.f_82480_+o[3]+Math.sin(b)*o[2],p.f_82481_-Math.cos(a)*Math.cos(b)*o[2]);e.setYaw(o[0]);e.setPitch(o[1]);
 }
 static volatile String reel;static int taken,wanted;static long every,due;static final ExecutorService paper=Executors.newSingleThreadExecutor(r->{var t=new Thread(r,"stress pictures");t.setDaemon(true);return t;});
 /** One picture of a series, straight from the frame that was drawn. Moments of the clock, not frames, so a series shows the real pace. */
 static void shoot()throws Exception{
  if(reel==null||System.nanoTime()<due)return;due=Math.max(due+every,System.nanoTime()-every);var t=mc.m_91385_();int w=t.f_83915_,h=t.f_83916_;var b=org.lwjgl.BufferUtils.createByteBuffer(w*h*4);
  GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,t.f_83920_);GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER,0);GL11.glPixelStorei(GL11.GL_PACK_ALIGNMENT,4);GL11.glPixelStorei(GL11.GL_PACK_ROW_LENGTH,0);
  GL11.glReadPixels(0,0,w,h,GL11.GL_RGBA,GL11.GL_UNSIGNED_BYTE,b);String to=String.format(Locale.ROOT,"shots/%s_%03d_%d_%d.rgba",reel,taken++,w,h);if(taken>=wanted)reel=null;
  paper.submit(()->{byte[] d=new byte[w*h*4];b.get(0,d);Files.createDirectories(Path.of("shots"));return Files.write(Path.of(to),d);});
 }
 /** Holds these keys of the player and lets go of all others. */
 static void keys(Collection<String> held)throws Exception{String[] all={"forward","left","back","right","jump","sneak","sprint"};
  run(()->{for(int i=0;i<all.length;i++)((net.minecraft.client.KeyMapping)f(net.minecraft.client.Options.class,"f_"+(92085+i)+"_").get(mc.f_91066_)).m_7249_(held.contains(all[i]));return null;});}
 /** Presses the key that is set for the next or the previous outfit, as the keyboard does. */
 static void tap(String which)throws Exception{run(()->{var key=(net.minecraft.client.KeyMapping)f(Class.forName("dev.finestfashion.FinestFashion$Events"),which.equals("next")?"next":"before").get(null);net.minecraft.client.KeyMapping.m_90835_(key.getKey());return null;});}
 static long[] gc(){long c=0,t=0;for(var b:ManagementFactory.getGarbageCollectorMXBeans()){c+=b.getCollectionCount();t+=b.getCollectionTime();}return new long[]{c,t};}
 static void start()throws Exception{run(()->{n=g=0;bytes=0;last=0;gc0=gc();t0=System.nanoTime();on=true;return null;});}
 static String ms(long[] a,int c,double p){if(c==0)return "-";long[] b=Arrays.copyOf(a,c);Arrays.sort(b);return String.format(Locale.ROOT,"%.2f",b[(int)Math.min(c-1,p*c)]/1e6);}
 static void end(String name)throws Exception{
  run(()->{on=false;return null;});int c=Math.max(1,n-1);long[] x=Arrays.copyOfRange(gap,1,Math.max(2,n)),y=gc();int slow=0,bad=0;for(int i=0;i<c;i++){if(x[i]>50e6)slow++;if(x[i]>16.7e6)bad++;}
  log(name+String.format(Locale.ROOT," frames=%d sec=%.1f gap50=%s gap95=%s gap99=%s worst=%s over16=%d over50=%d cpu50=%s cpu99=%s gpu50=%s gpu99=%s allocKBperFrame=%.0f gc=%d gcMs=%d ",n,(System.nanoTime()-t0)/1e9,ms(x,c,.5),ms(x,c,.95),ms(x,c,.99),ms(x,c,.99999),bad,slow,ms(cpu,n,.5),ms(cpu,n,.99),ms(gpu,g,.5),ms(gpu,g,.99),bytes/1024./Math.max(1,n),y[0]-gc0[0],y[1]-gc0[1])+state(false));tell();
 }
 static int size(String c,String name){try{var o=f(k(c),name).get(null);return o instanceof Collection<?> l?l.size():((Map<?,?>)o).size();}catch(Exception e){return -1;}}
 /** Memory of heap, process and graphics card, and how full the caches of the mod are. */
 static String state(boolean clean)throws Exception{
  if(clean){for(int i=0;i<3;i++){System.gc();Thread.sleep(250);}}
  return run(()->{int free=GL.getCapabilities().GL_NVX_gpu_memory_info?GL11.glGetInteger(0x9049)/1024:-1,err=GL11.glGetError();var r=Runtime.getRuntime();var os=(com.sun.management.OperatingSystemMXBean)ManagementFactory.getOperatingSystemMXBean();int waiting=0;
   try{var o=(Map<?,?>)f(k("Shade"),"done").get(null);synchronized(o){for(var v:o.values())if(v instanceof Future<?> w&&!w.isDone())waiting++;}}catch(Exception e){waiting=-1;}
   return String.format(Locale.ROOT,"heapMB=%d reservedMB=%d directMB=%d codeMB=%d processMB=%d vramFreeMB=%d looks=%d shades=%d shadesWaiting=%d hung=%d dyes=%d shelf=%d others=%d glError=%d",(r.totalMemory()-r.freeMemory())>>20,r.totalMemory()>>20,ManagementFactory.getPlatformMXBeans(BufferPoolMXBean.class).stream().mapToLong(BufferPoolMXBean::getMemoryUsed).sum()>>20,ManagementFactory.getMemoryMXBean().getNonHeapMemoryUsage().getCommitted()>>20,os.getCommittedVirtualMemorySize()>>20,free,size("Composer","made"),size("Shade","done"),waiting,size("Weave","hung"),size("Dye","slots"),size("Wardrobe","shelf"),size("Avatar","others"),err);});
 }
 // With ~ in front the text may name things that do not exist.
 static Object look(String t)throws Exception{if(t.startsWith("~"))return m(k("Look"),"parse",String.class,boolean.class).invoke(null,t.substring(1),false);if(!t.startsWith("{"))return m(k("Look"),"preset",String.class).invoke(null,t);Object l=m(k("Look"),"parse",String.class,boolean.class).invoke(null,t,false);
  // A piece the mod does not know is left out without a word. A plan with such a piece would test nothing.
  var ids=java.util.regex.Pattern.compile("\"\\d+-\\d+-\\d+\"").matcher(t);String is=(String)m(k("Look"),"text").invoke(l);while(ids.find())if(!is.contains(ids.group()))throw new Exception("The look lost "+ids.group()+": "+is);return l;}
 static Object self()throws Exception{return f(k("Avatar"),"self").get(null);}
 static void wear(String t)throws Exception{run(()->{m(k("Avatar"),"wear",k("Look")).invoke(self(),look(t));return null;});}
 static void ready()throws Exception{long end=System.nanoTime()+60_000_000_000L;while(!run(()->{m(k("Avatar"),"refresh").invoke(self());return (boolean)m(k("Avatar"),"finished").invoke(self());})){if(System.nanoTime()>end)throw new Exception("A look never became ready");Thread.sleep(20);}}
 static Object figure()throws Exception{return f(k("Salon"),"figure").get(null);}
 static void command(String s)throws Exception{var v=mc.m_91092_();v.m_18691_(()->v.m_129892_().m_230957_(v.m_129893_().m_81324_(),s)).get(60,TimeUnit.SECONDS);}
 static volatile String pressed="";static volatile int touched;
 /** How many frames took longer than 50 ms after which press. A spell of them begins with the control that caused it. */
 static final Map<String,Integer> late=Collections.synchronizedMap(new LinkedHashMap<>());
 /** Presses a control of the salon by its name, as the keyboard does. */
 static void press(String id)throws Exception{try{run(()->{if(k("Salon").isInstance(mc.f_91080_))f(k("Salon"),"activate").set(mc.f_91080_,id);return null;});frames(2);}catch(Exception e){throw new Exception("After pressing "+id,e);}}
 /** What can be pressed on the open page. */
 static List<String> ids()throws Exception{return run(()->k("Salon").isInstance(mc.f_91080_)?new ArrayList<>((List<String>)f(k("Salon"),"order").get(mc.f_91080_)):new ArrayList<>());}
 static volatile long drawn;
 static void frames(int c)throws Exception{long to=drawn+c,end=System.nanoTime()+20_000_000_000L;while(drawn<to){if(System.nanoTime()>end)throw new Exception("The game draws no more");Thread.sleep(1);}}
 static void plan()throws Exception{
  var ids=(List<?>)List.of(Files.readString(Path.of("presets.txt")).trim().split("\\s+"));
  for(String line:Files.readAllLines(Path.of("plan.txt"))){
   if(line.isBlank())continue;String[] a=line.trim().split(" +");String name=a[0]+(a.length>1?"_"+a[1].substring(0,Math.min(24,a[1].length())):"");
   switch(a[0]){
    case "camera"->run(()->{mc.f_91066_.m_92157_(net.minecraft.client.CameraType.values()[Integer.parseInt(a[1])]);return null;});
    case "size"->run(()->{var w=mc.m_91268_();f(w.getClass(),"f_85361_").setInt(w,Integer.parseInt(a[1]));f(w.getClass(),"f_85362_").setInt(w,Integer.parseInt(a[2]));mc.m_5741_();return null;});
    case "command"->command(line.trim().substring(8));
    // from which side of the world, how steep, how far, how high. Without numbers the camera of the game is back.
    case "orbit"->{float[] o=new float[4];for(int i=0;i<4&&a.length>4;i++)o[i]=Float.parseFloat(a[i+1]);orbit=a.length>4?o:null;}
    // forward left back right jump sneak sprint, held until the next line of keys
    case "keys"->keys(List.of(a));
    // degrees, milliseconds: the player turns like with the mouse, while the plan goes on
    case "spin"->{float by=Float.parseFloat(a[1]);long time=Long.parseLong(a[2]);var t=new Thread(()->{try{long from=System.nanoTime();float[] done={0};while(done[0]!=by){float to=by*(float)Math.min(1,(System.nanoTime()-from)/1e6/time);run(()->{mc.f_91074_.m_146922_(mc.f_91074_.m_146908_()+to-done[0]);return null;});done[0]=to;Thread.sleep(6);}}catch(Throwable x){stop(x);}},"stress spin");t.setDaemon(true);t.start();}
    // degrees below the horizon the player looks at
    case "tilt"->run(()->{mc.f_91074_.m_146926_(Float.parseFloat(a[1]));return null;});
    // name, pictures, milliseconds between two
    case "reel"->{every=(long)(1e6*Double.parseDouble(a[3]));wanted=Integer.parseInt(a[2]);taken=0;due=System.nanoTime();reel=a[1];while(reel!=null)Thread.sleep(5);paper.submit(()->null).get();log("reel "+a[1]);}
    case "bare"->{run(()->{m(k("Avatar"),"wear",k("Look")).invoke(self(),(Object)null);return null;});}
    case "wear"->{wear(line.trim().substring(5));ready();Thread.sleep(2500);}
    case "sleep"->Thread.sleep(Long.parseLong(a[1]));
    // seconds
    case "watch"->{start();Thread.sleep((long)(1000*Double.parseDouble(a[2])));end(name);}
    // rounds, milliseconds between two presets
    case "cycle"->{int r=Integer.parseInt(a[1]);for(int i=0;i<r;i++){start();for(Object id:ids){wear((String)id);Thread.sleep(Long.parseLong(a[2]));}ready();end("cycle_"+(i+1));}}
    case "state"->log(name+" "+state(true));
    // next, previous or a seed for a random order, milliseconds of looking at each: puts on every outfit with the real keys (or as the salon does), as somebody who has just come into the world. How long until each is there, and how long the longest frame meanwhile.
    case "first"->{var list=new ArrayList<Object>(ids);boolean keyed=!a[1].matches("\\d+");if(!keyed)Collections.shuffle(list,new Random(Long.parseLong(a[1])));var wait=new ArrayList<Long>();var hang=new ArrayList<Long>();start();
      for(int i=0;i<list.size();i++){int from=n;long t=System.nanoTime();String id=(String)list.get(i);if(keyed)tap(a[1]);else run(()->{m(k("Closet"),"wear",k("Look")).invoke(null,look(id));return null;});
       if(keyed)Thread.sleep(60);while(!run(()->(boolean)m(k("Avatar"),"finished").invoke(self()))){if(System.nanoTime()-t>60_000_000_000L)throw new Exception("Never ready: "+id);Thread.sleep(3);}
       long is=(System.nanoTime()-t)/1_000_000;Thread.sleep(Long.parseLong(a[2]));long top=0,slow=0;for(int k=Math.max(1,from);k<n;k++){top=Math.max(top,gap[k]);if(gap[k]>50_000_000L)slow++;}wait.add(is);hang.add(top/1_000_000);
       log("  first "+run(()->f(f(k("Closet"),"trunk").get(null).getClass(),"worn").get(f(k("Closet"),"trunk").get(null)))+" readyMs="+is+" longestFrameMs="+top/1_000_000+" over50="+slow);}
      end(name);var w=new ArrayList<>(wait);var h=new ArrayList<>(hang);Collections.sort(w);Collections.sort(h);int c=w.size();log("first outfits="+c+" ready50="+w.get(c/2)+" ready95="+w.get((int)(c*.95))+" readyMost="+w.get(c-1)+" frame50="+h.get(c/2)+" frame95="+h.get((int)(c*.95))+" frameMost="+h.get(c-1));}
    // next or previous, presses, milliseconds between two: what the real keys go through
    case "turn"->{int c=Integer.parseInt(a[2]);var way=new ArrayList<String>();for(int i=0;i<c;i++){tap(a[1]);Thread.sleep(Long.parseLong(a[3]));way.add(run(()->(String)f(f(k("Closet"),"trunk").get(null).getClass(),"worn").get(f(k("Closet"),"trunk").get(null))));}
      var each=new HashSet<>(way);var missing=new ArrayList<Object>(ids);missing.removeAll(each);log("turn "+a[1]+" presses="+c+" different="+each.size()+" missing="+missing+" way="+way);}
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
    // every page, every piece and every tab of the salon, and what can be pressed there
    case "visit"->{run(()->{m(k("Salon"),"shut").invoke(mc.f_91080_);return null;});var all=new TreeSet<String>();int places=0;int pages=((Object[])f(k("Salon"),"PAGES").get(null)).length;start();
      for(int i=0;i<pages;i++){press("page"+i);var here=ids();all.addAll(here);places++;
       for(String x:here)if(x.matches("open.*")){press(x);var in=ids();all.addAll(in);places++;for(String y:in)if(y.startsWith("part")){press(y);all.addAll(ids());places++;}}}
      end("visit");log("visited places="+places+" controls="+all.size());Files.write(Path.of("controls.txt"),all);System.out.println("CONTROLS "+String.join(" ",all));}
    // presses that many controls by chance, always in the same order for the same seed. Whatever opens a window of the system or leaves the salon is left out.
    case "press"->{var dice=new Random(Long.parseLong(a[2]));int many=Integer.parseInt(a[1]),done=0,opened=0;late.clear();var way=new ArrayList<String>();start();for(int i=0;i<many;i++){
      var list=new ArrayList<>(ids());list.removeIf(x->x.matches("close|export|import|tofile|fromfile|file|clip|photo|snap|none|wear|act6|curtsy2"));
      if(list.isEmpty()){run(()->{if(!(k("Salon").isInstance(mc.f_91080_)))m(k("Salon"),"open",Object.class).invoke(null,(Object)null);return null;});opened++;Thread.sleep(400);continue;}
      String x=list.get(dice.nextInt(list.size()));touched=done;pressed=x;way.add(x);press(x.startsWith("~")?x+(dice.nextBoolean()?"+":"-"):x);done++;
      if(dice.nextInt(6)==0){int key=dice.nextBoolean()?90:89;run(()->{mc.f_91080_.m_7933_(key,0,2);return null;});}}
      end(name);pressed="";if(!late.isEmpty())log("  late "+late);Files.write(Path.of("way.txt"),way);log("pressed "+done+" opened="+opened+" "+state(true));}
    // page, piece or -, how far down, words: leaves a list and comes back, searches in it and clears the search, chooses, takes it back. The place in the list has to be the same.
    case "keeps"->{Runnable there=()->{try{press("page"+a[1]);if(!a[2].equals("-"))press("open"+a[2]);press("partStyle");}catch(Exception e){throw new RuntimeException(e);}};there.run();Thread.sleep(2500);float far=Float.parseFloat(a[3]);
      java.util.function.BiFunction<Float,String,Callable<Float>> at=(to,words)->()->{Object s=f(k("Salon"),"now").get(null);if(words!=null)f(s.getClass(),"find").set(s,words);var map=(Map<String,Float>)f(s.getClass(),"scroll").get(s);String id="page"+f(s.getClass(),"page").get(s)+f(s.getClass(),"open").get(s)+f(s.getClass(),"part").get(s)+(((String)f(s.getClass(),"find").get(s)).isEmpty()?"":"?");if(to!=null)map.put(id,to);return map.getOrDefault(id,0f);};
      run(at.apply(far,null));frames(5);float from=run(at.apply(null,null));var out=new StringBuilder();boolean good=from>50;
      press("page4");frames(20);there.run();frames(20);float x=run(at.apply(null,null));out.append(" otherPage=").append(x);good&=Math.abs(x-from)<1;
      run(at.apply(null,a[4].replace('_',' ')));frames(10);x=run(at.apply(null,null));out.append(" search=").append(x);good&=x==0;run(at.apply(null,""));frames(10);x=run(at.apply(null,null));out.append(" cleared=").append(x);good&=Math.abs(x-from)<1;
      var list=new ArrayList<>(ids());list.removeIf(y->!y.matches("(hair|from|face|figure|bag)[a-z0-9_]+")||y.matches("fromfile"));press(list.get(list.size()/2));frames(5);x=run(at.apply(null,null));out.append(" chosen=").append(x);good&=Math.abs(x-from)<1;press("undo");Thread.sleep(1500);frames(5);x=run(at.apply(null,null));out.append(" undone=").append(x);good&=Math.abs(x-from)<1;
      log("keeps page="+a[1]+" piece="+a[2]+" from="+from+out+(good?" good":"  THE LIST MOVED"));}
    // page, piece or -, taps, milliseconds between two, how far down: chooses things of a long list faster than the tailor works. The list has to stay where it is.
    case "taps"->{press("page"+a[1]);if(!a[2].equals("-"))press("open"+a[2]);press("partStyle");Thread.sleep(2500);var dice=new Random(7);int many=Integer.parseInt(a[3]),none=0,seen=0,done=0;float far=Float.parseFloat(a[5]),most=0;
      java.util.function.Function<Float,Callable<Float>> at=to->()->{Object s=f(k("Salon"),"now").get(null);String id="page"+f(s.getClass(),"page").get(s)+f(s.getClass(),"open").get(s)+f(s.getClass(),"part").get(s);var map=(Map<String,Float>)f(s.getClass(),"scroll").get(s);if(to!=null)map.put(id,to);return map.getOrDefault(id,0f);};
      run(at.apply(far));frames(3);float from=run(at.apply(null));start();
      for(int i=0;i<many;i++){long due=System.nanoTime()+Long.parseLong(a[4])*1_000_000L;var list=new ArrayList<>(ids());list.removeIf(x->!x.matches("(hair|from|face|figure|bag)[a-z0-9_]+")||x.matches("fromfile"));
       if(!list.isEmpty()){String x=list.get(dice.nextInt(list.size()));run(()->{f(k("Salon"),"activate").set(mc.f_91080_,x);return null;});done++;}
       do{long was=drawn;boolean[] list_={false};float is=run(()->{list_[0]=((List<String>)f(k("Salon"),"order").get(mc.f_91080_)).stream().anyMatch(x->x.matches("(hair|from|face|figure|bag)[a-z0-9_]+"));return at.apply(null).call();});seen++;if(!list_[0])none++;most=Math.max(most,Math.abs(is-from));while(drawn==was)Thread.sleep(1);}while(System.nanoTime()<due);}
      end(name+"_"+a[2]);log("taps page="+a[1]+" piece="+a[2]+" from="+from+" chosen="+done+" of "+many+" moved="+most+" framesWithoutList="+none+" of "+seen);if(from<Math.min(far,50)||most>1)log("  THE LIST MOVED");}
    case "reload"->{run(()->mc.m_91391_()).get(120,TimeUnit.SECONDS);Thread.sleep(4000);}
    case "pictures"->run(()->{pictures();return null;});
    // opens the world for one more player on this computer: the door
    case "host"->{int door=Integer.parseInt(a[1]);var v=mc.m_91092_();v.m_18691_(()->{v.m_129985_(false);try{v.m_129919_().m_9711_(java.net.InetAddress.getByName("127.0.0.1"),door);}catch(java.io.IOException x){throw new java.io.UncheckedIOException(x);}return null;}).get(60,TimeUnit.SECONDS);Files.writeString(Path.of(SHARE,"open"),"");log("host "+door);}
    // writes down what is worn here now, so that the other game can expect it with @NAME
    case "tell"->Files.writeString(Path.of(SHARE,a[1]),run(()->(String)m(k("Look"),"text").invoke(m(k("Closet"),"worn").invoke(null))));
    case "say"->Files.writeString(Path.of(SHARE,a[1]),"");
    case "await"->await(a[1],a.length>2?Integer.parseInt(a[2]):90);
    // puts a look on as the wardrobe does, so the others get to know it. Without a look: nothing.
    case "put"->{String t=line.trim().substring(3).trim();run(()->{m(k("Closet"),"wear",k("Look")).invoke(null,t.isEmpty()?null:look(t));return null;});if(!t.isEmpty())ready();}
    case "gesture"->{int g=Integer.parseInt(a[1]);run(()->{m(k("Closet"),"gesture",int.class).invoke(null,g);return null;});}
    // this look, bare or nobody must be what this game shows of the other player within ten seconds
    case "expect"->{String said=line.trim().substring(7),t=said.startsWith("@")?Files.readString(Path.of(SHARE,said.substring(1))):said,want=t.matches("nobody|bare")?t:run(()->(String)m(k("Look"),"text").invoke(look(t))),is="";long from=System.nanoTime();while(!(is=other()).equals(want)&&System.nanoTime()-from<10_000_000_000L)Thread.sleep(20);
     boolean good=is.equals(want);log((good?"seen ":"NOT SEEN ")+t.substring(0,Math.min(60,t.length()))+" afterMs="+(System.nanoTime()-from)/1_000_000+(good?"":" but "+is));}
    // after quit: makes the wardrobe stored in the world as old as one of 3.0, with so many presets in its rotation and nothing noted. Saved looks stay in it.
    case "aged"->{int many=Integer.parseInt(a[1]);var file=new java.io.File("saves/stress/data/finest_fashion.dat");var t=net.minecraft.nbt.NbtIo.m_128937_(file);var all=t.m_128469_("data").m_128469_("players");int done=0;
     for(String who:all.m_128431_()){var p=all.m_128469_(who);var b=new StringBuilder();for(int i=0;i<p.m_128451_("parts");i++)b.append(p.m_128461_("t"+i));var o=com.google.gson.JsonParser.parseString(b.toString()).getAsJsonObject();
      o.remove("known");var was=o.getAsJsonArray("rotation");var now=new com.google.gson.JsonArray();ids.subList(0,many).forEach(x->now.add((String)x));for(var e:was)if(e.getAsString().startsWith("my:")||e.getAsString().equals("none"))now.add(e);o.add("rotation",now);
      String text=o.toString();p=new net.minecraft.nbt.CompoundTag();int n=0;for(int i=0;i<text.length();i+=16000)p.m_128359_("t"+n++,text.substring(i,Math.min(text.length(),i+16000)));p.m_128405_("parts",n);all.m_128365_(who,p);done++;}
     net.minecraft.nbt.NbtIo.m_128944_(t,file);log("aged players="+done+" presets="+many);}
    // the rotation, the saved looks and the favorites this game knows of
    case "trunk"->log("trunk "+run(()->{var t=f(k("Closet"),"trunk").get(null);var r=(List<?>)f(t.getClass(),"rotation").get(t);return "rotation="+r.size()+" own="+r.stream().filter(x->x.toString().startsWith("my:")).count()+" none="+r.contains("none")+" presets="+r.stream().filter(ids::contains).distinct().count()+" saved="+((Map<?,?>)f(t.getClass(),"saved").get(t)).keySet()+" favorites="+f(t.getClass(),"favorites").get(t)+" worn="+f(t.getClass(),"worn").get(t);}));
    // binds the two keys of the mod to other keys, by the names Minecraft uses
    case "bind"->{run(()->{int i=1;for(String w:List.of("next","before")){var key=(net.minecraft.client.KeyMapping)f(Class.forName("dev.finestfashion.FinestFashion$Events"),w).get(null);key.m_90848_(com.mojang.blaze3d.platform.InputConstants.m_84851_(a[i++]));}net.minecraft.client.KeyMapping.m_90854_();return null;});log("bind "+a[1]+" "+a[2]);}
    // goes back into the world of before, after quit. What was worn there must be worn again.
    case "again"->{run(()->{mc.m_231466_().m_233133_(new net.minecraft.client.gui.screens.TitleScreen(),"stress");return null;});long end=System.nanoTime()+60_000_000_000L;while(run(()->mc.f_91074_)==null){if(System.nanoTime()>end)throw new Exception("The world did not open again");Thread.sleep(50);}Thread.sleep(5000);log("again");}
    case "worn"->{String t=line.trim().substring(5),want=t.equals("none")?"none":run(()->(String)m(k("Look"),"text").invoke(look(t))),is=run(()->{var l=m(k("Closet"),"worn").invoke(null);return l==null?"none":(String)m(k("Look"),"text").invoke(l);});log((is.equals(want)?"kept ":"NOT KEPT ")+t.substring(0,Math.min(60,t.length()))+(is.equals(want)?"":" but "+is));}
    // strokes of the right hand, milliseconds between two, while the plan goes on
    case "swing"->{int c=Integer.parseInt(a[1]);long time=Long.parseLong(a[2]);var t=new Thread(()->{try{for(int i=0;i<c;i++){run(()->{mc.f_91074_.m_6674_(net.minecraft.world.InteractionHand.MAIN_HAND);return null;});Thread.sleep(time);}}catch(Throwable x){stop(x);}},"stress swing");t.setDaemon(true);t.start();}
    // goes to the other player's world again and says how long that took, with all threads of this game if it takes long
    case "join"->{long begin=System.nanoTime();boolean told=false;trying=true;run(()->{mc.m_91152_(new net.minecraft.client.gui.screens.TitleScreen());join();stage=2;return null;});String end=null;
     while(end==null){Thread.sleep(20);long gone=(System.nanoTime()-begin)/1_000_000;String is=run(()->mc.f_91074_!=null?"in":mc.f_91080_ instanceof net.minecraft.client.gui.screens.DisconnectedScreen d?"turned away: "+d.m_142562_().getString():"");
      if(!told&&gone>8000){told=true;log("join slow");Thread.getAllStackTraces().forEach((t,w)->System.out.println("THREAD "+t.getName()+" "+t.getState()+" "+Arrays.toString(w)));}
      if(!is.isEmpty())end=is;else if(gone>60000)end="gave up";if(end!=null)log("join "+end+" afterMs="+gone);}trying=false;}
    // names of all players and how many of their figures this game has
    case "people"->log("people "+run(()->{var n=new TreeSet<String>();for(var p:mc.f_91073_.m_6907_())n.add(p.m_6302_());return n+" figures="+((Map<?,?>)f(k("Avatar"),"others").get(null)).size();}));
    // what the mod itself wrote into the chat, whether notices are on, and what the settings on the disk say
    case "chat"->log("chat "+run(()->{var l=new ArrayList<String>();for(var o:(List<?>)f(net.minecraft.client.gui.components.ChatComponent.class,"f_93760_").get(mc.f_91065_.m_93076_())){var c=((net.minecraft.client.GuiMessage)o).f_240363_();if(c.getString().startsWith("[Finest Fashion]")||c.getString().contains("nknown"))l.add(c.getString());}
     var p=Path.of("config/finest_fashion/settings.json");return l+" notices="+f(k("Taste"),"notices").get(null)+" saved="+(Files.exists(p)?Files.readString(p).replaceAll("(?s).*(\"update_notices\"[^,}]*).*","$1").trim():"-");}));
    // opens the chat and clicks with the left button on these words, where they are drawn, the way of a real click
    case "click"->{String words=line.trim().substring(6);run(()->{mc.m_91152_(new net.minecraft.client.gui.screens.ChatScreen(""));return null;});Thread.sleep(700);
     log("click "+run(()->{var chat=mc.f_91065_.m_93076_();var w=mc.m_91268_();for(int y=w.m_85446_()-1;y>0;y-=2)for(int x=2;x<w.m_85445_();x+=2){var s=chat.m_93800_(x,y);if(s==null||s.m_131182_()==null)continue;
      double sx=(double)w.m_85443_()/w.m_85445_(),sy=(double)w.m_85444_()/w.m_85446_();var h=mc.f_91067_;f(h.getClass(),"f_91507_").setDouble(h,(x+4)*sx);f(h.getClass(),"f_91508_").setDouble(h,(y+.5)*sy);var press=m(h.getClass(),"m_91530_",long.class,int.class,int.class,int.class);
      String said=s.m_131182_().m_130622_()+" "+s.m_131182_().m_130623_();press.invoke(h,w.m_85439_(),0,1,0);press.invoke(h,w.m_85439_(),0,0,0);return "at "+x+" "+y+" "+said;}return "NOT FOUND "+words;}));Thread.sleep(700);run(()->{mc.m_91152_(null);return null;});}
    // The list of mods of the title screen, with this mod chosen: its name, version, author, description and logo.
    case "modlist"->{String t=run(()->{var c=Class.forName("net.minecraftforge.client.gui.ModListScreen");var v=(net.minecraft.client.gui.screens.Screen)c.getConstructor(net.minecraft.client.gui.screens.Screen.class).newInstance((Object)null);mc.m_91152_(v);
      var list=f(c,"modList").get(v);for(Object e:((net.minecraft.client.gui.components.events.ContainerEventHandler)list).m_6702_()){var i=e.getClass().getMethod("getInfo").invoke(e);if(i.getClass().getMethod("getModId").invoke(i).equals("finest_fashion")){m(c,"setSelected",e.getClass()).invoke(v,e);
       return i.getClass().getMethod("getVersion").invoke(i)+" logo="+i.getClass().getMethod("getLogoFile").invoke(i)+" author="+((net.minecraftforge.forgespi.language.IModInfo)i).getConfig().getConfigElement("authors")+" license="+((net.minecraftforge.forgespi.language.IModInfo)i).getOwningFile().getLicense();}}return "not found";});Thread.sleep(1500);log("modlist "+t);}
    case "notices"->{run(()->{m(k("Herald"),"listen",boolean.class).invoke(null,a[1].equals("on"));return null;});}
    case "quit"->{run(()->{mc.f_91073_.m_7462_();mc.m_91399_();mc.m_91152_(new net.minecraft.client.gui.screens.TitleScreen());return null;});Thread.sleep(3000);}
    default->throw new Exception("Unknown step: "+line);
   }
  }
 }
}
