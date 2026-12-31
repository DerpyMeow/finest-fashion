package showcase;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import com.mojang.blaze3d.pipeline.RenderTarget;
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
 * A helper mod for pictures, never part of Finest Fashion. It opens an empty world, goes to the photography page of the
 * salon and follows script.txt. The game window stays hidden. Pictures are drawn at twice their size and halved on the
 * graphics card, which smooths the edges.
 *
 * pick id            puts an outfit on as it ships and waits until its cloth is ready and at rest
 * view yaw pitch far high side   where the camera stands
 * size w h           the size that is drawn, twice the size of the picture
 * set Class field value          a setting of the mod
 * page n piece tab   one of the pages of the salon, with everything on it
 * gaze side down    turns the head, in degrees. Below zero she looks up
 * act n              what she does, by the numbers in Figure. 10 sits, 11 rides, 12 swims, 13 glides
 * photo name         one picture, shortly after a blink, without a gesture, as raw RGBA from bottom to top
 * film name turn all one turn on the spot in "turn" frames, "all" frames long, sent to ffmpeg at 60 frames a second
 *
 * Game names are written as Forge 47 for 1.20.1 has them at run time.
 */
@Mod("showcase_camera")
public final class Camera{
 public Camera(){net.minecraftforge.common.MinecraftForge.EVENT_BUS.register(Camera.class);}
 static final Minecraft mc=Minecraft.m_91087_();
 static final int BLINK=74,REST=45;
 static List<String> script;static int at,wait=60,stage,patience;static boolean dressing;
 static Field f(Class<?> c,String n)throws Exception{var x=c.getDeclaredField(n);x.setAccessible(true);return x;}
 static Class<?> k(String n)throws Exception{return Class.forName("dev.finestfashion."+n);}
 static Method m(Class<?> c,String n,Class<?>... p)throws Exception{var x=c.getDeclaredMethod(n,p);x.setAccessible(true);return x;}
 static Object figure()throws Exception{return f(k("Salon"),"figure").get(null);}
 static void log(String s){System.out.println("SHOWCASE "+s);}
 static void stop(Throwable t){t.printStackTrace();log("FAIL "+t);System.out.flush();Runtime.getRuntime().halt(3);}

