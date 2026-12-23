import java.nio.file.*;
import java.util.jar.*;
import jdk.internal.org.objectweb.asm.*;
import jdk.internal.org.objectweb.asm.tree.*;
class Extract {
  public static void main(String[] args)throws Exception{
    String path="dev/mian/ronova/client/look/RonovaLookLayer.class";
    Path mock=Path.of("harness/test",path);
    var jar=new JarFile(args[0]);
    ClassNode actual=new ClassNode(),harness=new ClassNode();
    new ClassReader(jar.getInputStream(jar.getEntry(path))).accept(actual,0);
    new ClassReader(Files.readAllBytes(mock)).accept(harness,0);
    var test=harness.methods.stream().filter(m->m.name.equals("pieces")).findFirst().get();
    test.instructions.clear(); int pops=0;
    for(MethodNode m:actual.methods){
        if (m.name.startsWith("celestial$"))harness.methods.add(m);
        if (m.name.equals("submitSkirt")){
           boolean piece=false;
           for(AbstractInsnNode n:m.instructions){
              if(piece)test.instructions.add(n.clone(null));
              if(n instanceof MethodInsnNode call){
                if(call.name.equals("m_252880_"))piece=true;
                if(piece&&call.name.equals("m_85849_")&&++pops==4)break;
              }
           }
        }
    }
    if(pops!=4)throw new AssertionError();
    test.instructions.add(new InsnNode(Opcodes.RETURN));
    ClassWriter out=new ClassWriter(ClassWriter.COMPUTE_MAXS);
    harness.accept(out);
    Files.write(mock,out.toByteArray());
  }
}
