package testbed;
import java.lang.instrument.*;
import java.security.ProtectionDomain;
import java.util.jar.JarFile;
import org.objectweb.asm.*;

/** Java agent of testbed.py: keeps a test game on the chosen monitor and on the chosen graphics card. Never part of Finest Fashion. */
public final class Testbed implements ClassFileTransformer{
 public static void premain(String place,Instrumentation in)throws Exception{in.appendToBootstrapClassLoaderSearch(new JarFile(place));in.addTransformer(new Testbed());}
 static final String P="testbed/Place";
 @Override public byte[] transform(ClassLoader l,String name,Class<?> c,ProtectionDomain d,byte[] b){
  boolean glfw="org/lwjgl/glfw/GLFW".equals(name),gl="org/lwjgl/opengl/GL".equals(name);if(!glfw&&!gl)return null;
  try{var r=new ClassReader(b);var w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);var self=Type.getObjectType(name);
   r.accept(new ClassVisitor(Opcodes.ASM9,w){@Override public MethodVisitor visitMethod(int a,String n,String t,String s,String[] e){
    var v=super.visitMethod(a,n,t,s,e);
    if(glfw&&n.equals("glfwGetPrimaryMonitor"))return new MethodVisitor(Opcodes.ASM9,v){@Override public void visitInsn(int o){if(o==Opcodes.LRETURN){super.visitInsn(Opcodes.POP2);visitLdcInsn(self);visitMethodInsn(Opcodes.INVOKESTATIC,P,"monitor","(Ljava/lang/Class;)J",false);}super.visitInsn(o);}};
    if(glfw&&n.equals("glfwCreateWindow"))return new MethodVisitor(Opcodes.ASM9,v){
     @Override public void visitCode(){super.visitCode();visitLdcInsn(self);visitMethodInsn(Opcodes.INVOKESTATIC,P,"before","(Ljava/lang/Class;)V",false);}
     @Override public void visitInsn(int o){if(o==Opcodes.LRETURN){super.visitInsn(Opcodes.DUP2);visitLdcInsn(self);visitMethodInsn(Opcodes.INVOKESTATIC,P,"after","(JLjava/lang/Class;)V",false);}super.visitInsn(o);}};
    if(gl&&n.equals("createCapabilities"))return new MethodVisitor(Opcodes.ASM9,v){@Override public void visitInsn(int o){if(o==Opcodes.ARETURN){visitLdcInsn(self);visitMethodInsn(Opcodes.INVOKESTATIC,P,"card","(Ljava/lang/Class;)V",false);}super.visitInsn(o);}};
    return v;}},0);return w.toByteArray();
  }catch(Throwable t){t.printStackTrace();Runtime.getRuntime().halt(7);return null;}
 }
}
