package dev.finestfashion;

import java.util.*;
import java.util.concurrent.*;
import net.minecraft.client.renderer.RenderType;
import dev.finestfashion.FinestFashion.*;
import dev.finestfashion.Wardrobe.Part;

/**
 * Builds a changed look from the panels of any outfits. The work happens beside the game, once per look.
 * Its result is an ordinary Wardrobe, so everything that can wear a preset can wear it.
 */
final class Composer {
    private Composer(){}
    static final class Made {
        final Wardrobe wardrobe;final Set<Dye.Slot> dyes;
        /** The pictures its cloth is cut from. */
        final List<Atelier.Sheet> sheets;
        Made(Wardrobe w,Set<Dye.Slot> d){
            wardrobe=w;dyes=d;var all=new LinkedHashSet<Atelier.Sheet>();
            if(w!=null){for(Part[] list:new Part[][]{w.parts,w.purse,w.parasol})if(list!=null)for(Part p:list)all.add(Atelier.sheets.get(p.cloth));all.add(Atelier.sheets.get(w.stoleCloth));}
            all.removeIf(s->s==null||s.own);sheets=List.copyOf(all);
        }
        /** Reads the pictures that are not on the graphics card yet. */
        Made ready(){
            if(!Loom.filtered())return this;var all=new ArrayList<Future<?>>();int n=0;
            for(var s:sheets)if(!Weave.hangs(s)&&n++<Weave.AHEAD&&!Weave.rises(s)){if(readers==null)Weave.prepare(s);else all.add(readers.submit(()->Weave.prepare(s)));}
            for(var f:all)try{f.get();}catch(ExecutionException e){/* It is read again, and any trouble told, when it is hung. */}catch(InterruptedException e){Thread.currentThread().interrupt();return this;}
            return this;
        }
        /** Works out beside the game what the first picture of these clothes needs. Left to that picture, it held it up by twenty to a hundred milliseconds. */
        Made pressed(){
            Wardrobe w=wardrobe;if(w==null)return this;
            for(Part[] list:new Part[][]{w.parts,w.purse,w.parasol})if(list!=null)for(Part p:list){
                var s=Atelier.sheets.get(p.cloth);Loom.prepare(p.mesh,s);Loom.prepare(p.fist,s);Loom.prepare(p.near,s);
                if(list==w.parts&&falls(p.slot)){p.mesh.places();p.mesh.cord();if(w.close)p.mesh.lining();}
                if((p.slot==6||p.slot==7)&&list==w.parts&&(w.purse!=null||w.parasol!=null))Purse.locks(p.mesh);
            }
            // The oldest outfits are not composed. Their switches still change, so they are measured when they are worn.
            if(w.composed)Gait.Shape.of(w);if(w.composed&&(w.purse!=null||w.parasol!=null))Purse.Contour.of(w);if(w.composed&&w.parasol!=null)Parasol.measure(w);return this;
        }
        /** What only a seat or a saddle needs. It is worked out once she wears it, long before she sits. */
        void rest(){
            Wardrobe w=wardrobe;if(w==null||rested)return;rested=true;
            bench.submit(()->{for(Part p:w.parts)if(falls(p.slot)&&!p.component.startsWith("armor")){p.mesh.lining();
                if(w.close)p.mesh.pieces(10.4f-w.build.up,2.1f);else if(p.slot!=5){p.mesh.sewn(p.component.equals("skirt"));p.mesh.pieces(10.4f-w.build.up,99);}}});
        }
        private boolean rested;
        private static boolean falls(int slot){return slot==5||slot==8||slot>=13&&slot<=15;}
        /** Brings what is ready to the graphics card, one picture a frame. Whether nothing is missing any more. */
        private boolean hung(boolean wait){
            if(!Loom.filtered())return true;
            boolean all=true;
            for(var s:sheets)if(!Weave.hangs(s)){
                if(wait)Weave.hang(s);else if(Weave.rises(s)||Weave.prepared(s)){Weave.raise(s);return false;}else all=false;
            }
            // Only a few wait at a time, so a look cut from many pictures comes back for the rest.
            if(!all&&(reading==null||reading.isDone()))reading=bench.submit(()->{ready();});return all;
        }
        private Future<?> reading;
    }
    private static final ExecutorService bench=Executors.newSingleThreadExecutor(r->{
        Thread t=new Thread(r,"Finest Fashion tailor");t.setDaemon(true);t.setPriority(Hands.CALM);return t;});
    /** Large pictures are read by two at a time where the processor has room for it. */
    private static final ExecutorService readers=Runtime.getRuntime().availableProcessors()<6?null:Executors.newFixedThreadPool(2,r->{
        Thread t=new Thread(r,"Finest Fashion pictures");t.setDaemon(true);t.setPriority(Hands.CALM);return t;});
    /** The next outfit of the two keys. It is made while nothing else is to do, one at a time, so that the key finds it finished. */
    private static Future<Made> next;private static boolean lifted;
    static void ahead(Look look,Gear gear){
        String key=gear.none()?key(look):key(look)+gear;if(failed.contains(key))return;Look copy=look.copy();
        synchronized(made){next=made.computeIfAbsent(key,k->bench.submit(()->make(copy,gear).pressed().ready()));}lifted=false;
    }
    /** Whether the outfit made ahead is finished, its pictures included. Brings a few rows of them to the graphics card. Once a tick, on the render thread. */
    static boolean lift(){
        if(next==null||lifted)return true;if(!next.isDone())return false;
        try{Made m=next.get();if(m!=null&&Weave.roomy()){Dye.touch(m.dyes);if(!Dye.send(m.dyes,2)||!m.hung(false))return false;}}catch(InterruptedException|ExecutionException e){/* It is told when somebody wants to wear it. */}
        lifted=true;next=null;return true;
    }
    private static final int KEEP=48;
    private static final Map<String,Future<Made>> made=new LinkedHashMap<>(16,.75f,true){
        @Override protected boolean removeEldestEntry(Map.Entry<String,Future<Made>> e){return size()>KEEP&&e.getValue().isDone();}
    };
    /** When a look was last asked for. Work that nobody waits for any more is skipped, so putting on four pieces of armor is one job, not four. */
    private static final Map<String,Long> asked=new ConcurrentHashMap<>();
    private static final long PATIENCE=700_000_000L;
    /** Grows whenever dyed cloth was lost, for example when resources were reloaded. */
    static volatile int age;
    static void forget(){synchronized(made){made.clear();age++;}next=null;failed.clear();}
    /** Lets go of every look when a world is left. */
    static void clear(){synchronized(made){made.clear();age++;}next=null;asked.clear();failed.clear();}
    /** Looks that could not be made. They are told once and not tried again and again, and whoever wants one keeps what she wears. */
    private static final Set<String> failed=ConcurrentHashMap.newKeySet();
    /** The parts of a look that decide its cut and color. Names and poses do not. */
    static String key(Look l){Look k=l.copy();k.id="";k.name="";k.idle=k.walk=k.sprint=k.visor=k.pose=k.ride=0;k.carriage=null;k.armor=true;k.carry=k.arm=0;k.strap=1;k.strike=false;k.shade=k.grasp=0;k.state&=~Look.FAN;return l.wood==0?k.text():l.wood==2?"bare":l.wood==3?"bag"+k.text():"wood"+k.text();}

