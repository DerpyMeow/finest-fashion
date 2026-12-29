package dev.finestfashion;

import java.util.Arrays;
import static java.lang.Math.*;

/**
 * The cloth of a wide skirt as a small net round her: sixteen places round the hem at three heights, hung from the hips. Every place is a damped
 * spring that pulls at its neighbours and is pulled by the one above it, so a push at the hips runs down and round the skirt and dies away.
 * Every layer of the gown reads the same net, so none comes through another, and stones and lace go where their cloth goes.
 * The net only adds to the pose. It is empty while she stands still, and all of its numbers are bounded.
 */
final class Sway{
    static final int ROUND=16,ROWS=4,SIZE=ROUND*ROWS*2;
    /** How far the cloth may go: out, in, and along the hem, in pixels. */
    static final float OUT=3.2f,IN=.80f,ALONG=2.6f;
    private static final float[] SIN=new float[ROUND],COS=new float[ROUND];
    static{for(int i=0;i<ROUND;i++){SIN[i]=(float)sin(i*2*PI/ROUND);COS[i]=(float)cos(i*2*PI/ROUND);}}
    /** The last three ticks. Out of the skirt, then along the hem towards her left when seen from the front, for each row and place. */
    private float[] older=new float[SIZE],prev=new float[SIZE],now=new float[SIZE],next=new float[SIZE];
    private final float[] rate=new float[SIZE];
    private float ahead,across,spin,up;private boolean known,quiet=true;
    /** What a frame reads. Never written while it is read. */
    void reset(){for(float[] a:new float[][]{older,prev,now,rate})Arrays.fill(a,0);ahead=across=spin=up=0;known=false;quiet=true;}
    boolean quiet(){return quiet;}
    /**
     * One tick. Speeds in blocks a tick, turning in radians. weight: 0 tulle, 1 velvet with a train. phase, pace: where she is in her step and how
     * much of a step it is. free: 0 while the skirt lies on a seat, a horse or in water. on: how strongly the cloth may move.
     */
    void tick(float forward,float side,float turn,float dy,boolean landed,float weight,double phase,float pace,float free,float on){
        if(!known){ahead=forward;across=side;spin=turn;up=dy;known=true;}
        float push=clip(forward-ahead,.16f),lateral=clip(side-across,.16f),twist=clip(turn-spin,.35f),drop=clip(dy-up,.5f);
        ahead=forward;across=side;spin=turn;up=dy;
        boolean still=abs(push)+abs(lateral)+abs(twist)+abs(turn)<1e-4f&&abs(dy)<.004f&&pace<.01f;
        if(quiet&&still)return;
        float light=1-weight,k=.062f+.105f*light*light+.012f*light,drag=.815f-.070f*light,near=.070f+.060f*weight,mass=on*free*(.90f+.76f*light);
        // What pushes the hem: her start and stop, the air she walks through, the turn and the leg that steps forward.
        float left=(float)cos(phase*2*PI)*pace,air=.55f+.75f*light,px=-15f*lateral-1.5f*air*clip(side,.4f)+.42f*left,pz=15f*push+1.25f*air*clip(forward,.4f),spun=min(.40f,abs(turn)),flare=7.5f*spun*spun+.55f*spun,round=5.2f*twist+1.5f*clip(turn,.42f);
        flare+=dy<-.09f?min(.80f,-dy*1.5f*air):dy>.09f?-min(.12f,dy*.28f):0;if(landed)flare+=min(1.1f,abs(drop)*2.4f);
        for(int row=1;row<ROWS;row++){
            float deep=row/(ROWS-1f),far=deep*deep*(.55f+.45f*deep);
            for(int i=0;i<ROUND;i++){
                int o=(row*ROUND+i)*2,l=(row*ROUND+(i+ROUND-1)%ROUND)*2,r=(row*ROUND+(i+1)%ROUND)*2;float s=SIN[i],c=COS[i];
                // 0 is in front of her, a quarter further her left side.
                float leg=c>.2f?(c-.2f)*max(0,s>0?left:s<0?-left:0)*1.6f:0,ripple=(float)sin(5*(i*2*PI/ROUND)+phase*2*PI)*(.5f*spun+.15f*pace)*air;
                float a=far*mass*(px*s-pz*c+flare+.50f*leg+ripple),b=far*mass*(px*c+pz*s+round);
                float ho=now[o-ROUND*2],hb=now[o-ROUND*2+1];
                rate[o]=drag*rate[o]+a*.30f-k*(now[o]-.55f*ho)+near*(now[l]+now[r]-2*now[o]);
                rate[o+1]=drag*rate[o+1]+b*.30f-k*(now[o+1]-.60f*hb)+near*(now[l+1]+now[r+1]-2*now[o+1]);
            }
        }
        float most=0;
        for(int o=0;o<ROUND*2;o++)next[o]=0;
        for(int o=ROUND*2;o<SIZE;o++){
            float d=(o/(ROUND*2))/(ROWS-1f),v=now[o]+rate[o],limit=((o&1)==1?ALONG:v>0?OUT:IN)*(.35f+.65f*d);
            // The nearer it comes to its limit the less it gives. It never jumps there and never passes it.
            if(abs(v)>limit*.6f){float q=(abs(v)-limit*.6f)/(limit*.4f);v=copySign(limit*(.6f+.4f*q/(1+q)),v);rate[o]*=.70f;}
            next[o]=v;most=max(most,abs(v)+abs(rate[o])*3);
        }
        float[] a=older;older=prev;prev=now;now=next;next=a;
        if(still&&most<.012f){for(float[] q:new float[][]{older,prev,now,rate})Arrays.fill(q,0);quiet=true;}else quiet=false;
    }
    private static float clip(float a,float b){return max(-b,min(b,a));}
    /** The net between two ticks. Its speed never jumps. One more place repeats the first, so a reader needs no wrap. null while nothing moves. */
    float[] sample(float f,float amount){
        if(quiet||amount<=.003f)return null;
        f=max(0,min(1,f));float b=1-f,x=.5f*b*b*amount,y=(.5f+f*b)*amount,z=.5f*f*f*amount;float[] s=new float[ROWS*(ROUND+1)*2];
        for(int row=1;row<ROWS;row++)for(int i=0;i<=ROUND;i++)for(int k=0;k<2;k++){int o=(row*ROUND+i%ROUND)*2+k;s[(row*(ROUND+1)+i)*2+k]=x*older[o]+y*prev[o]+z*now[o];}
        return s;
    }
    /** Where a point of the standing skirt hangs in the net: round her, down, and how far out it lies. */
    static float[] places(float[] v){
        int n=v.length/8;float[] p=new float[n*3];
        for(int i=0,j=0,t=0;i<n;i++,j+=8,t+=3){
            float x=v[j]*16,y=v[j+1]*16,z=v[j+2]*16;if(y<=11)continue;
            double a=atan2(x,-z)/(2*PI);if(a<0)a+=1;p[t]=(float)min(ROUND-1e-3,a*ROUND);p[t+1]=min(ROWS-1.001f,(y-11)/12.8f*(ROWS-1));p[t+2]=min(1.7f,max(.6f,(float)sqrt(x*x+z*z)/8));
        }
        return p;
    }
}
