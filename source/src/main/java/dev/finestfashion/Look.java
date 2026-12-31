package dev.finestfashion;

import com.google.gson.*;
import java.util.*;

/**
 * A complete appearance. Players, the salon, mannequins, saved files and the network all use this one class.
 * It names a preset and stores only what differs from it, so an untouched preset stays exactly what it was.
 * Nothing in here may touch client classes: a dedicated server checks looks as well.
 */
public final class Look {
    static final int VERSION=1;
    /** Longest text of one look anywhere: files, packets and world data. */
    static final int LIMIT=12000;
    static final String[] SLOTS={"face","hair","headwear","veil","earrings","necklace","bodice","collar","waist","ornament","sleeves","gloves",
        "underskirt","skirt","overskirt","drapery","flourish","bow","stole","handpiece","ribbons","fan","shoes","hosiery","nails","jacket","handbag","umbrella"};
    static final List<String> SLOT=List.of(SLOTS);
    /** Switches, the same bits as Wardrobe. */
    static final int GRAND=1,HAIR=2,GLOVES=4,OUTER=8,HAT=16,VEIL=32,FAN=64,EXTRA=128;
    static final String NONE="-";
    static final String[] IDLES={"composed","classic"},WALKS={"graceful","classic","stately"},SPRINTS={"runway","gathered"},VISORS={"open","closed","combat"};
    static final String[] RIDES={"sidesaddle","astride"},MOODS={"serene","smile","stern","wistful"};

    /** A changed component. */
    static final class Piece {
        /** Outfit it comes from. null: the preset's own. NONE: left off. */
        String from;
        /** Which of the two hairstyles of an outfit. -1: as the hair switch says. */
        int style=-1;
        /** Cloth number to color. Hair highlights are stored at 1000 plus the number, eyes, lips and skin of a face at 2000 and up. */
        final TreeMap<Integer,Integer> dye=new TreeMap<>();
        /** Moved in model pixels, and scaled round its own middle. */
        float x,y,z,size=1;
        /** Scaled along each axis on top of that, and turned round the same middle, in degrees. */
        float wide=1,high=1,deep=1,pitch,yaw,roll;
        /** The automatic fit leaves a locked piece alone. */
        boolean locked;
        boolean placed(){return x!=0||y!=0||z!=0||size!=1||wide!=1||high!=1||deep!=1||pitch!=0||yaw!=0||roll!=0;}
        void unplace(){x=y=z=pitch=yaw=roll=0;size=wide=high=deep=1;}
        boolean plain(){return from==null&&style<0&&dye.isEmpty()&&!placed()&&!locked;}
        Piece copy(){Piece p=new Piece();p.from=from;p.style=style;p.dye.putAll(dye);p.x=x;p.y=y;p.z=z;p.size=size;p.wide=wide;p.high=high;p.deep=deep;p.pitch=pitch;p.yaw=yaw;p.roll=roll;p.locked=locked;return p;}
    }
    /** Empty for a preset. Saved looks have an id of their own that never changes. */
    String id="";
    String name="";
    String base="violet";
    int state,pose;
    final TreeMap<String,Piece> pieces=new TreeMap<>();
    int idle,walk,sprint,mood,ride;
    /** How the handbag is carried: a way from CARRIES, the length of its strap, the arm, and whether an empty fist strikes with it. */
    int carry,arm;float strap=1;boolean strike;
    static final String[] CARRIES={"usual","hand","elbow","shoulder","crossbody","clutch"},ARMS={"auto","left","right"};
    /** How the umbrella is carried and in which hand, the latter from ARMS. */
    int shade,grasp;
    static final String[] SHADES={"shoulder","overhead","closed"};
    /** Outfit whose way of moving she borrows. null: that of the preset. */
    String carriage;
    String moves(){return carriage==null?base:carriage;}
    /** The figure she was given by hand, as the identity of its asset. null: the one that suits the outfit. */
    String shape;
    /** The figure that wears this look. A preset has its own. Where a short skirt meets the first figure, the one with longer legs takes its place. */
    String figure(){
        if(shape!=null)return shape;var own=Catalog.asset(base,"body",false,false,1);String id=own==null?Catalog.CLASSIC:own.id();
        if(id.equals(Catalog.CLASSIC)){String legs=Catalog.legged(source("skirt"));if(legs!=null)return legs;}return id;
    }
    /** Whether real equipment shows, and what the visor does. */
    boolean armor=true;int visor;
    /** Measure to Fit: every worn piece is fitted to all the others, not only new ones to their neighbours. */
    boolean measured;
    /** Who wears it: 0 somebody alive, 1 a wooden figure, 2 a wooden figure without any clothes, 3 nobody: the handbag or the umbrella alone. Never written down. */
    int wood;