    /** The finished clothes, or null while they are being made. Presets come from here as well, because reading one takes a moment. */
    static Made get(Look look,boolean wait){return get(look,Gear.NONE,wait);}
    static Made get(Look look,Gear gear,boolean wait){
        Future<Made> f;String key=gear.none()?key(look):key(look)+gear;Look copy=look.copy();if(!wait&&failed.contains(key))return null;
        asked.put(key,wait?Long.MAX_VALUE:System.nanoTime());
        synchronized(made){f=made.computeIfAbsent(key,k->bench.submit(()->{
            Long last=asked.remove(k);if(last!=null&&last!=Long.MAX_VALUE&&System.nanoTime()-last>PATIENCE){synchronized(made){made.remove(k);}return null;}
            return make(copy,gear).pressed().ready();}));}
        if(!wait&&!f.isDone())return null;
        try{
            Made m=f.get();if(!wait)asked.remove(key);if(m==null)return wait?get(look,gear,true):null;Dye.touch(m.dyes);if(!Dye.send(m.dyes,wait?Integer.MAX_VALUE:8)||!m.hung(wait))return null;m.rest();return m;
        }catch(InterruptedException|ExecutionException e){
            synchronized(made){made.remove(key);}
            if(wait)throw new IllegalStateException("The look "+look.name+" could not be made",e);
            if(failed.add(key)){System.err.println("Finest Fashion: the look "+look.name+" could not be made, "+(e.getCause()==null?e:e.getCause()));}return null;
        }
    }
    static Made make(Look l){return make(l,Gear.NONE);}
    static Made make(Look l,Gear gear){
        if(l.wood==2){
            Look k=Look.preset("accused");k.state=0;var all=new ArrayList<>(Timber.bare());var from=new IdentityHashMap<Part,String>();for(Part p:all)from.put(p,"accused");
            return dressed(k,all,from,new HashSet<>(),gear);
        }
        if(l.wood==3)return bagged(l);
        if(l.wood==1)return compose(l,gear);
        // The one outfit with controls of its own is shown as it was made.
        if(!l.altered()&&gear.none()&&!classic.contains(l.base)&&!Catalog.mixed(l.base)&&!Catalog.guests(l.base)&&Wardrobe.source(l.base).couture)return new Made(Wardrobe.source(l.base),Set.of());
        return compose(l,gear);
    }

