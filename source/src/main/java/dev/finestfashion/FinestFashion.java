package dev.finestfashion;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.client.event.*;
import net.minecraftforge.event.TickEvent;
import net.minecraft.client.*;
import net.minecraft.client.model.*;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.*;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.resources.ResourceLocation;
import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.vertex.*;
import org.joml.Vector3f;import org.joml.Matrix3f;import org.joml.Matrix4f;
import java.io.*;
import java.util.BitSet;
import java.util.IdentityHashMap;
import static java.lang.Math.*;

@Mod("finest_fashion")
public final class FinestFashion {
 /** The version of the installed mod. Empty where no game runs, as in the tests. */
 static String VERSION="";
 public FinestFashion(){
  Mail.open();Mannequin.register();
  // The server list warns players without the mod, because a server with mannequins turns them away. With the mod every server is fine.
  String version=VERSION=net.minecraftforge.fml.ModLoadingContext.get().getActiveContainer().getModInfo().getVersion().toString();
  net.minecraftforge.fml.ModLoadingContext.get().registerExtensionPoint(net.minecraftforge.fml.IExtensionPoint.DisplayTest.class,()->new net.minecraftforge.fml.IExtensionPoint.DisplayTest(()->version,(remote,server)->true));
 }
 @Mod.EventBusSubscriber(modid="finest_fashion",value=Dist.CLIENT,bus=Mod.EventBusSubscriber.Bus.MOD)
 public static final class Setup {
  @SubscribeEvent public static void keys(RegisterKeyMappingsEvent e){e.register(Events.open);e.register(Events.before);e.register(Events.next);}
  @SubscribeEvent public static void shaders(RegisterShadersEvent e){Weave.register(e);}
  @SubscribeEvent public static void layers(EntityRenderersEvent.AddLayers e){
   Events.active.clear();
   for(String name:e.getSkins()){
    if(e.getSkin(name) instanceof PlayerRenderer renderer && !Events.active.containsKey(renderer)){
     Dress layer=new Dress(renderer);
     if(renderer.m_115326_(layer))Events.active.put(renderer,layer);
     Plain.guard(renderer);
    }
   }
  }
 }
 @Mod.EventBusSubscriber(modid="finest_fashion",value=Dist.CLIENT)
 public static final class Events {
  static final KeyMapping open=new KeyMapping("key.finest_fashion.menu",InputConstants.f_166377_,"key.categories.finest_fashion"),before=new KeyMapping("key.finest_fashion.previous",InputConstants.f_166373_,"key.categories.finest_fashion"),next=new KeyMapping("key.finest_fashion.next",InputConstants.f_166372_,"key.categories.finest_fashion");
  static final Press toggle=new Press();
  /** The single switches of earlier versions. The salon has taken their place, and the checks still press them. */
  static final class Press{int clicks;boolean consumeClick(){if(clicks==0)return false;clicks--;return true;}}
  static final IdentityHashMap<Object,Dress> active=new IdentityHashMap<>();
  static final Press fanKey=new Press();
  static final Press poseKey=new Press();
  static final Press stoleKey=new Press();
  static final Press styleKey=new Press();
  static final Press outfitKey=new Press();
  static final Press hairKey=new Press();
  static final Press gloveKey=new Press();
  static final Press menuKey=new Press();
  static boolean gloves=true,crimsonGrand,firstCurls,crimsonCurls=true;
  /** The long waves of the crimson look. Looks with a style of their own have only these as the other choice. */
  static boolean wearingCurls(){return crimson?crimsonCurls||Wardrobe.current!=null&&Wardrobe.current.styled:firstCurls;}
  static boolean worn,fan,stole,grand,crimson;
  static boolean wearingGrand(){return grand&&!crimson;}
  static boolean wearingFan(){return crimson?crimsonFan:fan;}
  /** The chosen fan stays remembered while the rope keeps it out of the hands. */
  static boolean wearingFanNow(){return wearingFan()&&!Wardrobe.bound();}
  static boolean wearingStole(){return crimson?crimsonStole:stole;}
  static int pose,crimsonPose;
  static boolean crimsonFan,crimsonStole;
  static int wearingPose(){return crimson?crimsonPose:pose;}
  static AbstractClientPlayer last;
  /** Movement of the avatar at the table. */
  static Motion motion=new Motion();
  @SubscribeEvent public static void tick(TickEvent.ClientTickEvent e){
   if(e.phase!=TickEvent.Phase.END)return;
   Minecraft client=Minecraft.m_91087_();
   AbstractClientPlayer p=client.f_91074_;
   if(p!=null)Rehearsal.end();else if(client.f_91080_ instanceof net.minecraft.client.gui.screens.TitleScreen)Rehearsal.begin();
   if(p!=last){
    if(p==null||last==null){Wardrobe.clear();worn=false;crimson=false;grand=false;fan=false;stole=crimsonFan=crimsonStole=false;pose=crimsonPose=0;firstCurls=crimsonGrand=false;crimsonCurls=gloves=true;Closet.rejoin();}
    last=p; motion.reset(p);
   }
   while(toggle.consumeClick())if(p!=null){worn=!worn;grand=false;motion.reset(p);}
   while(outfitKey.consumeClick())if(worn){Wardrobe.next();motion.reset(p);}
   while(styleKey.consumeClick())if(worn)Wardrobe.flip(Wardrobe.GRAND);
   while(hairKey.consumeClick())if(worn)Wardrobe.flip(Wardrobe.HAIR);
   while(gloveKey.consumeClick())if(worn)Wardrobe.flip(Wardrobe.GLOVES);
   while(fanKey.consumeClick())if(worn)Wardrobe.flip(Wardrobe.FAN);
   while(stoleKey.consumeClick())if(worn)Wardrobe.flip(Wardrobe.OUTER);
   Wardrobe.keys();
   while(poseKey.consumeClick())if(worn)Wardrobe.nextPose();
   while(open.m_90859_())if(p!=null&&client.f_91080_==null)Salon.open(null);
   while(before.m_90859_())if(p!=null)Closet.cycle(-1);
   while(next.m_90859_())if(p!=null)Closet.cycle(1);
   Closet.tick();Herald.tick();if(!(client.f_91080_ instanceof Salon)&&Minstrel.fading())Minstrel.tick(false);
   if(p!=null&&worn){motion.tick(p);Avatar.self.actor.of(p);Avatar.self.gait.tick(Avatar.self);}
  }
  @SubscribeEvent public static void leave(net.minecraftforge.client.event.ClientPlayerNetworkEvent.LoggingOut e){Closet.flush();}
  @SubscribeEvent public static void clicked(ScreenEvent.MouseButtonPressed.Pre e){if(Herald.click(e.getScreen(),e.getMouseX(),e.getMouseY(),e.getButton()))e.setCanceled(true);}
  @SubscribeEvent public static void commands(net.minecraftforge.client.event.RegisterClientCommandsEvent e){Herald.commands(e);}
  @SubscribeEvent(priority=net.minecraftforge.eventbus.api.EventPriority.LOWEST)
  public static void before(RenderLivingEvent.Pre<?,?> e){
   Dress d=active.get(e.getRenderer());
   if(d==null)return;
   d.restore();Rehearsal.end();
   if(!(e.getEntity() instanceof AbstractClientPlayer p))return;
   Avatar a=Avatar.of(p);
   if(a!=null)a.refresh(p);
   if(a!=null && a.dressed() && !e.getEntity().m_20145_() && !e.getEntity().m_5833_())d.hide();
  }
  /** The outfit's own arm replaces the skin arm in first person, map holding included. */
  /** The world behind the salon is not drawn, see Salon.curtain. And with a player in the world the rehearsal is over before anything is drawn: the hand of the first person comes before any figure, and would take the clothes that lie on the table. */
  @SubscribeEvent(priority=net.minecraftforge.eventbus.api.EventPriority.LOWEST) public static void curtain(TickEvent.RenderTickEvent e){if(e.phase==TickEvent.Phase.START){if(Minecraft.m_91087_().f_91074_!=null)Rehearsal.end();Salon.curtain();}else Salon.uncurtain();}
  @SubscribeEvent(priority=net.minecraftforge.eventbus.api.EventPriority.HIGHEST) public static void uncurtain(ScreenEvent.Render.Pre e){Salon.uncurtain();}
  @SubscribeEvent public static void arm(RenderArmEvent e){
   if(!worn||active.isEmpty()||e.getPlayer()!=Minecraft.m_91087_().f_91074_)return;
   Avatar.self.refresh((AbstractClientPlayer)e.getPlayer());
   active.values().iterator().next().firstPerson(e.getPoseStack(),e.getMultiBufferSource(),e.getPackedLight(),Avatar.self.actor.of(e.getPlayer()),
     e.getArm()==net.minecraft.world.entity.HumanoidArm.LEFT?3:4);
   e.setCanceled(true);
  }
  @SubscribeEvent public static void after(RenderLivingEvent.Post<?,?> e){
   Dress d=active.get(e.getRenderer());
   if(d!=null)d.restore();
  }
 }
 static boolean busy(AbstractClientPlayer p){return Actor.busy(p);}
 static float clamp(float x,float lo,float hi){return min(hi,max(lo,x));}
 static float mix(float a,float b,float f){return a+(b-a)*f;}
 static float ease(float a){a=clamp(a,0,1);return a*a*(3-2*a);}
 static final class Spring{
  float older,prev,value,rate;
  /** Belongs to a turning body, which itself moves evenly from tick to tick. */
  boolean tied;
  void reset(){older=prev=value=rate=0;}
  void advance(float target,float k,float drag){
   older=prev;prev=value;rate=drag*rate+k*(target-value);value+=rate;
  }
  float at(float a){
   if(!Atelier.on||tied)return mix(prev,value,a);
   // A rounded path through the last ticks. Its speed never jumps, so cloth does not twitch twenty times a second.
   float b=1-a;
   return .5f*b*b*older+(.5f+a*b)*prev+.5f*a*a*value;
  }
 }
 static final class Motion{
  final Spring back=new Spring(),side=new Spring(),spin=new Spring(),lift=new Spring(),silk=new Spring(),turn=new Spring();
  final Spring train=new Spring(),sweep=new Spring(),sway=new Spring();
  // Track angular displacement missed by each hem, even on a stationary turn.
  final Spring skirtTurn=new Spring(),drapeTurn=new Spring(),trainTurn=new Spring();
  void follow(Spring a,float change,float stiffness,float drag,float limit){
   float old=a.value;a.tied=true;
   a.value=clamp(old+change,-limit,limit);
   a.advance(0,stiffness,drag);
   a.prev=old;
  }
  double x,y,z;float yaw;
  final Couture flow=new Couture();
  float carry,oldCarry,open,oldOpen,veil,oldVeil,wave,oldWave;
  int hand,delay;
  float run,oldRun;
  float tie,oldTie;int airborne;
  final float[] grip=new float[2],was=new float[2];
  // Each side has a quicker upper response and a trailing lower response.
  final Spring[] fur=new Spring[12];
  {for(int i=0;i<fur.length;i++)fur[i]=new Spring();}
  boolean furActive;
  void resetFur(){for(Spring s:fur)s.reset();furActive=false;}
  void tickFur(float trail,float lateral,float spin,float jump){
   if(!Events.crimson||!Events.crimsonStole){if(furActive)resetFur();return;}
   furActive=true;
   for(int i=0;i<2;i++){
    int j=i*6;
    float side=i==0?1:-1;
    float unheld=hand==side?carry:0;
    float drag=.54f+.022f*unheld+.012f*side;
    float forward=clamp(trail*.054f,-.125f,.305f)+.025f*jump;
    float roll=lateral*.084f+side*(.018f*max(0,trail)+.051f*run+.024f*unheld);
    fur[j].advance(forward,.194f,drag);
    fur[j+1].advance(fur[j].value,.135f,.634f+.022f*unheld);
    fur[j+2].advance(roll,.216f,drag);
    fur[j+3].advance(fur[j+2].value,.14f,.617f+.026f*unheld);
    follow(fur[j+4],spin*.6f,.245f,.43f,.294f);
    follow(fur[j+5],spin*.84f,.151f,.554f+.022f*unheld,.465f);
   }
  }
  private final Actor body=new Actor();
  void reset(AbstractClientPlayer p){reset(p==null?null:body.of(p));}
  void tick(AbstractClientPlayer p){tick(body.of(p));}
  void reset(Actor p){
   if(Wardrobe.current!=null)for(var part:Wardrobe.current.parts)part.reset();
   resetFur();flow.reset();
   tie=oldTie=airborne=0;
   run=oldRun=grip[0]=grip[1]=was[0]=was[1]=0;
   back.reset();side.reset();spin.reset();lift.reset();silk.reset();turn.reset();
   skirtTurn.reset();drapeTurn.reset();trainTurn.reset();train.reset();sweep.reset();sway.reset();
   hand=delay=0;carry=oldCarry=open=oldOpen=veil=oldVeil=wave=oldWave=0;
   if(p!=null){x=p.x;y=p.y;z=p.z;yaw=p.yaw;}
  }
  /** Whether the sprint is the runway run, which carries the skirt in its own way. */
  boolean runway;
  /** Counts ticks, so a frame can tell whether anything moved. */
  int beat;
  void tick(Actor p){
   beat++;
   double dx=p.x-x,dy=p.y-y,dz=p.z-z;
   x=p.x;y=p.y;z=p.z;
   float delta=(p.yaw-yaw)%360;if(delta>180)delta-=360;if(delta<-180)delta+=360;
   yaw=p.yaw;
   if(dx*dx+dz*dz>2.25||abs(dy)>2.6){resetFur();dx=dy=dz=0;delta=0;}
   double a=toRadians(yaw);
   float forward=(float)(dz*cos(a)-dx*sin(a));
   float across=(float)(dx*cos(a)+dz*sin(a));
   float trail=clamp(forward*(p.sprinting?19:16),-2.65f,5.65f);
   float lateral=clamp(-across*11,-2.85f,2.85f);
   float twist=clamp(delta*.013f,-.37f,.37f);
   if(p.riding){trail=lateral=twist=0;}
   back.advance(trail,.165f,.565f);
   silk.advance(trail*1.14f,.116f,.62f);
   side.advance(lateral,.19f,.54f);
   float spinStep=p.riding?0:clamp(delta*.017453293f,-.49f,.49f);
   follow(skirtTurn,spinStep,.265f,.38f,.36f);
   follow(drapeTurn,spinStep,.182f,.47f,.48f);
   follow(trainTurn,spinStep,.116f,.566f,.59f);
   spin.advance(twist,.16f,.53f);
   turn.advance(twist*1.25f,.105f,.59f);
   lift.advance(clamp((float)(max(0,dy)*3.9+max(0,-dy)*1.45),0,1.85f),.23f,.46f);
   train.advance(trail,.078f,.662f);
   sweep.advance(twist,.083f,.607f);
   sway.advance(lateral,.092f,.61f);
   int h=p.hand();
   if(p.busy||h==0||(h!=hand&&hand!=0))delay=4;
   if(delay>0){delay--;carry=oldCarry=0;hand=h;}
   if(h!=0)hand=h;
   boolean sprint=p.sprinting&&dx*dx+dz*dz>.0036&&!p.riding&&!p.crouching&&!p.swimming&&!p.gliding,gather=sprint&&!runway;
   oldRun=run;
   run=clamp(run+(sprint?.118f:-.094f),0,1);
   boolean block=p.busy;
   for(int i=0;i<2;i++){
    boolean free=p.free[i];
    int sign=i==0?1:-1;
    was[i]=grip[i];
    boolean can=free&&!block&&!(Events.wearingFanNow()&&sign==hand)&&!(Wardrobe.muff()&&tie>0);
    grip[i]=clamp(grip[i]+(can&&gather?.119f:-.105f),0,1);
    if(!free||block)grip[i]=was[i]=0;
   }
   tickFur(trail,lateral,spinStep,lift.value);
   if(Wardrobe.current!=null)for(var part:Wardrobe.current.parts)part.move(this);
   oldCarry=carry;oldOpen=open;oldVeil=veil;oldWave=wave;
   // Rope and fan take turns: one leaves the hands before the other arrives.
   airborne=p.ground?0:min(airborne+1,9);
   boolean empty=p.empty();
   boolean still=(Wardrobe.muff()||!sprint&&airborne<3&&!p.crouching)&&!p.riding&&!p.swimming&&!p.gliding;
   oldTie=tie;
   if(Wardrobe.bound()&&empty&&!block&&still){if(carry==0)tie=min(1,tie+.125f);}
   else tie=max(0,tie-(empty&&!block?.2f:.34f));
   carry=clamp(carry+(Events.wearingFanNow()&&tie==0&&oldTie==0&&delay==0&&h!=0?.14f:-.19f),0,1);
   open=clamp(open+(Events.wearingFanNow()&&Events.wearingPose()!=0?.16f:-.16f),0,1);
   veil=clamp(veil+(Events.wearingPose()==2?.14f:-.14f),0,1);
   wave=clamp(wave+(Events.wearingPose()==3?.12f:-.12f),0,1);
   if(Couture.active())flow.tick(this,p,forward,across,spinStep,sprint,block);
  }
 }
 static final class Mesh {
  final float[] v;
  final int[] index;
  final float[] weight,flow,edge,gather;
  /** Prepared by the loom on first use. */
  Loom.Cut cut;
  /** Color it is multiplied with, and whether the enchantment glint runs over it. Only armor uses these. */
  int tint=-1;boolean glint;
  private volatile BitSet inner;float[] face;
  /** The points of large sheets whose faces all look inwards: the linings. Beads and petals have an inside as well, but they are small. */
  BitSet lining(){
   BitSet b=inner;if(b!=null)return b;
   int n=weight.length;int[] up=new int[n];for(int i=0;i<n;i++)up[i]=i;
   for(int f=0;f<index.length;f+=4)for(int k=1;k<4;k++){int a=index[f],c=index[f+k];while(up[a]!=a)a=up[a]=up[up[a]];while(up[c]!=c)c=up[c]=up[up[c]];if(a!=c)up[c]=a;}
   int[] all=new int[n],in=new int[n];float[] top=new float[n],low=new float[n];int[] arc=new int[n];java.util.Arrays.fill(top,99);java.util.Arrays.fill(low,-99);
   for(int i=0;i<n;i++){int r=i;while(up[r]!=r)r=up[r]=up[up[r]];up[i]=r;all[r]++;float yy=v[i*8+1]*16;top[r]=min(top[r],yy);low[r]=max(low[r],yy);arc[r]|=1<<(int)((atan2(v[i*8],v[i*8+2])/PI+1)*7.99);if(v[i*8]*v[i*8+5]+v[i*8+2]*v[i*8+7]<0)in[r]++;}
   b=new BitSet(n);for(int i=0;i<n;i++)if(all[up[i]]>=160&&in[up[i]]>all[up[i]]*.7f&&low[up[i]]-top[up[i]]>5&&Integer.bitCount(arc[up[i]])>=4)b.set(i);
   // Which way the cloth faces as a whole, without its folds.
   float[] s=new float[n*3];for(int i=0;i<n;i++)if(b.get(i))for(int k=0;k<3;k++)s[i*3+k]=v[i*8+5+k];
   for(int t=0;t<10;t++){float[] q=s.clone();for(int f=0;f<index.length;f+=4)if(b.get(index[f]))for(int k=0;k<4;k++){int a=index[f+k]*3,c=index[f+(k+1&3)]*3;for(int m=0;m<3;m++){q[a+m]+=s[c+m];q[c+m]+=s[a+m];}}
    for(int i=0;i<n;i++)if(b.get(i)){int j=i*3;float l=1/(float)sqrt(q[j]*q[j]+q[j+1]*q[j+1]+q[j+2]*q[j+2]+1e-9f);q[j]*=l;q[j+1]*=l;q[j+2]*=l;}s=q;}
   // Of cloth that lies double, like a ruffle, nearly half is the inside. Both sides end together there. A real lining has far fewer points than the cloth.
   single=!b.isEmpty()&&b.cardinality()*4<n;
   face=s;return inner=b;
  }
  /** Whether the cloth has a lining of its own, with a hem of its own. */
  boolean single(){return lining()!=null&&single;}
  private volatile boolean single;
  private volatile float[] places;
  /** Where each point hangs in the net of the skirt. */
  float[] places(){float[] b=places;return b!=null?b:(places=Sway.places(v));}
  private volatile BitSet sewn;
  /** Bows, ribbon ends and flowers: separate pieces that do not run round the skirt. Bent over a lap or a saddle they need more room than cloth on cloth. */
  BitSet sewn(boolean skirt){
   BitSet b=sewn;if(b!=null)return b;b=new BitSet(weight.length);
   for(Mesh m:Dress.meshes)if(m==this)return sewn=b;for(Mesh m:Dress.crimsonMeshes)if(m==this)return sewn=b;
   int n=weight.length;int[] up=new int[n],arc=new int[n];for(int i=0;i<n;i++)up[i]=i;
   hung(up);arcs(up,arc);float[] lo=new float[n],hi=new float[n];java.util.Arrays.fill(lo,99);java.util.Arrays.fill(hi,-99);
   for(int i=0;i<n;i++){int r=up[i];lo[r]=min(lo[r],v[i*8+1]*16);hi[r]=max(hi[r],v[i*8+1]*16);}
   // A skirt may be sewn from narrow panels. Taken for trims, one of them rose above everything that lies on it. Long pieces that go all round her together are one cloth.
   int round=0;if(skirt)for(int i=0;i<n;i++)if(up[i]==i&&hi[i]-lo[i]>=PANEL&&Integer.bitCount(arc[i])<=4)round|=arc[i];
   for(int i=0;i<n;i++)if(Integer.bitCount(arc[up[i]])<=4&&(!skirt||hi[up[i]]-lo[up[i]]<PANEL||Integer.bitCount(round)<14))b.set(i);
   return sewn=b;
  }
  private volatile float[] cord;private static final float[] PLAIN={};private static final float THIN=.34f;
  /**
   * Half the thickness of thin cords, embroidered stems and strings of beads, in pixels, and 0 for all other points. null: there are none.
   * Cloth on a seat keeps its two sides apart. Done to a cord, it drew a stem out into a broad bar. So a cord goes round its own middle line.
   * It shows by its round section: two neighbors on one ring know their radius from their distance and from how far their normals part.
   */
  float[] cord(){
   float[] b=cord;if(b!=null)return b==PLAIN?null:b;
   for(Mesh m:Dress.meshes)if(m==this){cord=PLAIN;return null;}for(Mesh m:Dress.crimsonMeshes)if(m==this){cord=PLAIN;return null;}
   int n=weight.length;b=new float[n];java.util.Arrays.fill(b,99);
   for(int f=0;f<index.length;f+=4)for(int k=0;k<4;k++)for(int m=1;m<4;m++){
    int i=index[f+k]*8,j=index[f+(k+m&3)]*8;float dot=v[i+5]*v[j+5]+v[i+6]*v[j+6]+v[i+7]*v[j+7];if(dot>.93f||dot<-.8f)continue;
    float x=(v[i]-v[j])*16,y=(v[i+1]-v[j+1])*16,z=(v[i+2]-v[j+2])*16,t=x*(v[i+5]-v[j+5])+y*(v[i+6]-v[j+6])+z*(v[i+7]-v[j+7]);if(t>1e-7f)b[i/8]=min(b[i/8],(x*x+y*y+z*z)/t);
   }
   int[] up=new int[n],all=new int[n],thin=new int[n];for(int i=0;i<n;i++)up[i]=i;hung(up);boolean any=false;
   for(int i=0;i<n;i++){int r=i;while(up[r]!=r)r=up[r]=up[up[r]];up[i]=r;all[r]++;if(b[i]<=THIN)thin[r]++;}
   for(int i=0;i<n;i++){int r=up[i];if(all[r]<12||thin[r]<.85f*all[r]||b[i]>THIN)b[i]=0;else any=true;}
   cord=any?b:PLAIN;return any?b:null;
  }
  /** Joins what hangs together. Lace is cut where its picture repeats, and a skirt from its panels. The cuts lie on the same spot, and there it is still one length. */
  private void joined(int[] up){
   int n=up.length;hung(up);
   var same=new java.util.HashMap<Long,Integer>(n*2);
   for(int i=0;i<n;i++){long at=0;for(int k=0;k<3;k++)at=at<<21|(round(v[i*8+k]*1600)&0x1fffff);Integer o=same.putIfAbsent(at,i);if(o!=null){int a=o,c=i;while(up[a]!=a)a=up[a]=up[up[a]];while(up[c]!=c)c=up[c]=up[up[c]];if(a!=c)up[c]=a;}}
  }
  private void hung(int[] up){
   for(int f=0;f<index.length;f+=4)for(int k=1;k<4;k++){int a=index[f],c=index[f+k];while(up[a]!=a)a=up[a]=up[up[a]];while(up[c]!=c)c=up[c]=up[up[c]];if(a!=c)up[c]=a;}
  }
  /** For every piece the sixteenths of the way round the body in which it lies. up is led to the first point of each piece. */
  private void arcs(int[] up,int[] arc){for(int i=0;i<up.length;i++){int r=i;while(up[r]!=r)r=up[r]=up[up[r]];up[i]=r;arc[r]|=1<<(int)((atan2(v[i*8],v[i*8+2])/PI+1)*7.99);}}
  private static final float PANEL=5;
  private volatile int[] pieces;
  /** The middle of every small piece in pieces(), three values each. */
  float[] hearts;
  /** Small sewn pieces, each with a number. A bow or a flower does not bend, it goes as a whole where the cloth under it goes. -1: cloth that bends, -2: a piece that sits above the bend. */
  int[] pieces(float top,float small){
   int[] b=pieces;if(b!=null)return b;int n=weight.length;b=new int[n];java.util.Arrays.fill(b,-1);BitSet s=sewn(false);
   int[] up=new int[n],all=new int[n];float[] lo=new float[n*3],hi=new float[n*3],mid=new float[n*3];for(int i=0;i<n;i++)up[i]=i;java.util.Arrays.fill(lo,99);java.util.Arrays.fill(hi,-99);
   joined(up);
   for(int i=0;i<n;i++){int r=i;while(up[r]!=r)r=up[r]=up[up[r]];up[i]=r;all[r]++;for(int k=0;k<3;k++){float q=v[i*8+k]*16;lo[r*3+k]=min(lo[r*3+k],q);hi[r*3+k]=max(hi[r*3+k],q);mid[r*3+k]+=q;}}
   int[] name=new int[n];int count=0;float[] h=new float[n*3];
   // How a piece spreads: loops are broad, while cords and the edging of ribbon ends are narrow and have to follow the cloth.
   float[] w=new float[n*6],way=new float[n*3];for(int i=0;i<n;i++){int r=up[i];for(int k=0;k<3;k++)way[r*3+k]+=v[i*8+5+k];float X=v[i*8]*16-mid[r*3]/all[r],Y=v[i*8+1]*16-mid[r*3+1]/all[r],Z=v[i*8+2]*16-mid[r*3+2]/all[r];w[r*6]+=X*X;w[r*6+1]+=Y*Y;w[r*6+2]+=Z*Z;w[r*6+3]+=X*Y;w[r*6+4]+=X*Z;w[r*6+5]+=Y*Z;}
   for(int r=0;r<n;r++){
    if(all[r]==0)continue;double d=0;for(int k=0;k<3;k++)d+=(hi[r*3+k]-lo[r*3+k])*(hi[r*3+k]-lo[r*3+k]);
    int j=r*6;float sum=w[j]+w[j+1]+w[j+2],wide=w[j]*w[j+1]+w[j]*w[j+2]+w[j+1]*w[j+2]-w[j+3]*w[j+3]-w[j+4]*w[j+4]-w[j+5]*w[j+5];
    // A loop faces every way. A piece that faces one way is a sheet, like a set of pleats, and lies on the cloth.
    float one=(float)sqrt(way[r*3]*way[r*3]+way[r*3+1]*way[r*3+1]+way[r*3+2]*way[r*3+2])/all[r];
    if(!s.get(r)||d>LOOSE*LOOSE||d>SMALL*SMALL&&one>(d>42?.6f:.85f)||d>2&&wide<(d>SMALL*SMALL?.15f:.03f)*sum*sum)name[r]=-1;else if(d>small*small)name[r]=-1;else if(mid[r*3+1]/all[r]<=top)name[r]=-2;else{for(int k=0;k<3;k++)h[count*3+k]=mid[r*3+k]/all[r];name[r]=count++;}
   }
   for(int i=0;i<n;i++)b[i]=name[up[i]];hearts=java.util.Arrays.copyOf(h,count*3);return pieces=b;
  }
  private static final float SMALL=3.5f,LOOSE=9.5f;
  private volatile BitSet below;
  /** The brown swag of the oldest gown runs on under the violet cloth, a tenth of a pixel below it. In the saddle its wide meshes need more room. The white sheet under the jade skirt of `emerald` is the same case. */
  BitSet below(int which){
   BitSet b=below;if(b!=null)return b;b=new BitSet(weight.length);
   for(int f=0;f<index.length;f+=4){boolean in=true;for(int k=0;k<4;k++){float u=v[index[f+k]*8+3],w=v[index[f+k]*8+4];in&=which==5?u<.25f&&w>.5f&&w<.75f:which==4?u>.5f&&u<.75f&&w<.125f:which==3?u>.75f&&w>.25f&&w<.5f:which==2?u>.5f&&w>.5f:u>.25f&&u<.5f&&w>.25f&&w<.5f;}if(in)for(int k=0;k<4;k++)b.set(index[f+k]);}
   return below=b;
  }
  /** The same points when the hand has closed round something, or null. */
  float[] hold;
  /** A mesh made while the game runs. Its motion values are filled in by the maker. */
  static Mesh made(float[] v,int[] index,int slot){
   int n=v.length/8;boolean skirt=slot==5||slot==8;Mesh m=new Mesh(v,index,new float[n],new float[n],new float[n],skirt?new float[n*6]:null);
   if(slot==3||slot==4)for(int i=0;i<n;i++)m.weight[i]=FinestFashion.ease((v[i*8+1]*16-4.83f)/1.92f);
   return m;
  }
  Mesh(DataInputStream f,int slot)throws IOException{this(f,slot,false);}
  /** Numbers as the packager stores them: each channel by itself, as steps from one entry to the next, high bytes first. */
  static int[] unpack(DataInputStream f,int count,int channels,int bytes)throws IOException{
   int[] out=new int[count*channels];byte[] b=f.readNBytes(count*channels*bytes);
   if(b.length!=count*channels*bytes)throw new IOException("Short mesh");
   for(int c=0;c<channels;c++)for(int i=0,last=0;i<count;i++){
    int step=0;for(int k=0;k<bytes;k++)step=step<<8|b[(c*bytes+k)*count+i]&255;
    last+=step;out[i*channels+c]=bytes==2?last&65535:last;
   }
   return out;
  }
  /** A quad is drawn as two triangles along the diagonal of its first corner. The build has put the corners in the right order (assetlib.bent), so that a lining is bent like its cloth. */
  Mesh(DataInputStream f,int slot,boolean packed)throws IOException{
   int n=f.readInt(),faces=f.readInt();
   gather=(slot==5||slot==8||slot>=13)?new float[n*6]:null;
   v=new float[n*8];index=new int[faces*4];weight=new float[n];flow=new float[n];edge=new float[n];
   if(packed){
    int[] bits=unpack(f,n,8,4);for(int i=0;i<v.length;i++)v[i]=Float.intBitsToFloat(bits[i]);
    System.arraycopy(unpack(f,faces,4,2),0,index,0,index.length);
   }else{
    for(int i=0;i<v.length;i++)v[i]=f.readFloat();
    for(int i=0;i<index.length;i++)index[i]=f.readUnsignedShort();
   }
   for(int i=0;i<n;i++){
    float y=v[i*8+1]*16;
    if(slot==5||slot==8||slot>=13){
     float x=v[i*8],z=v[i*8+2];
     float rip=(float)cos(7*atan2(x,-z));
     edge[i]=rip;flow[i]=.89f+.59f*z+.067f*rip;
    }
    if(slot==5||slot==8||slot>=13){
     float x=v[i*8]*16,z=v[i*8+2]*16;
     float a=(float)atan2(abs(x)*.78f,-z+.09f*(y-9));
     float dist=a-1.072f;
     float central=(float)exp(-dist*dist*6.1);
     float ridge=(float)cos(dist*18+.14f*(y-13));
     float front=ease((1.84f-a)/1.56f);
     float bottom=ease((y-12.4f)/9.5f);
     float pinch=(float)exp(-.098f*(y-13)*(y-13))*ease((y-10.1f)/2.36f);
     float fold=.72f+.28f*ridge;
     float pull=central*pinch;
     int j=6*i;
     gather[j]=pull*(.21f+.25f*ridge)+central*bottom*(.45f*ridge-.37f);
     gather[j+1]=central*ease((y-10.18f)/3.75f)*(2.36f+.48f*ridge)+bottom*front*(1.27f+.31f*ridge);
     gather[j+2]=pull*(1.08f+.37f*ridge)+bottom*front*(.4f+.48f*ridge);
     gather[j+3]=ease(.5f+x*.145f);
     gather[j+4]=central*(bottom+.47f*pinch);
     gather[j+5]=central*fold*ease((y-10.3f)/2.3f);
    }
    if(slot==11){
     weight[i]=f.readFloat();edge[i]=f.readFloat();flow[i]=f.readFloat();
     continue;
    }
    float u=switch(slot){
     case 3,4 -> (y-4.83f)/1.92f;
     case 5,8,13,14,15 -> (y-9.6f)/13.8f;
     case 6 -> (y+2.3f)/6.6f;
     case 7 -> (y+3.1f)/9.4f;
     default -> 0;
    };
    u=max(0,min(1,u)); weight[i]=u*u*(3-2*u);
   }
  }
  /** Copy that shares the shape. Texture places scale from one tile of a sheet to a whole image. */
  Mesh retile(float scale){
   float[] a=v.clone();
   for(int j=3;j<a.length;j+=8){a[j]*=scale;a[j+1]*=scale;}
   Mesh m=new Mesh(a,index,weight,flow,edge,gather);m.hold=hold;return m;
  }
  /** The same cloth with its points somewhere else. */
  /** The same shape with another measure of how it follows the body. */
  Mesh hung(float[] weight){Mesh m=new Mesh(v,index,weight,flow,edge,gather);m.hold=hold;m.tint=tint;m.glint=glint;return m;}
  Mesh shaped(float[] points){Mesh m=new Mesh(points,index,weight,flow,edge,gather);m.hold=hold;m.tint=tint;m.glint=glint;return m;}
  /** A mesh whose points and motion can be changed freely. */
  Mesh copy(){return new Mesh(v.clone(),index,weight.clone(),flow.clone(),edge.clone(),gather==null?null:gather.clone());}
  /** Some of the quads, given by the place of their first corner in the index, with only the points they use. */
  Mesh only(java.util.List<Integer> quads){
   int[] place=new int[weight.length],q=new int[quads.size()*4];java.util.Arrays.fill(place,-1);int n=0,l=0;
   int[] back=new int[weight.length];
   for(int f:quads)for(int k=0;k<4;k++){int i=index[f+k];if(place[i]<0){place[i]=n;back[n++]=i;}q[l++]=place[i];}
   float[] a=new float[n*8],w=new float[n],fl=new float[n],e=new float[n],g=gather==null?null:new float[n*6];
   for(int i=0;i<n;i++){int o=back[i];System.arraycopy(v,o*8,a,i*8,8);w[i]=weight[o];fl[i]=flow[o];e[i]=edge[o];if(g!=null)System.arraycopy(gather,o*6,g,i*6,6);}
   return new Mesh(a,q,w,fl,e,g);
  }
  Mesh with(Mesh b){
   int n=weight.length;float[] a=java.util.Arrays.copyOf(v,v.length+b.v.length),w=java.util.Arrays.copyOf(weight,n+b.weight.length),fl=java.util.Arrays.copyOf(flow,w.length),e=java.util.Arrays.copyOf(edge,w.length);
   System.arraycopy(b.v,0,a,v.length,b.v.length);System.arraycopy(b.weight,0,w,n,b.weight.length);System.arraycopy(b.flow,0,fl,n,b.flow.length);System.arraycopy(b.edge,0,e,n,b.edge.length);
   float[] g=null;if(gather!=null&&b.gather!=null){g=java.util.Arrays.copyOf(gather,w.length*6);System.arraycopy(b.gather,0,g,n*6,b.gather.length);}
   int[] q=java.util.Arrays.copyOf(index,index.length+b.index.length);for(int i=0;i<b.index.length;i++)q[index.length+i]=b.index[i]+n;
   return new Mesh(a,q,w,fl,e,g);
  }
  private Mesh(float[] v,int[] index,float[] weight,float[] flow,float[] edge,float[] gather){
   this.v=v;this.index=index;this.weight=weight;this.flow=flow;this.edge=edge;this.gather=gather;
  }
  static Mesh[] wardrobe(){
   try(var f=new DataInputStream(new BufferedInputStream(FinestFashion.class.getResourceAsStream("/assets/finest_fashion/crimson.bin")))){
    Mesh[] list=new Mesh[23];
    for(int part:new int[]{2,3,4,5,8,12,1,6,7,9,10,13,14,15,16,17,18,19,20,21,22}){
     int bone=switch(part){case 9,10 -> part-6;case 13 -> 5;case 14 -> 8;case 15,19,22 -> 1;case 16,17 -> 0;case 18 -> 11;case 20 -> 6;case 21 -> 7;default -> part;};
     Mesh panel=list[part]=new Mesh(f,bone);
     if(panel.gather!=null){
      // Let each layer follow a common gradual lift so folds do not invert at the wrist.
      for(int i=0;i<panel.weight.length;i++){
       float x=panel.v[8*i]*16,y=panel.v[8*i+1]*16,z=panel.v[8*i+2]*16;
       float a=(float)atan2(abs(x)*.78f,-z+.09f*(y-9));
       float dist=a-1.072f;
       float center=(float)exp(-dist*dist*5.0);
       float ridge=(float)cos(dist*13+.09f*(y-13));
       float front=ease((1.84f-a)/1.56f);
       float hem=ease((y-12.4f)/9.5f);
       float pinch=(float)exp(-.062f*(y-13)*(y-13))*ease((y-9.95f)/3.4f);
       int j=i*6;
       panel.gather[j]=center*(pinch*(.14f+.11f*ridge)+hem*(.23f*ridge-.20f));
       panel.gather[j+1]=center*ease((y-9.65f)/5.38f)*(2.54f+.18f*ridge)+hem*front*(1.28f+.22f*ridge);
       panel.gather[j+2]=center*pinch*(.83f+.13f*ridge)+hem*front*(.40f+.19f*ridge);
       panel.gather[j+4]=center*(hem+.31f*pinch);
      }
     }
    }
    if(f.read()!=-1)throw new IOException("Trailing outfit data");
    return list;
   }catch(IOException ex){throw new UncheckedIOException(ex);}
  }
  static Mesh[] load(){
   try(var f=new DataInputStream(new BufferedInputStream(FinestFashion.class.getResourceAsStream("/assets/finest_fashion/vespers.bin")))){
    Mesh[] list=new Mesh[16];for(int i=0;i<list.length;i++)list[i]=new Mesh(f,i);
    return list;
   }catch(IOException ex){throw new UncheckedIOException(ex);}
  }
 }
 static final class Dress extends RenderLayer<AbstractClientPlayer,PlayerModel<AbstractClientPlayer>> implements Cloneable {
  static final Mesh[] meshes=Mesh.load();
  static final Mesh[] crimsonMeshes=Mesh.wardrobe();
  static Mesh outfitMesh(int slot){
   if(slot==1||slot==6||slot==7)return Events.wearingCurls()?crimsonMeshes[Events.crimson?slot:slot==1?19:slot==6?20:21]:meshes[slot];
   if(!Events.crimson)return meshes[slot];
   if((slot==3||slot==4)&&!Events.gloves)return crimsonMeshes[slot+6];
   if(Events.crimsonGrand&&(slot==5||slot==8))return crimsonMeshes[slot==5?13:14];
   return crimsonMeshes[slot]!=null?crimsonMeshes[slot]:meshes[slot];
  }
  static final RenderType silk=Atelier.sheet("textures/vespers.png","fkhhttttmpgvvttf").solid;
  static final RenderType veilLayer=Atelier.veil("textures/aubergine.png");
  static final RenderType satin=Atelier.sheet("textures/grand.png","s").solid;
  /** The crimson stole again in black: the same mesh and motion with its own fur tile. */
  static final RenderType noirFur=Atelier.sheet("textures/noir_fur.png","u").solid;
  static final Mesh noirStole=crimsonMeshes[18].retile(4);
  static final RenderType crimsonFabric=Atelier.sheet("textures/crimson.png","ukssvvttmpgsssts").solid;
  final ModelPart[] parts;
  final boolean[] saved=new boolean[12];
  boolean masked;
  Vector3f p=new Vector3f(),n=new Vector3f(),other=new Vector3f();
  float[] temp=new float[6*max(java.util.Arrays.stream(meshes).mapToInt(m->m.weight.length).max().orElseThrow(),java.util.Arrays.stream(crimsonMeshes).filter(java.util.Objects::nonNull).mapToInt(m->m.weight.length).max().orElseThrow())];
  Dress(PlayerRenderer renderer){
   super(renderer);
   PlayerModel<?> m=m_117386_();
   parts=new ModelPart[]{m.f_102808_,m.f_102809_,m.f_102810_,m.f_102812_,m.f_102811_,m.f_102813_,m.f_102814_,m.f_103374_,m.f_103375_,m.f_103376_,m.f_103377_,m.f_103378_};
  }
  void hide(){
   for(int i=0;i<parts.length;i++){saved[i]=parts[i].f_233556_;parts[i].f_233556_=true;}
   masked=true;
  }
  void restore(){
   if(!masked)return;
   for(int i=0;i<parts.length;i++)parts[i].f_233556_=saved[i];
   masked=false;
  }
  /** 0 an open visor, 1 a closed one. */
  float visor;
  final boolean[] relax=new boolean[2];
  float trail,lateral,twist,swish,overturn,air;
  float carry,open,veil,wave,fanTime,soft,tie;
  int arm;
  float[] upper=new float[12],lower=new float[12];
  Vector3f armPoint=new Vector3f(),armNormal=new Vector3f();
  /** A copy with the current pose and its own scratch space, for a panel that is worked on elsewhere. */
  private boolean woven;
  Dress hand(float[] out,boolean arm){
   try{
    Dress d=(Dress)clone();
    d.p=new Vector3f();d.n=new Vector3f();d.other=new Vector3f();d.armPoint=new Vector3f();d.armNormal=new Vector3f();
    if(arm){d.upper=upper.clone();d.lower=lower.clone();}
    d.temp=out;d.woven=true;
    d.joint=new Vector3f();d.flow=new float[3];d.heart=new float[3];d.turn=new float[9];d.spot=new float[3];d.stone=new float[8];d.stead=new float[16];d.bent=new float[6];d.limbs=new float[][]{limbs[0].clone(),limbs[1].clone()};d.hips=new Matrix4f(hips);
    if(strides){d.lanes=new float[2][2][];d.lanesX=new float[][]{lanesX[0].clone(),lanesX[1].clone()};for(int i=0;i<4;i++)d.lanes[i/2][i%2]=lanes[i/2][i%2].clone();}
    return d;
   }catch(CloneNotSupportedException e){throw new AssertionError(e);}
  }
  float hx,hy,hz;
  /** The figure that is drawn. */
  Stature build=Stature.CLASSIC;
  void animate(Actor player,float f,float time,float speed){
   var m=Events.motion;
   f=clamp(f,0,1);
   trail=clamp(m.back.at(f),-3,6)/16;
   swish=clamp(m.silk.at(f),-3,6.7f)/16;
   lateral=m.side.at(f)/16;twist=m.spin.at(f);overturn=m.turn.at(f);air=m.lift.at(f)/16;
   open=ease(mix(m.oldOpen,m.open,f));veil=ease(mix(m.oldVeil,m.veil,f));wave=ease(mix(m.oldWave,m.wave,f));
   arm=m.hand;fanTime=time;
   boolean action=player.busy;
   tie=ease(mix(m.oldTie,m.tie,f));
   carry=(arm==0||action||arm!=player.hand())?0:ease(mix(m.oldCarry,m.carry,f));
   soft=(action||player.riding||player.crouching||player.swimming||player.gliding)?0:1;
   if(player.swimming||player.gliding)carry=0;
   gather=!m.runway;
   run=ease(mix(m.oldRun,m.run,f))*soft;
   open*=1-run;veil*=1-run;wave*=1-run;
   for(int i=0;i<2;i++){
    float available=relax[i]?soft:0;
    grips[i]=ease(mix(m.was[i],m.grip[i],f))*available*(1-Avatar.at.holds(i));
    if((i==0?1:-1)==arm)grips[i]=min(grips[i],1-carry);
   }
  }
  // Rotation taking the downward sleeve axis onto a unit bone.
  void bone(float[] a,float x,float y,float z,float dx,float dy,float dz,float baseY){
   float length=(float)sqrt(dx*dx+dy*dy+dz*dz);
   dx/=length;dy/=length;dz/=length;
   float q=1/(1+dy);
   a[0]=1-dx*dx*q;a[1]=dx;a[2]=-dx*dz*q;
   a[3]=-dx;a[4]=dy;a[5]=-dz;
   a[6]=a[2];a[7]=dz;a[8]=1-dz*dz*q;
   a[9]=x-dx*baseY;a[10]=y-dy*baseY;a[11]=z-dz*baseY;
  }
  final org.joml.Quaternionf incline=new org.joml.Quaternionf();
  final float[] grips=new float[2];

