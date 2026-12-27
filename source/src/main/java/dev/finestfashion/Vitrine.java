package dev.finestfashion;

import com.google.gson.JsonObject;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.*;
import com.mojang.math.Axis;
import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.*;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.*;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.*;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.joml.*;
import org.lwjgl.opengl.*;
import java.lang.Math;

/**
 * The player's side of the mannequins. A figure that stands still is posed once, by the same code that dresses players, and then kept on
 * the graphics card. Figures with the same look and pose share one copy. Drawing one costs a few calls, however much lace it wears.
 */
final class Vitrine extends EntityRenderer<Mannequin> {
    @Mod.EventBusSubscriber(modid="finest_fashion",value=Dist.CLIENT,bus=Mod.EventBusSubscriber.Bus.MOD)
    static final class Setting {
        @SubscribeEvent public static void renderers(EntityRenderersEvent.RegisterRenderers e){e.registerEntityRenderer(Mannequin.TYPE.get(),Vitrine::new);}
    }
    @Mod.EventBusSubscriber(modid="finest_fashion",value=Dist.CLIENT)
    static final class Hours {
        @SubscribeEvent public static void stage(RenderLevelStageEvent e){
            if(e.getStage()==RenderLevelStageEvent.Stage.AFTER_SKY){frame++;inLevel=true;view=new Matrix4f(e.getPoseStack().m_85850_().m_252922_()).setTranslation(0,0,0);work();}
            else if(e.getStage()==RenderLevelStageEvent.Stage.AFTER_ENTITIES){inLevel=false;later();}
        }
    }
    Vitrine(EntityRendererProvider.Context c){super(c);f_114477_=.45f;}
    @Override public ResourceLocation m_5478_(Mannequin m){return Timber.WOOD.image;}

