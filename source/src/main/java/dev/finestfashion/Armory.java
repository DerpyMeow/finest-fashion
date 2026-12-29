package dev.finestfashion;

import com.google.gson.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import dev.finestfashion.FinestFashion.*;
import dev.finestfashion.Wardrobe.Part;

/**
 * Armor over a gown. Every plate is cut for the clothes it is worn with: the bodice, sleeves, skirt and hair are measured,
 * and the style of each outfit in armor/styles.json decides which plates there are and how they are shaped.
 * Cloth below a plate is pressed flat, everything else of the gown stays as it is.
 * Lengths are model pixels. Up is negative, the front is negative z.
 */
final class Armory {
    // ------------------------------------------------------------------ the cut of each outfit
    static final class Style {
        int accent=0xb08a4a;String motif="rose";
        String visor="mask",crest="ridge",neck="auto";
        String cut="full";int gorget=2;float keel=.3f;
        String shoulder="round";int lames=3;float size=1;boolean single;String cuff="hourglass";
        String hips="tassets";int count=6,rows=3;float length=5.5f;
        String toe="pointed";float shaft=15.5f;
    }
    private static Map<String,Style> styles;
    static synchronized Style style(String outfit){
        if(styles==null){
            styles=new HashMap<>();
            try(var in=Armory.class.getResourceAsStream("/assets/finest_fashion/armor/styles.json")){
                var all=JsonParser.parseString(new String(in.readAllBytes(),StandardCharsets.UTF_8)).getAsJsonObject();
                for(var e:all.entrySet()){
                    var o=e.getValue().getAsJsonObject();var s=new Style();
                    s.accent=Integer.parseInt(o.get("accent").getAsString().substring(1),16);s.motif=o.get("motif").getAsString();
                    var h=o.getAsJsonObject("helmet");s.visor=h.get("visor").getAsString();s.crest=h.get("crest").getAsString();if(h.has("neck"))s.neck=h.get("neck").getAsString();
                    var c=o.getAsJsonObject("chest");s.cut=c.get("cut").getAsString();s.gorget=c.get("gorget").getAsInt();s.keel=c.get("keel").getAsFloat();
                    var a=o.getAsJsonObject("arms");s.shoulder=a.get("shoulder").getAsString();s.lames=a.get("lames").getAsInt();s.size=a.get("size").getAsFloat();s.single=a.has("single")&&a.get("single").getAsBoolean();s.cuff=a.get("cuff").getAsString();
                    var l=o.getAsJsonObject("legs");s.hips=l.get("cut").getAsString();s.count=l.get("count").getAsInt();s.rows=l.get("rows").getAsInt();s.length=l.get("length").getAsFloat();
                    var b=o.getAsJsonObject("boots");s.toe=b.get("toe").getAsString();s.shaft=b.get("shaft").getAsFloat();
                    styles.put(e.getKey(),s);
                }
            }catch(IOException e){throw new UncheckedIOException(e);}
        }
        return styles.getOrDefault(outfit,styles.get("crimson"));
    }
    static boolean authored(String outfit){style(outfit);return styles.containsKey(outfit);}

    // ------------------------------------------------------------------ pictures
    static final Atelier.Sheet PLATE=Atelier.sheet("armor/plate.png","llmmmmmgmmmmmlm."),TRIM=Atelier.sheet("armor/trim.png","m");
    private static final int HIDE=0,TOOLED=1,LINKS=2,IRON=3,IRON_CUT=4,GOLD=5,GOLD_CUT=6,CRYSTAL=7,STEEL=8,NETHER=9,NETHER_CUT=10,ENAMEL=13,BRASS_LINKS=14,FEATHER=15;
    /** Quarter tiles. */
    private static final int EDGE_IRON=100,EDGE_GOLD=101,EDGE_STEEL=102,EDGE_EMBER=103,BRASS=104,BRAID=105,PADDING=106,VOID=107;
    static float[] place(int tile,float a,float b){
        a=Math.max(0,Math.min(1,a));b=Math.max(0,Math.min(1,b));
        if(tile<100)return new float[]{(tile%4+.012f+.976f*a)/4,(tile/4+.012f+.976f*b)/4};
        int q=tile-100,t=q<4?11:12;q&=3;
        return new float[]{(t%4+(q%2+.05f+.9f*a)/2)/4,(t/4+(q/2+.05f+.9f*b)/2)/4};
    }

    // ------------------------------------------------------------------ meshes
    private static final class Raw {
        float[] v=new float[4096];int n;int[] q=new int[2048];int m;
        int point(float x,float y,float z,float[] uv,float nx,float ny,float nz){
            if((n+1)*8>v.length)v=Arrays.copyOf(v,v.length*2);
            float l=1/(float)Math.sqrt(nx*nx+ny*ny+nz*nz+1e-12f);int j=n*8;
            v[j]=x/16;v[j+1]=y/16;v[j+2]=z/16;v[j+3]=uv[0];v[j+4]=uv[1];v[j+5]=nx*l;v[j+6]=ny*l;v[j+7]=nz*l;return n++;
        }
        void quad(int a,int b,int c,int d){if(m+4>q.length)q=Arrays.copyOf(q,q.length*2);q[m++]=a;q[m++]=b;q[m++]=c;q[m++]=d;}
    }
    /** A curved surface. u runs from -1 to 1 across, v from 0 to 1 down. */
    interface Shape{void at(float u,float v,float[] p);}
    private static float ease(float a){a=Math.max(0,Math.min(1,a));return a*a*(3-2*a);}
    private static float sin(double a){return (float)Math.sin(a);}
    private static float cos(double a){return (float)Math.cos(a);}
    private static float bell(float a,float w){return (float)Math.exp(-a*a/(w*w));}
    private static final float PI=(float)Math.PI;

    /** The smith at work on one suit. */
    private static final class Smith {
        final Map<String,Raw> panels=new LinkedHashMap<>();
        /** Where the next plates go and what they are made of. */
        float flutes;int slot;boolean hinge;Gear.Piece metal;Style style;
        /** A point inside the body, so every plate knows its outer side. */
        float hx,hy,hz;boolean axis;
        /** Cloth stays below this distance from the axis of the body part. */
        Fit.Field limit;float cx;
        Raw raw(int tint,boolean trim){return panels.computeIfAbsent(slot+"|"+hinge+"|"+metal.glint()+"|"+tint+"|"+trim,k->new Raw());}
        Raw raw(){return raw(metal.kind()==Gear.LEATHER?metal.color():-1,false);}
        void inside(float x,float y,float z,boolean axis){hx=x;hy=y;hz=z;this.axis=axis;}

        int main(boolean feature){return switch(metal.kind()){case Gear.LEATHER->feature?TOOLED:HIDE;case Gear.MAIL->LINKS;case Gear.IRON->feature?IRON_CUT:IRON;case Gear.GOLD->feature?GOLD_CUT:GOLD;case Gear.DIAMOND->feature?CRYSTAL:STEEL;default->feature?NETHER_CUT:NETHER;};}
        int edge(){return switch(metal.kind()){case Gear.LEATHER->BRAID;case Gear.MAIL->BRASS;case Gear.IRON->EDGE_IRON;case Gear.GOLD->EDGE_GOLD;case Gear.DIAMOND->EDGE_STEEL;default->EDGE_EMBER;};}
        Raw edges(){return metal.kind()==Gear.LEATHER?raw(shade(metal.color(),.62f),false):raw(-1,false);}