 @SubscribeEvent public static void tick(TickEvent.ClientTickEvent e){
  if(e.phase!=TickEvent.Phase.START)return;
  try{
   if(mc.f_91074_==null){
    if(stage==0&&mc.f_91080_ instanceof net.minecraft.client.gui.screens.TitleScreen){stage=1;script=Files.readAllLines(Path.of("script.txt"));
     org.lwjgl.glfw.GLFW.glfwHideWindow(mc.m_91268_().m_85439_());
     mc.m_231466_().m_233157_("showcase",new LevelSettings("showcase",GameType.CREATIVE,false,net.minecraft.world.Difficulty.PEACEFUL,true,new GameRules(),WorldDataConfiguration.f_244649_),new WorldOptions(1L,false,false),
      a->a.m_175515_(Registries.f_256729_).m_123013_(WorldPresets.f_226438_).m_247748_());}
    return;
   }
   if(wait>0){wait--;return;}
   if(name!=null)return;
   // Into the salon, without the stylist, and to its photography page.
   if(stage==1){stage=2;f(k("Taste"),"stylist").setBoolean(null,false);m(k("Salon"),"open",Object.class).invoke(null,(Object)null);wait=90;return;}
   if(stage==2){stage=3;m(k("Salon"),"pictures").invoke(mc.f_91080_);wait=90;return;}
   if(dressing){if(!(boolean)m(k("Figure"),"ready").invoke(figure())){if(++patience>1200)throw new Exception("The outfit never became ready: "+script.get(at-1));return;}dressing=false;patience=0;wait=REST;return;}
   while(at<script.size()&&wait==0&&name==null&&!dressing)run(script.get(at++).trim());
  }catch(Throwable t){stop(t);}
 }
 static float n(String s){return Float.parseFloat(s);}
 static void run(String l)throws Exception{
  if(l.isEmpty())return;String[] a=l.split(" +");
  switch(a[0]){
   case "pick"->{m(k("Salon"),"choose",k("Look")).invoke(mc.f_91080_,m(k("Look"),"preset",String.class).invoke(null,a[1]));wait=2;dressing=true;}
   // A whole look as it is saved, in one line.
   case "look"->{m(k("Salon"),"choose",k("Look")).invoke(mc.f_91080_,m(k("Look"),"parse",String.class,boolean.class).invoke(null,String.join(" ",java.util.Arrays.copyOfRange(a,1,a.length)),false));wait=2;dressing=true;}
   case "view"->{var v=f(k("Salon"),"now").get(null);v=f(v.getClass(),"view").get(v);String[] q={"yaw","pitch","far","high","side"};for(int i=0;i<q.length;i++){f(v.getClass(),q[i]).setFloat(v,n(a[i+1]));f(v.getClass(),"a"+q[i]).setFloat(v,n(a[i+1]));}}
   // A page of the salon with its writing: number of the page, piece, tab. Only to look at the pages, showcase.py does not use it.
   case "page"->{var sa=mc.f_91080_;if(f(k("Salon"),"photo").getBoolean(sa))m(k("Salon"),"develop").invoke(sa);var o=f(k("Salon"),"now").get(null);f(o.getClass(),"page").setInt(o,(int)n(a[1]));f(o.getClass(),"open").set(o,a.length>2?a[2]:"");f(o.getClass(),"part").set(o,a.length>3?a[3]:"Style");wait=70;}
   case "act"->{int q=(int)n(a[1]);var av=f(k("Figure"),"avatar").get(figure());var ac=f(av.getClass(),"actor").get(av);String[] w={"riding","mounted","swimming","gliding"};for(int i=0;i<4;i++)f(ac.getClass(),w[i]).setBoolean(ac,q==11&&i<2||q==10&&i==0||q==12&&i==2||q==13&&i==3);
    m(k("Salon"),"act",int.class).invoke(mc.f_91080_,q>9?0:q);wait=60;}
   // Where the head looks: degrees to the side, degrees down. Below zero she looks up.
   case "gaze"->{var fi=figure();f(fi.getClass(),"look").setFloat(fi,n(a[1]));f(fi.getClass(),"nod").setFloat(fi,n(a[2]));wait=40;}
   case "size"->{var w=mc.m_91268_();f(w.getClass(),"f_85361_").setInt(w,(int)n(a[1]));f(w.getClass(),"f_85362_").setInt(w,(int)n(a[2]));mc.m_5741_();}
   case "set"->{var x=f(k(a[1]),a[2]);if(x.getType()==boolean.class)x.setBoolean(null,a[3].equals("true"));else x.setInt(null,(int)n(a[3]));}
   case "photo"->{age(BLINK+10);wait=6;name=a[1];all=0;}
   // The film begins shortly before a blink, so that she blinks once while she still looks at the camera.
   case "film"->{age(BLINK-14);turn=(int)n(a[2]);all=(int)n(a[3]);made=0;name=a[1];}
   case "exit"->{log("DONE");mc.m_91395_();}
   default->throw new Exception("Unknown line: "+l);
  }
 }
 /** Sets the clock of her eyes, and keeps gestures away for the next ten seconds. */
 static void age(int t)throws Exception{var av=f(k("Figure"),"avatar").get(figure());var ac=f(av.getClass(),"actor").get(av);f(ac.getClass(),"age").setInt(ac,t);
  var g=f(av.getClass(),"gait").get(av);f(g.getClass(),"salt").setInt(g,3200-(int)f(g.getClass(),"time").getFloat(g)%3100);}

 static String name;static int turn,all,made;static Process lab;static Object clock;
 /** Every drawn frame is a sixtieth of a second for the game, however long it takes. */
 static final class Clock extends net.minecraft.client.Timer{Clock(){super(20f,0L);}double sum;@Override public int m_92525_(long t){double n=sum+1/3d;int k=(int)Math.floor(n+1e-9);sum=n-k;this.f_92519_=1/3f;this.f_92518_=(float)Math.max(0,sum);return k;}}
 /** She is turned only while she is drawn, so her steps and her gown believe that she stands still. The camera does not move, because mirror and mannequins would pass before it. */
 static void turned(float y)throws Exception{var fi=figure();f(fi.getClass(),"yaw").setFloat(fi,y);f(fi.getClass(),"oldYaw").setFloat(fi,y);}

