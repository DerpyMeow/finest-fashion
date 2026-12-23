import dev.mian.ronova.client.look.CelestialMotion;
import java.io.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.util.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class PoseCheck {
  record Mesh(float[][] p,int[][] q,int material){}
  static ArrayList<Mesh> meshes=new ArrayList<>();
  static BufferedImage atlas,skin;
  static float edge(float[] a,float[] b,float x,float y){
    return (b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]);
  }
  static int pixel(int color,float light){
    int r=min(255,round(((color>>16)&255)*light));
    int g=min(255,round(((color>>8)&255)*light));
    int b=min(255,round((color&255)*(.11f+light*.9f)));
    return r<<16|g<<8|b;
  }
  static BufferedImage view(int width,int height,double angle,double pitch,double scale,double cx,double cy,double cz){
    var image=new BufferedImage(width,height,BufferedImage.TYPE_INT_RGB);
    float[] z=new float[width*height];
    Arrays.fill(z,Float.POSITIVE_INFINITY);
    double yaw=toRadians(angle),tilt=toRadians(pitch);
    for(int i=0;i<width;i++)for(int j=0;j<height;j++){
      double h=(double)j/height,w=(double)i/width;
      double lum=.41+.43*h+.27*max(0,1-3*(w-.5)*(w-.5)-1.9*(h-.45)*(h-.45));
      image.setRGB(i,j, (j<height*.52)?0x80aafa:0x4c6040);
    }
    for(var mesh:meshes){
      float[][] points=new float[mesh.p.length][6];
      for(int i=0;i<points.length;i++){
        float[] p=mesh.p[i],a=points[i];
        double x=p[0]-cx,y=p[1]-cy,d=p[2]-cz;
        double side=x*cos(yaw)-d*sin(yaw),dist=x*sin(yaw)+d*cos(yaw);
        a[0]=(float)(width/2+side*scale);a[1]=(float)(height/2+(y*cos(tilt)-dist*sin(tilt))*scale);
        a[2]=(float)(dist*cos(tilt)+y*sin(tilt));
        a[3]=p[3];a[4]=p[4];
        double nx=p[5]*cos(yaw)-p[7]*sin(yaw),nz=p[5]*sin(yaw)+p[7]*cos(yaw);
        a[5]=mesh.material==2?(float)(1.11*(CelestialMotion.illuminate("eye_core",-1)&255)/255.):(float)(.57+.26*max(0,-.6*p[6]-.38*nx-.67*nz)+.11*max(0,.82*nx-.24*p[6]-.28*nz));
      }
      var paint=mesh.material==0?skin:atlas;
      for(int[] face:mesh.q){
        for(int f=1;f<=2;f++){
          float[] a=points[face[0]],b=points[face[f]],c=points[face[f+1]];
          float det=edge(a,b,c[0],c[1]);
          if(abs(det)<1e-5)continue;
          int x0=max(0,(int)min(a[0],min(b[0],c[0]))),x1=min(width-1,(int)max(a[0],max(b[0],c[0])));
          int y0=max(0,(int)min(a[1],min(b[1],c[1]))),y1=min(height-1,(int)max(a[1],max(b[1],c[1])));
          for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
            float u=edge(b,c,x+.5f,y+.5f)/det;
            float v=edge(c,a,x+.5f,y+.5f)/det;
            float w=1-u-v;
            if(min(u,min(v,w))<-.00001f)continue;
            float depth=a[2]*u+b[2]*v+c[2]*w;
            if(z[y*width+x]<=depth)continue;
            int tu=(int)((a[3]*u+b[3]*v+c[3]*w)*paint.getWidth());
            int tv=(int)((a[4]*u+b[4]*v+c[4]*w)*paint.getHeight());
            int color=paint.getRGB(min(tu,paint.getWidth()-1),min(tv,paint.getHeight()-1));
            if(color>>>24==0)continue;
            image.setRGB(x,y,pixel(color,a[5]*u+b[5]*v+c[5]*w));
            z[y*width+x]=depth;
          }
        }
      }
    }
    return image;
  }
  static final String[] names={"wing","wing_glow","eye_core"};
  static float[][] original=new float[3][];
  static DataInputStream cloth,locks;
  static float ticks;
  static void initialize()throws Exception{
    cloth=new DataInputStream(new BufferedInputStream(new FileInputStream("sim/dress.frames"),1024*512));
    locks=new DataInputStream(new BufferedInputStream(new FileInputStream("sim/veil.frames"),1024*512));
    for(int k=0;k<3;k++){
      float[][] vertices=meshes.get(k).p;
      original[k]=new float[8*vertices.length];
      for(int v=0;v<vertices.length;v++)for(int j=0;j<8;j++)
          original[k][v*8+j]=vertices[v][j]/(j<3?16:1);
    }
  }
  static void update(int frame)throws Exception{
    ticks=40f+frame*(20f/30f);
    CelestialMotion.frame(ticks);
    for(int k=0;k<3;k++){
      float[][] vertices=meshes.get(k).p;
      float[] xyz=CelestialMotion.ornament(original[k],names[k]);
      for(int v=0;v<vertices.length;v++)for(int j=0;j<8;j++){
        if(!Float.isFinite(xyz[8*v+j]))throw new IllegalStateException("Invalid position");
        vertices[v][j]=xyz[8*v+j]*(j<3?16:1);
      }
    }
    for(float[] vertex:meshes.get(3).p)for(int j=0;j<3;j++)vertex[j]=cloth.readFloat();
    for(float[] vertex:meshes.get(5).p)for(int j=0;j<3;j++)vertex[j]=locks.readFloat();
  }
  static double smooth(double t){
      return .5-.5*cos(PI*min(1,max(0,t)));
  }
  public static void main(String[] args)throws Exception{
    String dir="assets/ronova/textures/entity/";
    atlas=ImageIO.read(new File(dir+"custom_wing.png"));skin=ImageIO.read(new File(dir+"ronova_skin.png"));
    var in=new DataInputStream(new BufferedInputStream(new FileInputStream("model.bin")));
    while(in.available()>0){
      int n=in.readInt(),m=in.readInt(),tex=in.readInt();
      float[][] p=new float[n][8]; int[][] q=new int[m][4];
      for(float[] row:p)for(int i=0;i<8;i++)row[i]=in.readFloat();
      for(int[] row:q)for(int i=0;i<4;i++)row[i]=in.readInt();
      meshes.add(new Mesh(p,q,tex));
    }
    initialize();
    for(int f=0;f<=40;f++)update(f);

    for(int pose=0;pose<2;pose++){
      double[] pitch=(pose==0?new double[]{-.58,.58,.64,-.64}:new double[]{-1.76,-.22,-.11,.12});
      int[] slots={7,8,9,10,13,14,15,16};
      for(int i:slots){
        int k=(i<11?i-7:i-13);
        double angle=pitch[k],cy=k<2?2:12;
        for(float[] v:meshes.get(i).p){
          double y=v[1]-cy,z=v[2];
          v[1]=(float)(cos(angle)*y-sin(angle)*z+cy);
          v[2]=(float)(sin(angle)*y+cos(angle)*z);
          double ny=v[6],nz=v[7];
          v[6]=(float)(cos(angle)*ny-sin(angle)*nz);
          v[7]=(float)(sin(angle)*ny+cos(angle)*nz);
        }
      }
      ImageIO.write(view(850,1080,pose==0?24:-35,5,29,0,7.5,0),"png",new File("pose"+pose+".png"));
    }
  }
}
