import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.stream.*;
import javax.imageio.ImageIO;

/**
 * Film.java ffmpeg out.mp4 turn mix title clip.mp4 card.png [clip.mp4 card.png ...]
 * Joins the turns to one film with captions. One lady dissolves into the next while both keep turning at the same place,
 * so the turn never stops. Clips are turn+mix frames long. Several parts are made at once and joined without loss.
 */
public class Film{
 static final int W=1920,H=1080,N=W*H*3,FADE=30;static String ff;static int turn,mix;static String[] clip,card;
 static class Clip implements Closeable{final Process p;final InputStream in;final int[] c;int k;final String name;
  Clip(int i)throws Exception{name=clip[i];p=new ProcessBuilder(ff,"-loglevel","error","-i",clip[i],"-f","rawvideo","-pix_fmt","rgb24","-").redirectError(ProcessBuilder.Redirect.INHERIT).start();in=p.getInputStream();c=ImageIO.read(new File(card[i])).getRGB(0,0,W,H,null,0,W);}
  byte[] next()throws Exception{byte[] b=in.readNBytes(N);if(b.length<N)throw new EOFException(name+" ends at frame "+k);k++;
   for(int i=0;i<c.length;i++){int q=c[i],a=q>>>24;if(a==0)continue;for(int s=0;s<3;s++){int v=b[i*3+s]&255,o=q>>(16-8*s)&255;b[i*3+s]=(byte)((v*(255-a)+o*a+127)/255);}}return b;}
  public void close()throws IOException{in.close();p.destroy();}}
 /** Dissolves b into the frame a, black if there is no b. */
 static byte[] blend(byte[] a,byte[] b,float t){int q=(int)(t*256);for(int i=0;i<N;i++)a[i]=(byte)(((a[i]&255)*(256-q)+(b==null?0:(b[i]&255)*q)+128)>>8);return a;}
 /** Clips from up to before to, with the dissolve into the clip that follows. */
 static int part(int from,int to,Path file)throws Exception{int n=clip.length,made=0;
  var e=new ProcessBuilder(ff,"-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",W+"x"+H,"-r","60","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv","-c:v","libopenh264","-profile:v","high","-rc_mode","bitrate","-b:v",turn>600?"9M":"18M","-maxrate",turn>600?"16M":"30M","-g","60",file.toString()).redirectErrorStream(true).redirectOutput(ProcessBuilder.Redirect.INHERIT).start();
  try(var out=e.getOutputStream()){Clip c=new Clip(from);if(from>0)for(int k=0;k<mix;k++)c.next();
   for(int i=from;i<to;i++){
    for(int k=i==0?0:mix;k<turn;k++){byte[] f=c.next();if(i==0&&k<FADE)blend(f,null,1-k/(float)FADE);out.write(f);made++;}
    if(i==n-1){for(int k=0;k<mix;k++){out.write(blend(c.next(),null,(k+1f)/mix));made++;}c.close();}
    else{Clip d=new Clip(i+1);for(int k=0;k<mix;k++){float t=(k+1f)/(mix+1);t=t*t*(3-2*t);out.write(blend(c.next(),d.next(),t));made++;}c.close();c=d;if(i==to-1)c.close();}
   }}
  if(e.waitFor()!=0)throw new IOException("ffmpeg could not write "+file);return made;}
 public static void main(String[] a)throws Exception{ff=a[0];turn=Integer.parseInt(a[2]);mix=Integer.parseInt(a[3]);int n=(a.length-5)/2;clip=new String[n];card=new String[n];for(int i=0;i<n;i++){clip[i]=a[5+2*i];card[i]=a[6+2*i];}
  int parts=Math.min(n,Math.max(1,Math.min(6,Runtime.getRuntime().availableProcessors()/3)));Path dir=Files.createTempDirectory(Path.of(a[1]).toAbsolutePath().getParent(),"parts");var pool=Executors.newFixedThreadPool(parts);
  try{var jobs=new ArrayList<Future<Integer>>();var list=new StringBuilder();
   for(int p=0;p<parts;p++){int from=n*p/parts,to=n*(p+1)/parts;Path f=dir.resolve(p+".mp4");list.append("file '").append(f.getFileName()).append("'\n");jobs.add(pool.submit(()->part(from,to,f)));}
   int frames=0;for(var j:jobs)frames+=j.get();Files.writeString(dir.resolve("list.txt"),list);
   int c=new ProcessBuilder(ff,"-y","-loglevel","error","-f","concat","-i",dir.resolve("list.txt").toString(),"-c","copy","-movflags","+faststart","-metadata","title="+a[4],a[1]).inheritIO().start().waitFor();
   if(c!=0)throw new IOException("ffmpeg could not join the parts");System.out.printf("%d frames, %.1f s%n",frames,frames/60f);
  }finally{pool.shutdownNow();try(Stream<Path> s=Files.list(dir)){for(Path f:s.toList())Files.deleteIfExists(f);}Files.deleteIfExists(dir);}
 }
}
