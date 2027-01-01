package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import java.util.*;

/**
 * No leg comes through a skirt. Every outfit walks, runs, crouches and sits, and is looked at from the front and from both sides.
 * In the saddle and on a seat every layer keeps its place in the order.
 * A leg may be seen under a hem and through an opening that is there when she stands, but nowhere with cloth of the same skirt right below it. What hangs far behind the leg does not count.
 */
public class KneeCheck extends GaitCheck {
 static final int W=240,H=300;static final float CELL=.12f;
 final float[] skirt=new float[W*H],leg=new float[W*H],body=new float[W*H];
 /** The part of the picture that is drawn. */
 int left=0,right=W-1,top=0,foot=H-1;
 void frame(int l,int r,int t,int f){left=l;right=r;top=t;foot=f;}
 /** Narrows the frame to what a picture shows. Nothing outside can be covered by anything else. */
 void round(float[] a){int l=W,r=-1,t=H,f=-1;for(int y=0;y<H;y++)for(int x=0;x<W;x++)if(a[y*W+x]<99){l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);f=y;}frame(l,r,t,f);}
 /** Math.ceil for the small numbers of a picture. */
 static int up(float a){int i=(int)a;return a>i?i+1:i;}
 /** Draws one panel into a picture of depths. view: 0 from the front, 1 from her left, 2 from her right. */
 void paint(float[] to,Loom.Bolt c,int view){paint(to,c,view,0);}
 /** side: 0 everything, 1 the outer cloth, 2 lining that turns its wrong side to the viewer. */
 void paint(float[] to,Loom.Bolt c,int view,int side){BitSet in=side==0?null:c.mesh.lining();
  int[] q=c.mesh.index;float[] X=new float[4],Y=new float[4],Z=new float[4];
  for(int f=0;f<q.length;f+=4){
   if(side!=0&&in.get(q[f])!=(side==2)||side==2&&c.data[q[f]*6+5]>-.15f)continue;
   for(int k=0;k<4;k++){int o=q[f+k]*6;float x=c.data[o]*16,z=c.data[o+2]*16;X[k]=(view==0||view==3?x:z)/CELL+W/2f;Y[k]=(c.data[o+1]*16-3)/CELL*.75f;Z[k]=view==0?z:view==1?-x:view==2?x:-z;}
   for(int t=0;t<2;t++){
    // Most triangles are so small that they lie between the points of the picture. Those are left at once.
    float xa=X[0],xb=X[t+1],xe=X[t+2],ya=Y[0],yb=Y[t+1],ye=Y[t+2];
    int x0=Math.max(left,up(Math.min(xa,Math.min(xb,xe)))),x1=Math.min(right,(int)Math.max(xa,Math.max(xb,xe)));if(x0>x1)continue;
    int y0=Math.max(top,up(Math.min(ya,Math.min(yb,ye)))),y1=Math.min(foot,(int)Math.max(ya,Math.max(yb,ye)));if(y0>y1)continue;
    float xba=xb-xa,xea=xe-xa,yba=yb-ya,yea=ye-ya,d=xba*yea-xea*yba;if(Math.abs(d)<1e-6f)continue;
    float za=Z[0],zb=Z[t+1]-za,ze=Z[t+2]-za;
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
     // Whoever lies outside is told by the signs alone.
     float p=(x-xa)*yea-xea*(y-ya);if(d>0?p<0:p>0)continue;float e1=xba*(y-ya)-(x-xa)*yba;if(d>0?e1<0:e1>0)continue;
     float u=p/d,v=e1/d;if(u+v>1)continue;
     float z=za+u*zb+v*ze;if(z<to[y*W+x])to[y*W+x]=z;
    }
   }
  }
 }
 /** In trousers the foot of one leg passes before the cloth of the other. Only the legs themselves have to stay inside. */
 static boolean shoe(Loom l,FinestFashion.Mesh m){
  if(l.kit==null||!l.kit.trousers)return false;for(var q:l.kit.parts)if(q.mesh==m&&q.component.equals("shoes"))return true;
  float top=99;for(int i=1;i<m.v.length;i+=8)top=Math.min(top,m.v[i]*16);return top>21.5f;
 }
 /** Area of leg in front of cloth that goes on below it, square pixels of the model. */
 double through(int view){
  double sy=0,sz=0;  Arrays.fill(skirt,99);Arrays.fill(leg,99);Arrays.fill(body,99);Loom l=Avatar.at.loom;
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null||shoe(l,c.mesh))continue;int s=c.slot;if(s==12)paint(leg,c,view);else if(s==2)paint(body,c,view);else if(s==5||s==8||s>=13&&s<=15)paint(skirt,c,view);}
  int n=0;
  for(int x=0;x<W;x++){float cloth=99;int gap=0;
   for(int y=H-1;y>=0;y--){int i=y*W+x;boolean s=skirt[i]<98,g=leg[i]<Math.min(skirt[i],body[i])-.05f;if(s&&!g){cloth=skirt[i];gap=0;}else if(g&&cloth<leg[i]+2){n++;sy+=y*CELL/.75+3;sz+=(x-W/2f)*CELL;}else if(!g&&++gap>12)cloth=99;}}
  double r=n*CELL*CELL/.75;if(r>high[view]){high[view]=r;where[view]=String.format("%.1f/%.1f",sz/n,sy/n);}return r;
 }
 /** From behind: how much of the legs and shoes, and how much lining, comes out through the back of the skirt. */
 double[] behind(){
  Arrays.fill(skirt,99);Arrays.fill(leg,99);Arrays.fill(body,99);Loom l=Avatar.at.loom;double[] to=new double[6];
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null||shoe(l,c.mesh))continue;int s=c.slot;if(s==12)paint(leg,c,3);else if(s==5||s==8){paint(skirt,c,3,1);paint(body,c,3,2);}}
  // The last half pixel above the floor belongs to the heels.
  int low=p.swim||p.glide?H:(int)((23.4-3)/CELL*.75);for(int x=0;x<W;x++)for(int y=0;y<low;y++){int i=y*W+x;if(skirt[i]>98)continue;
   // Cloth before her middle is the inside of the front, seen under a hem that swings up behind. A foot before it goes through nothing.
   if((p.swim||p.glide||skirt[i]<0)&&leg[i]<Math.min(skirt[i],body[i])-.03f&&skirt[i]-leg[i]<3){to[0]++;to[2]+=x;to[3]+=y;}if(body[i]<skirt[i]-.03f&&skirt[i]-body[i]<3){to[1]++;to[4]+=x;to[5]+=y;}}
  for(int k=0;k<2;k++)if(to[k]>0){to[2+2*k]=(to[2+2*k]/to[k]-W/2f)*CELL;to[3+2*k]=to[3+2*k]/to[k]*CELL/.75+3;to[k]*=CELL*CELL/.75;}return to;
 }
 /** The size of the face a point belongs to, in square pixels. Cloth is counted by its area: a row of stitches has many points and hardly any cloth. */
 static double area(float[] m,int f){
  if(f+32>m.length)return 0;double[] a=new double[3],b=new double[3];for(int i=0;i<3;i++){a[i]=(m[f+16+i]-m[f+i])*16;b[i]=(m[f+24+i]-m[f+8+i])*16;}
  return Math.hypot(Math.hypot(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2]),a[0]*b[1]-a[1]*b[0])/2;
 }
 /**
  * Where the gown of somebody seated goes, tried directly at every point of the cloth: a step round the skirt, one down and one outwards must lead
  * round, down and outwards in the result as well. Where they don't, layers have changed places or a strip lies folded over. Share in percent.
  */
 /** How far a point lies outside the innermost line of the gown, with the train unrolled. */
 void tell(double w,double y,double r,double z){float[] to=new float[3];var g=Gait.Shape.of(Avatar.at);g.unroll((float)(r*Math.sin(w)),(float)y,(float)z,(float)r,to);System.out.printf("  unrolled y %.2f r %.2f, innermost %.2f",to[0],to[1],g.hug((float)(z/r),to[0]));}
 double turned(){
  try{
   var go=Dress.class.getDeclaredMethod("drape",float.class,float.class,float.class);go.setAccessible(true);var out=new java.lang.reflect.Field[3];for(int i=0;i<3;i++){out[i]=Dress.class.getDeclaredField(new String[]{"fx","fy","fz"}[i]);out[i].setAccessible(true);}
   double bad=0,all=0;double[][] q=new double[4][3];Loom l=Avatar.at.loom;double[] at=new double[36];
   for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null||c.slot!=5&&c.slot!=8&&(c.slot<13||c.slot>15))continue;float[] m=c.mesh.v;
    int each=m.length<8*30000?8:56;for(int j=0;j<m.length;j+=each){double x=m[j]*16,y=m[j+1]*16,z=m[j+2]*16,r=Math.hypot(x,z),w=Math.atan2(x,-z);if(y<12.5||r<3)continue;double e=area(m,j/32*32)*each/8;
     for(int k=0;k<4;k++){double t=w+(k==1?.2/r:0),h=y+(k==2?.2:0),g=r+(k==3?.2:0);go.invoke(d,(float)(g*Math.sin(t)),(float)h,(float)(-g*Math.cos(t)));for(int i=0;i<3;i++)q[k][i]=out[i].getFloat(d);}
     double[] u=new double[3],v=new double[3],n=new double[3];for(int i=0;i<3;i++){u[i]=q[1][i]-q[0][i];v[i]=q[2][i]-q[0][i];n[i]=q[3][i]-q[0][i];}
     double det=n[0]*(u[1]*v[2]-u[2]*v[1])+n[1]*(u[2]*v[0]-u[0]*v[2])+n[2]*(u[0]*v[1]-u[1]*v[0]);all+=e;if(det*SENSE<-1e-6){if(points)tell(w,y,r,z);if(points)System.out.printf("  %s way %.0f y %.2f r %.2f z %.2f area %.2f to %.2f %.2f %.2f  round %.2f %.2f %.2f down %.2f %.2f %.2f out %.2f %.2f %.2f%n",c.slot+"",Math.toDegrees(w),y,r,z,e,q[0][0],q[0][1],q[0][2],u[0]*5,u[1]*5,u[2]*5,v[0]*5,v[1]*5,v[2]*5,n[0]*5,n[1]*5,n[2]*5);bad+=e;at[((int)Math.floor(w*6/Math.PI)+12)%12*3+(y<15?0:y<19?1:2)]+=e;}
    }
   }
   if(only)System.out.println("   by hour and height "+Arrays.toString(Arrays.stream(at).mapToLong(Math::round).toArray())+" of "+Math.round(all));
   return 100.*bad/Math.max(1e-6,all);
  }catch(ReflectiveOperationException e){throw new AssertionError(e);}
 }
 static final boolean only=System.getProperty("look")!=null;
 /** -Dseats=true: only whether cloth turns over on a seat, a tenth of the time. With -Dpoints=true it tells where. */
 static final boolean seats=Boolean.getBoolean("seats"),points=Boolean.getBoolean("points");
 /** The same turn as on the standing figure. */
 static final double SENSE=-1,WRONG=2;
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
    if(!seats)for(String m:new String[]{"idle","walk","runway","leap","landing","crouch","ride","saddle","swim","glide"}){
     double[] worst=new double[3];Arrays.fill(high,0);Arrays.fill(where,"");
     for(int t=0;t<26;t++){act(m,t);if(t<6||t%2==1&&!m.equals("leap"))continue;show(0,p.run?1:m.equals("walk")?.8f:0);frames++;if(System.getProperty("look")!=null)System.out.printf("%s %d lap %.2f %.2f: %.2f %.2f%n",m,t,Avatar.at.gait.chair,Avatar.at.gait.sink,through(0),through(1));for(int v=0;v<(m.equals("saddle")?2:3);v++)worst[v]=Math.max(worst[v],through(v));}
     if(m.equals("idle"))rest=worst.clone();
     double over=0;for(int v=0;v<3;v++)over=Math.max(over,worst[v]-rest[v]);most=Math.max(most,over);
     String s=String.format("%-10s skirt %d %-8s leg through cloth, square px: front %.2f  sides %.2f %.2f   (standing %.2f %.2f %.2f)  at %s",id,grand,m,worst[0],worst[1],worst[2],rest[0],rest[1],rest[2],String.join(" ",where));
     // Square pixels more than when standing. The limit was 2 until skirts got their full folds on a chair, where a knee touches the inside of a fold for a moment. Gowns with an open side show more by design.
     if(only!=null)System.out.println(s);if(over>(OPEN.contains(id)?4.6:m.equals("leap")?3:2.5))bad.add(s);
    }
    // Close skirts and minis are carried by the legs and never go through drape().
    if(!Couturier.CLOSE.contains(id))for(String m:new String[]{"idle","ride","saddle","astride"}){
     l.ride=m.equals("astride")?1:0;double top=0;for(int t=0;t<26;t++){act(m.equals("astride")?"saddle":m,t);if(t<22)continue;show(0,0);top=Math.max(top,turned());}
     String s=String.format("%-10s skirt %d %-8s cloth turned over: %.2f %%",id,grand,m,top);
     if(only!=null||Boolean.getBoolean("tell"))System.out.println(s);if(top>WRONG)bad.add(s);
     p.run=p.crouch=p.swim=p.glide=false;p.ground=true;
    }
    l.ride=0;p.run=p.crouch=p.climb=p.ride=p.swim=p.glide=false;p.seat=null;p.ground=true;
    if(!seats)for(String m:new String[]{"idle","walk","runway","crouch","swim","glide"}){
     double[] top=new double[6];
     for(int t=0;t<26;t++){act(m,t);if(t<8||t%3!=0)continue;show(0,p.run?1:m.equals("walk")?.8f:0);double[] q=behind();for(int k=0;k<2;k++)if(q[k]>top[k]){top[k]=q[k];top[2+2*k]=q[2+2*k];top[3+2*k]=q[3+2*k];}}
     String s=String.format("%-10s skirt %d %-8s from behind, square px: legs %.2f at %.1f/%.1f  lining %.2f at %.1f/%.1f",id,grand,m,top[0],top[2],top[3],top[1],top[4],top[5]);
     if(only!=null||Boolean.getBoolean("tell"))System.out.println(s);if(top[0]>.6&&!OPEN.contains(id)||top[1]>(RUFFLED.contains(id)?7:2.4))bad.add(s);
     p.run=p.crouch=p.swim=p.glide=false;p.ground=true;
    }
    p.run=p.crouch=p.climb=p.ride=p.swim=p.glide=false;p.seat=null;p.ground=true;
   }
  }
  for(String s:bad)System.out.println(s);assert bad.isEmpty():bad.size()+" skirts with a leg through them";
  System.out.printf("Knees: %d frames of %d outfits, at most %.2f square px of a leg in front of its skirt%n",frames,(n+of-1)/of,most);
 }
 /** Rows of free ruffles along the hem. They curl, so their own undersides show between the waves. The skirt itself has no lining that could come through. */
 static final Set<String> RUFFLED=Set.of("sunsetcascade");
 /** Short skirts and a slit: in a wide step a leg belongs before the cloth. */
 static final Set<String> OPEN=Set.of("ermine","peony","camellia","olive","maison");
 public static void main(String[] a){new KneeCheck().verify();}
}
