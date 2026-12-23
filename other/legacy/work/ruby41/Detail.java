import java.io.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.util.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Render {
  record Mesh(float[][] p,int[][] q,int material){}
  static ArrayList<Mesh> meshes=new ArrayList<>();
  static BufferedImage atlas,skin,fabric;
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
      double lum=.44+.46*h+.25*exp(-pow((w-.5)*3,2)-pow((h-.45)*2,2));
      image.setRGB(i,j,pixel(0x517662,(float)lum));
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
        a[5]=mesh.material==2?1.12f:(float)(.8+.24*max(0,-.6*p[6]-.38*nx-.67*nz)+.12*max(0,.82*nx-.24*p[6]-.28*nz));
      }
      var paint=mesh.material==0?skin:mesh.material==1?atlas:fabric;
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
            int rgb=pixel(color,a[5]*u+b[5]*v+c[5]*w);
            if(mesh.material!=1){
             int bg=image.getRGB(x,y),alpha=color>>>24;
             int mixed=0;
             for(int ch=0;ch<=16;ch+=8)mixed|=((((bg>>ch)&255)*(255-alpha)+((rgb>>ch)&255)*alpha)/255)<<ch;
             rgb=mixed;
            }
            image.setRGB(x,y,rgb);
            z[y*width+x]=depth;
          }
        }
      }
    }
    return image;
  }
  public static void main(String[] args)throws Exception{
    atlas=ImageIO.read(new File("out/assets/rudbeckia/textures/vespers.png"));skin=ImageIO.read(new File("out/assets/rudbeckia/textures/aubergine.png"));
    fabric=ImageIO.read(new File("out/assets/rudbeckia/textures/grand.png"));
    var im=new BufferedImage(1560,860,1);var g=im.createGraphics();
    for(int frame=0;frame<8;frame++){
    meshes.clear();
    var in=new DataInputStream(new BufferedInputStream(new FileInputStream(new String[]{"still","still","still","still","run","fanrun","run","run"}[frame]+".bin")));
    while(in.available()>0){
      int n=in.readInt(),m=in.readInt(),tex=in.readInt(),heavy=in.readInt(),silk=in.readInt(),sheer=in.readInt();
      float[][] p=new float[n][8]; int[][] q=new int[m][4];
      for(float[] row:p)for(int i=0;i<8;i++)row[i]=in.readFloat();
      for(int[] row:q)for(int i=0;i<4;i++)row[i]=in.readInt();
      int end=m-tex;int seam=end-sheer-silk-heavy;
      meshes.add(new Mesh(p,Arrays.copyOf(q,seam),1));
      meshes.add(new Mesh(p,Arrays.copyOfRange(q,seam,end),3));
      if(tex>0)meshes.add(new Mesh(p,Arrays.copyOfRange(q,end,m),0));
    }
 int i=frame; double angle=new double[]{180,90,135,180,180,90,120,170}[i];
 double scale=13.3;double center=(i==1||i==5)?8:4;
 g.drawImage(view(390,430,angle,new double[]{47,10,22,-17,50,10,15,-12}[i],scale,0,16,7),(i%4)*390,i/4*430,null);
 in.close();
 }
 ImageIO.write(im,"png",new File("poses.png"));}}