        // -------------------------------------------------------------- plates
        /** How a plate is worked: chased relief, rolled edges on the sides that are named, a lining. */
        static final int TOP=1,BOTTOM=2,LEFT=4,RIGHT=8,ALL=15,ENDS=3;
        void plate(Shape s,int nu,int nv,boolean feature,int rolled,float boss){plate(s,nu,nv,feature,rolled,boss,false,true);}
        void plate(Shape s,int nu,int nv,boolean feature,int rolled,float boss,boolean lined,boolean press){
            int kind=metal.kind();
            if(limit!=null&&press)press(s);
            if(kind==Gear.MAIL){mail(s,feature?LINKS:LINKS,0);hem(s,nu,rolled);return;}
            // Ornament keeps its proportions: a wide plate shows it several times, side by side.
            float[] a0=new float[3],b0=new float[3];float wide=0,high=0;
            for(int i=0;i<12;i++){s.at(-1+i/6f,.5f,a0);s.at(-1+(i+1)/6f,.5f,b0);wide+=Math.sqrt(square(a0,b0));s.at(.1f,i/12f,a0);s.at(.1f,(i+1)/12f,b0);high+=Math.sqrt(square(a0,b0));}
            int copies=feature?Math.max(1,Math.round(wide/high/1.35f)):Math.max(1,Math.round(wide/14)),tall=feature?Math.max(1,Math.round(high/wide/1.35f)):1;
            nu=(nu+copies-1)/copies*copies;nv=(nv+tall-1)/tall*tall;
            float[][] p=grid(s,nu,nv),n=normals(p,nu,nv);
            // The relief that each material is worked in.
            for(int j=0;j<=nv;j++)for(int i=0;i<=nu;i++){
                float u=2f*i/nu-1,v=(float)j/nv,k=Math.max(0,sin(PI*v)),h=0,in=Math.min(1,4*(1-Math.abs(u)));
                if(kind==Gear.IRON)h=boss*(.17f*(float)Math.pow(Math.abs(cos(u*PI*(flutes>0?flutes:feature?3.5f:2.5f))),5)*(float)Math.sqrt(k)*in);
                else if(kind==Gear.GOLD)h=boss*(.42f*(1-u*u)*k);
                else if(kind==Gear.NETHERITE)h=boss*(.75f*(float)Math.pow(1-Math.abs(u),2.2f)*(.35f+.65f*k)+.10f*(Math.abs(u)>.72f?0:1));
                else if(kind==Gear.LEATHER)h=boss*.12f*(1-u*u)*k;
                int q=j*(nu+1)+i;for(int c=0;c<3;c++)p[q][c]+=n[q][c]*h;
            }
            if(boss!=0&&kind!=Gear.DIAMOND)n=normals(p,nu,nv);
            if(kind==Gear.DIAMOND&&feature)facets(p,n,nu,nv);
            else{
                int tile=main(feature);cover(raw(),p,n,nu,nv,copies,tall,0,(a,b)->place(tile,a,b));
            }
            if(lined){
                Raw r=raw(-1,false);int at=r.n;
                for(int j=0;j<=nv;j++)for(int i=0;i<=nu;i++){int q=j*(nu+1)+i;float d=kind==Gear.DIAMOND&&feature?.55f:.16f;r.point(p[q][0]-n[q][0]*d,p[q][1]-n[q][1]*d,p[q][2]-n[q][2]*d,place(PADDING,(float)i/nu,(float)j/nv),-n[q][0],-n[q][1],-n[q][2]);}
                weave(r,at,nu,nv);
            }
            if(rolled!=0)roll(p,n,nu,nv,rolled,kind==Gear.LEATHER?.10f:kind==Gear.GOLD?.15f:kind==Gear.NETHERITE?.13f:.12f);
            if(feature&&metal.trim()>=0){
                cover(raw(metal.metal(),true),p,n,nu,nv,copies,tall,kind==Gear.DIAMOND?.30f:.05f,(a,b)->trimmed(metal.trim(),a,b));
            }
        }
        private interface Print{float[] at(float a,float b);}
        private static void cover(Raw r,float[][] p,float[][] n,int nu,int nv,int copies,int tall,float d,Print print){
            int su=nu/copies,sv=nv/tall;
            for(int y=0;y<tall;y++)for(int x=0;x<copies;x++){
                int at=r.n;for(int j=0;j<=sv;j++)for(int i=0;i<=su;i++){int q=(y*sv+j)*(nu+1)+x*su+i;r.point(p[q][0]+n[q][0]*d,p[q][1]+n[q][1]*d,p[q][2]+n[q][2]*d,print.at((float)i/su,(float)j/sv),n[q][0],n[q][1],n[q][2]);}
                weave(r,at,su,sv);}
        }
        private static float[] trimmed(int t,float a,float b){return new float[]{(t%4+.02f+.96f*a)/4,(t/4+.02f+.96f*b)/4};}
        private static void weave(Raw r,int at,int nu,int nv){for(int j=0;j<nv;j++)for(int i=0;i<nu;i++){int a=at+j*(nu+1)+i;r.quad(a,a+1,a+nu+2,a+nu+1);}}
        float[][] grid(Shape s,int nu,int nv){
            float[][] p=new float[(nu+1)*(nv+1)][3];
            for(int j=0;j<=nv;j++)for(int i=0;i<=nu;i++)s.at(2f*i/nu-1,(float)j/nv,p[j*(nu+1)+i]);
            return p;
        }
        float[][] normals(float[][] p,int nu,int nv){
            float[][] n=new float[p.length][3];double way=0;
            for(int j=0;j<=nv;j++)for(int i=0;i<=nu;i++){
                float[] a=p[j*(nu+1)+Math.max(0,i-1)],b=p[j*(nu+1)+Math.min(nu,i+1)],c=p[Math.max(0,j-1)*(nu+1)+i],d=p[Math.min(nv,j+1)*(nu+1)+i],o=p[j*(nu+1)+i],r=n[j*(nu+1)+i];
                cross(b[0]-a[0],b[1]-a[1],b[2]-a[2],d[0]-c[0],d[1]-c[1],d[2]-c[2],r);
                way+=r[0]*(o[0]-hx)+(axis?0:r[1]*(o[1]-hy))+r[2]*(o[2]-hz);
            }
            if(way<0)for(float[] r:n)for(int c=0;c<3;c++)r[c]=-r[c];
            return n;
        }
        private static void cross(float a,float b,float c,float x,float y,float z,float[] r){
            r[0]=b*z-c*y;r[1]=c*x-a*z;r[2]=a*y-b*x;float l=1/(float)Math.sqrt(r[0]*r[0]+r[1]*r[1]+r[2]*r[2]+1e-14f);r[0]*=l;r[1]*=l;r[2]*=l;
        }
        /** Cut crystal: every field rises to a point and keeps flat, separately lit planes. */
        private void facets(float[][] p,float[][] n,int nu,int nv){
            Raw r=raw();int su=Math.max(1,Math.round(nu/4f)),sv=Math.max(1,Math.round(nv/4f));
            // On a strongly curved plate the fields are smaller, or their planes would cut into the cloth.
            while(su*2<=nu&&bend(n,nu,nv,su,true)>.42f)su++;while(sv*2<=nv&&bend(n,nu,nv,sv,false)>.42f)sv++;
            Random dice=new Random(nu*31L+nv);
            for(int j=0;j<sv;j++)for(int i=0;i<su;i++){
                int a=j*nv/sv*(nu+1)+i*nu/su,b=j*nv/sv*(nu+1)+(i+1)*nu/su,c=(j+1)*nv/sv*(nu+1)+(i+1)*nu/su,d=(j+1)*nv/sv*(nu+1)+i*nu/su,o=(j*nv/sv+(j+1)*nv/sv)/2*(nu+1)+(i*nu/su+(i+1)*nu/su)/2;
                float size=(float)Math.sqrt(square(p[a],p[c]))*.5f,h=Math.min(.42f,.17f*size)*(.7f+.6f*dice.nextFloat());
                float[] top={p[o][0]+n[o][0]*h,p[o][1]+n[o][1]*h,p[o][2]+n[o][2]*h};int[] ring={a,b,c,d};float du=dice.nextFloat()*.6f,dv=dice.nextFloat()*.6f;
                for(int k=0;k<4;k++)flat(r,p[ring[k]],p[ring[(k+1)%4]],top,n[o],CRYSTAL,du+.1f*k,dv);
            }
        }
        private static float bend(float[][] n,int nu,int nv,int parts,boolean across){
            float most=0;
            for(int q=0;q<=(across?nv:nu);q+=2)for(int i=0;i<parts;i++){
                int s=across?nu:nv,x=i*s/parts,y=(i+1)*s/parts;float[] a=n[across?q*(nu+1)+x:x*(nu+1)+q],b=n[across?q*(nu+1)+y:y*(nu+1)+q];
                most=Math.max(most,(float)Math.sqrt(square(a,b)));}
            return most;
        }
        private static float square(float[] a,float[] b){float x=a[0]-b[0],y=a[1]-b[1],z=a[2]-b[2];return x*x+y*y+z*z;}
        void flat(Raw r,float[] a,float[] b,float[] c,float[] out,int tile,float u,float v){
            float[] n=new float[3];cross(b[0]-a[0],b[1]-a[1],b[2]-a[2],c[0]-a[0],c[1]-a[1],c[2]-a[2],n);
            if(out!=null&&n[0]*out[0]+n[1]*out[1]+n[2]*out[2]<0)for(int k=0;k<3;k++)n[k]=-n[k];
            int i=r.point(a[0],a[1],a[2],place(tile,u,v),n[0],n[1],n[2]),j=r.point(b[0],b[1],b[2],place(tile,u+.3f,v+.05f),n[0],n[1],n[2]),k=r.point(c[0],c[1],c[2],place(tile,u+.15f,v+.35f),n[0],n[1],n[2]);
            r.quad(i,j,k,k);
        }
        /** The rolled rim of a plate. It also closes the gap to the lining. */
        private void roll(float[][] p,float[][] n,int nu,int nv,int sides,float w){
            if((sides&ALL)==ALL){
                var path=new ArrayList<Integer>();for(int i=0;i<nu;i++)path.add(i);for(int j=0;j<nv;j++)path.add(j*(nu+1)+nu);for(int i=nu;i>0;i--)path.add(nv*(nu+1)+i);for(int j=nv;j>0;j--)path.add(j*(nu+1));
                rod(p,n,path,w,true);return;
            }
            if((sides&TOP)!=0){var a=new ArrayList<Integer>();for(int i=0;i<=nu;i++)a.add(i);rod(p,n,a,w,false);}
            if((sides&BOTTOM)!=0){var a=new ArrayList<Integer>();for(int i=0;i<=nu;i++)a.add(nv*(nu+1)+i);rod(p,n,a,w,false);}
            if((sides&LEFT)!=0){var a=new ArrayList<Integer>();for(int j=0;j<=nv;j++)a.add(j*(nu+1));rod(p,n,a,w,false);}
            if((sides&RIGHT)!=0){var a=new ArrayList<Integer>();for(int j=0;j<=nv;j++)a.add(j*(nu+1)+nu);rod(p,n,a,w,false);}
        }
        private void rod(float[][] p,float[][] n,List<Integer> path,float w,boolean closed){
            float[][] a=new float[path.size()][],b=new float[path.size()][];for(int i=0;i<a.length;i++){a[i]=p[path.get(i)];b[i]=n[path.get(i)];}
            cord(edges(),a,b,null,w,closed,edge(),5);
        }
        /** A tube along points. up: a direction that is not the one of the path. */
        void cord(Raw r,float[][] p,float[][] up,float[] widths,float w,boolean closed,int tile,int sides){
            int n=p.length,at=r.n;float[] b=new float[3],t=new float[3];float run=0;
            for(int i=0;i<n;i++){
                float[] a=p[closed?(i+n-1)%n:Math.max(0,i-1)],c=p[closed?(i+1)%n:Math.min(n-1,i+1)],o=up[i];
                if(i>0)run+=(float)Math.sqrt(square(p[i],p[i-1]));
                cross(c[0]-a[0],c[1]-a[1],c[2]-a[2],o[0],o[1],o[2],b);cross(b[0],b[1],b[2],c[0]-a[0],c[1]-a[1],c[2]-a[2],t);
                float s=widths==null?w:widths[i];
                for(int k=0;k<=sides;k++){float d=2*PI*k/sides,x=cos(d),y=sin(d),nx=t[0]*x+b[0]*y,ny=t[1]*x+b[1]*y,nz=t[2]*x+b[2]*y;
                    float q=run*.35f;q=Math.abs((q%2)-1);
                    r.point(p[i][0]+nx*s,p[i][1]+ny*s,p[i][2]+nz*s,place(tile,q,.5f+.45f*sin(d+.8f)),nx,ny,nz);}
            }
            for(int i=0;i<(closed?n:n-1);i++)for(int k=0;k<sides;k++){int c=at+i*(sides+1)+k,d=at+(i+1)%n*(sides+1)+k;r.quad(c,c+1,d+1,d);}
        }
        /** Chain links at their true size, whatever the size of the piece. */
        void mail(Shape s,int tile,float off){
            float[] a=new float[3],b=new float[3];float wide=0,high=0;
            for(int i=0;i<16;i++){s.at(-1+i/8f,.5f,a);s.at(-1+(i+1)/8f,.5f,b);wide+=Math.sqrt(square(a,b));s.at(0,i/16f,a);s.at(0,(i+1)/16f,b);high+=Math.sqrt(square(a,b));}
            int tu=Math.max(1,Math.round(wide/3.0f)),tv=Math.max(1,Math.round(high/3.0f));float eu=Math.min(1,wide/3.0f),ev=Math.min(1,high/3.0f);
            int nu=Math.max(3,Math.round(6*wide/tu/3)),nv=Math.max(2,Math.round(5*high/tv/3));Raw r=raw(-1,false);
            for(int y=0;y<tv;y++)for(int x=0;x<tu;x++){
                float u0=-1+2f*x/tu,u1=-1+2f*(x+1)/tu,v0=(float)y/tv,v1=(float)(y+1)/tv;
                float[][] p=grid((u,v,q)->s.at(u0+(u1-u0)*(u+1)/2,v0+(v1-v0)*v,q),nu,nv),n=normals(p,nu,nv);int at=r.n;
                for(int j=0;j<=nv;j++)for(int i=0;i<=nu;i++){int q=j*(nu+1)+i;float g=.10f+off;float[] uv={(tile%4+(tu>1?1:eu)*i/nu)/4,(tile/4+(tv>1?1:ev)*j/nv)/4};
                    r.point(p[q][0]+n[q][0]*g,p[q][1]+n[q][1]*g,p[q][2]+n[q][2]*g,uv,n[q][0],n[q][1],n[q][2]);}
                weave(r,at,nu,nv);
            }
        }
        /** Mail that closes a joint between plates. Cloth stays below it. */
        void under(Shape s){press(s);mail(s,LINKS,-.06f);}
        /** Mail ends in a row of brass rings, or a leather band where it is worn on the body. */
        private void hem(Shape s,int nu,int sides){
            int n=Math.max(8,nu*2);
            if((sides&BOTTOM)!=0){float[][] p=new float[n+1][3];for(int i=0;i<=n;i++)s.at(2f*i/n-1,1,p[i]);float[][] m=outward(p);cord(raw(-1,false),p,m,null,.13f,false,BRASS,5);}
            if((sides&TOP)!=0){float[][] p=new float[n+1][3];for(int i=0;i<=n;i++)s.at(2f*i/n-1,0,p[i]);float[][] m=outward(p);cord(raw(0x7a4f33,false),p,m,null,.17f,false,BRAID,5);}
        }
        float[][] outward(float[][] p){float[][] m=new float[p.length][];for(int i=0;i<m.length;i++)m[i]=new float[]{p[i][0]-hx,axis?0:p[i][1]-hy,p[i][2]-hz};return m;}

        /** Remembers where a plate lies, so cloth can be pressed below it. */
        void press(Shape s){
            float[] p=new float[3];
            for(int i=0;i<=64;i++)for(int j=0;j<=36;j++){
                s.at(i/32f-1,j/36f,p);float x=p[0]-cx,z=p[2],r=(float)Math.sqrt(x*x+z*z)-(metal.kind()==Gear.DIAMOND?.24f:.14f);
                int h=(int)((p[1]-limit.top)/limit.step);if(h<0||h>=limit.rows)continue;
                int k=h*limit.turns+(int)limit.turn(x,z)%limit.turns;limit.a[k]=Math.min(limit.a[k],r);
            }
        }