    static Look preset(String id){Look l=new Look();l.base=id;Catalog.Card c=Catalog.card(id);l.name=c.title();l.state=c.defaults();Catalog.colors(id).forEach((s,d)->l.edit(s).dye.putAll(d));return l;}
    boolean custom(){return !id.isEmpty();}
    /** Whether any component differs from the preset. Otherwise the original drawing path is used. */
    boolean altered(){return !pieces.isEmpty()||mood!=0||measured||shape!=null;}
    Piece piece(String slot){return pieces.get(slot);}
    Piece edit(String slot){return pieces.computeIfAbsent(slot,s->new Piece());}
    /** Gives a place of the preset the colors it came with. */
    void retint(String slot){Piece p=edit(slot);p.dye.clear();if(p.from==null)p.dye.putAll(Catalog.colors(base).getOrDefault(slot,Map.of()));}
    void tidy(){pieces.values().removeIf(Piece::plain);}
    boolean on(int bit){return (state&bit)!=0;}
    Look copy(){Look l=parse(text(),true);l.wood=wood;return l;}
    /** Outfit that supplies a component, or null if it is left off. */
    String source(String slot){Piece p=pieces.get(slot);return p==null||p.from==null?home(base,slot,p):p.from.equals(NONE)?null:home(p.from,slot,p);}
    private String home(String of,String slot,Piece p){return Catalog.home(of,slot,on(GRAND),on(GLOVES),p!=null&&p.style>=0?p.style:!of.equals(base)?1:on(of.equals("empress")||of.equals("couturiere")?HAT:HAIR)?1:0);}
    /** The outfit whose skin and seams serve where nothing is worn. */
    String mould(){return Catalog.mixed(base)?"violet":base;}
    /** Whether a place is as the preset has it. */
    boolean own(String slot){Piece p=pieces.get(slot);return p==null||p.from==null;}

    /** The asset of the library that is worn in a place now, or null. */
    Catalog.Asset asset(String slot){
        String from=source(slot);if(from==null)return null;Piece p=pieces.get(slot);
        int style=slot.equals("hair")?Composer.style(this):p!=null&&p.style>=0?p.style:p!=null&&p.from!=null?1:on(from.equals("empress")||from.equals("couturiere")?HAT:HAIR)?1:0;
        return Catalog.asset(from,slot,on(GRAND),on(GLOVES),style);
    }