    // ------------------------------------------------------------------ taking outfits apart
    private static final float[] SILK={1,.19f,.57f,1,.65f},LOOSE={.9f,.2f,.61f,.83f,.75f},FIXED={1,.3f,.32f,0,0};
    static final Atelier.Sheet VESPERS=Atelier.sheet("textures/vespers.png","fkhhttttmpgvvttf"),CRIMSON=Atelier.sheet("textures/crimson.png","ukssvvttmpgsssts"),SATIN=Atelier.sheet("textures/grand.png","s"),AUBERGINE=Atelier.sheet("textures/aubergine.png","o");
    private static List<Part> violet,crimson;
    /** The two outfits that predate the catalog, as panels. Hair: 1 the long curls, 0 the smooth waves. */
    private static synchronized List<Part> classic(String id){
        Mesh[] a=Dress.meshes,b=Dress.crimsonMeshes;var v=VESPERS.solid;var c=CRIMSON.solid;int G=Look.GRAND,H=Look.HAIR,L=Look.GLOVES;
        if(violet==null)violet=sewn("violet",List.of(
            new Part(0,Body.plate(),0,0,false,v,"face",FIXED),new Part(2,a[2],0,0,false,v,"bodice",FIXED),
            new Part(3,a[3],0,0,false,v,"sleeves",FIXED),new Part(4,a[4],0,0,false,v,"sleeves",FIXED),
            new Part(5,a[5],0,G,false,v,"skirt",SILK),new Part(5,tucked(a[5]),G,0,false,v,"skirt",SILK),new Part(8,a[8],0,G,false,v,"overskirt",SILK),
            new Part(8,a[13],G,0,false,SATIN.solid,"overskirt",SILK),new Part(8,a[14],G,0,false,SATIN.solid,"overskirt",SILK),new Part(8,a[15],G,0,false,SATIN.solid,"drapery",SILK),
            new Part(12,a[12],0,0,false,v,"shoes",FIXED),new Part(16,a[9],0,0,false,v,"fan",FIXED),new Part(17,a[10],0,0,false,v,"fan",FIXED),
            new Part(1,band(a[1],false),0,H,false,v,"hair",FIXED),new Part(1,band(a[1],true),0,H|Look.HAT,false,v,"hair",FIXED),new Part(6,a[6],0,H,false,v,"hair",LOOSE),new Part(7,a[7],0,H,false,v,"hair",LOOSE),
            new Part(1,b[19],H,0,false,v,"hair",FIXED),new Part(6,b[20],H,0,false,v,"hair",LOOSE),new Part(7,b[21],H,0,false,v,"hair",LOOSE),new Part(1,b[22],0,0,false,c,"earrings",FIXED)));
        if(crimson==null)crimson=sewn("crimson",List.of(
            new Part(2,b[2],0,0,false,c,"bodice",FIXED),new Part(3,b[3],L,0,false,c,"sleeves",FIXED),new Part(4,b[4],L,0,false,c,"sleeves",FIXED),
            new Part(3,b[9],0,L,false,c,"sleeves",FIXED),new Part(4,b[10],0,L,false,c,"sleeves",FIXED),
            new Part(5,b[5],0,G,false,c,"skirt",SILK),new Part(8,b[8],0,G,false,c,"overskirt",SILK),new Part(5,b[13],G,0,false,c,"skirt",SILK),new Part(8,b[14],G,0,false,c,"overskirt",SILK),
            new Part(12,b[12],0,0,false,c,"shoes",FIXED),new Part(16,b[16],0,0,false,c,"fan",FIXED),new Part(17,b[17],0,0,false,c,"fan",FIXED),
            new Part(1,band(a[1],false),0,H,false,v,"hair",FIXED),new Part(1,band(a[1],true),0,H|Look.HAT,false,v,"hair",FIXED),new Part(6,a[6],0,H,false,v,"hair",LOOSE),new Part(7,a[7],0,H,false,v,"hair",LOOSE),
            new Part(1,b[1],H,0,false,v,"hair",FIXED),new Part(6,b[6],H,0,false,v,"hair",LOOSE),new Part(7,b[7],H,0,false,v,"hair",LOOSE),new Part(1,b[15],0,0,false,c,"earrings",FIXED)));
        return id.equals("violet")?violet:crimson;
    }
    /** The hair of the head and the band of gold on it, which are one panel. Under a hat she leaves the band off. */
    private static Mesh band(Mesh m,boolean gold){
        var q=new ArrayList<Integer>();for(int i=0;i<m.index.length;i+=4){int j=m.index[i]*8,t=(int)(m.v[j+3]*4)+4*(int)(m.v[j+4]*4);if((t>=8&&t<=10)==gold)q.add(i);}
        return m.only(q);
    }
    /** Later work that is sewn onto the two oldest gowns: laced backs, frills, flounces and cords. It uses their own cloth. */
    private static List<Part> sewn(String id,List<Part> gown){
        var all=new ArrayList<>(gown);
        try(var in=new java.io.DataInputStream(Wardrobe.read("renewal.bin"))){
            int format=in.readInt();in.readInt();in.readUnsignedShort();int n=in.readUnsignedShort();var names=Catalog.entry("renewal").panels;
            for(int i=0;i<n;i++){Part p=new Part(in,format==0x52573032);if(!names.get(i).piece().startsWith(id))continue;p.cloth=(id.equals("violet")?VESPERS:CRIMSON).solid;p.component=names.get(i).slot();all.add(p);}
        }catch(java.io.IOException e){throw new java.io.UncheckedIOException(e);}
        return List.copyOf(all);
    }
    /** The violet lining tucked under the hip pleats, as the grand skirt wears it. */
    private static Mesh tucked(Mesh m){
        Mesh t=m.retile(1);
        for(int j=0;j<t.v.length;j+=8){float y=t.v[j+1],z=t.v[j+2];if(z>0)t.v[j+2]=z*(1-.415f*ease(z/.184f)*ease((y-.565f)/.127f)*ease((1.115f-y)/.158f));}
        return t;
    }
    private static float ease(float a){a=Math.max(0,Math.min(1,a));return a*a*(3-2*a);}
    private static final Set<String> classic=Set.of("violet","crimson");
    /** Everything an outfit file holds, with the patches of skin older files bring along. */
    static List<Part> whole(String outfit){return classic.contains(outfit)?classic(outfit):Arrays.asList(Wardrobe.source(outfit).parts);}
    /** Its clothes alone. The body below them comes from Body. */
    static List<Part> parts(String outfit){return Body.kit(outfit,whole(outfit)).parts;}
    /** What a preset wears without any change. One that was put together from assets borrows some places from the files of other outfits. */
    static List<Part> dress(String preset){
        if(!Catalog.mixed(preset))return parts(preset);
        var all=new ArrayList<Part>();
        for(String slot:Look.SLOTS)if(Catalog.has(preset,slot)&&!Catalog.OPTIONS.containsKey(slot))for(String from:Catalog.homes(preset,slot))for(Part p:parts(from))if(p.component.equals(slot))all.add(p);
        return all;
    }
    /** Outfits whose two hairstyles belong to the hat switch. */
    static boolean paired(String outfit){return outfit.equals("empress")||outfit.equals("couturiere");}
    static int style(Look l){
        Look.Piece p=l.piece("hair");
        if(p!=null&&p.style>=0)return p.from==null?lent(l,p.style):p.style;
        String from=l.source("hair");
        if(from==null||!from.equals(l.base)&&!l.own("hair"))return 1;
        return lent(l,l.on(paired(l.base)?Look.HAT:Look.HAIR)?1:0);
    }
    /** A preset may borrow a hairstyle that is the other one of the two at its lender: the second of Winter Duchess is the first of The Rose Couturiere. */
    private static int lent(Look l,int style){
        return lent(Catalog.asset(l.base,"hair",l.on(Look.GRAND),l.on(Look.GLOVES),style),style);
    }
    static int lent(Catalog.Asset a,int style){
        if(a!=null&&a.home()!=null)for(var b:Catalog.asset(a.id()))if(b.outfit().equals(a.home())&&b.form().contains("style"))return b.form().contains("style0")?0:1;
        return style;
    }
    /** The hair of an outfit in one of its two styles. */
    static List<Part> hair(String outfit,int style,boolean hat,boolean cloak,int state){
        // Outfits of Rudbeckia inherit the approved long styles instead of carrying copies.
        boolean curls=style==0&&(outfit.equals("couturiere")||Wardrobe.STYLED.contains(outfit))||style==1&&outfit.equals("porcelain");
        // The long curls of all her gowns are one style now. It is made with the rose gown.
        if(curls||style==1&&classic.contains(outfit))return hair("rose",1,hat,cloak,state);
        if(style==0&&(outfit.equals("winter")||outfit.equals("rose")))return hair("violet",0,hat,cloak,state);
        state&=~(Look.HAIR|Look.HAT|Look.OUTER);
        if(paired(outfit)){if(style==1)state|=Look.HAT;state|=Look.HAIR;}else{if(style==1)state|=Look.HAIR;if(hat)state|=Look.HAT;}
        if(cloak)state|=Look.OUTER;
        var list=new ArrayList<Part>();
        for(Part p:parts(outfit))if(p.component.equals("hair")&&p.visible(state))list.add(p);
        return list;
    }
    /** Whose face a look shows: outfits of Rudbeckia use the portrait of the violet look. */
    static String portrait(Look l){
        String from=l.source("face");if(from==null)from=l.mould();
        for(Part p:parts(from))if(p.slot==0)return from;
        return "violet";
    }
    /** Panels of one component as the look wears it. Empty if there is nothing. */
    static List<Part> pick(Look l,String slot){
        String from=l.source(slot);
        if(slot.equals("handbag"))return Purse.kind(l)==null?List.of():Purse.parts(from);
        if(slot.equals("umbrella")&&(from==null||!Catalog.has(from,slot)))return List.of();
        if(from==null||Catalog.OPTIONS.containsKey(slot))return List.of();
        boolean own=from.equals(l.base)||l.own(slot),hat=l.source("headwear")!=null&&(l.on(Look.HAT)||l.piece("headwear")!=null&&l.piece("headwear").from!=null);
        if(slot.equals("face")){var list=new ArrayList<Part>();for(Part p:parts(portrait(l)))if(p.slot==0)list.add(p);return list;}
        if(slot.equals("hair"))return hair(from,style(l),hat,from.equals("a1_3_3")&&"winter".equals(l.source("stole"))&&l.on(Look.OUTER),l.state);
        int state=l.state;
        // The hat of a paired outfit is worn over its own updo or not at all.
        if(!own){state=l.state&(Look.GRAND|Look.GLOVES)|Look.HAIR|Look.OUTER|Look.HAT|Look.VEIL|Look.EXTRA;if(slot.equals("gloves"))state|=Look.GLOVES;}
        else if(!paired(from)||!slot.equals("earrings"))state=style(l)==1||!from.equals(l.source("hair"))?state|Look.HAIR:state&~Look.HAIR;
        // Gloves from elsewhere go over bare hands.
        if(slot.equals("sleeves")&&(l.piece("gloves")!=null&&l.piece("gloves").from!=null))state&=~Look.GLOVES;
        var list=new ArrayList<Part>();
        for(Part p:parts(from))if(p.component.equals(slot)&&p.visible(state))list.add(p);
        return list;
    }
    /** Whether an outfit has anything to offer for a component, apart from the switches. */
    static boolean offers(String outfit,String slot){
        if(Catalog.single(outfit)||Catalog.mixed(outfit))return Catalog.has(outfit,slot)&&!Catalog.borrows(outfit,slot)&&outfit.equals(Catalog.home(outfit,slot));
        if(Catalog.borrows(outfit,slot))return false;
        if(slot.equals("stole")&&(outfit.equals("violet")||outfit.equals("crimson")||outfit.equals("empress")))return true;
        if(slot.equals("earrings")&&outfit.equals("violet"))return true;
        if(slot.equals("face"))return !Set.of("crimson","winter","rose","couturiere","porcelain","reverie","verdant","woodland","glacier","chapel").contains(outfit);
        if(slot.equals("hair"))return true;
        for(var p:Catalog.entry(outfit).panels)if(p.slot().equals(slot))return true;
        return (outfit.equals("violet")||outfit.equals("crimson"))&&classic(outfit).stream().anyMatch(p->p.component.equals(slot));
    }