        // -------------------------------------------------------------- ornaments
        /** A place on a plate with its directions: n outwards, x to the side, y down. */
        record Spot(float[] o,float[] n,float[] x,float[] y){
            float[] at(float a,float b,float c){return new float[]{o[0]+x[0]*a+y[0]*b+n[0]*c,o[1]+x[1]*a+y[1]*b+n[1]*c,o[2]+x[2]*a+y[2]*b+n[2]*c};}
        }
        Spot spot(Shape s,float u,float v,float lift){
            float[] o=new float[3],a=new float[3],b=new float[3],c=new float[3],d=new float[3],n=new float[3],x=new float[3],y=new float[3];
            s.at(u,v,o);s.at(u-.04f,v,a);s.at(u+.04f,v,b);s.at(u,v-.03f,c);s.at(u,v+.03f,d);
            cross(b[0]-a[0],b[1]-a[1],b[2]-a[2],d[0]-c[0],d[1]-c[1],d[2]-c[2],n);
            if(n[0]*(o[0]-hx)+(axis?0:n[1]*(o[1]-hy))+n[2]*(o[2]-hz)<0)for(int k=0;k<3;k++)n[k]=-n[k];
            return spot(o,n,lift);
        }
        Spot spot(float[] o,float[] n,float lift){
            float[] x=new float[3],y=new float[3];
            // Down along the plate, and to the side.
            float dn=n[1];y[0]=-n[0]*dn;y[1]=1-n[1]*dn;y[2]=-n[2]*dn;if(Math.abs(dn)>.93f){y[0]=0;y[1]=-n[2]*Math.signum(dn);y[2]=Math.abs(dn);}
            float l=1/(float)Math.sqrt(y[0]*y[0]+y[1]*y[1]+y[2]*y[2]+1e-9f);for(int k=0;k<3;k++)y[k]*=l;
            cross(y[0],y[1],y[2],n[0],n[1],n[2],x);
            return new Spot(new float[]{o[0]+n[0]*lift,o[1]+n[1]*lift,o[2]+n[2]*lift},n,x,y);
        }
        void rivet(Spot s,float r){
            Raw a=raw(-1,false);int tile=metal.kind()==Gear.LEATHER||metal.kind()==Gear.MAIL?BRASS:edge();dome(a,s,0,0,r,r,r*.6f,tile,7,2);
        }
        /** A rounded boss. */
        void dome(Raw a,Spot s,float x,float y,float rx,float ry,float h,int tile,int around,int rings){
            int at=a.n;
            for(int j=0;j<=rings;j++)for(int i=0;i<=around;i++){
                float t=PI/2*j/rings,b=2*PI*i/around,c=cos(t),d=sin(t);float[] p=s.at(x+rx*c*cos(b),y+ry*c*sin(b),h*d);
                float nx=c*cos(b)/rx,ny=c*sin(b)/ry,nz=d/h;
                a.point(p[0],p[1],p[2],place(tile,.5f+.45f*c*cos(b),.5f+.45f*c*sin(b)),s.x[0]*nx+s.y[0]*ny+s.n[0]*nz,s.x[1]*nx+s.y[1]*ny+s.n[1]*nz,s.x[2]*nx+s.y[2]*ny+s.n[2]*nz);
            }
            weave(a,at,around,rings);
        }
        /** A curved leaf or petal, rising from its root. angle: in the plane of the spot, 0 points up. */
        void petal(Raw a,Spot s,float x,float y,float angle,float len,float wide,float rise,float curl,int tile,float point){
            int at=a.n,nu=4,nv=5;float dx=sin(angle),dy=-cos(angle);float[][] p=new float[(nu+1)*(nv+1)][];
            for(int j=0;j<=nv;j++)for(int i=0;i<=nu;i++){
                float t=(float)j/nv,u=2f*i/nu-1,w=wide*(float)Math.pow(sin(PI*Math.min(1,.10f+t*(.90f-.02f))),point)*(t==1&&point>.7f?.05f:1),along=len*t,h=rise*sin(PI*.5f*t)-curl*t*t+.25f*wide*u*u-.12f*wide*(1-Math.abs(u));
                p[j*(nu+1)+i]=s.at(x+dx*along-dy*w*u,y+dy*along+dx*w*u,h);
            }
            float ox=hx,oy=hy,oz=hz;boolean ax=axis;float[] in=s.at(x+dx*len/2,y+dy*len/2,-4);inside(in[0],in[1],in[2],false);
            float[][] n=normals(p,nu,nv);inside(ox,oy,oz,ax);
            for(int j=0;j<=nv;j++)for(int i=0;i<=nu;i++){int q=j*(nu+1)+i;a.point(p[q][0],p[q][1],p[q][2],place(tile,(float)i/nu,(float)j/nv),n[q][0],n[q][1],n[q][2]);}
            weave(a,at,nu,nv);
        }
        /** A blade with a sharp ridge, for stars, rays and frost. */
        void spike(Raw a,Spot s,float x,float y,float angle,float from,float len,float wide,float h,int tile){
            float dx=sin(angle),dy=-cos(angle),m=from+(len-from)*.28f;
            float[] root=s.at(x+dx*from,y+dy*from,h*.55f),tip=s.at(x+dx*len,y+dy*len,h*.12f),l=s.at(x+dx*m+dy*wide,y+dy*m-dx*wide,0),r=s.at(x+dx*m-dy*wide,y+dy*m+dx*wide,0),top=s.at(x+dx*m,y+dy*m,h);
            flat(a,root,l,top,s.n,tile,.2f,.1f);flat(a,l,tip,top,s.n,tile,.5f,.2f);flat(a,tip,r,top,s.n,tile,.3f,.5f);flat(a,r,root,top,s.n,tile,.6f,.6f);
        }
        /** The emblem of an outfit, in its own color and the metal of the suit. */
        void emblem(Spot s,float r){
            Raw color=raw(style.accent,false),gold=raw(-1,false);int e=metal.kind()==Gear.LEATHER||metal.kind()==Gear.MAIL?BRASS:edge();
            switch(style.motif){
                case "rose"->{
                    for(int i=0;i<3;i++)petal(gold,s,0,0,2.1f*i+.5f,r*1.45f,r*.34f,.10f*r,.10f*r,e,.8f);
                    for(int k=0;k<3;k++)for(int i=0;i<(k==2?3:5);i++)petal(color,s,0,0,2*PI*(i+.5f*k)/(k==2?3:5),r*(1-.29f*k),r*(.50f-.10f*k),r*(.34f+.20f*k),r*(.16f-.05f*k),ENAMEL,.5f);
                    dome(gold,s,0,0,r*.16f,r*.16f,r*.72f,e,6,2);}
                case "star"->{for(int i=0;i<8;i++)spike(gold,s,0,0,PI*i/4,0,r*(i%2==0?1.35f:.85f),r*.20f,r*.30f,e);dome(color,s,0,0,r*.34f,r*.34f,r*.46f,ENAMEL,8,2);}
                case "leaf"->{for(int i=-2;i<=2;i++)petal(i==0||Math.abs(i)==2?color:gold,s,0,r*.5f,.62f*i,r*(1.35f-.12f*Math.abs(i)),r*.27f,r*.16f,r*.14f,i==0||Math.abs(i)==2?ENAMEL:e,.8f);dome(gold,s,0,r*.5f,r*.2f,r*.2f,r*.3f,e,6,2);}
                case "heart"->{for(int k=-1;k<=1;k+=2){dome(color,s,k*r*.36f,-r*.22f,r*.50f,r*.50f,r*.42f,ENAMEL,10,3);}
                    petal(color,s,0,-r*.35f,PI,r*1.45f,r*.74f,r*.36f,r*.40f,ENAMEL,.85f);for(int k=-1;k<=1;k+=2)petal(gold,s,k*r*.7f,r*.2f,k*1.2f,r*.9f,r*.24f,r*.1f,r*.1f,e,.8f);}
                case "snow"->{for(int i=0;i<6;i++){spike(gold,s,0,0,PI*i/3,0,r*1.3f,r*.13f,r*.22f,e);float a=PI*i/3;for(int k=-1;k<=1;k+=2)spike(gold,s,sin(a)*r*.62f,-cos(a)*r*.62f,a+k*.95f,0,r*.46f,r*.08f,r*.16f,e);}dome(color,s,0,0,r*.26f,r*.26f,r*.36f,ENAMEL,6,2);}
                case "moon"->{float[][] p=new float[13][],n=new float[13][];float[] w=new float[13];for(int i=0;i<13;i++){float a=-2.3f+4.6f*i/12+PI;p[i]=s.at(r*.85f*sin(a),-r*.85f*cos(a)*1f,r*.14f);n[i]=s.n;w[i]=r*(.03f+.23f*sin(PI*i/12f));}cord(gold,p,n,w,0,false,e,6);dome(color,s,0,-r*.12f,r*.30f,r*.30f,r*.34f,ENAMEL,8,2);}
                case "sun"->{for(int i=0;i<12;i++)spike(gold,s,0,0,PI*i/6,r*.3f,r*(i%2==0?1.4f:1.0f),r*.14f,r*.22f,e);dome(gold,s,0,0,r*.55f,r*.55f,r*.30f,e,10,2);dome(color,s,0,0,r*.34f,r*.34f,r*.46f,ENAMEL,8,2);}
                case "cross"->{for(int i=0;i<4;i++){float a=PI*i/2;petal(gold,s,0,0,a,r*(i==2?1.55f:1.15f),r*.30f,r*.16f,r*.05f,e,.35f);}dome(color,s,0,0,r*.30f,r*.30f,r*.40f,ENAMEL,8,2);}
                case "crown"->{for(int i=-2;i<=2;i++)petal(gold,s,i*r*.36f,r*.4f,.16f*i,r*(1.35f-.16f*Math.abs(i)),r*.21f,r*.14f,r*.05f,e,.8f);for(int i=-2;i<=2;i++)dome(color,s,i*r*.36f,r*.45f,r*.15f,r*.15f,r*.28f,ENAMEL,6,2);}
                case "wing"->{for(int k=-1;k<=1;k+=2)for(int i=0;i<4;i++)petal(i==0?color:gold,s,k*r*.1f,r*.2f,k*(.65f+.34f*i),r*(1.6f-.22f*i),r*.20f,r*(.22f-.03f*i),r*.06f,i==0?ENAMEL:e,.7f);dome(color,s,0,r*.15f,r*.28f,r*.36f,r*.36f,ENAMEL,8,2);}
                default->{dome(gold,s,0,0,r*.72f,r*.92f,r*.20f,e,12,2);dome(color,s,0,0,r*.52f,r*.70f,r*.46f,ENAMEL,10,3);}
            }
        }
        /** Strap with a buckle. */
        void strap(Shape s,int n,float w){
            float[][] p=new float[n+1][3];for(int i=0;i<=n;i++)s.at(2f*i/n-1,.5f,p[i]);
            float[][] o=outward(p);Raw r=raw(metal.kind()==Gear.LEATHER?shade(metal.color(),.6f):0x4a3226,false);int at=r.n;
            for(int i=0;i<=n;i++){float[] a=p[Math.max(0,i-1)],b=p[Math.min(n,i+1)],t=new float[3],m=o[i];float l=1/(float)Math.sqrt(m[0]*m[0]+m[1]*m[1]+m[2]*m[2]+1e-9f);cross(b[0]-a[0],b[1]-a[1],b[2]-a[2],m[0],m[1],m[2],t);
                for(int k=-1;k<=1;k++)r.point(p[i][0]+t[0]*w*k+m[0]*l*.1f*(1-Math.abs(k)),p[i][1]+t[1]*w*k+m[1]*l*.1f*(1-Math.abs(k)),p[i][2]+t[2]*w*k+m[2]*l*.1f*(1-Math.abs(k)),place(BRAID,(float)i/n,.5f+.4f*k),m[0]+t[0]*k*.5f,m[1]+t[1]*k*.5f,m[2]+t[2]*k*.5f);}
            weave(r,at,2,n);
        }
    }
    static int shade(int c,float k){return (int)((c>>16&255)*k)<<16|(int)((c>>8&255)*k)<<8|(int)((c&255)*k);}

    // ------------------------------------------------------------------ measuring
    private static final int TURNS=96,ROWS=112;private static final float TOP=-3,STEP=.3f;
    private static Fit.Field field(){return new Fit.Field(TURNS,ROWS,TOP,STEP);}
    private static float at(Fit.Field f,float az,float y){return f.at(f.turn(sin(az),-cos(az)),y);}
    /** Distances of the points of some parts round an axis at x=cx, no farther than most. */
    private static Fit.Field measure(List<Part> parts,float cx,float most,int rounds){
        var f=field();
        for(Part p:parts){
            float[] v=p.mesh.v;int[] q=p.mesh.index;
            for(int k=0;k<q.length;k+=4){float x=0,y=0,z=0;for(int c=0;c<4;c++){int j=q[k+c]*8;float a=v[j]*16-cx,b=v[j+1]*16,d=v[j+2]*16,r=(float)Math.sqrt(a*a+d*d);if(r<most)f.most(a,b,d,r);x+=a/4;y+=b/4;z+=d/4;}
                float r=(float)Math.sqrt(x*x+z*z);if(r<most)f.most(x,y,z,r);}
        }
        f.grow(3);
        // Rows without cloth take the nearest one, so a plate never collapses.
        for(int t=0;t<TURNS;t++){float last=0;for(int h=0;h<ROWS;h++){int i=h*TURNS+t;if(f.a[i]>0)last=f.a[i];else f.a[i]=last;}for(int h=ROWS-1;h>=0;h--){int i=h*TURNS+t;if(f.a[i]>0)last=f.a[i];else f.a[i]=last;}}
        f.soften(rounds);return f;
    }
    private static List<Part> only(List<Part> all,int slot,String... components){
        var c=List.of(components);var out=new ArrayList<Part>();for(Part p:all)if(p.slot==slot&&(c.isEmpty()||c.contains(p.component)))out.add(p);return out;}

