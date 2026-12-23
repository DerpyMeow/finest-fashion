from pathlib import Path
from shutil import copytree
copytree('../opt/stubs/org','stubs/org',dirs_exist_ok=True)
def stub(n,t):
 p=Path('stubs')/(n.replace('.','/')+'.java');p.parent.mkdir(exist_ok=True,parents=True)
 p.write_text(('package '+n.rsplit('.',1)[0]+'; public '+t).replace('public @interface','@java.lang.annotation.Retention(java.lang.annotation.RetentionPolicy.RUNTIME) public @interface'))
mc='net.minecraft.';cl=mc+'client.';fg='net.minecraftforge.';ev=fg+'client.event.';r=cl+'renderer.';m=cl+'model.';v='com.mojang.blaze3d.vertex.';en=mc+'world.entity.'
stub(fg+'api.distmarker.Dist','enum Dist {CLIENT,DEDICATED_SERVER}')
stub(fg+'fml.common.Mod','@interface Mod {String value(); public @interface EventBusSubscriber {String modid(); net.minecraftforge.api.distmarker.Dist[] value(); enum Bus{MOD,FORGE} Bus bus() default Bus.FORGE;}}')
stub(fg+'eventbus.api.EventPriority','enum EventPriority {HIGHEST, HIGH, NORMAL, LOW, LOWEST}')
stub(fg+'eventbus.api.SubscribeEvent','@interface SubscribeEvent {EventPriority priority() default EventPriority.NORMAL;}')
stub(fg+'event.TickEvent','class TickEvent {public enum Phase{START,END} public Phase phase=Phase.END;public static class ClientTickEvent extends TickEvent{}}')
stub(ev+'RegisterKeyMappingsEvent','class RegisterKeyMappingsEvent {public void register(net.minecraft.client.KeyMapping k){}}')
stub(ev+'RenderLivingEvent','''class RenderLivingEvent<T,M>{public static class Pre<T,M> extends RenderLivingEvent<T,M>{}public static class Post<T,M> extends RenderLivingEvent<T,M>{}
 public net.minecraft.client.renderer.entity.LivingEntityRenderer getRenderer(){return EntityRenderersEvent.AddLayers.current;}
 public net.minecraft.world.entity.LivingEntity getEntity(){return net.minecraft.client.Minecraft.m_91087_().f_91074_;}}''')
stub(ev+'EntityRenderersEvent','''class EntityRenderersEvent{public static class AddLayers{
 public static net.minecraft.client.renderer.entity.player.PlayerRenderer current=new net.minecraft.client.renderer.entity.player.PlayerRenderer();
 public java.util.Set<String> getSkins(){return java.util.Set.of("default","slim");} public net.minecraft.client.renderer.entity.LivingEntityRenderer getSkin(String s){return current;}}}''')