    // ------------------------------------------------------------------ text form
    private static float round(float v){return Math.round(v*100)/100f;}
    JsonObject json(){
        var o=new JsonObject();o.addProperty("finest_fashion",VERSION);
        if(!id.isEmpty())o.addProperty("id",id);
        o.addProperty("name",name);o.addProperty("base",base);o.addProperty("switches",state);
        if(pose!=0)o.addProperty("fan_pose",pose);
        if(idle!=0)o.addProperty("idle",IDLES[idle]);if(walk!=0)o.addProperty("walk",WALKS[walk]);if(sprint!=0)o.addProperty("sprint",SPRINTS[sprint]);
        if(ride!=0)o.addProperty("ride",RIDES[ride]);if(carriage!=null)o.addProperty("carriage",carriage);if(shape!=null)o.addProperty("figure",shape);if(mood!=0)o.addProperty("expression",MOODS[mood]);
        if(measured)o.addProperty("measured",true);if(!armor)o.addProperty("armor",false);if(visor!=0)o.addProperty("visor",VISORS[visor]);
        if(carry!=0||arm!=0||strap!=1||strike){
            var b=new JsonObject();if(carry!=0)b.addProperty("carry",CARRIES[carry]);if(arm!=0)b.addProperty("arm",ARMS[arm]);if(strap!=1)b.addProperty("strap",round(strap));if(strike)b.addProperty("strike",true);o.add("bag",b);
        }
        if(shade!=0||grasp!=0){var u=new JsonObject();if(shade!=0)u.addProperty("carry",SHADES[shade]);if(grasp!=0)u.addProperty("hand",ARMS[grasp]);o.add("parasol",u);}
        var all=new JsonObject();
        pieces.forEach((k,p)->{
            if(p.plain())return;
            var q=new JsonObject();
            if(p.from!=null){q.addProperty("from",p.from);var a=asset(k);if(a!=null)q.addProperty("asset",a.id());}if(p.style>=0)q.addProperty("style",p.style);
            if(!p.dye.isEmpty()){var d=new JsonObject();p.dye.forEach((c,v)->d.addProperty(c.toString(),String.format("#%06x",v)));q.add("dye",d);}
            if(p.x!=0||p.y!=0||p.z!=0){var a=new JsonArray();a.add(round(p.x));a.add(round(p.y));a.add(round(p.z));q.add("move",a);}
            if(p.size!=1)q.addProperty("size",round(p.size));
            if(p.wide!=1||p.high!=1||p.deep!=1)q.add("scale",three(p.wide,p.high,p.deep));
            if(p.pitch!=0||p.yaw!=0||p.roll!=0)q.add("turn",three(p.pitch,p.yaw,p.roll));
            if(p.locked)q.addProperty("locked",true);
            all.add(k,q);
        });
        // Scarlet Regent numbers its cloths anew since 2.4. Without this mark its dyes are those of 2.3.
        if(pieces.values().stream().anyMatch(p->!p.dye.isEmpty()&&"scarletregent".equals(p.from==null?base:p.from)))o.addProperty("cloths",SEWN);
        // Five presets come with another face and hairstyle since 3.2. Without this mark a look means the ones before.
        if(BEFORE.containsKey(base))o.addProperty("since",DRESSED);
        if(base.equals("winter"))o.addProperty("since",CURLED);
        if(all.size()>0)o.add("components",all);
        return o;
    }
    private static JsonArray three(float x,float y,float z){var a=new JsonArray();a.add(round(x));a.add(round(y));a.add(round(z));return a;}
    String text(){return json().toString();}

