package dev.finestfashion;

import java.io.*;
import java.lang.ref.SoftReference;
import java.util.*;
import com.mojang.blaze3d.platform.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;

/**
 * Recoloured cloth. Only the dyed tiles of an atlas are painted again, onto pages that all figures share,
 * so twenty different gowns do not need twenty copies of a whole atlas.
 */
final class Dye {
    private Dye(){}
    static final int PAGE=2048,CELL=256,SIDE=PAGE/CELL,PAGES=10;
    /** Colors of one cloth. light: -1 unless hair has its own highlights. extra: eyes, lips and skin of a portrait, or -1. */
    record Key(String image,int cloth,int color,int light,int eyes,int lips,int skin,int mood){}
    static final class Slot {
        final Key key;final Page page;final int x,y,n;
        /** Finished pixels of every level until they are on the graphics card. */
        volatile int[][] pixels;boolean there;long used;
        Slot(Key key,Page page,int x,int y,int n){this.key=key;this.page=page;this.x=x;this.y=y;this.n=n;}
    }
    /** Eight by eight cells. */
    static final class Page extends AbstractTexture {
        final Atelier.Sheet sheet;final Slot[] cells=new Slot[SIDE*SIDE];boolean hung;
        Page(int number){
            sheet=new Atelier.Sheet(new ResourceLocation("finest_fashion","dye/"+number),".");sheet.own=true;
        }
        /** Also called when resources are reloaded. Everything on the page is painted again. */
        @Override public void m_6704_(ResourceManager from){
            TextureUtil.prepareImage(m_117963_(),Weave.LEVELS,PAGE,PAGE);m_117966_();Weave.Cloth.filter(Weave.LEVELS);
            synchronized(Dye.class){
                boolean lost=false;
                for(Slot s:cells)if(s!=null&&s.there){s.there=false;lost=true;}
                if(lost)Composer.forget();
            }
        }
        @Override public void m_117960_(boolean blur,boolean mipmap){m_117966_();}
    }
    private static final List<Page> pages=new ArrayList<>();
    private static final Map<Key,Slot> slots=new HashMap<>();

    /** A place for one dyed cloth. Paints it if nobody wears it yet. May run on any thread. */
    static Slot get(Key key,Catalog.Cloth cloth,boolean sheer){
        Slot s;
        synchronized(Dye.class){
            s=slots.get(key);
            if(s!=null&&(s.pixels!=null||s.there)){s.used=System.nanoTime();return s;}
        }
        int[][] painted=paint(key,cloth,sheer);int n=(int)Math.sqrt(painted[0].length)>CELL?2:1;
        synchronized(Dye.class){
            if(s==null)s=slots.get(key);
            if(s==null){s=place(key,n);if(s==null)return null;slots.put(key,s);}
            for(int j=0;j<n;j++)for(int i=0;i<n;i++)s.page.sheet.cloth[(s.y+j)*SIDE+s.x+i]=(byte)Math.max(0,Atelier.CLOTHS.indexOf(cloth.fabric()));
            s.pixels=painted;s.used=System.nanoTime();
            return s;
        }
    }
    private static Slot place(Key key,int n){
        for(int round=0;round<2;round++){
            for(Page p:pages)for(int y=0;y+n<=SIDE;y+=n)for(int x=0;x+n<=SIDE;x+=n){
                boolean free=true;
                for(int k=0;k<n*n;k++)free&=p.cells[(y+k/n)*SIDE+x+k%n]==null;
                if(free){Slot s=new Slot(key,p,x,y,n);for(int k=0;k<n*n;k++)p.cells[(y+k/n)*SIDE+x+k%n]=s;return s;}
            }
            if(pages.size()<PAGES){pages.add(new Page(pages.size()));continue;}
            // The cloths nobody has worn for the longest time make room.
            long old=System.nanoTime()-20_000_000_000L;boolean any=false;
            var list=slots.values().stream().filter(s->s.used<old).sorted(Comparator.comparingLong(s->s.used)).limit(48).toList();
            for(Slot s:list){remove(s);any=true;}
            if(any)Composer.forget();else return null;
        }
        return place(key,n,true);
    }
    private static Slot place(Key key,int n,boolean last){
        for(Page p:pages)for(int y=0;y+n<=SIDE;y+=n)for(int x=0;x+n<=SIDE;x+=n){
            boolean free=true;for(int k=0;k<n*n;k++)free&=p.cells[(y+k/n)*SIDE+x+k%n]==null;
            if(free){Slot s=new Slot(key,p,x,y,n);for(int k=0;k<n*n;k++)p.cells[(y+k/n)*SIDE+x+k%n]=s;return s;}
        }
        return null;
    }
    private static void remove(Slot s){slots.remove(s.key);for(int i=0;i<s.page.cells.length;i++)if(s.page.cells[i]==s)s.page.cells[i]=null;}
    /** Gives every page back when a world is left. Render thread only. */
    static synchronized void clear(){
        for(Page p:pages)if(p.hung)Minecraft.m_91087_().m_91097_().m_118513_(p.sheet.image);
        pages.clear();slots.clear();
    }
    static void touch(Collection<Slot> list){long now=System.nanoTime();for(Slot s:list)s.used=now;}
    /** Brings finished cloths to the graphics card. Render thread only. */
    static void send(Collection<Slot> list){send(list,Integer.MAX_VALUE);}
    /** most: how many cloths may go in this frame. Whether all of them are there. */
    static boolean send(Collection<Slot> list,int most){
        for(Slot s:list){
            int[][] all=s.pixels;
            if(all==null)continue;
            if(most--<=0)return false;
            if(!s.page.hung){s.page.hung=true;Minecraft.m_91087_().m_91097_().m_118495_(s.page.sheet.image,s.page);}
            s.page.m_117966_();
            for(int l=0;l<all.length;l++){
                int w=(int)Math.sqrt(all[l].length);Weave.upload(l,s.x*CELL>>l,s.y*CELL>>l,w,w,all[l]);
            }
            Weave.Cloth.filter(Weave.LEVELS);
            s.there=true;s.pixels=null;
        }
        return true;
    }

