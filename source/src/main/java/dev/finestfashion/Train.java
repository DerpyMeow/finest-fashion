package dev.finestfashion;

import java.util.Arrays;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import org.joml.*;
import static java.lang.Math.*;

/**
 * A ceremonial train that lies on the ground of the world. A small net of points, pinned to the hem, is dragged along where she went: it follows
 * her path, climbs stairs, stops at walls, gathers when she turns or stands still, goes round her skirt and hangs down when she floats. On a throne it is swept
 * out beside her and lies before the steps. Every point of the panel is laid
 * on that net by its place in the cloth, so lining, embroidery and stones stay together. Only a panel that reaches more than four blocks behind her
 * is such a train. All others keep the motion they always had. While nothing moves the net lies exactly as the train was cut.
 */
final class Train {
    static final int ROWS=20,COLS=5;
    /** Where the net begins behind her, in pixels, and how far a panel has to reach to be a train. */
    static final float FROM=12,LONG=64,GROUND=24;
    /** Shortest and longest, as a share of the length it was cut in. */
    static final float LEAST=.75f,MOST=1.2f;

    /** What the net needs to know about a mesh: its length, its half width at every row, and a point of the cloth over each point of the first row. */
    static final class Cut {
        static final Cut NONE=new Cut();
        float step;final float[] half=new float[ROWS];final int[] seam=new int[COLS];
        static Cut of(FinestFashion.Mesh m){
            Cut c=m.train;if(c!=null)return c;
            float[] v=m.v;float far=0;for(int j=2;j<v.length;j+=8)far=max(far,v[j]*16);
            if(far<=LONG)return m.train=NONE;
            c=new Cut();c.step=(far-FROM)/(ROWS-1);
            for(int j=0;j<v.length;j+=8){int r=round((v[j+2]*16-FROM)/c.step);if(r>=0&&r<ROWS)c.half[r]=max(c.half[r],abs(v[j]*16));}
            for(int r=1;r<ROWS;r++)c.half[r]=max(c.half[r],c.half[r-1]*.8f);
            for(int k=0;k<COLS;k++){
                float x=c.half[0]*.92f*(k*2f/(COLS-1)-1),best=1e9f;
                for(int j=0;j<v.length;j+=8){float a=v[j]*16-x,b=v[j+2]*16-FROM,d=a*a+b*b+(v[j+6]>-.2f?9:0);if(d<best){best=d;c.seam[k]=j/8;}}
            }
            return m.train=c;
        }
    }

    /** The net as it is drawn, now and a tick ago. It follows from the ribbon below and has no motion of its own. */
    private final double[] now=new double[ROWS*COLS*3],last=new double[ROWS*COLS*3];
    /**
     * The ribbon: the middle of each row now and a tick ago, the direction across it, how far it is gathered, and the ground below. Only the middles
     * move. A net of free points was tried first and turned over on every staircase.
     */
    private final double[] mid=new double[ROWS*3],old=new double[ROWS*3],ax=new double[ROWS],az=new double[ROWS],wide=new double[ROWS],floor=new double[ROWS],lift=new double[ROWS];
    /** How far the pose of the gown has moved the points of the hem that hold the net, pixels. Written by a frame and read by the next tick. */
    private final float[] pin=new float[COLS*3];
    private Cut cut;private boolean known;private int still,clock,glide,hand=1;private double x,y,z,oldX,oldY,oldZ;private float yaw,oldYaw,size=1,length=1,seat,sweep,swing,air;
    /** Whether something solid stands behind her seat. */
    boolean walled;
    private final double[] to=new double[3];
    private static int at(int r,int c){return (r*COLS+c)*3;}
    void reset(){known=false;Arrays.fill(pin,0);}

