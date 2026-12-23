package dev.mian.ronova.client.look;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import dev.mian.ronova.platform.Services;
import dev.mian.ronova.port.SubmitNodeCollector.CustomGeometryRenderer;

final class Fast {
 static final int quality=quality();
 static int level;
 static boolean current;
 static final int[] empty=new int[0];
 static final Map<int[],int[][]> known=new WeakHashMap<>();
 static final Map<DressSim,Frames> simulations=new WeakHashMap<>();
 static final int[][][] data=read();
 static int quality(){
  String preset=System.getProperty("ronova.celestial.quality","");
  if(preset.isBlank())try{
   Path file=Services.PLATFORM.configDir().resolve("ronova").resolve("celestial-performance.properties");
   if(Files.notExists(file)){
    Files.createDirectories(file.getParent());
    Files.writeString(file,"# Celestial 2.1 client rendering. Restart Minecraft after changing.\n# ultra = original mesh, balanced = adaptive, performance = lighter effects and geometry\nquality=balanced\n",StandardOpenOption.CREATE_NEW);
   }
   Properties p=new Properties();
   try(var r=Files.newBufferedReader(file)){p.load(r);}
   preset=p.getProperty("quality","balanced");
  }catch(Exception ignored){}
  return switch(preset.strip().toLowerCase(Locale.ROOT)){case "ultra"->0;case "performance"->2;default->1;};
 }
 static int[][][] read(){
  try(var input=Fast.class.getResourceAsStream("celestial21.bin")){
   if(input==null)return new int[0][][];
   var d=new DataInputStream(new BufferedInputStream(input,65536));
   if(d.readInt()!=21001||d.readInt()!=21)throw new IOException();
   int[][][] list=new int[21][5][];
   for(int[][] set:list){
    int count=d.readInt();
    for(int j=0;j<5;j++){
     int n=d.readInt();
     if(n<=0||n>100000||(n&3)!=0)throw new IOException();
     int[] q=new int[n];
     for(int i=0;i<n;i++){q[i]=d.readUnsignedShort();if(q[i]>=count)throw new IOException();}
     set[j]=j>0&&Arrays.equals(set[j-1],q)?set[j-1]:q;
    }
   }
   return list;
  }catch(IOException ex){return new int[0][][];}
 }
 static void begin(boolean cel,double d2){
  current=cel;
  level=!cel||quality==0?0:Math.min(4,quality+(d2>2304?3:d2>576?2:d2>64?1:0));
 }
 static int[] faces(int[] q){
  if(level==0)return q;
  int[][] set=known.get(q);
  if(set==null){
   set=new int[0][];
   for(var candidate:data)if(Arrays.equals(q,candidate[0])){set=candidate;break;}
   known.put(q,set);
  }
  return set.length==0?q:set[level];
 }
 static int[] glowFaces(int[] q){
  return current&&(quality==2||level>=3)?empty:faces(q);
 }
 // Deferred glow callbacks may run after a different avatar's layer.
 static CustomGeometryRenderer wrap(CustomGeometryRenderer fn){
  if(!current)return fn;
  int detail=level; Presence actor=Presence.active;float stamp=CelestialMotion.time;
  return (ps,v)->{
   int prev=level; boolean was=current;Presence old=Presence.active;float time=CelestialMotion.time;
   try{
    level=detail;current=true;Presence.active=actor;CelestialMotion.time=stamp;
    fn.render(ps,v instanceof dev.mian.ronova.port.VertexConsumer.Builder b ? b.celestial21$entity() : v);
   }finally{level=prev;current=was;Presence.active=old;CelestialMotion.time=time;}
  };
 }
 static void clear(){known.clear();simulations.clear();current=false;level=0;}
 static float[] allocate(int size,RonovaStyle style){return style.celestial()?null:new float[size];}
 static float[][] sample(DressSim sim,float[] body,float[] off,float[] world,double x,double y,double z,double t,DressSim.Ground ground,float[] out,boolean hair){
  if(out!=null){
   sim.step(body,off,world,x,y,z,t,ground,out);
   return new float[][]{out,sim.normals().clone()};
  }
  Frames frames=simulations.get(sim);
  if(frames==null){frames=new Frames(sim.normals().length);simulations.put(sim,frames);}
  return frames.sample(sim,body,off,world,x,y,z,t,ground,hair);
 }
 static final class Frames {
  float[][] front,back,blended;
  double last=-999,px,py,pz,renderTime=-999;
  double duration;
  int detail=-1;
  float[][] displayed;
  Frames(int size){
   front=new float[2][size];back=new float[2][size];blended=new float[2][size];
  }
  float[][] sample(DressSim sim,float[] body,float[] off,float[] world,double x,double y,double z,double t,DressSim.Ground ground,boolean hair){
   double elapsed=t-last;
   double travel=Math.abs(x-px)+Math.abs(y-py)+Math.abs(z-pz);
   if(renderTime==t&&detail==level&&travel<.00001)return displayed;
   boolean reset=elapsed<0||elapsed>.16||travel>1.8||detail!=level;
   double interval=level==0?0:level==1?1./30:level==2?1./20:level==3?1./16:1./12;
   double renderStep=t-renderTime;
   if(reset||elapsed+1e-5>=interval||travel>.94){
    float[][] swap=back;back=front;front=swap;
    sim.step(body,off,world,x,y,z,t,ground,front[0]);
    System.arraycopy(sim.normals(),0,front[1],0,front[1].length);
    CelestialMotion.cloth(front,hair);
    // Render immediately at low frame rates. Blend only when there are intermediate frames.
    duration=reset||renderStep>=interval*.93||renderStep<=0||travel>.94?0:Math.min(.08,elapsed);
    last=t;px=x;py=y;pz=z;
   }
   detail=level;renderTime=t;
   if(duration<=0||t-last>=duration)return displayed=front;
   float alpha=(float)Math.min(1,Math.max(0,(t-last+Math.max(0,renderStep))/duration));
   for(int c=0;c<2;c++){
    float[] a=back[c],b=front[c],r=blended[c];
    for(int i=0;i<r.length;i++)r[i]=a[i]+(b[i]-a[i])*alpha;
   }
   return displayed=blended;
  }
 }
}