    // ------------------------------------------------------------------ finished figures
    private static final class Panel {
        final RenderType type;final VertexBuffer mesh;final boolean glass;final int lamp;
        /** The same cloth with everything finer than half a model pixel left out, for somebody far away. */
        final VertexBuffer distant;
        Panel(RenderType t,VertexBuffer m,VertexBuffer d,boolean g,int l){type=t;mesh=m;distant=d;glass=g;lamp=l;}
        void close(){mesh.close();if(distant!=null)distant.close();}
        VertexBuffer mesh(boolean far){return far&&distant!=null?distant:mesh;}
    }
    private static final class Cast {
        final List<Panel> panels=new ArrayList<>();final Matrix4f[] palms=new Matrix4f[2];Set<Dye.Slot> dyes=Set.of();final Set<Atelier.Sheet> sheets=new HashSet<>();long used,seen;boolean gone;
        void close(){gone=true;for(Panel p:panels)p.close();panels.clear();}
    }
    private static final Map<String,Cast> casts=new LinkedHashMap<>();
    private record Order(Look look,Mannequin.Setup setup){}
    private static final LinkedHashMap<String,Order> orders=new LinkedHashMap<>();
    /** What each figure showed last. It stays on until its new clothes are ready. */
    private static final Map<Mannequin,Cast> shown=new WeakHashMap<>();
    private static final Set<String> lost=new HashSet<>();
    private static long frame,round;private static boolean inLevel,packed;private static int age=-1;
    private static Figure sitter;private static String busy;private static long since;
    /** How often a figure was not ready in time. Loading may take long on a busy computer, so it is asked for again. */
    private static final Map<String,Integer> late=new HashMap<>();
    static String key(Look l,Mannequin.Setup s){
        Look k=l==null?bare():l.copy();if(l!=null)k.wood=1;
        return Composer.key(k)+"/"+s.pose+(s.stand?"s":"")+Arrays.toString(s.armor)+(k.armor?"":"n")+(k.visor==1?"v":"")+(k.on(Look.FAN)?"f"+k.pose:"")+Taste.glint;
    }
    static Look bare(){Look k=Look.preset(Catalog.ids().get(0));k.wood=2;k.state=0;return k;}
    static Gear gear(Mannequin.Setup s){
        var p=new Gear.Piece[4];for(int i=0;i<4;i++)p[i]=s.armor[i]<0?null:Gear.Piece.of(s.armor[i]);Gear g=new Gear(p[0],p[1],p[2],p[3]);return g.none()?Gear.NONE:g;
    }
    private static final Map<Mannequin,Object[]> keys=new WeakHashMap<>();
    private static Cast of(Mannequin m){
        Look l=m.look();var s=m.setup();var k=keys.get(m);
        if(k==null||k[0]!=l||k[1]!=s||(Boolean)k[2]!=Taste.glint){k=new Object[]{l,s,Taste.glint,key(l,s)};keys.put(m,k);}
        String key=(String)k[3];Cast c=casts.get(key);
        if(c==null){if(!lost.contains(key)&&!orders.containsKey(key))orders.put(key,new Order(l,s));c=shown.get(m);if(c!=null&&c.gone)c=null;}else shown.put(m,c);
        if(c!=null&&c.seen!=frame){c.seen=frame;c.used=System.nanoTime();if(!c.dyes.isEmpty())Dye.touch(c.dyes);if(Loom.filtered())for(var h:c.sheets)Weave.hang(h);}
        return c;
    }
    /** Once a frame: tidies up, and dresses at most one figure. */
    private static void work(){
        boolean pack=!Weave.ready();
        // Other pictures or another shader pack: all of them are made again.
        if(age!=Composer.age||packed!=pack){age=Composer.age;packed=pack;clear();}
        long now=System.nanoTime();
        if(now-round>700_000_000L){
            round=now;
            var mc=Minecraft.m_91087_();if(mc.f_91073_!=null&&mc.f_91074_!=null)for(var e:mc.f_91073_.m_104735_())if(e instanceof Mannequin m&&m.m_20280_(mc.f_91074_)<48*48)of(m);
            for(var it=casts.values().iterator();it.hasNext();){Cast c=it.next();if(now-c.used>40_000_000_000L){c.close();it.remove();}}
        }
        if(busy==null){
            if(orders.isEmpty())return;
            var e=orders.entrySet().iterator().next();busy=e.getKey();var o=e.getValue();
            if(sitter==null){sitter=new Figure();sitter.avatar.palms=new Matrix4f[2];}
            Look l=o.look==null?bare():o.look.copy();if(o.look!=null)l.wood=1;
            sitter.act=Figure.IDLE;sitter.pose=o.setup.pose;sitter.stand=o.setup.stand;sitter.avatar.set=gear(o.setup);sitter.avatar.wear(l);since=now;
        }
        try{
            sitter.avatar.refresh();
            if(!sitter.ready()){if(now-since>20_000_000_000L)postpone();return;}
            // Cloth and hair settle before the picture is taken.
            for(int i=0;i<40;i++)sitter.tick();
            cast(busy);orders.remove(busy);late.remove(busy);busy=null;
        }catch(RuntimeException e){System.err.println("Finest Fashion: a mannequin could not be dressed, "+e);fail();}
    }
    /** The others come first, then it is this one's turn again. */
    private static void postpone(){if(late.merge(busy,1,Integer::sum)>5){fail();return;}Order o=orders.remove(busy);if(o!=null)orders.put(busy,o);busy=null;}
    private static void fail(){lost.add(busy);orders.remove(busy);busy=null;}
    static void clear(){for(Cast c:casts.values())c.close();casts.clear();orders.clear();shown.clear();lost.clear();late.clear();busy=null;}