    // ------------------------------------------------------------------ painting
    private record Picture(String path,int width,int height,int[] pixels){}
    private static SoftReference<Picture> last=new SoftReference<>(null),before=new SoftReference<>(null);
    static synchronized int[] tile(String path,int cloth){
        Picture p=last.get();
        if(p==null||!p.path.equals(path)){
            Picture q=before.get();before=last;
            if(q!=null&&q.path.equals(path))p=q;
            else try(InputStream in=Dye.class.getResourceAsStream("/assets/finest_fashion/"+path);NativeImage image=NativeImage.m_85058_(in)){
                int w=image.m_84982_(),h=image.m_85084_();int[] a=new int[w*h];
                for(int y=0,i=0;y<h;y++)for(int x=0;x<w;x++)a[i++]=image.m_84985_(x,y);
                p=new Picture(path,w,h,a);
            }catch(IOException e){throw new UncheckedIOException(e);}
            last=new SoftReference<>(p);
        }
        if(cloth==Catalog.WHOLE)return resize(p.pixels,p.width,p.height,Math.min(CELL*2,p.width));
        int s=p.width/4,x0,y0;
        if(cloth>=100){int t=(cloth-100)/4,q=(cloth-100)%4;s/=2;x0=t%4*s*2+q%2*s;y0=t/4*s*2+q/2*s;}else{x0=cloth%4*s;y0=cloth/4*s;}
        int[] r=new int[s*s];
        for(int y=0;y<s;y++)System.arraycopy(p.pixels,(y0+y)*p.width+x0,r,y*s,s);
        return r;
    }
    private static int[][] paint(Key k,Catalog.Cloth cloth,boolean sheer){
        int[] a=tile(k.image,k.cloth);
        if(k.eyes>=0||k.lips>=0||k.skin>=0||k.mood>0)a=Face.paint(a,k,cloth);
        else recolor(a,cloth.color(),k.color,k.light,cloth.light(),cloth.fabric());
        int w=(int)Math.sqrt(a.length);
        // Cells are 256 or 512 pixels. Smaller atlases keep their own resolution only if they fit exactly.
        if(w!=CELL&&w!=CELL*2){a=resize(a,w,w,w<=CELL?CELL:CELL*2);w=(int)Math.sqrt(a.length);}
        return Weave.smaller(a,w,w,Weave.LEVELS,sheer?1:0,1);
    }
    static int[] resize(int[] a,int w,int h,int to){
        int[] b=new int[to*to];
        for(int y=0;y<to;y++)for(int x=0;x<to;x++){
            float u=Math.max(0,(x+.5f)*w/to-.5f),v=Math.max(0,(y+.5f)*h/to-.5f);int i=(int)u,j=(int)v,i1=Math.min(w-1,i+1),j1=Math.min(h-1,j+1);u-=i;v-=j;int c=0;
            for(int k=0;k<32;k+=8){
                float p=(a[j*w+i]>>>k&255)*(1-u)+(a[j*w+i1]>>>k&255)*u,q=(a[j1*w+i]>>>k&255)*(1-u)+(a[j1*w+i1]>>>k&255)*u;
                c|=(int)(p*(1-v)+q*v+.5f)<<k;}
            b[y*to+x]=c;
        }
        return b;
    }
    /** Perceived lightness and two color axes (Oklab), so a dyed fold keeps the depth it was painted with. */
    static void lab(int rgb,float[] o){
        float r=LINEAR[rgb>>16&255],g=LINEAR[rgb>>8&255],b=LINEAR[rgb&255];
        float l=(float)Math.cbrt(.4122214708f*r+.5363325363f*g+.0514459929f*b),m=(float)Math.cbrt(.2119034982f*r+.6806995451f*g+.1073969566f*b),s=(float)Math.cbrt(.0883024619f*r+.2817188376f*g+.6299787005f*b);
        o[0]=.2104542553f*l+.7936177850f*m-.0040720468f*s;o[1]=1.9779984951f*l-2.4285922050f*m+.4505937099f*s;o[2]=.0259040371f*l+.7827717662f*m-.8086757660f*s;
    }
    private static final float[] LINEAR=new float[256];private static final byte[] GAMMA=new byte[4097];
    static{
        for(int i=0;i<256;i++){float c=i/255f;LINEAR[i]=c<=.04045f?c/12.92f:(float)Math.pow((c+.055)/1.055,2.4);}
        for(int i=0;i<=4096;i++){double c=i/4096.;GAMMA[i]=(byte)(int)(255*(c<=.0031308?12.92*c:1.055*Math.pow(c,1/2.4)-.055)+.5);}
    }
    private static int gamma(float v){return GAMMA[(int)(Math.max(0,Math.min(1,v))*4096+.5f)]&255;}
    static int rgb(float L,float a,float b){
        float l=L+.3963377774f*a+.2158037573f*b,m=L-.1055613458f*a-.0638541728f*b,s=L-.0894841775f*a-1.2914855480f*b;l*=l*l;m*=m*m;s*=s*s;
        return gamma(4.0767416621f*l-3.3077115913f*m+.2309699292f*s)<<16|gamma(-1.2684380046f*l+2.6097574011f*m-.3413193965f*s)<<8|gamma(-.0041960863f*l-.7034186147f*m+1.7076147010f*s);
    }
    static float smooth(float a,float b,float x){x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x);}
    /** Pictures of the game keep red in the lowest byte. */
    static int swap(int c){return c&0xff00ff00|(c&255)<<16|c>>16&255;}
    /**
     * Moves a cloth from its own color to another. Folds, weave and gloss stay. Embroidery in another color stays too.
     * Hair can have highlights of their own.
     */
    static void recolor(int[] a,int from,int to,int light,int fromLight,char fabric){
        float[] f=new float[3],t=new float[3],h=new float[3],g=new float[3],c=new float[3];
        lab(from,f);lab(to,t);lab(fromLight,g);if(light>=0)lab(light,h);
        boolean hair=fabric=='h';
        // Dark cloth turned light would show its folds too strongly, and the other way round too weakly.
        float power=t[0]>f[0]?1-.55f*Math.min(1,(t[0]-f[0])/.55f):1+.25f*Math.min(1,(f[0]-t[0])/.6f);
        int lastIn=0,lastOut=0;boolean any=false;
        for(int i=0;i<a.length;i++){
            int p=a[i];
            if(any&&p==lastIn){a[i]=lastOut;continue;}
            lab(swap(p)&0xffffff,c);
            float r=c[0]/Math.max(.02f,f[0]),L=t[0]*(float)Math.pow(r,power),shade=(float)Math.sqrt(Math.min(1.4f,r));
            if(L>t[0])L=t[0]+(L-t[0])*Math.min(1,(1-t[0])/Math.max(.05f,t[0]*((float)Math.pow(Math.max(1.02f,1/Math.max(.02f,f[0])),power)-1)));
            float x=t[1]*shade,y=t[2]*shade,w=1;
            if(!hair){
                float dx=c[1]-f[1]*shade,dy=c[2]-f[2]*shade;w=1-smooth(.055f,.115f,(float)Math.sqrt(dx*dx+dy*dy));
            }else if(light>=0){
                float k=smooth(f[0]-.02f,Math.max(f[0]+.06f,g[0]),c[0]);
                L+=(h[0]*(.94f+.06f*r)-L)*k;x+=(h[1]-x)*k;y+=(h[2]-y)*k;
            }
            int q=rgb(c[0]+(Math.min(1,L)-c[0])*w,c[1]+(x-c[1])*w,c[2]+(y-c[2])*w);
            lastIn=p;any=true;a[i]=lastOut=p&0xff000000|swap(q)&0xffffff;
        }
    }
}
