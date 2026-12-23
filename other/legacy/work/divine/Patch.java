import java.nio.file.*;
import jdk.internal.org.objectweb.asm.*;
class Patch implements Opcodes {
 static final String C="dev/mian/ronova/client/",L=C+"look/", P=L+"Presence", M=L+"CelestialMotion", R="Ldev/mian/ronova/port/", E="Lnet/minecraft/world/entity/LivingEntity;", S="Lcom/mojang/blaze3d/vertex/PoseStack;";
 static int count;
 static void patch(String type,int expected)throws Exception{
  String file=C+type+".class";
  ClassReader r=new ClassReader(Files.readAllBytes(Path.of(file)));
  ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);count=0;
  r.accept(new ClassVisitor(ASM8,w){
   public MethodVisitor visitMethod(int flags,String n,String sig,String gen,String[] exceptions){
    MethodVisitor orig=super.visitMethod(flags,n,sig,gen,exceptions);
    if(!java.util.Set.of("ronova$ashCollapse","ronova$castArm","submitLook","clear","onGrant","vertex","draw","drawVeil","drawClip","drawClasps").contains(n))return orig;
    return new MethodVisitor(ASM8,orig){
     boolean grant=false;
     void call(String cls,String name,String desc){mv.visitMethodInsn(INVOKESTATIC,cls,name,desc,false);count++;}
     void refs(int... slots){for(int i:slots)mv.visitVarInsn(ALOAD,i);}
     public void visitCode(){
      super.visitCode();
      if(type.equals("look/WingPhysics")&&n.equals("clear"))call(P,"clear","()V");
      if(type.equals("look/WingMesh")&&n.equals("vertex")){
       mv.visitVarInsn(ILOAD,4);refs(0);mv.visitVarInsn(ILOAD,1);
       call(M,"surfaceLight","(I[FI)I");mv.visitVarInsn(ISTORE,4);
      }
      if(type.startsWith("look/Custom")&&n.startsWith("draw")){
       int i=(n.equals("draw")||n.equals("drawVeil"))?4:3;
       mv.visitVarInsn(ILOAD,i);refs(0);mv.visitIntInsn(BIPUSH,i==3?7:n.equals("draw")?5:6);
       call(M,"lamp","(IL"+L+"RonovaStyle;I)I");mv.visitVarInsn(ISTORE,i);
      }
     }
     public void visitVarInsn(int op,int slot){
      super.visitVarInsn(op,slot);
      if(n.equals("ronova$castArm")&&op==ASTORE&&slot==8){refs(1,8);call(P,"pose","("+E+"Lnet/minecraft/client/model/PlayerModel;)V");}
     }
     public void visitMethodInsn(int op,String owner,String name,String desc,boolean itf){
      super.visitMethodInsn(op,owner,name,desc,itf);
      if(n.equals("ronova$ashCollapse")&&name.equals("hidePeeker")){
       refs(8,1,4);call(P,"start","("+R+"LivingEntityRenderState;"+E+S+")V");
      }
      if(n.equals("ronova$castArm")&&name.equals("apply")&&owner.endsWith("/CastArmPose")){
       mv.visitInsn(DUP);refs(1);call(P,"casting","(Z"+E+")V");
      }
      if(n.equals("submitLook")&&owner.equals(M)&&name.equals("frame")){
       refs(4,8,1,2);call(P,"layer","("+R+"AvatarRenderState;L"+L+"RonovaStyle;"+S+R+"SubmitNodeCollector;)V");
      }
      if(n.equals("onGrant")&&!grant&&name.equals("entityId")&&desc.equals("()I")){
       grant=true;mv.visitInsn(DUP);call(P,"grant","(I)V");
      }
     }
    };
   }
  },0);
  if(count!=expected)throw new Error(type+" "+count);
  Path out=Path.of("build",file); Files.createDirectories(out.getParent());Files.write(out,w.toByteArray());System.out.println(type+" "+count);
 }
 public static void main(String[] args)throws Exception{
  patch("mixin/LivingEntityRendererMixin",1);patch("mixin/PlayerModelMixin",2);
  patch("look/RonovaLookLayer",1);patch("look/WingPhysics",1);patch("fx/TransformFx",1);
  patch("look/WingMesh",1);patch("look/CustomDress",2);patch("look/CustomVeil",2);
 }
}
