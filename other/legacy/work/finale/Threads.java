package dev.mian.ronova.client.look;
import dev.mian.ronova.Ronova;
import dev.mian.ronova.ability.Verdict;
import dev.mian.ronova.client.fx.*;
import dev.mian.ronova.net.AbilityFxPayload;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import java.util.*;
import java.util.function.BiConsumer;
import static java.lang.Math.*;

final class Threads {
 static ClientLevel world;
 static final Map<Long,Threads> lights=new LinkedHashMap<>();
 static final ResourceLocation sheet=Ronova.id("textures/entity/celestial/vesper.png");
 static boolean installed;
 final int owner,target,phase;
 final long start,until;
 final Vec3 at;
 Threads(int p,int m,int op,long t,Vec3 pos){
  owner=p;target=m;phase=op;at=pos;start=t;until=t+(op==9?160:op==10?12:op==5?300:op==6?18:op==7?38:op==1?240:op==2?66:17);
 }
 static void install(Map<ResourceLocation,BiConsumer<ClientLevel,AbilityFxPayload>> handlers){
  handlers.put(Verdict.LIGHT,Threads::signal);
  if(!installed){LevelRenderHooks.onCollectSubmits(Threads::render);installed=true;}
 }
 static void clear(){lights.clear();world=null;}
 static void signal(ClientLevel l,AbilityFxPayload packet){
  if(world!=l){clear();world=l;}
  int p=packet.entityId(),m=(int)packet.aux().f_82480_,op=(int)packet.aux().f_82479_;
  long id=((long)p<<32)|(m&0xffffffffL);
  if(op==10){
   Threads seal=lights.get(id);if(seal==null||seal.phase!=9)return;
   lights.put(id,new Threads(p,m,10,l.m_46467_(),seal.at));return;
  }
  if(op==0){lights.values().removeIf(a->a.owner==p&&a.phase<5);return;}
  if(op==4||op==8){lights.remove(id);return;}
  if(lights.size()>=48&&!lights.containsKey(id))lights.remove(lights.keySet().iterator().next());
  lights.put(id,new Threads(p,m,op,l.m_46467_(),packet.pos()));
 }
 static void render(LevelRenderHooks.Context ctx){
  if(world==null||lights.isEmpty()||FxTypes.shadowPass())return;
  long t=world.m_46467_();
  lights.values().removeIf(a->t>=a.until||t<a.start);
  if(lights.isEmpty())return;
  var cam=ctx.levelState().cameraRenderState;Vec3 c=cam.pos;
  float partial=cam.cameraEntityPartialTicks;
  ctx.submitNodeCollector().order(3).submitCustomGeometry(new PoseStack(),FxTypes.glowAdd(sheet),(pose,v)->{
   Aether draw=new Aether(pose,v);
   if(world!=null)for(var link:lights.values())link.draw(draw,c,partial,t+partial-link.start);
  });
 }
 static double local(double prev,double now,double part,double cam){return (prev+(now-prev)*part-cam)*16;}
 void soul(Aether d,Vec3 c,float pt,double age){
  double x=(at.f_82479_-c.f_82479_)*16,y=(at.f_82480_-c.f_82480_)*16,z=(at.f_82481_-c.f_82481_)*16;
  double t=age*.12+target*2.4,alpha=1;
  if(phase==5){
   double up=min(1,age/23);
   y+=5+16*(1-pow(1-up,3))+1.6*sin(t);
   alpha=min(1,min(age/9,(300-age)/24));
  }else if(phase==6){
   Entity p=world.m_6815_(owner);if(p==null)return;
   double a=min(1,age/18),u=a*a*(3-2*a);
   x+=(local(p.f_19790_,p.m_20185_(),pt,c.f_82479_)-x)*u;
   y+=21+(local(p.f_19791_,p.m_20186_(),pt,c.f_82480_)-y-2)*u+11*sin(a*PI);
   z+=(local(p.f_19792_,p.m_20189_(),pt,c.f_82481_)-z)*u;
   alpha=1-pow(a,5);
  }else{
   double a=min(1,age/38);y+=21+54*a*a;x+=5*sin(t);z+=5*cos(t);alpha=1-a*a;
  }
  if(x*x+y*y+z*z>640*640||alpha<=0)return;
  d.star(x,y,z,6.3+.7*cos(t),0x80dfff,.61*alpha,false);
  d.star(x,y,z,3.7,0xfff1bc,alpha,true);
  if(Fast.quality!=2)for(int i=0;i<2;i++){
   double u=t+i*PI;d.star(x+3.25*cos(u),y+1.8*sin(u),z+3.25*sin(u),.94,0xffd37a,.88*alpha,true);
  }
 }
 void draw(Aether d,Vec3 c,float pt,double age){
  if(phase==9||phase==10){
   double x=(at.f_82479_-c.f_82479_)*16,y=(at.f_82480_-c.f_82480_)*16+.9,z=(at.f_82481_-c.f_82481_)*16;
   boolean fade=phase==10;
   double u=fade?1-age/12:min(1,age/13),r=227*(fade?1+.07*age/12:1-pow(1-u,3));
   double a=fade?u:Math.min(u,(160-age)/10);
   if(a<=0)return;
   d.floor(x,y,z,r,age*.004,2,0xffcd79,.76*a);
   if(Fast.quality!=2)d.floor(x,y+.15,z,r*.78,-age*.007,2,0x9edfff,.42*a);
   int n=Fast.quality==2?6:12;
   for(int i=0;i<n;i++){
    double t=i*2*PI/n+age*.004;
    d.star(x+r*.845*cos(t),y+4+2*sin(t*3+age*.12),z+r*.845*sin(t),6,0xffe8ad,.9*a,true);
   }
   return;
  }
  if(phase>=5){soul(d,c,pt,age);return;}
  Entity e=world.m_6815_(target),p=world.m_6815_(owner);
  boolean end=phase==3;
  if(!end&&(e==null||p==null))return;
  double x=end?(at.f_82479_-c.f_82479_)*16:local(e.f_19790_,e.m_20185_(),pt,c.f_82479_);
  double y=end?(at.f_82480_-c.f_82480_)*16:local(e.f_19791_,e.m_20186_(),pt,c.f_82480_);
  double z=end?(at.f_82481_-c.f_82481_)*16:local(e.f_19792_,e.m_20189_(),pt,c.f_82481_);
  if(x*x+y*y+z*z>1024*1024)return;
  double h=end?26:min(90,e.m_20206_()*16);
  int gold=0xffc25d,white=0xfff3cd;
  if(end){
   double fade=pow(max(0,1-age/17),1.6);
   d.floor(x,y+1,z,14+age*1.3,age*.05,2,gold,fade);
   beam(d,x,y,z,184,3+9*fade,white,fade);
   d.star(x,y+13,z,19*fade,white,fade,true);
   return;
  }
  double charge=phase==1?0:min(1,age/60),alpha=phase==1?.64:.94;
  double ring=h+6+sin(age*.14);
  d.floor(x,y+ring,z,11+charge*6,age*.027,2,gold,alpha);
  d.star(x,y+ring+1,z,4+charge*2,white,alpha,true);
  if(phase==2){
   d.floor(x,y+.6,z,13+8*charge,-age*.035,2,gold,.74);
   if(age>40){
    double progress=min(1,(age-40)/19);
    beam(d,x,y+(1-progress)*100,z,135,1.4+progress*3,gold,progress*.93);
   }
  }
  double sx=local(p.f_19790_,p.m_20185_(),pt,c.f_82479_);
  double sy=local(p.f_19791_,p.m_20186_(),pt,c.f_82480_)+20;
  double sz=local(p.f_19792_,p.m_20189_(),pt,c.f_82481_);
  double dx=x-sx,dy=y+h*.64-sy,dz=z-sz;
  int n=Fast.quality==2?8:16;
  double ax=sx,ay=sy,az=sz;
  for(int i=1;i<=n;i++){
   double u=(double)i/n,bx=sx+dx*u,bz=sz+dz*u;
   double by=sy+dy*u+sin(PI*u)*(4+4*charge+1.6*sin(age*.15+u*5+target));
   double w=.54+.35*charge;
   double nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx;
   double f=w/max(.0001,sqrt(nx*nx+ny*ny+nz*nz));nx*=f;ny*=f;nz*=f;
   if(ax*ax+ay*ay+az*az>36){
    d.vertex(ax-nx,ay-ny,az-nz,.258,.5,gold,alpha);
    d.vertex(ax+nx,ay+ny,az+nz,.492,.5,gold,alpha);
    d.vertex(bx+nx,by+ny,bz+nz,.492,.5,gold,alpha);
    d.vertex(bx-nx,by-ny,bz-nz,.258,.5,gold,alpha);
   }
   if(i>1&&i==2+(int)((age*.56+target%7)%(n-1)))d.star(bx,by,bz,2.9,white,.9,true);
   ax=bx;ay=by;az=bz;
  }
 }
 static void beam(Aether d,double x,double y,double z,double height,double width,int rgb,double a){
  for(int i=0;i<2;i++){
   double u=i==0?width:0,v=i==1?width:0;
   d.vertex(x-u,y,z-v,.251,.5,rgb,a);d.vertex(x-u,y+height,z-v,.251,.5,rgb,a);
   d.vertex(x+u,y+height,z+v,.499,.5,rgb,a);d.vertex(x+u,y,z+v,.499,.5,rgb,a);
  }
 }
}
