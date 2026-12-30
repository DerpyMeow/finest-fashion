import java.io.*;
import java.util.stream.IntStream;

/** The rasterizer behind sketch.py. Reads one scene from the standard input and writes the picture as rows of 8 bit colors. */
public class Sketch {
    static int W,H;static float[] v;static int[] t;static short[] mat;static int[][] tex;static int[] tw,th;static boolean[] hole;
    static float[] floats(DataInputStream in,int n)throws IOException{byte[] b=in.readNBytes(n*4);float[] f=new float[n];java.nio.ByteBuffer.wrap(b).asFloatBuffer().get(f);return f;}
    static int[] ints(DataInputStream in,int n)throws IOException{byte[] b=in.readNBytes(n*4);int[] f=new int[n];java.nio.ByteBuffer.wrap(b).asIntBuffer().get(f);return f;}
    static int texel(int k,float u,float w){return tex[k][Math.floorMod((int)Math.floor(w*th[k]),th[k])*tw[k]+Math.floorMod((int)Math.floor(u*tw[k]),tw[k])];}
    /** Smooth between four texels, as the game draws its cloth. */
    static void sample(int k,float u,float w,float[] o){
        float x=u*tw[k]-.5f,y=w*th[k]-.5f;int i=(int)Math.floor(x),j=(int)Math.floor(y);x-=i;y-=j;o[0]=o[1]=o[2]=0;
        for(int a=0;a<4;a++){int c=tex[k][Math.floorMod(j+(a>>1),th[k])*tw[k]+Math.floorMod(i+(a&1),tw[k])];float g=((a&1)==0?1-x:x)*((a>>1)==0?1-y:y)/255f;o[0]+=g*(c>>16&255);o[1]+=g*(c>>8&255);o[2]+=g*(c&255);}
    }
    static int[] kind;static float[] open;
    /** How open every point lies: rays through a coarse grid of the whole figure, as Shade.java does it in the game. */
    static float[] shaded(int nv){
        float[] lo={1e9f,1e9f,1e9f},hi={-1e9f,-1e9f,-1e9f};float C=.30f;for(int i=0;i<nv;i++)for(int q=0;q<3;q++){lo[q]=Math.min(lo[q],v[i*8+q]);hi[q]=Math.max(hi[q],v[i*8+q]);}
        int[] n=new int[3];for(int q=0;q<3;q++){lo[q]-=3*C;n[q]=(int)((hi[q]-lo[q])/C)+4;}float[] g=new float[n[0]*n[1]*n[2]];
        for(int i=0;i<t.length;i+=3){int a=t[i]*8,b=t[i+1]*8,c=t[i+2]*8;float l=0;for(int q=0;q<3;q++)l=Math.max(l,Math.max(Math.abs(v[a+q]-v[b+q]),Math.max(Math.abs(v[a+q]-v[c+q]),Math.abs(v[b+q]-v[c+q]))));int m=1+(int)(l/C*1.3f);
            for(int j=0;j<=m;j++)for(int k=0;k<=m-j;k++){float f=j/(float)m,e=k/(float)m,d=1-f-e;int x=(int)((v[a]*d+v[b]*f+v[c]*e-lo[0])/C),y=(int)((v[a+1]*d+v[b+1]*f+v[c+1]*e-lo[1])/C),z=(int)((v[a+2]*d+v[b+2]*f+v[c+2]*e-lo[2])/C);g[(z*n[1]+y)*n[0]+x]=1;}}
        float[] reach={.62f,1.05f,1.6f,2.3f,3.3f,4.7f,6.6f},wide={1f,.95f,.85f,.75f,.62f,.50f,.36f};int R=48;float[][] d=new float[R][];for(int i=0;i<R;i++){double y=1-(2*i+1.)/R,s=Math.sqrt(1-y*y),a=i*2.399963;d[i]=new float[]{(float)(s*Math.cos(a)),(float)y,(float)(s*Math.sin(a))};}
        float[] o=new float[nv];IntStream.range(0,nv).parallel().forEach(i->{int j=i*8;float nx=v[j+5],ny=v[j+6],nz=v[j+7],sum=0,all=0;
            for(float[] q:d){float w=q[0]*nx+q[1]*ny+q[2]*nz;if(w<.12f)continue;w*=1.15f-.35f*q[1];float free=1;for(int k=0;k<reach.length&&free>.02f;k++){int x=(int)((v[j]+nx*.42f+q[0]*reach[k]-lo[0])/C),y=(int)((v[j+1]+ny*.42f+q[1]*reach[k]-lo[1])/C),z=(int)((v[j+2]+nz*.42f+q[2]*reach[k]-lo[2])/C);if(x<0||y<0||z<0||x>=n[0]||y>=n[1]||z>=n[2])break;free*=1-g[(z*n[1]+y)*n[0]+x]*wide[k];}sum+=w*free;all+=w;}
            o[i]=all==0?1:Math.min(1,.42f+.70f*sum/all);});
        // Neighbours share their light, so no single point stands out.
        for(int turn=0;turn<2;turn++){float[] a=new float[nv];int[] c=new int[nv];for(int i=0;i<t.length;i+=3)for(int k=0;k<3;k++){int p=t[i+k],q=t[i+(k+1)%3];a[p]+=o[q];a[q]+=o[p];c[p]++;c[q]++;}for(int i=0;i<nv;i++)if(c[i]>0)o[i]=.5f*o[i]+.5f*a[i]/c[i];}
        return o;
    }
    static float shine(float[] n,float[] l,float[] w,float p){float x=l[0]+w[0],y=l[1]+w[1],z=l[2]+w[2],q=(float)Math.sqrt(x*x+y*y+z*z)+1e-6f;return (float)Math.pow(Math.max(0,(n[0]*x+n[1]*y+n[2]*z)/q),p);}
    static float mix(float a,float b,float f){return a+(b-a)*f;}
    static float step(float a,float b,float x){return ease((x-a)/(b-a));}
    /** The fabric shader of the mod, fabric.fsh, line by line. n: normal, w: to the eye, both in the space of the figure. */
    static void fabric(int cloth,float[] c,float[] n,float[] w,float open,float[] l0,float[] l1,float[] to){
        float nv=Math.min(1,Math.abs(n[0]*w[0]+n[1]*w[1]+n[2]*w[2])),edge=1-nv,a=dot(l0,n[0],n[1],n[2]),b=dot(l1,n[0],n[1],n[2]),plain=Math.min(1,(Math.max(a,0)+Math.max(b,0))*.6f+.4f),sky=.5f-.5f*n[1],grey=.299f*c[0]+.587f*c[1]+.114f*c[2],light=plain;float[] g=new float[3];
        if(cloth==8||cloth==9){float round=(Math.max(a+.3f,0)+Math.max(b+.3f,0))/1.3f;light=mix(plain,Math.min(1,round*.5f+.4f),.6f);}
        else if(cloth==1||cloth==3||cloth==13){float p=cloth==1?1:.55f,band=(shine(n,l0,w,9)+shine(n,l1,w,9))*.15f+(shine(n,l0,w,36)+shine(n,l1,w,36))*.09f,k=(band+.16f*(float)Math.pow(edge,2.5)*sky)*p;for(int q=0;q<3;q++)g[q]=mix(c[q],grey+.25f,.35f)*k;light=mix(plain,plain*plain,.12f*p);}
        else if(cloth==2){light=plain*mix(.8f,1,edge);for(int q=0;q<3;q++)g[q]=mix(c[q],grey,.15f)*(.75f*(float)Math.pow(edge,2.2)*(.35f+.65f*sky))+.05f*(float)Math.pow(edge,4)*sky;}
        else if(cloth==4){float d=-n[1];float[] s={-n[0]*d,-1-n[1]*d,-n[2]*d};float k=(grey-.5f)*.1f+1e-4f;for(int q=0;q<3;q++)s[q]+=n[q]*k;s=unit(s[0],s[1],s[2]);for(int q=0;q<3;q++)s[q]+=n[q]*.22f;s=unit(s[0],s[1],s[2]);float ring=0;for(float[] l:new float[][]{l0,l1}){float x=l[0]+w[0],y=l[1]+w[1],z=l[2]+w[2],q=(float)Math.sqrt(x*x+y*y+z*z)+1e-6f,h=(s[0]*x+s[1]*y+s[2]*z)/q;ring+=Math.pow(Math.sqrt(Math.max(0,1-h*h)),46)*step(-.1f,.5f,l==l0?a:b);}for(int q=0;q<3;q++)g[q]=mix(c[q],grey+.3f,.42f)*ring*.30f+c[q]*.16f*edge*edge*edge*sky;}
        else if(cloth==5||cloth==6||cloth==7||cloth==12){float d=2*(n[0]*w[0]+n[1]*w[1]+n[2]*w[2]),room=step(-.25f,.75f,-(d*n[1]-w[1])),spark=shine(n,l0,w,70)+shine(n,l1,w,70);
            if(cloth==5){light=mix(.55f,1.12f,room);for(int q=0;q<3;q++)g[q]=mix(c[q],1,.45f)*spark*.75f;}else if(cloth==6){light=mix(plain,1,.35f);for(int q=0;q<3;q++)g[q]=(q==0?1:q==1?.96f:.97f)*(spark*.45f+.1f*edge*edge);}
            else if(cloth==7){light=mix(.62f,1.15f,room*nv);for(int q=0;q<3;q++)g[q]=mix(c[q],1,.55f)*spark*.9f+c[q]*.35f*(float)Math.pow(nv,6);}else for(int q=0;q<3;q++)g[q]=.9f*(shine(n,l0,w,34)+shine(n,l1,w,34))*.3f+.1f*edge*edge*edge*sky;}
        float level=light*open,top=Math.max(.001f,Math.max(c[0],Math.max(c[1],c[2]))),k=cloth==8||cloth==9?.55f:.35f,f=step(.35f,.95f,level);
        for(int q=0;q<3;q++){float y=c[q],bounce=Math.max(open,((open*(2.0404f*y-.3324f)+(-4.7951f*y+.6417f))*open+(2.7552f*y+.6903f))*open),deep=y*mix(1,y/top,k);to[q]=mix(deep,y,f)*light*bounce+g[q]*open*open;}
    }
    static int threads;
    /** Nearest triangle of every pixel. X, Y on the picture, Z grows towards the eye. The picture is divided into bands, so no two threads write one row. */
    static void cover(float[] X,float[] Y,float[] Z,int w,int h,float[] best,int[] who,boolean persp){
        java.util.Arrays.fill(best,Float.NEGATIVE_INFINITY);java.util.Arrays.fill(who,-1);int bands=threads*4;
        IntStream.range(0,bands).parallel().forEach(q->{
            int top=(int)((long)h*q/bands),end=(int)((long)h*(q+1)/bands);
            for(int i=0;i<mat.length;i++){
                int a=t[i*3],b=t[i*3+1],c=t[i*3+2];float ay=Y[a],by=Y[b],cy=Y[c];float lo=Math.min(ay,Math.min(by,cy)),hi=Math.max(ay,Math.max(by,cy));if(!(hi>=top&&lo<end))continue;
                float ax=X[a],bx=X[b],cx=X[c],l=Math.min(ax,Math.min(bx,cx)),r=Math.max(ax,Math.max(bx,cx));if(!(r>=0&&l<w))continue;
                double A=(double)(bx-ax)*(cy-ay)-(double)(cx-ax)*(by-ay);if(Math.abs(A)<1e-9||A!=A)continue;int y0=Math.max(top,(int)Math.floor(lo-.5f)),y1=Math.min(end-1,(int)Math.ceil(hi)),x0=Math.max(0,(int)Math.floor(l-.5f)),x1=Math.min(w-1,(int)Math.ceil(r));
                boolean open=hole[mat[i]];
                for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
                    double px=x+.5,py=y+.5,f=((bx-px)*(cy-py)-(cx-px)*(by-py))/A;if(f<-1e-6)continue;double g=((cx-px)*(ay-py)-(ax-px)*(cy-py))/A;if(g<-1e-6)continue;double e=1-f-g;if(e<-1e-6)continue;
                    float z=(float)(f*Z[a]+g*Z[b]+e*Z[c]);int p=y*w+x;if(z<=best[p])continue;
                    if(open){double k0=persp?f*Z[a]:f,k1=persp?g*Z[b]:g,k2=persp?e*Z[c]:e,s=k0+k1+k2;if((texel(mat[i],(float)((k0*v[a*8+3]+k1*v[b*8+3]+k2*v[c*8+3])/s),(float)((k0*v[a*8+4]+k1*v[b*8+4]+k2*v[c*8+4])/s))>>>24)<128)continue;}
                    best[p]=z;who[p]=i;
                }
            }});
    }
    static float dot(float[] a,float x,float y,float z){return a[0]*x+a[1]*y+a[2]*z;}
    static float ease(float a){a=Math.max(0,Math.min(1,a));return a*a*(3-2*a);}
    static float[] unit(float x,float y,float z){float l=(float)Math.sqrt(x*x+y*y+z*z);return new float[]{x/l,y/l,z/l};}
    static float[] cross(float[] a,float[] b){return unit(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]);}
    public static void main(String[] args)throws Exception{
        threads=Integer.parseInt(args[0]);System.setProperty("java.util.concurrent.ForkJoinPool.common.parallelism",""+Math.max(1,threads-1));Thread.currentThread().setPriority(Thread.MIN_PRIORITY);
        var in=new DataInputStream(new BufferedInputStream(System.in,1<<20));int parts=in.readInt();tex=new int[parts][];tw=new int[parts];th=new int[parts];hole=new boolean[parts];int nv=in.readInt(),nt=in.readInt();
        kind=new int[parts];for(int i=0;i<parts;i++){kind[i]=in.readInt();th[i]=in.readInt();tw[i]=in.readInt();tex[i]=ints(in,tw[i]*th[i]);for(int c:tex[i])if((c>>>24)<128){hole[i]=true;break;}}
        v=floats(in,nv*8);t=ints(in,nt*3);mat=new short[nt];int[] m=ints(in,nt);for(int i=0;i<nt;i++)mat[i]=(short)m[i];
        int pictures=in.readInt();if(pictures<=0||args.length>1)open=shaded(nv);if(pictures==0){byte[] o=new byte[nv];for(int i=0;i<nv;i++)o[i]=(byte)Math.round(open[i]*255);System.out.write(o);System.out.flush();return;}var out=new BufferedOutputStream(System.out,1<<20);float[] best=null;int[] who=null;
        float[] sm=null;int n=2600;float[] L=null,lx=null,ly=null;float lo0=0,lo1=0,sk=0;
        for(int pic=0;pic<pictures;pic++){
            int w=in.readInt(),h=in.readInt(),over=in.readInt();float[] c=floats(in,24);boolean studio=c[0]>0,woven=c[23]>0;float[] e={c[1],c[2],c[3]},r={c[4],c[5],c[6]},d={c[7],c[8],c[9]},a={c[10],c[11],c[12]};float fov=c[13],floor=c[14],exposure=c[21];boolean ground=c[15]>0;
            W=w*over;H=h*over;float[] X=new float[nv],Y=new float[nv],Z=new float[nv];float f=(float)(H/2/Math.tan(Math.toRadians(fov)/2));
            for(int i=0;i<nv;i++){float x=v[i*8]-e[0],y=v[i*8+1]-e[1],z=v[i*8+2]-e[2],q=dot(a,x,y,z);if(q<.5f)q=Float.NaN;X[i]=dot(r,x,y,z)/q*f+W/2f;Y[i]=dot(d,x,y,z)/q*f+H/2f;Z[i]=1/q;}
            best=new float[W*H];who=new int[W*H];cover(X,Y,Z,W,H,best,who,true);
            if(studio&&sm==null){
                L=unit(c[16],c[17],c[18]);lx=cross(L,new float[]{0,1,0});ly=cross(L,lx);float[] U=new float[nv],Q=new float[nv],D=new float[nv];float h0=-1e9f,h1=-1e9f;lo0=lo1=1e9f;
                for(int i=0;i<nv;i++){U[i]=dot(lx,v[i*8],v[i*8+1],v[i*8+2]);Q[i]=dot(ly,v[i*8],v[i*8+1],v[i*8+2]);D[i]=dot(L,v[i*8],v[i*8+1],v[i*8+2]);lo0=Math.min(lo0,U[i]);lo1=Math.min(lo1,Q[i]);h0=Math.max(h0,U[i]);h1=Math.max(h1,Q[i]);}
                lo0-=.5f;lo1-=.5f;sk=n/(Math.max(h0-lo0,h1-lo1)+.5f);for(int i=0;i<nv;i++){U[i]=(U[i]-lo0)*sk;Q[i]=(Q[i]-lo1)*sk;}
                sm=new float[n*n];cover(U,Q,D,n,n,sm,new int[n*n],false);
            }
            final float[] B=best,S=sm,Lf=L,xf=lx,yf=ly;final int[] O=who;final float l0=lo0,l1=lo1,k=sk;float[] img=new float[W*H*3],dist=new float[W*H];float[] back={c[19],c[20],c[22]};
            float[] g0=unit(.2f,-1,-.7f),g1=unit(-.2f,-1,.7f),rimL=unit(.7f,-.3f,.8f),side=unit(.8f,-.1f,-.7f);
            IntStream.range(0,H).parallel().forEach(py->{for(int px=0;px<W;px++){
                int p=py*W+px,i=O[p];float gx=(px+.5f-W/2f)/f,gy=(py+.5f-H/2f)/f;float rx=a[0]+gx*r[0]+gy*d[0],ry=a[1]+gx*r[1]+gy*d[1],rz=a[2]+gx*r[2]+gy*d[2];boolean onGround=false;float far=i>=0?1/B[p]:1e9f;
                if(ground&&ry>1e-5f){float z=(floor-e[1])/ry;if(z<far&&z<400){onGround=true;far=z;}}
                dist[p]=far;if(i<0&&!onGround){float y=1.25f-.6f*py/H;for(int q=0;q<3;q++)img[p*3+q]=studio?(float)Math.pow(back[q]*y,2.2):back[q]*y;continue;}
                float lit=1;float[] cc=new float[3];int fab=0;float x=e[0]+rx*far,y=e[1]+ry*far,z=e[2]+rz*far,nx,ny,nz,cr,cg,cb;
                if(onGround){nx=0;ny=-1;nz=0;cr=.21f;cg=.195f;cb=.21f;}
                else{
                    int A=t[i*3],E=t[i*3+1],C=t[i*3+2];double ar=(double)(X[E]-X[A])*(Y[C]-Y[A])-(double)(X[C]-X[A])*(Y[E]-Y[A]),ux=px+.5,uy=py+.5,b0=((X[E]-ux)*(Y[C]-uy)-(X[C]-ux)*(Y[E]-uy))/ar*Z[A],b1=((X[C]-ux)*(Y[A]-uy)-(X[A]-ux)*(Y[C]-uy))/ar*Z[E],b2=0;{double f0=b0/Z[A],f1=b1/Z[E];b2=(1-f0-f1)*Z[C];}double s=b0+b1+b2;float w0=(float)(b0/s),w1=(float)(b1/s),w2=(float)(b2/s);A*=8;E*=8;C*=8;
                    float[] nn=unit(w0*v[A+5]+w1*v[E+5]+w2*v[C+5],w0*v[A+6]+w1*v[E+6]+w2*v[C+6],w0*v[A+7]+w1*v[E+7]+w2*v[C+7]);nx=nn[0];ny=nn[1];nz=nn[2];sample(mat[i],w0*v[A+3]+w1*v[E+3]+w2*v[C+3],w0*v[A+4]+w1*v[E+4]+w2*v[C+4],cc);cr=cc[0];cg=cc[1];cb=cc[2];fab=kind[mat[i]];if(open!=null)lit=w0*open[A/8]+w1*open[E/8]+w2*open[C/8];
                }
                if(woven&&!onGround){float[] nn={nx,ny,nz},to=new float[3],eye=unit(-rx,-ry,-rz);
                    // The front of a face is calmed, as Loom.Cut does.
                    if(fab==9){float q=Math.max(0,Math.min(1,(-nz-.05f)/.55f));q=q*q*(3-2*q)*.55f;nn=unit(nx*(1-q),ny*(1-q)-.35f*q,nz*(1-q)-.94f*q);}
                    fabric(fab,cc,nn,eye,lit,g0,g1,to);for(int q=0;q<3;q++)img[p*3+q]=to[q];continue;}
                if(!studio){float g=Math.min(1,.4f+.6f*(Math.max(0,dot(g0,nx,ny,nz))+Math.max(0,dot(g1,nx,ny,nz))));img[p*3]=cr*g;img[p*3+1]=cg*g;img[p*3+2]=cb*g;continue;}
                cr=(float)Math.pow(cr,2.2);cg=(float)Math.pow(cg,2.2);cb=(float)Math.pow(cb,2.2);float sx=x+nx*.10f,sy=y+ny*.10f,sz=z+nz*.10f,su=(dot(xf,sx,sy,sz)-l0)*k,sv=(dot(yf,sx,sy,sz)-l1)*k,dz=dot(Lf,sx,sy,sz)+.05f;int sh=0;
                for(int j=0;j<36;j++){int u=(int)(su+(j%6-2.5f)*1.3f),q=(int)(sv+(j/6-2.5f)*1.3f);if(u<1||q<1||u>=n-1||q>=n-1||S[q*n+u]<=dz)sh++;}
                float key=Math.max(0,(dot(Lf,nx,ny,nz)+.12f)/1.12f)*sh/36f,sky=.5f-.5f*ny,sd=Math.max(0,dot(side,nx,ny,nz)),rl=(float)Math.sqrt(rx*rx+ry*ry+rz*rz),fr=1-Math.min(1,Math.abs(nx*rx+ny*ry+nz*rz)/rl),rim=fr*fr*fr*Math.max(0,Math.min(1,.4f+dot(rimL,nx,ny,nz)));
                img[p*3]=cr*(1.18f*key+.20f*sky+.10f+.14f*sd+.26f*rim);img[p*3+1]=cg*(1.10f*key+.20f*sky+.096f+.14f*sd+.27f*rim);img[p*3+2]=cb*(1.02f*key+.26f*sky+.104f+.18f*sd+.36f*rim);
            }});
            if(studio){
                // Contact shade: how much of the neighbourhood lies a little nearer to the eye.
                float[] ao=new float[W*H];IntStream.range(0,H).parallel().forEach(py->{for(int px=0;px<W;px++){int p=py*W+px;float z=dist[p];if(z>1e8f){ao[p]=1;continue;}float sum=0;int cnt=0;double turn=((px*7+py*13)%16)*.3927;
                    for(int j=0;j<20;j++){double q=turn+j*2.39996,rad=(.15+2.2*(j+.5)/20)*f/z;int x=px+(int)(Math.cos(q)*rad),y=py+(int)(Math.sin(q)*rad);cnt++;if(x<0||y<0||x>=W||y>=H)continue;float o=dist[y*W+x],df=z-o,reach=(float)(.15+2.2*(j+.5)/20);if(df>.05f+reach*.25f)sum+=Math.max(0,1-df/(3f+reach));}
                    ao[p]=1-.85f*Math.max(0,sum/cnt-.06f);}});
                IntStream.range(0,H).parallel().forEach(py->{for(int px=0;px<W;px++){int p=py*W+px;if(dist[p]>1e8f)continue;float s=0,m0=0;for(int y=Math.max(0,py-2);y<=Math.min(H-1,py+2);y++)for(int x=Math.max(0,px-2);x<=Math.min(W-1,px+2);x++){int q=y*W+x;if(Math.abs(dist[q]-dist[p])<.6f){s+=ao[q];m0++;}}float g=s/m0;for(int q=0;q<3;q++)img[p*3+q]*=g*exposure;}});
            }
            byte[] o=new byte[w*h*3];for(int y=0;y<h;y++)for(int x=0;x<w;x++)for(int q=0;q<3;q++){float s=0;for(int j=0;j<over;j++)for(int i=0;i<over;i++){float g=img[((y*over+j)*W+x*over+i)*3+q];if(studio){g=g/(1+Math.max(0,g-.55f)*.55f);g=(float)Math.pow(Math.max(0,Math.min(1,g)),1/2.2);}s+=Math.min(1,g);}o[(y*w+x)*3+q]=(byte)(int)(s/over/over*255+.5f);}
            out.write(o);
        }
        out.flush();
    }
}