    /** What a reader had to leave out. The salon tells the player. */
    static final class Notes extends ArrayList<String>{
        /** The outfit the text was based on, if it could not be used. */
        String base;
        /** Titles of outfits and pieces that rest and were replaced. */
        final Set<String> rested=new TreeSet<>();
        void rest(Catalog.Retired r){if(rested.add(r.title()))add(r.title()+" rests for now, another piece takes its place");}
    }
    static Look parse(String text,boolean keepId){return parse(text,keepId,new Notes());}
    /**
     * Reads a look from anywhere. Every value is checked and limited. Unknown outfits or components are left out and noted,
     * so a look from a newer version still opens.
     * @return null if the text is no look at all.
     */
    static Look parse(String text,boolean keepId,Notes notes){
        if(text==null||text.length()>LIMIT)return null;
        try{
            var e=JsonParser.parseString(text);
            if(!e.isJsonObject())return null;
            var o=e.getAsJsonObject();
            int version=number(o,"finest_fashion",0,0,1000);
            if(version<1)return null;
            if(version>VERSION)notes.add("Made with a newer version of Finest Fashion");
            Look l=new Look();
            l.base=word(o,"base","");
            var rest=Catalog.retired(l.base);
            if(!Catalog.known(l.base)){
                notes.base=l.base;
                if(rest!=null){notes.rest(rest);l.base=rest.heirs().get(0);}
                else{if(!l.base.isEmpty())notes.add("Unknown outfit "+l.base);l.base=Catalog.ids().get(0);}
            }else rest=null;
            if(keepId){String id=word(o,"id","");if(id.matches("[a-z0-9]{4,24}"))l.id=id;}
            l.name=clean(string(o,"name",Catalog.card(l.base).title()),32);if(rest!=null&&l.name.equals(clean(rest.title(),32)))l.name=Catalog.card(l.base).title();
            l.state=number(o,"switches",Catalog.card(l.base).defaults(),0,255);l.pose=number(o,"fan_pose",0,0,3);
            // The switches of another gown mean other pieces. How wide the skirt is and the open fan stay.
            if(rest!=null)l.state=Catalog.card(l.base).defaults()&~(GRAND|FAN)|l.state&(GRAND|FAN);
            l.idle=choice(o,"idle",IDLES);l.walk=choice(o,"walk",WALKS);l.sprint=choice(o,"sprint",SPRINTS);l.mood=choice(o,"expression",MOODS);l.ride=choice(o,"ride",RIDES);String like=word(o,"carriage",null);if(Catalog.retired(like)!=null)like=Catalog.retired(like).heirs().get(0);if(like!=null&&Catalog.known(like)&&!like.equals(l.base))l.carriage=like;
            // Looks saved before 2.6 name no figure and keep the one of their outfit.
            String form=string(o,"figure","");if(Catalog.figures().containsKey(form))l.shape=form;else if(!form.isEmpty())notes.add("Unknown figure "+clean(form,24));
            l.armor=!o.has("armor")||!o.get("armor").isJsonPrimitive()||o.get("armor").getAsBoolean();l.visor=choice(o,"visor",VISORS);l.measured=yes(o,"measured");
            if(o.has("bag")&&o.get("bag").isJsonObject()){var b=o.getAsJsonObject("bag");l.carry=choice(b,"carry",CARRIES);l.arm=choice(b,"arm",ARMS);l.strike=yes(b,"strike");if(b.has("strap")&&b.get("strap").isJsonPrimitive())l.strap=limit(b.get("strap").getAsFloat(),.7f,1.4f,1);}
            if(o.has("parasol")&&o.get("parasol").isJsonObject()){var u=o.getAsJsonObject("parasol");l.shade=choice(u,"carry",SHADES);l.grasp=choice(u,"hand",ARMS);}
            if(o.has("components")&&o.get("components").isJsonObject())for(var c:o.getAsJsonObject("components").entrySet()){
                if(!SLOT.contains(c.getKey())||!c.getValue().isJsonObject()){notes.add("Unknown component "+clean(c.getKey(),24));continue;}
                var q=c.getValue().getAsJsonObject();Piece p=new Piece();
                String slot=c.getKey(),from=word(q,"from",null),own=string(q,"asset","");boolean option=Catalog.OPTIONS.containsKey(slot),swapped=rest!=null&&from==null&&!option;
                // The identity of an asset stays, even if another outfit brings it one day.
                var at=Catalog.asset(own);Catalog.Retired gone=null;
                if(from!=null&&!from.equals(NONE)){
                    if(!at.isEmpty()&&at.get(0).slot().equals(slot)){String f=from;if(at.stream().noneMatch(a->a.outfit().equals(f)))from=at.get(0).outfit();}
                    else if(!option)gone=Catalog.retired(own)!=null?Catalog.retired(own):Catalog.retired(from);
                }
                if(gone!=null){notes.rest(gone);from=Catalog.heir(gone,slot);swapped=true;if(from==null)continue;}
                if(from!=null){
                    if(from.equals(NONE)||Catalog.source(from)&&(Catalog.known(from)||Catalog.has(from,slot))&&!Catalog.OPTIONS.containsKey(c.getKey())||Catalog.OPTIONS.getOrDefault(c.getKey(),List.of()).contains(from))p.from=from.equals(l.base)?null:from;
                    else notes.add("Unknown outfit "+from+" for "+c.getKey());
                }
                p.style=number(q,"style",-1,-1,1);
                if(q.has("dye")&&q.get("dye").isJsonObject())for(var d:q.getAsJsonObject("dye").entrySet()){
                    if(p.dye.size()>=24)break;
                    String v=d.getValue().isJsonPrimitive()?d.getValue().getAsString():"";
                    if(d.getKey().matches("[0-9]{1,4}")&&v.matches("#[0-9a-fA-F]{6}"))p.dye.put(Integer.parseInt(d.getKey()),Integer.parseInt(v.substring(1),16));
                }
                // The two hairstyles Winter Duchess had until 3.4.4 are found at their own places now.
                if(slot.equals("hair")&&(WAVES.equals(p.from)||"winter".equals(p.from))){if(p.style==0)p.from="violet";else{p.from=WAVES;if("winter".equals(word(q,"from",null)))rename(p,"winter",WAVES);}}
                if(!o.has("cloths"))recolor(p,word(q,"from",l.base),p.from==null?l.base:p.from,slot);
                if(q.has("move")&&q.get("move").isJsonArray()&&q.getAsJsonArray("move").size()==3){
                    var a=q.getAsJsonArray("move");p.x=limit(a.get(0).getAsFloat(),-3,3,0);p.y=limit(a.get(1).getAsFloat(),-3,3,0);p.z=limit(a.get(2).getAsFloat(),-3,3,0);}
                if(q.has("size")&&q.get("size").isJsonPrimitive())p.size=limit(q.get("size").getAsFloat(),.6f,1.5f,1);
                if(q.has("scale")&&q.get("scale").isJsonArray()&&q.getAsJsonArray("scale").size()==3){
                    var a=q.getAsJsonArray("scale");p.wide=limit(a.get(0).getAsFloat(),.6f,1.5f,1);p.high=limit(a.get(1).getAsFloat(),.6f,1.5f,1);p.deep=limit(a.get(2).getAsFloat(),.6f,1.5f,1);}
                if(q.has("turn")&&q.get("turn").isJsonArray()&&q.getAsJsonArray("turn").size()==3){
                    var a=q.getAsJsonArray("turn");p.pitch=limit(a.get(0).getAsFloat(),-45,45,0);p.yaw=limit(a.get(1).getAsFloat(),-45,45,0);p.roll=limit(a.get(2).getAsFloat(),-45,45,0);}
                p.locked=yes(q,"locked");
                // Colors and measures belonged to the piece that rests. Those of the face are hers.
                if(swapped){p.unplace();p.locked=false;if(slot.equals("face"))p.dye.headMap(2000).clear();else p.dye.clear();}
                if(!p.plain())l.pieces.put(c.getKey(),p);
            }
            if(rest==null){if(!o.has("since"))l.keep();if(!o.has("since")||o.get("since").getAsInt()<DRESSED)l.keepWaves();if(!o.has("since")||o.get("since").getAsInt()<CURLED)l.keepWinter();}
            return l;
        }catch(RuntimeException|StackOverflowError e){return null;}
    }
    private static final int DRESSED=43;
    /** What five presets wore until 3.1, as place and the outfit that has it. */
    private static final Map<String,Map<String,String>> BEFORE=Map.of("verdant",Map.of("face","violet","hair","a1_3_21"),"crimson",Map.of("face","violet","hair","rose"),"porcelain",Map.of("face","violet","hair","rose"),
        "celestial",Map.of("face","emerald"),"regentstately",Map.of("face","scarletregent","hair","scarletregent","fan","scarletregent"));
    /** Looks a player saved under a name of their own keep what they showed. A preset that is only adjusted takes the new face and hairstyle. */
    private void keep(){
        var old=BEFORE.get(base);if(old==null)return;boolean named=custom()||!name.equals(clean(Catalog.card(base).title(),32));
        old.forEach((slot,from)->{
            Piece p=pieces.get(slot);if(p!=null&&p.from!=null)return;boolean hair=slot.equals("hair");
            // The second hairstyle is the same as before. Colors that were chosen for the first one belong to it.
            if(hair&&(p!=null&&p.style>=0?p.style==0:!on(HAIR))||!named&&!(hair&&p!=null&&!p.dye.isEmpty()))return;
            if(p==null)p=edit(slot);p.from=from;if(hair&&base.equals("verdant"))rename(p,"verdant",from);
        });
    }
    /** The second hairstyle of the Crimson Noblewoman was the golden one of the violet gown until 3.4.2. A look with a name of its own that shows it keeps it, and so does one that dyed it. */
    private void keepWaves(){
        if(!base.equals("crimson"))return;Piece p=pieces.get("hair");boolean named=custom()||!name.equals(clean(Catalog.card(base).title(),32));
        if(p!=null&&p.from!=null||(p!=null&&p.style>=0?p.style==1:on(HAIR))||!named&&(p==null||p.dye.isEmpty()))return;
        if(p==null)p=edit("hair");p.from="violet";p.style=0;
    }
    private static final int CURLED=45;
    private static final String WAVES="a1_3_3";
    /** Winter Duchess wore winter waves and the golden waves of the violet gown until 3.4.4. A look with a name of its own keeps them, and so does one that dyed them. */
    private void keepWinter(){
        if(!base.equals("winter"))return;Piece p=pieces.get("hair");boolean named=custom()||!name.equals(clean(Catalog.card(base).title(),32));
        if(p!=null&&p.from!=null||!named&&(p==null||p.dye.isEmpty()))return;
        boolean first=p!=null&&p.style>=0?p.style==1:on(HAIR);if(p==null)p=edit("hair");
        if(first){p.from=WAVES;p.style=1;rename(p,"winter",WAVES);}else{p.from="violet";p.style=0;}
    }
    /** Dyes go from the cloths of one file to the same cloths in another. */
    private static void rename(Piece p,String was,String now){
        var a=Catalog.entry(was).cloths;var b=Catalog.entry(now).cloths;var made=new TreeMap<Integer,Integer>();
        p.dye.forEach((n,v)->{var c=a.get(n%1000);if(n>=2000||c==null){made.put(n,v);return;}
            for(var d:b.values())if(d.name().equals(c.name())&&d.fabric()==c.fabric()){made.put(n/1000*1000+d.number(),v);return;}});
        p.dye.clear();p.dye.putAll(made);
    }
    private static final int SEWN=24;
    /** The cloths of Scarlet Regent as they were numbered in 2.3. Its new gown sews other sheets, and its plain pieces became sources of their own. */
    private static final Map<Integer,String> REGENT=Map.of(5,"velvet",6,"cloths",7,"silks",9,"skin",10,"brocade",132,"trims_1",133,"trims_2",134,"trims_3",135,"trims_4");
    /** Dyes are saved by the number of the cloth. Those of 2.3 go to the cloth of the same name, or to its quarters if it is dyed by quarters now: each as much lighter or darker as 2.3 painted it. The fourth is gold or new and was never reached. */
    private static void recolor(Piece p,String was,String now,String slot){
        if(p.dye.isEmpty()||!"scarletregent".equals(was))return;
        var cloths=Catalog.entry(now).cloths;var made=new TreeMap<Integer,Integer>();
        for(int n:List.copyOf(p.dye.keySet())){
            String name=REGENT.get(n);if(name==null)continue;
            var same=cloths.values().stream().filter(c->c.name().equals(name)||c.name().matches(name+"_[1-3]")).toList();if(same.isEmpty())continue;
            int color=p.dye.remove(n);
            // The drops kept their old stones, which come after the new ones.
            if(n>=132)made.put(slot.equals("earrings")?same.get(same.size()-1).number():same.get(0).number(),color);
            else for(var c:same)made.put(c.number(),same.size()==1?color:shade(color,(float)Math.pow(bright(c.color())/(n==6?79f:117f),.8)));
        }
        p.dye.putAll(made);
    }
    private static float bright(int c){return .299f*(c>>16&255)+.587f*(c>>8&255)+.114f*(c&255);}
    private static int shade(int c,float by){int r=0;for(int k=16;k>=0;k-=8)r|=Math.min(255,Math.round((c>>k&255)*by))<<k;return r;}
    private static boolean yes(JsonObject o,String k){return o.has(k)&&o.get(k).isJsonPrimitive()&&o.get(k).getAsBoolean();}
    private static String string(JsonObject o,String k,String or){return o.has(k)&&o.get(k).isJsonPrimitive()?o.get(k).getAsString():or;}
    private static String word(JsonObject o,String k,String or){String s=string(o,k,or);return s!=null&&s.matches("-|[a-z0-9_]{1,40}")?s:or;}
    private static int number(JsonObject o,String k,int or,int lo,int hi){
        if(!o.has(k)||!o.get(k).isJsonPrimitive()||!o.getAsJsonPrimitive(k).isNumber())return or;
        double d=o.get(k).getAsDouble();return d>=lo&&d<=hi&&d==Math.rint(d)?(int)d:or;}
    private static int choice(JsonObject o,String k,String[] of){return Math.max(0,Arrays.asList(of).indexOf(string(o,k,of[0])));}
    private static float limit(float v,float lo,float hi,float or){return Float.isFinite(v)?round(Math.max(lo,Math.min(hi,v))):or;}
    /** Names are shown to other players. */
    static String clean(String s,int most){
        var b=new StringBuilder();
        s.codePoints().filter(c->c>=32&&c!=127&&c!=0xa7&&!Character.isISOControl(c)&&Character.getType(c)!=Character.FORMAT).limit(most).forEach(b::appendCodePoint);
        return b.toString().strip();
    }
    @Override public boolean equals(Object o){return o instanceof Look l&&l.wood==wood&&l.text().equals(text());}
    @Override public int hashCode(){return text().hashCode();}
}