    // ------------------------------------------------------------------ the suit
    /** The worn panels with armor over them. Nothing of the list that came in is changed. */
    static List<Part> dress(Look l,List<Part> worn,Gear gear){
        if(gear.none())return worn;
        var list=new ArrayList<>(worn);var made=new ArrayList<Part>();
        if(gear.legs()!=null)legs(l,list,made,gear.legs());
        if(gear.chest()!=null){chest(l,list,made,gear.chest());arms(l,list,made,gear.chest());}
        if(gear.feet()!=null)feet(l,list,made,gear.feet());
        if(gear.head()!=null)helmet(l,list,made,gear.head());
        cloaks(list,made);
        list.addAll(made);return list;
    }
    private static final float[] RIGID={1,.3f,.32f,0,0};
    private static void deliver(Smith s,List<Part> made,String name,List<Part> follow){
        s.panels.forEach((key,r)->{
            if(r.m==0)return;
            turn(r);
            String[] k=key.split("\\|");int slot=Integer.parseInt(k[0]),tint=Integer.parseInt(k[3]);boolean trim=k[4].equals("true");
            Mesh m=Mesh.made(Arrays.copyOf(r.v,r.n*8),Arrays.copyOf(r.q,r.m),slot);
            m.tint=tint==-1?-1:tint>>16&255|tint&0xff00|(tint&255)<<16|0xff000000;m.glint=k[2].equals("true")&&!trim;
            var sheet=trim?TRIM:PLATE;Part p;Part lead=slot==5?lead(follow):null;
            if(lead!=null){follow(m,lead.mesh);p=new Part(lead,m,sheet.solid,true,slot);}
            else p=new Part(slot,m,0,0,false,sheet.solid,name,RIGID);
            p.component=name;p.hinge=k[1].equals("true");made.add(p);
        });
    }
    /** Corners run round the outside. Shader packs work out their light from this order. */
    private static void turn(Raw r){
        float[] v=r.v;
        for(int f=0;f<r.m;f+=4){
            int[] q=r.q;int a=q[f]*8,b=q[f+1]*8,c=q[f+2]*8,d=q[f+3]*8;
            // The diagonals also describe quads whose one edge has no length.
            float x=v[c]-v[a],y=v[c+1]-v[a+1],z=v[c+2]-v[a+2],i=v[d]-v[b],j=v[d+1]-v[b+1],k=v[d+2]-v[b+2],n=0;
            float gx=y*k-z*j,gy=z*i-x*k,gz=x*j-y*i;for(int o:new int[]{a,b,c,d})n+=gx*v[o+5]+gy*v[o+6]+gz*v[o+7];
            if(n>=0)continue;
            if(q[f+2]==q[f+3]){int t=q[f+1];q[f+1]=q[f+2];q[f+2]=q[f+3]=t;}else{int t=q[f+1];q[f+1]=q[f+3];q[f+3]=t;}
        }
    }
    /** The outermost layer of the skirt round the hips. Its plates swing exactly with it. */
    private static Part lead(List<Part> skirts){
        Part best=null;double most=-1;
        for(Part p:skirts){double s=0;int n=0;boolean front=false,back=false;for(int j=0;j<p.mesh.v.length;j+=8){float y=p.mesh.v[j+1]*16,z=p.mesh.v[j+2]*16;if(y>11&&y<15){s+=Math.hypot(p.mesh.v[j]*16,z);n++;front|=z<-3;back|=z>3;}}
            if(n>20&&front&&back&&s/n>most){most=s/n;best=p;}}
        return best;
    }
    private static void follow(Mesh m,Mesh of){
        // Cloth points sorted by height, so only near ones are compared.
        int n=of.weight.length;var rows=new ArrayList<List<Integer>>();for(int i=0;i<40;i++)rows.add(new ArrayList<>());
        for(int i=0;i<n;i++){int h=(int)(of.v[i*8+1]*16);if(h>=0&&h<40)rows.get(h).add(i);}
        for(int i=0;i<m.weight.length;i++){
            float x=m.v[i*8]*16,y=m.v[i*8+1]*16,z=m.v[i*8+2]*16,all=0;float[] g=new float[6];float w=0,f=0,e=0;
            for(int reach=1;reach<12&&all==0;reach+=2)for(int h=Math.max(0,(int)y-reach);h<=Math.min(39,(int)y+reach);h++)for(int k:rows.get(h)){
                float a=of.v[k*8]*16-x,b=of.v[k*8+1]*16-y,c=of.v[k*8+2]*16-z,d=a*a+b*b+c*c;if(d>4*reach*reach+2)continue;
                float s=1/(d*d+.05f);all+=s;w+=s*of.weight[k];f+=s*of.flow[k];e+=s*of.edge[k];if(of.gather!=null)for(int q=0;q<6;q++)g[q]+=s*of.gather[k*6+q];}
            if(all==0)continue;
            m.weight[i]=w/all;m.flow[i]=f/all;m.edge[i]=e/all;for(int q=0;q<6;q++)m.gather[i*6+q]=g[q]/all;
        }
    }
    /** Every layer of the skirt that lies below the plates swings with them, so no flounce can ride over the metal. */
    private static void bind(List<Part> list,Fit.Field limit){
        Part lead=lead(list);if(lead==null)return;
        float[] near=new float[limit.a.length];for(int i=0;i<near.length;i++)near[i]=limit.a[i]<99?1:0;
        for(int round=0;round<12;round++){float[] b=near.clone();
            for(int h=0,i=0;h<ROWS;h++)for(int t=0;t<TURNS;t++,i++){float m=Math.max(b[h*TURNS+(t+1)%TURNS],b[h*TURNS+(t+TURNS-1)%TURNS]);if(h>0)m=Math.max(m,b[i-TURNS]);if(h<ROWS-1)m=Math.max(m,b[i+TURNS]);near[i]=Math.max(near[i],m-.08f);}}
        for(int k=0;k<list.size();k++){
            Part p=list.get(k);if(p==lead||p.slot!=5&&p.slot!=8||p.component.startsWith("armor"))continue;
            Mesh r=p.mesh.copy(),to=p.mesh.copy();r.tint=p.mesh.tint;follow(to,lead.mesh);boolean any=false;
            for(int i=0;i<r.weight.length;i++){
                float x=r.v[i*8]*16,y=r.v[i*8+1]*16,z=r.v[i*8+2]*16;int h=(int)((y-TOP)/STEP);if(h<0||h>=ROWS)continue;
                float a=near[h*TURNS+(int)limit.turn(x,z)%TURNS];if(a<=0)continue;any=true;
                r.weight[i]+=(to.weight[i]-r.weight[i])*a;r.flow[i]+=(to.flow[i]-r.flow[i])*a;r.edge[i]+=(to.edge[i]-r.edge[i])*a;
                if(r.gather!=null&&to.gather!=null)for(int q=0;q<6;q++)r.gather[i*6+q]+=(to.gather[i*6+q]-r.gather[i*6+q])*a;
            }
            if(any){Part q=new Part(p,r,p.cloth,p.on==0&&p.off==0,p.slot);q.component=p.component;list.set(k,q);}
        }
    }
    /** Presses cloth below the plates of one body part. The edge of the hollow is soft. */
    private static void press(List<Part> list,Fit.Field limit,float cx,java.util.function.Predicate<Part> which){
        for(int round=0;round<5;round++){
            float[] a=limit.a,b=a.clone();
            for(int h=0,i=0;h<ROWS;h++)for(int t=0;t<TURNS;t++,i++){
                float m=Math.min(b[h*TURNS+(t+1)%TURNS],b[h*TURNS+(t+TURNS-1)%TURNS]);if(h>0)m=Math.min(m,b[i-TURNS]);if(h<ROWS-1)m=Math.min(m,b[i+TURNS]);
                if(b[i]>=99)a[i]=Math.min(a[i],m+(round<1?.02f:.45f));
            }
        }
        for(int k=0;k<list.size();k++){
            Part p=list.get(k);if(!which.test(p))continue;Mesh r=null;
            for(int j=0;j<p.mesh.v.length;j+=8){
                float x=p.mesh.v[j]*16-cx,y=p.mesh.v[j+1]*16,z=p.mesh.v[j+2]*16;int h=(int)((y-TOP)/STEP);if(h<0||h>=ROWS)continue;
                float d=(float)Math.sqrt(x*x+z*z),most=limit.a[h*TURNS+(int)limit.turn(x,z)%TURNS];if(d<=most)continue;
                if(r==null)r=p.mesh.retile(1);
                r.v[j]=(cx+x*most/d)/16;r.v[j+2]=z*most/d/16;
            }
            if(r!=null){r.tint=p.mesh.tint;Part q=new Part(p,r,p.cloth,p.on==0&&p.off==0,p.slot);q.component=p.component;list.set(k,q);}
        }
    }
    private static Fit.Field open(){var f=field();Arrays.fill(f.a,99);return f;}

    // ------------------------------------------------------------------ chest
    private static Shape torso(Fit.Field f,float az,float half,Edge top,Edge bottom,float gap,float keel){
        return (u,v,p)->{
            float a=az+u*half,off=Math.abs(u*half),y0=top.at(u*half),y=y0+(bottom.at(u*half)-y0)*v;
            float r=at(f,a,y)+gap+keel*bell(off,.16f)*sin(PI*(.12f+.76f*v));
            p[0]=r*sin(a);p[1]=y;p[2]=-r*cos(a);};
    }
    private interface Edge{float at(float a);}
    private static void chest(Look l,List<Part> list,List<Part> made,Gear.Piece metal){
        Style st=style(source(l,"bodice"));var s=new Smith();s.metal=metal;s.style=st;s.slot=2;s.limit=open();s.inside(0,5,0,true);
        var body=new ArrayList<>(only(list,2,"bodice","waist","collar","jacket"));if(body.isEmpty())body.addAll(only(list,2));
        var f=measure(body,0,5.6f,4);
        boolean leather=metal.kind()==Gear.LEATHER,mail=metal.kind()==Gear.MAIL;float g=mail?.12f:leather?.22f:.30f,keel=mail||leather?0:st.keel;
        Edge arm=a->2.3f*ease((Math.abs(a)-.80f)/.45f);
        Shape breast=null;float mark=.30f;
        switch(st.cut){
            case "corselet"->{breast=torso(f,0,1.46f,a->5.0f-.85f*bell(Math.abs(a)-.40f,.26f)+.2f*bell(a,.12f)+.4f*ease((Math.abs(a)-.8f)/.6f),a->9.3f+1.5f*bell(a,.42f),g,keel);s.plate(breast,24,9,true,Smith.ALL,1);mark=.22f;
                s.plate(torso(f,PI,1.46f,a->5.6f-.7f*bell(a,.5f),a->9.2f+.7f*bell(a,.5f),g,0),18,7,false,Smith.ENDS,.8f);}
            case "heart"->{breast=torso(f,0,1.40f,a->3.1f-1.15f*bell(Math.abs(a)-.42f,.30f)+.35f*bell(a,.12f)+arm.at(a),a->7.4f-.9f*bell(a,.5f),g,keel*.7f);s.plate(breast,24,8,true,Smith.ALL,1);
                s.plate(torso(f,0,1.46f,a->6.7f-1.5f*bell(a,.5f),a->9.2f+1.6f*bell(a,.40f),g+.16f,keel),24,7,false,Smith.ALL,1);
                s.plate(torso(f,PI,1.40f,a->3.0f+1.8f*ease((Math.abs(a)-.7f)/.5f),a->9.1f,g,0),18,8,true,Smith.ENDS,.8f);}
            case "yoke"->{breast=torso(f,0,1.25f,a->1.0f+.5f*bell(a,.4f)+.9f*ease((Math.abs(a)-.75f)/.4f),a->3.7f+1.3f*bell(a,.34f),g,keel);s.plate(breast,22,6,true,Smith.ALL,1);mark=.62f;
                s.plate(torso(f,PI,1.25f,a->1.0f+.9f*ease((Math.abs(a)-.75f)/.4f),a->3.7f+.9f*bell(a,.4f),g,0),18,5,true,Smith.ALL,.8f);
                s.plate(torso(f,0,1.52f,a->6.5f-.9f*bell(a,.42f),a->9.3f+1.1f*bell(a,.42f),g,keel*.6f),24,6,false,Smith.ALL,1);
                s.plate(torso(f,PI,1.52f,a->6.5f,a->9.1f,g,0),16,5,false,Smith.ENDS,.8f);}
            case "plastron"->{breast=torso(f,0,.66f,a->2.0f-.5f*bell(Math.abs(a)-.38f,.22f),a->8.0f+2.6f*bell(a,.30f),g+.05f,keel);s.plate(breast,16,12,true,Smith.ALL,1);
                for(float y:new float[]{4.6f,6.3f,8.0f}){Shape strap=torso(f,PI,2.55f,a->y-.02f,a->y+.02f,.10f,0);s.strap(strap,28,.28f);}
                s.plate(torso(f,PI,.62f,a->2.6f,a->8.6f+.8f*bell(a,.3f),g,0),12,9,true,Smith.ALL,.8f);}
            default->{breast=torso(f,0,1.42f,a->1.75f+.45f*bell(a,.30f)+arm.at(a),a->7.5f-.8f*bell(a,.5f),g,keel);s.plate(breast,24,9,true,Smith.ALL,1);mark=.40f;
                s.plate(torso(f,0,1.46f,a->6.9f-1.4f*bell(a,.55f),a->9.2f+1.5f*bell(a,.42f),g+.16f,keel),24,7,false,Smith.ALL,1);
                s.plate(torso(f,PI,1.42f,a->1.9f+2.2f*ease((Math.abs(a)-.75f)/.45f),a->9.1f+.4f*bell(a,.5f),g,0),18,9,true,Smith.ENDS,.8f);}
        }
        // Between front and back: mail against the cloth, and three lames that slide over each other when she bends.
        boolean open=st.cut.equals("yoke")||st.cut.equals("plastron");
        if(!mail){
            Edge under=a->Math.max(2.5f,crest(f,a)+.12f);
            if(!leather){
                if(open)for(int q=0;q<4;q++){float m=-PI+(q+.5f)*PI/2;s.under(torso(f,m,PI/4,a->under.at(a+m),a->9.7f,.05f,0));}
                else for(int k=-1;k<=1;k+=2){float m=k*PI/2;s.under(torso(f,m,.66f,a->Math.max(3.0f,under.at(a+m)),a->9.7f,.05f,0));}
            }
            for(int k=-1;k<=1;k+=2)for(int row=2;row>=0;row--){float y0=4.5f+1.55f*row,m=k*PI/2,w=open?.60f:.46f;
                Shape lame=torso(f,m,w,a->Math.max(y0,under.at(a+m)+.1f)-.18f*bell(a,.3f),a->Math.max(y0+.6f,y0+1.95f)-.22f*bell(a,.3f),g-.20f+.05f*(2-row),0);
                s.plate(lame,10,3,false,Smith.BOTTOM,.35f);
                for(int e=-1;e<=1;e+=2)s.rivet(s.spot(lame,e*.55f,.72f,.07f),.11f);}
        }
        if(mail){var steel=s.metal;s.metal=new Gear.Piece(Gear.IRON,-1,steel.glint(),steel.trim(),steel.metal());Shape disc=torso(f,0,.36f,a->3.4f,a->5.9f+.5f*bell(a,.2f),.34f,.1f);s.plate(disc,10,6,true,Smith.ALL,.7f);s.metal=steel;
            s.strap(torso(f,PI,2.8f,a->4.6f,a->4.7f,.24f,0),30,.24f);}
        if(!st.cut.equals("plastron")&&!mail)for(int k=-1;k<=1;k+=2)for(float y:new float[]{6.4f,8.1f}){
            Shape strap=torso(f,k*1.50f,.30f,a->y,a->y+.02f,g+.12f,0);s.strap(strap,6,.24f);var b=s.spot(strap,k*-.2f,.5f,.12f);s.rivet(b,.20f);}
        // Rivets along the upper edge, and the emblem of the outfit.
        if(!mail)for(int i=-3;i<=3;i++)if(i!=0)s.rivet(s.spot(breast,i*.27f,.07f,.10f),.13f);
        s.emblem(s.spot(breast,0,mark,metal.kind()==Gear.NETHERITE?.62f:.34f+keel*.8f),leather?.62f:.74f);
        // The gorget: rings round the neck, the lowest spreads over the collar bones.
        var neck=measure(only(list,2),0,3.0f,3);
        for(int k=st.gorget-1;k>=0;k--){
            float y0=-.75f+.62f*k,y1=y0+.95f,wide=.20f*k;boolean low=k==st.gorget-1;
            Shape ring=(u,v,p)->{float a=u*PI,y=y0+(y1-y0)*v+(low?.55f*v*bell(((a+3*PI)%(2*PI))-PI,.6f):0),r=2.28f+wide+(low?1.05f*v*v:.24f*v);
                r=Math.max(r,Math.min(3.1f,at(neck,a,Math.max(-.6f,y))+.16f));p[0]=r*1.06f*sin(a);p[1]=y;p[2]=-r*.98f*cos(a);};
            s.plate(ring,28,low?4:3,low,Smith.ENDS,low?.5f:0);
        }
        deliver(s,made,"armor_chest",List.of());
        press(list,s.limit,0,p->p.slot==2&&!p.component.equals("stole"));
    }
    /** The upper edge of the cloth in a direction. */
    private static float crest(Fit.Field f,float a){for(float y=.4f;y<9;y+=.3f)if(at(f,a,y)>1.2f)return y;return 9;}
    private static String source(Look l,String slot){String s=l.source(slot);return s==null?l.mould():s;}