    // ------------------------------------------------------------------ cloths and dyes
    static Atelier.Sheet sheet(Part p){return Atelier.sheets.get(p.cloth);}
    /** Id of the outfit whose cloths an atlas holds. */
    static String owner(Atelier.Sheet s){
        String n=s.image.m_135815_();
        if(n.startsWith("wardrobe/"))return n.substring(9,n.length()-4);
        return s==VESPERS?"violet":s==CRIMSON?"crimson":s==SATIN?"grand":s==AUBERGINE?"aubergine":"fur";
    }
    static Catalog.Cloth cloth(Atelier.Sheet s,float u,float v){
        var all=Catalog.entry(owner(s)).cloths;
        if(all.containsKey(Catalog.WHOLE))return all.get(Catalog.WHOLE);
        int t=Math.min(3,(int)(v*4))*4+Math.min(3,(int)(u*4)),q=((int)(v*8)&1)*2+((int)(u*8)&1);
        var c=all.get(t);return c!=null?c:all.get(100+4*t+q);
    }
    /** The cloths a set of panels is made of, ordered by how much of each there is. */
    static List<Catalog.Cloth> cloths(List<Part> parts){
        var n=new HashMap<Catalog.Cloth,Float>();
        for(Part p:parts){var s=sheet(p);float[] v=p.mesh.v;
            for(int f=0;f<p.mesh.index.length;f+=4){int j=p.mesh.index[f]*8,k=p.mesh.index[f+2]*8;var c=cloth(s,(v[j+3]+v[k+3])/2,(v[j+4]+v[k+4])/2);if(c!=null)n.merge(c,area(v,j,p.mesh.index[f+1]*8,k,p.mesh.index[f+3]*8),Float::sum);}}
        return n.entrySet().stream().sorted((a,b)->Float.compare(b.getValue(),a.getValue())).map(Map.Entry::getKey).toList();
    }
    private static float area(float[] v,int a,int b,int c,int d){
        float x=v[c]-v[a],y=v[c+1]-v[a+1],z=v[c+2]-v[a+2],p=v[d]-v[b],q=v[d+1]-v[b+1],r=v[d+2]-v[b+2],i=y*r-z*q,j=z*p-x*r,k=x*q-y*p;return (float)Math.sqrt(i*i+j*j+k*k)/2;
    }
    /** Only the handbag or the umbrella, for its picture in the salon. */
    private static Made bagged(Look l){
        var dyes=new HashSet<Dye.Slot>();var w=new Wardrobe(List.of(),VESPERS.solid,VESPERS.glass);w.purse=Purse.kind(l)==null?null:held(l,"handbag",dyes);w.parasol=umbrella(l,dyes);w.flags=Look.HAIR;return new Made(w,Set.copyOf(dyes));
    }
    private static Part[] umbrella(Look l,Set<Dye.Slot> dyes){Part[] all=held(l,"umbrella",dyes);return all.length==0?null:all;}
    /** A handbag or an umbrella in its colors. It is no garment: nothing is fitted to it, and no change of clothes moves it. */
    private static Part[] held(Look l,String slot,Set<Dye.Slot> dyes){
        var out=new ArrayList<Part>();Look.Piece change=l.piece(slot);
        for(Part p:pick(l,slot)){
            if(change==null||change.dye.isEmpty()){out.add(p);continue;}
            Mesh rest=null;
            for(var g:split(p.mesh,sheet(p)).entrySet()){
                var c=g.getKey();Dye.Slot d=c==null||!change.dye.containsKey(c.number())?null:Dye.get(new Dye.Key(sheet(p).image.m_135815_(),c.number(),change.dye.get(c.number()),-1,-1,-1,-1,0),c,false);
                if(d==null){rest=rest==null?g.getValue():join(rest,g.getValue());continue;}
                dyes.add(d);out.add(new Part(p,placed(g.getValue(),c,d),d.page.sheet.solid,true));
            }
            if(rest!=null)out.add(new Part(p,rest,p.cloth,true));
        }
        return out.toArray(new Part[0]);
    }
    private static Made compose(Look l,Gear gear){
        var bark=new IdentityHashMap<Part,Boolean>();
        var list=new ArrayList<Part>();var dyes=new HashSet<Dye.Slot>();var origin=new IdentityHashMap<Part,String>();
        Look.Piece face=l.piece("face");String who=portrait(l);
        // One complexion for the whole figure, whoever the bodice was made for.
        int skin=face!=null&&face.dye.containsKey(2003)?face.dye.get(2003):-1;Catalog.Cloth own=Catalog.complexion(who);
        for(String slot:Look.SLOTS){
            if(l.wood>0&&slot.equals("face")){Part q=Timber.face();list.add(q);origin.put(q,l.base);continue;}
            if(slot.equals("handbag")||slot.equals("umbrella"))continue;
            Look.Piece change=l.piece(slot);var chosen=pick(l,slot);
            if(chosen.isEmpty())continue;
            float[] middle=change!=null&&change.placed()?middle(chosen):null;var rules=rules(l,slot);
            for(Part p:chosen){
                var s=sheet(p);Mesh m=p.mesh;
                // What the library knows about these two pieces comes first, then the hand of the player, then the automatic fit.
                for(var r:rules)m=moved(m,p.slot,r.middle,r.change);
                if(middle!=null)m=moved(m,p.slot,middle,change);
                var groups=l.wood==0&&!dyed(change,slot,skin,own,who,l,p)?Map.<Catalog.Cloth,Mesh>of():split(m,s);
                if(groups.isEmpty()){Part q=new Part(p,m,p.cloth,true);list.add(q);origin.put(q,slot.equals("face")?who:l.source(slot));continue;}
                Mesh rest=null;
                for(var g:groups.entrySet()){
                    var c=g.getKey();Dye.Key key=null;
                    if(l.wood>0&&c!=null&&c.fabric()=='k'){
                        // Ears and scalp belong to a living head.
                        if(p.slot<=1)continue;
                        Part q=new Part(p,Timber.carved(g.getValue(),p.slot),Timber.WOOD.solid,true);list.add(q);bark.put(q,true);origin.put(q,l.source(slot));continue;}
                    if(c!=null){
                        if(slot.equals("face")){
                            int e=value(face,2001),lip=value(face,2002);
                            if((e>=0||lip>=0||skin>=0||l.mood>0)&&c.fabric()=='f')key=new Dye.Key(s.image.m_135815_(),c.number(),0,-1,e,lip,skin,l.mood);
                        }else if(c.fabric()=='k'&&!slot.equals("shoes")){
                            int to=skin>=0?skin:own!=null&&distance(own.color(),c.color())>9?own.color():-1;
                            if(to>=0)key=new Dye.Key(s.image.m_135815_(),c.number(),to,-1,-1,-1,-1,0);
                        }
                        if(change!=null&&change.dye.containsKey(c.number())&&!slot.equals("face"))
                            key=new Dye.Key(s.image.m_135815_(),c.number(),change.dye.get(c.number()),change.dye.getOrDefault(1000+c.number(),-1),-1,-1,-1,0);
                    }
                    Dye.Slot d=key==null?null:Dye.get(key,c,p.alpha);
                    if(d==null){rest=rest==null?g.getValue():join(rest,g.getValue());continue;}
                    dyes.add(d);
                    Part q=new Part(p,placed(g.getValue(),c,d),p.alpha?d.page.sheet.glass:d.page.sheet.solid,true);
                    list.add(q);origin.put(q,l.source(slot));
                    if(slot.equals("face"))blink(q,s,c,key,dyes);
                }
                if(rest!=null){Part q=new Part(p,rest,p.cloth,true);list.add(q);origin.put(q,slot.equals("face")?who:l.source(slot));}
            }
        }
        Body.wear(l,gear,skin>=0?skin:own==null?Catalog.entry("figure").cloths.get(Body.SKIN).color():own.color(),list,origin,dyes,l.wood>0?bark:null);
        if(l.wood>0){var more=Timber.joints(list,bark);more.addAll(Timber.body(l));for(Part q:more)origin.put(q,l.base);list.addAll(more);}
        return dressed(l,list,origin,dyes,gear);
    }
    /** Whether any cloth of a panel may change its color. If not, the panel is worn as it is, without a copy. */
    private static boolean dyed(Look.Piece change,String slot,int skin,Catalog.Cloth own,String who,Look l,Part p){
        if(slot.equals("face"))return change!=null&&!change.dye.isEmpty()||l.mood>0;
        return change!=null&&!change.dye.isEmpty();
    }
    private record Rule(float[] middle,Look.Piece change){}
    /** Changes of place and size the library asks for: beside everything (*), an asset, a type of assets, or in one preset. */
    private static List<Rule> rules(Look l,String slot){
        var own=l.asset(slot);if(own==null)return List.of();
        var out=new ArrayList<Rule>();
        for(var f:Catalog.fittings(own.id())){
            if(!f.beside().equals("*")&&!f.beside().equals("preset "+l.base)&&Arrays.stream(Look.SLOTS).filter(s->!s.equals(slot)).map(s->beside(l,s)).noneMatch(a->a!=null&&(a.equals(f.beside())||a.startsWith(f.beside()+"-")&&f.beside().indexOf('-')==f.beside().lastIndexOf('-'))))continue;
            var c=new Look.Piece();c.x=f.move()[0];c.y=f.move()[1];c.z=f.move()[2];c.wide=f.size()[0];c.high=f.size()[1];c.deep=f.size()[2];c.pitch=f.turn()[0];c.yaw=f.turn()[1];c.roll=f.turn()[2];
            out.add(new Rule(middle(pick(l,slot)),c));
        }
        return out;
    }
    private static String beside(Look l,String slot){var a=l.asset(slot);return a==null||!Catalog.OPTIONS.containsKey(slot)&&pick(l,slot).isEmpty()?null:a.id();}
    private static int value(Look.Piece p,int k){return p==null?-1:p.dye.getOrDefault(k,-1);}
    static int distance(int a,int b){return Math.abs((a>>16&255)-(b>>16&255))+Math.abs((a>>8&255)-(b>>8&255))+Math.abs((a&255)-(b&255));}
    private static void blink(Part q,Atelier.Sheet s,Catalog.Cloth open,Dye.Key key,Set<Dye.Slot> dyes){
        var shut=Catalog.entry(owner(s)).cloths.get(15);
        if(shut==null)return;
        Dye.Slot d=Dye.get(new Dye.Key(key.image(),15,0,-1,-1,-1,key.skin(),key.mood()),shut,false);
        if(d==null)return;
        dyes.add(d);q.shut=placed(q.mesh.retile(1),null,null,d,q.mesh);q.shutCloth=d.page.sheet.solid;
    }
    /** Violet's brown swag right under the violet cloth, for a day and for a grand skirt, the pale side of Celestial's drapes, and the deep underside of Sunset's ruffles. */
    private static final Map<String,Integer> LOW=Map.of("5-2-9",5,"5-2-10",5,"5-3-1",1,"5-3-2",2,"5-4-5",3,"5-4-6",3,"5-3-52",4,"5-3-53",4);
    /** Switches and habits of the finished look. */
    private static Made dressed(Look l,List<Part> list,Map<Part,String> origin,Set<Dye.Slot> dyes,Gear gear){
        String skirt=l.source("skirt"),stole=l.source("stole"),hand=l.source("handpiece");
        boolean chosen=l.piece("stole")!=null&&l.piece("stole").from!=null,wrapped=stole!=null&&(chosen||l.on(Look.OUTER));
        boolean fur=wrapped&&(stole.equals("crimson")||stole.equals("empress")),lace=wrapped&&stole.equals("violet");
        // A jacket brings its own sleeves.
        if(list.stream().anyMatch(p->(p.slot==3||p.slot==4)&&p.component.equals("jacket"))){
            // It also covers what another bodice drapes round the arms.
            String from=l.source("jacket");list=new ArrayList<>(list.stream().filter(p->!p.component.equals("sleeves")&&((p.slot!=3&&p.slot!=4)||!Set.of("bodice","ornament","collar","flourish","bow").contains(p.component)||Objects.equals(origin.get(p),from))).toList());
        }
        // Nothing gathered fits into the legs of trousers.
        if(skirt!=null&&Couturier.TROUSERS.contains(skirt))list.removeIf(p->p.component.equals("underskirt"));
        var skirts=new HashSet<String>();for(Part p:list)if((p.slot==5||p.slot==8)&&origin.get(p)!=null)skirts.add(origin.get(p));
        hems(list);list=Fit.adapt(l,list,origin);Body.tuck(list);list=Armory.dress(l,list,gear);
        // Everything is cut and layered on one figure, then carried onto the one that wears it.
        Stature build=Stature.of(l);list=build.wear(list);
        for(String place:new String[]{"collar","stole"}){var collar=l.asset(place);if(collar!=null&&Ruff.STANDING.contains(collar.id()))for(Part p:list)if(p.slot==2&&p.component.equals(place))p.stands=true;}
        // Sleeves that hang from the shoulder are there without a stole as well.
        boolean hangs=false;for(Part p:list)if(p.slot==9&&p.component.equals("sleeves"))hangs=p.hangs=true;
        if(hangs&&!wrapped)list.removeIf(p->p.slot==9&&!p.hangs);
        var cape=l.asset("stole");if(cape!=null&&Ruff.FLOWING.contains(cape.id()))for(Part p:list)if(p.slot==9&&p.component.equals("stole"))p.flows=true;
        for(String place:new String[]{"skirt","overskirt","drapery"}){var a=l.asset(place);Integer low=a==null?null:LOW.get(a.id());if(low!=null)for(Part p:list)if(p.component.equals(place))p.low=low;}
        var w=new Wardrobe(list,VESPERS.solid,VESPERS.glass).mixed(skirts.size()>1);w.hangs=hangs;
        w.build=build;
        w.gala=skirt!=null&&(Wardrobe.GOWNS.contains(skirt)||Wardrobe.COATS.contains(skirt));w.slim="accused".equals(skirt);w.close=skirt!=null&&Couturier.CLOSE.contains(skirt);w.trousers=skirt!=null&&Couturier.TROUSERS.contains(skirt);w.narrow=skirt!=null&&Couturier.NARROW.contains(skirt);w.cut=skirt!=null&&Couturier.COLUMNS.contains(skirt)?Couturier.HEELS.get(skirt):0;w.empress=false;w.paired="couturiere".equals(skirt);
        w.coat=w.rope!=null&&hand!=null&&(Wardrobe.COATS.contains(hand)||Wardrobe.BOUQUETS.contains(hand));w.bouquet=w.coat&&Wardrobe.BOUQUETS.contains(hand);w.fur=fur||lace;w.lace=lace;
        if(fur||lace){
            boolean black=stole.equals("empress");var s=lace?AUBERGINE:black?Atelier.sheet("textures/noir_fur.png","u"):CRIMSON;
            Mesh m=lace?Dress.meshes[11]:black?Dress.noirStole:Dress.crimsonMeshes[18];
            w.stoleCloth=lace?s.glass:s.solid;w.stoleMesh=m;
        }
        int f=l.state&(Look.GRAND|Look.GLOVES|Look.FAN);
        f|=Look.HAIR;if(l.source("headwear")!=null)f|=Look.HAT;
        if(wrapped)f|=Look.OUTER;
        w.flags=f;w.pose=l.pose;w.purse=l.wood==2||Purse.kind(l)==null?null:held(l,"handbag",dyes);w.parasol=l.wood==2?null:umbrella(l,dyes);
        return new Made(w,Set.copyOf(dyes));
    }

