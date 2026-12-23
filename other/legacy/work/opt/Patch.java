import java.nio.file.*;
import jdk.internal.org.objectweb.asm.*;
import jdk.internal.org.objectweb.asm.tree.*;
class Patch implements Opcodes{
 static final String base="dev/mian/ronova/client/look/", fast=base+"Fast", geom="Ldev/mian/ronova/port/SubmitNodeCollector$CustomGeometryRenderer;";
 static MethodInsnNode call(String n,String desc){return new MethodInsnNode(INVOKESTATIC,fast,n,desc,false);}
 static void patch(String name,int expected)throws Exception{
  Path path=Path.of(base+name+".class");
  ClassReader reader=new ClassReader(Files.readAllBytes(path));
  ClassNode cn=new ClassNode();reader.accept(cn,0);
  int count=0;boolean veil=name.equals("CustomVeil");
  for(MethodNode m:cn.methods){
   InsnList list=m.instructions;
   for(AbstractInsnNode node:list.toArray()){
    if(name.equals("WingMesh")&&(m.name.equals("render")||m.name.equals("renderBoth"))&&node instanceof FieldInsnNode f&&f.name.equals("q")&&node.getOpcode()==GETFIELD){
     list.insert(node,call(m.name.equals("renderBoth")?"glowFaces":"faces","([I)[I"));count++;
    }
    if(name.equals("RonovaLookLayer")&&node instanceof MethodInsnNode target&&target.name.equals("submitCustomGeometry")&&target.desc.endsWith(geom+")V")){
     list.insertBefore(node,call("wrap","("+geom+")"+geom));count++;
    }
    if(!name.startsWith("Custom"))continue;
    if(m.name.startsWith("draw")&&node instanceof MethodInsnNode q&&q.name.equals("q")&&q.desc.equals("()[I")){
     list.insert(node,call("faces","([I)[I"));count++;
    }
    if(!m.name.equals("simulate"))continue;
    if(node.getOpcode()==NEWARRAY&&node.getPrevious().getOpcode()==IMUL&&node.getPrevious().getPrevious().getPrevious().getOpcode()==IDIV){
     list.insertBefore(node,new VarInsnNode(ALOAD,veil?5:4));
     list.set(node,call("allocate","(IL"+base+"RonovaStyle;)[F"));count++;
    }
    if(node instanceof MethodInsnNode step&&step.name.equals("step")&&step.owner.equals(base+"DressSim")){
     // Consume the exact arguments that were prepared by the original renderer.
     list.insertBefore(step,new InsnNode(veil?ICONST_1:ICONST_0));
     list.insertBefore(step,call("sample","(L"+step.owner+";"+step.desc.substring(1,step.desc.length()-2)+"Z)[[F"));
     var v=step;
     AbstractInsnNode cursor=v;
     while(cursor!=null&&cursor.getOpcode()!=ARETURN){
      var after=cursor.getNext();
      if(!(cursor instanceof LabelNode))list.remove(cursor);
      cursor=after;
     }
     if(cursor==null)throw new AssertionError();
     count++;break;
    }
   }
  }
  if(count!=expected)throw new Error(name+" got "+count);
  var w=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
  cn.accept(w); Files.write(Path.of("build").resolve(path),w.toByteArray());
  System.out.println("Updated "+name+" "+count);
 }
 static void adapter()throws Exception{
  String iface="dev/mian/ronova/port/VertexConsumer",owner=iface+"$Builder",vc="L"+iface+";", vanilla="Lcom/mojang/blaze3d/vertex/VertexConsumer;";
  String path=owner+".class";
  ClassReader reader=new ClassReader(Files.readAllBytes(Path.of(path)));
  ClassWriter w=new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
  reader.accept(w,0);
  var m=w.visitMethod(ACC_PUBLIC,"celestial21$entity","()"+vc,null,null);m.visitCode();
  m.visitVarInsn(ALOAD,0);m.visitVarInsn(ALOAD,0);m.visitFieldInsn(GETFIELD,owner,"order","[I");
  m.visitVarInsn(ALOAD,0);m.visitFieldInsn(GETFIELD,owner,"out",vanilla);
  m.visitMethodInsn(INVOKESTATIC,base+"Direct","choose","("+vc+"[I"+vanilla+")"+vc,false);
  m.visitInsn(ARETURN);m.visitMaxs(0,0);m.visitEnd();w.visitEnd();
  Path dst=Path.of("build",path);Files.createDirectories(dst.getParent());Files.write(dst,w.toByteArray());
 }
 public static void main(String[] args)throws Exception{
  adapter();patch("WingMesh",2);patch("CustomDress",4);patch("CustomVeil",4);patch("RonovaLookLayer",18);
 }
}