    // ------------------------------------------------------------------ shoulders, arms and hands
    private static void arms(Look l,List<Part> list,List<Part> made,Gear.Piece metal){
        Style st=style(source(l,"sleeves"));
        for(int side=1;side>=-1;side-=2){
            int slot=side>0?3:4;float cx=5.95f*side,k=side;var s=new Smith();s.metal=metal;s.style=st;s.slot=slot;s.cx=cx;s.limit=open();s.inside(cx,1.2f,0,false);
            var cloth=only(list,slot);var far=measure(cloth,cx,7,2);var near=measure(cloth,cx,1.75f,3);
            float puff=0;for(int t=0;t<24;t++)for(float y=.4f;y<3.2f;y+=.4f)puff=Math.max(puff,at(far,t*PI/12,y));
            boolean plain=metal.kind()==Gear.LEATHER||metal.kind()==Gear.MAIL,main=!st.single||side>0;
            String cut=main?st.shoulder:"small";float size=(main?st.size:.92f)*(metal.kind()==Gear.NETHERITE?1.07f:plain?.95f:1);
            // The cap lies on the shoulder that is there: as wide as the sleeve needs, and as high as its cloth and that of the bodice beside it.
            float r=Math.max(1.72f,Math.min(3.05f,puff+.20f))*(1+(size-1)*.55f)+.12f;int lames=main?st.lames:2;
            float crown=.80f;for(Part p:list)if((p.slot==slot||p.slot==2&&!p.component.equals("collar"))&&!p.component.equals("stole")&&!p.alpha)for(int j=0;j<p.mesh.v.length;j+=8){float x=p.mesh.v[j]*16-cx,z=p.mesh.v[j+2]*16;if(x*x+z*z<1.5f*1.5f)crown=Math.min(crown,p.mesh.v[j+1]*16);}
            float flat=Math.min(1,(1.15f-Math.max(-1.6f,crown)+(metal.kind()==Gear.NETHERITE?.42f:.32f))/(r*.94f));
            java.util.function.UnaryOperator<Float> settle=y->y<1.15f?1.15f-(1.15f-y)*flat:y;
            // The cap over the shoulder.
            float ax=.60f*k,ay=-.80f,bx=.80f*k,by=.60f;
            Shape cap=(u,v,p)->{
                float a=u*PI,out=cos(a),end=(cut.equals("small")?1.10f:1.46f)*(1-.26f*(1-out)/2)+(cut.equals("wing")?.16f*bell(a,.5f):0);
                float t=.04f+v*end,c=cos(t),d=sin(t),q=r*(1+(cut.equals("shell")?.030f*cos(a*9)*v:0)+(cut.equals("layered")?.05f*v*v:0));
                p[0]=cx+q*(c*ax+d*out*bx);p[1]=settle.apply(1.15f+q*(c*ay+d*out*by)*.94f);p[2]=q*d*sin(a)*.98f;};
            s.plate(cap,28,8,true,Smith.BOTTOM,cut.equals("small")?.5f:1);
            // Bands that slide over each other down the arm.
            for(int i=0;i<lames;i++){
                float y0=1.55f+.86f*i,y1=y0+1.30f,q=r*(cut.equals("layered")?1.03f-.02f*i:.97f-.055f*i),wide=cut.equals("small")?1.5f:1.95f-.12f*i;boolean last=i==lames-1;
                Shape band=(u,v,p)->{
                    float a=u*wide,point=cut.equals("leaf")||cut.equals("wing")?.75f*(1-Math.abs(u)):.42f*cos(u*1.5f),y=y0+(y1-y0)*v+point*v+.30f*cos(a)*(1-v)-.25f*u*u*(1-v);
                    if(cut.equals("shell"))y+=.16f*v*Math.abs(sin(u*PI*2.5f));
                    float o=q*(.94f+.10f*v);p[0]=cx+k*o*cos(a);p[1]=y;p[2]=o*sin(a);};
                s.plate(band,18,3,last&&!cut.equals("small"),Smith.BOTTOM|Smith.LEFT|Smith.RIGHT,.6f);
                for(int e=-1;e<=1;e+=2)s.rivet(s.spot(band,e*.86f,.45f,.08f),.13f);
            }
            if(cut.equals("wing")&&!plain){
                // A standing guard between shoulder and neck.
                Shape guard=(u,v,p)->{float a=PI+u*.95f,t=.74f+.04f*v,rise=(1.55f*(1-u*u)+.25f)*v,c=cos(t),d=sin(t);
                    p[0]=cx+r*(c*ax+d*cos(a)*bx)-k*.22f*v;p[1]=settle.apply(1.15f+r*(c*ay+d*cos(a)*by)*.94f)-rise*.8f;p[2]=r*d*sin(a)*.98f*(1+.06f*v);};
                s.inside(cx,1.2f,0,false);s.plate(guard,12,4,false,Smith.ALL,0);
            }
            if(cut.equals("layered")&&metal.kind()==Gear.NETHERITE)for(int i=-1;i<=1;i++){var t=s.spot(cap,.17f*i,.34f+.10f*Math.abs(i),.25f);s.spike(s.raw(),s.spot(t.o(),t.x(),0),0,0,PI/2,0,.9f,.30f,.30f,s.edge());}
            // It sits in the metal, for a flat flower on a round cap would show air behind its leaves.
            if(!cut.equals("small"))s.emblem(s.spot(cap,0,.52f,metal.kind()==Gear.NETHERITE?.38f:.06f),main?.62f:.46f);
            // The upper arm below the bands. A full sleeve is gathered in under it, so shoulder, elbow and forearm are one closed line.
            float low=1.55f+.86f*(lames-1)+1.05f,full=puff;
            java.util.function.Function<Float,Float> arm=y->{float t=ease((y-1.6f)/3.4f);return r*.86f*(1-t)+Math.min(1.95f,Math.max(1.42f,Math.min(full,1.75f)))*t;};
            s.inside(cx,3,0,true);
            Shape tube=(u,v,p)->{float a=u*PI,y=1.35f+4.75f*v,q=arm.apply(y);p[0]=cx+q*sin(a);p[1]=y;p[2]=-q*cos(a);};
            if(plain&&metal.kind()==Gear.LEATHER)s.plate(tube,18,6,false,0,0);else s.under(tube);
            if(!plain){
                Shape upper=(u,v,p)->{float a=k*PI/2+u*2.35f,y=Math.min(low,3.9f)-.35f+(5.15f-Math.min(low,3.9f)+.35f)*v+.18f*cos(u*PI)*v,q=arm.apply(y)+.13f;p[0]=cx+q*sin(a);p[1]=y;p[2]=-q*cos(a);};
                s.plate(upper,16,4,false,Smith.ALL,.5f);
                for(int e=-1;e<=1;e+=2)s.rivet(s.spot(upper,e*.88f,.5f,.09f),.13f);
            }
            // Elbow, forearm and hand. Sleeves go under the plates, however wide they were.
            s.inside(cx,8,0,true);
            float sleeve=0,flounce=0;for(int t=0;t<24;t++){sleeve=Math.max(sleeve,at(far,t*PI/12,5.2f));for(float y=6.6f;y<9.6f;y+=.5f)flounce=Math.max(flounce,at(far,t*PI/12,y));}
            boolean slim=flounce<2.45f,over=true;Fit.Field lay=slim?far:near;float cover=slim?2.0f:1.55f;
            java.util.function.BiFunction<Float,Float,Float> skin=(a,y)->Math.max(1.12f,Math.min(cover,at(lay,a,y)));
            float outer=k*PI/2;
            {
                float lift=Math.min(2.0f,Math.max(1.45f,Math.min(sleeve,arm.apply(5.45f)+.1f)));
                Shape cop=(u,v,p)->{float a=PI-k*.35f+u*1.75f,b=1-u*u,y=5.45f+(v-.5f)*(1.0f+1.1f*b),q=lift+.18f+.46f*b*sin(PI*v);p[0]=cx+q*sin(a);p[1]=y;p[2]=-q*cos(a);};
                s.plate(cop,16,6,true,Smith.ENDS,.5f,false,true);
                if(!plain){Shape fan=(u,v,p)->{float b=outer+k*.35f+u*.62f,y=5.45f+(v-.5f)*2.2f*(float)Math.sqrt(Math.max(.02f,1-u*u*.9f)),q=lift+.42f+.35f*(1-Math.abs(u));p[0]=cx+q*sin(b);p[1]=y;p[2]=-q*cos(b);};
                    s.plate(fan,8,6,false,Smith.ALL,.9f);s.rivet(s.spot(fan,0,.5f,.3f),.26f);}
            }
            Shape fore=(u,v,p)->{float a=outer+u*PI,y=6.35f+2.6f*v,q=skin.apply(a,y)+.20f;p[0]=cx+q*sin(a);p[1]=y;p[2]=-q*cos(a);};
            s.plate(fore,20,5,false,Smith.ENDS,.5f,false,over);
            float flare=switch(st.cuff){case "slim"->.10f;case "bell"->.95f;default->.62f;};if(plain)flare*=.7f;float fl=flare;
            Shape cuff=(u,v,p)->{float a=outer+u*PI,y=7.55f+2.35f*v-(st.cuff.equals("slim")?0:.55f*cos(u*PI)*(1-v)),q=skin.apply(a,y)+.30f+fl*(1-v)*(1-v);p[0]=cx+q*sin(a);p[1]=y;p[2]=-q*cos(a);};
            s.plate(cuff,22,5,true,Smith.ENDS,.8f,true,over);
            java.util.function.BiFunction<Float,Float,Float> hand=(a,y)->Math.max(.70f,Math.min(1.65f,at(near,a,y)));
            boolean claw=st.cuff.equals("claw")&&!plain;
            for(int i=0;i<4;i++){
                float y0=9.75f+.60f*i,y1=y0+.80f,wide=i==0?1.30f:1.12f;int n=i;
                Shape back=(u,v,p)->{float a=outer+u*wide,y=y0+(y1-y0)*v+(n==3&&claw?.45f*(1-Math.abs(u)):.10f*Math.abs(cos(u*PI*2))*v),q=hand.apply(a,Math.min(11.6f,y))+.16f+.05f*(3-n)*.5f;p[0]=cx+q*sin(a);p[1]=y;p[2]=-q*cos(a);};
                s.plate(back,12,2,false,Smith.BOTTOM|(i==0?Smith.LEFT|Smith.RIGHT:0),i==0?.4f:0,false,false);
            }
            // Lace that hung wide over the hand keeps to the wrist.
            for(int h=0;h<s.limit.rows;h++){float y=s.limit.top+h*s.limit.step;if(y>9.8f&&y<14)for(int t=0;t<s.limit.turns;t++)s.limit.a[h*s.limit.turns+t]=Math.min(s.limit.a[h*s.limit.turns+t],2.0f);}
            deliver(s,made,"armor_arms",List.of());
            press(list,s.limit,cx,p->p.slot==slot&&!p.component.equals("handpiece"));
        }
    }

