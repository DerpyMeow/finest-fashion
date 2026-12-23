import java.io.*;
import dev.mian.ronova.client.look.DressSim;
public class Motion {
  static float[] read(DataInputStream in,int n)throws IOException{
    float[] a=new float[n];
    for(int i=0;i<n;i++)a[i]=in.readFloat();
    return a;
  }
  static void save(String path,float[] a)throws IOException{
    try(var f=new DataOutputStream(new BufferedOutputStream(new FileOutputStream(path)))){
      for(float x:a)f.writeFloat(x);
    }
  }
  public static void main(String[] args)throws Exception{
    for(String name:new String[]{"veil","dress"}){
      var in=new DataInputStream(new BufferedInputStream(new FileInputStream("sim/"+name+".bin")));
      int n=in.readInt(),b=in.readInt();
      float[] pos=read(in,n*3),normal=read(in,n*3);
      float[][] bones=new float[b][],weights=new float[n][];
      int[] parent=new int[b];
      for(int i=0;i<b;i++){parent[i]=in.readInt();bones[i]=read(in,3);}
      for(int i=0;i<n;i++)weights[i]=read(in,in.readInt());
      var veil=name.equals("veil");
      var sim=new DressSim(pos,weights,bones,parent,veil?DressSim.Config.veil():new DressSim.Config());
      sim.setNormals(normal);
      float[] id={1,0,0,0,1,0,0,0,1},origin={0,0,0},world={1,0,0,0,-1,0,0,0,-1};
      float[] output=new float[n*3];
      if(veil)sim.setRootFrame(id,origin);
      System.out.println(name+" "+sim.nodeCount()+" nodes, "+sim.linkCount()+" links");
      for(int i=0;i<=360;i++){
        double t=i/60.,x=Math.max(0,t-2.5),z=t>4.5?(t-4.5)*3:0;
        double elevation=(t>4&&t<5)?Math.sin((t-4)*Math.PI):0;
        sim.step(id,origin,world,x,elevation,z,t,(a,c)->24f+(float)elevation*16,output);
        for(float f:output)if(!Float.isFinite(f)||Math.abs(f)>140)throw new IllegalStateException("Motion outside limits at "+i);
        for(float f:sim.normals())if(!Float.isFinite(f))throw new IllegalStateException("Invalid normal");
        if(i==0||i==120||i==210)save("sim/"+name+(i==0?"initial":i==120?"idle":"walk")+".xyz",output);
      }
    }
  }
}
