package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import java.util.*;

/**
 * No leg comes through a skirt. Every outfit walks, runs, crouches and sits, and is looked at from the front and from both sides.
 * A leg may be seen under a hem and through an opening that is there when she stands, but nowhere with cloth of the same skirt right below it. What hangs far behind the leg does not count.
 */
public class KneeCheck extends GaitCheck {
 static final int W=240,H=300;static final float CELL=.12f;
 final float[] skirt=new float[W*H],leg=new float[W*H],body=new float[W*H];
 /** Draws one panel into a picture of depths. view: 0 from the front, 1 from her left, 2 from her right. */
 void paint(float[] to,Loom.Bolt c,int view){
  int[] q=c.mesh.index;float[] X=new float[4],Y=new float[4],Z=new float[4];
  for(int f=0;f<q.length;f+=4){
   for(int k=0;k<4;k++){int o=q[f+k]*6;float x=c.data[o]*16,z=c.data[o+2]*16;X[k]=(view==0?x:z)/CELL+W/2f;Y[k]=(c.data[o+1]*16-3)/CELL*.75f;Z[k]=view==0?z:view==1?-x:x;}
   for(int t=0;t<2;t++){
    int a=0,b=t+1,e=t+2;float d=(X[b]-X[a])*(Y[e]-Y[a])-(X[e]-X[a])*(Y[b]-Y[a]);if(Math.abs(d)<1e-6f)continue;
    int x0=Math.max(0,(int)Math.ceil(Math.min(X[a],Math.min(X[b],X[e])))),x1=Math.min(W-1,(int)Math.max(X[a],Math.max(X[b],X[e]))),y0=Math.max(0,(int)Math.ceil(Math.min(Y[a],Math.min(Y[b],Y[e])))),y1=Math.min(H-1,(int)Math.max(Y[a],Math.max(Y[b],Y[e])));
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
     float u=((x-X[a])*(Y[e]-Y[a])-(X[e]-X[a])*(y-Y[a]))/d,v=((X[b]-X[a])*(y-Y[a])-(x-X[a])*(Y[b]-Y[a]))/d;if(u<0||v<0||u+v>1)continue;
     float z=Z[a]+u*(Z[b]-Z[a])+v*(Z[e]-Z[a]);if(z<to[y*W+x])to[y*W+x]=z;
    }
   }
  }
 }
 /** Area of leg in front of cloth that goes on below it, square pixels of the model. */
 double through(int view){
  double sy=0,sz=0;  Arrays.fill(skirt,99);Arrays.fill(leg,99);Arrays.fill(body,99);Loom l=Avatar.at.loom;
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null)continue;int s=c.slot;if(s==12)paint(leg,c,view);else if(s==2)paint(body,c,view);else if(s==5||s==8||s>=13&&s<=15)paint(skirt,c,view);}
  int n=0;
  for(int x=0;x<W;x++){float cloth=99;int gap=0;
   for(int y=H-1;y>=0;y--){int i=y*W+x;boolean s=skirt[i]<98,g=leg[i]<Math.min(skirt[i],body[i])-.05f;if(s&&!g){cloth=skirt[i];gap=0;}else if(g&&cloth<leg[i]+2){n++;sy+=y*CELL/.75+3;sz+=(x-W/2f)*CELL;}else if(!g&&++gap>12)cloth=99;}}
  double r=n*CELL*CELL/.75;if(r>high[view]){high[view]=r;where[view]=String.format("%.1f/%.1f",sz/n,sy/n);}return r;
 }
 final double[] high=new double[3];final String[] where={"","",""};
 void verify(){
  com.mojang.blaze3d.vertex.PoseStack.real=true;
  Atelier.on=true;Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();
  int share=Integer.getInteger("share",0),of=Integer.getInteger("of",1),n=0,frames=0;String only=System.getProperty("look");double most=0;var bad=new ArrayList<String>();
  for(String id:Catalog.ids()){
   if(only!=null&&!id.equals(only)||n++%of!=share)continue;
   for(int grand=1;grand>=0;grand--){
    Look l=Look.preset(id);l.state=l.state&~(Look.FAN|Look.OUTER);if(grand==0){if((l.state&Look.GRAND)==0)continue;l.state&=~Look.GRAND;}
    Avatar.self.look=l;Avatar.self.shown=null;Avatar.self.change(true);p.f_20883_=0;p.x=p.y=p.z=0;Events.motion.reset(p);Avatar.self.gait.reset();for(int i=0;i<30;i++)step();
    double[] rest=new double[3];
    for(String m:new String[]{"idle","walk","runway","leap","landing","crouch","ride","saddle"}){
     double[] worst=new double[3];Arrays.fill(high,0);Arrays.fill(where,"");
     for(int t=0;t<26;t++){act(m,t);if(t<6||t%2==1&&!m.equals("leap"))continue;show(0,p.run?1:m.equals("walk")?.8f:0);frames++;if(System.getProperty("look")!=null)System.out.printf("%s %d lap %.2f %.2f: %.2f %.2f%n",m,t,Avatar.at.gait.chair,Avatar.at.gait.sink,through(0),through(1));for(int v=0;v<(m.equals("saddle")?2:3);v++)worst[v]=Math.max(worst[v],through(v));}
     if(m.equals("idle"))rest=worst.clone();
     double over=0;for(int v=0;v<3;v++)over=Math.max(over,worst[v]-rest[v]);most=Math.max(most,over);
     String s=String.format("%-10s skirt %d %-8s leg through cloth, square px: front %.2f  sides %.2f %.2f   (standing %.2f %.2f %.2f)  at %s",id,grand,m,worst[0],worst[1],worst[2],rest[0],rest[1],rest[2],String.join(" ",where));
     if(only!=null)System.out.println(s);if(over>(OPEN.contains(id)?4.6:m.equals("leap")?3:2))bad.add(s);
    }
    p.run=p.crouch=p.climb=p.ride=p.swim=p.glide=false;p.seat=null;p.ground=true;
   }
  }
  for(String s:bad)System.out.println(s);assert bad.isEmpty():bad.size()+" skirts with a leg through them";
  System.out.printf("Knees: %d frames of %d outfits, at most %.2f square px of a leg in front of its skirt%n",frames,(n+of-1)/of,most);
 }
 /** Short skirts and a slit: in a wide step a leg belongs before the cloth. */
 static final Set<String> OPEN=Set.of("ermine","peony","camellia","olive","maison");
 public static void main(String[] a){new KneeCheck().verify();}
}