    // ------------------------------------------------------------------ hips and legs
    private static void legs(Look l,List<Part> list,List<Part> made,Gear.Piece metal){
        Style st=style(source(l,"skirt"));var s=new Smith();s.metal=metal;s.style=st;s.slot=5;s.limit=open();s.inside(0,12,0,true);
        var cloth=new ArrayList<Part>();for(Part p:list)if((p.slot==5||p.slot==8)&&List.of("skirt","overskirt","drapery","underskirt").contains(p.component)&&!p.twinkle)cloth.add(p);
        var waist=new ArrayList<Part>(only(list,2,"bodice","waist"));
        var f=measure(cloth,0,26,7);var w=measure(waist,0,6,3);
        // Without any skirt the plates hang from the hips and stand off a little.
        if(cloth.isEmpty())for(float y=0;y<25;y+=.2f)for(int i=0;i<160;i++){float a=i*2*PI/160,r=Math.max(at(w,a,Math.min(y,11)),y<9?0:3.55f+(y-9)*.22f)*(1-.16f*Math.abs(cos(a)));f.most(r*sin(a),y,-r*cos(a),r);}
        boolean leather=metal.kind()==Gear.LEATHER,mail=metal.kind()==Gear.MAIL;float gap=mail?.22f:.34f;
        boolean bustle=at(f,PI,12.5f)-at(f,0,12.5f)>2.4f;
        interface Hip{void put(float az,float half,float y0,float y1,float lift,float tip,boolean feature);}
        Hip hip=(az,half,y0,y1,lift,tip,feature)->{
            Shape t=(u,v,p)->{
                float shape=st.hips.equals("petals")?(float)Math.sqrt(Math.max(0,1-u*u*.96f)):st.hips.equals("split")||st.hips.equals("tassets")?1-.75f*Math.abs(u)*Math.abs(u):1-u*u*.8f;
                float a=az+u*half*(st.hips.equals("petals")?.55f+.45f*sin(PI*(.18f+.62f*v)):1),y=y0+(y1-tip+tip*shape-y0)*v,r=at(f,a,y)+gap+lift+(st.hips.equals("peplum")?.75f*v*v:0);
                p[0]=r*sin(a);p[1]=y;p[2]=-r*cos(a);};
            s.plate(t,Math.max(8,(int)(half*20)),Math.max(3,(int)((y1-y0)*1.2f)),feature,Smith.BOTTOM|Smith.LEFT|Smith.RIGHT,.9f);
            if(!mail)for(int e=-1;e<=1;e+=2)s.rivet(s.spot(t,e*.80f,.16f,.10f),.15f);
        };
        float len=st.length*(leather?.85f:1);
        if(mail){
            // A skirt of mail with a dagged hem lies below the plates of the other metals. Here it is the whole protection.
            float deep=10.2f+len;int teeth=Math.max(8,st.count*2);
            for(int q=0;q<6;q++){float az=-PI+(q+.5f)*PI/3;
                Shape t=(u,v,p)->{float a=az+u*PI/6,y=10.0f+(deep+.75f*Math.abs(((a/PI*teeth/2%1)+1)%1*2-1)-10.0f)*v,r=at(f,a,y)+gap;p[0]=r*sin(a);p[1]=y;p[2]=-r*cos(a);};
                s.plate(t,12,8,false,Smith.BOTTOM,0);}
        }else switch(st.hips){
            case "peplum"->{int n=Math.max(6,st.count);for(int row=st.rows>1?1:0;row>=0;row--)for(int i=0;i<n;i++){float a=-PI+(i+(row==1?1:.5f))*2*PI/n;hip.put(a,PI/n*1.10f,10.0f+row*1.4f,10.0f+len*(row==0?.62f:1),row==0?.20f:0,.55f,row==0);}}
            case "petals"->{int n=Math.max(5,st.count);for(int row=st.rows-1;row>=0;row--)for(int i=0;i<n;i++){float a=-PI+(i+(row%2==0?.5f:1f))*2*PI/n;float b=(float)Math.atan2(sin(a),cos(a));hip.put(b,PI/n*1.12f,10.0f+row*1.5f,10.0f+len*(row+1.6f)/(st.rows+.6f),.16f*(st.rows-1-row),1.7f,row==0);}}
            case "pannier"->{for(int k=-1;k<=1;k+=2)for(int row=st.rows-1;row>=0;row--){float a=10.0f+len*row/st.rows*.92f;hip.put(k*1.42f,.74f-.03f*row,a,a+len/st.rows*1.35f,.14f*(st.rows-1-row),.8f,row==st.rows-1);}
                for(int row=1;row>=0;row--)hip.put(0,.42f-.06f*row,10.0f+row*1.3f,12.2f+row*1.5f,.14f*(1-row),.9f,row==1);}
            case "split"->{for(int k=-1;k<=1;k+=2)for(int row=st.rows-1;row>=0;row--){float a=10.0f+len*row/st.rows*.95f;hip.put(k*.60f,.40f,a,a+len/st.rows*1.30f,.14f*(st.rows-1-row),.85f,row==st.rows-1);
                    float b=10.0f+len*.62f*row/st.rows;hip.put(k*1.48f,.42f,b,b+len*.62f/st.rows*1.32f,.14f*(st.rows-1-row)+.05f,.7f,row==st.rows-1);}}
            default->{int n=Math.max(4,st.count);for(int i=0;i<n;i++){float a=-2.30f+4.60f*(i+.5f)/n;for(int row=st.rows-1;row>=0;row--){float len2=len*(1-.16f*Math.abs(a)/2.3f),y=10.0f+len2*row/st.rows*.95f;hip.put(a,2.30f/n*.90f,y,y+len2/st.rows*1.32f,.14f*(st.rows-1-row),row==st.rows-1?1.0f:.45f,row==st.rows-1);}}}
        }
        if(!mail&&!st.hips.equals("peplum")&&!st.hips.equals("petals"))for(int row=2;row>=0;row--){float reach=bustle?1.75f:1.05f;hip.put(PI,.80f-.13f*row,10.0f+row*reach,11.5f+row*reach*1.12f,.13f*(2-row),.5f,row==2);}
        // The belt that carries it all.
        Shape belt=(u,v,p)->{float a=u*PI,dip=.75f*bell(a,.45f),y=9.35f+dip+1.05f*v,r=Math.max(at(w,a,y),Math.min(at(f,a,y),at(w,a,y)+.7f))+.34f+(mail?.05f:.10f)+.10f*sin(PI*v);p[0]=r*sin(a);p[1]=y;p[2]=-r*cos(a);};
        if(mail||leather){s.press(belt);s.strap((u,v,p)->belt.at(u,.5f,p),44,.46f);}else s.plate(belt,40,3,false,Smith.ENDS,.4f);
        s.emblem(s.spot(belt,0,.55f,.20f),.80f);
        for(int i=1;i<9;i++)if(!mail)s.rivet(s.spot(belt,-1+i*.25f-.125f+(i>4?0:0),.5f,.12f),.17f);
        deliver(s,made,"armor_hips",cloth);
        bind(list,s.limit);
        press(list,s.limit,0,p->(p.slot==5||p.slot==8||p.slot==2)&&!p.component.equals("stole"));
        // Knees and shins, seen when the skirt lifts.
        var k=new Smith();k.metal=metal;k.style=st;k.slot=12;k.inside(0,18,0,true);
        Shape knee=(u,v,p)->{float a=u*1.6f,b=1-u*u,y=16.3f+(v-.5f)*(1.2f+1.2f*b)+.9f,q=1.62f+.45f*b*sin(PI*v);p[0]=q*sin(a);p[1]=y;p[2]=-q*cos(a);};
        Shape shin=(u,v,p)->{float a=u*1.75f,y=17.9f+4.0f*v,q=1.58f-.22f*v+.22f*bell(a,.3f)+.18f*sin(PI*Math.min(1,v*1.3f));p[0]=q*sin(a);p[1]=y;p[2]=-q*cos(a);};
        Shape thigh=(u,v,p)->{float a=u*1.9f,y=12.6f+3.9f*v,q=1.95f-.25f*v;p[0]=q*sin(a);p[1]=y;p[2]=-q*cos(a);};
        // Under a closed narrow gown there is no room for them, and nobody would see them.
        String gown=l.source("skirt");if(gown!=null&&(Couturier.COLUMNS.contains(gown)&&!gown.equals("ermine")||Couturier.TROUSERS.contains(gown)))return;
        k.plate(thigh,12,5,false,Smith.BOTTOM,.6f,false,false);k.plate(shin,12,6,true,Smith.ALL,.7f,true,false);k.plate(knee,12,5,false,Smith.ALL,.6f,true,false);
        deliver(k,made,"armor_legs",List.of());
    }

    // ------------------------------------------------------------------ feet
    private static void feet(Look l,List<Part> list,List<Part> made,Gear.Piece metal){
        Style st=style(source(l,"shoes"));var s=new Smith();s.metal=metal;s.style=st;s.slot=12;s.inside(0,23,0,false);
        // Width and height of the shoe along its length.
        float z0=9,z1=-9;float[] wide=new float[40],high=new float[40];Arrays.fill(high,24);
        for(Part p:only(list,12))for(int j=0;j<p.mesh.v.length;j+=8){float x=p.mesh.v[j]*16,y=p.mesh.v[j+1]*16,z=p.mesh.v[j+2]*16;if(y<21)continue;z0=Math.min(z0,z);z1=Math.max(z1,z);int i=(int)((z+5)*4);if(i<0||i>=40)continue;wide[i]=Math.max(wide[i],Math.abs(x));high[i]=Math.min(high[i],y);}
        if(z1<z0){z0=-3.2f;z1=1.6f;}
        float front=z0,back=z1;boolean point=st.toe.equals("pointed")&&metal.kind()!=Gear.LEATHER;
        java.util.function.Function<Float,Float> w=z->{float a=1.15f;for(int i=-2;i<=2;i++){int k=(int)((z+5)*4)+i;if(k>=0&&k<40)a=Math.max(a,wide[k]);}return a;},h=z->{float a=22.9f;for(int i=-1;i<=1;i++){int k=(int)((z+5)*4)+i;if(k>=0&&k<40)a=Math.min(a,Math.max(21.3f,high[k]));}return a;};
        int n=6;float tip=front-(point?1.15f:.18f);
        for(int i=0;i<n;i++){
            float a=.55f+(tip-.55f)*i/n,b=.55f+(tip-.55f)*(i+1.35f)/n;boolean last=i==n-1;float end=last?tip:b;int m=i;
            Shape lame=(u,v,p)->{float z=a+(end-a)*v,in=Math.max(front+.35f,Math.min(back,z)),t=ease((z-tip)/(point?2.6f:1.0f)),f=u*1.75f,ww=(w.apply(in)+.20f+.02f*(n-m))*(.10f+.90f*(float)Math.sqrt(Math.max(0,t))),hh=(24.02f-h.apply(in)+.20f+.02f*(n-m))*(.22f+.78f*t);
                p[0]=ww*sin(f)*(Math.abs(f)>PI/2?.97f:1);p[1]=24.0f-Math.max(0,hh*cos(f))-(point&&last?.45f*v*v:0);p[2]=z;};
            s.plate(lame,12,3,last||m==0,last?0:Smith.BOTTOM,.35f,false,false);
        }
        Shape heel=(u,v,p)->{float a=PI+u*1.7f,y=24-(1-v)*3.0f,q=1.42f;p[0]=(w.apply(back-.4f)+.22f)*sin(a);p[1]=y;p[2]=.35f-(back+.02f-.35f+.18f)*cos(a);};
        s.plate(heel,12,4,false,Smith.TOP,.3f,false,false);
        String gown=l.source("skirt");float top=gown!=null&&(Couturier.COLUMNS.contains(gown)&&!gown.equals("ermine")||Couturier.TROUSERS.contains(gown))?Math.max(st.shaft,20.2f):st.shaft;s.inside(0,20,0,true);
        Shape shaft=(u,v,p)->{float a=u*PI,y=top+(21.9f-top)*v-.7f*bell(a,.5f)*(1-v),q=1.62f-.16f*v+.34f*(1-v)*(1-v)*(metal.kind()==Gear.LEATHER?.6f:1);p[0]=q*sin(a);p[1]=y;p[2]=-q*cos(a)*1.04f;};
        s.plate(shaft,18,6,true,Smith.ENDS,.6f,true,false);
        if(metal.kind()==Gear.LEATHER||metal.kind()==Gear.MAIL)for(int i=0;i<3;i++){float y=top+1.0f+i*1.7f;s.strap((u,v,p)->{shaft.at(u,(y-top)/(21.9f-top),p);p[0]*=1.05f;p[2]*=1.05f;},16,.20f);}
        s.emblem(s.spot(shaft,0,.16f,.3f),.42f);
        deliver(s,made,"armor_feet",List.of());
    }

