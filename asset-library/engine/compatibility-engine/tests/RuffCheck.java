package dev.finestfashion;
import net.minecraftforge.client.event.*;
import org.joml.*;
import java.util.*;

/**
 * Two places where the head leaves the shoulders. No hair may go through a collar that stands behind it, and nobody may see into the neck.
 * Hair: every edge of the hair is a line, and lines that cross the collar are counted, in the finished pose. Neck: the edges of the skin that
 * belong to one face only are the rims of holes, and every face up there must show its outside.
 */
public class RuffCheck extends HairCheck {
 static final String LOOK="scarletregent";
 final TreeMap<String,Integer> spots=new TreeMap<>();float turn,tip;static final boolean tellNeck=Boolean.getBoolean("tell");
 void draw(){d.masked=true;Avatar.at.loom.key=null;Puppet.pose(d.parts,p,tick,p.run?1:.6f,tick);d.parts[0].f_104204_+=(float)java.lang.Math.toRadians(turn);d.parts[0].f_104203_+=(float)java.lang.Math.toRadians(tip);
  d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,o,l,nx,ny,nz)->{},137,p,tick,p.run?1:.6f,.5f,tick,0,0);d.masked=false;}
 static FinestFashion.Mesh posed(Loom.Bolt b){
  var m=b.mesh.retile(1);float[] v=m.v;for(int i=0;i<b.mesh.weight.length;i++)for(int k=0;k<3;k++){v[i*8+k]=b.data[i*6+k];v[i*8+5+k]=b.data[i*6+3+k];}
  return m;
 }
 /** Parts of the look by their mesh, so a bolt can tell what it is. */
 Map<FinestFashion.Mesh,String> names(){var m=new IdentityHashMap<FinestFashion.Mesh,String>();for(var q:Wardrobe.current.parts)m.put(q.mesh,q.component);return m;}
 /** Edges of the hair that go through the collar, of all that come near it. */
 int crossed(){
  var names=names();Cast fan=new Cast();Loom l=Avatar.at.loom;int n=0;
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh!=null&&"collar".equals(names.get(c.mesh)))fan.add(posed(c));}
  assert !fan.empty();
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null||!"hair".equals(names.get(c.mesh)))continue;int[] f=c.mesh.index;float[] q=c.data;
   for(int i=0;i<f.length;i++){int a=f[i]*6,e=f[(i&~3)|(i+1&3)]*6;if(a>=e)continue;float x=q[a]*16,y=q[a+1]*16,z=q[a+2]*16,dx=q[e]*16-x,dy=q[e+1]*16-y,dz=q[e+2]*16-z,s=(float)java.lang.Math.sqrt(dx*dx+dy*dy+dz*dz);if(s<1e-4f)continue;
    if(fan.first(x,y,z,dx/s,dy/s,dz/s,0,s)<Cast.MISS){n++;if(Boolean.getBoolean("where")){float[] v=c.mesh.v;int u=f[i]*8;spots.merge(String.format("%d %d %d",java.lang.Math.round(v[u]*16),java.lang.Math.round(v[u+1]*16),java.lang.Math.round(v[u+2]*16)),1,Integer::sum);}}}}
  return n;
 }
 static final int[][] HEAD={{0,0},{0,-15},{0,-30},{0,-50},{0,-80},{0,25},{0,50},{40,0},{-40,0},{35,-25},{-35,-25},{50,-50},{-50,-50},{40,30}};
 int[] collar(Look l,boolean tell,int step){
  Avatar.self.look=l;Avatar.self.shown=null;Avatar.self.change(true);p.f_20883_=0;p.x=p.z=0;FinestFashion.Events.motion.reset(p);int sum=0,worst=0,calm=0;String where="";
  for(int m:new int[]{0,2,3,4,7})for(int h=0;h<HEAD.length;h+=step){
   for(int t=0;t<(h==0?14:2);t++)move(m,t);turn=HEAD[h][0];tip=HEAD[h][1];draw();int c=crossed();sum+=c;if(m!=4&&tip>-45)calm=java.lang.Math.max(calm,c);if(c>worst){worst=c;where=MOVES[m]+" "+turn+" "+tip;}
   if(tell&&c>0)System.out.println("  "+MOVES[m]+" head "+turn+" "+tip+": "+c+" "+spots.entrySet().stream().sorted((q,w)->w.getValue()-q.getValue()).limit(8).toList());spots.clear();
   p.run=p.crouch=p.ride=p.swim=p.glide=false;}
  turn=tip=0;if(tell)System.out.println("worst "+worst+" "+where);return new int[]{sum,worst,calm};
 }
 /** Rims of holes above the collar bones, in the skin as it is worn. */
 static double open(FinestFashion.Mesh m){
  var ends=new HashMap<String,Integer>();var at=new HashMap<String,Double>();
  for(int f=0;f<m.index.length;f+=4)for(int k=0;k<4;k++){int a=m.index[f+k]*8,b=m.index[f+(k+1&3)]*8;String s=key(m.v,a),t=key(m.v,b);if(s.equals(t))continue;String e=s.compareTo(t)<0?s+t:t+s;ends.merge(e,1,Integer::sum);at.put(e,(double)java.lang.Math.min(m.v[a+1],m.v[b+1])*16);}
  double top=99;for(var e:ends.entrySet())if(e.getValue()==1){if(tellNeck&&at.get(e.getKey())<.02)System.out.println(java.util.Arrays.stream(e.getKey().split("[,;]")).map(q->String.format("%.2f",Integer.parseInt(q)/200.)).toList());}for(var e:ends.entrySet())if(e.getValue()==1)top=java.lang.Math.min(top,at.get(e.getKey()));return top;
 }
 static String key(float[] v,int j){return java.lang.Math.round(v[j]*3200)+","+java.lang.Math.round(v[j+1]*3200)+","+java.lang.Math.round(v[j+2]*3200)+";";}
 void verify(){
  com.mojang.blaze3d.vertex.PoseStack.real=true;Atelier.on=true;FinestFashion.Setup.layers(new EntityRenderersEvent.AddLayers());d=FinestFashion.Events.active.get(EntityRenderersEvent.AddLayers.current);step();
  if(Boolean.getBoolean("neck")){
   int n=0;for(String id:Catalog.ids()){Avatar.self.look=Look.preset(id);Avatar.self.shown=null;Avatar.self.change(true);if(Wardrobe.current==null)continue;
    for(var q:Wardrobe.current.parts)if(q.slot==2&&Body.SELF.equals(q.component)&&top(q.mesh)<-1){double o=open(q.mesh);n++;if(tellNeck){System.out.printf("%s open from %.2f, inward %d, faces %d%n",id,o,outward(q.mesh),q.mesh.index.length/4);continue;}assert o>.2:id+" has an open neck at "+o;assert outward(q.mesh)==0:id+" has skin at the neck that faces inward";}}
   assert n>20:"Only "+n+" necks";System.out.println("Closed necks: "+n);return;
  }
  String hair=System.getProperty("hair");
  if(hair!=null){int step=Integer.getInteger("step",1);for(String h:hair.split(",")){Look l=Look.preset(LOOK);if(!h.equals("own")){var q=Catalog.asset(h).get(0);l.edit("hair").from=q.outfit();assert l.asset("hair")!=null&&l.asset("hair").id().equals(h):h+" is not worn but "+l.asset("hair");}boolean one=hair.indexOf(',')<0;int[] r=collar(l,one,step);System.out.println(h+" "+r[0]+" worst "+r[1]+" calm "+r[2]);}return;}
  int[] r=collar(Look.preset(LOOK),false,1);System.out.println("Hair through the standing collar: "+r[0]+" edges in "+5*HEAD.length+" poses, worst "+r[1]+", "+r[2]+" while she stands, walks or rides with the head less than 45 degrees back");assert r[1]<=MOST&&r[2]<=CALM:"Hair goes through the standing collar";
  // Every hairstyle there is, with the head upright, standing, walking, running, riding and crouching.
  var seen=new TreeSet<String>();int most=0;String who="";
  for(String s:Catalog.sources())if(Composer.offers(s,"hair"))for(int style=0;style<2;style++){
   Look l=Look.preset(LOOK);var q=l.edit("hair");q.from=s;q.style=style;var a=l.asset("hair");if(a==null||!seen.add(a.id()))continue;
   int c=collar(l,false,HEAD.length)[1];if(tellNeck)System.out.println(a.id()+" "+c);if(c>most){most=c;who=a.id();}}
  System.out.println(seen.size()+" hairstyles with that collar and the head upright: at most "+most+" edges, "+who);assert seen.size()>=80&&most<=UPRIGHT:who+" goes through the standing collar";
 }
 /** Version 2.5 had 1,167 and 1,161, and more than 1,000 with other long hair. What is left are tips at the seam, under the hair, and the ends of the locks at the cheeks. */
 static final int MOST=240,CALM=60,UPRIGHT=90;
 static double top(FinestFashion.Mesh m){double t=99;for(int j=1;j<m.v.length;j+=8)t=java.lang.Math.min(t,m.v[j]*16);return t;}
 /** Faces of the throat whose winding or normals look at the inside. */
 static int outward(FinestFashion.Mesh m){
  int n=0;float[] v=m.v;for(int f=0;f<m.index.length;f+=4){int a=m.index[f]*8,b=m.index[f+1]*8,c=m.index[f+2]*8,e=m.index[f+3]*8;double y=(v[a+1]+v[b+1]+v[c+1]+v[e+1])*4;if(y>-.2)continue;
   double px=v[c]-v[a],py=v[c+1]-v[a+1],pz=v[c+2]-v[a+2],qx=v[e]-v[b],qy=v[e+1]-v[b+1],qz=v[e+2]-v[b+2],nx=py*qz-pz*qy,ny=pz*qx-px*qz,nz=px*qy-py*qx,x=v[a]+v[c],z=v[a+2]+v[c+2];
   if(java.lang.Math.sqrt(nx*nx+ny*ny+nz*nz)<1e-7)continue;double normal=nx*(v[a+5]+v[c+5])+ny*(v[a+6]+v[c+6])+nz*(v[a+7]+v[c+7]);if(normal<0||x*(v[a+5]+v[c+5])+z*(v[a+7]+v[c+7])-.02*(v[a+6]+v[c+6])<-1e-3)n++;}
  return n;
 }
 public static void main(String[] a){new RuffCheck().verify();}
}
