package dev.finestfashion;

/** Eyes, lips, complexion and expression of a painted portrait. Every portrait has its features in the same places. */
final class Face {
    private Face(){}
    /** Middle of an eye and of the mouth, in pixels of a face that is eight wide. */
    static final float EYE_X=1.96f,EYE_Y=4.87f,EYE=.60f,MOUTH_Y=6.52f;
    private static float bell(float v){return (float)Math.exp(-v*v);}
    /**
     * An expression moves small parts of the painting: the mouth as a whole curve, inner and outer brows, and the upper lids by a hair.
     * The movements are small and belong together. Eyes keep their shape. All of them are zero for the portrait as it was painted.
     */
    private static float lift(int mood,float a,float y){
        float mouth=bell((y-MOUTH_Y)/.46f),curve=a<.56f?a*a/.3136f:bell((a-.56f)/.50f),middle=bell(a/.34f),brow=bell((y-3.66f)/.50f),in=bell((a-1.05f)/.80f),out=bell((a-2.75f)/.95f),lid=bell((y-4.42f)/.24f)*bell((a-2.1f)/1.2f);
        return switch(mood){
            case 1->.066f*mouth*curve-.012f*mouth*middle+.030f*brow*(in+out);
            case 2->-.024f*mouth*curve+.008f*mouth*middle-.052f*brow*in+.018f*brow*out-.014f*lid;
            case 3->-.030f*mouth*curve+.060f*brow*in-.022f*brow*out-.020f*lid;
            default->0;
        };
    }
    /** How much broader the mouth is painted. A smile spreads it, a stern mouth is a little closer. */
    private static float broad(int mood,float a,float y){return (mood==1?.115f:mood==2?-.045f:mood==3?-.030f:0)*bell((y-MOUTH_Y)/.42f)*(1-Dye.smooth(.55f,1.25f,a));}
    static int[] paint(int[] p,Dye.Key k,Catalog.Cloth cloth){
        int n=(int)Math.sqrt(p.length);int[] a=p;
        if(k.mood()>0){
            a=new int[p.length];
            for(int j=0;j<n;j++)for(int i=0;i<n;i++){
                float side=((i+.5f)/n-.5f)*8,x=Math.abs(side),y=(j+.5f)/n*8,v=j+lift(k.mood(),x,y)*n/8,u=i-side*broad(k.mood(),x,y)/(1+Math.abs(broad(k.mood(),x,y)))*n/8;
                v=Math.max(0,Math.min(n-1.001f,v));u=Math.max(0,Math.min(n-1.001f,u));int q=(int)v,h=(int)u,c=0;float t=v-q,g=u-h;
                int c0=p[q*n+h],c1=p[(q+1)*n+h],d0=p[q*n+h+1],d1=p[(q+1)*n+h+1];
                for(int b=0;b<32;b+=8)c|=(int)(((c0>>>b&255)*(1-g)+(d0>>>b&255)*g)*(1-t)+((c1>>>b&255)*(1-g)+(d1>>>b&255)*g)*t+.5f)<<b;
                a[j*n+i]=c;
            }
        }
        float[] c=new float[3],skin=new float[3],to=new float[3],eye=new float[3],lip=new float[3];
        // The complexion as painted: the bridge of the nose, where no portrait has blush.
        int s0=a[(int)(.47f*n)*n+n/2];Dye.lab(Dye.swap(s0)&0xffffff,skin);
        // On a deep complexion the same shadows lie lower. 1 for every light portrait.
        float deep=Math.min(1,skin[0]/.78f);
        if(k.skin()>=0)Dye.lab(k.skin(),to);if(k.eyes()>=0)Dye.lab(k.eyes(),eye);if(k.lips()>=0)Dye.lab(k.lips(),lip);
        for(int j=0;j<n;j++)for(int i=0;i<n;i++){
            float x=Math.abs((i+.5f)/n-.5f)*8,y=(j+.5f)/n*8;int o=j*n+i;
            Dye.lab(Dye.swap(a[o])&0xffffff,c);float L=c[0],A=c[1],B=c[2],C=(float)Math.hypot(A,B);
            float inEye=1-Dye.smooth(.82f,1.02f,(float)Math.hypot((x-EYE_X)/EYE,(y-EYE_Y)/(y>EYE_Y?EYE*.80f:EYE*.98f)));
            // How much a color looks like this skin: along its hue, neither gray like the white of an eye nor as strong as an iris.
            float ss=skin[1]*skin[1]+skin[2]*skin[2]+1e-6f,hue=(A*skin[1]+B*skin[2])/ss,off=Math.abs(A*skin[2]-B*skin[1])/(float)Math.sqrt(ss);
            float like=Dye.smooth(.30f,.62f,hue)*(1-Dye.smooth(2.0f,3.2f,hue))*(1-Dye.smooth(.018f,.040f,off));
            float white=Dye.smooth(.78f,.90f,L)*(1-like)*(1-Dye.smooth(.03f,.07f,C));
            if(k.eyes()>=0&&inEye>0){
                // Pupil, lashes and glints stay. Between them the light of the painted iris decides.
                float iris=inEye*(1-white)*Dye.smooth(.17f,.30f,L)*(1-Dye.smooth(.86f,.95f,L));
                float skinLike=(1-Dye.smooth(.02f,.05f,(float)Math.hypot(A-skin[1],B-skin[2])))*Dye.smooth(.70f*deep,.80f*deep,L);iris*=1-skinLike;
                float M=Math.max(.16f,Math.min(.96f,eye[0]+(L-.52f)*.85f)),q=.75f+.35f*Dye.smooth(.25f,.65f,L);
                L+=(M-L)*iris;A+=(eye[1]*q-A)*iris;B+=(eye[2]*q-B)*iris;
            }
            float inMouth=(1-Dye.smooth(.42f,.62f,x))*bell((y-MOUTH_Y)/.17f);
            float red=Dye.smooth(.012f,.045f,A-skin[1]);
            if(k.lips()>=0&&inMouth>.02f){
                float w=Math.min(1,inMouth*1.8f)*red,M=Math.max(.1f,Math.min(.97f,lip[0]+(L-.62f)*.8f));
                L+=(M-L)*w;A+=(lip[1]-A)*w;B+=(lip[2]-B)*w;
            }
            if(k.skin()>=0){
                // Whatever is close to the painted complexion follows, blush and shadows included. Eyes, brows and lips stay.
                float w=(1-inEye*(1-like)*Math.max(white,1-Dye.smooth(.70f*deep,.80f*deep,c[0])))*Dye.smooth(.42f*deep,.66f*deep,c[0])*(1-Math.min(1,inMouth*1.5f)*red*.6f);
                float M=c[0]/skin[0]*to[0];float da=A-skin[1],db=B-skin[2];
                L+=(M-L)*w;A+=(to[1]+da*.85f-A)*w;B+=(to[2]+db*.85f-B)*w;
            }
            a[o]=a[o]&0xff000000|Dye.swap(Dye.rgb(L,A,B))&0xffffff;
        }
        return a;
    }
}