 @SubscribeEvent public static void draw(TickEvent.RenderTickEvent e){
  if(name==null||mc.f_91074_==null||wait>0)return;
  try{
   boolean film=all>0;
   if(e.phase==TickEvent.Phase.START){
    if(!film)return;
    if(lab==null){RenderTarget t=mc.m_91385_();clock=f(Minecraft.class,"f_90991_").get(mc);f(Minecraft.class,"f_90991_").set(mc,new Clock());Files.createDirectories(Path.of("shots"));
     lab=new ProcessBuilder(System.getenv("SHOWCASE_FFMPEG"),"-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb0","-s",t.f_83915_/2+"x"+t.f_83916_/2,"-r","60","-i","-","-vf","vflip,format=yuv420p","-c:v","libopenh264","-rc_mode","bitrate","-b:v",turn>600?"40M":"90M","-maxrate",turn>600?"60M":"120M","-g","30","shots/"+name+".mp4")
      .redirectError(new java.io.File("film.log")).redirectOutput(ProcessBuilder.Redirect.DISCARD).start();}
    turned(-360f*made/turn);return;
   }
   if(film&&lab==null)return;
   byte[] b=half();
   if(!film){Files.createDirectories(Path.of("shots"));Files.write(Path.of("shots/"+name+".rgba"),b);log("PHOTO "+name);name=null;return;}
   lab.getOutputStream().write(b);turned(0);
   if(++made>=all){lab.getOutputStream().close();int c=lab.waitFor();lab=null;f(Minecraft.class,"f_90991_").set(mc,clock);log("FILM "+name);name=null;if(c!=0)throw new Exception("ffmpeg stopped with "+c+", see film.log");}
  }catch(Throwable t){stop(t);}
 }
 static int small,texture,wide,high;static java.nio.ByteBuffer raw;static byte[] flat;
 static byte[] half(){
  RenderTarget t=mc.m_91385_();int w=t.f_83915_/2,h=t.f_83916_/2;
  if(w!=wide||h!=high){wide=w;high=h;flat=new byte[w*h*4];if(raw!=null)org.lwjgl.system.MemoryUtil.memFree(raw);raw=org.lwjgl.system.MemoryUtil.memAlloc(w*h*4);
   int was=GL11.glGetInteger(GL11.GL_TEXTURE_BINDING_2D);if(texture==0){texture=GL11.glGenTextures();small=GL30.glGenFramebuffers();}
   GL11.glBindTexture(GL11.GL_TEXTURE_2D,texture);GL11.glTexImage2D(GL11.GL_TEXTURE_2D,0,GL11.GL_RGBA8,w,h,0,GL11.GL_RGBA,GL11.GL_UNSIGNED_BYTE,(java.nio.ByteBuffer)null);GL11.glTexParameteri(GL11.GL_TEXTURE_2D,GL11.GL_TEXTURE_MIN_FILTER,GL11.GL_LINEAR);GL11.glBindTexture(GL11.GL_TEXTURE_2D,was);
   GL30.glBindFramebuffer(GL30.GL_FRAMEBUFFER,small);GL30.glFramebufferTexture2D(GL30.GL_FRAMEBUFFER,GL30.GL_COLOR_ATTACHMENT0,GL11.GL_TEXTURE_2D,texture,0);}
  GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,t.f_83920_);GL30.glBindFramebuffer(GL30.GL_DRAW_FRAMEBUFFER,small);GL30.glBlitFramebuffer(0,0,w*2,h*2,0,0,w,h,GL11.GL_COLOR_BUFFER_BIT,GL11.GL_LINEAR);
  GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,small);GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER,0);GL11.glPixelStorei(GL11.GL_PACK_ALIGNMENT,4);GL11.glPixelStorei(GL11.GL_PACK_ROW_LENGTH,0);raw.clear();
  GL11.glReadPixels(0,0,w,h,GL11.GL_RGBA,GL11.GL_UNSIGNED_BYTE,raw);raw.get(0,flat);GL30.glBindFramebuffer(GL30.GL_FRAMEBUFFER,0);return flat;
 }
}
