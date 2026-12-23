import java.nio.file.*;
import jdk.internal.org.objectweb.asm.*;
class Patch implements Opcodes {
 static final String root="dev/mian/ronova/";
 static void attach(String cls,String method,String type,String hook)throws Exception{
  String path=root+cls+".class";
  ClassReader r=new ClassReader(Files.readAllBytes(Path.of(path)));
  ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);
  int[] count={0};
  r.accept(new ClassVisitor(ASM8,w){
   public MethodVisitor visitMethod(int flags,String name,String desc,String sig,String[] ex){
    MethodVisitor orig=super.visitMethod(flags,name,desc,sig,ex);
    if(!name.equals(method)||!desc.equals("()V"))return orig;
    return new MethodVisitor(ASM8,orig){
     public void visitInsn(int op){
      if(op==RETURN){mv.visitMethodInsn(INVOKESTATIC,root+type,hook,"()V",false);count[0]++;}
      super.visitInsn(op);
     }
    };
   }
  },0);
  if(count[0]!=1)throw new AssertionError(cls);
  Path out=Path.of("build",path); Files.createDirectories(out.getParent());Files.write(out,w.toByteArray());
 }
 public static void main(String[] args)throws Exception{
  attach("ability/Abilities","<clinit>","ability/Verdict","install");
  attach("RonovaStatus","register","ability/Verdict","events");
  attach("client/RonovaKeys","register","client/VerdictKey","install");
 }
}