    // ------------------------------------------------------------------ helmet
    private static final float CX=0,CY=-4.55f,CZ=.22f,SX=4.72f,UP=4.95f,DOWN=4.75f,SZ=4.66f,POW=3.3f;
    /** Half width of the skull at a height, as a share. */
    private static float level(float y){float t=(y-CY)/(y<CY?UP:DOWN);if(y<CY)return (float)Math.pow(Math.max(0,1-Math.pow(-t,POW)),1/POW);return 1-.10f*t*t*(t>1?1:1);}
    private static float round(float az){return 1/(float)Math.pow(Math.pow(Math.abs(sin(az))/SX,POW)+Math.pow(Math.abs(cos(az))/SZ,POW),1/POW);}
    private static void skull(float az,float y,float off,float[] p){float k=level(y),r=round(az)*k,up=y<CY?(float)Math.pow(Math.max(0,1-k),1):0;p[0]=CX+(r+off*(1-.5f*up))*sin(az);p[1]=y-off*up;p[2]=CZ-(r+off*(1-.5f*up))*cos(az);}
    /** Values between corner points, eased. */
    private static float line(float x,float... c){for(int i=2;i<c.length;i+=2)if(x<=c[i]){float t=ease((x-c[i-2])/(c[i]-c[i-2]));return c[i-1]+(c[i+1]-c[i-1])*t;}return c[c.length-1];}
    private static float wrap(float a){a%=2*PI;return a>PI?a-2*PI:a<-PI?a+2*PI:a;}
    private static void helmet(Look l,List<Part> list,List<Part> made,Gear.Piece metal){
        String from=source(l,"hair");Style st=style(from);var s=new Smith();s.metal=metal;s.style=st;s.slot=1;s.inside(CX,CY,CZ,false);
        // How the hair leaves the helmet: a knot stays outside behind an open nape, long hair flows out below the rim.
        float low=9,high=-99,far=0;boolean loose=false;int n=0;
        for(Part p:list)if(p.component.equals("hair")){loose|=p.slot==7;if(p.slot!=1)continue;for(int j=0;j<p.mesh.v.length;j+=8){float x=p.mesh.v[j]*16,y=p.mesh.v[j+1]*16,z=p.mesh.v[j+2]*16;if(z>5.4f&&Math.abs(x)<4&&y<0){low=Math.min(low,y);high=Math.max(high,y);far=Math.max(far,z);n++;}}}
        String neck=st.neck.equals("auto")?n>60&&far>6.0f?"knot":loose?"flow":"full":st.neck;
        float nape=neck.equals("knot")?Math.max(-8.2f,low-.5f):neck.equals("flow")?-3.1f:-1.1f;
        boolean leather=metal.kind()==Gear.LEATHER,mail=metal.kind()==Gear.MAIL;
        Edge rim=a->line(Math.abs(a),0,-6.0f,.30f,-6.45f,.70f,-6.25f,.90f,-2.3f,1.12f,-.55f,1.55f,-.75f,2.05f,Math.min(-1.0f,nape+(neck.equals("knot")?1.2f:.4f)),2.6f,nape,PI,nape-.15f);
        Shape shell=(u,v,p)->{float a=u*PI,end=rim.at(a),t=(float)Math.pow(v,.62f),y=CY-UP+.03f+(end-(CY-UP+.03f))*v*v*(1.7f-.7f*v);skull(a,y,.10f+(v>.86f&&Math.abs(a)>1.9f?.55f*ease((v-.86f)/.14f):0),p);};
        // Hair and headwear below the shell are pressed into it.
        tuck(list,rim);
        var steel=s.metal;
        if(mail){
            s.mail(shell,LINKS,0);
            s.metal=new Gear.Piece(Gear.IRON,-1,steel.glint(),steel.trim(),steel.metal());
            Shape cap=(u,v,p)->{float a=u*PI,y=CY-UP+(2.55f+.5f*bell(a,.5f))*v*v*(1.7f-.7f*v);skull(a,y,.30f,p);};
            s.plate(cap,36,9,true,Smith.BOTTOM,.5f,false,false);
        }else{
            s.flutes=6;s.plate(shell,60,16,metal.kind()==Gear.DIAMOND,Smith.BOTTOM,1.8f,true,false);s.flutes=0;
            // Chased plates over the temples and the back of the head.
            for(int k=-1;k<=1;k+=2){int m=k;Shape side=(u,v,p)->{float a=m*(1.72f+.62f*u),y=-7.9f+.35f*u*u+(Math.min(-2.5f,rim.at(a)-.9f)-(-7.9f+.35f*u*u))*v;skull(a,y,.26f,p);};s.plate(side,14,10,true,Smith.ALL,0,false,false);}
        }
        // A band over the brow, down to the cheeks.
        Shape brow=(u,v,p)->{float a=u*1.02f;skull(a,rim.at(a)-.95f+.95f*v,.28f+.12f*sin(PI*v),p);};
        if(!mail)s.plate(brow,26,3,false,Smith.ENDS,0,false,false);
        // Lames that guard the nape.
        if(neck.equals("full")||neck.equals("flow")&&!leather)for(int i=neck.equals("full")?2:1;i>=0;i--){
            float y0=(neck.equals("full")?-1.6f:-3.7f)+.75f*i,o=.30f+.34f*i;Shape tail=(u,v,p)->{float a=PI+u*(1.30f-.08f*o);skull(a,y0+1.05f*v,o+.55f*v,p);};
            s.plate(tail,20,2,false,Smith.BOTTOM|Smith.LEFT|Smith.RIGHT,0,true,false);}
        // The small opening that a wrapped sheet leaves on top.
        {Shape crown=(u,v,p)->{float r=.02f+1.73f*v,a=u*PI,k=r/round(a);p[0]=CX+r*sin(a);p[2]=CZ-r*cos(a);p[1]=CY-.09f-UP*(float)Math.pow(1-Math.pow(k,POW),1/POW);};s.plate(crown,24,4,false,0,0,false,false);}
        crest(s,st,shell,metal);
        // Discs over the temples hold the visor.
        for(int k=-1;k<=1;k+=2){float[] o=new float[3];skull(k*1.36f,-4.55f,mail?.35f:.42f,o);var t=s.spot(o,new float[]{k,0,-.1f},0);s.dome(s.raw(-1,false),t,0,0,.92f,.92f,.34f,leather||mail?BRASS:s.edge(),14,3);
            var keep=s.style;s.emblem(s.spot(t.o(),t.n(),.26f),.46f);}
        s.metal=steel;
        // The visor.
        s.hinge=true;visor(s,st,leather,mail);s.hinge=false;
        deliver(s,made,"armor_helmet",List.of());
    }
    private static void visor(Smith s,Style st,boolean leather,boolean mail){
        String cut=mail?"veil":leather&&!st.visor.equals("sallet")?"half":st.visor;
        float beak=switch(cut){case "beak"->1.55f;case "sallet"->1.0f;case "mask"->.75f;case "bars"->.55f;default->.35f;};
        // Forward swell of the plate at a height, strongest below the eyes.
        Edge deep=y->beak*(.35f+.65f*bell(y+2.5f,cut.equals("sallet")?2.6f:2.2f));
        interface Face{void put(float u,float y,float half,float off,float[] p);}
        Face face=(u,y,half,off,p)->{float a=u*half,k=bell(a,.42f);skull(a,y,.50f+off+deep.at(y)*k*.92f+.10f*(1-Math.abs(u)),p);};
        float side=1.17f;
        // The slit follows the eyes: it rises a little to the outside.
        Edge eye=a->-4.12f-.42f*Math.abs(a)*1.1f+.10f*bell(a,.14f);
        switch(cut){
            case "veil"->{
                Shape a=(u,v,p)->{float y=-3.4f+(3.9f+.8f*(1-Math.abs(u)))*v;face.put(u,y,1.12f,-.05f+.25f*v,p);};s.mail(a,LINKS,0);
                float[][] q=new float[25][3];for(int i=0;i<25;i++)a.at(i/12f-1,0,q[i]);s.cord(s.raw(-1,false),q,s.outward(q),null,.17f,false,BRASS,5);
                var m=s.metal;s.metal=new Gear.Piece(Gear.IRON,-1,m.glint(),m.trim(),m.metal());Shape nose=(u,v,p)->{float y=-6.4f+3.7f*v;face.put(u,y,.10f+.05f*v,.12f,p);};s.plate(nose,4,6,false,Smith.ALL,0,false,false);
                Shape ring=(u,v,p)->{face.put(u,-5.75f+.55f*v+.4f*Math.abs(u),1.15f,.02f,p);};s.plate(ring,22,2,false,Smith.ENDS,0,false,false);s.metal=m;return;}
            case "half"->{Shape a=(u,v,p)->{float t=-3.35f-.45f*Math.abs(u)-.55f*bell(u,.16f),y=t+(-.35f+.45f*(1-Math.abs(u))-t)*v;face.put(u,y,side,0,p);};s.plate(a,24,8,true,Smith.ALL,.6f,true,false);
                for(int i=-2;i<=2;i++)if(i!=0){var t=s.spot(a,i*.16f,.55f,.06f);s.dome(s.raw(-1,false),t,0,0,.10f,.34f,.03f,VOID,8,1);}return;}
            case "sallet"->{
                Shape a=(u,v,p)->{float y0=-6.55f-.2f*bell(u,.4f),y=y0+(eye.at(u*side)-.42f-y0)*v;face.put(u,y,side,.10f*v,p);};s.plate(a,26,5,true,Smith.ALL,.5f,true,false);
                Shape b=(u,v,p)->{float y0=eye.at(u*side)+.20f,y=y0+(-1.15f+1.0f*(1-u*u)-y0)*v;face.put(u,y,side,0,p);};s.plate(b,26,6,true,Smith.ALL,.8f,true,false);breaths(s,b,.55f,2);return;}
            case "bars"->{
                Shape a=(u,v,p)->{float y0=-6.55f,y=y0+(-5.25f-.3f*Math.abs(u)-y0)*v;face.put(u,y,side,0,p);};s.plate(a,26,3,false,Smith.ALL,.4f,true,false);
                Shape b=(u,v,p)->{float y0=-1.75f-.5f*Math.abs(u),y=y0+(-.15f-y0)*v;face.put(u,y,side,0,p);};s.plate(b,26,4,true,Smith.ALL,.6f,true,false);
                Raw r=s.edges();for(int i=-4;i<=4;i++){float u=i*.17f;float[][] q=new float[9][3];for(int j=0;j<9;j++)face.put(u,-5.45f+3.6f*j/8,side,.05f,q[j]);s.cord(r,q,s.outward(q),null,.15f,false,s.edge(),6);}return;}
            default->{
                Shape a=(u,v,p)->{float y0=-6.75f-.75f*bell(u,.22f)*(cut.equals("mask")?1:.2f),y=y0+(eye.at(u*side)-.40f-y0)*v;face.put(u,y,side,0,p);};s.plate(a,28,5,cut.equals("mask"),Smith.ALL,.4f,true,false);
                Shape b=(u,v,p)->{float y0=eye.at(u*side)+.22f,y=y0+(-.75f+.85f*(1-u*u)-y0)*v;face.put(u,y,side,.02f,p);};s.plate(b,28,10,true,Smith.ALL,.9f,true,false);
                breaths(s,b,cut.equals("beak")?.48f:.60f,cut.equals("beak")?3:2);
                // A bridge over the nose and the outer corners keep the halves in one piece.
                for(float u:new float[]{0,-.93f,.93f}){Shape c=(x,v,p)->{float y=eye.at(u*side)-.62f+1.05f*v;face.put(u+x*(u==0?.045f:.06f),y,side,.10f,p);};s.plate(c,3,3,false,0,0,false,false);}
            }
        }
    }
    /** Rows of small dark openings on both cheeks. */
    private static void breaths(Smith s,Shape b,float v,int rows){
        for(int k=-1;k<=1;k+=2)for(int j=0;j<rows;j++)for(int i=0;i<4;i++){var t=s.spot(b,k*(.20f+.095f*i),v+.13f*j+.02f*i,s.metal.kind()==Gear.DIAMOND?.42f:.20f);s.dome(s.raw(-1,false),t,0,0,.09f,.26f,.03f,VOID,8,1);}
    }
    private static final float[][] PLUME={{.25f,-9.3f,.7f},{.65f,-12.3f,1.0f},{1.05f,-14.0f,3.0f},{1.45f,-13.4f,5.6f},{1.75f,-11.2f,7.3f},{1.8f,-8.9f,7.7f},{1.6f,-7.6f,7.0f}};
    /** One ostrich feather of a plume: it rises from the socket, arches back over the skull and curls in at the tip. */
    private static void feather(Raw r,int i){
        float side=(i-2)*.5f,size=1-.13f*Math.abs(i-2)-(i%2==1?.06f:0);int nv=26,nu=6;float[][] q=new float[nv+1][3];
        for(int j=0;j<=nv;j++){float t=(float)j/nv*(PLUME.length-1);int k=Math.min(PLUME.length-2,(int)t);t-=k;
            for(int c=0;c<3;c++){float a=PLUME[Math.max(0,k-1)][c],b=PLUME[k][c],d=PLUME[k+1][c],e=PLUME[Math.min(PLUME.length-1,k+2)][c];
                q[j][c]=.5f*(2*b+(d-a)*t+(2*a-5*b+4*d-e)*t*t+(3*b-a-3*d+e)*t*t*t);}
            q[j][0]*=side;q[j][1]=-9.3f+(q[j][1]+9.3f)*size;q[j][2]=.7f+(q[j][2]-.7f)*size;}
        int at=r.n;
        for(int j=0;j<=nv;j++){
            float[] a=q[Math.max(0,j-1)],b=q[Math.min(nv,j+1)];float dy=b[1]-a[1],dz=b[2]-a[2],l=1/(float)Math.sqrt(dy*dy+dz*dz+1e-9f),ny=-dz*l,nz=dy*l;
            float t=(float)j/nv,w=(.22f+1.0f*(float)Math.pow(sin(PI*Math.min(1,.06f+.88f*t)),.7f))*size;
            for(int k=0;k<=nu;k++){float u=2f*k/nu-1,drop=.75f*w*u*u,wave=.09f*sin(j*1.9f+k*1.3f+i*2)*Math.abs(u);
                r.point(q[j][0]+u*w*.85f,q[j][1]-ny*(drop+wave),q[j][2]-nz*(drop+wave),place(FEATHER,.5f+.5f*u,1-t),u*.6f,ny*.8f,nz*.8f);}
        }
        Smith.weave(r,at,nu,nv);
    }
    private static void crest(Smith s,Style st,Shape shell,Gear.Piece metal){
        boolean soft=metal.kind()==Gear.LEATHER,mail=metal.kind()==Gear.MAIL;int e=soft||mail?BRASS:s.edge();
        // Along the middle of the skull, from the brow to the back.
        java.util.function.BiFunction<Float,Float,float[]> over=(t,h)->{float a=-1.0f+2.75f*t,c=cos(a),d=sin(a),q=.10f+h+1/(float)Math.pow(Math.pow(Math.abs(d)/SZ,POW)+Math.pow(Math.max(0,c)/UP,POW),1/POW);return new float[]{0,CY-q*c,CZ+q*d};};
        int ridge=soft?6:14;
        {float[][] p=new float[ridge*2+1][],n=new float[ridge*2+1][];float[] w=new float[p.length];for(int i=0;i<p.length;i++){p[i]=over.apply(i/(float)(p.length-1),.16f);n[i]=new float[]{1,0,0};w[i]=.12f+.13f*sin(PI*i/(p.length-1));}s.cord(s.edges(),p,n,w,0,false,s.edge(),6);}
        float[] o=new float[3];skull(0,-6.75f,.62f,o);var front=s.spot(o,new float[]{0,-.25f,-.97f},0);
        switch(st.crest){
            case "plume"->{Raw r=s.raw(st.accent,false);for(int i=0;i<5;i++)feather(r,i);
                var t=s.spot(new float[]{0,-9.75f,1.3f},new float[]{0,-1,0},0);s.dome(s.raw(-1,false),t,0,0,.62f,.62f,.75f,e,10,3);s.emblem(front,.55f);}
            case "wings"->{for(int k=-1;k<=1;k+=2){float[] q=new float[3];skull(k*1.25f,-5.6f,.45f,q);var t=s.spot(q,new float[]{k*.95f,-.12f,-.25f},.05f);
                    for(int i=0;i<5;i++){float b=k*(-.72f-.34f*i);s.petal(i%2==0||soft?s.raw():s.raw(-1,false),t,0,0,b,4.6f-.62f*i,.52f,.75f-.08f*i,-.65f,i%2==0?s.main(false):e,.55f);}}
                s.emblem(front,.6f);}
            case "rays"->{for(int i=-4;i<=4;i++){float a=i*.20f;skull(a,-7.0f,.45f,o);var t=s.spot(o.clone(),new float[]{sin(a)*.9f,-.35f,-cos(a)},0);s.spike(s.raw(-1,false),t,0,0,a*.55f,0,3.4f-.42f*Math.abs(i)-(i%2==0?0:.8f),.24f,.26f,e);}s.emblem(front,.66f);}
            case "petals"->{for(int row=0;row<2;row++)for(int i=-3;i<=3;i++){float a=(i+(row==1?.5f:0))*.26f;if(row==1&&i==3)continue;skull(a,-6.7f-.3f*row,.42f+.2f*(1-row),o);var t=s.spot(o.clone(),new float[]{sin(a),-.30f,-cos(a)},0);s.petal(row==0?s.raw():s.raw(st.accent,false),t,0,0,a*.6f,(row==0?2.0f:2.7f)-.16f*Math.abs(i),.50f,.42f,.28f,row==0?s.main(false):ENAMEL,.7f);}s.emblem(front,.5f);}
            case "crescent"->{float[][] p=new float[17][],n=new float[17][];float[] w=new float[17];for(int i=0;i<17;i++){float a=-1.25f+2.5f*i/16;p[i]=front.at(3.0f*sin(a),-.4f-2.6f*(1-cos(a))*1.05f+.2f,.20f-.55f*(1-cos(a)));n[i]=front.n();w[i]=.05f+.30f*sin(PI*i/16f);}s.cord(s.raw(-1,false),p,n,w,0,false,e,8);s.emblem(front,.62f);}
            case "horns"->{for(int k=-1;k<=1;k+=2){float[][] p=new float[13][],n=new float[13][];float[] w=new float[13];for(int i=0;i<13;i++){float t=i/12f;p[i]=new float[]{k*(3.6f+1.5f*sin(PI*.7f*t)),-7.7f-2.9f*t*t-.4f*t,-1.6f+3.6f*t-1.2f*t*t};n[i]=new float[]{0,0,1};w[i]=.62f*(1-t)*(1-.25f*t)+.03f;}s.cord(s.raw(),p,n,w,0,false,s.main(false),9);
                    var t=s.spot(p[0],new float[]{k*.7f,-.7f,-.1f},-.1f);s.dome(s.raw(-1,false),t,0,0,.85f,.85f,.4f,e,12,2);}s.emblem(front,.6f);}
            case "coronet"->{for(int i=0;i<14;i++){float a=-PI+(i+.5f)*PI/7;if(Math.abs(a)>2.7f)continue;skull(a,-7.35f,.32f,o);var t=s.spot(o.clone(),new float[]{sin(a),-.15f,-cos(a)},0);float h=i%2==0?1.75f:1.15f;s.petal(s.raw(-1,false),t,0,0,0,h,.36f,.10f,-.05f,e,.8f);s.dome(s.raw(st.accent,false),t,0,-h*.35f,.17f,.22f,.32f,ENAMEL,6,2);}
                float[][] p=new float[41][3],n;for(int i=0;i<41;i++)skull(-2.75f+5.5f*i/40,-7.35f,.36f,p[i]);n=s.outward(p);s.cord(s.raw(-1,false),p,n,null,.20f,false,e,6);s.emblem(front,.5f);}
            case "frost"->{for(int i=-3;i<=3;i++){float a=i*.27f;skull(a,-7.3f,.35f,o);var t=s.spot(o.clone(),new float[]{sin(a),-.4f,-cos(a)},0);s.spike(s.raw(metal.kind()==Gear.DIAMOND?-1:st.accent,false),t,0,0,a*.8f+.10f*(i%2),0,2.9f-.38f*Math.abs(i),.34f,.40f,metal.kind()==Gear.DIAMOND?CRYSTAL:ENAMEL);}s.emblem(front,.62f);}
            case "fan"->{for(int i=-5;i<=5;i++){float a=i*.27f;var t=s.spot(new float[]{0,-8.6f,1.2f},new float[]{0,0,-1},0);s.petal(i%2==0?s.raw():s.raw(st.accent,false),t,0,0,a,4.1f-.16f*Math.abs(i),.46f,.12f,0,i%2==0?s.main(false):ENAMEL,.6f);}s.emblem(front,.6f);}
            default->{// A comb of metal that is highest over the crown.
                Shape fin=(u,v,p)->{float h=.1f+(1.35f*sin(PI*(u+1)/2)+.1f)*(1-v);var q=over.apply((u+1)/2,h);p[0]=.12f*(1-v)*0+.10f*v;p[1]=q[1];p[2]=q[2];};
                for(int k=-1;k<=1;k+=2){int kk=k;s.inside(-k*50,CY,CZ,false);s.plate((u,v,p)->{fin.at(u,v,p);p[0]*=kk;},22,3,false,k>0?Smith.TOP:0,0,false,false);}s.inside(CX,CY,CZ,false);s.emblem(front,.6f);}
        }
    }
    /** How far out a point of the head lies, 1 on the shell. */
    private static float gauge(float x,float y,float z){
        double a=Math.pow(Math.abs(x-CX)/SX,POW)+Math.pow(Math.abs(z-CZ)/SZ,POW);
        if(y<CY)return (float)Math.pow(a+Math.pow((CY-y)/UP,POW),1/POW);
        return (float)Math.pow(a,1/POW)/level(Math.min(0,y));
    }
    private static void tuck(List<Part> list,Edge rim){
        var gone=List.of("headwear","veil","earrings");
        for(int k=list.size()-1;k>=0;k--){
            Part p=list.get(k);
            if(p.slot!=0&&p.slot!=1&&p.slot!=6&&p.slot!=7&&p.slot!=Couture.HOOD)continue;
            if(gone.contains(p.component)||p.slot==Couture.HOOD){list.remove(k);continue;}
            boolean skin=p.slot==0;if(!skin&&!p.component.equals("hair"))continue;
            Mesh r=p.mesh.retile(1);boolean any=false;
            for(int j=0;j<r.v.length;j+=8){
                float x=r.v[j]*16,y=r.v[j+1]*16,z=r.v[j+2]*16,g=gauge(x,y,z),a=wrap((float)Math.atan2(x-CX,-(z-CZ))),end=rim.at(a),below=y-end;
                // Locks before the face are drawn back to the forehead, so nothing stands in the way of the visor.
                boolean face=Math.abs(a)<.95f;float most=face&&below>0?.985f+.008f*Math.min(4,below):.955f+(below>0?.16f*below:0);
                if(face&&below>3.6f)most+=(below-3.6f)*.25f;
                if(skin){if(y>-5.9f||below>.2f)continue;most=.93f;}
                if(g<=most)continue;
                float q=most/g;if(y>=CY){r.v[j]=(CX+(x-CX)*q)/16;r.v[j+2]=(CZ+(z-CZ)*q)/16;}else{r.v[j]=(CX+(x-CX)*q)/16;r.v[j+1]=(CY+(y-CY)*q)/16;r.v[j+2]=(CZ+(z-CZ)*q)/16;}
                any=true;
            }
            if(any){Part q=new Part(p,r,p.cloth,true,p.slot);q.component=p.component;if(p.shut!=null){q.shut=p.shut.retile(1);q.shutCloth=p.shutCloth;for(int j=0;j<r.v.length&&j<q.shut.v.length;j+=8)for(int c=0;c<3;c++)q.shut.v[j+c]=r.v[j+c];}list.set(k,q);}
        }
    }