  float run,amount,shoulderDrop;
  /** How she carries herself in this frame. gather: she runs with the skirt lifted at the hips. */
  Gait gait;boolean gather=true;
  // Project the body pivot displacement onto model-down, independent of camera and scale.
  float crouchDrop(PoseStack.Pose root, PoseStack.Pose body){
   root.m_252922_().transformPosition(0,0,0,p);
   root.m_252922_().transformPosition(0,1,0,other);
   body.m_252922_().transformPosition(0,0,0,armPoint);
   float x=other.x-p.x,y=other.y-p.y,z=other.z-p.z;
   float down=16*((armPoint.x-p.x)*x+(armPoint.y-p.y)*y+(armPoint.z-p.z)*z)/max(.000001f,x*x+y*y+z*z);
   return down>1.5f&&down<5.5f?down:0;
  }
  /** How far each hand is closed round what it holds. */
  final float[] clench=new float[2];
  /** The handbag that long hair falls round. */
  Purse.Fence fence;
  final float[] furGrip=new float[2], palmX=new float[2], palmY=new float[2], palmZ=new float[2];
  boolean furOn(){return Events.crimson&&Events.crimsonStole&&!Wardrobe.lace();}
  void prepareArm(int i){
   if(Couture.active()){Events.motion.flow.arm(this,i);return;}
   float side=i==0?1:-1;
   float fan=side==arm?carry:0;
   float take=furOn()?0:grips[i];
   boolean wrap=furOn();
   float support=wrap&&relax[i]&&!who.busy?
      max(0,1-take-fan):0;
   furGrip[i]=support;
   take*=1-tie;
   float held=clamp(take+fan+support+tie,0,1),ease=gait.hold[i]*(1-held);
   // The hand with the fan keeps the rhythm of the arm. In the runway run it is carried out to the side.
   amount=clamp(held+ease,0,1);
   turned=false;turning=nodding=0;
   if(amount<=0)return;
   float restX=side*(5.57f+.68f*walk*side);
   float restY=10.02f+1.3f*side*walk;
   float restZ=-2.38f;
   // Crimson's layered silk is gathered slightly higher, with the hand outside the folds.
   if(Events.crimson){restY-=.025f;restZ-=.105f;restX+=side*.135f;}
   // The narrow pleated skirt gathers closer to the body, so the hands meet its folds there.
   if(Wardrobe.current!=null&&Wardrobe.current.slim){restX-=side*1.12f;restY+=.42f;restZ+=.16f;}
   // The couture gown is gathered at the first deep fold of its side drapery.
   if(Wardrobe.current!=null&&(Wardrobe.current.paired||Wardrobe.current.gala)){restX+=side*.16f;restY+=.78f;restZ-=.42f;}
   if(build!=Stature.CLASSIC){spot[0]=restX;spot[1]=restY;spot[2]=restZ;build.cloth(spot);restX=spot[0];restY=spot[1]-.18f*build.up;restZ=spot[2];}
   float osc=wave*(float)sin(fanTime*.39f);
   float fanX=side*(3.42f-1.15f*open-.85f*veil+.16f*osc);
   float fanY=8.33f-2.52f*open-3.10f*veil+.16f*osc+.055f*(float)sin(fanTime*.13f);
   float fanZ=-4.42f-1.48f*open-.38f*veil+.26f*osc;
   // Who sits holds it above the lap.
   float sits=gait.live?min(1,gait.side+gait.ride+gait.chair):0;
   if(sits>0&&!wrap){fanY-=0.9f*gait.side+sits*(1.30f*build.up+(.8f*gait.chair+.7f*gait.side)*Gait.Shape.of(Avatar.at).crest);fanX-=sits*side*.35f*build.up;}
   // Higher hips lift a wide skirt under the hand.
   else if(fan>0&&build!=Stature.CLASSIC&&gait.live)fanY-=min(2.2f,.9f*max(0,Gait.Shape.of(Avatar.at).clear(fanX,fanY+1.2f,fanZ)-(float)sqrt(fanX*fanX+fanZ*fanZ)))*(1-run);
   if(wrap){
    fanX-=side*(.54f+.20f*run);
    fanY-=.31f+.38f*run;
    fanZ-=.42f+.32f*run;
   }
   if(gait.live&&fan>0){
    float out=gait.move*run*(gather?0:1),swing=side*gait.swing;
    fanX=mix(fanX,side*(7.4f-.5f*swing),out);fanY=mix(fanY,7.1f-.7f*swing,out);fanZ=mix(fanZ,-3.9f-1.5f*swing,out);
   }
   float f=fan/max(.0001f,held);
   hx=mix(restX,fanX,f);hy=mix(restY,fanY,f);hz=mix(restZ,fanZ,f);
   if(support>0){
    float close=grips[i];
    float balance=.078f*(float)sin(fanTime*.098f)+walk*side*1.62f;
    // The two palm targets are also the pins on the fur's inner edge.
    palmX[i]=side*(2.24f+.045f*side-.22f*close+.36f*walk);
    palmY[i]=7.52f+.18f*side+balance-.92f*close-.14f*step*16*close;
    palmZ[i]=-5.72f+.04f*side-.38f*close-.78f*walk;
    float h=support/held;
    hx+=h*(palmX[i]-restX);
    hy+=h*(palmY[i]-restY);
    hz+=h*(palmZ[i]-restZ);
   }
   if(tie>0){
    // Hands rest together below the waistcoat. Both share one sway, so they stay together.
    float t=tie/held,breath=(float)sin(fanTime*.071f);
    if(Wardrobe.current!=null&&Wardrobe.current.coat){
     // Inside the muff the fingers nearly meet. It is carried at the waist and swings little.
     // A bunch of flowers is held by its stems, one hand over the other.
     boolean stems=Wardrobe.current.bouquet;
     hx=mix(hx,side*(stems?.92f:1.22f)+.55f*walk,t);
     hy=mix(hy,7.30f+.06f*breath-1.1f*step-.30f*run+(stems?.45f+.32f*side:0),t);
     hz=mix(hz,(stems?-5.35f:-4.86f)-.05f*breath-.20f*run,t);
     if(ease>0){float k=ease/amount;hx=mix(hx,gait.hx[i],k);hy=mix(hy,gait.hy[i],k);hz=mix(hz,gait.hz[i],k);}
     solve(side,.30f*t);return;
    }
    hx=mix(hx,side*1.34f+3.1f*walk+.05f*breath,t);
    hy=mix(hy,9.12f+.07f*breath-3.4f*step,t);
    hz=mix(hz,-4.12f-.17f*side-.05f*breath,t);
   }
   float bent=mix(.047f,.28f,f)+.176f*support+.21f*tie;elbow=0;
   if(ease>0){
    // What fan, skirt and stole leave of the arm follows the way she moves.
    float k=ease/amount;hx=mix(hx,gait.hx[i],k);hy=mix(hy,gait.hy[i],k);hz=mix(hz,gait.hz[i],k);bent=mix(bent,gait.pole[i],k);elbow=gait.poleBack[i]*k;
   }
   solve(side,bent);elbow=0;
   if(fan>0&&!furOn())wield(ease(f));
  }
  /** Two-bone arm from the shoulder to the palm at hx, hy, hz. The pole moves the elbow outwards. */
  float elbow;
  void solve(float r,float pole){
   float sx=build.joint*r,sy=1.05f,A=4.67f*build.limb,B=5.38f*build.limb;
   float dx=hx-sx,dy=hy-sy,dz=hz;
   float l=(float)sqrt(dx*dx+dy*dy+dz*dz);
   dx/=l;dy/=l;dz/=l;
   float along=(l*l+A*A-B*B)/(2*l);
   float out=(float)sqrt(max(0,A*A-along*along));
   float dot=pole*r*dx+dy+elbow*dz;
   float ux=pole*r-dx*dot,uy=1-dy*dot,uz=elbow-dz*dot;
   out/=sqrt(ux*ux+uy*uy+uz*uz);
   float ex=sx+along*dx+out*ux,ey=sy+along*dy+out*uy,ez=along*dz+out*uz;
   bone(upper,sx,sy,0,ex-sx,ey-sy,ez,sy);
   bone(lower,ex,ey,ez,hx-ex,hy-ey,hz-ez,build.arm(5.72f));
  }
  // Rope ends, posed exactly like the sleeve vertices of the bound knot.
  final Vector3f[] knots={new Vector3f(),new Vector3f()};
  final Vector3f down=new Vector3f(),ahead=new Vector3f(),across=new Vector3f(),along=new Vector3f(),center=new Vector3f(),beside=new Vector3f(),raised=new Vector3f();
  static final float KNOT_X=1.44f,KNOT_Y=9.37f,KNOT_Z=-.40f;
  /** Wraps settle into the cuff while the pose fades. */
  float bind(){return mix(.70f,1,ease(tie*1.6f));}
  void knot(int i,PoseStack.Pose pose,PoseStack.Pose root){
   float s=bind();
   if(Wardrobe.current.coat)wrist(i,0,11.10f,0,pose,root);else wrist(i,KNOT_X*s,KNOT_Y,KNOT_Z*s,pose,root);
  }
  /** The frame of a hand: where it is, and what became of the three directions of the resting arm. */
  private void palm(int i,PoseStack.Pose pose,PoseStack.Pose root){
   float side=i==0?1:-1;Vector3f q=knots[i],o=new Vector3f(),x=new Vector3f(),y=new Vector3f(),z=new Vector3f();
   wrist(i,0,11.4f,0,pose,root);o.set(q);wrist(i,-side,11.4f,0,pose,root);q.sub(o,x);wrist(i,0,12.4f,0,pose,root);q.sub(o,y);wrist(i,0,11.4f,1,pose,root);q.sub(o,z);
   if(Avatar.at.palms[i]==null)Avatar.at.palms[i]=new Matrix4f();
   Avatar.at.palms[i].set(x.x*16,x.y*16,x.z*16,0,y.x*16,y.y*16,y.z*16,0,z.x*16,z.y*16,z.z*16,0,o.x,o.y,o.z,1);
  }
  /** Where a point of the sleeve ends up. in: distance from the arm's own axis towards the body. */
  private void wrist(int i,float in,float high,float deep,PoseStack.Pose pose,PoseStack.Pose root){
   float side=i==0?1:-1;
   high=build.arm(high);float x=(side*(build.axis-in))/16,y=high/16,z=deep/16;
   float inset=side*.33f/16*(1-ease((high-6.05f)/4.21f));
   Vector3f q=knots[i];
   pose.m_252922_().transformPosition(x-inset,y,z,q);
   if(soft>0&&amount<1&&relax[i]){
    float h=y-.1f;
    root.m_252922_().transformPosition(x-inset+side*h*.041f,y-h*.034f,z-h*(.13f+.015f*(float)sin(fanTime*.09f)),other);
    q.x=mix(q.x,other.x,.48f);q.y=mix(q.y,other.y,.48f);q.z=mix(q.z,other.z,.48f);
   }
   armVertex(x*16-side*build.axis,high,z*16,0,0,-1,1,root);
   q.x=mix(q.x,armPoint.x,amount);q.y=mix(q.y,armPoint.y,amount);q.z=mix(q.z,armPoint.z,amount);
  }
  static void unit(Vector3f a){float s=1/max(.000001f,(float)sqrt(a.x*a.x+a.y*a.y+a.z*a.z));a.x*=s;a.y*=s;a.z*=s;}
  /** The muff is one stiff piece round both hands. It grows out of the space between them as they meet. */
  void muff(Mesh mesh,PoseStack.Pose root,VertexConsumer out,int light){
   float grown=ease((tie-.40f)/.50f);
   if(grown<=0)return;
   var normal=root.m_252943_();Matrix4f mat=root.m_252922_();
   mat.transformPosition(0,0,0,center);mat.transformPosition(0,1f/16,0,down);
   float size=(float)sqrt((down.x-center.x)*(down.x-center.x)+(down.y-center.y)*(down.y-center.y)+(down.z-center.z)*(down.z-center.z))*16;
   normal.transform(1,0,0,across);unit(across);normal.transform(0,1,0,down);unit(down);normal.transform(0,0,1,ahead);unit(ahead);
   Vector3f a=knots[0],b=knots[1];
   center.x=(a.x+b.x)/2;center.y=(a.y+b.y)/2;center.z=(a.z+b.z)/2;
   float roll=clamp(.9f*lateral+.10f*walk,-.16f,.16f),nod=clamp(.5f*trail,-.10f,.14f);
   float s=(float)sin(roll),c=(float)cos(roll),sn=(float)sin(nod),cn=(float)cos(nod);
   float[] v=mesh.v;
   for(int j=0,t=0;j<v.length;j+=8,t+=6)for(int k=0;k<2;k++){
    int f=j+5*k;float g=k==0?size*grown:1;
    float x=v[f]*g,y0=v[f+1]*g,z0=v[f+2]*g,y1=cn*y0-sn*z0,z=sn*y0+cn*z0,x1=c*x-s*y1,y=s*x+c*y1;
    float px=across.x*x1+down.x*y+ahead.x*z,py=across.y*x1+down.y*y+ahead.y*z,pz=across.z*x1+down.z*y+ahead.z*z;
    temp[t+3*k]=k==0?center.x+px:px;temp[t+3*k+1]=k==0?center.y+py:py;temp[t+3*k+2]=k==0?center.z+pz:pz;
   }
   emit(mesh,out,light,0);
  }
  /** One slack loop from knot to knot. The fixed mesh supplies the plies and texture. */
  void rope(Mesh mesh,PoseStack.Pose root,VertexConsumer out,int light){
   float thick=ease((tie-.35f)/.55f);
   if(thick<=0)return;
   var normal=root.m_252943_();
   Matrix4f mat=root.m_252922_();
   mat.transformPosition(0,0,0,center);
   mat.transformPosition(0,1f/16,0,down);
   float size=(float)sqrt((down.x-center.x)*(down.x-center.x)+(down.y-center.y)*(down.y-center.y)+(down.z-center.z)*(down.z-center.z));
   float sway=clamp(lateral*5.2f+.22f*(float)sin(fanTime*.083f),-1.1f,1.1f);
   float swing=clamp(trail*3.4f,-.5f,.75f)-1.15f;
   normal.transform(0,1,0,down);unit(down);
   normal.transform(0,0,1,ahead);unit(ahead);
   normal.transform(1,0,0,across);unit(across);
   Vector3f a=knots[0],b=knots[1];
   float[] v=mesh.v;float last=-1;
   for(int j=0,t=0;j<v.length;j+=8,t+=6){
    float u=v[j+1]*16;
    if(u!=last){
     last=u;
     // Slightly squared parabola: ends drop from the wrists before turning.
     float c=2*u-1,c2=c*c,sag=1-.55f*c2-.45f*c2*c2,fall=-(2.2f*c+3.6f*c*c2);
     float dy=size*4.7f*sag,dx=size*sway*sag,dz=size*swing*sag;
     center.x=mix(a.x,b.x,u)+down.x*dy+across.x*dx+ahead.x*dz;
     center.y=mix(a.y,b.y,u)+down.y*dy+across.y*dx+ahead.y*dz;
     center.z=mix(a.z,b.z,u)+down.z*dy+across.z*dx+ahead.z*dz;
     float gy=size*4.7f*fall,gx=size*sway*fall,gz=size*swing*fall;
     along.x=b.x-a.x+down.x*gy+across.x*gx+ahead.x*gz;
     along.y=b.y-a.y+down.y*gy+across.y*gx+ahead.y*gz;
     along.z=b.z-a.z+down.z*gy+across.z*gx+ahead.z*gz;
     unit(along);
     float d=along.x*ahead.x+along.y*ahead.y+along.z*ahead.z;
     raised.x=ahead.x-d*along.x;raised.y=ahead.y-d*along.y;raised.z=ahead.z-d*along.z;unit(raised);
     beside.x=along.y*raised.z-along.z*raised.y;beside.y=along.z*raised.x-along.x*raised.z;beside.z=along.x*raised.y-along.y*raised.x;
    }
    float x=v[j]*16*size*thick,z=v[j+2]*16*size*thick,nx=v[j+5],ny=v[j+6],nz=v[j+7];
    temp[t]=center.x+beside.x*x+raised.x*z;temp[t+1]=center.y+beside.y*x+raised.y*z;temp[t+2]=center.z+beside.z*x+raised.z*z;
    n.x=beside.x*nx+along.x*ny+raised.x*nz;n.y=beside.y*nx+along.y*ny+raised.y*nz;n.z=beside.z*nx+along.z*ny+raised.z*nz;unit(n);
    temp[t+3]=n.x;temp[t+4]=n.y;temp[t+5]=n.z;
   }
   emit(mesh,out,light,0);
  }
  float rot(float[] a,int i,float x,float y,float z){return a[i]*x+a[i+1]*y+a[i+2]*z;}
  void armVertex(float x,float y,float z,float nx,float ny,float nz,float w,PoseStack.Pose base){armVertex(x,y,z,nx,ny,nz,w,base.m_252922_(),base.m_252943_());}
  void armVertex(float x,float y,float z,float nx,float ny,float nz,float w,Matrix4f base,Matrix3f baseNormal){
   if(turned&&y>6.3f){
    // The forearm turns along its length, and the hand bends at the wrist.
    float a=(y-cuffAt+.6f)/1.2f;
    if(a>0){float b=nodding*(a>=1?1:ease(a)),c=(float)cos(b),s=(float)sin(b),h=y-cuffAt;y=cuffAt+h*c-z*s;z=h*s+z*c;h=ny*c-nz*s;nz=ny*s+nz*c;ny=h;}
    a=(y-6.3f)/3.6f;float b=turning*(a>=1?1:ease(a)),c=(float)cos(b),s=(float)sin(b),h=x*c+z*s;z=z*c-x*s;x=h;h=nx*c+nz*s;nz=nz*c-nx*s;nx=h;
   }
   float vx=mix(rot(upper,0,x,y,z)+upper[9],rot(lower,0,x,y,z)+lower[9],w);
   float vy=mix(rot(upper,3,x,y,z)+upper[10],rot(lower,3,x,y,z)+lower[10],w);
   float vz=mix(rot(upper,6,x,y,z)+upper[11],rot(lower,6,x,y,z)+lower[11],w);
   if(base==null){spotX=vx;spotY=vy+shoulderDrop;spotZ=vz;return;}
   base.transformPosition(vx/16,(vy+shoulderDrop)/16,vz/16,armPoint);
   baseNormal.transform(mix(rot(upper,0,nx,ny,nz),rot(lower,0,nx,ny,nz),w),
     mix(rot(upper,3,nx,ny,nz),rot(lower,3,nx,ny,nz),w),mix(rot(upper,6,nx,ny,nz),rot(lower,6,nx,ny,nz),w),armNormal);
  }
  /** Turn of the forearm and bend of the wrist of the arm that is posed, and the height of its wrist. */
  boolean turned;float turning,nodding,cuffAt=10.1f,spotX,spotY,spotZ;
  /** Middle of what lies in a closed hand: away from the axis of the arm towards the body, and its height. figure.py closes the fingers round it. */
  static final float GRIP_IN=.50f,GRIP_AT=11.55f;
  private static final float LEAD=.95f;
  /** Which way the fan points: from its pivot to the middle of the leaf. */
  private float fanTilt(){return .30f-.20f*open+wave*.34f*(float)sin(fanTime*.39f)+.055f;}
  private float fanAngle(){return -arm*(.80f-.43f*open-.16f*veil);}
  /** Turns the hand so that the stick runs from the little finger to the thumb. What neither forearm nor wrist can give, the stick turns between the fingers. */
  private void wield(float k){
   float a=fanAngle(),t=fanTilt(),dx=(float)sin(a),dy=-(float)(cos(a)*cos(t)),dz=-(float)(cos(a)*sin(t));
   float x=lower[0]*dx+lower[3]*dy+lower[6]*dz,y=lower[1]*dx+lower[4]*dy+lower[7]*dz,z=lower[2]*dx+lower[5]*dy+lower[8]*dz;
   turning=k*clamp((float)atan2(-x,-z),-1.25f,1.25f);nodding=k*clamp((float)asin(clamp(y,-1,1)),-.55f,.55f);cuffAt=build.arm(10.1f);turned=abs(turning)+abs(nodding)>.001f;
  }
  // Store the affine displacement from rest pose to upper sleeve at four points.
  // The free fabric inherits only part of this transform and hangs down under gravity.
  final Vector3f[][] anchors={{new Vector3f(),new Vector3f(),new Vector3f(),new Vector3f()},
                              {new Vector3f(),new Vector3f(),new Vector3f(),new Vector3f()}};
  void anchor(int i,PoseStack.Pose pose,PoseStack.Pose root){
   float side=i==0?1:-1;
   for(int k=0;k<4;k++){
    float x=side*build.axis+(k==1?1:0),y=4.95f+(k==2?1:0),z=k==3?1:0;
    Vector3f delta=anchors[i][k];
    pose.m_252922_().transformPosition((x-side*.33f)/16,y/16,z/16,delta);
    if(soft>0&&amount<1&&relax[i]){
     float h=y/16-.1f;
     root.m_252922_().transformPosition((x-side*.33f)/16+side*h*.041f,y/16-h*.034f,z/16-h*(.13f+.015f*(float)sin(fanTime*.09f)),other);
     delta.x=mix(delta.x,other.x,.48f);delta.y=mix(delta.y,other.y,.48f);delta.z=mix(delta.z,other.z,.48f);
    }
    if(amount>0){
     armVertex(x-side*build.axis,y,z,0,0,-1,0,root);
     delta.x=mix(delta.x,armPoint.x,amount);delta.y=mix(delta.y,armPoint.y,amount);delta.z=mix(delta.z,armPoint.z,amount);
    }
    root.m_252922_().transformPosition(x/16,y/16,z/16,other);
    delta.x-=other.x;delta.y-=other.y;delta.z-=other.z;
    if(k>0){
     var center=anchors[i][0];
     delta.x-=center.x;delta.y-=center.y;delta.z-=center.z;
    }
   }
  }
  // Rounded thumb against the nap. Precompute once in palm space.
  static final float[] curl=makeCurl();
  static float[] makeCurl(){
   float[] x={.08f,.24f,.52f,.82f,1.13f,1.35f,1.46f};
   float[] z={-.38f,-.68f,-.93f,-1.02f,-.97f,-.76f,-.40f};
   float[] w={.04f,.35f,.34f,.31f,.27f,.17f,.008f};
   float[] a=new float[6*10*4*6];int n=0;
   for(int j=0;j<6;j++)for(int k=0;k<10;k++)for(int c=0;c<4;c++){
    int t=j+(c==1||c==2?1:0);
    double angle=2*PI*(k+(c>1?1:0))/10;
    int lo=max(0,t-1),hi=min(6,t+1);
    float dx=x[hi]-x[lo],dz=z[hi]-z[lo],inv=1/(float)sqrt(dx*dx+dz*dz);
    float nx=-dz*inv*(float)sin(angle),ny=(float)cos(angle),nz=dx*inv*(float)sin(angle);
    a[n++]=x[t]+w[t]*nx;a[n++]=-.13f-.036f*t+w[t]*ny;a[n++]=z[t]+w[t]*nz;
    a[n++]=nx;a[n++]=ny;a[n++]=nz;
   }
   return a;
  }
  void thumb(int ix,PoseStack.Pose root,VertexConsumer buf,int light){
   float side=ix==0?1:-1,scale=ease(furGrip[ix]);
   // The shared thumb is wine-colored. Black gloves need it darker and neutral.
   boolean black=Wardrobe.noir()&&Events.gloves;float red=black?.42f:1,cool=black?.62f:1;
   for(int i=0;i<curl.length;i+=6){
    int j=side<0?i:(i/24)*24+18-i%24;
    float x=hx+scale*side*curl[j],y=hy+scale*curl[j+1]+shoulderDrop,z=hz+scale*curl[j+2];
    root.m_252922_().transformPosition(x/16,y/16,z/16,p);
    root.m_252943_().transform(side*curl[j+3],curl[j+4],curl[j+5],n).normalize();
    buf.m_5954_(p.x,p.y,p.z,red,cool,cool,1,.32f+.10f*curl[j],(Events.gloves?.37f:.12f)+.08f*curl[j+1],655360,light,n.x,n.y,n.z);
   }
  }
  // Fixed buffers. Support planes cover the front and flanks of the animated skirt.
  static final float[] ax={0,.38268343f,.70710678f,.9238795f,1};
  final float[] outline=new float[2*32*5];
  final float[] furPose=new float[2*6];
  void skirtPoint(float x,float y,float z){
   if(z>.15f||y<.54f||y>1.43f)return;
   int h=(int)clamp(32*y-16,0,29),a=(x<0?160:0)+h*5;
   x=abs(x);
   for(int k=0;k<5;k++,a++){
    float d=ax[k]*x-ax[4-k]*z;
    outline[a]=max(outline[a],d);
    outline[a+5]=max(outline[a+5],d);
    outline[a+10]=max(outline[a+10],d);
   }
  }
  void prepareFur(float f){
   java.util.Arrays.fill(outline,0);
   for(int i=0;i<12;i++)furPose[i]=Events.motion.fur[i].at(f);
  }
  void crimsonWrap(Mesh m,PoseStack.Pose root,VertexConsumer out,int light){
   piece(out,11);
   var mat=root.m_252922_();var normal=root.m_252943_();
   float breath=(float)sin(fanTime*.097f);
   float drop=shoulderDrop/16, rearSwing=.25f*lateral+.055f*twist;
   for(int i=0,j=0,t=0;i<m.weight.length;i++,j+=8,t+=6){
    float x=m.v[j],y=m.v[j+1],z=m.v[j+2],elbow=m.weight[i],fall=m.edge[i],back=m.flow[i];
    int side=x>0?1:-1,ix=x>0?0:1;
    float fan=side==arm?carry:0;
    float drape=ease((y*16-8.25f)/5.95f);
    float front=ease((-z*16-.15f)/3.5f);
    float grip=furGrip[ix]*grips[ix];
    float dx=back*rearSwing*.18f+side*(.035f*fan*front);
    float dy=fall*(-.39f*air-raise*.30f-.015f*run)
             +drop*(1-elbow)*(.80f-.49f*fall-.31f*back)-.044f*grip*front*ease((y-.43f)/.23f);
    float dz=back*(.052f*trail+.049f*drift+.18f*lean);
    dx+=side*drape*(drop*.32f+.018f*run);
    dz-=front*(.41f*drop)*drape;
    dy-=.031f*elbow*fan*open;
    float contact=ease((z*16+4.35f)/2.15f);
    dx+=side*elbow*(.011f+.034f*contact);
    dx+=side*fan*front*elbow*(.099f-.039f*veil);
    dz+=.018f*drape*fall-.031f*front*fan*elbow;
    float nx=m.v[j+5],ny=m.v[j+6],nz=m.v[j+7];
    // Swing about the inside fold. Delay the tip and keep the palm fixed.
    if(fall>.05f&&y>.48f){
     int k=ix*6;
     float low=ease((y-.66f)/.49f),flex=ease((y-.48f)/.32f);
     float pitch=flex*clamp(mix(furPose[k],furPose[k+1],low)+side*.54f*walk+.008f*breath,-.18f,.405f);
     float roll=flex*clamp(mix(furPose[k+2],furPose[k+3],low)+.88f*walk+.021f*breath,-.335f,.335f);
     float turn=flex*clamp(mix(furPose[k+4],furPose[k+5],low),-.43f,.43f);
     float sr=roll*(1-roll*roll/6),cr=1-roll*roll*(.5f-roll*roll/24);
     float sp=pitch*(1-pitch*pitch/6),cp=1-pitch*pitch*(.5f-pitch*pitch/24);
     float st=turn*(1-turn*turn/6),ct=1-turn*turn*(.5f-turn*turn/24);
     float px=x-side*.28125f,py=y-.51f,pz=z+.34f;
     float rx=cr*px+sr*py,ry=cr*py-sr*px;
     float rz=cp*pz+sp*ry;
     ry=cp*ry-sp*pz;
     float xx=rx+side*.28125f,zz=rz-.34f;
     dx+=ct*xx-st*zz-x;
     dy+=ry-py;
     dz+=ct*zz+st*xx-z;
     rx=cr*nx+sr*ny;ry=cr*ny-sr*nx;rz=cp*nz+sp*ry;
     ny=cp*ry-sp*nz;nx=ct*rx-st*rz;nz=ct*rz+st*rx;
     // Follow the moving gown along the local radial direction. The inner fur compresses first.
     float sx=abs(x+dx),sy=y+dy,sz=z+dz;
     if(sy>.60f&&sz<.085f){
      float band=clamp(sy*32-15.5f,0,30.99f);
      int h=(int)band,base=ix*160+h*5;
      float push=1;
      for(int j2=0;j2<5;j2++){
       float d=mix(outline[base+j2],outline[base+j2+5],band-h)+.012f;
       float dot=sx*ax[j2]-sz*ax[4-j2];
       if(dot>=d){push=0;break;}
       if(dot>.01f)push=min(push,(d-dot)/dot);
      }
      float pad=clamp(push,0,.5f)*ease((sy-.60f)/.128f);
      dx+=side*sx*pad;dz+=sz*pad;
     }
    }
    mat.transformPosition(x+dx,y+dy,z+dz,p);
    var a=anchors[ix];
    float r=elbow*(1-.67f*front);
    p.x+=r*a[0].x;
    p.y+=elbow*a[0].y;
    p.z+=r*a[0].z;
    if(furGrip[ix]>0&&front>0){
     float u=abs(x)*16-3.20f,v=16*y-7.94f,h=16*z+5.96f;
     float pin=furGrip[ix]*front*ease(1.42f-(u*u*.116f+v*v*.078f+h*h*.155f));
     if(pin>0){
      float squeeze=.72f-.14f*grips[ix];
      float px=palmX[ix]+side*(.86f+u*.88f);
      float py=palmY[ix]+shoulderDrop+.10f+v*.94f;
      float pz=palmZ[ix]-.12f+h*squeeze;
      mat.transformPosition(px/16,py/16,pz/16,other);
      p.x+=pin*(other.x-p.x);p.y+=pin*(other.y-p.y);p.z+=pin*(other.z-p.z);
     }
    }
    normal.transform(nx,ny,nz,n).normalize();
    temp[t]=p.x;temp[t+1]=p.y;temp[t+2]=p.z;temp[t+3]=n.x;temp[t+4]=n.y;temp[t+5]=n.z;
   }
   emit(m,out,light,0);
  }
  void stole(PoseStack.Pose root,VertexConsumer out,int light){
   if(!Wardrobe.lace()){crimsonWrap(Wardrobe.current!=null&&Wardrobe.current.stoleMesh!=null?Wardrobe.current.stoleMesh:Wardrobe.noir()?noirStole:crimsonMeshes[18],root,out,light);return;}
   Mesh m=Wardrobe.current!=null&&Wardrobe.current.stoleMesh!=null?Wardrobe.current.stoleMesh:meshes[11];piece(out,11);
   var mat=root.m_252922_();var normal=root.m_252943_();
   float flutter=.012f*(float)sin(fanTime*.115f);
   for(int i=0,j=0,t=0;i<m.weight.length;i++,j+=8,t+=6){
    float x=m.v[j],y=m.v[j+1],z=m.v[j+2],follow=m.weight[i],fall=m.edge[i],back=m.flow[i];
    float s=x>0?1:-1;
    if(follow==1 && s==arm && carry>0 && z<0){
     float ux=s*x*16-build.axis;
     float phi=(float)atan2(-16*z,ux);
     if(phi>1.03f){
      float r=(float)sqrt(ux*ux+256*z*z);
      phi-=(phi-1.03f)*carry*(.34f+.33f*open+.11f*veil);
      x=s*(build.axis+r*(float)cos(phi))/16;z=-r*(float)sin(phi)/16;
     }
    }
    float dx=fall*(wind*.38f+walk*.29f+lateral*.57f)+twist*z*fall;
    float dy=fall*(-.42f*air-.14f*abs(trail)-raise*.5f+s*walk*.27f)+back*flutter;
    float dz=fall*(.4f*swish+.25f*trail+.05f*s*wind+lean*.38f)+back*(.79f*drift+.12f*trail+flutter);
    // Feed the hanging ends around the fuller hips, leaving both elbow loops fixed.
    if(Events.wearingGrand()){
     float hip=ease((y*16-8.3f)/6.05f)*ease((abs(x)*16-4.4f)/2.4f);
     dx+=s*hip*(.216f+.03f*run);
     dz+=hip*(.038f+.026f*run);
    }
    mat.transformPosition(x+dx,y+dy,z+dz,p);
    var a=anchors[x>0?0:1];
    float u=clamp(x*16-s*build.axis,-2.1f,2.1f),v=clamp(y*16-4.95f,-1.2f,1.2f),q=clamp(z*16,-2,1.75f);
    float rotate=follow*follow;
    p.x+=follow*a[0].x+rotate*(a[1].x*u+a[2].x*v+a[3].x*q);
    p.y+=follow*a[0].y+rotate*(a[1].y*u+a[2].y*v+a[3].y*q);
    p.z+=follow*a[0].z+rotate*(a[1].z*u+a[2].z*v+a[3].z*q);
    normal.transform(m.v[j+5],m.v[j+6],m.v[j+7],n).normalize();
    temp[t]=p.x;temp[t+1]=p.y;temp[t+2]=p.z;temp[t+3]=n.x;temp[t+4]=n.y;temp[t+5]=n.z;
   }
   emit(m,out,light,0);
  }
  void legs(PoseStack.Pose root,VertexConsumer out,int light,float stride,float speed,Actor who){
   legs(root,out,light,stride,speed,who,Wardrobe.current!=null?Wardrobe.current.single(12,outfitMesh(12)):outfitMesh(12));
  }
  /** From the space of the hips to that of the ground. */
  Matrix4f hips=new Matrix4f();
  /** Two legs: rotation and place of thigh, shin and foot, nine and three numbers each. Worked out once a frame. */
  float[][] limbs=new float[2][36];
  private Vector3f joint=new Vector3f();
  /** Where both legs stand in this frame. */
  void stance(PoseStack.Pose root,float stride,float speed,Actor who){
   boolean swim=who.swimming||who.gliding;
   // She sits down and gets up with her skirt. The cloth is a little ahead, so it is there before a knee rises.
   float seated=swim?0:gait!=null&&gait.live?min(1,gait.side+gait.ride+gait.chair):who.riding?1:0;seated*=seated;boolean astride=gait!=null&&gait.live?gait.side+gait.ride>0:who.mounted;
   float strength=(1-seated)*(swim?0:1)*clamp(speed*1.6f,0,1),phase=stride*.6662f;
   float sweep=(float)cos(phase)*strength,rise=(float)sin(phase)*strength;
   // On the runway each step lands nearer the centre line. The feet still pass at full width.
   float cross=Couture.active()?Events.motion.flow.walk*.52f*abs(sweep):gait.line*abs(sweep);
   for(int i=0;i<2;i++){
    int s=i==0?1:-1;float[] a=limbs[i];
    hips.transformPosition(s*build.out/16,build.hip/16,.05f/16,joint);float jx=joint.x*16,jy=joint.y*16,jz=joint.z*16;
    float heelLift=max(0,-s*rise),strideZ=-s*sweep;
    float dz=strideZ*(strideZ>0?1.76f+.72f*run:1.23f+.31f*run),lift=heelLift*heelLift*(1.06f+.94f*run);
    if(gait.steps){dz=strideZ*(strideZ>0?gait.reachBack:gait.reach);lift=heelLift*heelLift*gait.heel;}
    if(gait.sink>0&&s<0)dz+=3.2f*gait.sink;
    if(gait.stairs>0)lift+=2.3f*gait.stairs*heelLift;
    // The foot rolls: it lands on the heel, stands flat and leaves the ground over the toes.
    float x=s*(build.foot+.20f*strength-cross),y=build.ankle-lift,z=.04f+dz,pitch=strideZ*(strideZ>0?.42f:.30f)*min(1,.45f+.2f*abs(dz))+heelLift*(.30f+.30f*min(1,lift));
    float outX=s*.10f,outY=0,outZ=-1,yaw=-s*.10f;
    // In a curtsy the right foot goes behind the left one, on its toes.
    if(gait.sink>0&&s<0){x+=1.5f*gait.sink;pitch+=.45f*gait.sink;}
    if(who.crouching){z+=2.35f;pitch+=.10f;}
    if(swim){float kick=(float)sin(fanTime*.3f);z=.6f+s*.9f*kick;y=build.ankle-.15f;pitch=1.12f+.10f*s*kick;outZ=-1;}
    else if(seated<1&&gait.live&&gait.hang>0){
     // In the air the legs trail a little, one knee before the other.
     float h=gait.hang,j=gait.split,lead=gait.lead;y-=h*(s>0?1.5f:.5f)*(1-j)+j*(s==lead?1.0f:2.6f);z+=h*(s>0?-.9f:1.6f)*(1-j)+j*(s==lead?-3.4f:5.0f);pitch+=h*(s>0?.55f:.85f);
    }
    // The ball of the foot stays above the ground, so a turned foot lifts the ankle.
    if(!swim&&seated<1&&pitch>0)y-=(1-seated)*1.9f*(float)sin(min(1.2f,pitch))*(1-min(1,lift));
    y-=gait.heels*(1-seated);
    if(seated>0){float[] q=gait.seat(s,astride);if(build.up!=0)q=reseat(q,jx,jy,jz);x=mix(x,q[0],seated);y=mix(y,q[1],seated);z=mix(z,q[2],seated);pitch=mix(pitch,q[3],seated);yaw=mix(yaw,q[4],seated);outX=mix(outX,q[5],seated);outY=mix(outY,q[6],seated);outZ=mix(outZ,q[7],seated);}
    bend(a,jx,jy,jz,x,y,z,outX,outY,outZ,pitch,yaw,s);
   }
  }
  private final float[] sat=new float[8];
  /** A seat was made for the legs of the first figure. Longer ones keep the direction of thigh and shin, so a lap stays as level as it was. */
  private float[] reseat(float[] q,float jx,float jy,float jz){
   final float A=Stature.CLASSIC.knee-Stature.CLASSIC.hip,B=Stature.CLASSIC.ankle-Stature.CLASSIC.knee,a=(build.knee-build.hip)/A,b=(build.ankle-build.knee)/B;
   float dx=q[0]-jx,dy=q[1]-jy,dz=q[2]-jz,l=(float)sqrt(dx*dx+dy*dy+dz*dz)+1e-5f;dx/=l;dy/=l;dz/=l;l=min(l,A+B);
   float along=clamp((l*l+A*A-B*B)/(2*l),-A,A),far=(float)sqrt(max(0,A*A-along*along)),dot=q[5]*dx+q[6]*dy+q[7]*dz,ux=q[5]-dot*dx,uy=q[6]-dot*dy,uz=q[7]-dot*dz,u=far/(float)sqrt(ux*ux+uy*uy+uz*uz+1e-9f);
   float kx=along*dx+ux*u,ky=along*dy+uy*u,kz=along*dz+uz*u;System.arraycopy(q,3,sat,3,5);
   sat[0]=jx+a*kx+b*(l*dx-kx);sat[1]=jy+a*ky+b*(l*dy-ky);sat[2]=jz+a*kz+b*(l*dz-kz);return sat;
  }
  /** A leg of two bones from hip to ankle. The knee points where asked. */
  private void bend(float[] a,float jx,float jy,float jz,float x,float y,float z,float ox,float oy,float oz,float pitch,float yaw,int s){
   final float A=build.knee-build.hip,B=build.ankle-build.knee;
   float dx=x-jx,dy=y-jy,dz=z-jz,l=(float)sqrt(dx*dx+dy*dy+dz*dz)+1e-5f,most=(A+B)*.9995f;
   if(l>most){
    // Too far for the leg: the foot comes up rather than the leg growing long. Only far apart it is pulled along.
    float flat=dx*dx+dz*dz;if(flat<most*most*.8f){dy=(float)sqrt(most*most-flat)*signum(dy==0?1:dy);y=jy+dy;}else{float k=most/l;dx*=k;dy*=k;dz*=k;x=jx+dx;y=jy+dy;z=jz+dz;}
    l=(float)sqrt(dx*dx+dy*dy+dz*dz);
   }
   if(l<2.2f){float k=2.2f/l;dx*=k;dy*=k;dz*=k;l=2.2f;}
   dx/=l;dy/=l;dz/=l;
   float along=clamp((l*l+A*A-B*B)/(2*l),-A,A),far=(float)sqrt(max(0,A*A-along*along)),dot=ox*dx+oy*dy+oz*dz,ux=ox-dot*dx,uy=oy-dot*dy,uz=oz-dot*dz,u=1/(float)sqrt(ux*ux+uy*uy+uz*uz+1e-9f);ux*=u;uy*=u;uz*=u;
   float kx=jx+along*dx+far*ux,ky=jy+along*dy+far*uy,kz=jz+along*dz+far*uz;
   frame(a,0,kx-jx,ky-jy,kz-jz,ux,uy,uz);frame(a,12,x-kx,y-ky,z-kz,ux,uy,uz);
   a[9]=jx;a[10]=jy;a[11]=jz;a[21]=kx;a[22]=ky;a[23]=kz;
   float c=(float)cos(pitch),n=(float)sin(pitch),cy=(float)cos(yaw),sy=(float)sin(yaw);
   // Toes down for a positive pitch, and outwards or inwards by the yaw.
   a[24]=cy;a[25]=n*sy;a[26]=c*sy;a[27]=0;a[28]=c;a[29]=-n;a[30]=-sy;a[31]=n*cy;a[32]=c*cy;a[33]=x;a[34]=y;a[35]=z;
  }
  /** A bone: its own down along (x, y, z) and its front towards the knee. Columns are across, down and back. */
  private static void frame(float[] a,int o,float x,float y,float z,float fx,float fy,float fz){
   float l=1/(float)sqrt(x*x+y*y+z*z+1e-9f);x*=l;y*=l;z*=l;float d=fx*x+fy*y+fz*z;fx-=d*x;fy-=d*y;fz-=d*z;l=-1/(float)sqrt(fx*fx+fy*fy+fz*fz+1e-9f);fx*=l;fy*=l;fz*=l;
   a[o]=y*fz-z*fy;a[o+1]=x;a[o+2]=fx;a[o+3]=z*fx-x*fz;a[o+4]=y;a[o+5]=fy;a[o+6]=x*fy-y*fx;a[o+7]=z;a[o+8]=fz;
  }
  void legs(PoseStack.Pose root,VertexConsumer out,int light,float stride,float speed,Actor who,Mesh m){
   piece(out,12);
   var mat=root.m_252922_();var nm=root.m_252943_();
   // In the saddle a long skirt lies tight over the hips. What is under it gives way.
   boolean wide=gait.live&&gait.hem>17&&!close;float rides=wide?min(1,gait.side+gait.ride):0;
   for(int i=0;i<2;i++){
    float[] a=limbs[i];int s=i==0?1:-1;
    // The same for a thigh that is raised on a seat or in a crouch.
    float under=wide?max(rides,1.4f*ease((1-a[4])*2.6f)*(1-gait.stream)):0;
    for(int k=0,j=0,t=0;k<m.weight.length;k++,j+=8,t+=6){
     float x=m.v[j]*16,y=m.v[j+1]*16,z=m.v[j+2]*16,nx=m.v[j+5],ny=m.v[j+6],nz=m.v[j+7];
     if(under>0){float slim=1-.46f*under*(1-ease((y-13.6f)/3));x*=slim;z*=slim;}
     float shin=ease((y-(build.knee-1.1f))/2.2f),foot=ease((y-21.45f)/.95f),hip=1-ease((y-(build.hip-.8f))/2.5f),thigh=(1-hip)*(1-shin);shin*=1-foot;
     float px=0,py=0,pz=0,qx=0,qy=0,qz=0;
     if(hip>0){hips.transformPosition((x+s*build.out)/16,y/16,z/16,joint);px+=hip*joint.x*16;py+=hip*joint.y*16;pz+=hip*joint.z*16;hips.transformDirection(nx,ny,nz,joint);qx+=hip*joint.x;qy+=hip*joint.y;qz+=hip*joint.z;}
     for(int b=0;b<3;b++){
      float w=b==0?thigh:b==1?shin:foot;if(w<=0)continue;int o=b*12;float v=y-(b==0?build.hip:b==1?build.knee:build.ankle);
      px+=w*(a[o]*x+a[o+1]*v+a[o+2]*z+a[o+9]);py+=w*(a[o+3]*x+a[o+4]*v+a[o+5]*z+a[o+10]);pz+=w*(a[o+6]*x+a[o+7]*v+a[o+8]*z+a[o+11]);
      qx+=w*(a[o]*nx+a[o+1]*ny+a[o+2]*nz);qy+=w*(a[o+3]*nx+a[o+4]*ny+a[o+5]*nz);qz+=w*(a[o+6]*nx+a[o+7]*ny+a[o+8]*nz);
     }
     mat.transformPosition(px/16,py/16,pz/16,p);nm.transform(qx,qy,qz,n).normalize();
     temp[t]=p.x;temp[t+1]=p.y;temp[t+2]=p.z;temp[t+3]=n.x;temp[t+4]=n.y;temp[t+5]=n.z;
    }
    emit(m,out,light,0);
   }
  }
  void drawFan(PoseStack.Pose root,PoseStack.Pose wrist,VertexConsumer out,int light,MultiBufferSource buffers){
   float r=arm;
   float handY=hy+shoulderDrop;
   float angle=fanAngle(),tilt=fanTilt();
   float ct=(float)cos(tilt),st=(float)sin(tilt);
   float spread=.09f+1.117f*open;
   float fanScale=furOn()?ease(carry):1;
   wrist.m_252922_().transformPosition(r*build.axis/16,build.arm(11.1f)/16,0,other);
   // The pivot stands just above the thumb, the handle lies in the fingers.
   armVertex(-r*GRIP_IN,build.arm(GRIP_AT),0,0,0,-1,1,null,null);float si0=(float)sin(angle),co0=(float)cos(angle),lead=LEAD,gripX=spotX+lead*si0,gripY=spotY-lead*co0*ct,gripZ=spotZ-lead*co0*st;
   for(int k=9;k<11;k++){
    Mesh mesh=Events.crimson?crimsonMeshes[k+7]:meshes[k];
     if(Wardrobe.current!=null){
      mesh=Wardrobe.current.single(k+7,mesh);
      out=buffers.m_6299_(Wardrobe.current.replaces(k+7)?Wardrobe.current.surface(k+7):crimsonFabric);
     }
     piece(out,-1);
     float[] v=mesh.v;
    for(int j=0,t=0;j<v.length;j+=8,t+=6){
     float x=v[j],y=v[j+1],z=v[j+2];
     float a=angle;
     if(k==9){a+=x*16*spread;x=0;if(z<-.0078f)x=copySign((abs(v[j]*16)-1)*.22f*(1-open),v[j])*signum(abs(v[j]*16)-1);}
     float co=(float)cos(a),si=(float)sin(a);
     float u=x*co-y*si,b=y*co+x*si;
     float vy=b*ct-z*st,vz=b*st+z*ct;
     if(!furOn())root.m_252922_().transformPosition(gripX/16+u,gripY/16+vy,gripZ/16+vz,p);
     else{float ox=-r*.52f,oy=-.2f,oz=-1.04f;root.m_252922_().transformPosition(hx/16+fanScale*(ox/16+u),handY/16+fanScale*(oy/16+vy),hz/16+fanScale*(oz/16+vz),p);}
     if(carry<1&&!furOn()){
      root.m_252922_().transformPosition(hx/16f,handY/16f,hz/16f,armPoint);
      p.x+=(other.x-armPoint.x)*(1-carry);p.y+=(other.y-armPoint.y)*(1-carry);p.z+=(other.z-armPoint.z)*(1-carry);
     }
     float nx=v[j+5],ny=v[j+6],nz=v[j+7];
     if(k==9){nx*=.24f;ny=0;nz=-1;}
     float dy=ny*co+nx*si;
     root.m_252943_().transform(nx*co-ny*si,dy*ct-nz*st,dy*st+nz*ct,n).normalize();
     temp[t]=p.x;temp[t+1]=p.y;temp[t+2]=p.z;temp[t+3]=n.x;temp[t+4]=n.y;temp[t+5]=n.z;
    }
    emit(mesh,out,light,0);
   }
  }
  float topTurn,midTurn,hemTurn;
  float trainLag,sweepLag,sideLag,billow,flutter;
  float wind,walk,raise,lean,step,drift;
  @Override public void m_6494_(PoseStack stack,MultiBufferSource buffers,int light,AbstractClientPlayer who,float stride,float speed,float partial,float time,float yaw,float pitch){
   if(!masked)return;
   Avatar a=Avatar.of(who);if(a==null)return;
   a.pace(who);
   Avatar before=Avatar.at;a.load();
   stack.m_85836_();Gait.grow(stack,a);
   try{show(stack,buffers,light,a.actor.of(who),stride,speed,partial,time);}finally{stack.m_85849_();before.load();}
  }
  Actor who=new Actor();
  private final PoseStack falling=new PoseStack();private final org.joml.Quaternionf turning2=new org.joml.Quaternionf();
  /** Draws the avatar at the table. */
  void show(PoseStack stack,MultiBufferSource buffers,int light,Actor who,float stride,float speed,float partial,float time){
   if(!Atelier.on){paint(stack,buffers,light,who,stride,speed,partial,time);return;}
   Avatar.at.gait.facing=(float)Math.IEEEremainder(parts[0].f_104204_,2*PI);Avatar.at.gait.sample(Avatar.at,partial,time);
   Loom loom=Avatar.at.loom;
   // Shadow passes and mirrors show the same moment again. Then the finished outfit is reused.
   Object moment=moment(light,who,stride,speed,partial,time);
   if(!moment.equals(loom.key)&&!Avatar.at.rests(loom)){
    loom.clear();
    paint(new PoseStack(),loom,light,who,stride,speed,partial,time);
    loom.sew();
    loom.kit=Wardrobe.current;loom.tuck=ruff==null?1:1-ease((ruff.angle-.40f)/.35f);loom.raised=build.up*min(1,gait.side+gait.ride+gait.chair);loom.beside=gait.live?min(1,gait.side):0;loom.clear(5.4f*lean,Avatar.at.gait.pitch,who.crouching);
    if(Avatar.at.gait.pose!=0)loom.aside();
    loom.key=moment;
   }
   if(Avatar.at.grain==0)loom.draw(stack.m_85850_(),buffers);
  }
  /** Everything the pose of a frame depends on. */
  private Object moment(int light,Actor who,float stride,float speed,float partial,float time){
   float[] a=new float[7*6+7+Gait.NOTES];a[7*6+6]=visor=Avatar.at.gait.visor(partial);Avatar.at.gait.note(a,7*6+7);int n=0;
   for(int i=0;i<7;i++){ModelPart q=parts[i];a[n++]=q.f_104200_;a[n++]=q.f_104201_;a[n++]=q.f_104202_;a[n++]=q.f_104203_;a[n++]=q.f_104204_;a[n++]=q.f_104205_;}
   a[n++]=stride;a[n++]=speed;a[n++]=partial;a[n++]=time;a[n++]=Events.motion.beat;a[n]=light;
   return java.util.List.of(Wardrobe.current==null?Wardrobe.worn():Wardrobe.current,Wardrobe.state(),who.busy,java.nio.FloatBuffer.wrap(a),Avatar.at.purse.note(Avatar.at.look),Avatar.at.parasol.note(Avatar.at.look));
  }
  private void paint(PoseStack stack,MultiBufferSource buffers,int light,Actor who,float stride,float speed,float partial,float time){
   gait=Avatar.at.gait;if(!Atelier.on)gait.still();
   if(gait.steps){stride=gait.stride;speed=gait.move;}
   VertexConsumer buf=buffers.m_6299_(silk);


   build=Wardrobe.current==null?Stature.CLASSIC:Wardrobe.current.build;
   this.who=who;relax[0]=who.free[0];relax[1]=who.free[1];
   animate(who,partial,time,speed);
   // A hand with a fan, a muff or a stole does not hold the skirt as well.
   if(gait.live)for(int i=0;i<2;i++)gait.pinch[i]*=(1-tie)*(1-Avatar.at.holds(i))*((i==0?1:-1)==arm?1-carry:1)*(furOn()?0:1);
   Wardrobe kit=Wardrobe.current;
   if(kit!=null){
    if(temp.length<kit.largest*6)temp=new float[kit.largest*6];
    for(var part:kit.parts)part.sample(clamp(partial,0,1));
   }
   boolean bend=run>0&&relax[0]&&relax[1]&&!gait.live;
   if(bend){
    stack.m_85836_();
    stack.m_252880_(0,.62f,0);
    stack.m_252781_(incline.rotationX(run*.047f));
    stack.m_252880_(0,-.62f,0);
   }
   try{
   PoseStack.Pose root=stack.m_85850_();
   Couture flow=Couture.active()?Events.motion.flow:null;
   if(flow!=null)flow.sample(clamp(partial,0,1),time,stride,speed);
   float move=min(1,abs(speed));
   wind=.026f*(float)sin(time*.083f)+move*.062f*(float)sin(stride*.6662f);
   walk=move*.051f*(float)cos(stride*.6662f);
   drift=.017f*(float)sin(time*.091f)+.098f*move;
   step=move*.042f*abs((float)sin(stride*.6662f));
   boolean riding=who.riding;
   boolean seated=riding&&!gait.live;
   raise=seated?.22f:who.crouching?.055f:0;
   lean=seated?-.39f:who.crouching?.19f:0;
   if(Events.wearingGrand()||Events.crimson){
    var movement=Events.motion;
    float f=clamp(partial,0,1);
    if(furOn())prepareFur(f);
    trainLag=clamp(movement.train.at(f)/16,-.2f,.44f);
    topTurn=movement.skirtTurn.at(f);
    midTurn=movement.drapeTurn.at(f);
    hemTurn=movement.trainTurn.at(f);
    sweepLag=clamp(movement.sweep.at(f),-.44f,.44f);
    sideLag=clamp(movement.sway.at(f)/16,-.24f,.24f);
    billow=(.0025f+.014f*move)*(float)sin(time*.16f);
    flutter=(.0034f+.018f*move)*(float)sin(time*.22f+.8f);
   }
   // Everything above the hips moves in a frame of its own. Hem and feet stay with the ground.
   boolean upright=gait.live;
   if(upright){stack.m_85836_();gait.body(stack);}
   PoseStack.Pose chest=stack.m_85850_();
   // The head is posed after the body, but a collar behind it has to know already where it goes.
   Matrix4f crown=null;
   if(kit!=null&&kit.standing()){
    stack.m_85836_();if(upright)gait.head(stack,parts[0].f_104200_,parts[0].f_104201_,parts[0].f_104202_);
    parts[0].m_104299_(stack);crown=new Matrix4f(stack.m_85850_().m_252922_());stack.m_85849_();
   }
   stack.m_85836_();
   try{
    parts[2].m_104299_(stack);
    if(flow!=null)flow.sway(this,stack);
    PoseStack.Pose body=stack.m_85850_();
    root.m_252922_().invert(hips).mul(body.m_252922_());
    fence=null;if(kit!=null&&kit.purse!=null){Avatar.at.purse.begin(chest,body);fence=Avatar.at.purse.fence(Avatar.at,chest);}
    if(kit!=null&&kit.parasol!=null)Avatar.at.parasol.begin(chest,body,root);
    close=kit!=null&&kit.close;trousers=kit!=null&&kit.trousers;stance(root,stride,move,who);strides(kit,who);
    if(flow!=null)flow.locate(root,body,flow.torso);
    shoulderDrop=riding?0:crouchDrop(chest,body);
    if(shoulderDrop==0&&!riding&&who.crouching)shoulderDrop=3.2f;
    VertexConsumer garment=buffers.m_6299_(Events.crimson?crimsonFabric:silk);
    ruff=crown==null?null:Ruff.of(body.m_252922_(),crown);
    if(buffers instanceof Loom l){body.m_252922_().transformPosition(0,0,0,p);body.m_252922_().transformPosition(0,1,0,other);l.down=p.y*16;l.back=p.z*16;l.slope=(other.z-p.z)/Math.max(.2f,other.y-p.y);}
    if(kit!=null){
     kit.render(this,2,body,chest,buffers,light);
     kit.render(this,5,body,root,buffers,light);
     kit.render(this,8,body,root,buffers,light);
    }else{
    draw(2,body,null,garment,light,false);
    draw(5,body,root,garment,light,false);if(!Events.wearingGrand())draw(8,body,root,garment,light,false);
    }
   }finally{stack.m_85849_();}
   snag=gait.live?max(gait.stream,ease((abs(gait.facing)-.6f)/.6f)):0;
   if(snag>0)for(int k=3;k<5;k++){
    stack.m_85836_();gait.carry(parts[k],k-3);try{parts[k].m_104299_(stack);}finally{gait.release(parts[k],k-3);}
    stack.m_252880_((k==3?-5:5)/16f,-2/16f,0);shoulders[k-3].set(stack.m_85850_().m_252922_());shoulders[k-3].invert(shouldersBack[k-3]);stack.m_85849_();
   }
   stack.m_85836_();
   try{
    if(upright)gait.head(stack,parts[0].f_104200_,parts[0].f_104201_,parts[0].f_104202_);
    parts[0].m_104299_(stack);
    PoseStack.Pose head=stack.m_85850_(),fall=chest;
    float over=gait.falls();if(over!=0){falling.m_85836_();falling.m_85850_().m_252922_().set(chest.m_252922_());falling.m_85850_().m_252943_().set(chest.m_252943_());falling.m_252781_(turning2.rotationY(over));fall=falling.m_85850_();falling.m_85849_();}
    if(flow!=null){flow.locate(root,head,flow.head);flow.prepareHood();}if(kit!=null&&kit.parasol!=null)Avatar.at.parasol.head(head);
    if(Events.wearingCurls()&&kit==null){
     Mesh drops=crimsonMeshes[Events.crimson?15:22];
     var earringBuffer=buffers.m_6299_(crimsonFabric);
     for(int i:drops.index){
      int j=i*8;float[] v=drops.v;
      head.m_252922_().transformPosition(v[j],v[j+1],v[j+2],p);
      head.m_252943_().transform(v[j+5],v[j+6],v[j+7],n);n.normalize();
      earringBuffer.m_5954_(p.x,p.y,p.z,1,1,1,1,v[j+3],v[j+4],655360,light,n.x,n.y,n.z);
     }
    }
    buf=buffers.m_6299_(silk);
    float tick=time%191f;
    boolean blink=(tick>72&&tick<74.5f)||(tick>178&&tick<180.5f);
    if(kit!=null&&kit.replaces(0)){
     for(var part:kit.parts)if(part.slot==0&&part.visible(Wardrobe.state()))
      if(blink&&part.shut!=null)panel(0,part.shut,head,chest,buffers.m_6299_(part.shutCloth),light,false,part);
      else panel(0,part.mesh,head,chest,buffers.m_6299_(part.cloth),light,blink&&part.face(),part);
    }else draw(0,head,null,buf,light,blink);
    if(kit!=null){
     kit.render(this,1,head,fall,buffers,light);
     kit.render(this,6,head,fall,buffers,light);
     kit.render(this,7,head,fall,buffers,light);
    }else{
    draw(1,head,null,buf,light,false);
    draw(6,head,chest,buf,light,false);
    draw(7,head,chest,buf,light,false);
    }
   }finally{stack.m_85849_();}
   boolean shoulderLace=kit!=null&&kit.capelet&&(kit.hangs||(Wardrobe.state()&Wardrobe.OUTER)!=0);
   for(int k=3;k<5;k++){
    stack.m_85836_();
    try{
     gait.carry(parts[k],k-3);
     try{parts[k].m_104299_(stack);}finally{gait.release(parts[k],k-3);}
     stack.m_252880_((k==3?-5:5)/16f,-2/16f,0);
     prepareArm(k-3);
     clench[k-3]=who.free[k-3]?clamp(max(gait.loose[k-3],max((k==3?1:-1)==arm?carry:0,max(furGrip[k-3],max(Avatar.at.clasps(k-3),max(gait.pinch[k-3],grips[k-3]))))),0,1):1;
     if(kit!=null&&kit.purse!=null)for(int j=0;j<3;j++){wrist(k-3,0,j==0?6.2f:j==1?10.2f:11.35f,0,stack.m_85850_(),chest);Avatar.at.purse.arm(k-3,j,knots[k-3]);}
     if(kit!=null&&kit.parasol!=null){wrist(k-3,0,11.35f,0,stack.m_85850_(),chest);Avatar.at.parasol.palm(k-3,knots[k-3]);}
     if(Avatar.at.palms!=null)palm(k-3,stack.m_85850_(),chest);
     if(kit!=null&&kit.rope!=null&&tie>0)knot(k-3,stack.m_85850_(),chest);
     if(Events.wearingStole()||shoulderLace||flow!=null)anchor(k-3,stack.m_85850_(),chest);
     buf=buffers.m_6299_(Events.crimson?crimsonFabric:silk);
     if(kit!=null){
      kit.render(this,k,stack.m_85850_(),chest,buffers,light);
      buf=buffers.m_6299_(crimsonFabric);
     }else draw(k,stack.m_85850_(),chest,buf,light,false);
     if(furGrip[k-3]>.001f)thumb(k-3,chest,buf,light);
     if(carry>.02f&&(k==3?1:-1)==arm)drawFan(chest,stack.m_85850_(),buf,light,buffers);
    }finally{stack.m_85849_();}
   }
   if(kit!=null&&kit.rope!=null&&tie>0&&kit.rope.visible(Wardrobe.state())){if(Wardrobe.muff())muff(kit.rope.mesh,chest,buffers.m_6299_(kit.rope.cloth),light);else rope(kit.rope.mesh,chest,buffers.m_6299_(kit.rope.cloth),light);}
   if(kit!=null&&kit.purse!=null)Avatar.at.purse.draw(Avatar.at,kit.purse,chest,buffers,light,this);
   if(kit!=null&&kit.parasol!=null)Avatar.at.parasol.draw(Avatar.at,kit.parasol,chest,buffers,light,this);
   if(flow!=null)for(var part:kit.parts)if(part.slot==Couture.HOOD&&part.visible(Wardrobe.state()))flow.hood(this,part,root,buffers.m_6299_(kit.solid),light);
   {
    stance(root,stride,move,who);
    if(kit==null||!kit.composed)legs(root,buffers.m_6299_(kit!=null&&kit.replaces(12)?kit.surface(12):Events.crimson?crimsonFabric:silk),light,stride,move,who);
    else for(var part:kit.parts)if(part.slot==12&&part.visible(Wardrobe.state()))legs(root,buffers.m_6299_(part.cloth),light,stride,move,who,part.mesh);
   }
   if(Events.wearingGrand()){
    stack.m_85836_();
    try{
     parts[2].m_104299_(stack);
     PoseStack.Pose waist=stack.m_85850_();
     VertexConsumer heavy=buffers.m_6299_(satin);
     draw(13,waist,root,heavy,light,false);
     draw(14,waist,root,heavy,light,false);
     draw(15,waist,root,heavy,light,false);
    }finally{stack.m_85849_();}
   }
   if(shoulderLace){
    stack.m_85836_();
    try{
     parts[2].m_104299_(stack);
     kit.render(this,9,stack.m_85850_(),chest,buffers,light);
    }finally{stack.m_85849_();}
   }
   if(Events.wearingStole())stole(chest,buffers.m_6299_(Wardrobe.current!=null&&Wardrobe.current.stoleCloth!=null?Wardrobe.current.stoleCloth:Wardrobe.noir()?noirFur:Wardrobe.lace()?veilLayer:crimsonFabric),light);
   }finally{if(gait.live)stack.m_85849_();if(bend)stack.m_85849_();}
  }
  final PoseStack hanging=new PoseStack();
  private boolean slim,block;
  {hanging.m_252781_(new org.joml.Quaternionf().rotationX((float)PI));}
  /** One straight arm in the pose vanilla gives its first-person arm. Ribbons hang down the screen. */
  void firstPerson(PoseStack stack,MultiBufferSource buffers,int light,Actor who,int slot){
   if(!Atelier.on){hand(stack,buffers,light,who,slot);return;}
   // The hanging pose is fixed to the screen, so the arm is collected in place and drawn unmoved.
   Loom sleeve=Avatar.at.sleeve;
   sleeve.clear();hand(stack,sleeve,light,who,slot);sleeve.sew();sleeve.draw(new PoseStack().m_85850_(),buffers);
  }
  private void hand(PoseStack stack,MultiBufferSource buffers,int light,Actor who,int slot){
   float partial=clamp(Minecraft.m_91087_().m_91296_(),0,1),side=slot==3?1:-1;
   amount=soft=0;build=Stature.CLASSIC;
   fanTime=who.age+partial;
   tie=ease(mix(Events.motion.oldTie,Events.motion.tie,partial));
   Wardrobe kit=Wardrobe.current;
   if(kit!=null){
    if(temp.length<kit.largest*6)temp=new float[kit.largest*6];
    for(var part:kit.parts)part.sample(partial);
   }
   stack.m_85836_();
   try{
    stack.m_252880_(side*5/16f,2/16f,0);
    stack.m_252781_(incline.rotationZ(-side*.1f));
    stack.m_252880_(-side*5/16f,-2/16f,0);
    slim=kit!=null&&(kit.paired||kit.gala);block=true;
    if(kit!=null){for(var part:kit.parts)if(part.slot==slot&&!part.hidden&&part.visible(Wardrobe.state()))panel(slot,part.fist!=null?part.fist:part.near!=null?part.near:part.mesh,stack.m_85850_(),hanging.m_85850_(),buffers.m_6299_(part.cloth),light,false,part);}
    else draw(slot,stack.m_85850_(),hanging.m_85850_(),buffers.m_6299_(Events.crimson?crimsonFabric:silk),light,false);
    if(kit!=null&&kit.purse!=null)Avatar.at.purse.first(Avatar.at,kit.purse,stack.m_85850_(),slot==3?1:-1,buffers,light,partial,this);
   }finally{slim=block=false;stack.m_85849_();}
  }
  void draw(int slot,PoseStack.Pose pose,PoseStack.Pose base,VertexConsumer out,int light,boolean closed){
   panel(slot,outfitMesh(slot),pose,base,out,light,closed,null);
  }
  void panel(int slot,Mesh mesh,PoseStack.Pose pose,PoseStack.Pose base,VertexConsumer out,int light,boolean closed,Wardrobe.Part custom){
   if(custom!=null&&slot==5&&Wardrobe.current.couture){Events.motion.flow.gown(this,custom,pose,base,out,light);return;}
   if(out instanceof Loom.Strand s){
    s.slot(slot);
    // The fur stole measures the skirt while it is posed, and stars are written one by one.
    if(!(custom!=null&&custom.twinkle)&&!(furOn()&&(slot==5||slot==8))){
     var bolt=s.reserve(mesh,light,closed?.75f:0);
     Matrix4f m=new Matrix4f(pose.m_252922_()),bm=base==null?null:new Matrix4f(base.m_252922_());
     Matrix3f k=new Matrix3f(pose.m_252943_()),bk=base==null?null:new Matrix3f(base.m_252943_());
     // Long cloth is shared out, so nobody waits for the one who has the largest piece.
     int n=mesh.weight.length,parts=max(1,min(8,(n+PIECE/2)/PIECE));
     if(bends(slot,custom)&&bolt.bowed.length<mesh.v.length)bolt.bowed=new float[mesh.v.length];
     for(int q=0;q<parts;q++){Dress d=hand(bolt.data,slot==3||slot==4);d.bowed=bolt.bowed;d.from=(int)((long)n*q/parts);d.to=(int)((long)n*(q+1)/parts);if(Avatar.at.grain>0&&Avatar.at.grain<n){if(q>0)break;d.from=(int)((mesh.v[0]*7919+fanTime*613)%1*(n-Avatar.at.grain));if(d.from<0)d.from=-d.from;d.to=d.from+Avatar.at.grain;}s.later(()->d.pose(d.source(slot,mesh,custom),slot,mesh,m,k,bm,bk,custom));}
     return;
    }
   }
   pose(source(slot,mesh,custom),slot,mesh,pose.m_252922_(),pose.m_252943_(),base==null?null:base.m_252922_(),base==null?null:base.m_252943_(),custom);
   if(custom!=null&&custom.twinkle)emitStars(mesh,out,light);
   else emit(mesh,out,light,closed?.75f:0);
  }
  private static final int PIECE=1800;private int from,to=Integer.MAX_VALUE;
  private float fx,fy,fz,fold;
  private static float hump(float a){return 1/(1+a*a*(1+a*a*.5f));}
  /**
   * The gown in a run, a leap or a curtsy: carried wide at the hands, lifted before the feet, pressed out by the knees,
   * sweeping behind, with folds that travel along the sides. One place always moves the same way in every layer,
   * so linings, lace and plates stay together. Model pixels.
   */
  private void billow(float x,float y,float z){
   Gait g=gait;fold=0;fx=x;fy=y;fz=z;
   if(y<10.8f)return;
   float r=(float)sqrt(x*x+z*z)+.001f,sx=abs(x)/r,sz=z/r;
   float low=ease((y-14)/8),grab=hump((y-17)/4.6f)*ease((y-10.8f)/5.2f);
   float sides=ease((sx-.34f)/.48f)*(1-.45f*ease((z-7)/9)),before=ease((-sz-.12f)/.62f),behind=ease((sz-.10f)/.62f);
   float carried=mix(g.spread[1],g.spread[0],ease(.5f+x*.145f))*sides;
   float up=carried*(4.2f*grab+2.8f*low),out=carried*(2.6f*grab+1.3f*low);
   up+=g.front*1.9f*before*low;
   // The leading knee shows for a moment under the front.
   float press=max(0,x<0?-g.knee:g.knee)*ease(abs(x)*.55f)*before;
   fz-=press*1.55f*hump((y-17)/4.6f)*ease((y-11.5f)/3);
   if(g.puff>0){out+=g.puff*1.9f*low;up+=g.puff*1.6f*low;}
   if(g.sink>0)out+=g.sink*.6f*low;
   if(g.train>0){
    float far=ease((y-11)/12)*behind;
    fz+=g.train*far*(1.1f+2.3f*far+.09f*max(0,z-6));
    fx+=far*(g.train*(.55f+.05f*max(0,z-4))*(float)sin(z*.28f+y*.10f-g.time*.40f)+1.25f*g.sweep*far);
    up+=g.train*far*(.35f+.35f*(float)sin(z*.33f-g.time*.43f+1.1f));
   }
   if(g.ruffle>0){
    float deep=g.ruffle*(.62f*sides+.40f*behind)*ease((y-15.2f)/6);
    if(deep>.002f){
     float a=13*(float)atan2(abs(x),z)+y*.20f-g.time*.36f;
     out+=deep*(float)sin(a);up+=.4f*deep*(float)cos(a);fold=.5f*deep*(float)cos(a);
    }
   }
   // Lifted cloth never climbs faster than it is long. Otherwise a lining would pass its outer skirt.
   if(up>0){float most=.60f*(y-10.8f),t=up/most;up/=(float)sqrt(1+t*t);}
   fx+=x/r*out;fz+=z/r*out;fy-=up;
   // Each hand holds a fold. Every layer moves by the same amount, so none comes through another.
   int i=x<0?1:0;float held=g.pinch[i];
   if(held>.01f&&y<19.5f){
    float a=(z-g.gripZ[i]-.4f)/3.6f,b=(y-14.2f)/3.4f,k=held*hump((float)sqrt(a*a+b*b))*sides;
    fx+=(g.gripX[i]-(x<0?-1:1)*(g.brim+2.1f*sides))*k*.7f;
   }
  }
  private static float clear(float v,float w){return ease(v/w);}
  /** How the net of the skirt moves a point, in fx, fy, fz, and how it turns the cloth there, in tilt. lining: 0 for what is worn on top, more for what stands stiffly under it. */
  private float tiltX,tiltY,tiltZ;
  private void swing(float[] net,float[] at,int k,float x,float y,float z,float lining){
   float a=at[k],b=at[k+1],wide=at[k+2];int i=(int)a,j=(int)b;a-=i;b-=j;
   int o=(j*(Sway.ROUND+1)+i)*2,q=o+(Sway.ROUND+1)*2;
   float u0=net[o],u1=net[o+2],d0=net[q],d1=net[q+2],top=u0+(u1-u0)*a,end=d0+(d1-d0)*a,out=top+(end-top)*b;
   float t0=net[o+1]+(net[o+3]-net[o+1])*a,t1=net[q+1]+(net[q+3]-net[q+1])*a,along=(t0+(t1-t0)*b)*wide;
   // What is worn underneath follows outwards a little less and inwards just as far, so it never comes through.
   if(out>0)out*=1-lining;
   float r=(float)sqrt(x*x+z*z)+1e-4f,s=x/r,c=z/r;
   fx=out*s-along*c;fz=out*c+along*s;fy=-(out*out+along*along)*.034f-.10f*max(0,out);
   float down=(end-top)*.2344f,round=((u1-u0)+((d1-d0)-(u1-u0))*b)*.32f/wide;
   tiltY=-down;tiltX=round*c;tiltZ=-round*s;
  }
  /** On a seat a figure with higher hips stands that much lower, so her waist is where that of the first figure is. How far this has gone, pixels. */
  private float risen(){return build.up*min(1,gait.side+gait.ride+gait.chair);}
  /** The gown of a rider, or of somebody who swims or glides: where a point of the standing skirt goes. In and out in fx, fy, fz, pixels. */
  private static final float KNEES=5.2f;
  private void drape(float x,float y,float z){
   Gait g=gait;fx=x;fy=y+risen();fz=z;float t=max(0,y-10.2f+build.up);if(t==0)return;
   float r=(float)sqrt(x*x+z*z),out=clamp(r-(3.4f+.66f*t),-2.2f,3.2f),s=clear(t,6);
   if(g.stream>0){
    // Water and wind draw the cloth along the legs. A slow wave runs through it.
    // It never gets narrower than the legs and the stretched feet, and what hangs further out stays further out.
    float k=g.stream*ease(t/9),wave=k*(.55f+.05f*t),room=mix(3.5f,4.3f,ease((y-18)/4)),tight=1-k*(.46f+.14f*max(0,z/(r+1e-4f))),f=r<=room?1:(room+(r-room)*tight)/r;
    // The knees reach further forward than a narrow skirt stands off. It is let out over them, all layers by the same measure.
    if(strait&&shape!=null&&z<0&&y>9.8f){
     // The bulge begins and ends in a soft curve, or the wide meshes of the inner skirts would cut its corners and come through.
     float lies=shape.hug(z/(r+1e-4f),y),low=lies<=room?lies:room+(lies-room)*tight,more=KNEES*ease((y-9.8f)/5.2f)*(1-.38f*ease((y-15.5f)/8.5f))-low+.8f;
     if(more>0){
      more=more<1.6f?more*more/3.2f:more-.8f;
      // Stretched over a knee the layers keep all of their distance and a little more.
      float deep=max(0,r-lies),apart=ease(more/.5f);more+=apart*(deep-max(0,r*f-low)+.30f*ease(deep/.35f)-.30f-(inward?.20f:0));f+=g.stream*more*ease(-z/(r+1e-4f)/.7f)/(r+1e-4f);}}
    fx=x*f+wave*(float)sin(g.time*.24f-y*.42f+z*.2f);fz=z*f+wave*.7f*(float)cos(g.time*.21f-y*.37f);
   }
   float w=g.side+g.ride+g.chair;if(w<=0)return;
   float sx=x,sy=y,sz=z;
   if(g.chair>0&&!close&&shape!=null){lap(x,y,z,t,s);sx=lapX;sy=lapY;sz=lapZ;}
   else if(g.side+g.ride>0&&!close&&shape!=null){saddle(x,y,z,g.side>=g.ride);sx=lapX;sy=lapY;sz=lapZ;}
   else if(g.chair>0){sx=x*(1-.30f*s);sz=(z<0?z*.95f-1.4f*s:z*.55f);sy=11.6f+t*(z<0?.20f+.35f*clear(-z-7.5f,4):.16f)-.26f*out;}
   else{
    // The cloth lies over saddle and croup, and falls at the flank where the legs are.
    boolean one=g.side>0;float front=clear(-z,5),wide=clamp(8.6f/max(3,g.brim),1,1.9f),shift=one?(4.2f+4.3f*front)*s:0;
    // A narrow skirt is let out until it reaches over both knees.
    sx=x*(1-.24f*s)*(1+(wide-1)*s)+shift;sz=z<0?z*(1-(one?.04f:.42f)*s)*(1+(one?.5f:.9f)*(wide-1)*s):z*(1-.18f*s);
    float a=one?sx:abs(sx),hang=clear(a-4.7f,3.0f),flat=11.95f+.045f*t-.24f*out;
    if(sz>4)flat-=.10f*(sz-4);
    // Over the knee.
    float knee=one?(sx-4.6f)/4.6f:(a-5.0f)/4.2f,lap=(sz+(one?3.6f:3.9f))/(one?4.0f:4.0f),over=clear(t,3.4f)*hump((float)sqrt(knee*knee+lap*lap)*.72f);flat-=(one?3.5f:3.6f)*over;
    float down=12.1f+.92f*max(0,t-1.5f);if(down>20)down=20+2.9f*(1-(float)exp((20-down)/2.9f));
    // Towards the croup the hem climbs, and the cloth keeps close to the flank there. Otherwise one would look in from behind.
    float rear=clear(sz-1.5f,6.5f);down=mix(down,flat+1.2f,.72f*rear);sy=mix(flat,down,hang)-(one?0:1.6f*over*hang);
    if(a>4.7f){
     // Outside the legs in front, outside the saddle behind them, and close to the flank at the croup. Every layer keeps its distance.
     float legs=one?10.0f-2.0f*clear(sz+.5f,3.5f):8.4f,side=4.7f+(a-4.7f)*.62f;side=max(side,mix(4.7f,legs,clear(a-4.7f,2.2f))*min(1,.62f+t*.06f));
     side=mix(side,min(side,7.8f),rear)+.26f*out*hang;if(!one)side+=1.5f*over*hang;sx=one||sx>0?side:-side;}
   }
   float k=w*clear(!over&&!metal?t-.4f:t,!close&&shape!=null?.9f:2.6f);fx=mix(fx,sx,k);fy=mix(fy,sy,k);fz=mix(fz,sz,k);
  }
  private final Vector3f fallen=new Vector3f(),rear=new Vector3f();
  /** Long hair falls over folded wings, wherever head and wind have carried it. Its layers, z deep, stay in their order. */
  private void overWings(Matrix4f base,float z){
   base.transformDirection(0,1,0,fallen);base.transformDirection(0,0,1,rear);float size=rear.lengthSquared(),x0=p.x-base.m30(),y0=p.y-base.m31(),z0=p.z-base.m32();
   float py=(x0*fallen.x+y0*fallen.y+z0*fallen.z)/size*16,pz=(x0*rear.x+y0*rear.y+z0*rear.z)/size*16;base.transformDirection(1,0,0,other);float px=(x0*other.x+y0*other.y+z0*other.z)/size*16;
   float side=1-ease((abs(px)-7.6f-py*.33f)/2.6f),top=ease((py+8.4f)/7.2f),over=gait.wingsFrom+4.3f*(float)sqrt(1+gait.wingsOut*gait.wingsOut)+gait.wingsOut*max(-1,py)+.20f*z*16;
   float up=max(0,over-pz)*gait.wings*side*top/16;p.x+=rear.x*up;p.y+=rear.y*up;p.z+=rear.z*up;
  }
  private static final int LANES=39;private static final float LANE=8.5f;
  /** Where the legs are in this frame, for a wide skirt: how far each one reaches forwards and backwards at every half pixel of height, and how far it stands from the middle there. */
  private float[][][] lanes=new float[2][2][LANES];private float[][] lanesX=new float[2][LANES];
  private Gait.Shape shape;private boolean strides,strait;
  private void strides(Wardrobe kit,Actor who){
   strides=false;shape=kit==null?null:Gait.Shape.of(Avatar.at);strait=kit!=null&&kit.narrow;
   if(kit==null||kit.close||gait==null||gait.side+gait.ride+gait.chair+gait.stream>.6f)return;strides=true;
   for(int i=0;i<2;i++){
    float[] a=limbs[i];float hx=a[9],hy=a[10],hz=a[11],kx=a[21],ky=a[22],kz=a[23],ax=a[33],ay=a[34],az=a[35];
    for(int j=0;j<LANES;j++){
     float y=LANE-build.up+j*.5f,x,z,R,slant;
     if(y<ky){float f=clamp((y-hy)/max(.8f,ky-hy),0,1);x=mix(hx,kx,f);z=mix(hz,kz,f);R=mix(build.hipGirth,build.kneeGirth,f);slant=(kz-hz)/max(1.2f,ky-hy);}
     else{float f=clamp((y-ky)/max(.8f,ay-ky),0,1);x=mix(kx,ax,f);z=mix(kz,az,f);R=mix(build.kneeGirth,build.ankleGirth,f);slant=(az-kz)/max(1.2f,ay-ky);}
     R=min(2.6f,R*(float)sqrt(1+slant*slant))+.30f;lanesX[i][j]=x;
     // Above the hip and below the ankle there is less and less in the way. The knee is a flat dome without an edge: where the height
     // jumped from one row of a mesh to the next, the inner skirt came through the outer one.
     float fade=.9f*max(0,hy-y)+.8f*max(0,y-ay),cap=1.80f-.29f*(y-ky)*(y-ky);
     lanes[0][i][j]=round(-z+R,-kz+cap)-fade;lanes[1][i][j]=round(z+R,kz+cap)-fade;
    }
    for(int s=0;s<2;s++){float[] l=lanes[s][i];float a0=l[0];for(int j=1;j<LANES-1;j++){float b0=l[j];l[j]=.25f*a0+.5f*b0+.25f*l[j+1];a0=b0;}}
   }
  }
  /** The larger of two heights, with the crease between them rounded off. */
  private static float round(float a,float b){float t=max(0,1.2f-abs(a-b));return max(a,b)+t*t/4.8f;}
  private float reach(float[][] lane,float x,float y){
   float f=clamp((y-LANE+build.up)*2,0,LANES-1.001f),best=-99;int j=(int)f;f-=j;
   for(int i=0;i<2;i++){
    float d=abs(x-mix(lanesX[i][j],lanesX[i][j+1],f)),h=mix(lane[i][j],lane[i][j+1],f)-(d<1.2f?.18f*d*d:.26f+.43f*(d-1.2f))-(d>2.6f?.28f*(d-2.6f)*(d-2.6f):0);
    if(i==0)best=h;else{float t=max(0,1.6f-abs(h-best));best=max(h,best)+t*t/6.4f;}
   }
   return best;
  }
  /** An underskirt has wide meshes. It gives way a little lower and less than the skirt over it, or its straight edges would come through there. */
  private float late;
  /** Lays a point of a wide skirt over the legs. (x, y, z) is its place on the standing figure, in pixels. All layers keep their order.
   * Where the cloth begins to give way, thin layers get a little more room, as their meshes have rows at different heights there.
   * Over a knee the wide meshes of the outermost cloth cut the corner. So its lining and the innermost skirt give way a little less. back: a point that looks inwards. */
  private void giveWay(float x,float y,float z,boolean back,float cord,Matrix4f in,Matrix4f base,Matrix3f normal){
   float waist=10.6f-build.up;if(y<waist-1.5f)return;float r=(float)sqrt(x*x+z*z)+1e-3f,deep=max(0,r-shape.core(y));
   // An outer layer lies on a point of the inner one that is sewn on lower down. Both must give way alike.
   float w=ease((abs(z)/r-.15f)/.35f)*ease((y+.65f*min(deep,2.2f)-waist-late)/2.7f);if(w<=0)return;
   int s=z<0?-1:1;float[][] lane=lanes[z<0?0:1];in.transformPosition(p);float gx=p.x*16,gy=p.y*16,a=s*p.z*16,own=a;
   // All round a cord counts what its middle line needs.
   if(cord>0){in.transformDirection(n.x,n.y,n.z,joint);a-=s*cord*joint.z/(joint.length()+1e-9f);}
   float inner=max(back?.32f:0,shape.lined?.40f*(1-ease((deep-.04f)/.34f)):0),h=reach(lane,gx,gy)+.55f*min(deep,3)+.38f*max(0,deep-3)+.50f*min(deep,.6f)*(1-ease((y-waist-1.2f)/1.6f))-max(late,inner)+CROUCH*tier,d=h-a;if(d<=-2.6f)return;
   // Over the thighs the cloth lies nearly flat. There the layers must be apart upwards, so forwards they need more.
   float steep=(reach(lane,gx,gy+.35f)-reach(lane,gx,gy-.35f))/.7f;d+=(min(3.2f,(float)sqrt(1+steep*steep))-1)*(.60f*min(deep,1)-max(late,inner));if(d<=-1)return;
   float t=max(0,1-abs(d)),up=(max(d,0)+t*t/4)*w;if(up<=.004f)return;
   base.transformPosition(gx/16,gy/16,s*(own+up)/16,p);
   // The surface is sheared, so its light changes with it while every fold stays.
   float k=clamp(.5f+.5f*d,0,1)*w,dx=(reach(lane,gx+.3f,gy)-reach(lane,gx-.3f,gy))/.6f+gx/max(3,a),dy=(reach(lane,gx,gy+.3f)-reach(lane,gx,gy-.3f))/.6f-.42f;
   base.transformDirection(1,0,0,joint);float l=1/joint.lengthSquared(),nx=(n.x*joint.x+n.y*joint.y+n.z*joint.z);base.transformDirection(0,1,0,joint);float ny=(n.x*joint.x+n.y*joint.y+n.z*joint.z);base.transformDirection(0,0,1,joint);float nz=(n.x*joint.x+n.y*joint.y+n.z*joint.z);
   l=(float)sqrt(l);nx*=l;ny*=l;nz*=l;nx-=s*k*dx*nz;ny-=s*k*dy*nz;normal.transform(nx,ny,nz,n);if(n.lengthSquared()>1e-9f)n.normalize();
  }
  /** How far a layer lies above what the gown lies on. The order of the layers is the same everywhere, and near the waist they are closer together. */
  /** Pieces of one outfit fit each other and need little of it, and the hand with the fan lies on them. Between two outfits all of it is needed. */
  private static float room(){return Wardrobe.current!=null&&Wardrobe.current.mixed()?1:ROOMY;}
  /** Spread over a horse the layers lie flat on each other in wide meshes, and need more. */
  private static final float ROOMY=.3f,BROAD=.55f;
  private float spaced(float t,float deep,float layer){float own=.12f+(layer*.60f+.34f*(1-(float)exp(-deep*3)))*mix(.5f,1,ease(t/2.5f));kept=SADDLE*tier*ease(t/1.5f)+1.6f*lined*ease(t/1.5f)+(over?airing*ease(t/1.5f):0)+(trim?.62f*ease((t-.5f)/3):0)-(inward?(tier>0?.56f:.30f)*ease(t/1.5f):inlaid?.24f*ease(t/1.5f):0)-(under?.20f*ease(t/1.5f):0)+(metal?PLATED*ease(t/3):0);return own+kept;}
   /** The part of that distance which belongs to the order of the layers. No weight presses it out, or they would come through each other. */
   private float kept;
  /** What is above zero, with the corner rounded off by c on both sides. */
  private static float corner(float u,float c){return u<=-c?0:u>=c?u:(u+c)*(u+c)/(4*c);}
  /** On a seat the front of the gown lies over both thighs, bends at the knees and falls before the shins. */
  private void lap(float x,float y,float z,float t,float s){
   float r=(float)sqrt(x*x+z*z)+1e-3f,deep=max(0,r-shape.core(y)),layer=deep<3?deep:3+3*(1-(float)exp((3-deep)/3)),on=ease((.12f-z/r)/.85f);
   float apart=(lined+SEAT*tier)*ease(t/1.5f)+(over?airing*ease(t/1.5f)+perched*ease((t+.2f)/.7f)*(1-ease((t-3.5f)/3.5f)):0)+(trim?.25f*ease((t-.5f)/3):0)-(inward?.32f:0)*ease(t/1.5f)-(under?.20f:0)*ease(t/1.5f)-(over||metal?0:.42f*ease(t/.5f)*(1-ease((t-1.8f)/1.8f))*(1-ease((-z/r-.72f)/.2f)))+(metal?PLATED*ease(t/3):0);
   // Beside and behind her it lies on the seat. Everything keeps its shape there, so bows and puffs stay what they are.
   // It falls until it meets the seat, with a round corner, and is drawn in by its distance alone. Bent like this nothing can turn over, however far it stands out.
   float far=max(-2.2f,r-(3.4f+.66f*t)),bx=x-.38f*Math.signum(x)*corner(abs(x)-3.4f,1),bz=z-.50f*Math.signum(z)*corner(abs(z)-3.4f,1),drop=y+build.up-(11.6f+.16f*t-.26f*min(far,3.2f+.6f*max(0,far-3.2f))),by=y+build.up-corner(drop,.8f)-.15f*apart-(metal?.5f*PLATED*ease(t/3):0);
   if(on>0){
    float[] a=limbs[0],b=limbs[1];float hz=.5f*(a[11]+b[11]),ky=.5f*(a[22]+b[22]),kz=.5f*(a[23]+b[23]),ay=.5f*(a[34]+b[34]),az=.5f*(a[35]+b[35]);
    // Three straight pieces with the corner at the knee rounded off: from the waist over the thigh, down the shin, free fall.
    float y0=9.6f,z0=-2.8f,y1=ky-2.35f,z1=kz-1.0f,y2=ay-.4f,z2=min(az-2.9f,kz-2.7f),l1=(float)sqrt((y1-y0)*(y1-y0)+(z1-z0)*(z1-z0)),l2=(float)sqrt((y2-y1)*(y2-y1)+(z2-z1)*(z2-z1)),dy1=(y1-y0)/l1,dz1=(z1-z0)/l1,dy2=(y2-y1)/l2,dz2=(z2-z1)/l2;
    float u=t-l1,c=2.2f,m=u<=-c?0:u>=c?u:(u+c)*(u+c)/(4*c),q=t-m,turn=clamp((u+c)/(2*c),0,1),end=max(0,m-l2),py=y0+dy1*q+dy2*min(m,l2)+end,pz=z0+dz1*q+dz2*min(m,l2);
    float ty=mix(dy1,mix(dy2,1,ease(end)),turn),tz=mix(dz1,dz2*(1-ease(end)),turn),tl=1/(float)sqrt(ty*ty+tz*tz);ty*=tl;tz*=tl;float off=.10f+layer*mix(.34f,.42f,ease(t/7))+apart;pz-=.8f*max(0,deep-.7f)*(1-clear(t,3.2f));
    // Out of the cloth is to the left of its way down.
    py=mix(10.2f,py,clear(t,1.3f));py+=tz*off;pz-=ty*off;float half=min(r,4.7f+.10f*t+.3f*layer),px=x/r*half*1.12f;
    // Between and beside the knees it sinks a little.
    float gap=max(0,abs(px)-3.4f);py+=(1-turn)*.10f*gap*gap;pz+=turn*.07f*gap*gap;
    bx=mix(bx,px,on);by=mix(by,py,on);bz=mix(bz,pz,on);
   }
   lapX=bx;lapY=by;lapZ=bz;
  }
  private float lapX,lapY,lapZ;
  /**
   * In the saddle the gown lies over the horse like a cloth over a table: flat on saddle and croup, and down at the flank. Where the legs are it lies on
   * thighs, knees and shins. Where a point goes depends only on its direction from her and its way down from the waist, and every layer keeps its distance.
   */
  /**
   * Beside the horse. Heavy cloth comes down on three sides at once: over her thighs and round the knees on her left, over the flank on her right, and behind her
   * it settles in short folds on the croup. What would run on straight backwards turns to the nearer flank instead, as cloth does on a narrow ridge.
   */
  private void beside(float x,float y,float z){
   float r=(float)sqrt(x*x+z*z)+1e-3f,ux=x/r,uz=z/r;shape.unroll(x,y,z,r,flow);y=flow[0];
   float t=max(0,y-10.2f+build.up),free=flow[1]-shape.hug(uz,y),deep=max(0,free),layer=deep<3?deep:3+3*(1-(float)exp((3-deep)/3)),off=spaced(t,deep,layer);
   if(free<0)off+=.9f*max(-.5f,free);
   // The lower of two drapes, and a lining that would look out where its hem turns over, stay under the cloth.
   float low=ease((t-.5f)/2)*((under?.12f:0)+(tucked?1.1f:0));
   // Behind her the directions fan out to both flanks. The middle of the back stays where it is.
   float back=max(0,uz),side=(float)sqrt(max(0,1-uz*uz)),fan=side*(1+.42f*(1-side)*(1+side)*ease(back/.5f)*ease((t-1.5f)/4));if(uz>0){ux=Math.signum(x)*min(1,fan);uz=(float)sqrt(max(0,1-ux*ux));}
   // The ridge of the horse: a little wider than saddle and flank, and as long behind as the folds need. The croup has corners, so it is squarer there.
   float ex=abs(ux)/RIDGE,ez=uz>0?uz/12.2f:-uz/8.5f,square=4+4*ease(uz/.35f),rim=(float)Math.pow(Math.pow(ex,square)+Math.pow(ez,square),-1/square),c=1.5f;
   // On the croup the cloth lies in folds, so a long gown takes far less way there than it is long.
   float way=t,gather=ease((uz-.25f)/.6f),near=4.6f;if(way>near)way=mix(way,near+(way-near)*.52f,gather);
   float u=way-rim+2.9f,m=u<=-c?0:u>=c?u:(u+c)*(u+c)/(4*c),q=way-m,turn=clamp((u+c)/(2*c),0,1),down=mix(.03f,1,turn),across=1-turn,l=1/(float)sqrt(down*down+across*across);
   if(m>8.5f)m=8.5f+4*(1-(float)exp((8.5f-m)/4));
   // Cloth is pulled flat by its own weight, hanging and on the croup: what lies close keeps its distance, or the layers would come through each other.
   // Only what stood off far lies closer now, so no hem stands up and shows its lining.
   float hung=weighed(off,max(ease(m/2.2f),gather*ease((t-2)/3)));off=weighed(off,gather*ease((t-2)/3))-low;hung-=low;
   float far=2.9f+.8f*max(0,deep-.7f)*(1-clear(t,3.2f))*(1-.5f*turn)+q+down*l*hung,tx=ux*far,ty=mix(10.2f+t,11.65f+(.03f+.13f*ease((q-1)/4))*q+m,clear(t,2.6f))-across*l*off,tz=uz*far;
   leg(limbs[0],limbs[1],x,z,r,t,layer,off);lapX=mix(tx,lapX,lapOn);lapY=mix(ty,lapY,lapOn);lapZ=mix(tz,lapZ,lapOn);
  }
  /** Lining whose hem turns outwards. Standing it may be seen. Spread over a horse it would be a broad pale band. */
  private boolean tucked;private BitSet facing;
   /** The inside of cloth with lace on it, on a horse. The cloth counts as sheer, but its lining may be white satin. It stays above the skirt below. */
   private boolean inlaid;
  private static final float RIDGE=6.7f;
  /** The distance of a layer that its weight pulls down, by w from 0 to 1. */
  private float weighed(float off,float w){float own=off-kept;return own<=.35f?off:kept+mix(own,.35f+.22f*(1-(float)exp((.35f-own)/.26f))+.15f*(own-.35f),w);}
  private void saddle(float x,float y,float z,boolean beside){
   if(beside){beside(x,y,z);return;}
   float r=(float)sqrt(x*x+z*z)+1e-3f,ux=x/r,uz=z/r;shape.unroll(x,y,z,r,flow);y=flow[0];
   float t=max(0,y-10.2f+build.up),free=flow[1]-shape.hug(uz,y),deep=max(0,free),layer=deep<3?deep:3+3*(1-(float)exp((3-deep)/3)),off=spaced(t,deep,layer);
   // The innermost line is measured in wide steps. Cloth a little inside of it stays inside, or its layers would lie in one place.
   if(free<0)off+=.9f*max(-.5f,free);
   float ex=abs(ux)/(beside?6.5f:7.0f),ez=uz>0?uz/13f:-uz/8.5f,rim=1/(float)sqrt(sqrt(ex*ex*ex*ex+ez*ez*ez*ez)),c=2.3f,u=t-rim+2.9f,m=u<=-c?0:u>=c?u:(u+c)*(u+c)/(4*c),q=t-m,turn=clamp((u+c)/(2*c),0,1),down=mix(.03f,1,turn),across=1-turn,l=1/(float)sqrt(down*down+across*across);
   // Beside the horse the legs and most of the gown are on her left. On the other side a short end of it lies over the flank.
   float most=beside?9-4.2f*ease((-ux-.15f)/.6f):9;if(m>most)m=most+.5f*most*(1-(float)exp((most-m)/(.5f*most)));
   float far=2.9f+.8f*max(0,deep-.7f)*(1-clear(t,3.2f))+q+down*l*off,tx=ux*far,ty=mix(10.2f+t,11.65f+(.03f+.13f*ease((q-1)/4))*q+m,clear(t,2.6f))-across*l*off,tz=uz*far;
   if(beside){leg(limbs[0],limbs[1],x,z,r,t,layer,off);lapX=mix(tx,lapX,lapOn);lapY=mix(ty,lapY,lapOn);lapZ=mix(tz,lapZ,lapOn);return;}
   // Astride each leg has its half of the cloth. Between the knees it is stretched from one to the other.
   float half=ease(.5f+.8f*ux),ax=0,ay=0,az=0;
   if(half>0){leg(limbs[0],limbs[0],x,z,r,t,layer,off);ax+=half*mix(tx,lapX,lapOn);ay+=half*mix(ty,lapY,lapOn);az+=half*mix(tz,lapZ,lapOn);}
   if(half<1){leg(limbs[1],limbs[1],x,z,r,t,layer,off);half=1-half;ax+=half*mix(tx,lapX,lapOn);ay+=half*mix(ty,lapY,lapOn);az+=half*mix(tz,lapZ,lapOn);}
   lapX=ax;lapY=ay;lapZ=az;
  }
  private float lapOn;
  /** An overskirt may lie right on the skirt below it. In the saddle it gets a little air, as its wide meshes bend there. */
  private boolean over;
  /** Cloth whose lining hangs a little shorter in water and air, where its hem turns up. The undersides of ruffles stay where they are. */
  private boolean shy;
  /** This point belongs to the inside of the cloth and stays behind it. */
  private boolean inward;
  /** Both sides of sheer cloth lie together. Its inside must not go a way of its own: where it went under the skirt below, the cloth got blotches. */
  private boolean sheer;
  private boolean under,trim;
  private float airing,perched;
  /** How far everything above the lining skirt lies off it on a seat or in the saddle. The rows and columns of the two do not lie on each other, so close together one cuts the corners of the other. */
  private float lined;
  /** Which layer of the skirts this is. By their distance alone two of them that touch while she stands lie in each other over a knee, for bent they come closer together. */
  private float tier;private static final float CROUCH=.15f,SADDLE=.6f,SEAT=.15f;
  private static float tier(Wardrobe.Part p){return p==null?0:switch(p.component){case "underskirt","skirt"->0;case "overskirt"->1;case "drapery"->1.5f;default->2;};}
  /** Cloth over one leg, or over two that lie together: along the thigh, round the knee, down the shin and then free. */
  private void leg(float[] a,float[] b,float x,float z,float r,float t,float layer,float off){
   float kx=.5f*(a[21]+b[21]),kz=.5f*(a[23]+b[23]),l=1/(float)sqrt(kx*kx+kz*kz+1e-3f),dx=kx*l,dz=kz*l,ox=-dz,oz=dx,on=ease(((x*dx+z*dz)/r-.05f)/.55f);lapOn=on;if(on<=0)return;
   float kf=max(a[21]*dx+a[23]*dz,b[21]*dx+b[23]*dz),af=max(a[33]*dx+a[35]*dz,b[33]*dx+b[35]*dz),y0=9.6f,f0=2.8f,y1=min(a[22],b[22])-2.1f,f1=max(f0+1,kf+(a!=b?.1f:.8f)),y2=max(y1+2,(a!=b?max(a[34],b[34]):min(a[34],b[34]))+.6f),f2=a!=b?max(af+1.9f,f1-.4f):max(af+3.5f,f1+1.2f);
   float l1=(float)sqrt((y1-y0)*(y1-y0)+(f1-f0)*(f1-f0)),l2=(float)sqrt((y2-y1)*(y2-y1)+(f2-f1)*(f2-f1)),dy1=(y1-y0)/l1,df1=(f1-f0)/l1,dy2=(y2-y1)/l2,df2=(f2-f1)/l2;
   float u=t-l1,c=a!=b?1.5f:2.2f,m=u<=-c?0:u>=c?u:(u+c)*(u+c)/(4*c),q=t-m,turn=clamp((u+c)/(2*c),0,1),end=0;
   // Beside the horse the gown falls straight from her knees. A long one is gathered below them, so the shoes look out under its hem.
   if(a!=b){float most=max(2,mix(b[34],a[34],ease(.5f+.9f*(x*ox+z*oz)/r))-1-y1);if(m>most)m=most+1.4f*(1-(float)exp((most-m)/1.4f));off=weighed(off,ease(m/2.5f));}
   end=max(0,m-l2);float py=y0+dy1*q+dy2*min(m,l2)+end,pf=f0+df1*q+df2*min(m,l2);
   float ty=mix(dy1,mix(dy2,1,ease(end)),turn),tf=mix(df1,df2*(1-ease(end)),turn),tl=1/(float)sqrt(ty*ty+tf*tf);py-=tf*tl*off;pf+=ty*tl*off;
   float e=(x*ox+z*oz)/r*min(r,4.7f+.10f*t+.3f*layer)*1.12f,gap=max(0,abs(e)-3.4f);py+=(1-turn)*.10f*gap*gap;pf-=turn*.07f*gap*gap;
   e+=.5f*((a[21]+b[21])*ox+(a[23]+b[23])*oz)*ease(q/l1);lapX=dx*pf+ox*e;lapY=py;lapZ=dz*pf+oz*e;
  }
  /** How far plates stand off the cloth of a seated wearer, whose folds are pressed together. */
  private static final float PLATED=.42f;
  /** A close skirt is worn: the legs carry it. */
  private boolean close;
  /** Trousers are worn, and the panel that is posed belongs to them. */
  private boolean trousers,pants;
  /**
   * Trousers. Each leg of cloth goes with the leg inside it: with the hips above, with the thigh to the knee, and below it with the shin, a little behind it as cloth
   * is. At the crotch, where both meet, a point belongs to both. The hem follows the shin and not the foot, so a shoe moves freely in it.
   * (x, y, z) is the place on the standing figure in pixels, and the result is in p and n.
   */
  private void trouser(float x,float y,float z,float nx,float ny,float nz,Matrix4f base,Matrix3f normal){
   float crotch=build.hip+1.25f,down=ease((y-crotch)/1.3f),near=.5f+.5f*clamp(x/.9f,-1,1),part=near+((x>0?1:0)-near)*down,heels=gait!=null&&gait.live?gait.heels:0;
   // What is cut for the floor still reaches it on heels. The seat goes round the hips of somebody who sits before it follows the thighs.
   float gone=y+max(0,heels-.1f)*ease((y-14)/8),bent=part*(1-limbs[0][4])+(1-part)*(1-limbs[1][4]),round=2.9f*ease(bent*1.5f)*ease((z+.9f)/2.2f),hip=1-ease((y-(build.hip-1.3f)-round)/3.1f),shin=ease((y-(build.knee-1.5f))/3),u=max(0,gone-build.knee);
   float gx=0,gy=0,gz=0,qx=0,qy=0,qz=0;
   if(hip>0){hips.transformPosition(x/16,y/16,z/16,joint);gx=hip*joint.x*16;gy=hip*joint.y*16;gz=hip*joint.z*16;hips.transformDirection(nx,ny,nz,joint);qx=hip*joint.x;qy=hip*joint.y;qz=hip*joint.z;}
   for(int i=0;i<2;i++){
    float w=(i==0?part:1-part)*(1-hip);if(w<=0)continue;float[] a=limbs[i];float ex=x-(i==0?1:-1)*build.out,t=w*(1-shin),s=w*shin,v=y-build.hip,k=gone-build.knee,lag=.13f*u;
    gx+=t*(a[0]*ex+a[1]*v+a[2]*z+a[9])+s*(a[12]*ex+a[13]*(k-lag)+a[14]*z+a[21]);
    gy+=t*(a[3]*ex+a[4]*v+a[5]*z+a[10])+s*(a[15]*ex+a[16]*(k-lag)+a[17]*z+a[22]+lag);
    gz+=t*(a[6]*ex+a[7]*v+a[8]*z+a[11])+s*(a[18]*ex+a[19]*(k-lag)+a[20]*z+a[23]);
    qx+=t*(a[0]*nx+a[1]*ny+a[2]*nz)+s*(a[12]*nx+a[13]*ny+a[14]*nz);qy+=t*(a[3]*nx+a[4]*ny+a[5]*nz)+s*(a[15]*nx+a[16]*ny+a[17]*nz);qz+=t*(a[6]*nx+a[7]*ny+a[8]*nz)+s*(a[18]*nx+a[19]*ny+a[20]*nz);
   }
   float seat=gait==null?0:gait.side+gait.ride+gait.chair+gait.stream;
   if(seat<=0){float floor=23.94f-(gait==null?0:gait.sunk);if(gy>floor)gy=floor;}
   else if(gait.stream>0){float wave=gait.stream*.045f*u;gx+=wave*(float)sin(gait.time*.21f-y*.34f+(x>0?1.1f:0));gz+=wave*(float)cos(gait.time*.24f-y*.31f+(x>0?1.1f:0));}
   base.transformPosition(gx/16,gy/16,gz/16,p);normal.transform(qx,qy,qz,n);if(n.lengthSquared()<1e-9f)normal.transform(nx,ny,nz,n);n.normalize();
  }
  private float girth(float y){return build.girth(y);}
  /**
   * Skirts that are cut close, and short ones. Where the cloth lies near a leg it goes with it, between the legs it is stretched from one to the other,
   * and below the knee it hangs. Whatever is left to the wind comes from the usual motion. At the end no leg stands in the cloth.
   * The point is in p and n, in the space of the camera. (x, y, z) is its place on the standing figure, in pixels.
   */
  private boolean longCloth;
  /** How much lower she stands than the skirt was cut for, pixels. */
  private float shoeless,lifted;private float[] flow=new float[3];
  /** Plates move by the measure of the cloth right under them. */
  private boolean metal;private static final float PLATE=.45f;
  private float settled(float x,float y,float z,float waist){
   float q=(float)sqrt(x*x+z*z)+1e-4f;return q<4?0:(1-(4+1.1f*(1-(float)exp((4-q)/3)))/q)*gait.chair*ease((y-waist+1.9f)/2)*ease((z/q+.35f)/.5f);
  }
  private void follow(float[] face,int at,float loose,float x,float y,float z,float nx,float ny,float nz,Matrix4f in,Matrix4f base,Matrix3f normal){
   if(pants){trouser(x,y,z,nx,ny,nz,base,normal);return;}
   boolean lining=face!=null;
   // Somebody who sits has the front of a short skirt on her thighs. Its back hangs from the hips.
   float brief=!longCloth&&gait!=null&&gait.live?min(1,gait.side+gait.ride+gait.chair):0;
   final float waist=10.4f-build.up;
   // Behind somebody who sits a full back sinks together, or it would stand off like a plate.
   float flat=!metal&&longCloth&&gait!=null&&gait.live&&gait.chair>0&&y>waist-1.9f?settled(x,y,z,waist):0;
   if(y<waist){if(flat!=0){in.transformPosition(p);base.transformPosition(p.x-x*flat/16,p.y,p.z-z*flat/16,p);}return;}
   float x0=x,z0=z;
   // A plate goes with the cloth right under it and is lifted off again at the end, so it lies on the lap as it lay on the skirt.
   float px0=0,pz0=0;if(metal){float q=(float)sqrt(x*x+z*z)+1e-4f,s=min(PLATE,.4f*q);px0=x/q*s;pz0=z/q*s;x-=px0;z-=pz0;}
   // In a side saddle and on a chair a long narrow skirt stays round both legs. Wide cloth is gathered to them, and what trails falls from the hem.
   float seat=0,fall=0,stream=0,jx=0,jy=0,jz=0;if(lining){jx=face[at];jy=face[at+1];jz=face[at+2];}
   if(longCloth&&gait!=null&&gait.live){
    stream=gait.stream;seat=min(1,gait.side+gait.ride+gait.chair+stream);boolean flows=stream>0&&shape!=null&&shape.trained&&z>0&&y>waist+.6f;
    if(flows){
     // In water and in the air the train streams along the legs instead of standing off behind them.
     float on=stream*ease(z/2.5f)*ease((y-waist-.6f)/3);shape.stream(y,z,flow);y+=(flow[0]-y)*on;z+=(flow[1]-z)*on;
     float c=(float)cos(flow[2]*on),s=(float)sin(flow[2]*on),a=ny*c+nz*s;nz=nz*c-ny*s;ny=a;a=jy*c+jz*s;jz=jz*c-jy*s;jy=a;
    }
    if(seat>0){
     float q=(float)sqrt(x*x+z*z)+1e-4f,free=2.4f+(.10f+.07f*stream)*(y-waist),far=q>free?free+1.9f*(1-(float)exp((free-q)/(z>0&&y>18?4.2f:3.4f))):q,f=mix(1,far/q,seat*ease((y-waist-2.2f*stream)/(2+4*stream)));
     fall=flows?0:(seat-min(seat,gait.ride))*max(0,z-5.2f)*ease((y-17)/5);x*=f;z*=f;
    }
   }
   // Only what hangs from the bodice was lifted with it by the heels. A long gown is cut for that height, so its hem comes along.
   in.transformPosition(p);float gx=p.x*16,gy=p.y*16-loose*lifted,gz=p.z*16;gx-=px0;gz-=pz0;if(flat!=0){gx-=x0*flat;gz-=z0*flat;}
   float c=clamp(x,-build.out,build.out),ex=x-c,d=(float)sqrt(ex*ex+z*z)+1e-4f,r=girth(y),hang=0,lead=0;
   if(brief>0){
    // Which side of the skirt the thighs go to: forward on a chair, to her left in a side saddle.
    float tx=limbs[0][1]+limbs[1][1],tz=limbs[0][7]+limbs[1][7],to=(ex*tx+z*tz)/(float)sqrt(tx*tx+tz*tz+1e-3f)/d;hang=ease(-to*1.6f);lead=ease(to*1.6f);
    float near=r+.55f,f=mix(1,d>near?(near+.95f*(1-(float)exp((near-d)/3f)))/d:1,brief*ease((y-waist)/2.4f)*(1-hang));ex*=f;z*=f;d*=f;}
   float part=.5f+.5f*c/build.out;
   // In front, where the knee comes up, layers that lie close together go with the leg by the same measure. Otherwise the outer one lags and the inner one comes through.
   // The lining is measured as if it lay on the cloth itself, for the same reason, and wherever both only half follow it keeps a little further away.
   boolean inside=lining||nx*ex+nz*z<-.2f*d;float ahead=ease(-z/d*1.6f),bent=part*max(0,1-limbs[0][4])+(1-part)*max(0,1-limbs[1][4]),both=ahead*ease(2.4f*min(1-limbs[0][4],1-limbs[1][4])),
    // With both knees up the front lies on the thighs, however many layers it has.
    k=ease((y-waist)/2.2f)*(1-ease((d+(lining?.08f:0)-r-.9f-1.5f*ahead-1.8f*both)/(3.4f+.8f*ahead+1.8f*both)));if(y>build.knee)k*=1-.30f*ease((y-build.knee)/5);
   // Who sits has the cloth lying under and behind the legs.
   if(longCloth&&gait!=null&&gait.live){if(seat>0)k+=(ease((y-waist)/2.2f)-k)*seat;}
   if(brief>0){k+=(ease((y-waist)/2.2f)*(1-hang)-k)*brief;float air=1.1f*brief*hang*ease((y-waist-.6f)/1.6f);gx+=x/((float)sqrt(x*x+z*z)+1e-4f)*air;gz+=z/((float)sqrt(x*x+z*z)+1e-4f)*air;}
   // Behind a leg that steps forward the cloth hangs down. It is not drawn in under the hip.
   if(z>0&&seat<1&&brief<1)k*=1-.8f*(1-seat)*ease(z/d*1.3f)*(part*ease(-1.7f*limbs[0][7])+(1-part)*ease(-1.7f*limbs[1][7]));
   float ox=ex/d,oz=z/d,hip=1-ease((y-waist-.3f)/(2.5f+1.5f*ahead)),t=y-build.knee+1,u=t<=0?0:t<2?t*t/4:t-1,low=ease(u/2.4f),v=y-u-build.hip+1.5f*brief*lead*ease((y-waist)/4);
   float sx=0,sy=0,sz=0,qx=0,qy=0,qz=0,wx=0,wy=0,wz=0,ix=0,iy=0,iz=0;
   for(int i=0;i<2;i++){
    float w=i==0?part:1-part;if(w<=0)continue;float[] a=limbs[i];int s=i==0?1:-1;
    if(hip>0){
     hips.transformPosition((ex+s*build.out)/16,y/16,z/16,joint);sx+=w*hip*joint.x*16;sy+=w*hip*joint.y*16;sz+=w*hip*joint.z*16;
     hips.transformDirection(nx,ny,nz,joint);qx+=w*hip*joint.x;qy+=w*hip*joint.y;qz+=w*hip*joint.z;if(lining){hips.transformDirection(jx,jy,jz,joint);ix+=w*hip*joint.x;iy+=w*hip*joint.y;iz+=w*hip*joint.z;}hips.transformDirection(ox,0,oz,joint);wx+=w*hip*joint.x;wy+=w*hip*joint.y;wz+=w*hip*joint.z;}
    float h=w*(1-hip);if(h<=0)continue;
    // Down the thigh, then below the knee more down than along the shin. No hem goes through the floor.
    float X=a[0]*ex+a[2]*z,Y=a[3]*ex+a[5]*z,Z=a[6]*ex+a[8]*z,D=u*(.42f*a[16]+.58f),room=23.85f-a[22],full=(23.85f-build.knee)*(.42f*a[16]+.58f);if(full>room)D*=mix(max(.2f,room/full),1,stream);
    sx+=h*(a[9]+a[1]*v+mix(X,ex,low)+.42f*a[13]*u);sy+=h*(a[10]+a[4]*v+mix(Y,0,low)+D);sz+=h*(a[11]+a[7]*v+mix(Z,z,low)+.42f*a[19]*u);
    qx+=h*mix(a[0]*nx+a[1]*ny+a[2]*nz,nx,low);qy+=h*mix(a[3]*nx+a[4]*ny+a[5]*nz,ny,low);qz+=h*mix(a[6]*nx+a[7]*ny+a[8]*nz,nz,low);
    if(lining){ix+=h*mix(a[0]*jx+a[1]*jy+a[2]*jz,jx,low);iy+=h*mix(a[3]*jx+a[4]*jy+a[5]*jz,jy,low);iz+=h*mix(a[6]*jx+a[7]*jy+a[8]*jz,jz,low);}
    wx+=h*mix(a[0]*ox+a[2]*oz,ox,low);wy+=h*mix(a[3]*ox+a[5]*oz,0,low);wz+=h*mix(a[6]*ox+a[8]*oz,oz,low);
   }
   gx+=(sx-gx)*k;gy+=(sy-gy)*k;gz+=(sz-gz)*k;
   // Beside a saddle the short hem of a figure with longer thighs hangs down over her hip.
   if(brief>0&&build.up>0){float down=.75f*build.up*hang*brief*min(1,gait.side)*ease((y-waist-.8f)/2.6f);gy+=down;gx-=.22f*down*ex/d;gz-=.22f*down*z/d;}
   float l=1/(float)sqrt(wx*wx+wy*wy+wz*wz+1e-9f);wx*=l;wy*=l;wz*=l;
   // The inside of the cloth stays well under the outside where a knee stretches both.
   // On a long skirt it sinks towards the leg as hip and knee bend, for its wide meshes would bridge the hollows of the cloth.
   float under=inside?.42f:0;if(inside&&!lining&&stream>0){float a=.14f*stream*k;gx-=wx*a;gy-=wy*a;gz-=wz*a;}
   // It gives way along its own face: over a bent hip that is down rather than forward.
   if(lining){ix=jx+(ix-jx)*k;iy=jy+(iy-jy)*k;iz=jz+(iz-jz)*k;float e=1/(float)sqrt(ix*ix+iy*iy+iz*iz+1e-9f);ix*=e;iy*=e;iz*=e;float half=1.1f*k*(1-k)*(1-ease((y-21.5f)/1.8f));gx+=ix*half;gy+=iy*half;gz+=iz*half;}
   if(lining&&longCloth){
    float near=ease((y-waist-.2f)/1.2f)*(1-ease((d-r-3.4f)/4.6f)),sink=min(1.9f,4.2f*bent)*max(k,near)*(1-ease((y-18.6f)/3.4f));if(stream>0)sink=max(sink,.70f*stream*ease((y-waist-.1f)/.8f));gx+=ix*sink;gy+=iy*sink;gz+=iz*sink;under+=sink;
   }
   for(int i=0;i<2;i++){
    float[] a=limbs[i];int s=i==0?1:-1;float rx=x-s*build.out,rest=(float)sqrt(rx*rx+z*z);
    for(int b=0,rods=stream>0&&gait.heels>.1f?4:3;b<rods;b++){
     // Thigh, shin and foot as rods, and the heel as well when the feet are stretched. The wide meshes of a lining would bulge round the toe, and nobody sees the shoe behind it.
     if(lining&&b>=2)continue;
     int o=min(b,2)*12;float ax=a[9+o],ay=a[10+o],az=a[11+o],bx,by,bz,y0=b==0?build.hip:b==1?build.knee:build.ankle,y1=b==0?build.knee:b==1?build.ankle:23;
     if(b<2){bx=a[21+b*12]-ax;by=a[22+b*12]-ay;bz=a[23+b*12]-az;}else if(b==3){float e=1.9f+gait.heels;bx=a[25]*e+a[26]*.6f;by=a[28]*e+a[29]*.6f;bz=a[31]*e+a[32]*.6f;}else{float e=1+gait.heels;bx=a[25]*e-a[26]*2.3f;by=a[28]*e-a[29]*2.3f;bz=a[31]*e-a[32]*2.3f;}
     float m=((gx-ax)*bx+(gy-ay)*by+(gz-az)*bz)/(bx*bx+by*by+bz*bz);if(m<-.35f||m>1.35f)continue;m=clamp(m,0,1);
     float R=b==2?.92f:b==3?.45f:girth(mix(y0,y1,m))+(trousers?.9f:0),need=R+.11f;need=rest<need?max(rest,R*.7f):need+(rest-need<.6f?rest-need:min(1.5f,.6f+.38f*(rest-need-.6f)));need=max(inside?.15f*R:R*.6f,need-under);
     // Off a raised thigh the way out is up, however the cloth faced at the hip.
     float ux=wx,uy=wy,uz=wz,turn=b==0?ease((1-a[4])*2.5f):0;if(turn>0){ux+=(a[0]*ox+a[2]*oz-ux)*turn;uy+=(a[3]*ox+a[5]*oz-uy)*turn;uz+=(a[6]*ox+a[8]*oz-uz)*turn;float e=1/(float)sqrt(ux*ux+uy*uy+uz*uz+1e-9f);ux*=e;uy*=e;uz*=e;}
     float dx=gx-ax-m*bx,dy=gy-ay-m*by,dz=gz-az-m*bz,out=dx*ux+dy*uy+dz*uz,off=dx*dx+dy*dy+dz*dz-out*out;
     if(off>=need*need)continue;float to=(float)sqrt(need*need-off)-(out<0?out*ease((1-off/(need*need))*1.2f):out);if(to<=0)continue;
     // Far behind the leg this is the other side of the skirt.
     to*=1-ease((to-need*2.2f)/(need*2.8f));gx+=ux*to;gy+=uy*to;gz+=uz*to;if(turn>.3f&&metal){wx=ux;wy=uy;wz=uz;}
    }
   }
   if(metal){float a=k*(PLATE+.10f+.10f*seat);gx+=px0*(1-k)+wx*a;gy+=wy*a;gz+=pz0*(1-k)+wz*a;}
   // Over a bent leg a short skirt keeps its distance from what is worn under it, and every layer above it from the next one.
   if(!metal&&!pants&&lined+tier>0){float a=k*ease(bent*3.5f)*(.7f*lined+CROUCH*tier);gx+=wx*a;gy+=wy*a;gz+=wz*a;}
   // On flat shoes a gown cut for heels is taken up along its whole length, so the train keeps its thickness.
   if(shoeless!=0&&seat<=0)gy-=shoeless*ease((y-waist)/13.2f);
   if(stream>0){
    // In water and in the air it follows the feet, and a slow wave runs through it.
    gy+=fall;float wave=.05f*max(fall,min(20,y-24))+.02f*min(12,max(0,y-14));gx+=stream*wave*(float)sin(gait.time*.19f-(gy)*.30f);gz+=stream*wave*(float)cos(gait.time*.23f-(gy)*.26f);
   }else if(fall>0){float on=gait.chair>0?3*(1-(float)exp(-fall/3)):fall;gy+=.66f*on;gz+=.30f*on;}
   else if(seat<=0){float floor=(lining?23.985f:23.90f)-(gait==null?0:gait.sunk);if(gy>floor)gy=floor;}
   base.transformPosition(gx/16,gy/16,gz/16,p);normal.transform(qx,qy,qz,other);if(other.lengthSquared()>1e-6f){other.normalize();n.x+=(other.x-n.x)*k;n.y+=(other.y-n.y)*k;n.z+=(other.z-n.z)*k;}n.normalize();
  }
  // Java never compiles a method of more than 8000 bytes of bytecode, and an interpreted loop over all points takes thirty milliseconds.
  // What is long has a method of its own, and the build checks the length of all of them.
  private int held=-9;private float[] heart=new float[3];private float[] turn=new float[9],spot=new float[3];
  /** Where a small piece goes as a whole: its middle, and how it turns with the cloth under it. */
  private void grasp(Mesh mesh,int id){
   held=id;float x=mesh.hearts[id*3],y=mesh.hearts[id*3+1],z=mesh.hearts[id*3+2],r=(float)sqrt(x*x+z*z)+1e-3f,ux=x/r,uz=z/r,e=.5f;
   heart[0]=x;heart[1]=y;heart[2]=z;trim=true;inward=under=inlaid=false;drape(x,y,z);float ox=fx,oy=fy,oz=fz;spot[0]=ox;spot[1]=oy;spot[2]=oz;
   // Along the cloth: once round her, once down the slope of the skirt.
   float slope=shape==null?0:clamp((shape.hug(uz,y+1.5f)-shape.hug(uz,y-1))/2.5f,0,1.6f),l=1/(float)sqrt(1+slope*slope),dx=ux*slope*l,dy=l,dz=uz*slope*l,tx=uz,tz=-ux;
   drape(x+tx*e,y,z+tz*e);float ax=fx-ox,ay=fy-oy,az=fz-oz;drape(x+dx*e,y+dy*e,z+dz*e);float bx=fx-ox,by=fy-oy,bz=fz-oz;
   float n=1/(float)sqrt(ax*ax+ay*ay+az*az+1e-9f);ax*=n;ay*=n;az*=n;float c=ax*bx+ay*by+az*bz;bx-=c*ax;by-=c*ay;bz-=c*az;n=1/(float)sqrt(bx*bx+by*by+bz*bz+1e-9f);bx*=n;by*=n;bz*=n;
   float cx=ay*bz-az*by,cy=az*bx-ax*bz,cz=ax*by-ay*bx,qx=-tz*dy,qy=tz*dx-tx*dz,qz=tx*dy;
   turn[0]=ax*tx+bx*dx+cx*qx;turn[1]=bx*dy+cx*qy;turn[2]=ax*tz+bx*dz+cx*qz;
   turn[3]=ay*tx+by*dx+cy*qx;turn[4]=by*dy+cy*qy;turn[5]=ay*tz+by*dz+cy*qz;
   turn[6]=az*tx+bz*dx+cz*qx;turn[7]=bz*dy+cz*qy;turn[8]=az*tz+bz*dz+cz*qz;
  }
  private void whole(Mesh mesh,float[] v,int j,int id,Matrix4f mat,Matrix3f nm,Matrix4f baseMat,Matrix3f baseNormal){
   if(id!=held)grasp(mesh,id);
   float[] q=turn;float x=v[j]*16-heart[0],y=v[j+1]*16-heart[1],z=v[j+2]*16-heart[2],k=ease((heart[1]-10.2f+build.up)/2.4f),a=v[j+5],b=v[j+6],c=v[j+7];
   float X=(spot[0]+q[0]*x+q[1]*y+q[2]*z)/16,Y=(spot[1]+q[3]*x+q[4]*y+q[5]*z)/16,Z=(spot[2]+q[6]*x+q[7]*y+q[8]*z)/16;
   mat.transformPosition(X,Y-risen()/16,Z,p);baseMat.transformPosition(X,Y,Z,other);p.lerp(other,k);
   float A=q[0]*a+q[1]*b+q[2]*c,B=q[3]*a+q[4]*b+q[5]*c,C=q[6]*a+q[7]*b+q[8]*c;nm.transform(A,B,C,n);baseNormal.transform(A,B,C,other);n.lerp(other,k);n.normalize();
  }
  /** What Mesh.cord() says about the mesh that is being posed. */
  private float[] cords;
  private float[] stone=new float[8],stead=new float[16],bent=new float[6],bowed=new float[0];
  /** How a standing collar leans in this pose, or null. */
  private Ruff ruff;
  /** A stone, a flower or a bow on a skirt that lies round the legs. It would be drawn out where the cloth stretches over hip and knee, so it goes as a whole. */
  private void stone(Mesh mesh,float[] v,int i,int j,int id,Matrix4f mat,Matrix3f nm,Matrix4f baseMat,Matrix3f baseNormal,Matrix4f ground,BitSet lining){
   float[] q=stead,s=stone;
   if(id!=held){
    held=id;float x=mesh.hearts[id*3],y=mesh.hearts[id*3+1],z=mesh.hearts[id*3+2],r=(float)sqrt(x*x+z*z)+1e-3f,ux=x/r,uz=z/r,e=.5f;
    float slope=shape==null?0:clamp((shape.hug(uz,y+1.5f)-shape.hug(uz,y-1))/2.5f,0,1.6f),l=1/(float)sqrt(1+slope*slope),dx=ux*slope*l,dy=l,dz=uz*slope*l,tx=uz,tz=-ux;
    // Three places on the cloth: its middle, a step round her and a step down the skirt.
    s[5]=ux*l;s[6]=-slope*l;s[7]=uz*l;
    for(int k=0;k<3;k++){
     s[0]=(x+(k==1?tx*e:k==2?dx*e:0))/16;s[1]=(y+(k==2?dy*e:0))/16;s[2]=(z+(k==1?tz*e:k==2?dz*e:0))/16;draped(mesh,s,i,0,mat,nm,baseMat,baseNormal,ground,lining,null,null,0);
     if(k==0){q[0]=p.x;q[1]=p.y;q[2]=p.z;}else{int o=3*k;q[o]=p.x-q[0];q[o+1]=p.y-q[1];q[o+2]=p.z-q[2];}
    }
    baseMat.transformDirection(0,1/16f,0,other);float size=other.length();
    float a=1/(float)sqrt(q[3]*q[3]+q[4]*q[4]+q[5]*q[5]+1e-12f),ax=q[3]*a,ay=q[4]*a,az=q[5]*a,bx=q[6],by=q[7],bz=q[8],c=ax*bx+ay*by+az*bz;bx-=c*ax;by-=c*ay;bz-=c*az;a=1/(float)sqrt(bx*bx+by*by+bz*bz+1e-12f);bx*=a;by*=a;bz*=a;
    float cx=ay*bz-az*by,cy=az*bx-ax*bz,cz=ax*by-ay*bx,qx=-tz*dy,qy=tz*dx-tx*dz,qz=tx*dy;
    q[3]=ax*tx+bx*dx+cx*qx;q[4]=bx*dy+cx*qy;q[5]=ax*tz+bx*dz+cx*qz;q[6]=ay*tx+by*dx+cy*qx;q[7]=by*dy+cy*qy;q[8]=ay*tz+by*dz+cy*qz;q[9]=az*tx+bz*dx+cz*qx;q[10]=bz*dy+cz*qy;q[11]=az*tz+bz*dz+cz*qz;q[12]=size;
   }
   float x=(v[j]*16-mesh.hearts[id*3])*q[12],y=(v[j+1]*16-mesh.hearts[id*3+1])*q[12],z=(v[j+2]*16-mesh.hearts[id*3+2])*q[12],a=v[j+5],b=v[j+6],c=v[j+7];
   p.set(q[0]+q[3]*x+q[4]*y+q[5]*z,q[1]+q[6]*x+q[7]*y+q[8]*z,q[2]+q[9]*x+q[10]*y+q[11]*z);n.set(q[3]*a+q[4]*b+q[5]*c,q[6]*a+q[7]*b+q[8]*c,q[9]*a+q[10]*b+q[11]*c);n.normalize();
  }
  /** One point of cloth that lies on a seat or a horse, or streams in water and air. */
  private void draped(Mesh mesh,float[] v,int i,int j,Matrix4f mat,Matrix3f nm,Matrix4f baseMat,Matrix3f baseNormal,Matrix4f ground,BitSet lining,BitSet swag,BitSet trims,float lapped){
   float x=v[j],y=v[j+1],z=v[j+2];
   float e=.35f,ax=v[j+5],ay=v[j+6],az=v[j+7],h=cords!=null&&v!=stone?cords[i]:0;if(h>0){x-=ax*h/16;y-=ay*h/16;z-=az*h/16;}
   under=swag!=null&&swag.get(i);trim=trims!=null&&trims.get(i);inward=h<=0&&!metal&&!sheer&&ax*x+az*z<-.15f*(float)sqrt(x*x+z*z);inlaid=sheer&&gait.side>0&&ax*x+az*z<-.15f*(float)sqrt(x*x+z*z);tucked=facing!=null&&facing.get(i)&&!inward;drape(x*16,y*16,z*16);float ox=fx,oy=fy,oz=fz;boolean whole=lapped>=1;if(!whole)drape(x*16+e*ax,y*16+e*ay,z*16+e*az);
   float bx=fx-ox,by=fy-oy,bz=fz-oz,bl=1/(float)sqrt(bx*bx+by*by+bz*bz+1e-9f),k=ease((y*16-10.2f+build.up)/2.4f);
   if(lapped>0){
    // Cloth on a lap lies so close that a step out of it mostly leads along it. There two steps along the cloth tell where it faces.
    boolean flat=abs(ay)<.8f;float ux=flat?-az:0,uy=flat?0:az,uz=flat?ax:-ay,ul=e/(float)sqrt(ux*ux+uy*uy+uz*uz+1e-9f);ux*=ul;uy*=ul;uz*=ul;float wx=(ay*uz-az*uy),wy=(az*ux-ax*uz),wz=(ax*uy-ay*ux);
    drape(x*16+ux,y*16+uy,z*16+uz);float cx=fx-ox,cy=fy-oy,cz=fz-oz;
    drape(x*16+wx,y*16+wy,z*16+wz);float dx=fx-ox,dy=fy-oy,dz=fz-oz;
    float mx=cy*dz-cz*dy,my=cz*dx-cx*dz,mz=cx*dy-cy*dx,ml=mx*mx+my*my+mz*mz;
    if(whole&&ml<=1e-8f){drape(x*16+e*ax,y*16+e*ay,z*16+e*az);bx=fx-ox;by=fy-oy;bz=fz-oz;bl=1/(float)sqrt(bx*bx+by*by+bz*bz+1e-9f);}
    if(ml>1e-8f){ml=1/(float)sqrt(ml);bx=mix(bx*bl,mx*ml,lapped);by=mix(by*bl,my*ml,lapped);bz=mix(bz*bl,mz*ml,lapped);bl=1/(float)sqrt(bx*bx+by*by+bz*bz+1e-9f);}
    // Pressed flat, the two sides of a ribbon would change places. The inner one goes a little way towards where it faces.
    if(h<=0&&!metal&&!sheer&&ax*x+az*z<0){float in=.16f*lapped*k*bl;ox+=bx*in;oy+=by*in;oz+=bz*in;}
   }
   if(h>0){ox+=bx*bl*h;oy+=by*bl*h;oz+=bz*bl*h;}else if(gait.stream>0&&!sheer&&ax*x+az*z<0){float in=.22f*gait.stream*k*bl;ox+=bx*in;oy+=by*in-(shy?.5f:0)*gait.stream*k*ease((y*16-20.5f)/2.5f);oz+=bz*in;}
   mat.transformPosition(ox/16,(oy-risen())/16,oz/16,p);baseMat.transformPosition(ox/16,oy/16,oz/16,other);p.x+=(other.x-p.x)*k;p.y+=(other.y-p.y)*k;p.z+=(other.z-p.z)*k;
   nm.transform(bx*bl,by*bl,bz*bl,n);baseNormal.transform(bx*bl,by*bl,bz*bl,other);n.x+=(other.x-n.x)*k;n.y+=(other.y-n.y)*k;n.z+=(other.z-n.z)*k;float nl=n.x*n.x+n.y*n.y+n.z*n.z;if(nl<1e-6f)nm.transform(ax,ay,az,n);n.normalize();
   if(ground!=null)follow(lining.get(i)?mesh.face:null,i*3,ease((y*16-10.2f+build.up)/2.4f),x*16,y*16,z*16,ax,ay,az,ground,baseMat,baseNormal);
  }
  /** One point of an arm between the pose of the game and that of the figure, and the end of a ribbon at the wrist. */
  private void sleeve(int slot,Wardrobe.Part custom,float x,float y,float z,float nX,float nY,float nZ,float w,float inset,float ribbonLength,Matrix4f baseMat,Matrix3f baseNormal){
   int side=slot==3?1:-1;
   float blend=amount;
   float nx=nX,ny=nY,nz=nZ;
   if(soft>0&&blend<1&&relax[slot-3]){
    float h=max(0,y-.1f);
    baseMat.transformPosition(x-inset+side*h*.041f,y-h*.034f,z-h*(.13f+.015f*(float)sin(fanTime*.09f)),other);
    float scale=.48f;
    p.x+=(other.x-p.x)*scale;p.y+=(other.y-p.y)*scale;p.z+=(other.z-p.z)*scale;
    baseNormal.transform(nx,ny,nz,other);
    n.x+=(other.x-n.x)*scale;n.y+=(other.y-n.y)*scale;n.z+=(other.z-n.z)*scale;
   }
   if(blend>0){
    armVertex(x*16-side*build.axis,y*16,z*16,nx,ny,nz,w,baseMat,baseNormal);
    p.x+=(armPoint.x-p.x)*blend;p.y+=(armPoint.y-p.y)*blend;p.z+=(armPoint.z-p.z)*blend;
    n.x+=(armNormal.x-n.x)*blend;n.y+=(armNormal.y-n.y)*blend;n.z+=(armNormal.z-n.z)*blend;
   }
   if(ribbonLength>0){
    float k=ribbonLength*2.45f;
    float flutter=.09f*(float)sin(fanTime*.146f+k*3.1f)+.06f*walk;
    float outward=side*(.36f+.115f*k+flutter)+custom.shift*.38f;
    float lag=custom.depth*.81f-.12f-.18f*blend-.14f*k;
    float dy=ribbonLength/(float)sqrt(1+outward*outward+lag*lag);
    baseNormal.transform(outward*dy,dy,lag*dy,other);
    p.x+=other.x;p.y+=other.y;p.z+=other.z;
   }
  }
  /** One point of a cape between the torso and the upper arm below it. */
  private void cape(Wardrobe.Part custom,float[] v,int j,float x,float y,float z,float w,Matrix4f baseMat,Matrix3f baseNormal){
   // Pin the neckline to the torso. Ease the drape onto the active upper arm
   // using the four sleeve samples collected after the fan and sprint poses.
   // Behind, the free lower edge takes a longer way from the back to the arm. Over the short one of the shoulder it broke off in a step.
   float wide=2f*ease((z*16-.6f)/2.2f)*ease((y*16-3.5f)/5),bind=ease((abs(x)*16-(3.2f-wide)*build.broad)/((2.58f+1.3f*wide)*build.broad));if(custom.hangs)bind*=1-.94f*ease((y*16-3.6f)/7);
   float side=x<0?-1:1;
   Vector3f[] a=anchors[x<0?1:0];
   float ax=x*16-side*build.axis,ay=y*16-4.95f,az=z*16;
   // How far the elbow is in front decides how much of a long cape it leaves behind.
   if(custom.flows)bind*=1-.75f*ease(-(a[0].z+3*a[2].z)*6)*ease((az+1.2f)/3.4f)*ease((y*16-.8f)/3.2f);
   baseMat.transformPosition(x,y,z,other);
   p.x=mix(p.x,other.x+a[0].x+ax*a[1].x+ay*a[2].x+az*a[3].x,bind);
   p.y=mix(p.y,other.y+a[0].y+ax*a[1].y+ay*a[2].y+az*a[3].y,bind);
   p.z=mix(p.z,other.z+a[0].z+ax*a[1].z+ay*a[2].z+az*a[3].z,bind);
   float nx=v[j+5],ny=v[j+6],nz=v[j+7];
   baseNormal.transform(nx,ny,nz,other);
   n.x=mix(n.x,other.x+16*(nx*a[1].x+ny*a[2].x+nz*a[3].x),bind);
   n.y=mix(n.y,other.y+16*(nx*a[1].y+ny*a[2].y+nz*a[3].y),bind);
   n.z=mix(n.z,other.z+16*(nx*a[1].z+ny*a[2].z+nz*a[3].z),bind);
   float swing=w*(1-.63f*bind);
   baseNormal.transform(swing*(custom.shift*.12f+wind*.085f),
      -swing*(abs(custom.depth)*.04f+step*.09f),swing*(.093f*custom.depth+.052f*walk),other);
   p.x+=other.x;p.y+=other.y;p.z+=other.z;
   if(custom.hangs&&x>0&&gait!=null&&gait.live&&gait.side>0)laid(y*16,z*16,baseMat);
  }
  /** Beside a horse the gown lies on her lap where a long sleeve would hang. The sleeve bends there and lies back over the gown, its back upwards. */
  private void laid(float y,float z,Matrix4f baseMat){
   float u=y-9.4f+.7f*Gait.Shape.of(Avatar.at).crest,c=1.6f,e=u<=-c?0:u>=c?u:(u+c)*(u+c)/(4*c);if(e<=0)return;
   float far=max(0,e-3),fall=.62f*far*far/(far+3),turn=ease(e/3)*gait.side,bend=1.4f*turn-.5f*ease(far/6)*gait.side,sin=(float)sin(bend),cos=(float)cos(bend),ny=n.y,nz=n.z;
   baseMat.transformDirection(other.set(-.86f*(e-.5f*far)*gait.side/16,-((.80f*e-fall)*gait.side+.35f*(z+2.5f)*turn)/16,(.70f*e-.3f*fall)*gait.side/16));p.add(other);
   n.y=ny*cos-nz*sin;n.z=ny*sin+nz*cos;
  }
  /**
   * The points a panel is posed from. Beside a standing collar the collar and the hair of the head are bent first, into a copy.
   * This stays out of pose: a way that was never taken before makes Java throw the compiled method away, and every garment then stuttered for fifteen frames.
   */
  private float[] source(int slot,Mesh mesh,Wardrobe.Part custom){
   float[] v=!woven?mesh.v:mesh.cut.v;if(!bends(slot,custom))return v;
   boolean stands=custom.stands;
   int a=from*8,e=min(v.length,min(to,mesh.weight.length)*8);if(bowed.length<v.length)bowed=new float[v.length];
   System.arraycopy(v,a,bowed,a,e-a);for(int j=a;j<e;j+=8)if(stands)bow(j);else nape(j);
   return bowed;
  }
  private boolean bends(int slot,Wardrobe.Part custom){return ruff!=null&&custom!=null&&(custom.stands||slot==1&&custom.component.equals("hair"));}
  private void bow(int j){float[] a=bent,o=bowed;a[0]=o[j];a[1]=o[j+1];a[2]=o[j+2];a[3]=o[j+5];a[4]=o[j+6];a[5]=o[j+7];ruff.lean(a);o[j]=a[0];o[j+1]=a[1];o[j+2]=a[2];o[j+5]=a[3];o[j+6]=a[4];o[j+7]=a[5];}
  private void nape(int j){bowed[j+1]=ruff.nape(bowed[j],bowed[j+1],bowed[j+2]);}
  // The work on one point, in pieces. Java makes each of them fast by itself. When a look needs a branch for the first time, Java starts over with that piece only:
  // as one method this took two seconds, and every frame in between was several times slower.
  private float sx,sy,sz,sw,snx,sny,snz,ribbon,ox,oy_,oz_,kTrail,kTrain,kMid,kHem,kTop,kLateral,kSide;
  /** Changes of shape before the point is placed: first person, a closed hand, visors, cuffs, crouched locks and gathered cloth. */
  private void shaped(Mesh mesh,Wardrobe.Part custom,int slot,float[] v,int i,int j,float x,float y,float z,float w,float close,float hinge,float hingeC,float hingeUp,boolean fittedCap){
   float ribbonLength=0,nX=v[j+5],nY=v[j+6],nZ=v[j+7];
    if(slim){
     // Seen along the arm, a full sleeve would hide the hand. Only the cloth that stands off the arm is drawn in.
     float cx=slot==3?5.95f/16:-5.95f/16,far=(float)Math.sqrt((x-cx)*(x-cx)+z*z),near=1.75f/16;
     if(far>near){float k=(near+(far-near)*.42f)/far;x=cx+(x-cx)*k;z*=k;}
    }
    if(block&&(custom==null||mesh!=custom.fist)&&y>3/16f&&y<11.4f/16){
     // Before the camera the arm is the plain block of the game. Every layer keeps its distance from the skin.
     float cx=slot==3?5.95f/16:-5.95f/16,a=(x-cx)*16,b=z*16,far=(float)sqrt(a*a+b*b);
     if(far>.05f&&far<2.6f){
      float yy=y*16,bare=yy<7.3f?mix(1.06f,.97f,ease((yy-4)/3.3f)):yy<9.4f?mix(.97f,.76f,(yy-7.3f)/2.1f):.73f,u=abs(a/far)/1.05f,q=abs(b/far)/1.19f;u*=u*u*u*u;q*=q*q*q*q;
      float box=1/(float)pow(u+q,.2),to=box-.02f+max(-.1f,far-bare),k=1+(to/far-1)*ease((yy-3)/2.5f)*(1-ease((far-1.7f)/.9f));x=cx+(x-cx)*k;z*=k;}
    }
    if(close>0){float[] h=mesh.hold;x+=(h[j]-x)*close;y+=(h[j+1]-y)*close;z+=(h[j+2]-z)*close;nX+=(h[j+5]-nX)*close;nY+=(h[j+6]-nY)*close;nZ+=(h[j+7]-nZ)*close;}
    if(hinge!=0){
     // A visor swings up round the temples and lifts a little, so it clears the skull.
     float a=y+4.6f/16,b=z-.2f/16,k=1+.045f*hingeUp;y=k*(a*hingeC+b*hinge)-4.6f/16;z=k*(b*hingeC-a*hinge)+.2f/16;x*=1+.03f*hingeUp;
     float c=nY*hingeC+nZ*hinge;nZ=nZ*hingeC-nY*hinge;nY=c;
    }
    if(custom!=null&&custom.streamer){
     // Evaluate each hanging strip at its wrist, then let gravity act in body space.
     ribbonLength=max(0,y-build.arm(9.78f)/16);y-=ribbonLength;
    }
    if(custom!=null&&custom.wrap){
     float s=bind(),c=(slot==3?build.axis:-build.axis)/16;
     x=c+(x-c)*s;z*=s;
    }
    if(fittedCap){
     float tuck=ease((z*16+3.7f)/1.95f)*ease((-16*y-1.8f)/2.7f);
     x*=1-.092f*tuck;
     y+=.033f*tuck;
    }
    // In a crouch, keep the locks head-bound through the jaw.
    if(custom==null&&slot==6&&shoulderDrop>0)w=ease((16*y-.12f)/5.55f);
    if(slot==5&&Events.wearingGrand()&&z>0){
     // Tuck the lining under the hip pleats, keeping the hair and waist untouched.
     z*=1-.415f*ease(z/.184f)*ease((y-.565f)/.127f)*ease((1.115f-y)/.158f);
    }
    if(!furOn()&&mesh.gather!=null&&(grips[0]>0||grips[1]>0)){
     int a=i*6;float[] g=mesh.gather;
     float grip=mix(grips[1],grips[0],g[a+3])*(Events.crimson?.84f:1f);
     float sign=x<0?-1:1;
     x+=sign*grip*g[a]/16;
     y-=grip*(g[a+1]+g[a+4]*walk*sign*4)/16;
     z-=grip*g[a+2]/16;
    }
   sx=x;sy=y;sz=z;sw=w;snx=nX;sny=nY;snz=nZ;ribbon=ribbonLength;
  }
  /** A point of the skirt. */
  private void skirted(Mesh mesh,float[] v,Wardrobe.Part custom,int slot,int i,int j,float x,float y,float z,float w,Matrix3f baseNormal){
   float dx,dy,dz;
   float trail=kTrail,trainLag=kTrain,midTurn=kMid,hemTurn=kHem,topTurn=kTop,lateral=kLateral,sideLag=kSide;
      boolean outer=!Events.crimson&&(slot==8||slot>=14);
      float hold=furOn()?0:mesh.gather[i*6+5]*mix(grips[1],grips[0],mesh.gather[i*6+3]);
      float pull=outer?trail+clamp((swish-trail)*.54f,-.021f,.033f):trail;
      pull*=1-.32f*hold;
      // Keep the moving front lining clear of the stride.
      float front=ease((-z*16-1.5f)/3.4f);
      pull*=1-front*(.19f+.275f*run);
      float theta=(outer?twist+clamp(overturn-twist,-.072f,.072f):twist)+walk*.54f;
      if(Events.wearingGrand()||Events.crimson)theta=walk*.54f-topTurn;
      float flow=mesh.flow[i],edge=mesh.edge[i];
      float turnX=theta*z-.5f*theta*theta*x,turnZ=-theta*x-.5f*theta*theta*z;
      dx=(lateral+walk*(.28f+edge*.6f))*flow+turnX;
      dy=-raise-air*(.74f-.44f*z)-step*(.75f-z)-max(0,pull)*(.17f-.21f*z)-abs(walk)*edge*.46f;
      dz=lean+pull*flow+turnZ+walk*(x*1.65f+edge*.46f);
      // Keep the leading shoe behind the hem, even on the ungathered side.
      // Push the lining and outer edge together so lace trim retains its relief.
      float toe=ease((.38f-abs(x))/.178f)*front;
      dz-=toe*min(.136f,max(0,trail*.42f))*(1-.54f*hold);
      if(outer){dz+=.017f*mesh.edge[i]*abs(pull);dy-=abs(pull-trail)*.42f;}
      
      float tilt=0, yawAmount=theta*w;
      if(Events.wearingGrand()||Events.crimson){
       // At the sides, blend out the hand-gather motion into a pendulum arc.
       // The arc keeps each rear vertex at its original distance from the yoke.
       float rear=ease((z+.23f)/.36f);
       float softness=Events.crimson?.42f:slot==15?1:slot==14?.68f:.20f;
       float follow=Events.crimson?.48f:slot==15?.23f:slot==14?.52f:.86f;
       float drive=mix(trail,trainLag,follow);
       float wave=(billow*edge+flutter*x)*softness;
       if(custom!=null)wave*=custom.flutter;
       float hip=ease((y-.62f)/.33f);
       float thetaRear=clamp(mix(twist,sweepLag,follow)+walk*.18f,-.46f,.46f);
       // Keep the gathered waist fixed. Most of the extra sweep occurs beyond the hips.
       float response=Events.crimson?(Events.crimsonGrand?mix(midTurn,hemTurn,ease((z-.35f)/.83f)):midTurn):slot==15?topTurn:slot==14?midTurn:hemTurn;
       float radial=ease((z-.15f)/.78f);
       float layer=mix(midTurn,response,.49f+.49f*radial);
       float lag=mix(topTurn,layer,.42f+.58f*radial);
       float yaw=(walk*.18f-lag*ease((y-.818f)/.344f))*hip;
       float h=y-.68f,back=z-.282f;
       float pitch=clamp(drive*(.37f+.062f*softness)+wave+.025f*abs(thetaRear),-.049f,.196f)*hip;
       // Taylor rotations normalized to unit length, no trigonometric calls in the vertex loop.
       if(Events.crimson&&Events.crimsonGrand){
        float tail=ease((z-.4f)/.83f);
        pitch*=1-.46f*tail;
        yaw=clamp(yaw,-.43f,.43f);
       }
       float sq=yaw*yaw;
       float sy=yaw*(1-sq*(1f/6-sq/120)),cy=1-sq*(.5f-sq*(1f/24-sq/720));
       float sp=pitch*(1-pitch*pitch/6),cp=1-pitch*pitch*(.5f-pitch*pitch/24);
       float distance=sp*h+cp*back+.282f;
       float shift=mix(lateral,sideLag,follow)*.51f+walk*.15f;
       float tx=cy*x+sy*distance-x+w*(shift+wave*.22f);
       float ty=cp*h-sp*back-h-w*(raise+.72f*air+.48f*step+.11f*max(0,drive)+wave*.32f);
       float tz=cy*distance-sy*x-z+w*lean;
       float inv=1/max(.00001f,w);
       dx=mix(dx,tx*inv,rear);
       dy=mix(dy,ty*inv,rear);
       dz=mix(dz,tz*inv,rear);
       dy=min(dy,(1.484f+(this.close&&longCloth?Wardrobe.current.cut/16+.06f:0)-y)*inv);
       yawAmount=mix(yawAmount,yaw,rear);
       tilt=pitch*rear;
      }
      if(furOn()&&(slot==5||slot==8))skirtPoint(x+w*dx,y+w*dy,z+w*dz);
      if(!Events.wearingGrand()&&!Events.crimson)baseNormal.transform(v[j+5]+theta*v[j+7]*w,v[j+6]-(pull*v[j+7]+lateral*v[j+5])*1.14f*w,v[j+7]-theta*v[j+5]*w,armNormal);
      else baseNormal.transform(v[j+5]+yawAmount*v[j+7],v[j+6]-((pull*v[j+7]+lateral*v[j+5])*1.14f*w*(1-ease((z+.23f)/.36f))+tilt*v[j+7]),v[j+7]-yawAmount*v[j+5]+tilt*v[j+6],armNormal);
   ox=dx;oy_=dy;oz_=dz;
  }
  /** A point of a veil, a cape collar or a sash. */
  private void hanging(Wardrobe.Part custom,int slot,float x,float y,float z,float w){
   float dx,dy,dz;
      // Flexible panels blend out of a fixed head or shoulder anchor into body space.
      float flutter=custom.flutter*(wind+.5f*walk);
      dx=custom.shift*.47f+flutter*(.64f+.32f*y)-z*custom.yaw;
      dy=shoulderDrop/16-.52f*air-.24f*step-.05f*abs(custom.depth);
      dz=custom.depth*.55f+lean*.39f+x*custom.yaw+.27f*flutter;
      // Hip-length waves clear the raised back of the gown in a crouch.
      if(slot==7&&(Wardrobe.current.slim||Wardrobe.current.empress||Wardrobe.current.gala)&&lean>0)dz+=lean*(Wardrobe.current.slim?1.5f:2.6f)*(Fit.on&&Atelier.on?.42f:1)*ease((y-.15f)/.62f);
      if(slot==6){dz=-.015f+.23f*flutter-lean*.43f;dx+=copySign(.018f,x);}
   ox=dx;oy_=dy;oz_=dz;
  }
  /** A point of the locks in front. */
  private void front(float x,float y,float z){
   float dx,dy,dz;
      dx=wind*(.31f+y*.39f);dy=raise*.54f;dz=-.014f+wind*x-lean*.36f;
      if(shoulderDrop>0){
       // Follow the dropped shoulders, then curl gently back along the tilted bodice.
       float fall=ease((16*y-2.15f)/6.75f);
       dy=(shoulderDrop+.86f-.63f*fall)/16;
       dz=wind*x+(-.54f+2.15f*fall)/16;
       dx+=copySign(.021f*(1-.55f*fall),x);
      }
   ox=dx;oy_=dy;oz_=dz;
  }
  /** How much a turned head or water carries the hair across her shoulders, and where both arms are. */
  private float snag;private final Matrix4f[] shoulders={new Matrix4f(),new Matrix4f()},shouldersBack={new Matrix4f(),new Matrix4f()};
  /** A lock at her face that a turned head or water would drag through a shoulder falls in front of the sleeve. */
  private void overShoulders(float[] girth,float h){
   for(int s=0;s<2;s++){
    float axis=s==0?5.95f:-5.95f;other.set(p.x-n.x*h/16,p.y-n.y*h/16,p.z-n.z*h/16);shouldersBack[s].transformPosition(other);
    float x=other.x*16-axis,y=other.y*16,z=other.z*16;if(y<-4||y>11||abs(x)>6||abs(z)>6)continue;
    float at=clamp(y+4,0,girth.length-1.001f);int i=(int)at;float r=girth[i]+(girth[i+1]-girth[i])*(at-i)+h+.12f;if(r<=.2f||abs(x)>=r)continue;
    float d=-(float)sqrt(r*r-x*x)-z;if(d>=0)continue;
    other.set(0,0,d*snag/16);shoulders[s].transformDirection(other);p.add(other);
   }
  }
  /** A point of the hair behind. */
  private void loose(float x,float y,float z,float w){
   float dx,dy,dz;
   float trail=kTrail,trainLag=kTrain,midTurn=kMid,hemTurn=kHem,topTurn=kTop,lateral=kLateral,sideLag=kSide;
      dx=wind*(.58f+y)*(1+.12f*w)+.033f*lateral*w;dy=raise*.56f;dz=drift*(.51f+y)*(1+.11f*w)+.32f*wind*x+lean*.55f;
      if(Events.wearingCurls()){
       float ends=ease((y-.04f)/.73f);
       dx+=ends*(.31f*lateral-.16f*twist+.036f*x*wind);
       dz+=ends*(.25f*trail+.08f*abs(twist)+.12f*lean);
       if(Events.crimson&&Events.crimsonGrand)dz+=.064f*ease((y-.55f)/.31f);
       // The long waves lie outside the raised bustle when the back tilts.
       if(Wardrobe.current!=null&&(Wardrobe.current.paired||Wardrobe.current.gala)&&lean>0)dz+=lean*(Fit.on&&Atelier.on?.6f:1.5f)*ease((y-.15f)/.62f);
       if(Events.crimson&&Events.crimsonStole){
        float sweep=ease((y-.09f)/.33f);
        dz+=sweep*(.045f+.33f*max(0,lean));
        dx-=.035f*x*sweep;
       }
      }
   ox=dx;oy_=dy;oz_=dz;
  }
  /** Bends one panel into its place. The result is left in temp. */
  private void pose(float[] v,int slot,Mesh mesh,Matrix4f mat,Matrix3f nm,Matrix4f baseMat,Matrix3f baseNormal,Wardrobe.Part custom){
   float trail=this.trail,trainLag=this.trainLag,midTurn=this.midTurn,hemTurn=this.hemTurn,topTurn=this.topTurn,lateral=this.lateral,sideLag=this.sideLag;
   if(custom!=null){
    trainLag=trail=custom.depth;topTurn=midTurn=hemTurn=custom.yaw;lateral=sideLag=custom.shift;
   }
   float hingeUp=custom!=null&&custom.hinge?1-visor:0,hinge=(float)sin(1.42f*hingeUp),hingeC=(float)cos(1.42f*hingeUp);
   float close=mesh.hold!=null&&(slot==3||slot==4)?clench[slot-3]:0;
   float[] aside=fence!=null&&!block&&(slot==6||slot==7)?Purse.locks(mesh):null;
   float[] girth=snag>0&&slot==6&&Wardrobe.current!=null?Wardrobe.current.girth():null,locks=girth!=null?mesh.cord():null;
   boolean fittedCap=slot==1&&custom==null&&Wardrobe.current!=null&&Wardrobe.current.winter&&(Wardrobe.state()&Wardrobe.HAT)!=0;
   boolean gown=gait!=null&&gait.live&&(slot==5||slot==8||slot>=13&&slot<=15)&&(gait.front>0||gait.ruffle>0||gait.spread[0]>0||gait.spread[1]>0||gait.train>0||gait.sink>0||gait.puff>0||gait.knee!=0);
   boolean draped=gait!=null&&gait.live&&(slot==5||slot==8||slot>=13&&slot<=15)&&gait.side+gait.ride+gait.chair+gait.stream>0;
   // On heels a wide skirt still reaches the floor.
   float taller=gait!=null&&!this.close&&(slot==5||slot==8||slot>=13&&slot<=15)?gait.heels-gait.sunk:0;
   boolean skirt=slot==5||slot==8||slot>=13&&slot<=15,legged=this.close&&skirt,yields=skirt&&strides&&!draped;late=custom!=null&&custom.component.equals("underskirt")?.7f:0;Matrix4f ground=legged||yields?baseMat.invert(new Matrix4f()):null;
   if(legged){longCloth=Wardrobe.current!=null&&Wardrobe.current.cut>0;shoeless=longCloth&&gait!=null?Wardrobe.current.cut-gait.heels+gait.sunk:0;metal=custom!=null&&custom.component.startsWith("armor");}
   // Trousers need no lap and no saddle of their own: the legs carry them there as well.
   pants=legged&&trousers&&(slot==5||metal);if(pants)draped=false;
   lifted=legged&&longCloth&&gait!=null&&gait.live&&gait.side+gait.ride+gait.chair<.01f?(gait.heels-.12f)*(1-gait.stream):0;if(!legged)metal=skirt&&custom!=null&&custom.component.startsWith("armor");
   BitSet trims=draped&&!this.close&&!metal&&slot!=5&&gait.side+gait.ride+gait.chair>0?mesh.sewn(custom!=null&&custom.component.equals("skirt")):null;int[] sewn=trims!=null&&shape!=null?mesh.pieces(10.4f-build.up,99):null;held=-9;
   // On a close skirt it is the same with every stone, whichever panel it sits on. Larger things bend with the cloth, for no lap is flat.
   if(draped&&legged&&!metal&&gait.side+gait.ride+gait.chair>0)sewn=mesh.pieces(10.4f-build.up,2.1f);
   cords=skirt&&!metal&&(draped||yields)?mesh.cord():null;
   tier=metal?0:tier(custom)*(gait!=null&&gait.side+gait.ride+gait.chair>0?max(room(),BROAD*gait.side*(custom!=null&&custom.component.equals("drapery")?1.35f:1)):Wardrobe.current!=null&&Wardrobe.current.mixed()?1:0);over=slot!=5||metal;shy=custom!=null&&gait!=null&&gait.stream>0&&mesh.single();sheer=custom!=null&&custom.alpha;BitSet swag=draped&&!this.close&&gait.side+gait.ride+gait.chair>0&&(custom!=null?custom.low>0&&custom.low!=3:mesh==meshes[8]||mesh==meshes[14])?mesh.below(custom!=null?custom.low:mesh==meshes[14]?2:1):null;airing=(swag!=null?.34f:.20f)+.24f*(gait==null?0:gait.chair);perched=gait==null?0:.30f*gait.chair;lined=custom==null||custom.component.equals("underskirt")||Wardrobe.current==null||!Wardrobe.current.lined()?0:.5f*room();BitSet lining=legged?mesh.lining():null;facing=gait==null||gait.side<=0||custom==null||custom.alpha?null:custom.low==3?mesh.below(3):mesh.single()?mesh.lining():null;float lapped=draped&&!this.close&&shape!=null?ease(max(gait.chair,gait.side+gait.ride)):0;
   float[] net=skirt&&!draped&&gait!=null&&gait.live?gait.net:null,places=net==null?null:mesh.places();float stiff=late>0?.22f:0;
   kTrail=trail;kTrain=trainLag;kMid=midTurn;kHem=hemTurn;kTop=topTurn;kLateral=lateral;kSide=sideLag;
   boolean odd=slim||block||close>0||hinge!=0||fittedCap||custom!=null&&(custom.streamer||custom.wrap)||custom==null&&slot==6&&shoulderDrop>0||slot==5&&Events.wearingGrand()||!furOn()&&mesh.gather!=null&&(grips[0]>0||grips[1]>0);
   // The corsets of the two first gowns were filed as loose cloth. While she ran, their ruffles and laces slid aside and into the bodice.
   boolean firm=slot==2&&custom!=null&&custom.component.equals("bodice");
   for(int i=from,j=i*8,t=i*6;i<to&&j<v.length;i++,j+=8,t+=6){
    float x=v[j],y=v[j+1],z=v[j+2],w=firm?0:mesh.weight[i];
    int id=sewn==null?-1:sewn[i];
    if(id>=0){if(legged)stone(mesh,v,i,j,id,mat,nm,baseMat,baseNormal,ground,lining);else whole(mesh,v,j,id,mat,nm,baseMat,baseNormal);temp[t]=p.x;temp[t+1]=p.y;temp[t+2]=p.z;temp[t+3]=n.x;temp[t+4]=n.y;temp[t+5]=n.z;continue;}
    if(draped&&(id!=-2||legged)&&y>(10.2f-build.up)/16){
     draped(mesh,v,i,j,mat,nm,baseMat,baseNormal,legged?ground:null,lining,swag,trims,lapped);
     temp[t]=p.x;temp[t+1]=p.y;temp[t+2]=p.z;temp[t+3]=n.x;temp[t+4]=n.y;temp[t+5]=n.z;continue;
    }
    float ribbonLength=0,nX=v[j+5],nY=v[j+6],nZ=v[j+7];
    if(odd){shaped(mesh,custom,slot,v,i,j,x,y,z,w,close,hinge,hingeC,hingeUp,fittedCap);x=sx;y=sy;z=sz;w=sw;nX=snx;nY=sny;nZ=snz;ribbonLength=ribbon;}
    if(gown){billow(x*16,y*16,z*16);x=fx/16;y=fy/16;z=fz/16;nX+=fold*x*3;nZ+=fold*z*3;}
    if(places!=null&&y>.7f){swing(net,places,i*3,x,y,z,stiff);x+=fx/16;y+=fy/16;z+=fz/16;nX+=tiltX;nY+=tiltY;nZ+=tiltZ;}
    float inset=(slot==3||slot==4)?(slot==3?1:-1)*.33f/16*(1-ease((y*16-6.05f)/4.21f)):0;
    mat.transformPosition(x-inset,y,z,p);
    nm.transform(nX,nY,nZ,n);
    if(slot==3||slot==4){
     sleeve(slot,custom,x,y,z,nX,nY,nZ,w,inset,ribbonLength,baseMat,baseNormal);
    }else if(slot==9&&custom!=null){
     cape(custom,v,j,x,y,z,w,baseMat,baseNormal);
    }else if(w>0){
     if(skirt)skirted(mesh,v,custom,slot,i,j,x,y,z,w,baseNormal);else if(custom!=null)hanging(custom,slot,x,y,z,w);else if(slot==6)front(x,y,z);else loose(x,y,z,w);
     float dx=ox,dy=oy_,dz=oz_;
     if(gait!=null&&gait.live&&(slot==6||slot==7)){float a=ease((y-.02f)/.7f);dx+=a*(.17f*gait.swing+.09f*a*gait.sweep+.05f*gait.train*(float)sin(gait.time*.11f));dz+=a*.05f*gait.train;if(slot==7)dx-=a*x*.24f*min(1,gait.sunk/2.1f);}
     baseMat.transformPosition(x+dx,y+dy,z+dz,other);
     p.x+=(other.x-p.x)*w;p.y+=(other.y-p.y)*w;p.z+=(other.z-p.z)*w;
     if(slot==7&&gait!=null&&gait.live&&gait.wings>0&&z>0)overWings(baseMat,z);
     if(slot!=5&&slot!=8&&slot<13)baseNormal.transform(v[j+5],v[j+6],v[j+7],armNormal);
     n.x+=(armNormal.x-n.x)*w;n.y+=(armNormal.y-n.y)*w;n.z+=(armNormal.z-n.z)*w;
    }
    if(aside!=null)fence.part(aside,i,v[j+1]*16,p,other,armPoint);
    if(girth!=null&&w>0)overShoulders(girth,locks==null?0:locks[i]);
    n.normalize();
    if(taller!=0){float e=taller*ease((v[j+1]*16-10.4f)/13.4f)/16;p.x+=baseMat.m10()*e;p.y+=baseMat.m11()*e;p.z+=baseMat.m12()*e;}
    if(yields){float h=cords==null?0:cords[i];giveWay(v[j]*16-h*v[j+5],v[j+1]*16-h*v[j+6],v[j+2]*16-h*v[j+7],h<=0&&!sheer&&v[j+5]*v[j]+v[j+7]*v[j+2]<-.35f*(float)sqrt(v[j]*v[j]+v[j+2]*v[j+2]),h,ground,baseMat,baseNormal);}
    if(legged)follow(lining.get(i)?mesh.face:null,i*3,min(1,w),v[j]*16,v[j+1]*16,v[j+2]*16,v[j+5],v[j+6],v[j+7],ground,baseMat,baseNormal);
    temp[t]=p.x;temp[t+1]=p.y;temp[t+2]=p.z;temp[t+3]=n.x;temp[t+4]=n.y;temp[t+5]=n.z;
   }
  }
  // Each star is a four-quad inlay. Pulse its tint and light floor together,
  // leaving the underlying fabric, normal lighting and shadow passes intact.
  void emitStars(Mesh mesh,VertexConsumer out,int light){
   float[] v=mesh.v;
   for(int start=0;start<mesh.index.length;start+=16){
    int j0=mesh.index[start]*8;
    float pulse=.5f+.5f*(float)sin(fanTime*(.067f+.009f*((start/16)%5))+v[j0]*73+v[j0+1]*43+v[j0+2]*21);
    float gleam=pulse*pulse;
    float value=.55f+.45f*gleam;
    int floor=16*(int)(5+10*gleam);
    int lit=max(light&65535,floor)|(max(light>>>16,floor)<<16);
    for(int l=start;l<start+16;l++){
     int i=mesh.index[l],t=i*6,j=i*8;
     out.m_5954_(temp[t],temp[t+1],temp[t+2],value,value,.79f+.21f*gleam,1,v[j+3],v[j+4],655360,lit,temp[t+3],temp[t+4],temp[t+5]);
    }
   }
  }
  /** The body part being drawn, or -1 for things held in a hand. */
  private void piece(VertexConsumer out,int slot){if(out instanceof Loom.Strand s)s.slot(slot);}
  /** Room for the points of a mesh. */
  float[] room(int n){if(temp.length<n)temp=new float[n];return temp;}
  void emit(Mesh mesh,VertexConsumer out,int light,float offset){
   if(out instanceof Loom.Strand s){s.mesh(mesh,temp,light,offset);return;}
   float[] v=mesh.v;
   for(int i:mesh.index){
    int t=i*6,j=i*8;
    out.m_5954_(temp[t],temp[t+1],temp[t+2],1,1,1,1,v[j+3]+offset,v[j+4]+offset,655360,light,temp[t+3],temp[t+4],temp[t+5]);
   }
  }
 }
}