    /** One type after the other goes through a single buffer, which is kept for the next figure. */
    private static final class Table implements MultiBufferSource {
        private static final BufferBuilder paper=new BufferBuilder(1<<20);
        private final Cast cast;private RenderType type;
        Table(Cast c){cast=c;}
        public VertexConsumer m_6299_(RenderType t){if(t!=type){finish();type=t;paper.m_166779_(t.m_173186_(),t.m_110508_());}return paper;}
        private static VertexBuffer keep(BufferBuilder.RenderedBuffer data,int lamp){
            var m=new VertexBuffer(VertexBuffer.Usage.STATIC);m.m_85921_();m.m_231221_(data);if(lamp>=0)GL20.glDisableVertexAttribArray(lamp);VertexBuffer.m_85931_();return m;
        }
        private static final BufferBuilder draft=new BufferBuilder(1<<18);
        /** Moves the corners within one small cell together. Quads that vanish by it are left out, the others keep their pictures and normals. */
        private static BufferBuilder.RenderedBuffer coarse(BufferBuilder.RenderedBuffer data){
            var state=data.m_231198_();int size=state.f_85733_().m_86020_(),count=state.f_85734_();
            if(state.f_85735_()!=com.mojang.blaze3d.vertex.VertexFormat.Mode.QUADS||count<400)return null;
            var from=data.m_231196_().order(java.nio.ByteOrder.nativeOrder());int base=from.position();
            var first=new HashMap<Long,float[]>(count/2);float[][] at=new float[4][];byte[] row=new byte[size*4];
            var out=java.nio.ByteBuffer.allocateDirect(count*size).order(java.nio.ByteOrder.nativeOrder());
            for(int q=0;q+3<count;q+=4){
                for(int k=0;k<4;k++){
                    int j=base+(q+k)*size;float x=from.getFloat(j),y=from.getFloat(j+4),z=from.getFloat(j+8);
                    long cell=(long)Math.floor(x*CELLS)+4096<<40|(long)Math.floor(y*CELLS)+4096<<20|(long)Math.floor(z*CELLS)+4096;
                    at[k]=first.computeIfAbsent(cell,c->new float[]{x,y,z});
                }
                float ax=at[2][0]-at[0][0],ay=at[2][1]-at[0][1],az=at[2][2]-at[0][2],bx=at[3][0]-at[1][0],by=at[3][1]-at[1][1],bz=at[3][2]-at[1][2];
                float nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx;if(nx*nx+ny*ny+nz*nz<1e-14f)continue;
                for(int i=0;i<row.length;i++)row[i]=from.get(base+q*size+i);int start=out.position();out.put(row);
                for(int k=0;k<4;k++)for(int i=0;i<3;i++)out.putFloat(start+k*size+i*4,at[k][i]);
            }
            if(out.position()==0||out.position()>count*size*.75f)return null;
            out.flip();draft.m_166779_(state.f_85735_(),state.f_85733_());draft.putBulkData(out);return draft.m_231168_();
        }
        private static final float CELLS=30;
        void finish(){
            if(type==null)return;RenderType t=type;type=null;var data=paper.m_231168_();if(data==null)return;
            var format=data.m_231198_().f_85733_();var rough=coarse(data);
            // The light of a place is given with every drawing, so a figure is not made again when a torch is lit.
            int lamp=format.m_166911_().indexOf("UV2");
            var m=keep(data,lamp);var d=rough==null?null:keep(rough,lamp);String name=t.toString();
            cast.panels.add(new Panel(t,m,d,name.contains("translucent")||name.contains("sheer")||lamp<0,lamp));
        }
    }
    private static void cast(String key){
        Cast c=new Cast();var table=new Table(c);
        Weave.tally=c.sheets;try{sitter.draw(new PoseStack(),table,0,1);}finally{table.finish();Weave.tally=null;}
        for(int i=0;i<2;i++)if(sitter.avatar.palms[i]!=null)c.palms[i]=new Matrix4f(sitter.frame).mul(sitter.avatar.palms[i]);
        c.dyes=sitter.avatar.dyes();c.used=System.nanoTime();casts.put(key,c);
        while(casts.size()>64){var old=casts.entrySet().iterator().next();old.getValue().close();casts.remove(old.getKey());}
    }

