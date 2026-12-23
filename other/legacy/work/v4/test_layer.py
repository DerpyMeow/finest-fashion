import pathlib,zipfile,subprocess,json,hashlib,struct
from pathlib import Path
import numpy as np
v4=next(Path('../..').glob('*V4*jar'))
v3=next(Path('../..').glob('*V3*jar'))
with zipfile.ZipFile(v4) as a,zipfile.ZipFile(v3) as b:
    diff=[n for n in a.namelist() if a.read(n)!=b.read(n)]
    print("V3 to V4",len(diff),"changes")
    print([x for x in diff if x.endswith('.class')])
    assert set(a.namelist())==set(b.namelist())
    assert all(n.startswith(('assets/ronova/','dev/mian/ronova/client/look/')) for n in diff)
    for n in ['sleeveR','sleeveL','bootR','bootL']:
        group=json.loads(a.read('assets/ronova/meshes/custom_wing_mesh.json'))[n]
        verts=np.asarray(group['v']).reshape(-1,8)[:,:3]*16
        assert np.isfinite(verts).all()
        assert np.linalg.norm(verts,axis=1).max()<15
        print(n,len(verts),'vertices',np.min(verts,axis=0).round(2),np.max(verts,axis=0).round(2))
    assert a.read('dev/mian/ronova/client/look/DressSim.class')==Path('sim/dev/mian/ronova/client/look/DressSim.class').read_bytes()
    for n in Path("build").rglob('*.class'):
        assert n.read_bytes()==a.read(n.relative_to('build').as_posix())
    for n in Path("assets").rglob('*'):
        if n.is_file():assert n.read_bytes()==a.read(n.as_posix())
def java(name,body):
    file=Path('harness/src',name.replace('.','/')+'.java')
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_text("package "+name.rsplit('.',1)[0]+";\npublic "+body)
mc='net.minecraft.client.'
port='dev.mian.ronova.port.'
look='dev.mian.ronova.client.look.'
pose='com.mojang.blaze3d.vertex.PoseStack'
java(pose,'''class PoseStack {
    public int top=0; public Pose part=null;
    public static class Pose { public final String key; public Pose(String k){key=k;} }
    public void m_85836_(){ if(top!=0)throw new AssertionError();top++;}
    public void m_85849_(){ if(top!=1||part==null)throw new AssertionError(); top--; part=null; }
}''')
java(mc+'model.geom.ModelPart','''class ModelPart{
    String name;
    public ModelPart(String n){name=n;}
    public void m_104299_(com.mojang.blaze3d.vertex.PoseStack ps){ps.part=new com.mojang.blaze3d.vertex.PoseStack.Pose(name);}
}''')
java(mc+'model.EntityModel','class EntityModel{}')
java(mc+'model.PlayerModel','''class PlayerModel extends EntityModel {''' +
    ''.join(f'public final net.minecraft.client.model.geom.ModelPart f_{i+102811}_=new net.minecraft.client.model.geom.ModelPart("{key}");' for i,key in enumerate(['sleeveR','sleeveL','bootR','bootL']))+'}')
java(mc+'renderer.RenderType','class RenderType{}')
java('net.minecraft.resources.ResourceLocation','class ResourceLocation{}')
java(port+'RenderTypes','class RenderTypes{public static net.minecraft.client.renderer.RenderType armorCutoutNoCull(net.minecraft.resources.ResourceLocation tex){return new net.minecraft.client.renderer.RenderType();}}')
java(port+'VertexConsumer','interface VertexConsumer{}')
java(port+'SubmitNodeCollector','''interface SubmitNodeCollector{
    interface CustomGeometryRenderer { void render(com.mojang.blaze3d.vertex.PoseStack.Pose p,VertexConsumer v); }
    void submitCustomGeometry(com.mojang.blaze3d.vertex.PoseStack ps,net.minecraft.client.renderer.RenderType type, CustomGeometryRenderer cb);
}''')
java(look+'WingMesh','''class WingMesh{
    public static int calls;
    public static WingMesh customWings(){return new WingMesh();}
    public void render(String group,com.mojang.blaze3d.vertex.PoseStack.Pose ps,dev.mian.ronova.port.VertexConsumer v,int light,int ov,int tint,boolean mirror){
        if(!ps.key.equals(group)||light!=122||ov!=123||tint!=124||mirror)throw new AssertionError(group);
        calls++;
    }
}''')
java(look+'RonovaLookLayer','''class RonovaLookLayer{
    static net.minecraft.resources.ResourceLocation CUSTOM_WING=new net.minecraft.resources.ResourceLocation();
    public net.minecraft.client.model.EntityModel m_117386_(){return new net.minecraft.client.model.PlayerModel();}
    public void pieces(com.mojang.blaze3d.vertex.PoseStack ps, dev.mian.ronova.port.SubmitNodeCollector col,int a,int b,int overlay,int tint,int c,int d,int light){}
    public static void main(String[] args){
        var ps=new com.mojang.blaze3d.vertex.PoseStack();
        new RonovaLookLayer().pieces(ps,(stack,r,callback)->callback.render(stack.part,null),0,0,123,124,0,0,122);
        if(ps.top!=0||WingMesh.calls!=4)throw new AssertionError();
        System.out.println("All four render callbacks executed on expected model parts. Verified texture pass arguments and balanced stack.");
    }
}''')
subprocess.run(['java','-m','jdk.compiler/com.sun.tools.javac.Main','-d','harness/test',*map(str,Path('harness/src').rglob('*.java'))],check=True)
subprocess.run(['java','--add-exports','java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED','--add-exports','java.base/jdk.internal.org.objectweb.asm.tree=ALL-UNNAMED','Extract.java',str(v4)],check=True)
subprocess.run(['java','-Xverify:all','-cp','harness/test',look+'RonovaLookLayer'],check=True)
