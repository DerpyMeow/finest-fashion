package dev.finestfashion;

import java.nio.ShortBuffer;
import java.util.*;
import java.util.concurrent.*;
import net.minecraft.client.Minecraft;
import net.minecraft.sounds.SoundSource;
import org.lwjgl.openal.*;
import org.lwjgl.system.MemoryUtil;

/**
 * Plays lute, harp and recorder in the salon. The piece was written for this mod. It is stored as notes and the strings
 * are calculated when the salon is first opened, so no recording is needed.
 */
final class Minstrel {
    private Minstrel(){}
    static final int RATE=44100;
    private static Future<short[]> score;private static int buffer,source;private static float loud;private static long context;
    private static final Map<Integer,Integer> small=new HashMap<>();private static final int[] voices=new int[4];private static int voice;

    // ------------------------------------------------------------------ the piece
    /** Bars of three quarters at 84 a minute, in D dorian. Each note: height in half steps above D4, then length in eighths. */
    private static final String[] TUNE={
        "d 3,e 1,f 2|g 3,f 1,e 2|f 3,e 1,d 2|c 2,a1 4|a1 1,d 3,e 1,f 1|g 2,a 2,g 2|f 2,e 2,c 2|d 6|",
        "a 3,g 1,f 2|g 3,f 1,e 2|f 2,g 1,f 1,e 2|c 6|a 3,b 1,c2 2|b 2,a 2,g 2|a 2,g 1,f 1,e 2|d 6|",
        "f 2,a 2,c2 2|d2 3,c2 1,a 2|c2 2,a 1,g 1,f 2|g 6|f 2,g 2,a 2|c2 2,a 2,f 2|e 2,f 1,e 1,c 2|d 6|",
        "d2 3,c2 1,b 2|a 4,f 2|g 2,a 1,g 1,f 2|e 6|f 2,e 1,d 1,c 2|a1 2,c 2,e 2|f 1,e 1,d 1,c 1,e 2|d 6|"};
    private static final String[] CHORDS={"d d F C d C a d","d C d F F G d d","F d F C F F C d","G d C a F a C d"};
    private static int pitch(String n){int o=0;if(n.endsWith("2")){o=12;n=n.substring(0,1);}else if(n.endsWith("1")){o=-12;n=n.substring(0,1);}return switch(n){case "d"->0;case "e"->2;case "f"->3;case "g"->5;case "a"->7;case "b"->9;case "c"->-2;default->0;}+o;}
    private static int[] chord(String c){return switch(c){case "d"->new int[]{0,7,12,15};case "F"->new int[]{3,10,15,19};case "C"->new int[]{-2,5,10,14};case "a"->new int[]{-5,2,7,10};default->new int[]{5,12,17,21};};}
    private static double hertz(int half){return 293.665*Math.pow(2,half/12.);}
    /** A plucked string: a burst of noise that runs round a loop and loses its edge. */
    private static void pluck(float[] l,float[] r,double at,double hz,double seconds,double power,double soft,double pan,Random g){
        int start=(int)(at*RATE),n=(int)(seconds*RATE);double period=RATE/hz-.5;int size=(int)period;double part=period-size;double[] loop=new double[size+1];double low=0;
        for(int i=0;i<=size;i++){low+=(g.nextDouble()*2-1-low)*soft;loop[i]=low;}
        // The place where the finger strikes removes some overtones.
        double[] shaped=loop.clone();int touch=Math.max(1,size/6);for(int i=0;i<=size;i++)shaped[i]=loop[i]-loop[(i+touch)%(size+1)]*.7;
        double damp=Math.pow(.001,1/(hz*seconds*1.05));int k=0;double last=0,left=power*Math.cos(pan*Math.PI/2),right=power*Math.sin(pan*Math.PI/2);
        for(int i=0;i<n&&start+i<l.length;i++){int j=k+1>size?0:k+1;double v=shaped[k]*(1-part)+shaped[j]*part;double out=(v+last)*.5*damp;last=v;shaped[k]=out;double fade=i>n-2000?(n-i)/2000.:1;l[start+i]+=(float)(v*left*fade);r[start+i]+=(float)(v*right*fade);k=j;}
    }
    /** A wooden recorder with a little breath. */
    private static void blow(float[] l,float[] r,double at,double hz,double seconds,double power,Random g){
        int start=(int)(at*RATE),n=(int)((seconds+.12)*RATE);double phase=0,air=0;
        for(int i=0;i<n&&start+i<l.length;i++){
            double t=i/(double)RATE,e=Math.min(1,t/.07)*Math.min(1,Math.max(0,(seconds+.12-t)/.14)),vib=1+.0035*Math.min(1,t/.5)*Math.sin(2*Math.PI*5.1*t);phase+=2*Math.PI*hz*vib/RATE;air+=(g.nextDouble()*2-1-air)*.2;
            double v=(Math.sin(phase)+.20*Math.sin(2*phase)+.075*Math.sin(3*phase)+.025*Math.sin(4*phase)+air*.05)*e*power;l[start+i]+=(float)(v*.8);r[start+i]+=(float)(v*.62);
        }
    }
    static short[] compose(){
        double beat=60/84./2;String[] form={"0H","0L","1L","0F","2L","3F","2F","1F","0H"};int bars=form.length*8;double length=bars*6*beat+5;float[] l=new float[(int)(length*RATE)],r=new float[l.length];Random g=new Random(12);
        for(int s=0;s<form.length;s++){
            int part=form[s].charAt(0)-'0';char who=form[s].charAt(1);String[] tune=TUNE[part].split("\\|"),harmony=CHORDS[part].split(" ");
            for(int bar=0;bar<8;bar++){
                double t=(s*8+bar)*6*beat;int[] c=chord(harmony[bar]);
                // The lute walks through the chord, the harp answers an octave higher in the fuller verses.
                int[] walk={0,1,2,3,2,1};pluck(l,r,t+g.nextDouble()*.012,hertz(c[0]-12),2.8,.40,.30,.42,g);
                for(int i=0;i<6;i++)if(who!='H'||i%2==0)pluck(l,r,t+i*beat+g.nextDouble()*.014,hertz(c[walk[i]]),1.9,.19+(i==0?.05:0),.42,.36+.03*i,g);
                if(who=='F')for(int i=1;i<6;i+=2)pluck(l,r,t+i*beat+.03+g.nextDouble()*.02,hertz(c[(i+bar)%4]+12),2.4,.09,.7,.72,g);
                double at=t;for(String note:tune[bar].split(",")){String[] a=note.split(" ");int h=pitch(a[0]);double d=Integer.parseInt(a[1])*beat;
                    if(who=='F')blow(l,r,at+g.nextDouble()*.01,hertz(h+12),d*.94,.085,g);
                    pluck(l,r,at+g.nextDouble()*.01,hertz(h+(who=='H'?12:0)),2.6,who=='F'?.13:.30,.62,.58,g);
                    if(who!='F'&&d>beat*2.5)pluck(l,r,at+.045,hertz(h-(harmony[bar].equals("d")?5:4)+(who=='H'?12:0)),2.2,.09,.5,.55,g);at+=d;}
            }
        }
        room(l,r);float most=0;for(int i=0;i<l.length;i++)most=Math.max(most,Math.max(Math.abs(l[i]),Math.abs(r[i])));
        // The echo of the end runs into the beginning, so the circle has no seam.
        int loop=(int)(bars*6*beat*RATE);for(int i=loop;i<l.length;i++){l[i-loop]+=l[i];r[i-loop]+=r[i];}
        short[] out=new short[loop*2];for(int i=0;i<loop;i++){out[i*2]=(short)(Math.tanh(l[i]/most*1.1)*26000);out[i*2+1]=(short)(Math.tanh(r[i]/most*1.1)*26000);}return out;
    }
    /** The echo of a panelled chamber: four combs and two all-passes on each side. */
    private static void room(float[] l,float[] r){
        for(int side=0;side<2;side++){
            float[] x=side==0?l:r,sum=new float[x.length];int[] comb={1557,1617,1491,1422};int[] pass={225,556};
            for(int c:comb){c+=side*23;float[] b=new float[c];float low=0;int k=0;for(int i=0;i<x.length;i++){float v=b[k];low+=(v-low)*.62f;b[k]=x[i]+low*.80f;sum[i]+=v;if(++k==c)k=0;}}
            for(int p:pass){p+=side*23;float[] b=new float[p];int k=0;for(int i=0;i<x.length;i++){float v=b[k],in=sum[i];b[k]=in+v*.5f;sum[i]=v-in*.5f;if(++k==p)k=0;}}
            for(int i=0;i<x.length;i++)x[i]=x[i]*.82f+sum[i]*.085f;
        }
    }

