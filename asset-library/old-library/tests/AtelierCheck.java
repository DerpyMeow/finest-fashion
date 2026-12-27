package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import static dev.finestfashion.Wardrobe.*;
import java.util.*;
import net.minecraft.client.renderer.RenderType;
import net.minecraftforge.client.event.*;

/** The Atelier drawing path must show the garments of the classic path: same corners, same order, same textures. */
public class AtelierCheck extends WardrobeCheck.Scenario {
 static final class Tape {float[] a=new float[1<<16];int n;void put(float... v){if(n+v.length>a.length)a=Arrays.copyOf(a,a.length*2);System.arraycopy(v,0,a,n,v.length);n+=v.length;}}
 int scenes,corners;float worst;
 Map<RenderType,Tape> record(boolean atelier){
  Atelier.on=atelier;Map<RenderType,Tape> r=new IdentityHashMap<>();
  Events.before(new RenderLivingEvent.Pre<>());
  d.m_6494_(stack,type->{Tape t=r.computeIfAbsent(type,k->new Tape());return (x,y,z,cr,cg,cb,ca,u,v,o,l,nx,ny,nz)->{
   assert o==655360&&cr>.3f&&cr<=1&&cg>.3f&&cg<=1&&cb>.3f&&cb<=1&&ca==1;t.put(x,y,z,nx,ny,nz,u,v,l);};},137,p,tick,p.run?1:0,.5f,tick,0,0);
  Events.after(new RenderLivingEvent.Post<>());assert stack.depth==0;
  Atelier.on=false;r.values().removeIf(t->t.n==0);return r;
 }
 void same(String when){
  var a=record(false);var b=record(true);var c=record(true);
  assert a.keySet().equals(b.keySet()):when+": textures";
  for(var e:a.entrySet()){
   Tape x=e.getValue(),y=b.get(e.getKey()),z=c.get(e.getKey());var sheet=Atelier.sheets.get(e.getKey());
   assert x.n==y.n&&x.n==z.n:when+": "+x.n/9+" corners became "+y.n/9;
   assert Arrays.equals(y.a,0,y.n,z.a,0,z.n):when+": a repeated pass differs";
   for(int i=0;i<x.n;i+=9){
    // Faces have evened normals on purpose.
    boolean face=sheet!=null&&sheet.cloth(x.a[i+6],x.a[i+7])==Atelier.FACE;
    for(int k=0;k<9;k++){
     if(face&&k>2&&k<6)continue;
     float off=Math.abs(x.a[i+k]-y.a[i+k]);worst=Math.max(worst,off);
     assert off<1e-4f:when+": value "+k+" moved by "+off;
    }
    float l=y.a[i+3]*y.a[i+3]+y.a[i+4]*y.a[i+4]+y.a[i+5]*y.a[i+5];assert Math.abs(l-1)<.003f:when+": normal "+l;
   }
   corners+=x.n/9;
  }
  scenes++;
 }
 void rest(int n){for(int i=0;i<n;i++)step();}
 static void motion(){
  Spring s=new Spring();var random=new Random(4);float speed=0,jump=0;Atelier.on=true;
  float last=0,step=0;boolean first=true;
  for(int t=0;t<400;t++){
   s.advance(t%40<20?3:-2,.165f,.565f);
   float lo=Math.min(s.older,Math.min(s.prev,s.value)),hi=Math.max(s.older,Math.max(s.prev,s.value));
   for(int i=0;i<50;i++){
    float v=s.at(i/50f);assert v>=lo-1e-5f&&v<=hi+1e-5f:"Motion leaves its path";
    if(!first)jump=Math.max(jump,Math.abs(v-last-step));
    step=first?0:v-last;last=v;first=false;
   }
  }
  assert jump<.0015f:"The speed of the cloth jumps by "+jump;
  Atelier.on=false;
 }
 static void shadows(List<Mesh> meshes)throws Exception{
  var worn=new ArrayList<Shade.Worn>();for(Mesh m:meshes)worn.add(new Shade.Worn(m,0,false));
  var a=Shade.cast(worn);var b=Shade.cast(worn);int dark=0,all=0;
  for(Mesh m:meshes){byte[] x=a.get(m);assert x.length==m.weight.length&&Arrays.equals(x,b.get(m));
   for(byte v:x){int s=v&255;assert s>=Shade.DARKEST;if(s<200)dark++;all++;}}
  assert dark>all/200&&dark<all*3/4:"Shadows cover "+dark+" of "+all;
 }
 static void helpers(){
  int[] sum=new int[500];var jobs=new ArrayList<Runnable>();for(int i=0;i<500;i++){int k=i;jobs.add(()->sum[k]++);}
  for(int r=0;r<50;r++)Hands.all(jobs);
  for(int v:sum)assert v==50;
  boolean told=false;jobs.add(()->{throw new IllegalArgumentException();});
  try{Hands.all(jobs);}catch(IllegalStateException e){told=true;}assert told:"A failed panel must be reported";
 }
 public static void main(String[] args)throws Exception{
  var t=new AtelierCheck();Fit.on=false;Atelier.on=false;Setup.layers(new EntityRenderersEvent.AddLayers());
  t.d=Events.active.get(EntityRenderersEvent.AddLayers.current);
  t.step();t.press(Events.toggle);t.frame();
  for(int i=VIOLET;i<ids.length;i++){
   // The outfits are shared out between several runs.
   String[] share=System.getProperty("share","0/1").split("/");if((i-VIOLET)%Integer.parseInt(share[1])!=Integer.parseInt(share[0])&&i!=ids.length-1)continue;
   Wardrobe.wear(i);Events.worn=true;Events.motion.reset(net.minecraft.client.Minecraft.m_91087_().f_91074_);String id=i==Wardrobe.VIOLET?"violet":i==Wardrobe.CRIMSON?"crimson":Wardrobe.ids[i];
   for(int bits:new int[]{state(),0,255}){
    for(int b=1;b<256;b<<=1)if(has(b)&&((state()^bits)&b)!=0)flip(b);
    t.rest(60);t.same(id+" "+bits+" idle");
    t.p.crouch=true;t.rest(40);t.same(id+" "+bits+" crouch");t.p.crouch=false;
    t.p.run=true;for(int k=0;k<70;k++){t.p.z+=.28;t.step();}t.same(id+" "+bits+" sprint");t.p.run=false;
   }
   for(int k=0;k<3;k++){nextPose();t.rest(50);t.same(id+" pose "+k);}
   if(i==ids.length-1){var m=new ArrayList<Mesh>();for(var g:current.parts)if(g.visible(state())&&g.slot!=3&&g.slot!=4&&g.slot<10)m.add(g.mesh);shadows(m);}
  }
  motion();helpers();
  System.out.println("Atelier path: "+t.scenes+" scenes, "+t.corners+" corners, largest difference "+t.worst);
 }
}
