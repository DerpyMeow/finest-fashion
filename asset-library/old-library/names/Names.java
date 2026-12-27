import com.sun.source.tree.*;
import com.sun.source.util.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import java.util.stream.*;
import javax.lang.model.element.*;
import javax.lang.model.type.*;
import javax.lang.model.util.*;
import javax.tools.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;

/** Development helper, never part of the mod. names.py explains the commands. */
public final class Names {
    static Map<String,String> table(String file)throws IOException{
        var m=new HashMap<String,String>();
        for(String l:Files.readAllLines(Path.of(file))){int t=l.indexOf('\t');m.put(l.substring(0,t),l.substring(t+1));}
        return m;
    }
    public static void main(String[] a)throws Exception{
        if(a[0].equals("jars"))jars(table(a[1]),Path.of(a[2]),Arrays.asList(a).subList(3,a.length));
        else if(a[0].equals("api"))api(Path.of(a[1]),Path.of(a[2]),Files.readAllLines(Path.of(a[3])));
        else srg(table(a[1]),Path.of(a[2]),Path.of(a[3]),Files.readString(Path.of(a[4])));
    }
    /** Copies of the game's libraries with readable member names. */
    static void jars(Map<String,String> plain,Path out,List<String> in)throws IOException{
        Files.createDirectories(out);
        var names=new Remapper(){
            String of(String n){return plain.getOrDefault(n,n);}
            @Override public String mapMethodName(String o,String n,String d){return of(n);}
            @Override public String mapFieldName(String o,String n,String d){return of(n);}
            @Override public String mapInvokeDynamicMethodName(String n,String d){return of(n);}
            @Override public String mapRecordComponentName(String o,String n,String d){return of(n);}
        };
        for(String f:in)try(var z=new JarFile(f);var o=new JarOutputStream(new BufferedOutputStream(Files.newOutputStream(out.resolve(Path.of(f).getFileName()))))){
            for(var e:Collections.list(z.entries())){
                if(!e.getName().endsWith(".class"))continue;
                var w=new ClassWriter(0);
                new ClassReader(z.getInputStream(e).readAllBytes()).accept(new ClassRemapper(w,names),0);
                o.putNextEntry(new JarEntry(e.getName()));o.write(w.toByteArray());o.closeEntry();
            }
        }
    }
    /**
     * Writes the compile-only interface of the game: every class the mod touches, with the members it uses and nothing inside them.
     * wanted: "class", or "class member descriptor". in: folder of the original class files.
     */
    static void api(Path in,Path out,List<String> wanted)throws IOException{
        var use=new TreeMap<String,Set<String>>();
        for(String l:wanted){String[] p=l.split(" ");use.computeIfAbsent(p[0],k->new HashSet<>());if(p.length>2)use.get(p[0]).add(p[1]+p[2]);}
        try(var o=new JarOutputStream(new BufferedOutputStream(Files.newOutputStream(out)))){
            for(var e:use.entrySet()){
                Path f=in.resolve(e.getKey()+".class");
                var w=new ClassWriter(0);var r=new ClassReader(Files.readAllBytes(f));
                r.accept(new ClassVisitor(Opcodes.ASM9,w){
                    @Override public void visitSource(String s,String d){}
                    @Override public void visitInnerClass(String n,String outer,String name,int access){if(use.containsKey(n))super.visitInnerClass(n,outer,name,access);}
                    @Override public void visitNestHost(String n){}
                    @Override public void visitNestMember(String n){}
                    @Override public void visitPermittedSubclass(String n){}
                    @Override public void visitOuterClass(String c,String n,String d){}
                    @Override public RecordComponentVisitor visitRecordComponent(String n,String d,String s){return null;}
                    @Override public FieldVisitor visitField(int access,String n,String d,String s,Object v){
                        return e.getValue().contains(n+d)?super.visitField(access,n,d,s,v):null;}
                    @Override public MethodVisitor visitMethod(int access,String n,String d,String s,String[] x){
                        if(!e.getValue().contains(n+d))return null;
                        // Exceptions nobody here catches would only pull in more classes.
                        if(x!=null)x=Arrays.stream(x).filter(t->t.startsWith("java/")||use.containsKey(t)).toArray(String[]::new);
                        var m=super.visitMethod(access,n,d,s,x);
                        if((access&(Opcodes.ACC_ABSTRACT|Opcodes.ACC_NATIVE))!=0)return m;
                        return new MethodVisitor(Opcodes.ASM9){
                            {mv=null;}
                            @Override public AnnotationVisitor visitAnnotationDefault(){return m.visitAnnotationDefault();}
                            @Override public void visitEnd(){
                                m.visitCode();m.visitInsn(Opcodes.ACONST_NULL);m.visitInsn(Opcodes.ATHROW);
                                int size=((access&Opcodes.ACC_STATIC)!=0?0:1);for(Type t:Type.getArgumentTypes(d))size+=t.getSize();
                                m.visitMaxs(1,size);m.visitEnd();
                            }
                        };
                    }
                },ClassReader.SKIP_CODE|ClassReader.SKIP_DEBUG);
                var entry=new JarEntry(e.getKey()+".class");entry.setTime(1766361600000L);
                o.putNextEntry(entry);o.write(w.toByteArray());o.closeEntry();
            }
        }
    }
    /** Turns readable sources into the names of the running game. The compiler decides what each word means. */
    static void srg(Map<String,String> table,Path in,Path out,String classpath)throws IOException{
        var tool=ToolProvider.getSystemJavaCompiler();var found=new DiagnosticCollector<JavaFileObject>();
        try(var files=tool.getStandardFileManager(found,null,null);var walk=Files.walk(in)){
            var sources=walk.filter(p->p.toString().endsWith(".java")).sorted().toList();
            var task=(JavacTask)tool.getTask(null,files,found,List.of("-proc:none","--release","17","-encoding","UTF-8","-cp",classpath),null,files.getJavaFileObjectsFromPaths(sources));
            var units=new ArrayList<CompilationUnitTree>();task.parse().forEach(units::add);task.analyze();
            var bad=found.getDiagnostics().stream().filter(d->d.getKind()==Diagnostic.Kind.ERROR).toList();
            if(!bad.isEmpty()){bad.stream().limit(60).forEach(d->System.out.println(Path.of(d.getSource().toUri()).getFileName()+":"+d.getLineNumber()+": "+d.getMessage(Locale.ENGLISH)));System.exit(1);}
            var trees=Trees.instance(task);var types=task.getTypes();var elements=task.getElements();var place=trees.getSourcePositions();
            for(var unit:units){
                String text=unit.getSourceFile().getCharContent(true).toString();var changes=new TreeMap<Long,String[]>();
                new TreePathScanner<Void,Void>(){
                    String key(ExecutableElement m){
                        return ((TypeElement)m.getEnclosingElement()).getQualifiedName()+"."+m.getSimpleName()+"("+m.getParameters().stream().map(p->types.erasure(p.asType()).toString().replaceAll("@\\S+ ","")).collect(Collectors.joining(","))+")";
                    }
                    String name(Element e){
                        if(e==null)return null;
                        if(e instanceof VariableElement v&&(v.getKind()==ElementKind.FIELD||v.getKind()==ElementKind.ENUM_CONSTANT)&&v.getEnclosingElement() instanceof TypeElement t)return table.get(t.getQualifiedName()+"."+v.getSimpleName());
                        if(!(e instanceof ExecutableElement m)||m.getKind()!=ElementKind.METHOD)return null;
                        String s=table.get(key(m));if(s!=null)return s;
                        if(m.getModifiers().contains(Modifier.STATIC))return null;
                        return above(m,(TypeElement)m.getEnclosingElement(),(TypeElement)m.getEnclosingElement());
                    }
                    String above(ExecutableElement m,TypeElement at,TypeElement of){
                        for(TypeMirror t:types.directSupertypes(at.asType())){
                            var c=(TypeElement)types.asElement(t);
                            for(Element x:c.getEnclosedElements())if(x instanceof ExecutableElement q&&q.getSimpleName().equals(m.getSimpleName())&&elements.overrides(m,q,of)){String s=table.get(key(q));if(s!=null)return s;}
                            String s=above(m,c,of);if(s!=null)return s;
                        }
                        return null;
                    }
                    void change(long at,String from,Element e){
                        String to=name(e);if(to==null||to.equals(from))return;
                        if(!text.startsWith(from,(int)at))throw new IllegalStateException("Lost my place at "+from+" in "+unit.getSourceFile().getName()+" near "+text.substring((int)Math.max(0,at-20),(int)at+20));
                        changes.put(at,new String[]{from,to});
                    }
                    @Override public Void visitMemberSelect(MemberSelectTree t,Void v){
                        String n=t.getIdentifier().toString();change(place.getEndPosition(unit,t)-n.length(),n,trees.getElement(getCurrentPath()));return super.visitMemberSelect(t,v);}
                    @Override public Void visitMemberReference(MemberReferenceTree t,Void v){
                        String n=t.getName().toString();if(!n.equals("<init>")&&!n.equals("new"))change(place.getEndPosition(unit,t)-n.length(),n,trees.getElement(getCurrentPath()));return super.visitMemberReference(t,v);}
                    @Override public Void visitIdentifier(IdentifierTree t,Void v){
                        change(place.getStartPosition(unit,t),t.getName().toString(),trees.getElement(getCurrentPath()));return super.visitIdentifier(t,v);}
                    @Override public Void visitMethod(MethodTree t,Void v){
                        String n=t.getName().toString();Element e=trees.getElement(getCurrentPath());
                        if(!n.equals("<init>")&&name(e)!=null){
                            int at=(int)place.getEndPosition(unit,t.getReturnType());while(!text.startsWith(n,at)||Character.isJavaIdentifierPart(text.charAt(at-1)))at++;
                            change(at,n,e);
                        }
                        return super.visitMethod(t,v);}
                }.scan(unit,null);
                var b=new StringBuilder();int at=0;
                for(var c:changes.entrySet()){b.append(text,at,c.getKey().intValue()).append(c.getValue()[1]);at=c.getKey().intValue()+c.getValue()[0].length();}
                b.append(text.substring(at));
                Path to=out.resolve(in.toAbsolutePath().relativize(Path.of(unit.getSourceFile().toUri())).toString());Files.createDirectories(to.getParent());
                if(!Files.exists(to)||!Files.readString(to).equals(b.toString()))Files.writeString(to,b.toString());
            }
        }
    }
}
