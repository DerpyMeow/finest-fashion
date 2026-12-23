import java.nio.file.*;
import jdk.internal.org.objectweb.asm.*;
import static jdk.internal.org.objectweb.asm.Opcodes.*;
public class Patch {
    static final String pkg = "dev/mian/ronova/client/look/";
    static final String animator = pkg+"CelestialMotion";
    static final String state = "dev/mian/ronova/port/AvatarRenderState";
    static int edits;
    static void patch(String type,String method,int changes)throws Exception{
        edits=0;
        ClassReader reader=new ClassReader(Files.readAllBytes(Path.of("/tmp/ronova-inspect", type+".class")));
        ClassWriter writer=new ClassWriter(reader, ClassWriter.COMPUTE_MAXS);
        ClassVisitor visitor=new ClassVisitor(ASM8,writer){
            @Override public MethodVisitor visitMethod(int flags, String name,String sig,String generic,String[] exceptions){
                MethodVisitor base=super.visitMethod(flags,name,sig,generic,exceptions);
                if(!name.equals(method))return base;
                return new MethodVisitor(ASM8,base){
                    @Override public void visitCode(){
                        super.visitCode();
                        if(name.equals("submitLook")){
                            mv.visitVarInsn(ALOAD,4);
                            mv.visitFieldInsn(GETFIELD,state,"ageInTicks","F");
                            mv.visitMethodInsn(INVOKESTATIC,animator,"frame","(F)V",false);
                            edits++;
                        }
                        if(name.equals("render")){
                            mv.visitVarInsn(ALOAD,1);
                            mv.visitVarInsn(ILOAD,6);
                            mv.visitMethodInsn(INVOKESTATIC,animator,"illuminate","(Ljava/lang/String;I)I",false);
                            mv.visitVarInsn(ISTORE,6);
                            edits++;
                        }
                    }
                    @Override public void visitFieldInsn(int op,String owner,String field,String desc){
                        super.visitFieldInsn(op,owner,field,desc);
                        if(name.equals("render")&&op==GETFIELD&&owner.equals(pkg+"WingMesh$Group")&&field.equals("v")&&desc.equals("[F")){
                            mv.visitVarInsn(ALOAD,1);
                            mv.visitMethodInsn(INVOKESTATIC,animator,"ornament","([FLjava/lang/String;)[F",false);
                            edits++;
                        }
                    }
                    @Override public void visitInsn(int op){
                        if(name.equals("simulate") && op==ARETURN){
                            mv.visitInsn(type.equals("CustomVeil")?ICONST_1:ICONST_0);
                            mv.visitMethodInsn(INVOKESTATIC,animator,"cloth","([[FZ)[[F",false);
                            edits++;
                        }
                        super.visitInsn(op);
                    }
                };
            }
        };
        reader.accept(visitor,0);
        if(edits!=changes)throw new IllegalStateException(type+": "+edits);
        Files.write(Path.of("build",pkg,type+".class"),writer.toByteArray());
        System.out.println(type+"."+method+"   "+edits+" animation calls");
    }
    public static void main(String[] args)throws Exception{
        patch("RonovaLookLayer","submitLook",1);
        patch("WingMesh","render",2);
        patch("CustomDress","simulate",2);
        patch("CustomVeil","simulate",2);
    }
}
