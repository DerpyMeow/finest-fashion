import java.awt.*;
import java.awt.geom.*;
import java.awt.image.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;

/**
 * Label.java list.txt : writes names on photos and draws the captions of the film. Every line has tabs between
 * photo, raw file, width, height, out.png or out.jpg, title, person, view, count      or
 * card, out.png, width, height, title, person, count
 */
public class Label{
 static final Color CREAM=new Color(0xFFF6E6),GOLD=new Color(0xE3BE74),SHADE=new Color(24,10,6);
 static Font font(int style,float size){return new Font("Georgia",style,10).deriveFont(size);}
 static Shape shape(Graphics2D g,String s,Font f,float x,float y,boolean right){var v=f.createGlyphVector(g.getFontRenderContext(),s);return v.getOutline(right?x-(float)v.getLogicalBounds().getWidth():x,y);}
 /** A soft dark edge keeps light letters readable on light cloth. */
 static void text(Graphics2D g,Shape o,Color c){for(int i=5;i>0;i--){g.setColor(new Color(20,8,4,26));g.setStroke(new BasicStroke(i*2f,BasicStroke.CAP_ROUND,BasicStroke.JOIN_ROUND));g.draw(o);}g.setColor(c);g.fill(o);}
 /** k is the size of the letters: 1 on a photo of 1728 pixels. */
 static void caption(BufferedImage b,float k,String title,String person,String right,String count,int dark){
  int W=b.getWidth(),H=b.getHeight();var g=b.createGraphics();
  g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);g.setRenderingHint(RenderingHints.KEY_FRACTIONALMETRICS,RenderingHints.VALUE_FRACTIONALMETRICS_ON);
  float band=300*k,e=64*k;g.setPaint(new GradientPaint(0,H-band,new Color(24,10,6,0),0,H-60*k,new Color(24,10,6,dark)));g.fill(new Rectangle2D.Float(0,H-band,W,band));
  text(g,shape(g,title,font(Font.ITALIC,76*k),e,H-104*k,false),CREAM);g.setColor(GOLD);g.fill(new Rectangle2D.Float(e+2,H-60*k,110*k,3));
  text(g,shape(g,person,font(0,32*k),e+132*k,H-48*k,false),GOLD);text(g,shape(g,right,font(0,40*k),W-e,H-104*k,true),CREAM);
  if(!count.isBlank())text(g,shape(g,count,font(0,30*k),W-e,H-48*k,true),GOLD);g.dispose();
 }
 /** The pictures of the asset library lie in Git, so they are JPEG files of high quality. */
 static void jpeg(BufferedImage b,String file)throws java.io.IOException{var w=ImageIO.getImageWritersByFormatName("jpeg").next();var q=w.getDefaultWriteParam();q.setCompressionMode(javax.imageio.ImageWriteParam.MODE_EXPLICIT);q.setCompressionQuality(.92f);
  Files.deleteIfExists(Path.of(file));try(var o=ImageIO.createImageOutputStream(Path.of(file).toFile())){w.setOutput(o);w.write(null,new javax.imageio.IIOImage(b,null,null),q);}w.dispose();}
 static void one(String l){try{String[] a=l.split("\t",-1);int W=Integer.parseInt(a[2]),H=Integer.parseInt(a[3]);
  if(a[0].equals("photo")){byte[] p=Files.readAllBytes(Path.of(a[1]));var b=new BufferedImage(W,H,BufferedImage.TYPE_INT_RGB);int[] q=new int[W*H];
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=((H-1-y)*W+x)*4;q[y*W+x]=(p[i]&255)<<16|(p[i+1]&255)<<8|p[i+2]&255;}
   b.setRGB(0,0,W,H,q,0,W);caption(b,W/1728f,a[5],a[6],a[7],a[8],205);if(a[4].endsWith(".jpg"))jpeg(b,a[4]);else ImageIO.write(b,"png",Path.of(a[4]).toFile());}
  else{var b=new BufferedImage(W,H,BufferedImage.TYPE_INT_ARGB);caption(b,.82f*W/1920,a[4],a[5],"Finest Fashion",a[6],190);ImageIO.write(b,"png",Path.of(a[1]).toFile());}
 }catch(Exception e){throw new RuntimeException(l,e);}}
 public static void main(String[] a)throws Exception{ImageIO.setUseCache(false);Files.readAllLines(Path.of(a[0]),StandardCharsets.UTF_8).parallelStream().filter(l->!l.isBlank()).forEach(Label::one);}
}
