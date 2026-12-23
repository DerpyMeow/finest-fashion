import zipfile,struct,glob,json,pathlib,numpy as np
z=zipfile.ZipFile(glob.glob('../../*Celestial-2.1.jar')[0])
def mesh(n):return json.loads(z.read('assets/ronova/meshes/celestial/custom_'+n+'.json'))
data=mesh('wing_mesh')
with open('parts.bin','wb') as f:
 for k in ['wing','wing_glow','eye_core','veil','dress']:
  a=np.asarray((data if k in data else mesh(k))[k]['v'],dtype='>f4')
  if k in ['veil','dress']:a=(a.reshape(-1,8)[:,:3]*16).astype('>f4')
  f.write(struct.pack('>i',a.size));f.write(a.tobytes())
def stub(n,t):
 p=pathlib.Path('fixture/dev/mian/ronova',n.replace('.','/')+'.java')
 p.parent.mkdir(exist_ok=True,parents=True)
 p.write_text("package "+('dev.mian.ronova.'+n).rsplit('.',1)[0]+"; public "+t)
stub('port.LivingEntityRenderState','class LivingEntityRenderState {}')
stub('port.AvatarRenderState','class AvatarRenderState extends LivingEntityRenderState {public int id;public float ageInTicks,bodyRot,walkAnimationSpeed,deathTime;public double x,y,z,distanceToCameraSq;public boolean isInWater,isPassenger,isVisuallySwimming,isAutoSpinAttack,isBaby,isSpectator,isInvisible,isUpsideDown,isCrouching,isUsingItem,isFallFlying;}')
stub('client.look.RonovaLook','class RonovaLook {public static boolean isRonova(dev.mian.ronova.port.AvatarRenderState a){return true;}}')
stub('client.look.LookMode','class LookMode {public static boolean full(net.minecraft.world.entity.Entity e){return true;}}')
stub('client.look.RonovaStyle','enum RonovaStyle {CLASSIC,CELESTIAL; public static RonovaStyle selected=CELESTIAL; public boolean celestial(){return this==CELESTIAL;} public static RonovaStyle of(net.minecraft.world.entity.Entity e){return selected;}}')
stub('Ronova','class Ronova {public static net.minecraft.resources.ResourceLocation id(String v){return null;}}')
stub('client.fx.FxTypes','class FxTypes {public static boolean shadowPass(){return false;} public static net.minecraft.client.renderer.RenderType glowAdd(net.minecraft.resources.ResourceLocation l){return null;}}')
stub('client.fx.Sfx','class Sfx {public static int plays; public static void at(net.minecraft.sounds.SoundEvent s,net.minecraft.world.phys.Vec3 v,float a,float b){plays++;}}')
stub('port.VertexConsumer','''interface VertexConsumer {
 default VertexConsumer addVertex(com.mojang.blaze3d.vertex.PoseStack.Pose p,float x,float y,float z){if(!(Math.abs(x)+Math.abs(y)+Math.abs(z)<30))throw new AssertionError("coordinates");return this;}
 default VertexConsumer setLight(int l){return this;} default VertexConsumer setOverlay(int o){return this;}
 default VertexConsumer setUv(float u,float v){return this;} default VertexConsumer setColor(int r,int g,int b,int a){if(a<0||a>255)throw new Error();return this;}
 default VertexConsumer setNormal(com.mojang.blaze3d.vertex.PoseStack.Pose p,float x,float y,float z){return this;}
}''')
stub('port.SubmitNodeCollector','''interface SubmitNodeCollector{
 interface CustomGeometryRenderer {void render(com.mojang.blaze3d.vertex.PoseStack.Pose ps,VertexConsumer v);}
 default SubmitNodeCollector order(int i){return this;}
 default void submitCustomGeometry(com.mojang.blaze3d.vertex.PoseStack p,net.minecraft.client.renderer.RenderType t,CustomGeometryRenderer r){r.render(null,new VertexConsumer(){});}
}''')
stub('platform.Platform','interface Platform {java.nio.file.Path configDir();}')
stub('platform.Services','class Services {public static final Platform PLATFORM=()->java.nio.file.Path.of("testconfig");}')