    /** Flounces and stars that are sewn to the hem of a long skirt have nothing to hang on under a short one. They would lie round the feet as a loose ring. */
    private static void hems(List<Part> list){
        float hem=0;
        for(Part p:list)if((p.slot==5||p.slot==8||p.slot>=13&&p.slot<=15)&&(p.component.equals("skirt")||p.component.equals("underskirt"))){float[] e=ends(p.mesh);if(e[0]<13)hem=Math.max(hem,e[1]);}
        if(hem==0||hem>19)return;float low=hem;
        list.removeIf(p->(p.slot==5||p.slot==8||p.slot>=13&&p.slot<=15)&&!p.component.equals("skirt")&&ends(p.mesh)[0]>low);
    }
    private static float[] ends(Mesh m){float a=99,b=-99;for(int j=1;j<m.v.length;j+=8){a=Math.min(a,m.v[j]*16);b=Math.max(b,m.v[j]*16);}return new float[]{a,b};}

    // ------------------------------------------------------------------ meshes
    private static float[] middle(List<Part> parts){
        float[] lo={9,9,9},hi={-9,-9,-9};
        for(Part p:parts)for(int j=0;j<p.mesh.v.length;j+=8)for(int k=0;k<3;k++){lo[k]=Math.min(lo[k],p.mesh.v[j+k]);hi[k]=Math.max(hi[k],p.mesh.v[j+k]);}
        return new float[]{(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2};
    }
    /** Both sides of a pair move apart together. Skirts only change below the waist seam. */
    private static Mesh moved(Mesh m,int slot,float[] mid,Look.Piece c){
        Mesh r=m.retile(1);boolean arm=slot==3||slot==4,skirt=slot==5||slot==8,turned=c.pitch!=0||c.yaw!=0||c.roll!=0;
        float side=slot==4?-1:1,cx=arm?side*5.95f/16:mid[0],cy=skirt?10.5f/16:mid[1],cz=arm?0:mid[2],wide=c.size*c.wide,deep=c.size*c.deep,high=skirt?c.high:c.size*c.high;
        // The two arms mirror each other.
        var turn=new org.joml.Matrix3f().rotateZ((float)Math.toRadians(c.roll*side)).rotateY((float)Math.toRadians(c.yaw*side)).rotateX((float)Math.toRadians(c.pitch));var p=new org.joml.Vector3f();
        for(int j=0;j<r.v.length;j+=8){
            float x=r.v[j],y=r.v[j+1],z=r.v[j+2],k=skirt?ease((y*16-10.5f)/4):1;
            p.set((x-cx)*wide,(y-cy)*high,(z-cz)*deep);if(turned)turn.transform(p);
            float ty=cy+p.y+c.y/16;
            // No hem reaches below the ground.
            if(skirt)ty=Math.min(ty,Math.max(y,23.7f/16));
            r.v[j]=x+k*(cx+p.x+side*c.x/16-x);r.v[j+1]=y+k*(ty-y);r.v[j+2]=z+k*(cz+p.z+c.z/16-z);
            if(turned||wide!=high||wide!=deep){p.set(r.v[j+5]/wide,r.v[j+6]/high,r.v[j+7]/deep);if(turned&&k>.5f)turn.transform(p);p.normalize();r.v[j+5]=p.x;r.v[j+6]=p.y;r.v[j+7]=p.z;}
        }
        return r;
    }
    /** One mesh per cloth. The points of each are packed together, so nothing is bent twice. */
    static Map<Catalog.Cloth,Mesh> split(Mesh m,Atelier.Sheet s){
        var faces=new LinkedHashMap<Catalog.Cloth,List<Integer>>();
        for(int f=0;f<m.index.length;f+=4){
            int a=m.index[f]*8,b=m.index[f+2]*8;var c=cloth(s,(m.v[a+3]+m.v[b+3])/2,(m.v[a+4]+m.v[b+4])/2);
            faces.computeIfAbsent(c,k->new ArrayList<>()).add(f);
        }
        var out=new LinkedHashMap<Catalog.Cloth,Mesh>();
        if(faces.size()==1){out.put(faces.keySet().iterator().next(),m);return out;}
        faces.forEach((c,list)->out.put(c,m.only(list)));
        return out;
    }
    static Mesh join(Mesh a,Mesh b){return a.with(b);}
    /** Moves the picture places of a cloth onto its dyed copy. */
    static Mesh placed(Mesh m,Catalog.Cloth c,Dye.Slot d){return placed(m.retile(1),c,null,d,m);}
    private static Mesh placed(Mesh r,Catalog.Cloth c,Object unused,Dye.Slot d,Mesh from){
        int number=c==null?-1:c.number();float s=number==Catalog.WHOLE?1:number>=100?.125f:.25f;
        float u0,v0;
        if(c==null||number==Catalog.WHOLE){u0=0;v0=0;}
        else if(number>=100){int t=(number-100)/4,q=(number-100)%4;u0=t%4*.25f+q%2*.125f;v0=t/4*.25f+q/2*.125f;}else{u0=number%4*.25f;v0=number/4*.25f;}
        float side=d.n*Dye.CELL/(float)Dye.PAGE,x0=d.x*Dye.CELL/(float)Dye.PAGE,y0=d.y*Dye.CELL/(float)Dye.PAGE;
        if(c==null){
            // The points already lie on the page of the open eyes. Only the place changes.
            float ox=(float)Math.floor(from.v[3]*Dye.SIDE/d.n)*d.n/Dye.SIDE,oy=(float)Math.floor(from.v[4]*Dye.SIDE/d.n)*d.n/Dye.SIDE;
            for(int j=0;j<r.v.length;j+=8){r.v[j+3]=x0+from.v[j+3]-ox;r.v[j+4]=y0+from.v[j+4]-oy;}
            return r;
        }
        for(int j=0;j<r.v.length;j+=8){r.v[j+3]=x0+(from.v[j+3]-u0)/s*side;r.v[j+4]=y0+(from.v[j+4]-v0)/s*side;}
        return r;
    }
}