    /** Capes and wraps lie over the armor. */
    private static void cloaks(List<Part> list,List<Part> made){
        var plates=new ArrayList<Part>();for(Part p:made)if(p.slot==2||p.slot==3||p.slot==4)plates.add(p);
        if(plates.isEmpty())return;
        Fit.Field f=null;
        for(int k=0;k<list.size();k++){
            Part p=list.get(k);if(!p.component.equals("stole")||p.slot!=2&&p.slot!=9)continue;
            if(f==null){f=field();for(Part a:plates)for(int j=0;j<a.mesh.v.length;j+=8){float x=a.mesh.v[j]*16,y=a.mesh.v[j+1]*16,z=a.mesh.v[j+2]*16;f.most(x,y,z,(float)Math.sqrt(x*x+z*z)+.25f);}f.grow(2);f.soften(2);}
            Mesh r=p.mesh.retile(1);
            for(int j=0;j<r.v.length;j+=8){float x=r.v[j]*16,y=r.v[j+1]*16,z=r.v[j+2]*16,d=(float)Math.sqrt(x*x+z*z),need=f.at(f.turn(x,z),y);if(d<.5f||d>=need||d<need-3.4f||y>9)continue;r.v[j]*=need/d;r.v[j+2]*=need/d;}
            Part q=new Part(p,r,p.cloth,p.on==0&&p.off==0,p.slot);q.component=p.component;list.set(k,q);
        }
    }
}
