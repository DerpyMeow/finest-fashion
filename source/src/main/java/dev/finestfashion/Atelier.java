package dev.finestfashion;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;

/**
 * The Atelier finish: one capture per frame, filtered textures, contact shadows and fabric lighting.
 * Turned off, the mod draws exactly as before.
 */
final class Atelier {
    private Atelier(){}
    /** The previous drawing path stays available for comparison and as a fallback. */
    static boolean on=!Boolean.getBoolean("finest_fashion.classic");

    /** Fabrics the lighting tells apart. The letters are used in surfaces.txt and in the shader by position. */
    static final String CLOTHS=".svthmpgkfuolc";
    static final int SKIN=8,FACE=9,FUR=10,SHEER=11;

    /** One texture image: its two render types and the fabric in each of its 64 cells. */
    static final class Sheet {
        final ResourceLocation image;
        final byte[] cloth=new byte[64];
        /** Quarter tiles that are drawn as sheer cloth and keep their alpha. */
        int sheer;
        final RenderType solid,glass;
        RenderType wovenSolid,wovenGlass;
        /** The picture is painted while the game runs, there is no file behind it. */
        boolean own;
        /** When it was last drawn, and how much room it takes on the graphics card. */
        long used;int room;
        Sheet(ResourceLocation image,String letters){
            this.image=image;
            int side=letters.length()==64?8:letters.length()==16?4:1;
            for(int i=0;i<64;i++)cloth[i]=(byte)Math.max(0,CLOTHS.indexOf(letters.charAt((i/8*side/8)*side+i%8*side/8)));
            solid=RenderType.m_110458_(image);glass=RenderType.m_110473_(image);
            sheets.put(solid,this);sheets.put(glass,this);
        }
        int cloth(float u,float v){return cloth[cell(v)*8+cell(u)];}
        static int cell(float a){return Math.min(7,Math.max(0,(int)(a*8)));}
        /** Remember which tiles a sheer panel uses, before the texture is loaded. */
        void sheer(FinestFashion.Mesh m){
            for(int j=3;j<m.v.length;j+=8)sheer|=1<<(cell(m.v[j+1])/2*4+cell(m.v[j])/2);
        }
    }
    /** A sheet of sheer cloth only. Its lace blends, so the filter must keep every shade of its alpha. */
    static RenderType veil(String path){Sheet s=sheet(path,"o");s.sheer=0xffff;return s.glass;}
    static final Map<RenderType,Sheet> sheets=new IdentityHashMap<>();
    private static final Map<String,Sheet> images=new HashMap<>();
    static Sheet sheet(String path,String letters){return images.computeIfAbsent(path,p->new Sheet(new ResourceLocation("finest_fashion",p),letters));}
    static void turn(boolean value){on=value;if(!value)Weave.plain();}

    private static Map<String,String> table;
    /** The fabric letters of a catalog outfit, written by the packager. */
    static String letters(String id){
        if(table==null){
            table=new HashMap<>();
            try(var s=Atelier.class.getResourceAsStream(Wardrobe.DIR+"surfaces.txt")){
                if(s!=null)new String(s.readAllBytes(),StandardCharsets.US_ASCII).lines().filter(l->l.length()>65)
                    .forEach(l->table.put(l.substring(65),l.substring(0,64)));
            }catch(IOException e){throw new UncheckedIOException(e);}
        }
        return table.getOrDefault(id,".");
    }
}
