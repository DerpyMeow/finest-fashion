package dev.mian.ronova.client.look;
import dev.mian.ronova.port.VertexConsumer;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import java.nio.*;
import java.nio.file.*;
public class Pipeline {
 static int count;
 public static void main(String[] args)throws Exception{
  com.mojang.blaze3d.vertex.VertexConsumer out=(x,y,z,r,g,b,a,u,v,overlay,light,nx,ny,nz)->{
   if(overlay!=655360||light!=15728880||Math.round(r*255)!=171||b!=1||Math.round(g*255)!=127||a!=1)throw new AssertionError();
   if(!Float.isFinite(x+y+z+u+v+nx+ny+nz))throw new AssertionError("invalid vertex");
   count++;
  };
  var format=new VertexFormat();
  var builder=(VertexConsumer.Builder)VertexConsumer.of(out,format);
  format.n=3;var other=(VertexConsumer.Builder)VertexConsumer.of(out,format);
  assert other.celestial21$entity()==other;
  assert builder.celestial21$entity() instanceof Direct;
  var pose=new PoseStack.Pose();Fast.begin(true,4);
  try(var files=Files.newDirectoryStream(Path.of("."),"S*.q")){
   for(Path path:files){
    var qs=ByteBuffer.wrap(Files.readAllBytes(path)).asIntBuffer();
    int[] ids=new int[qs.remaining()];qs.get(ids);
    var vs=ByteBuffer.wrap(Files.readAllBytes(Path.of(path.toString().replace(".q",".v")))).asFloatBuffer();
    float[] f=new float[vs.remaining()];vs.get(f);
    var layer=Fast.wrap((ps,v)->{
     assert v instanceof Direct;
     for(int k:Fast.faces(ids)){
      int i=8*k;
      v.addVertex(ps,f[i],f[i+1],f[i+2]).setColor(0xffab7fff).setUv(f[i+3],f[i+4]).setOverlay(655360).setLight(15728880).setNormal(ps,f[i+5],f[i+6],f[i+7]);
     }
    });
    Fast.begin(false,0);layer.render(pose,builder);assert !Fast.current; Fast.begin(true,4);
   }
  }
  assert count==264596;
  System.out.println("Entity vertices passed "+count+", nonstandard layout fallback passed");
 }
}
