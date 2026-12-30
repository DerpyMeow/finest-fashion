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

    private final double[] now=new double[ROWS*COLS*3],last=new double[ROWS*COLS*3];private final double[] floor=new double[ROWS*COLS];
    /** How far the pose of the gown has moved the points of the hem that hold the net, pixels. Written by a frame and read by the next tick. */
    private final float[] pin=new float[COLS*3];
    private Cut cut;private boolean known;private int still;private double x,y,z,oldX,oldY,oldZ;private float yaw,oldYaw,size=1,length=1,seat;
    /** Whether something solid stands behind her seat, how far the train has been swept forwards for it, and to which side: 1 is her right. */
    boolean walled;private float sweep;private int hand=1;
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
    private void lay(){
        for(int r=0;r<ROWS;r++)for(int c=0;c<COLS;c++)world(cut.half[r]*(c*2f/(COLS-1)-1),GROUND,FROM+cut.step*r*length,now,at(r,c));
        if(sweep>0)for(int r=1;r<ROWS;r++)for(int c=0;c<COLS;c++){aside(r,c,to);int i=at(r,c);now[i]=to[0];now[i+2]=to[2];}
        System.arraycopy(now,0,last,0,now.length);
    }
    private final double[] to=new double[3];
    /** Where a point of the net lies when she is enthroned: from under her it leaves to one side and runs out forwards in a long curve. */
    private void aside(int r,int c,double[] to){
        float px=0,pz=FROM,step=cut.step*length/4,turn=0;
        for(int i=0;i<r*4;i++){float s=(i+.5f)*step;turn=(float)toRadians(130*FinestFashion.ease(s/9)+42*FinestFashion.ease((s-34)/48));px-=(float)sin(turn)*step;pz+=(float)cos(turn)*step;}
        float x=cut.half[r]*(c*2f/(COLS-1)-1)*(.86f+.14f*FinestFashion.ease(r*cut.step/40));
        world(px*hand+x*(float)cos(turn),GROUND,pz+x*(float)sin(turn)*hand,to,0);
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
        double dx=who.x-x,dy=who.y-y,dz=who.z-z;boolean fresh=!known||c!=cut||dx*dx+dz*dz>2.25||abs(dy)>2.6;
        oldX=x;oldY=y;oldZ=z;oldYaw=yaw;x=who.x;y=who.y;z=who.z;yaw=who.yaw;size=a.outfit().build.tall;float want=a.look==null?1:max(LEAST,min(MOST,a.look.train));length=fresh?want:length+(want-length)*.2f;cut=c;
        if(fresh){still=0;seat=min(1,a.gait.side+a.gait.ride+a.gait.chair);Arrays.fill(pin,0);oldX=x;oldY=y;oldZ=z;oldYaw=yaw;sweep=0;look(who.player==null?null:who.player.m_9236_());if(walled&&seat>.5f)sweep=1;lay();known=true;return;}
        float was=seat;seat=min(1,a.gait.side+a.gait.ride+a.gait.chair);
        still=dx*dx+dy*dy+dz*dz<1e-6&&abs(yaw-oldYaw)<.05f&&abs(seat-was)<.001f&&abs(want-length)<.002f?still+1:0;
        double unit=.9375/16*size;Level level=who.player==null?null:who.player.m_9236_();look(level);
        sweep=walled&&seat>.5f?min(1,sweep+.05f):0;
        float lively=Taste.motion;
        for(int i=0,n=0;i<now.length;i+=3,n++){
            double vx=now[i]-last[i],vy=now[i+1]-last[i+1],vz=now[i+2]-last[i+2];System.arraycopy(now,i,last,i,3);if(n<COLS)continue;
            // Heavy satin: on the ground it stops at once, in the air it swings on.
            boolean lies=now[i+1]<=floor[n]+.03;double keep=lies?.16:.80+.12*lively,most=.55;double speed=sqrt(vx*vx+vy*vy+vz*vz);if(speed>most)keep*=most/speed;
            now[i]+=vx*keep;now[i+1]+=vy*(lies?0:keep)-.034;now[i+2]+=vz*keep;
            // Enthroned: the cloth glides to its place before her and then lies still.
            if(sweep>0){aside(n/COLS,n%COLS,to);double gx=to[0]-now[i],gz=to[2]-now[i+2],far=sqrt(gx*gx+gz*gz);if(far>.05){double go=min(.12*far,.30)/far*sweep;now[i]+=gx*go;now[i+2]+=gz*go;if(far>.4)still=0;}}
        }
        for(int k=0;k<COLS;k++)world(cut.half[0]*(k*2f/(COLS-1)-1)+pin[k*3],GROUND+pin[k*3+1],FROM+pin[k*3+2],now,at(0,k));
        for(int n=COLS;n<ROWS*COLS;n++){int i=n*3;floor[n]=level==null?0:ground(level,now[i],now[i+2],max(last[i+1],last[i-COLS*3+1])+.35);}
        double step=cut.step*length*unit;int times=Taste.quality==0?16:Taste.quality==1?11:7;
        for(int t=0;t<times;t++){
            for(int r=1;r<ROWS;r++){
                double wide=cut.half[r]*2/(COLS-1)*unit,cross=sqrt(step*step+wide*wide)*1.03;
                for(int k=0;k<COLS;k++){
                    int i=at(r,k);pull(at(r-1,k),i,step*.62,step,r==1?0:.10,.90);
                    if(k>0)pull(at(r-1,k-1),i,0,cross,0,.45);if(k<COLS-1)pull(at(r-1,k+1),i,0,cross,0,.45);
                    if(r>1)pull(at(r-2,k),i,step*1.05,step*2.05,0,.18);
                }
                for(int k=1;k<COLS;k++)pull(at(r,k-1),at(r,k),wide*.86,wide,.5,.5);
            }
            for(int r=1;r<ROWS;r++)meet(r,unit);
        }
        // Walls stop it, along each of them it can still slide. What would be torn at a corner comes free, and what glides to its place before the throne is not held.
        if(level!=null&&sweep==0)for(int i=COLS*3;i<now.length;i+=3){
            double h=now[i+1]+.06;if(!solid(level,now[i],h,now[i+2])||solid(level,last[i],h,last[i+2]))continue;
            // A step is no wall: the cloth is drawn over its edge.
            double top=ground(level,now[i],now[i+2],now[i+1]+1.05);if(top>now[i+1]&&!solid(level,now[i],top+.1,now[i+2])){now[i+1]=floor[i/3]=top+.004;continue;}
            double ex=now[i]-now[i-COLS*3],ey=now[i+1]-now[i-COLS*3+1],ez=now[i+2]-now[i-COLS*3+2];if(ex*ex+ey*ey+ez*ez>step*step*1.7)continue;
            if(!solid(level,last[i],h,now[i+2]))now[i]=last[i];else if(!solid(level,now[i],h,last[i+2]))now[i+2]=last[i+2];else{now[i]=last[i];now[i+2]=last[i+2];}
        }
        // Cloth that lies on the ground and is hardly pulled stays where it is, and once she has stood for a while a heap no longer slides. Not where it is stretched.
        float slides=max(0,min(1,(100-still)/60f));
        for(int i=COLS*3,n=COLS;n<ROWS*COLS;n++,i+=3){double e=now[i]-last[i],b=now[i+1]-last[i+1],d=now[i+2]-last[i+2];if(now[i+1]>floor[n]+.03)continue;double ex=now[i]-now[i-COLS*3],ey=now[i+1]-now[i-COLS*3+1],ez=now[i+2]-now[i-COLS*3+2];if(ex*ex+ey*ey+ez*ez>step*step*1.18)continue;double go=e*e+b*b+d*d<.006*.006?0:slides;now[i]=last[i]+e*go;now[i+1]=last[i+1]+b*go;now[i+2]=last[i+2]+d*go;}
    }
    /** Keeps two points between two distances. first and second: how much of the way each of them goes. */
    private void pull(int a,int b,double least,double most,double first,double second){
        double dx=now[b]-now[a],dy=now[b+1]-now[a+1],dz=now[b+2]-now[a+2],l=sqrt(dx*dx+dy*dy+dz*dz);if(l<1e-6)return;
        double e=l>most?l-most:l<least?l-least:0;if(e==0)return;e/=l;
        now[a]+=dx*e*first;now[a+1]+=dy*e*first;now[a+2]+=dz*e*first;now[b]-=dx*e*second;now[b+1]-=dy*e*second;now[b+2]-=dz*e*second;
    }
    /** Neither the ground nor her skirt lets the cloth through. A row that lies under her goes aside as one piece, so it is never torn round her. */
    private void meet(int r,double unit){
        double mx=0,mz=0;boolean under=false;
        for(int c=0;c<COLS;c++){
            int i=at(r,c);if(now[i+1]<floor[i/3]+.004)now[i+1]=floor[i/3]+.004;
            mx+=(now[i]-x)/COLS;mz+=(now[i+2]-z)/COLS;double w=skirt(i,unit),dx=now[i]-x,dz=now[i+2]-z;under|=dx*dx+dz*dz<w*w;
        }
        if(!under)return;
        // Right below her there is no way out but the one behind her.
        double a=toRadians(yaw),near=FROM*unit,l=sqrt(mx*mx+mz*mz),back=max(0,1-l/near);mx+=sin(a)*near*back;mz-=cos(a)*near*back;l=max(1e-6,sqrt(mx*mx+mz*mz));mx/=l;mz/=l;
        for(int c=0;c<COLS;c++){
            int i=at(r,c);double w=skirt(i,unit),dx=now[i]-x,dz=now[i+2]-z,in=w*w-dx*dx-dz*dz;if(in<=0)continue;
            double b=dx*mx+dz*mz,way=-b+sqrt(b*b+in);now[i]+=mx*way;now[i+2]+=mz*way;
        }
    }
    /** How far her skirt keeps a point of the net from her, blocks. */
    private double skirt(int i,double unit){double high=(now[i+1]-y)/unit;return high<-.5||high>14?0:(FROM-2-max(0,high)*.35)*unit*(1-seat);}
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
