package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import java.util.*;

/**
 * Pieces of different outfits together, in every movement, with changed switches, dyes, stockings, a handbag and armor. compat.py starts it and reads the lines.
 * It fails if a look cannot be made or a point is broken. How far a layer comes through the one above it is measured and printed, never judged here.
 * -Dassets=5-2-7,3-1-4 on every preset, or -Drandom=200 mixtures of everything, or -Dcover=47 a plan in which everything meets everything, or -Dplain=true for the presets themselves.
 */
public class CombineCheck extends WardrobeCheck.Scenario {
 static final int TURN=120,ROWS=135;float[] mid;final float[] in=new float[TURN*ROWS],out=new float[TURN*ROWS];
 /** What lies under what. The skin counts as a layer too. */
 static final String[][] LAYERS={{"body","bodice"},{"bodice","jacket"},{"bodice","waist"},{"bodice","collar"},{"underskirt","skirt"},{"skirt","overskirt"},{"skirt","drapery"},{"bodice","skirt"}};
 static final String[] MOVES={"idle","turning","walking","sprinting","crouching","sitting","riding","swimming","gliding"};
 private void lay(float[] map,Loom.Bolt c,float cx){
  for(int f=0;f<c.mesh.index.length;f+=4)for(int i=0;i<4;i++)for(int k=0;k<4;k++){
   float u=(i+.5f)/4,v=(k+.5f)/4,x=0,y=0,z=0;for(int n=0;n<4;n++){int o=c.mesh.index[f+n]*6;float w=(n==0||n==3?1-u:u)*(n<2?1-v:v)*16;x+=w*c.data[o];y+=w*c.data[o+1];z+=w*c.data[o+2];}
   int h=(int)((y+10)*4);if(h<0||h>=ROWS)continue;int m=Math.max(0,(int)((y+1)*10));z-=y<-1?0:mid[Math.min(269,m)];x-=cx;int t=h*TURN+Math.floorMod((int)((Math.atan2(x,z)/Math.PI/2+1)*TURN),TURN);map[t]=Math.max(map[t],(float)Math.hypot(x,z));}
 }
 /** Share of the places covered by the outer layer where the inner one lies more than .15 pixels further out, and the mean depth there. */
 private double[] through(String inner,String outer,float cx,int... slots){
  Arrays.fill(in,0);Arrays.fill(out,0);Loom l=Avatar.at.loom;var a=new HashSet<Mesh>();var b=new HashSet<Mesh>();
  for(var p:Wardrobe.current.parts){boolean here=false;for(int s:slots)here|=p.slot==s;if(!here||p.alpha)continue;if(p.component.equals(inner))a.add(p.mesh);if(p.component.equals(outer))b.add(p.mesh);}
  if(a.isEmpty()||b.isEmpty())return null;
  for(int i=0;i<l.used;i++){var c=l.bolts.get(i);if(c.mesh==null)continue;if(a.contains(c.mesh))lay(in,c,cx);else if(b.contains(c.mesh))lay(out,c,cx);}
  int all=0,bad=0;double deep=0;for(int i=0;i<in.length;i++)if(in[i]>0&&out[i]>0){all++;double d=in[i]-out[i];if(d>6){all--;continue;}if(d>.15){bad++;deep+=d;}}return all<20?null:new double[]{bad/(double)all,bad==0?0:deep/bad};
 }
 // ---- what an eye sees of a layer that should be covered
 static final String[] CLOTHS={"body","bodice","jacket","waist","collar","underskirt","skirt","overskirt","drapery"};static final int BROAD=300,TALL=300,LOOKS=8;static final float DOT=.15f;
 private final float[][] first=new float[CLOTHS.length+1][],veil=new float[CLOTHS.length][],back=new float[CLOTHS.length][],good=new float[CLOTHS.length+1][];private final boolean[][] wrong=new boolean[CLOTHS.length+1][BROAD*TALL];
 /** Square pixels in which an inner layer is the first thing seen and the layer that should cover it lies less than .7 pixels behind it, sheer or not. The most of eight sides, two of them from above. */
 private Map<String,Double> pokes(){
  var number=new IdentityHashMap<Mesh,Integer>();var names=List.of(CLOTHS);for(var q:Wardrobe.current.parts){int k=names.indexOf(q.component);if(q.streamer||q.alpha&&k<0)continue;number.put(q.mesh,q.alpha?CLOTHS.length+1+k:k<0?CLOTHS.length:k);}
  Loom l=Avatar.at.loom;var best=new TreeMap<String,Double>();float[] X=new float[4],Y=new float[4],Z=new float[4];
  for(int eye=0;eye<LOOKS;eye++){
   double a=eye<6?eye*Math.PI/3:eye*Math.PI,b=eye<6?.12:.6;float ca=(float)Math.cos(a),sa=(float)Math.sin(a),cb=(float)Math.cos(b),sb=(float)Math.sin(b);
   for(int k=0;k<first.length;k++){if(first[k]==null)first[k]=new float[BROAD*TALL];Arrays.fill(first[k],99);if(good[k]==null)good[k]=new float[BROAD*TALL];Arrays.fill(good[k],99);}for(int k=0;k<veil.length;k++){if(veil[k]==null)veil[k]=new float[BROAD*TALL];Arrays.fill(veil[k],99);if(back[k]==null)back[k]=new float[BROAD*TALL];Arrays.fill(back[k],99);}
   for(int o=0;o<l.used;o++){var c=l.bolts.get(o);Integer k=c.mesh==null?null:number.get(c.mesh);if(k==null)continue;float[] to=k<first.length?first[k]:veil[k-first.length];int[] q=c.mesh.index;float[] rest=c.mesh.v;boolean[] turned=k<first.length?wrong[k]:null;
    for(int f=0;f<q.length;f+=4){
     int h=q[f]*8,g=q[f]*6;boolean inside=rest[h]*rest[h+5]+rest[h+2]*rest[h+7]<0;if(turned!=null)inside|=(c.data[g+5]*ca-c.data[g+3]*sa)*cb+c.data[g+4]*sb>0;if(turned==null)to=inside?back[k-first.length]:veil[k-first.length];
     for(int i=0;i<4;i++){int j=q[f+i]*6;float x=16*c.data[j],y=16*c.data[j+1],z=16*c.data[j+2],e=z*ca-x*sa;X[i]=(x*ca+z*sa)/DOT+BROAD/2f;Y[i]=(y*cb-e*sb+10)/DOT;Z[i]=e*cb+y*sb;}
     for(int t=1;t<3;t++){float d=(X[t]-X[0])*(Y[t+1]-Y[0])-(X[t+1]-X[0])*(Y[t]-Y[0]);if(Math.abs(d)<1e-6f)continue;
      int x0=Math.max(0,(int)Math.ceil(Math.min(X[0],Math.min(X[t],X[t+1])))),x1=Math.min(BROAD-1,(int)Math.max(X[0],Math.max(X[t],X[t+1]))),y0=Math.max(0,(int)Math.ceil(Math.min(Y[0],Math.min(Y[t],Y[t+1])))),y1=Math.min(TALL-1,(int)Math.max(Y[0],Math.max(Y[t],Y[t+1])));
      for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float u=((x-X[0])*(Y[t+1]-Y[0])-(X[t+1]-X[0])*(y-Y[0]))/d,v=((X[t]-X[0])*(y-Y[0])-(x-X[0])*(Y[t]-Y[0]))/d;if(u<0||v<0||u+v>1)continue;float z=Z[0]+u*(Z[t]-Z[0])+v*(Z[t+1]-Z[0]);int i=y*BROAD+x;if(z<to[i]){to[i]=z;if(turned!=null)turned[i]=inside;}if(turned!=null&&!inside&&z<good[k][i])good[k][i]=z;}}}}
   // -Dpicture=DIR draws what this sees: one shade for each layer, and white where an inner one is in front.
   if(!System.getProperty("picture","").isEmpty())picture(eye);
   for(var y:LAYERS){float[] in=first[names.indexOf(y[0])],over=first[names.indexOf(y[1])],thin=veil[names.indexOf(y[1])],lower=back[names.indexOf(y[1])];boolean[] off=wrong[names.indexOf(y[0])];int n=0,above=0,below=0;
    for(int i=0;i<in.length;i++){float z=in[i];if(z<98&&!off[i]&&thin[i]<z&&Math.abs(lower[i]-z)<.7f){if(lower[i]<z)above++;else below++;}if(z>98||off[i]||!behind(z,over[i])&&!behind(z,thin[i]))continue;boolean seen=true;for(var w:first)if(w[i]<z){seen=false;break;}if(seen)n++;}
    if(n>0)best.merge(y[0]+">"+y[1],n*(double)DOT*DOT,Math::max);
    // Both sides of sheer cloth over what lies under it, or both hidden, look even. Some of each makes blotches.
    int blot=Math.min(above,below);if(blot>0)best.merge(y[0]+">"+y[1]+" sheer",blot*(double)DOT*DOT,Math::max);}
   for(int k=1;k<CLOTHS.length;k++){int n=0;for(int i=0;i<BROAD*TALL;i++)if(lining(k,i))n++;if(n>0)best.merge(CLOTHS[k]+">"+CLOTHS[k],n*(double)DOT*DOT,Math::max);}
  }
  return best;
 }
 /** The inside of a piece is seen, and its own outside lies right behind it. */
 private boolean lining(int k,int i){float z=first[k][i];if(z>98||!wrong[k][i]||good[k][i]-z>.5f||good[k][i]<=z)return false;for(var w:first)if(w[i]<z)return false;return true;}
 private static boolean behind(float z,float over){return over-z>=.03f&&over-z<=.7f;}
 private String title="";
 private void picture(int eye){
  byte[] o=new byte[BROAD*TALL*3];
  for(int i=0;i<BROAD*TALL;i++){int k=-1;float z=98;for(int j=0;j<first.length;j++)if(first[j][i]<z){z=first[j][i];k=j;}if(k<0)continue;
   boolean bad=false;for(var y:LAYERS){int a=List.of(CLOTHS).indexOf(y[0]),b=List.of(CLOTHS).indexOf(y[1]);if(a==k&&!wrong[k][i]&&(behind(z,first[b][i])||behind(z,veil[b][i])))bad=true;}
   int c=bad?0xffffff:k<CLOTHS.length&&lining(k,i)?0xffff00:new int[]{0x806050,0x4040a0,0x407070,0x909030,0x903090,0xa03020,0x207030,0x205090,0x604080,0x303030}[k];for(int j=0;j<3;j++)o[i*3+j]=(byte)(c>>16-8*j);}
  try(var w=new java.io.FileOutputStream(System.getProperty("picture")+"/"+title.replaceAll("\\W+","_")+"_"+eye+".ppm")){w.write(("P6 "+BROAD+" "+TALL+" 255\n").getBytes());w.write(o);}catch(java.io.IOException e){throw new AssertionError(e);}
 }
 // ---- how much of a piece is seen
 static final int EYES=12,SIDE=260;static final float FINE=.2f;final float[] near=new float[SIDE*SIDE*2],glass=new float[SIDE*SIDE*2];final int[] mine=new int[SIDE*SIDE*2];
 /** What is seen of every place from twelve sides, eight level and four from above, in square pixels of the model, the best of all sides. Sheer cloth hides nothing. */
 private Map<String,Double> seen(){
  var names=new ArrayList<String>(List.of(""));var number=new IdentityHashMap<Mesh,Integer>();var sheer=new HashSet<Mesh>();
  for(var p:Wardrobe.current.parts){int k=names.indexOf(p.component);if(k<0){k=names.size();names.add(p.component);}number.put(p.mesh,k);if(p.alpha)sheer.add(p.mesh);}
  Loom l=Avatar.at.loom;var best=new TreeMap<String,Double>();
  for(int eye=0;eye<EYES;eye++){
   double a=eye<8?eye*Math.PI/4:(eye-8)*Math.PI/2+.4,b=eye<8?.1:.7,ca=Math.cos(a),sa=Math.sin(a),cb=Math.cos(b),sb=Math.sin(b);Arrays.fill(near,99);Arrays.fill(mine,0);int[] n=new int[names.size()];
   for(int pass=0;pass<2;pass++)for(int o=0;o<l.used;o++){var c=l.bolts.get(o);Integer k=c.mesh==null?null:number.get(c.mesh);if(c.mesh==null||c.slot>15||sheer.contains(c.mesh)!=(pass==1))continue;if(pass==1){Arrays.fill(glass,99);}
    for(int f=0;f<c.mesh.index.length;f+=4){double[] q=new double[12];double wide=0;for(int i=0;i<4;i++){int j=c.mesh.index[f+i]*6;double x=16*c.data[j],y=16*c.data[j+1],z=16*c.data[j+2],u=x*ca+z*sa,e=z*ca-x*sa;q[i*3]=u;q[i*3+1]=y*cb-e*sb;q[i*3+2]=e*cb+y*sb;if(i>0)wide=Math.max(wide,Math.abs(q[i*3]-q[i*3-3])+Math.abs(q[i*3+1]-q[i*3-2]));}
     int m=(int)Math.min(24,Math.ceil(wide/FINE)+1);for(int i=0;i<m;i++)for(int h=0;h<m;h++){double u=(i+.5)/m,v=(h+.5)/m,w0=(1-u)*(1-v),w1=u*(1-v),w2=u*v,w3=(1-u)*v;int px=(int)((w0*q[0]+w1*q[3]+w2*q[6]+w3*q[9])/FINE)+SIDE/2,py=(int)((w0*q[1]+w1*q[4]+w2*q[7]+w3*q[10])/FINE)+SIDE/2;if(px<0||py<0||px>=SIDE||py>=SIDE*2)continue;
      int t=py*SIDE+px;float z=(float)(w0*q[2]+w1*q[5]+w2*q[8]+w3*q[11]);if(pass==0){if(z<near[t]){near[t]=z;mine[t]=k==null?0:k;}}else if(z<near[t]&&glass[t]==99){glass[t]=z;if(k!=null)n[k]++;}}}}
   for(int k:mine)n[k]++;for(int k=1;k<n.length;k++)best.merge(names.get(k),n[k]*(double)FINE*FINE,Math::max);
  }
  return best;
 }
 private Map<String,Double> shown(Look l){wear(l.copy(),Gear.NONE);d.masked=true;Avatar.at.loom.key=null;Puppet.pose(d.parts,p,tick,0,tick);d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,o,q,nx,ny,nz)->{},137,p,tick,0,.5f,tick,0,0);d.masked=false;return seen();}
 /** The smallest rule of the library that brings a hidden piece back: away from the middle of the head or the body, or wider all round. */
 private void solve(Look l,String slot,String me,String beside,double own,double now){
  try{var f=Catalog.class.getDeclaredField("fittings");f.setAccessible(true);@SuppressWarnings("unchecked") var rules=(Map<String,List<Catalog.Fitting>>)f.get(null);var before=rules.get(me);
   float[] lo={99,99,99},hi={-99,-99,-99};boolean head=false;for(var q:Wardrobe.current.parts)if(q.component.equals(slot)){head|=q.slot<2;for(int j=0;j<q.mesh.v.length;j+=8)for(int k=0;k<3;k++){lo[k]=Math.min(lo[k],q.mesh.v[j+k]*16);hi[k]=Math.max(hi[k],q.mesh.v[j+k]*16);}}
   double x=(lo[0]+hi[0])/2,y=head?(lo[1]+hi[1])/2+5:0,z=(lo[2]+hi[2])/2,n=Math.sqrt(x*x+y*y+z*z);boolean round=!head&&n<4.5;double best=now;String rule="";
   for(int i=1;i<=16;i++){float[] move={0,0,0},size={1,1,1};if(round)size=new float[]{1+.025f*i,1,1+.025f*i};else move=new float[]{(float)(x/n*.25*i),(float)(y/n*.25*i),(float)(z/n*.25*i)};
    rules.put(me,List.of(new Catalog.Fitting(beside,move,size,new float[3])));l.edit(slot).x=i*.01f;double s=shown(l).getOrDefault(slot,0d);
    if(s>best+.02*own){best=s;rule=String.format(Locale.ROOT,"%.2f %.2f %.2f\t%.3f %.3f %.3f",move[0],move[1],move[2],size[0],size[1],size[2]);}if(s>=.7*own)break;}
   if(before==null)rules.remove(me);else rules.put(me,before);l.edit(slot).x=0;System.out.printf(Locale.ROOT,"SOLVE\t%s\t%s\t%.2f\t%.2f\t%s%n",me,beside,now/own,best/own,rule);
  }catch(ReflectiveOperationException e){throw new AssertionError(e);}
 }
 /** Everything of one place beside everything of another. What little is seen of a piece is held against its own preset. */
 private int pairs(String one,String two,int share,int of){
  int made=0,n=0;String only=System.getProperty("only",""),next=System.getProperty("beside","");
  for(String a:Catalog.sources()){if(!Composer.offers(a,one)||Catalog.OPTIONS.containsKey(one))continue;
   String base=Catalog.known(a)?a:"rose";
   for(int form=0;form<2;form++){
    Look home=Look.preset(base);if(!a.equals(base))home.edit(one).from=a;home.state|=Look.HAT|Look.VEIL|Look.EXTRA;home.state=home.state&~(Look.OUTER|Look.FAN|Look.GRAND|Look.HAIR)|(form==0?Look.HAIR:0)|(form==1?Look.GRAND:0);
    if(!two.equals("hair")&&form==1&&!Set.of("skirt","overskirt","drapery","underskirt").contains(two))break;
    // -Donly names assets, if not all are asked for.
    var first=home.asset(one);if(first==null||!only.isEmpty()&&!List.of(only.split(",")).contains(first.id()))continue;
    double own=-1;var done=new HashSet<String>();
    for(String b:Catalog.sources()){if(!Composer.offers(b,two)||b.equals(base))continue;Look l=home.copy();l.edit(two).from=b;var at=l.asset(two);var me=l.asset(one);if(at==null||me==null||!next.isEmpty()&&!List.of(next.split(",")).contains(at.id())||!done.add(at.id())||n++%of!=share)continue;
     if(own<0)own=shown(home).getOrDefault(one,0d);if(own<.3)break;double now=shown(l).getOrDefault(one,0d);made++;System.out.printf(Locale.ROOT,"SEEN\t%s\t%s\t%s\t%s\t%.2f\t%.2f%n",one,me.id(),two,at.id(),own,now);
     if(Boolean.getBoolean("solve")&&own>1&&now<.45*own)solve(l,one,me.id(),at.id(),own,now);}
   }
  }
  return made;
 }
 private void frame(String what){
  d.masked=true;Avatar.at.loom.key=null;Puppet.pose(d.parts,p,tick,p.run?1:.6f,tick);int[] n={0};
  d.m_6494_(stack,type->(x,y,z,r,g,b,a,u,v,o,l,nx,ny,nz)->{n[0]++;assert Float.isFinite(x+y+z+u+v+nx+ny+nz)&&Math.abs(x)<8&&Math.abs(y)<8&&Math.abs(z)<8:what+" has a broken point "+x+" "+y+" "+z;assert u>=-.001&&u<=1.001&&v>=-.001&&v<=1.001:what+" leaves its picture at "+u+" "+v+outside();},137,p,tick,p.run?1:.6f,.5f,tick,0,0);
  d.masked=false;assert n[0]>1000:what+" is not drawn";
 }
 /** The pieces with a point outside of their picture. */
 private static String outside(){
  var out=new TreeSet<String>();if(Avatar.at.loom.kit!=null)for(var q:Avatar.at.loom.kit.parts){float[] v=q.mesh.v;for(int i=0;i<v.length;i+=8)for(int k=3;k<5;k++)if(v[i+k]<-.001||v[i+k]>1.001)out.add(q.component+" "+v[i+k]);}return " "+out.stream().limit(6).toList();
 }
 private void wear(Look l,Gear g){Avatar.self.look=l;Avatar.self.set=g;Avatar.self.shown=null;Avatar.self.change(true);p.run=p.crouch=p.ride=p.swim=p.glide=false;p.seat=null;p.ground=true;for(int i=0;i<24;i++)step();}
 /** One broken look must not hide what the others do. The run still fails at its end. */
 private void tried(String what,Look l,Random r){
  try{judge(what,l.copy(),r);}catch(Throwable e){broken++;var at=Arrays.stream(e.getStackTrace()).filter(q->q.getClassName().contains("finestfashion")).limit(5).map(q->q.getMethodName()+":"+q.getLineNumber()).toList();System.out.println("BROKEN\t"+what+"\t"+e+" "+at+"\t"+l.text().replaceAll("\\s*\n\\s*",""));}
 }
 private int broken;
 /** what: name of the mixture, for the report. */
 private void judge(String what,Look l,Random r){
  wear(l.copy(),Gear.NONE);
  var worst=new TreeMap<String,double[]>();var when=new HashMap<String,String>();var out=new TreeMap<String,Double>();
  for(int m=0;m<MOVES.length;m++){
   p.run=m==3;p.crouch=m==4;p.ride=m==5||m==6;p.seat=m==6?new net.minecraft.world.entity.LivingEntity():null;p.swim=m==7;p.glide=m==8;p.ground=m!=8;for(int t=0;t<(m<5?4:12);t++){if(m==7)p.z+=.2;if(m==8){p.z+=.9;p.y-=.2;}if(m==1)p.f_20883_+=14;if(m==2)p.z+=.13;if(m==3)p.z+=.28;step();}
   frame(what+" "+MOVES[m]);mid=Puppet.axis(Avatar.at.loom,p.crouch,270);
   title=what+" "+MOVES[m];for(var q:pokes().entrySet())if(q.getValue()>=.5)out.put(q.getKey()+"\t"+MOVES[m],q.getValue());
   // The axis of the body leans in a run and bends on a horse, there only the drawing itself is checked.
   if(m==3||m>=5)continue;
   for(var y:LAYERS){boolean head=y[1].equals("headwear");if(m==4&&(head||y[0].equals("body")))continue;
    double[] q=head?through(y[0],y[1],0,1):y[1].equals("skirt")||y[1].equals("overskirt")||y[1].equals("drapery")?through(y[0],y[1],0,2,5,8):through(y[0],y[1],0,2);
    if(q==null)continue;String k=y[0]+">"+y[1];if(!worst.containsKey(k)||q[0]>worst.get(k)[0]){worst.put(k,q);when.put(k,MOVES[m]);}}
  }
  p.ride=p.swim=p.glide=false;p.seat=null;p.ground=true;
  worst.forEach((k,q)->{int c=k.indexOf('>');System.out.printf(Locale.ROOT,"THROUGH\t%s\t%s\t%s\t%.4f\t%.3f\t%s\t%s%n",what,k,when.get(k),q[0],q[1],k.startsWith("body")?"":l.source(k.substring(0,c)),l.source(k.substring(c+1)));});
  out.forEach((k,q)->{int c=k.indexOf('>'),e=k.indexOf('\t');System.out.printf(Locale.ROOT,"POKES\t%s\t%s\t%.2f\t%s\t%s%n",what,k,q,k.startsWith("body")?"":l.source(k.substring(0,c)),l.source(k.substring(c+1,e).replace(" sheer","")));});
  // The same look with other switches, colors, stockings and a bag, then with armor over it.
  Look k=l.copy();k.state^=Look.GRAND|Look.GLOVES;k.edit("hosiery").from="net";k.edit("nails").from="pearl";k.edit("handbag").from=Purse.KINDS.keySet().iterator().next();
  for(String s:new String[]{"skirt","bodice","headwear"}){var parts=Composer.pick(k,s);var c=parts.isEmpty()?List.<Catalog.Cloth>of():Composer.cloths(parts);if(!c.isEmpty())k.edit(s).dye.put(c.get(0).number(),r.nextInt(0x1000000));}
  k.state^=Look.HAIR;wear(k,Gear.NONE);frame(what+" changed");
  int kind=r.nextInt(6);var x=new Gear.Piece(kind,-1,false,-1,0);wear(l.copy(),new Gear(x,x,x,x));p.z+=.13;step();frame(what+" in armor");
  assert Look.parse(l.text(),true).text().equals(l.text());
 }
 private static Look dressed(String base,Catalog.Asset a){Look l=Look.preset(base);if(!a.outfit().equals(base)){var p=l.edit(a.slot());p.from=a.outfit();if(a.form().startsWith("style"))p.style=a.form().charAt(5)-'0';}
  if(a.form().contains("grand"))l.state|=Look.GRAND;if(a.form().contains("day"))l.state&=~Look.GRAND;if(a.form().contains("gloved"))l.state|=Look.GLOVES;if(a.form().contains("bare"))l.state&=~Look.GLOVES;if(a.slot().equals("fan")){l.state|=Look.FAN;l.state&=~Look.OUTER;}if(a.slot().equals("stole")||a.slot().equals("handpiece")){l.state|=Look.OUTER;l.state&=~Look.FAN;}return l;}
 void verify(){
  com.mojang.blaze3d.vertex.PoseStack.real=true;Atelier.on=true;Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();
  int share=Integer.getInteger("share",0),of=Integer.getInteger("of",1),n=0,made=0;var ids=Catalog.ids();
  if(Boolean.getBoolean("plain"))for(String o:ids)for(int g=0;g<2;g++)if(n++%of==share&&System.getProperty("look",o).equals(o)){Look l=Look.preset(o);l.state=l.state&~Look.GRAND|g;judge(o+(g==1?" grand":" day"),l,new Random(n));made++;}
  if(!System.getProperty("assets","").isEmpty())for(String i:System.getProperty("assets").split(",")){
   var home=Catalog.asset(i);if(home.isEmpty())throw new IllegalArgumentException(i+" is not in this JAR");
   for(String o:ids)if(n++%of==share){judge(i+" on "+o,dressed(o,home.stream().filter(a->a.outfit().equals(o)).findFirst().orElse(home.get(0))),new Random(n));made++;}
  }
  if(!System.getProperty("pairs","").isEmpty())for(String q:System.getProperty("pairs").split(","))made+=pairs(q.substring(0,q.indexOf('/')),q.substring(q.indexOf('/')+1),share,of);
  int many=Integer.getInteger("random",0);
  for(int i=0;i<many;i++)if(n++%of==share){
   var r=new Random(7919L*i+Integer.getInteger("seed",1));String o=ids.get(r.nextInt(ids.size()));Look l=Look.preset(o);l.state=r.nextInt(256);var name=new StringBuilder("mix ").append(i).append(": ").append(o);
   for(String s:Look.SLOTS){if(Catalog.OPTIONS.containsKey(s)||r.nextInt(2)==0)continue;var from=Catalog.sources().stream().filter(q->Composer.offers(q,s)).toList();if(from.isEmpty())continue;String q=from.get(r.nextInt(from.size()));if(q.equals(o))continue;l.edit(s).from=q;name.append(", ").append(s).append(" ").append(q);}
   l.measured=r.nextInt(3)==0;if(Boolean.getBoolean("texts"))System.out.println("LOOK\t"+i+"\t"+l.text().replaceAll("\\s*\n\\s*",""));else tried(name.toString(),l,r);made++;
  }
  // Two looks of the plan share the choice for at most one place, so with a prime number as the side every pair of choices for two places comes exactly once.
  int side=Integer.getInteger("cover",0),part=Integer.getInteger("part",0),parts=Integer.getInteger("parts",1);
  for(int form=0;form<2;form++)for(int i=0;i<side;i++)for(int j=0;j<side;j++)if(n++%parts==part&&n/parts%of==share){
   String o=ids.get((i+j*3+form)%ids.size());Look l=Look.preset(o);l.state=Look.GLOVES|Look.OUTER|Look.HAT|Look.VEIL|Look.EXTRA|(form==0?Look.GRAND:0)|((i+j)%2==0?Look.HAIR:0);int k=0;
   for(String s:Look.SLOTS){if(Catalog.OPTIONS.containsKey(s))continue;var from=Catalog.sources().stream().filter(q->Composer.offers(q,s)).toList();k++;if(from.isEmpty())continue;
    int v=(i+k*j)%side,m=from.size();String q=from.get(m<=side?v%m:(v+side*form)%m);if(!q.equals(o))l.edit(s).from=q;}
   var figures=List.copyOf(Catalog.figures().keySet());l.shape=figures.get((i*2+j+form)%figures.size());l.measured=(i+2*j)%3==0;String name="cover "+form+" "+i+" "+j;if(!System.getProperty("look",name).equals(name))continue;if(Boolean.getBoolean("texts"))System.out.println("LOOK\t"+name.substring(6)+"\t"+l.text().replaceAll("\\s*\n\\s*",""));else tried(name,l,new Random(n));made++;
  }
  System.out.println("Combinations made: "+made);assert broken==0:broken+" looks broke";
 }
 public static void main(String[] a){new CombineCheck().verify();}
}
