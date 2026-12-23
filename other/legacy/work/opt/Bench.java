package dev.mian.ronova.client.look;
import java.io.*;
import java.nio.file.*;
import java.util.*;
public class Bench{
 static float[] read(DataInputStream in,int n)throws IOException{float[] a=new float[n];for(int i=0;i<n;i++)a[i]=in.readFloat();return a;}
 static class Rig {
  DressSim sim;
  boolean hair;
  int n;
  float[] id={1,0,0,0,1,0,0,0,1},origin={0,0,0},world={1,0,0,0,-1,0,0,0,-1};
  Rig(String tag,String name)throws Exception{
   try(var in=new DataInputStream(new BufferedInputStream(new FileInputStream(tag+name+".bin")))){
    n=in.readInt();int b=in.readInt();
    float[] pos=read(in,n*3),normal=read(in,n*3);
    float[][] bones=new float[b][],weights=new float[n][];
    int[] parent=new int[b];
    for(int i=0;i<b;i++){parent[i]=in.readInt();bones[i]=read(in,3);}
    for(int i=0;i<n;i++)weights[i]=read(in,in.readInt());
    hair=name.equals("veil");sim=new DressSim(pos,weights,bones,parent,hair?DressSim.Config.veil():new DressSim.Config());
    sim.setNormals(normal);if(hair)sim.setRootFrame(id,origin);
   }
  }
  float[][] run(double t,boolean celestial){
   float[] output=new float[n*3];
   sim.step(id,origin,world,2*Math.sin(t),0,2*Math.cos(t),t,(a,b)->24,output);
   float[][] r={output,sim.normals().clone()};
   return celestial?CelestialMotion.cloth(r,hair):r;
  }
 }
 static volatile double sink;
 public static void main(String[] argv)throws Exception{
  boolean celestial=argv[0].equals("S");
  Rig veil=new Rig(argv[0],"veil"),dress=new Rig(argv[0],"dress");
  String[] names={"wing","wing_glow","eye_core"};
  float[][] w=new float[3][];
  for(int i=0;i<3;i++){Path p=Path.of(argv[0]+names[i]+".v");try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(p)))){w[i]=read(in,(int)Files.size(p)/4);}}
  int N=800;long[] times=new long[N],cloth=new long[N];int fps=120;
  for(int i=-420;i<N;i++){
   double t=(i+420)/(double)fps;
   long start=System.nanoTime();
   if(celestial)CelestialMotion.frame((float)(t*20));
   float[][] v=veil.run(t,celestial),d=dress.run(t,celestial);
   double sum=v[0][15]+d[0][102];
   long split=System.nanoTime();
   if(celestial)for(int j=0;j<3;j++){float[] out=CelestialMotion.ornament(w[j],names[j]);sum+=out[16]+out[out.length-7];}
   long end=System.nanoTime();sink=sum;
   if(!Double.isFinite(sum))throw new Error();
   if(i>=0){times[i]=end-start;cloth[i]=split-start;}
  }
  System.out.printf("average %.3f ms ",Arrays.stream(times).average().getAsDouble()/1e6);Arrays.sort(times);Arrays.sort(cloth);
  System.out.printf("%s median %.3f ms (cloth %.3f), p95 %.3f ms%n",argv[0],times[N/2]/1e6,cloth[N/2]/1e6,times[N*95/100]/1e6);
 }
}
