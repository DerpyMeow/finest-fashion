import java.nio.file.*;
import jdk.internal.org.objectweb.asm.*;
import static jdk.internal.org.objectweb.asm.Opcodes.*;
public class Patch {
    static final String pkg = "dev/mian/ronova/client/look/";
    static final String animator = pkg+"CelestialMotion";
    static final String state = "dev/mian/ronova/port/AvatarRenderState";
    static final String ownerClass=pkg+"RonovaLookLayer",wing=pkg+"WingMesh";
    static final String port="dev/mian/ronova/port/",stack="com/mojang/blaze3d/vertex/PoseStack";
    static final String player="net/minecraft/client/model/PlayerModel",limb="net/minecraft/client/model/geom/ModelPart";
    static final String collector=port+"SubmitNodeCollector",geometry=collector+"$CustomGeometryRenderer";
    static final String tex="Lnet/minecraft/resources/ResourceLocation;",rt="Lnet/minecraft/client/renderer/RenderType;";
    static final String[] groups={"sleeveR","sleeveL","bootR","bootL"};
    static final String head="L"+wing+";III";
    static final String tail="L"+stack+"$Pose;L"+port+"VertexConsumer;";
    static final String signature="("+head+tail+")V";
    static final Handle factory=new Handle(H_INVOKESTATIC,"java/lang/invoke/LambdaMetafactory","metafactory",
      "(Ljava/lang/invoke/MethodHandles$Lookup;Ljava/lang/String;Ljava/lang/invoke/MethodType;Ljava/lang/invoke/MethodType;Ljava/lang/invoke/MethodHandle;Ljava/lang/invoke/MethodType;)Ljava/lang/invoke/CallSite;",false);
    static void callbacks(ClassVisitor out){
        for(String group:groups){
            MethodVisitor c=out.visitMethod(ACC_PRIVATE|ACC_STATIC|ACC_SYNTHETIC,"celestial$"+group,signature,null,null);
            c.visitCode();
            c.visitVarInsn(ALOAD,0);
            c.visitLdcInsn(group);
            c.visitVarInsn(ALOAD,4);
            c.visitVarInsn(ALOAD,5);
            c.visitVarInsn(ILOAD,1);
            c.visitVarInsn(ILOAD,2);
            c.visitVarInsn(ILOAD,3);
            c.visitInsn(ICONST_0);
            c.visitMethodInsn(INVOKEVIRTUAL,wing,"render","(Ljava/lang/String;"+tail+"IIIZ)V",false);
            c.visitInsn(RETURN);
            c.visitMaxs(0,0);
            c.visitEnd();
        }
    }
    // The skirt stage is full-look only. Its inverse offsets restore the unposed
    // root immediately before applying the torso. Bind four additional parts there.
    static void layers(MethodVisitor m){
        Type draw=Type.getMethodType("("+tail+")V");
        for(int i=0;i<groups.length;i++){
            m.visitVarInsn(ALOAD,1);
            m.visitMethodInsn(INVOKEVIRTUAL,stack,"m_85836_","()V",false);
            m.visitVarInsn(ALOAD,0);
            m.visitMethodInsn(INVOKEVIRTUAL,ownerClass,"m_117386_","()Lnet/minecraft/client/model/EntityModel;",false);
            m.visitTypeInsn(CHECKCAST,player);
            m.visitFieldInsn(GETFIELD,player,"f_"+(102811+i)+"_","L"+limb+";");
            m.visitVarInsn(ALOAD,1);
            m.visitMethodInsn(INVOKEVIRTUAL,limb,"m_104299_","(L"+stack+";)V",false);
            m.visitVarInsn(ALOAD,2);
            m.visitVarInsn(ALOAD,1);
            m.visitFieldInsn(GETSTATIC,ownerClass,"CUSTOM_WING",tex);
            m.visitMethodInsn(INVOKESTATIC,port+"RenderTypes","armorCutoutNoCull","("+tex+")"+rt,false);
            m.visitMethodInsn(INVOKESTATIC,wing,"customWings","()L"+wing+";",false);
            m.visitVarInsn(ILOAD,9);
            m.visitVarInsn(ILOAD,5);
            m.visitVarInsn(ILOAD,6);
            Handle h=new Handle(H_INVOKESTATIC,ownerClass,"celestial$"+groups[i],signature,false);
            m.visitInvokeDynamicInsn("render","("+head+")L"+geometry+";",factory,draw,h,draw);
            m.visitMethodInsn(INVOKEINTERFACE,collector,"submitCustomGeometry","(L"+stack+";"+rt+"L"+geometry+";)V",true);
            m.visitVarInsn(ALOAD,1);
            m.visitMethodInsn(INVOKEVIRTUAL,stack,"m_85849_","()V",false);
        }
    }

    static int edits;
    static void patch(String type,String method,int changes)throws Exception{
        edits=0;
        ClassReader reader=new ClassReader(Files.readAllBytes(Path.of("/tmp/ronova-inspect", type+".class")));
        ClassWriter writer=new ClassWriter(reader, ClassWriter.COMPUTE_MAXS);
        ClassVisitor visitor=new ClassVisitor(ASM8,writer){
            @Override public void visitEnd(){
                if (type.equals("RonovaLookLayer")) callbacks(cv);
                super.visitEnd();
            }
            @Override public MethodVisitor visitMethod(int flags, String name,String sig,String generic,String[] exceptions){
                MethodVisitor base=super.visitMethod(flags,name,sig,generic,exceptions);
                if(type.equals("RonovaLookLayer")&&name.equals("submitSkirt")){
                   return new MethodVisitor(ASM8,base){
                      boolean bound;
                      @Override public void visitMethodInsn(int op,String cls,String methodName,String desc,boolean itf){
                          super.visitMethodInsn(op,cls,methodName,desc,itf);
                          if(!bound && op==INVOKEVIRTUAL && cls.equals(stack) && methodName.equals("m_252880_")){
                              layers(mv); edits++; bound=true;
                          }
                      }
                   };
                }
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
        patch("RonovaLookLayer","submitLook",2);
        patch("WingMesh","render",2);
        patch("CustomDress","simulate",2);
        patch("CustomVeil","simulate",2);
    }
}