    // ------------------------------------------------------------------ drawing
    private record Veil(Panel panel,VertexBuffer mesh,Matrix4f at,int light){}
    /** Whether a figure at this place is small on the screen. A spyglass brings her near again. */
    private static boolean far(Mannequin m){
        var projection=RenderSystem.getProjectionMatrix();float zoom=projection.m33()==1?1:projection.m11()/1.43f;
        double from=Minecraft.m_91087_().f_91063_.m_109153_().m_90583_().m_82554_(m.m_20182_())/Math.max(.2f,zoom);
        return from>(Taste.quality==0?26:Taste.quality==1?18:11);
    }
    private static final ArrayList<Veil> veils=new ArrayList<>();
    private static void draw(Panel p,VertexBuffer mesh,Matrix4f at,int light){
        boolean turned=!packed&&p.lamp>=0&&!p.type.toString().contains("finest_fashion");
        p.type.m_110185_();
        try{
            mesh.m_85921_();if(p.lamp>=0)GL30.glVertexAttribI2i(p.lamp,light&65535,light>>16&65535);
            if(turned)lights(new Matrix4f(at).setTranslation(0,0,0).normalize3x3().transpose().mul(view));
            mesh.m_253207_(new Matrix4f(RenderSystem.getModelViewMatrix()).mul(at),RenderSystem.getProjectionMatrix(),RenderSystem.getShader());
        }finally{VertexBuffer.m_85931_();p.type.m_110188_();if(turned){lights(view);}}
    }
    private static Matrix4f view=new Matrix4f();
    /** The shader of the game expects finished normals. For figures on the graphics card the light is turned the other way instead. */
    private static void lights(Matrix4f m){var w=Minecraft.m_91087_().f_91073_;if(w!=null&&w.m_104583_().m_108885_())com.mojang.blaze3d.platform.Lighting.m_252995_(m);else com.mojang.blaze3d.platform.Lighting.m_252756_(m);}
    /** Lace and veils come after everything solid, the farthest first. */
    private static void later(){
        if(veils.isEmpty())return;
        veils.sort(Comparator.comparingDouble(v->-(v.at.m30()*v.at.m30()+v.at.m31()*v.at.m31()+v.at.m32()*v.at.m32())));
        for(Veil v:veils)if(!v.mesh.m_231230_())draw(v.panel,v.mesh,v.at,v.light);veils.clear();
    }
    @Override public void m_7392_(Mannequin m,float yaw,float partial,PoseStack s,MultiBufferSource buffers,int light){
        Cast c=of(m);var setup=m.setup();
        if(c!=null){
            s.m_85836_();s.m_252781_(Axis.f_252436_.m_252977_(-m.m_146908_()));
            float t=m.f_19797_-m.wobble+partial;if(t>=0&&t<10)s.m_252781_(Axis.f_252403_.m_252977_((float)Math.sin(t*1.9)*(10-t)*.35f));
            Matrix4f at=new Matrix4f(s.m_85850_().m_252922_());
            boolean far=inLevel&&far(m);
            for(Panel p:c.panels){var mesh=p.mesh(far);if(p.glass&&inLevel&&!packed)veils.add(new Veil(p,mesh,at,light));else draw(p,mesh,at,light);}
            items(setup,c.palms,m.look(),s,buffers,light,m.m_19879_());
            s.m_85849_();
        }
        if(setup.plate&&!setup.name.isEmpty()&&f_114476_.m_114471_(m)<256)m_7649_(m,Component.m_237113_(setup.name),s,buffers,light);
    }
    @Override protected boolean m_6512_(Mannequin m){return false;}
    /** Pictures of things in the hands. A fan needs its hand for itself. */
    static void items(Mannequin.Setup setup,Matrix4f[] palms,Look look,PoseStack s,MultiBufferSource buffers,int light,int seed){
        for(int i=0;i<2;i++){
            ItemStack it=setup.hand(i);if(it.m_41619_()||palms[i]==null||i==1&&look!=null&&look.on(Look.FAN))continue;
            s.m_85836_();s.m_85850_().m_252922_().mul(palms[i]);s.m_85850_().m_252943_().mul(new Matrix3f(palms[i]).normal());
            // The same way the game puts things into a hand, seen from the palm.
            s.m_85841_(1/.9375f*.9f,1/.9375f*.9f,1/.9375f*.9f);s.m_252781_(Axis.f_252529_.m_252977_(-90));s.m_252781_(Axis.f_252436_.m_252977_(180));s.m_252880_(0,.125f,0);
            Minecraft.m_91087_().m_91291_().m_269128_(it,i==0?ItemDisplayContext.THIRD_PERSON_LEFT_HAND:ItemDisplayContext.THIRD_PERSON_RIGHT_HAND,light,OverlayTexture.f_118083_,s,buffers,Minecraft.m_91087_().f_91073_,seed+i);
            s.m_85849_();
        }
    }

