package dev.mian.ronova.client.look;
import java.io.*;
import java.nio.file.*;
import java.util.*;
public class PerfCheck {
 public static void main(String[] args)throws Exception{
   if(Fast.data.length!=21)throw new Error("lod");
   System.out.printf("preset %d, ",Fast.quality);
   for(double d:new double[]{4,12,30,55}){
    Fast.begin(true,d*d);
    int total=0;
    try(var files=Files.newDirectoryStream(Path.of("."),"S*.q")){
     for(Path path:files){
      var buf=java.nio.ByteBuffer.wrap(Files.readAllBytes(path)).asIntBuffer();
      int[] base=new int[buf.remaining()];buf.get(base);
      int[] lod=Fast.faces(base);
      if((lod.length&3)!=0||lod.length>base.length)throw new AssertionError();
      total+=lod.length/4;
     }
    }
    System.out.print(total+" ");
    assert total==new int[]{88608,66149,57034,49947,46601}[Fast.level];
   }
   System.out.println("passed");
   Fast.begin(false,0);assert Fast.level==0;
   for(String tag:new String[]{"S","C"}){
    for(String name:new String[]{"veil","dress"}){
     var a=new Bench.Rig(tag,name);
     var ref=new Bench.Rig(tag,name);
     boolean cel=tag.equals("S");
     Fast.begin(cel,4);
     for(int i=0;i<300;i++){
      double t=i/90.;
      if(i>160)t+=.7;
      float[] out=Fast.allocate(a.n*3,cel?RonovaStyle.CELESTIAL:RonovaStyle.CLASSIC);
      CelestialMotion.frame((float)(20*t));
      float[][] r=Fast.sample(a.sim,a.id,a.origin,a.world,2*Math.sin(t),0,2*Math.cos(t),t,(x,z)->24,out,a.hair);
      for(float[] j:r)for(float f:j)if(!Float.isFinite(f)||Math.abs(f)>140)throw new Error("bounds");
      if(!cel||Fast.quality==0)assert Arrays.deepEquals(ref.run(t,cel),r);
     }
    }
   }
 }
}