    static Cut worn(Wardrobe w){
        if(w!=null)for(var p:w.parts)if(p.slot==8&&p.visible(w.flags)){Cut c=Cut.of(p.mesh);if(c!=Cut.NONE)return c;}
        return null;
    }
    /** A point in the frame of the ground below her, in pixels, as a place in the world. */
    private void world(float lx,float ly,float lz,double[] to,int o){
        double u=.9375/16,a=toRadians(yaw),c=cos(a),s=sin(a),k=u*size,p=GROUND-12.5*seat;
        to[o]=x+(lx*c+lz*s)*k;to[o+1]=y+(GROUND-p+(p-ly)*size)*u;to[o+2]=z+(lx*s-lz*c)*k;
    }
    /** Where the middle of a row lies when she is enthroned: from under her the train leaves to one side and runs out forwards in a long curve. */
    private void aside(int r){
        float all=130*FinestFashion.ease(swing),on=42*FinestFashion.ease(swing*2-1);
        float px=0,pz=FROM,step=cut.step*length/4;
        for(int i=0;i<r*4;i++){float s=(i+.5f)*step,turn=(float)toRadians(all*FinestFashion.ease(s/14)+on*FinestFashion.ease((s-34)/48));px-=(float)sin(turn)*step;pz+=(float)cos(turn)*step;}
        world(px*hand,GROUND,pz,to,0);
    }
    private void hem(){for(int k=0;k<COLS;k++)world(cut.half[0]*(k*2f/(COLS-1)-1)+pin[k*3],GROUND+pin[k*3+1],FROM+pin[k*3+2],now,at(0,k));}
    private void hold(){
        for(int e=0;e<3;e++){mid[e]=0;for(int k=0;k<COLS;k++)mid[e]+=now[k*3+e]/COLS;}
        int b=(COLS-1)*3;double dx=now[b]-now[0],dz=now[b+2]-now[2],l=max(1e-6,sqrt(dx*dx+dz*dz));ax[0]=dx/l;az[0]=dz/l;wide[0]=1;
    }
    /** Lays the train out afresh, as it was cut or before a throne. */
    private void lay(Level level){
        hem();hold();
        for(int r=1;r<ROWS;r++){if(sweep>0)aside(r);else world(0,GROUND,FROM+cut.step*r*length,to,0);System.arraycopy(to,0,mid,r*3,3);wide[r]=1;ax[r]=ax[0];az[r]=az[0];lift[r]=0;floor[r]=level==null?0:mid[r*3+1];}
        System.arraycopy(mid,0,old,0,mid.length);across(1);spread(level,true);System.arraycopy(now,0,last,0,now.length);
    }
    /** Whether a place lies inside something solid. */
    private static boolean solid(Level w,double x,double y,double z){
        int bx=(int)floor(x),by=(int)floor(y),bz=(int)floor(z);var pos=new BlockPos(bx,by,bz);var shape=w.m_8055_(pos).m_60812_(w,pos);if(shape.m_83281_())return false;
        for(var b:shape.m_83299_())if(x-bx>b.f_82288_&&x-bx<b.f_82291_&&y-by>b.f_82289_&&y-by<b.f_82292_&&z-bz>b.f_82290_&&z-bz<b.f_82293_)return true;
        return false;
    }
    /** Looks behind her seat, at the height of her back. */
    private void look(Level w){
        if(w==null)return;walled=false;if(seat<.5f)return;
        for(float far:new float[]{12,20,28})for(float side:new float[]{-6,6}){world(side,GROUND-14,far,to,0);walled|=solid(w,to[0],to[1],to[2]);}
        if(sweep==0){world(-34,GROUND-6,-6,to,0);boolean right=solid(w,to[0],to[1],to[2]);world(34,GROUND-6,-6,to,0);hand=right&&!solid(w,to[0],to[1],to[2])?-1:1;}
    }
    void tick(Avatar a){
        Actor who=a.actor;Cut c=Atelier.on?worn(a.outfit()):null;if(c==null){cut=null;known=false;return;}
        double dx=who.x-x,dy=who.y-y,dz=who.z-z;boolean fresh=!known||c!=cut||dx*dx+dz*dz>2.25||abs(dy)>2.6;Level level=who.player==null?null:who.player.m_9236_();
        oldX=x;oldY=y;oldZ=z;oldYaw=yaw;x=who.x;y=who.y;z=who.z;yaw=who.drawn();size=a.outfit().build.tall;float want=a.look==null?1:max(LEAST,min(MOST,a.look.train));length=fresh?want:length+(want-length)*.2f;cut=c;
        float was=seat;seat=min(1,a.gait.side+a.gait.ride+a.gait.chair);
        if(fresh){still=glide=0;Arrays.fill(pin,0);oldX=x;oldY=y;oldZ=z;oldYaw=yaw;sweep=0;look(level);if(walled&&seat>.5f)sweep=swing=1;lay(level);known=true;return;}
        still=dx*dx+dy*dy+dz*dz<1e-6&&abs(yaw-oldYaw)<.05f&&abs(seat-was)<.001f&&abs(want-length)<.002f?still+1:0;
        look(level);sweep=walled&&seat>.5f?min(1,sweep+.05f):0;glide=sweep>0?glide+1:0;swing=sweep>0?min(1,swing+.011f):0;if(sweep>0&&swing<1)still=0;
        System.arraycopy(now,0,last,0,now.length);
        // While she floats the cloth hardly weighs anything. It streams out behind her and moves in slow waves.
        float lively=Taste.motion;air=a.gait.floating();if(air>0){still=0;clock++;}
        // After a while everything has found its place.
        if(still>90){hem();return;}
        double unit=.9375/16*size,step=cut.step*length*unit,way=toRadians(yaw);
        hem();hold();double ox=mid[0],oy=mid[1],oz=mid[2];
        for(int r=1;r<ROWS;r++){
            int i=r*3;double vx=mid[i]-old[i],vy=mid[i+1]-old[i+1]-lift[r],vz=mid[i+2]-old[i+2];lift[r]=0;System.arraycopy(mid,i,old,i,3);
            // Heavy satin: on the ground it stops at once, in the air it swings on.
            boolean lies=mid[i+1]<=floor[r]+.03;double keep=lies?.16:mid[i+1]<floor[r]+1.2&&air==0?.35+.2*lively:.80+.12*lively-.30*air,most=.55,speed=sqrt(vx*vx+vy*vy+vz*vz);if(speed>most)keep*=most/speed;
            // The rise of a step carries cloth up with it, it does not throw it.
            if(air==0&&vy>0)vy*=.3;
            mid[i]+=vx*keep;mid[i+1]+=vy*(lies?0:keep)-.034*(1-.9*air);mid[i+2]+=vz*keep;
            if(air>0){
                // It is drawn to a long arc behind her that is steep at first and flat at its end. Forces alone needed ten seconds to unfold it.
                double down=toRadians(60-46*FinestFashion.ease(r/13f))+.16*lively*r/ROWS*sin(clock*.055-r*.42),side=way+.20*lively*r/ROWS*sin(clock*.037-r*.30);
                ox+=sin(side)*cos(down)*step;oy-=sin(down)*step;oz-=cos(side)*cos(down)*step;double gx=ox-mid[i],gy=oy-mid[i+1],gz=oz-mid[i+2],far=sqrt(gx*gx+gy*gy+gz*gz);
                if(far>1e-4){double go=min(.06*far,.16)/far*air;mid[i]+=gx*go;mid[i+1]+=gy*go;mid[i+2]+=gz*go;}
            }
            // Enthroned: the cloth glides to its place before her and then lies still.
            if(sweep>0){aside(r);double gx=to[0]-mid[i],gz=to[2]-mid[i+2],far=sqrt(gx*gx+gz*gz);if(far>.05){double go=min(.22*far,.45)/far*sweep;mid[i]+=gx*go;mid[i+2]+=gz*go;if(far>.4&&glide<160)still=0;}}
            floor[r]=level==null?0:ground(level,mid[i],mid[i+2],max(old[i+1],r>1?old[i-2]:old[i+1])+.35);
        }
        int times=Taste.quality==0?16:Taste.quality==1?11:7;
        for(int t=0;t<times;t++){
            for(int r=1;r<ROWS;r++){pull(r-1,r,step*.62,step,r==1?0:.10,.90);if(r>1)pull(r-2,r,step*1.25,step*2.05,0,.30);}
            for(int r=1;r<ROWS;r++)meet(r,unit);
        }
        // Walls stop it, along each of them it can still slide. What would be torn at a corner comes free, and what glides to its place before the throne is not held.
        if(level!=null&&sweep==0)for(int r=1;r<ROWS;r++){
            int i=r*3;double h=mid[i+1]+.06;if(!solid(level,mid[i],h,mid[i+2])||solid(level,old[i],h,old[i+2]))continue;
            // A step is no wall: the cloth is drawn over its edge.
            double top=ground(level,mid[i],mid[i+2],mid[i+1]+1.05);if(top>mid[i+1]&&!solid(level,mid[i],top+.1,mid[i+2])){lift[r]+=top+.004-mid[i+1];mid[i+1]=floor[r]=top+.004;continue;}
            double ex=mid[i]-mid[i-3],ey=mid[i+1]-mid[i-2],ez=mid[i+2]-mid[i-1];if(ex*ex+ey*ey+ez*ez>step*step*1.7)continue;
            if(!solid(level,old[i],h,mid[i+2]))mid[i]=old[i];else if(!solid(level,mid[i],h,old[i+2]))mid[i+2]=old[i+2];else{mid[i]=old[i];mid[i+2]=old[i+2];}
        }
        // Cloth that lies on the ground and is hardly pulled stays where it is, and once she has stood for a while a heap no longer slides. Not where it is stretched.
        float slides=max(0,min(1,(90-still)/60f));
        for(int r=1;r<ROWS;r++){int i=r*3;double e=mid[i]-old[i],b=mid[i+1]-old[i+1],d=mid[i+2]-old[i+2];if(mid[i+1]>floor[r]+.03)continue;double ex=mid[i]-mid[i-3],ey=mid[i+1]-mid[i-2],ez=mid[i+2]-mid[i-1];if(ex*ex+ey*ey+ez*ez>step*step*1.18)continue;double go=e*e+b*b+d*d<.006*.006?0:slides;mid[i]=old[i]+e*go;mid[i+1]=old[i+1]+b*go;mid[i+2]=old[i+2]+d*go;}
        across(.30*slides);spread(level,false);
    }
    /** How far one row may turn from the next. More would pull its outer edge apart and turn the inner one over. */
    private static final double BEND=.10;
    /** Every row slowly turns until it lies square to the way the train runs there. */
    private void across(double rate){
        for(int r=1;r<ROWS;r++){
            int a=(r-1)*3,b=min(ROWS-1,r+1)*3;double tx=mid[b]-mid[a],tz=mid[b+2]-mid[a+2],l=sqrt(tx*tx+tz*tz);double from=atan2(az[r],ax[r]),before=atan2(az[r-1],ax[r-1]);
            if(l>.02)from+=wrap(atan2(tx,-tz)-from)*rate;
            double most=sweep>0&&r<6?.55:BEND*min(1,length);from=before+max(-most,min(most,wrap(from-before)));ax[r]=cos(from);az[r]=sin(from);
        }
    }
    private static double wrap(double a){a%=2*PI;return a>PI?a-2*PI:a<-PI?a+2*PI:a;}
    /** Makes the net out of the ribbon: each row as wide as there is room, on whatever lies below each of its points. */
    private void spread(Level w,boolean fresh){
        double unit=.9375/16*size;
        for(int r=1;r<ROWS;r++){
            int m=r*3;double full=cut.half[r]*unit,room=1;
            // In a narrow door the cloth is drawn together.
            if(w!=null)for(int side=-1;side<2;side+=2)for(double f=1;f>.2;f-=.2){double px=mid[m]+ax[r]*full*f*side,pz=mid[m+2]+az[r]*full*f*side;if(solid(w,px,mid[m+1]+1.1,pz)&&!solid(w,mid[m],mid[m+1]+1.1,mid[m+2]))room=min(room,f-.15);}
            wide[r]=fresh?room:wide[r]+max(-.12,min(.05,room-wide[r]));
            for(int side=0;side<COLS;side++){
                int c=side==0?COLS/2:side<=COLS/2?COLS/2-side:side,i=at(r,c);double g=(c*2d/(COLS-1)-1)*full*wide[r],high=mid[m+1];now[i]=mid[m]+ax[r]*g;now[i+2]=mid[m+2]+az[r]*g;
                // The first rows still follow the pose of the hem.
                if(r<6){double part=1-r/6d,h=(c*2d/(COLS-1)-1)*cut.half[0]*unit;now[i]+=(now[c*3]-mid[0]-ax[0]*h)*part;now[i+2]+=(now[c*3+2]-mid[2]-az[0]*h)*part;high+=(now[c*3+1]-mid[1])*part;}
                if(w==null||c==COLS/2)high=max(high,floor[r]+.004);
                if(w!=null&&c!=COLS/2){
                    // Beside an edge it hangs down, no steeper than the cloth is long.
                    int in=c<COLS/2?i+3:i-3;double under=ground(w,now[i],now[i+2],high+1.05),gap=full*wide[r]*2/(COLS-1);if(solid(w,now[i],under+.1,now[i+2]))under=high;
                    high=mid[m+1]>floor[r]+.05?max(high,under+.004):max(under+.004,now[in+1]-gap*.9);if(!fresh)high=max(high,last[i+1]-.12);
                }
                now[i+1]=high;
            }
        }
        // Between two rows the cloth is straight, so it is drawn over the edge of a step. The ribbon itself knows nothing of this: a lift would pull the next
        // row along, and the train would creep up behind her.
        if(w!=null)for(int r=2;r<ROWS;r++)for(int c=0;c<COLS;c++){
            int i=at(r,c),b=i-COLS*3;for(int n=1;n<4;n++){double f=n/4d,up=over(w,now,b,i,f);if(up<=0)continue;
            // Neither end goes higher than the edge, together they always clear it.
            double edge=now[b+1]+(now[i+1]-now[b+1])*f+up;int first=n>1?i:b,then=n>1?b:i;double part=n>1?f:1-f;
            double go=max(0,min(up/part,edge-now[first+1]));now[first+1]+=go;up-=go*part;if(up>1e-4)now[then+1]=max(now[then+1],min(edge,now[then+1]+up/(1-part)));}
        }
        // A corner of a block can stand up in the middle of a cell, between all the points.
        if(w!=null)for(int r=2;r<ROWS;r++)for(int c=0;c+1<COLS;c++){
            int b=at(r-1,c),i=at(r,c);double top=max(max(now[b+1],now[b+4]),max(now[i+1],now[i+4])),low=min(min(now[b+1],now[b+4]),min(now[i+1],now[i+4]));if(top-low<.05)continue;
            for(int k=0;k<9;k++){
                double g=.25+k%3*.25,f=.25+k/3*.25,p=(1-f)*(1-g),q=(1-f)*g,s=f*(1-g),t=f*g,px=now[b]*p+now[b+3]*q+now[i]*s+now[i+3]*t,py=now[b+1]*p+now[b+4]*q+now[i+1]*s+now[i+4]*t,pz=now[b+2]*p+now[b+5]*q+now[i+2]*s+now[i+5]*t;
                double edge=ground(w,px,pz,py+1.05)+.012;if(edge<=py+.004||solid(w,px,edge+.1,pz))continue;
                for(int n=0;n<4&&edge>py+.002;n++){double up=(edge-py)/(p*p+q*q+s*s+t*t);now[b+1]=max(now[b+1],min(edge,now[b+1]+up*p));now[b+4]=max(now[b+4],min(edge,now[b+4]+up*q));now[i+1]=max(now[i+1],min(edge,now[i+1]+up*s));now[i+4]=max(now[i+4],min(edge,now[i+4]+up*t));py=now[b+1]*p+now[b+4]*q+now[i+1]*s+now[i+4]*t;}
            }
        }
        // Where the ground falls away deeply the cloth spans the gap, it is not torn down into it.
        double most=cut.step*length*unit*1.45;for(int c=0;c<COLS;c++){for(int r=2;r<ROWS;r++)span(at(r-1,c),at(r,c),most);for(int r=ROWS-2;r>0;r--)span(at(r+1,c),at(r,c),most);}
    }
    private void span(int from,int i,double most){
        double dx=now[i]-now[from],dz=now[i+2]-now[from+2],deep=sqrt(max(.04*most*most,most*most-dx*dx-dz*dz));if(now[i+1]<now[from+1]-deep)now[i+1]=now[from+1]-deep;
    }
    /** How far the straight cloth between two points lies below the edge of a step that stands in its way. */
    private static double over(Level w,double[] q,int b,int i,double f){
        double px=q[b]+(q[i]-q[b])*f,py=q[b+1]+(q[i+1]-q[b+1])*f,pz=q[b+2]+(q[i+2]-q[b+2])*f,top=ground(w,px,pz,py+1.05);
        return top<=py+.004||solid(w,px,top+.1,pz)?0:top+.01-py;
    }
    /** Keeps two rows between two distances. first and second: how much of the way each of them goes. */
    private void pull(int r,int s,double least,double most,double first,double second){
        int a=r*3,b=s*3;double dx=mid[b]-mid[a],dy=mid[b+1]-mid[a+1],dz=mid[b+2]-mid[a+2],l=sqrt(dx*dx+dy*dy+dz*dz);if(l<1e-6)return;
        if(r>0&&mid[a+1]<=floor[r]+.03&&mid[b+1]<=floor[s]+.03){
            // On the ground each row only follows the one before it, and height comes from the ground alone. If a row that climbs a step pulled at the
            // next one, every step would haul the whole train up behind her. Where the ground rises the same cloth covers less of the way.
            int u=max(0,r-2),v=min(ROWS-1,s+2);double rise=min(.8,abs(mid[v*3+1]-mid[u*3+1])/((v-u)*cut.step*length*.9375/16*size)),less=sqrt(1-rise*rise);
            l=sqrt(dx*dx+dz*dz);if(l<1e-6)return;double e=l>most*less?l-most*less:l<least*less?l-least*less:0;if(e==0)return;e/=l;mid[b]-=dx*e*(first+second);mid[b+2]-=dz*e*(first+second);return;
        }
        double e=l>most?l-most:l<least?l-least:0;if(e==0)return;e/=l;
        mid[a]+=dx*e*first;mid[a+1]+=dy*e*first;mid[a+2]+=dz*e*first;mid[b]-=dx*e*second;mid[b+1]-=dy*e*second;mid[b+2]-=dz*e*second;
    }
    /** Neither the ground nor her skirt lets the cloth through. A row that lies under her goes aside as one piece. */
    private void meet(int r,double unit){
        int i=r*3;if(mid[i+1]<floor[r]+.004)mid[i+1]=floor[r]+.004;
        double high=(mid[i+1]-y)/unit,w=high<-.5||high>14?0:(FROM-2-max(0,high)*.35)*unit*(1-seat)*(1-air),mx=mid[i]-x,mz=mid[i+2]-z,half=cut.half[r]*unit*wide[r];if(w<=0||mx*mx+mz*mz>(w+half)*(w+half))return;
        // Right below her there is no way out but the one behind her.
        double a=toRadians(yaw),near=FROM*unit,l=sqrt(mx*mx+mz*mz),back=max(0,1-l/near);double ox=mx+sin(a)*near*back,oz=mz-cos(a)*near*back;l=max(1e-6,sqrt(ox*ox+oz*oz));ox/=l;oz/=l;
        double most=0;for(int c=0;c<COLS;c++){double g=(c*2d/(COLS-1)-1)*half,dx=mx+ax[r]*g,dz=mz+az[r]*g,in=w*w-dx*dx-dz*dz;if(in<=0)continue;double b=dx*ox+dz*oz;most=max(most,-b+sqrt(b*b+in));}
        mid[i]+=ox*most;mid[i+2]+=oz*most;
    }
    /** The highest ground below a height, at most four blocks down. */
    private static double ground(Level w,double x,double z,double from){
        int bx=(int)floor(x),bz=(int)floor(z),top=(int)floor(from);
        for(int by=top;by>top-5;by--){
            var pos=new BlockPos(bx,by,bz);var shape=w.m_8055_(pos).m_60812_(w,pos);if(shape.m_83281_())continue;
            double best=-1e9;for(var b:shape.m_83299_())if(x-bx>=b.f_82288_-1e-6&&x-bx<=b.f_82291_+1e-6&&z-bz>=b.f_82290_-1e-6&&z-bz<=b.f_82293_+1e-6&&by+b.f_82292_<=from+1e-6)best=max(best,by+b.f_82292_);
            if(best>-1e8)return best;
        }
        return -1e9;
    }