    // ------------------------------------------------------------------ in the salon
    static void open(Mannequin m){Salon.open(new Stand(m));}
    /** A mannequin as a guest of the salon. */
    static final class Stand implements Salon.Guest {
        private static final String[] POSES={"Hands folded","Arms open","Presenting","Dancing","Greeting","Striding","On guard"},PARTS={"Helmet","Breastplate","Legs","Shoes"},KINDS={"None","Leather","Chain","Iron","Gold","Diamond","Netherite"};
        final Mannequin m;private float turn=Float.NaN;private long sent;
        Stand(Mannequin m){this.m=m;}
        public String title(){String n=m.setup().name;return n.isEmpty()?"wooden mannequin":n;}
        public Look look(){return m.look();}
        public void dress(Look l){send("look",l==null?"":l.text());}
        public boolean gone(){var p=Minecraft.m_91087_().f_91074_;return p==null||!m.near(p)||!m.may(p);}
        public boolean figure(){return true;}
        public Object key(){return m.m_20148_();}
        public void prepare(Figure f){var s=m.setup();f.pose=s.pose;f.stand=s.stand;f.show=s;if(f.avatar.palms==null)f.avatar.palms=new Matrix4f[2];f.avatar.set=gear(s);}
        private void send(String k,Object v){var o=new JsonObject();if(v instanceof Boolean b)o.addProperty(k,b);else if(v instanceof Number n)o.addProperty(k,n);else o.addProperty(k,(String)v);Closet.send(Mail.FIGURE,m.m_19879_(),o.toString());}
        private void set(java.util.function.Consumer<Mannequin.Setup> work){var s=Mannequin.Setup.parse(m.setup().text());work.accept(s);send("setup",s.text());}
        public float armor(Salon s,float x,float y,float w){
            var now=m.setup();
            s.heading("Armor on display",x,y,w);y+=32;y=s.words("Pictures only. No real armor is used or given.",x,y,w);
            for(int i=0;i<4;i++){int k=i;s.label(PARTS[i],x,y);y+=24;y+=s.chips("marm"+i,KINDS,j->now.armor[k]==j-1,j->set(q->q.armor[k]=j-1),x,y,w);}
            if(s.button("msuit","Everything like the breastplate","armor",x,y,w,40,false,true,null))set(q->Arrays.fill(q.armor,q.armor[1]));y+=52;
            return y;
        }
        public void page(Salon s){
            float x=s.pageX,w=s.pageW,y=s.under;var now=m.setup();var me=Minecraft.m_91087_().f_91074_;
            y=s.words("Changes on this page appear in the world at once.",x,y,w);
            s.heading("Pose",x,y,w);y+=34;y+=s.chips("mpose",POSES,i->now.pose==i+1,i->{set(q->q.pose=i+1);s.act(Figure.IDLE);},x,y,w);
            s.heading("Direction",x,y,w);y+=32;float yaw=Float.isNaN(turn)?m.m_146908_():turn,v=s.slider("myaw","Turned to",Math.round(net.minecraft.util.Mth.m_14091_(yaw,360))+"°",(net.minecraft.util.Mth.m_14177_(yaw)+180)/360,x,y,w);
            if(v==v)turn=v*360-180;if(!Float.isNaN(turn)&&System.nanoTime()-sent>150_000_000L){if(Math.abs(net.minecraft.util.Mth.m_14177_(turn-m.m_146908_()))>.5f){sent=System.nanoTime();send("yaw",turn);}else if(!s.pulling())turn=Float.NaN;}y+=58;
            s.heading("Stand and name",x,y,w);y+=32;if(s.toggle("mstand","Turned wooden stand",now.stand,x,y,w,true))set(q->q.stand=!q.stand);y+=40;
            if(s.toggle("mplate","Show the name above it",now.plate,x,y,w,!now.name.isEmpty()))set(q->q.plate=!q.plate);y+=44;
            if(s.button("mname",now.name.isEmpty()?"Give it a name":"“"+now.name+"”","edit",x,y,w,40,false,true,null))s.name("Name of the mannequin",now.name,n->set(q->{q.name=n;q.plate=true;}));y+=52;
            s.heading("In its hands",x,y,w);y+=32;y=s.words("A picture of what you carry. You keep the original.",x,y,w);
            var bar=new ArrayList<ItemStack>();bar.add(ItemStack.f_41583_);if(me!=null){for(int i=0;i<9;i++){var it=me.m_150109_().m_8020_(i);if(!it.m_41619_()&&bar.stream().noneMatch(o->ItemStack.m_41656_(o,it)))bar.add(it);}var off=me.m_21206_();if(!off.m_41619_()&&bar.stream().noneMatch(o->ItemStack.m_41656_(o,off)))bar.add(off);}
            String[] names=bar.stream().map(i->i.m_41619_()?"Nothing":i.m_41786_().getString()).toArray(String[]::new);
            for(int i=1;i>=0;i--){int k=i;s.label(i==1?"Right hand":"Left hand",x,y);if(!now.hand(i).m_41619_())s.note(now.hand(i).m_41786_().getString(),x+110,y);y+=24;
                y+=s.chips("mhand"+i,names,j->j==0?now.hand(k).m_41619_():!now.hand(k).m_41619_()&&ItemStack.m_41656_(now.hand(k),bar.get(j)),j->set(q->q.hold(k,bar.get(j))),x,y,w);}
            s.heading("Belongs to",x,y,w);y+=32;boolean own=me!=null&&m.owns(me);s.label(m.keeper().isEmpty()?"Nobody yet":m.keeper(),x,y);y+=28;
            if(s.toggle("mlock","Only the owner may change or take it",m.locked(),x,y,w,own))send("locked",!m.locked());y+=46;
            y=s.words("Sneak and use turns it a little. Two quick blows take it down, and it remembers what it wears.",x,y,w);
            s.under=y+10;
        }
    }
}
