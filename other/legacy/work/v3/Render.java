import dev.mian.ronova.client.look.CelestialMotion;
import java.io.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.util.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Render {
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
      image.setRGB(i,j,pixel(0x18263e,(float)lum));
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
        a[5]=mesh.material==2?(float)(1.11*(CelestialMotion.illuminate("eye_core",-1)&255)/255.):(float)(.8+.24*max(0,-.6*p[6]-.38*nx-.67*nz)+.12*max(0,.82*nx-.24*p[6]-.28*nz));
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
  static void video(boolean stills)throws Exception{
    int w=1920,h=1080;
    byte[] out=new byte[w*h*3];
    var stream=new BufferedOutputStream(System.out,1<<20);
    for(int f=0;f<480;f++){
      update(f);
      if(stills&&f%30!=0)continue;
      double t=f/30.;
      double a=180*(smooth((t-3.79)/3.89)+smooth((t-11.37)/3.88));
      double back=smooth((t-7.95)/1.21)-smooth((t-10.14)/1.24);
      double front=smooth((t-1.12)/1.06)-smooth((t-2.76)/1.06);
      double side=pow(abs(sin(toRadians(a))),4);
      double pitch=2+5*pow(sin(toRadians(a*.5)),2)-back*2-front*2;
      double center=9+6*side-3.7*back-10*front;
      double zoom=19.39+1.25*side+38.55*back+11.84*front;
      BufferedImage img=view(w,h,a,pitch,zoom,0,.84+3.85*front-3.52*back,center);
      if(stills){
        ImageIO.write(img,"png",new File("shot"+f+".png"));
        continue;
      }
      int[] rgb=((java.awt.image.DataBufferInt)img.getRaster().getDataBuffer()).getData();
      int offset=0;
      for(int c:rgb){
        out[offset++]=(byte)(c>>16);
        out[offset++]=(byte)(c>>8);
        out[offset++]=(byte)c;
      }
      stream.write(out);
    }
    stream.flush();
    if(cloth.read()!=-1||locks.read()!=-1)throw new IOException("Frame count mismatch");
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
    if(args.length>0 && (args[0].equals("video")||args[0].equals("stills"))){
        video(args[0].equals("stills"));return;
    }
    for(int f=0;f<=40;f++)update(f);
    if(args.length>0&&args[0].equals("focus")){
       var details=new BufferedImage(4008,3808,BufferedImage.TYPE_INT_RGB);
       var brush=details.createGraphics();
       brush.setColor(new Color(0x34405a));brush.fillRect(0,0,4008,3808);
       brush.drawImage(view(2000,1900,180,3,129,0,-4.56,4.6),0,0,null);
       brush.drawImage(view(2000,1900,137,8,120,0,-3.41,2.0),2008,0,null);
       brush.drawImage(view(2000,1900,0,0,131,0,-4.56,-3.4),0,1908,null);
       brush.drawImage(view(2000,1900,0,0,74,0,12.09,0),2008,1908,null);
       brush.dispose();
       ImageIO.write(details,"png",new File("focus.png"));
       return;
    }
    int S=Arrays.asList(args).contains("large")?2:1;
    int width=1800*S,height=1540*S;
    var sheet=new BufferedImage(width,height,BufferedImage.TYPE_INT_RGB);
    Graphics2D g=sheet.createGraphics();
    g.setColor(new Color(0x34405a));g.fillRect(0,0,width,height);
    g.drawImage(view(width,927*S,0,0,18.1*S,0,.72,0),0,0,null);
    g.drawImage(view(1134*S,610*S,180,7,11.4*S,0,1.16,9),0,930*S,null);
    g.drawImage(view(663*S,610*S,84,4,11.5*S,0,1.07,15.1),1137*S,930*S,null);
    g.dispose();
    ImageIO.write(sheet,"png",new File("views.png"));
    if(S==1)ImageIO.write(view(960,900,25,8,42,0,-1,0),"png",new File("detail.png"));
  }
}