    // ------------------------------------------------------------------ playing
    private static boolean alive(){
        long c=ALC10.alcGetCurrentContext();if(c==0)return false;
        // Another sound device was chosen. What belonged to the old one is gone.
        if(c!=context){context=c;buffer=source=0;small.clear();Arrays.fill(voices,0);}
        return true;
    }
    private static float master(){return Minecraft.m_91087_().f_91066_.m_92147_(SoundSource.MASTER);}
    /** Once a tick while the salon is open. */
    static void tick(boolean open){
        try{
            float goal=open?Taste.music*master():0;
            if(goal>0&&score==null&&buffer==0)score=ForkJoinPool.commonPool().submit(Minstrel::compose);
            if(!alive())return;
            if(goal>0)Minecraft.m_91087_().m_91397_().m_120186_();
            if(buffer==0&&goal>0&&score!=null&&score.isDone()){
                short[] s=score.get();ShortBuffer b=MemoryUtil.memAllocShort(s.length);b.put(s).flip();buffer=AL10.alGenBuffers();AL10.alBufferData(buffer,AL10.AL_FORMAT_STEREO16,b,RATE);MemoryUtil.memFree(b);
                source=AL10.alGenSources();AL10.alSourcei(source,AL10.AL_BUFFER,buffer);AL10.alSourcei(source,AL10.AL_LOOPING,AL10.AL_TRUE);AL10.alSourcei(source,AL10.AL_SOURCE_RELATIVE,AL10.AL_TRUE);loud=0;
            }
            if(source==0)return;
            loud+=Math.max(-.04f,Math.min(.02f,goal-loud));AL10.alSourcef(source,AL10.AL_GAIN,Math.max(0,loud)*.8f);
            int state=AL10.alGetSourcei(source,AL10.AL_SOURCE_STATE);
            if(loud>.001f&&state!=AL10.AL_PLAYING)AL10.alSourcePlay(source);else if(loud<=.001f&&goal==0&&state==AL10.AL_PLAYING)AL10.alSourcePause(source);
            AL10.alGetError();
        }catch(InterruptedException|ExecutionException|RuntimeException|LinkageError e){score=null;Taste.music=0;}
    }
    static boolean fading(){return source!=0&&loud>.001f;}
    static final int TAP=0,PAGE=1,SILK=2,CHIME=3;
    /** Small sounds of the salon: a wooden tap, paper, cloth, a string. */
    static void sound(int kind){
        float v=Taste.sounds*master();if(v<=0)return;
        try{
            if(!alive())return;
            int b=small.computeIfAbsent(kind,Minstrel::make);int i=voice=(voice+1)%voices.length;if(voices[i]==0){voices[i]=AL10.alGenSources();AL10.alSourcei(voices[i],AL10.AL_SOURCE_RELATIVE,AL10.AL_TRUE);}
            AL10.alSourceStop(voices[i]);AL10.alSourcei(voices[i],AL10.AL_BUFFER,b);AL10.alSourcef(voices[i],AL10.AL_GAIN,v*.5f);AL10.alSourcePlay(voices[i]);AL10.alGetError();
        }catch(RuntimeException|LinkageError e){/* Silence is no reason to stop. */}
    }
    private static int make(int kind){
        double seconds=kind==TAP?.09:kind==PAGE?.22:kind==SILK?.42:1.8;int n=(int)(seconds*RATE);float[] l=new float[n],r=new float[n];Random g=new Random(5+kind);
        if(kind==CHIME){pluck(l,r,0,587.3,1.7,.5,.8,.4,g);pluck(l,r,.09,880,1.6,.4,.8,.5,g);pluck(l,r,.18,1174.6,1.5,.35,.8,.6,g);}
        else{double low=0,slow=0;for(int i=0;i<n;i++){double t=i/(double)RATE,x=g.nextDouble()*2-1;low+=(x-low)*(kind==TAP?.10:kind==PAGE?.55:.22);slow+=(low-slow)*.04;
            double e=kind==TAP?Math.exp(-t*85):kind==PAGE?Math.sin(Math.PI*t/seconds)*(.5+.5*Math.sin(t*170)):Math.pow(Math.sin(Math.PI*t/seconds),1.5)*(.7+.3*Math.sin(t*47));l[i]=r[i]=(float)((low-slow)*e*(kind==TAP?1.6:kind==PAGE?.35:.5)+(kind==TAP?.5*Math.sin(2*Math.PI*310*t)*Math.exp(-t*70):0));}}
        ShortBuffer b=MemoryUtil.memAllocShort(n);for(int i=0;i<n;i++)b.put((short)(Math.tanh((l[i]+r[i])*.6)*24000));b.flip();int id=AL10.alGenBuffers();AL10.alBufferData(id,AL10.AL_FORMAT_MONO16,b,RATE);MemoryUtil.memFree(b);return id;
    }
}
