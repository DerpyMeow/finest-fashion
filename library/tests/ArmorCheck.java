package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import java.util.*;

/**
 * Armor on every outfit. Each piece and material must build with sound geometry, partial sets must leave the rest alone,
 * and no cloth of the skirt may cover the plates in any movement.
 */
public class ArmorCheck extends WardrobeCheck.Scenario {
 static final int TURN=360,ROWS=270;final float[] cloth=new float[TURN*ROWS];float[] mid;final float[] plate=new float[TURN*ROWS];final Mesh[] whose=new Mesh[TURN*ROWS];String place="";
 /** The two oldest outfits are only taken apart when they are changed. */
 static List<Wardrobe.Part> parts(){return Wardrobe.current==null?List.of():List.of(Wardrobe.current.parts);}
 static boolean armor(Wardrobe.Part p){return p.component.startsWith("armor_");}
 static int cell(float x,float z){return Math.floorMod((int)(Math.toDegrees(Math.atan2(x,z))+360),360);}
 void lay(float[] map,Loom.Bolt c){
  for(int f=0;f<c.mesh.index.length;f+=4)for(int i=0;i<=3;i++)for(int k=0;k<=3;k++){
   float u=i/3f,v=k/3f;float[] p=new float[3];for(int a=0;a<3;a++){float q0=c.data[c.mesh.index[f]*6+a],q1=c.data[c.mesh.index[f+1]*6+a],q2=c.data[c.mesh.index[f+2]*6+a],q3=c.data[c.mesh.index[f+3]*6+a];p[a]=16*((1-u)*(1-v)*q0+u*(1-v)*q1+u*v*q2+(1-u)*v*q3);}
   int h=(int)((p[1]+1)*10);if(h<0||h>=ROWS)continue;p[2]-=mid[h];int t=h*TURN+cell(p[0],p[2]);float r=(float)Math.hypot(p[0],p[2]);if(r>map[t]){map[t]=r;if(map==cloth)whose[t]=c.mesh;}}
 }
 /** On flat hips a plate is compared with its surroundings, .4 pixel up and down. Share of the skirt plates that lies more than a fifth of a pixel under cloth, and the deepest place. */
 double[] measure(Set<Mesh> plates,Set<Mesh> skirts){
  Arrays.fill(cloth,0);Arrays.fill(plate,0);Loom l=Avatar.at.loom;mid=Puppet.axis(l,p.crouch,ROWS);
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null)continue;if(plates.contains(c.mesh))lay(plate,c);else if(skirts.contains(c.mesh))lay(cloth,c);}
  int all=0,under=0;double deep=0;for(int i=0;i<plate.length;i++)if(plate[i]>0){all++;float r=plate[i];for(int k=-4;k<=4;k++){int j=i+k*TURN;if(j>=0&&j<plate.length)r=Math.max(r,plate[j]);}double d=cloth[i]-r;if(d>.2){under++;if(d>deep){deep=d;String part="";for(var p:parts())if(p.mesh==whose[i])part=p.component;place=String.format("%s at height %.1f, %d degrees",part,i/TURN*.1-1,i%TURN);}}}
  return new double[]{all==0?0:under/(double)all,deep,all};
 }
 static final int SIZE=400;float[] near=new float[SIZE*SIZE],over=new float[SIZE*SIZE];
 /** What somebody in front of a seated figure and a little above her sees. Plates far behind the lap are hidden rightly. Around her axis a lap that lies flat cannot be measured. */
 double[] look(Set<Mesh> plates,Set<Mesh> skirts,double yaw){
  Arrays.fill(near,99);Arrays.fill(over,99);Loom l=Avatar.at.loom;double cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(.7),sp=Math.sin(.7);
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null)continue;float[] to=plates.contains(c.mesh)?near:skirts.contains(c.mesh)?over:null;if(to==null)continue;
   for(int f=0;f<c.mesh.index.length;f+=4){double[][] q=new double[4][];double wide=0;for(int i=0;i<4;i++){int o=c.mesh.index[f+i]*6;double x=16*c.data[o],y=16*c.data[o+1],z=16*c.data[o+2],a=x*cy+z*sy,e=z*cy-x*sy;q[i]=new double[]{a,y*cp-e*sp,e*cp+y*sp};if(i>0)wide=Math.max(wide,Math.hypot(q[i][0]-q[0][0],q[i][1]-q[0][1]));}
    int n=(int)Math.min(60,Math.ceil(wide*12)+1);for(int i=0;i<=n;i++)for(int k=0;k<=n;k++){double u=i/(double)n,v=k/(double)n;double[] g=new double[3];for(int a=0;a<3;a++)g[a]=(1-u)*(1-v)*q[0][a]+u*(1-v)*q[1][a]+u*v*q[2][a]+(1-u)*v*q[3][a];
     int px=(int)Math.floor(g[0]*10)+SIZE/2,py=(int)Math.floor(g[1]*10)+SIZE/4;if(px<0||py<0||px>=SIZE||py>=SIZE)continue;int t=py*SIZE+px;if(g[2]<to[t])to[t]=(float)g[2];}}}
  int all=0,under=0;double deep=0;for(int i=0;i<near.length;i++)if(near[i]<99){double d=near[i]-over[i];if(d>2)continue;all++;if(d>.1){under++;if(d>deep){deep=d;place=String.format("seen at %.1f, %.1f",(i%SIZE-SIZE/2)*.1,(i/SIZE-SIZE/4)*.1);}}}
  return new double[]{all==0?0:under/(double)all,deep,all};
 }
 void draw(){d.masked=true;Avatar.at.loom.key=null;Puppet.pose(d.parts,p,tick,p.run?1:.6f,tick);d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,o,l,nx,ny,nz)->{},137,p,tick,p.run?1:.6f,.5f,tick,0,0);d.masked=false;}
 /** Their skirts lie on the thighs, so the crease of the hips closes over the upper plates of a seated wearer. */
 static final Set<String> CLOSE=Set.of("maison","olive","camellia","vivienne");
 static final String[] MOVES={"idle","turning","walking","sprinting","crouching","riding"};
 void move(int m,int t){
  p.run=m==3;p.crouch=m==4;p.ride=m==5;
  if(m==1)p.f_20883_+=14;if(m==2)p.z+=.13;if(m==3)p.z+=.28;if(m==4&&t%20<10)p.z+=.05;
  step();
 }
 /** Share of the quads whose corners run round their normal the way the game expects. Shader packs light by it. */
 static double turned(Mesh m){int good=0,all=0;for(int f=0;f<m.index.length;f+=4){int a=m.index[f]*8,b=m.index[f+1]*8,c=m.index[f+2]*8,e=m.index[f+3]*8;float[] v=m.v;double x=v[c]-v[a],y=v[c+1]-v[a+1],z=v[c+2]-v[a+2],i=v[e]-v[b],j=v[e+1]-v[b+1],k=v[e+2]-v[b+2],d=(y*k-z*j)*(v[a+5]+v[b+5]+v[c+5]+v[e+5])+(z*i-x*k)*(v[a+6]+v[b+6]+v[c+6]+v[e+6])+(x*j-y*i)*(v[a+7]+v[b+7]+v[c+7]+v[e+7]);if(Math.abs(d)<1e-12)continue;all++;if(d>0)good++;}return all==0?1:good/(double)all;}
 static int sound(Wardrobe.Part p,String what){
  float[] v=p.mesh.v;for(float f:v)assert Float.isFinite(f):what+" has a broken point";
  for(int j=0;j<v.length;j+=8){assert v[j+3]>=-.001&&v[j+3]<=1.001&&v[j+4]>=-.001&&v[j+4]<=1.001:what+" leaves its page";double n=Math.sqrt(v[j+5]*v[j+5]+v[j+6]*v[j+6]+v[j+7]*v[j+7]);assert n>.5&&n<1.5:what+" has a broken normal";assert Math.abs(v[j])<2&&v[j+1]>-1.4&&v[j+1]<1.7:what+" flies off";}
  assert turned(p.mesh)>.97:what+" is lit from the wrong side in shader packs";
  return p.mesh.index.length/4;
 }
 void wear(Look l,Gear g){Avatar.self.look=l;Avatar.self.set=g;Avatar.self.shown=null;Avatar.self.change(true);}
 void verify(){
  com.mojang.blaze3d.vertex.PoseStack.real=true;
  Atelier.on=true;Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();
  int share=Integer.getInteger("share",0),of=Integer.getInteger("of",1),n=0,sets=0,most=0;double worst=0;String only=System.getProperty("look"),where="";
  var bad=new ArrayList<String>();String[] names={"armor_helmet","armor_chest","armor_legs","armor_boots"};
  for(String id:Catalog.ids()){
   if(only!=null&&!id.equals(only)||n++%of!=share)continue;
   Look plain=Look.preset(id);wear(plain.copy(),Gear.NONE);
   for(var p:parts())assert !armor(p):id+" wears armor without equipment";
   int bare=0;for(var p:parts())bare+=p.mesh.index.length/4;
   for(int kind=0;kind<6;kind++){
    // The full set, then each piece alone.
    var x=new Gear.Piece(kind,kind==0?0x7a3a9c:-1,true,kind*2,0xf2c53d);
    for(int piece=-1;piece<4;piece++){
     Gear g=new Gear(piece<0||piece==0?x:null,piece<0||piece==1?x:null,piece<0||piece==2?x:null,piece<0||piece==3?x:null);
     wear(plain.copy(),g);sets++;int quads=0;var seen=new TreeSet<String>();
     for(var p:parts()){if(!armor(p)){assert !p.mesh.glint:id+": "+p.component+" glints";continue;}seen.add(p.component);quads+=sound(p,id+" "+Gear.KINDS[kind]+" "+p.component);}
     assert piece<0?seen.size()>=4:seen.size()>=1:id+" "+Gear.KINDS[kind]+" piece "+piece+" shows "+seen;
     if(piece<0){boolean glint=false,trim=false;for(var p:parts())if(armor(p)){glint|=p.mesh.glint;trim|=p.mesh.tint==0xff3dc5f2;}assert glint:id+" does not glint";assert trim:id+" shows no trim";
      if(quads>most){most=quads;where=id+" "+Gear.KINDS[kind];}}
    }
   }
   // In a crouch the middle of the hips is only estimated, so its limit is wide. There pictures from the game decide.
   // A narrow gown with a train keeps that train behind the plates of whoever sits or crouches, and its lap folds over their upper edge.
   // No cloth over the plates, in both skirts and with and without the outer garment.
   for(int kind:new int[]{Gear.IRON,Gear.DIAMOND})for(int grand=0;grand<2;grand++){
    Look l=plain.copy();l.state=l.state&~(Look.GRAND|Look.OUTER)|grand;wear(l,Gear.suit(kind));p.f_20883_=0;p.x=p.z=0;Events.motion.reset(p);
    for(int m=0;m<MOVES.length;m++){
     double share2=0,deep=0;
     for(int t=0;t<24;t++){move(m,t);if(t%6!=5)continue;draw();
      Set<Mesh> plates=Collections.newSetFromMap(new IdentityHashMap<>()),skirts=Collections.newSetFromMap(new IdentityHashMap<>());
      for(var q:parts())if(armor(q)&&q.slot==5)plates.add(q.mesh);else if(!armor(q)&&(q.slot==5||q.slot==8))skirts.add(q.mesh);
      double[] q=m==5?look(plates,skirts,(t/6-1.5)*.5):measure(plates,skirts);assert q[2]>200:id+" shows no skirt plates while "+MOVES[m];share2=Math.max(share2,q[0]);deep=Math.max(deep,q[1]);}
     worst=Math.max(worst,share2);boolean train=GaitCheck.LONG_GOWNS.contains(id);boolean close=train||CLOSE.contains(id);if(share2>(m==5?close?.66:.33:m==4?train?.35:.20:.06))bad.add(String.format("%s %s grand %d %s: %.1f%% of the plates under cloth, %.2f deep, %s",id,Gear.KINDS[kind],grand,MOVES[m],share2*100,deep,place));
     p.run=p.crouch=p.ride=false;
    }
   }
   Avatar.self.set=null;wear(plain.copy(),Gear.NONE);int again=0;for(var p:parts())again+=p.mesh.index.length/4;assert again==bare:id+" is changed after the armor comes off";
  }
  for(String s:bad)System.out.println(s);
  System.out.printf("Armor: %d sets, most quads %d (%s), worst plate cover %.1f%%%n",sets,most,where,worst*100);
  assert bad.isEmpty():"Cloth over plates";
 }
 public static void main(String[] a){new ArmorCheck().verify();}
}