stub(cl+'KeyMapping','class KeyMapping{public int clicks;public KeyMapping(String s,int i,String c){}public boolean m_90859_(){if(clicks>0){clicks--;return true;}return false;}}')
stub(cl+'Minecraft','class Minecraft{static Minecraft instance=new Minecraft(); public net.minecraft.client.player.LocalPlayer f_91074_=new net.minecraft.client.player.LocalPlayer(); public static Minecraft m_91087_(){return instance;}}')
stub(en+'Entity','class Entity{public boolean hidden,crouch,ride;public boolean m_20145_(){return hidden;}public boolean m_5833_(){return false;}public boolean m_6047_(){return crouch;}public boolean m_20159_(){return ride;}}')
stub(en+'LivingEntity','class LivingEntity extends Entity{}')
stub(cl+'player.AbstractClientPlayer','class AbstractClientPlayer extends net.minecraft.world.entity.LivingEntity{}')
stub(cl+'player.LocalPlayer','class LocalPlayer extends AbstractClientPlayer{}')
stub(mc+'resources.ResourceLocation','class ResourceLocation{public ResourceLocation(String a,String b){}}')
stub(r+'RenderType','class RenderType{public static RenderType m_110458_(net.minecraft.resources.ResourceLocation rl){return new RenderType();}}')
stub(r+'MultiBufferSource','interface MultiBufferSource{com.mojang.blaze3d.vertex.VertexConsumer m_6299_(RenderType t);}')
stub(r+'entity.RenderLayerParent','interface RenderLayerParent<T,M extends net.minecraft.client.model.EntityModel<T>>{M m_7200_();}')
stub(r+'entity.LivingEntityRenderer','class LivingEntityRenderer<T,M extends net.minecraft.client.model.EntityModel<T>> implements RenderLayerParent<T,M>{public M model;public M m_7200_(){return model;}public boolean m_115326_(net.minecraft.client.renderer.entity.layers.RenderLayer l){return true;}}')
stub(r+'entity.player.PlayerRenderer','class PlayerRenderer extends net.minecraft.client.renderer.entity.LivingEntityRenderer<net.minecraft.client.player.AbstractClientPlayer,net.minecraft.client.model.PlayerModel<net.minecraft.client.player.AbstractClientPlayer>>{public PlayerRenderer(){model=new net.minecraft.client.model.PlayerModel<>();}}')
stub(m+'EntityModel','class EntityModel<T>{}')
stub(m+'PlayerModel','class PlayerModel<T> extends EntityModel<T>{'+''.join('public final net.minecraft.client.model.geom.ModelPart f_%d_=new net.minecraft.client.model.geom.ModelPart();'%i for i in [*range(102808,102815),*range(103374,103379)])+'}')
stub(m+'geom.ModelPart','class ModelPart{public boolean f_233556_;public void m_104299_(com.mojang.blaze3d.vertex.PoseStack s){}}')
stub(r+'entity.layers.RenderLayer','''abstract class RenderLayer<T extends net.minecraft.world.entity.Entity,M extends net.minecraft.client.model.EntityModel<T>>{
 final M m; protected RenderLayer(net.minecraft.client.renderer.entity.RenderLayerParent<T,M> p){m=p.m_7200_();}public M m_117386_(){return m;}
 public abstract void m_6494_(com.mojang.blaze3d.vertex.PoseStack s,net.minecraft.client.renderer.MultiBufferSource b,int l,T t,float a,float c,float d,float e,float f,float g);}''')
stub(v+'PoseStack','''class PoseStack{public int depth;final Pose p=new Pose();public static class Pose{org.joml.Matrix4f a=new org.joml.Matrix4f();org.joml.Matrix3f b=new org.joml.Matrix3f();public org.joml.Matrix4f m_252922_(){return a;} public org.joml.Matrix3f m_252943_(){return b;}}
public Pose m_85850_(){return p;}public void m_85836_(){depth++;}public void m_85849_(){depth--;}public void m_252880_(float x,float y,float z){}}''')
Path('stubs/com/mojang/blaze3d/vertex/VertexConsumer.java').write_text(Path('../opt/stubs/com/mojang/blaze3d/vertex/VertexConsumer.java').read_text())
stub(en+'HumanoidArm','enum HumanoidArm {LEFT,RIGHT}')
stub(mc+'world.item.ItemStack','class ItemStack {public boolean empty=true;public boolean m_41619_(){return empty;}}')
stub(cl+'Options','class Options {public KeyMapping f_92096_=new KeyMapping("",0,""),f_92095_=new KeyMapping("",0,"");}')
def add(n,q):
 p=Path('stubs')/(n.replace('.','/')+'.java');p.write_text(p.read_text().rstrip()[:-1]+q+'}')
add(cl+'Minecraft','public Options f_91066_=new Options();')
add(cl+'KeyMapping','public boolean down;public boolean m_90857_(){return down;}')
add(en+'LivingEntity','''public boolean f_20911_,using,run;public float f_20883_;public double x,y,z;
 public double m_20185_(){return x;}public double m_20186_(){return y;}public double m_20189_(){return z;}
 public boolean m_20142_(){return run;} public boolean m_6067_(){return false;}public boolean m_21255_(){return false;}
 public boolean m_6117_(){return using;}public HumanoidArm m_5737_(){return HumanoidArm.RIGHT;}
 public net.minecraft.world.item.ItemStack main=new net.minecraft.world.item.ItemStack(),off=new net.minecraft.world.item.ItemStack();
 public net.minecraft.world.item.ItemStack m_21205_(){return main;}public net.minecraft.world.item.ItemStack m_21206_(){return off;}''')
stub('org.joml.Quaternionf','class Quaternionf{public float angle;public Quaternionf rotationX(float a){angle=a;return this;}}')
add(v+'PoseStack','public float lastAngle;public void m_252781_(org.joml.Quaternionf q){lastAngle=q.angle;}')
add(r+'RenderType','public static RenderType m_110473_(net.minecraft.resources.ResourceLocation rl){return new RenderType();}')
