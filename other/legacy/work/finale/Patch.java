import java.nio.file.*;
import java.util.zip.*;
import jdk.internal.org.objectweb.asm.*;
class Patch implements Opcodes {
 static final String root="dev/mian/ronova/",pose=root+"client/look/DecreePose";
 static void attach(ZipFile z,String cls,int expected)throws Exception{
  String path=root+cls+".class";
  ClassReader r=new ClassReader(z.getInputStream(z.getEntry(path)));
  ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);
  int[] count={0};
  r.accept(new ClassVisitor(ASM8,w){
   public MethodVisitor visitMethod(int flags,String n,String desc,String sig,String[] ex){
    var orig=super.visitMethod(flags,n,desc,sig,ex);
    if(!java.util.Set.of("register","clearAll","sample","ronova$castArm").contains(n))return orig;
    return new MethodVisitor(ASM8,orig){
     void call(String name,String desc){mv.visitMethodInsn(INVOKESTATIC,pose,name,desc,false);count[0]++;}
     public void visitCode(){
      super.visitCode();
      if(n.equals("clearAll"))call("clear","()V");
     }
     public void visitInsn(int op){
      if(op==RETURN&&n.equals("register")){
       mv.visitFieldInsn(GETSTATIC,root+cls,"HANDLERS","Ljava/util/Map;");
       call("install","(Ljava/util/Map;)V");
      }
      super.visitInsn(op);
     }
     public void visitFieldInsn(int op,String owner,String name,String d){
      super.visitFieldInsn(op,owner,name,d);
      if(n.equals("sample")&&op==PUTFIELD&&name.equals("first")){
       mv.visitVarInsn(ALOAD,0);mv.visitVarInsn(ALOAD,1);
       call("body","(L"+root+"client/look/Presence;L"+root+"port/AvatarRenderState;)V");
      }
     }
     public void visitMethodInsn(int op,String owner,String name,String d,boolean itf){
      super.visitMethodInsn(op,owner,name,d,itf);
      if(n.equals("ronova$castArm")&&owner.endsWith("/CastArmPose")&&name.equals("apply")){
       mv.visitInsn(DUP);mv.visitVarInsn(ALOAD,1);mv.visitVarInsn(ALOAD,8);mv.visitVarInsn(FLOAD,4);
       call("pose","(ZLnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/client/model/PlayerModel;F)V");
      }
     }
    };
   }
  },0);
  if(count[0]!=expected)throw new AssertionError(cls+count[0]);
  Path out=Path.of("build",path);Files.createDirectories(out.getParent());Files.write(out,w.toByteArray());
 }
 public static void main(String[] args)throws Exception{
  try(var z=new ZipFile("src.jar")){
   attach(z,"client/fx/ClientFx",2);
   attach(z,"client/mixin/PlayerModelMixin",1);
   attach(z,"client/look/Presence",1);
  }
 }
}
