import java.nio.file.*;
import jdk.internal.org.objectweb.asm.*;
import jdk.internal.org.objectweb.asm.tree.*;
import jdk.internal.org.objectweb.asm.tree.analysis.*;
class Integrity {
    public static void main(String[] args)throws Exception{
        for (Path file:Files.walk(Path.of("build")).filter(path->path.toString().endsWith(".class")).toList()){
            ClassNode cls=new ClassNode();
            new ClassReader(Files.readAllBytes(file)).accept(cls,ClassReader.EXPAND_FRAMES);
            if(cls.version!=61)throw new AssertionError("Not Java 17");
            for(MethodNode method:cls.methods){
                new Analyzer<BasicValue>(new BasicVerifier()).analyze(cls.name,method);
            }
            System.out.println(cls.name+" "+cls.methods.size()+" verified methods");
        }
    }
}