    /** The net between two ticks, seen from her, in the pixels of the model. One frame is shared by everyone who works on the panel. */
    static final class Frame {
        final Cut cut;final float[] net=new float[ROWS*COLS*3];private final float[] pin;
        Frame(Cut c,float[] pin){cut=c;this.pin=pin;}
        /** Lays the points from..to of the panel on the net. temp holds the pose of the gown, which the first rows still follow. seam: that of the points at the hem. */
        void lay(float[] v,int from,int to,float[] temp,float[] seam,Matrix4f base,Matrix3f normal){
            var in=base.invert(new Matrix4f());var q=new Vector3f();float[] net=this.net.clone();
            for(int k=0;k<COLS;k++){
                in.transformPosition(seam[k*3],seam[k*3+1],seam[k*3+2],q).mul(16);int j=cut.seam[k]*8;
                float px=q.x-v[j]*16,py=q.y-v[j+1]*16,pz=q.z-v[j+2]*16;pin[k*3]=px;pin[k*3+1]=py;pin[k*3+2]=pz;
                net[k*3]=cut.half[0]*(k*2f/(COLS-1)-1)+px;net[k*3+1]=GROUND+py;net[k*3+2]=FROM+pz;
            }
            float[] a=new float[4],da=new float[4],b=new float[4],db=new float[4];
            for(int i=from,j=from*8,o=from*6;i<to;i++,j+=8,o+=6){
                float z=v[j+2]*16,t=(z-FROM)/cut.step;if(t<=0)continue;float x=v[j]*16;int r=min(ROWS-2,(int)t);float f=min(1.3f,t-r),half=cut.half[r]+(cut.half[r+1]-cut.half[r])*min(1,f);
                float c=(x/max(half,1)+1)*(COLS-1)/2;int k=max(0,min(COLS-2,(int)c));float g=max(-.3f,min(1.3f,c-k));curve(f,a,da);curve(g,b,db);
                float sx=0,sy=0,sz=0,tx=0,ty=0,tz=0,wx=0,wy=0,wz=0;
                for(int m=0;m<4;m++)for(int n=0;n<4;n++){
                    int row=r+m-1,col=k+n-1;float w=a[m]*b[n],wt=da[m]*b[n],wb=a[m]*db[n];
                    // Beyond the edge the net goes on as it ended.
                    for(int e=0;e<3;e++){
                        float p=node(net,row,col,e);if(e==0){sx+=w*p;tx+=wt*p;wx+=wb*p;}else if(e==1){sy+=w*p;ty+=wt*p;wy+=wb*p;}else{sz+=w*p;tz+=wt*p;wz+=wb*p;}
                    }
                }
                float l=1/(float)sqrt(tx*tx+ty*ty+tz*tz+1e-9f);tx*=l;ty*=l;tz*=l;l=1/(float)sqrt(wx*wx+wy*wy+wz*wz+1e-9f);wx*=l;wy*=l;wz*=l;
                float nx=wy*tz-wz*ty,ny=wz*tx-wx*tz,nz=wx*ty-wy*tx;l=1/(float)sqrt(nx*nx+ny*ny+nz*nz+1e-9f);nx*=l;ny*=l;nz*=l;
                float off=GROUND-v[j+1]*16,on=FinestFashion.ease(t/1.5f);
                base.transformPosition((sx+nx*off)/16,(sy+ny*off)/16,(sz+nz*off)/16,q);temp[o]+=(q.x-temp[o])*on;temp[o+1]+=(q.y-temp[o+1])*on;temp[o+2]+=(q.z-temp[o+2])*on;
                float ux=v[j+5],uy=v[j+6],uz=v[j+7];normal.transform(wx*ux-nx*uy+tx*uz,wy*ux-ny*uy+ty*uz,wz*ux-nz*uy+tz*uz,q);
                q.x=temp[o+3]+(q.x-temp[o+3])*on;q.y=temp[o+4]+(q.y-temp[o+4])*on;q.z=temp[o+5]+(q.z-temp[o+5])*on;q.normalize();temp[o+3]=q.x;temp[o+4]=q.y;temp[o+5]=q.z;
            }
        }
        private static float node(float[] net,int r,int c,int e){
            if(c<0)return 2*node(net,r,0,e)-node(net,r,1,e);if(c>=COLS)return 2*node(net,r,COLS-1,e)-node(net,r,COLS-2,e);
            if(r<0)return 2*net[at(0,c)+e]-net[at(1,c)+e];if(r>=ROWS)return 2*net[at(ROWS-1,c)+e]-net[at(ROWS-2,c)+e];return net[at(r,c)+e];
        }
        /** Shares of four neighbours on a smooth curve through the middle two, and how fast they change. */
        private static void curve(float f,float[] w,float[] d){
            float f2=f*f,f3=f2*f;w[0]=.5f*(-f3+2*f2-f);w[1]=.5f*(3*f3-5*f2+2);w[2]=.5f*(-3*f3+4*f2+f);w[3]=.5f*(f3-f2);
            d[0]=.5f*(-3*f2+4*f-1);d[1]=.5f*(9*f2-10*f);d[2]=.5f*(-9*f2+8*f+1);d[3]=.5f*(3*f2-2*f);
        }
    }
    /** null while she wears no train, or nothing has moved it yet. */
    Frame frame(float f,boolean low){
        if(cut==null||!known)return null;f=max(0,min(1,f));Frame out=new Frame(cut,pin);
        float turn=(yaw-oldYaw)%360;if(turn>180)turn-=360;if(turn<-180)turn+=360;
        double u=.9375/16,a=toRadians(oldYaw+turn*f),c=cos(a),s=sin(a),k=u*size,p=GROUND-12.5*seat,hx=oldX+(x-oldX)*f,hy=oldY+(y-oldY)*f-(low?.125:0),hz=oldZ+(z-oldZ)*f;
        for(int i=0;i<now.length;i+=3){
            double dx=last[i]+(now[i]-last[i])*f-hx,dy=last[i+1]+(now[i+1]-last[i+1])*f-hy,dz=last[i+2]+(now[i+2]-last[i+2])*f-hz;
            out.net[i]=(float)((dx*c+dz*s)/k);out.net[i+1]=(float)(p-(dy/u-(GROUND-p))/size);out.net[i+2]=(float)((dx*s-dz*c)/k);
        }
        return out;
    }
}
