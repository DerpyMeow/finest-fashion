package dev.rubydress;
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
import com.mojang.blaze3d.vertex.*;
import org.joml.Vector3f;import org.joml.Matrix3f;import org.joml.Matrix4f;
import java.io.*;
import java.util.IdentityHashMap;
import static java.lang.Math.*;

@Mod("rudbeckia")
public final class Rudbeckia {
 public Rudbeckia(){}
 @Mod.EventBusSubscriber(modid="rudbeckia",value=Dist.CLIENT,bus=Mod.EventBusSubscriber.Bus.MOD)
 public static final class Setup {
  @SubscribeEvent public static void keys(RegisterKeyMappingsEvent e){ e.register(Events.toggle); }
  @SubscribeEvent public static void layers(EntityRenderersEvent.AddLayers e){
   Events.active.clear();
   for(String name:e.getSkins()){
    if(e.getSkin(name) instanceof PlayerRenderer renderer && !Events.active.containsKey(renderer)){
     Dress layer=new Dress(renderer);
     if(renderer.m_115326_(layer))Events.active.put(renderer,layer);
    }
   }
  }
 }
 @Mod.EventBusSubscriber(modid="rudbeckia",value=Dist.CLIENT)
 public static final class Events {
  static final KeyMapping toggle=new KeyMapping("key.rudbeckia.switch",75,"key.categories.rudbeckia");
  static final IdentityHashMap<Object,Dress> active=new IdentityHashMap<>();
  static boolean worn=true;
  @SubscribeEvent public static void tick(TickEvent.ClientTickEvent e){
   if(e.phase==TickEvent.Phase.END)while(toggle.m_90859_())worn=!worn;
  }
  @SubscribeEvent(priority=net.minecraftforge.eventbus.api.EventPriority.LOWEST)
  public static void before(RenderLivingEvent.Pre<?,?> e){
   Dress d=active.get(e.getRenderer());
   if(d==null)return;
   d.restore();
   if(worn && e.getEntity()==Minecraft.m_91087_().f_91074_ && !e.getEntity().m_20145_() && !e.getEntity().m_5833_())d.hide();
  }
  @SubscribeEvent public static void after(RenderLivingEvent.Post<?,?> e){
   Dress d=active.get(e.getRenderer());
   if(d!=null)d.restore();
  }
 }
 static final class Mesh {
  final float[] v;
  final int[] index;
  final float[] weight;
  Mesh(DataInputStream f,int slot)throws IOException{
   int n=f.readInt(),faces=f.readInt();
   v=new float[n*8];index=new int[faces*4];weight=new float[n];
   for(int i=0;i<v.length;i++)v[i]=f.readFloat();
   for(int i=0;i<index.length;i++)index[i]=f.readUnsignedShort();
   for(int i=0;i<n;i++){
    float y=v[i*8+1]*16;
    float u=switch(slot){
     case 5 -> (y-9.6f)/13.8f;
     case 6 -> (y+2.3f)/6.6f;
     case 7 -> (y+3.1f)/9.4f;
     default -> 0;
    };
    u=max(0,min(1,u)); weight[i]=u*u*(3-2*u);
   }
  }
  static Mesh[] load(){
   try(var f=new DataInputStream(new BufferedInputStream(Rudbeckia.class.getResourceAsStream("/assets/rudbeckia/vespers.bin")))){
    Mesh[] list=new Mesh[8];for(int i=0;i<8;i++)list[i]=new Mesh(f,i);
    return list;
   }catch(IOException ex){throw new UncheckedIOException(ex);}
  }
 }
 static final class Dress extends RenderLayer<AbstractClientPlayer,PlayerModel<AbstractClientPlayer>> {
  static final Mesh[] meshes=Mesh.load();
  static final RenderType silk=RenderType.m_110458_(new ResourceLocation("rudbeckia","textures/vespers.png"));
  final ModelPart[] parts;
  final boolean[] saved=new boolean[12];
  boolean masked;
  final Vector3f p=new Vector3f(),n=new Vector3f(),other=new Vector3f();
  final float[] temp=new float[6*java.util.Arrays.stream(meshes).mapToInt(m->m.weight.length).max().orElseThrow()];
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
  float wind,walk,raise,lean,step,drift;
  @Override public void m_6494_(PoseStack stack,MultiBufferSource buffers,int light,AbstractClientPlayer who,float stride,float speed,float partial,float time,float yaw,float pitch){
   if(!masked||who!=Minecraft.m_91087_().f_91074_)return;
   VertexConsumer buf=buffers.m_6299_(silk);
   PoseStack.Pose root=stack.m_85850_();
   float move=min(1,abs(speed));
   wind=.026f*(float)sin(time*.083f)+move*.062f*(float)sin(stride*.6662f);
   walk=move*.051f*(float)cos(stride*.6662f);
   drift=.017f*(float)sin(time*.091f)+.098f*move;
   step=move*.042f*abs((float)sin(stride*.6662f));
   boolean riding=who.m_20159_();
   raise=riding?.22f:who.m_6047_()?.055f:0;
   lean=riding?-.39f:who.m_6047_()?.19f:0;
   stack.m_85836_();
   try{
    parts[2].m_104299_(stack);
    PoseStack.Pose body=stack.m_85850_();
    draw(2,body,null,buf,light,false);
    draw(5,body,root,buf,light,false);
   }finally{stack.m_85849_();}
   stack.m_85836_();
   try{
    parts[0].m_104299_(stack);
    PoseStack.Pose head=stack.m_85850_();
    float tick=time%191f;
    draw(0,head,null,buf,light,(tick>72&&tick<74.5f)||(tick>178&&tick<180.5f));
    draw(1,head,null,buf,light,false);
    draw(6,head,root,buf,light,false);
    draw(7,head,root,buf,light,false);
   }finally{stack.m_85849_();}
   for(int k=3;k<5;k++){
    stack.m_85836_();
    try{
     parts[k].m_104299_(stack);
     stack.m_252880_((k==3?-5:5)/16f,-2/16f,0);
     draw(k,stack.m_85850_(),null,buf,light,false);
    }finally{stack.m_85849_();}
   }
  }
  void draw(int slot,PoseStack.Pose pose,PoseStack.Pose base,VertexConsumer out,int light,boolean closed){
   Mesh mesh=meshes[slot];float[] v=mesh.v;
   Matrix4f mat=pose.m_252922_();Matrix3f nm=pose.m_252943_();
   for(int i=0,j=0,t=0;j<v.length;i++,j+=8,t+=6){
    float x=v[j],y=v[j+1],z=v[j+2],w=mesh.weight[i];
    mat.transformPosition(x,y,z,p);
    nm.transform(v[j+5],v[j+6],v[j+7],n);
    if(w>0){
     float dx,dy,dz;
     if(slot==5){
      dx=walk*.45f;dy=-raise-step*(.66f-z);dz=lean+drift*.68f+walk*x*2.6f;
     }else if(slot==6){
      dx=wind*(.31f+y*.39f);dy=raise*.54f;dz=-.014f+wind*x-lean*.36f;
     }else{
      dx=wind*(.58f+y);dy=raise*.56f;dz=drift*(.51f+y)+.32f*wind*x+lean*.55f;
     }
     base.m_252922_().transformPosition(x+dx,y+dy,z+dz,other);
     p.x+=(other.x-p.x)*w;p.y+=(other.y-p.y)*w;p.z+=(other.z-p.z)*w;
     base.m_252943_().transform(v[j+5],v[j+6],v[j+7],other);
     n.x+=(other.x-n.x)*w;n.y+=(other.y-n.y)*w;n.z+=(other.z-n.z)*w;
    }
    n.normalize();
    temp[t]=p.x;temp[t+1]=p.y;temp[t+2]=p.z;temp[t+3]=n.x;temp[t+4]=n.y;temp[t+5]=n.z;
   }
   float offset=closed?.75f:0;
   for(int i:mesh.index){
    int t=i*6,j=i*8;
    out.m_5954_(temp[t],temp[t+1],temp[t+2],1,1,1,1,v[j+3]+offset,v[j+4]+offset,655360,light,temp[t+3],temp[t+4],temp[t+5]);
   }
  }
 }
}
