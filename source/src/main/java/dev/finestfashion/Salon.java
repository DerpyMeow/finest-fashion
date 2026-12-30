package dev.finestfashion;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.util.stream.IntStream;
import java.util.function.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.lwjgl.glfw.GLFW;
import static dev.finestfashion.Brush.*;

/**
 * The dressing salon. Everything on this page changes a draft, which is worn, saved or given to a mannequin only when the
 * player says so. The draft outlives the screen, so being called away never costs any work.
 */
final class Salon extends Screen {
    /** The walks as they stand on the page. Their saved numbers stay what they were. */
    private static final int[] WALK={0,2,1};
    /** Whom the clothes are for. */
    interface Guest {
        String title();
        /** What is worn now, or null. */
        Look look();
        void dress(Look l);
            /** Out of reach, removed or locked by its owner. */
        default boolean gone(){return false;}
        /** Adds pages that only this guest has. */
        default void page(Salon s){}
        /** Armor on display instead of real equipment. Returns where it ended. */
        default float armor(Salon s,float x,float y,float w){return y;}
        default boolean figure(){return false;}
        default Object key(){return "self";}
        default void prepare(Figure f){}
    }
    static final Guest SELF=new Guest(){
        public String title(){var p=Minecraft.m_91087_().f_91074_;return p==null?"yourself":p.m_36316_().getName();}
        public Look look(){return Closet.worn();}
        public void dress(Look l){Closet.wear(l);}
    };
    /** What stays when the salon closes. */
    static final class Session {
        Guest guest=SELF;Look draft;String clean="";final Deque<String> undo=new ArrayDeque<>(),redo=new ArrayDeque<>();String merge="";
        int shelf,page;final int[] last={11,0,3,15,7};final Map<Integer,String> chosen=new HashMap<>();final Deque<String> trail=new ArrayDeque<>();String slot="bodice",open="",part="Style",find="",search="",mood="",who="";final Map<String,Float> scroll=new HashMap<>();Chamber.View view=new Chamber.View();int act;boolean started,bare;
    }
    private static Session now=new Session();
    private static final Map<Object,Session> kept=new HashMap<>();
    /** A new world has other mannequins and another wardrobe. */
    static void forget(){now=new Session();kept.clear();figure=null;maid=null;armor=-1;Chamber.close();Portraits.close();}
    // The salon hides the world completely, yet the game would go on drawing all of it, with a shader pack even twice. So the level is
    // laid aside from the start of a frame until the screen is drawn. Every few seconds the world is drawn after all: its light and chunks are brought up to date there.
    private static net.minecraft.client.multiplayer.ClientLevel aside;private static boolean covers;private static long airing;
    static void curtain(){
        var mc=Minecraft.m_91087_();long t=System.nanoTime();if(aside!=null||!covers||mc.f_91073_==null||mc.m_91265_()!=null||!(mc.f_91080_ instanceof Salon))return;
        if(t-airing>4_000_000_000L){airing=t;return;}aside=mc.f_91073_;mc.f_91073_=null;
    }
    static void uncurtain(){if(aside!=null){Minecraft.m_91087_().f_91073_=aside;aside=null;}}
    /** The room is given back a minute after it was left. */
    private static int empty=-1;
    static void idle(){if(empty>0&&--empty==0){Chamber.close();maid=null;}}
    static void open(Object target){
        var mc=Minecraft.m_91087_();if(mc.f_91074_==null)return;
        Guest g=target instanceof Guest t?t:SELF;
        if(!now.guest.key().equals(g.key())){kept.put(now.guest.key(),now);now=kept.computeIfAbsent(g.key(),k->new Session());}
        now.guest=g;mc.m_91152_(new Salon());
    }
    private static Figure figure;private static Stylist maid;
    /** Photography: only the room, the lady and a few words that hide themselves. What was set before comes back afterwards. */
    private boolean photo;private float[] before;private int actBefore,lightBefore,snap;private long stirred;private float lastX,lastY;
    private final Brush b=new Brush();
    private float mx,my,wheel;private boolean press,held,inert;private int button;private String grab="",focus="",activate="";private float grabX,grabY;
    private final List<String> order=new ArrayList<>();private String tip="";private float born;private long opened=System.nanoTime();
    private String toast="";private long toasted;private Runnable dialog;private String dialogName="",field="",typing="";private int caret;private boolean all;private String dyeing="";private float hue,sat,val;
    private boolean leaving;

    Salon(){super(Component.m_237115_("finest_fashion.salon"));}
    @Override public boolean m_7043_(){return false;}
    @Override protected void m_7856_(){
        empty=-1;Chamber.prepare();if(figure==null)figure=new Figure();if(maid==null)maid=new Stylist();
        if(!now.started){now.started=true;Look l=now.guest.look();take(l==null?Look.preset(Catalog.ids().get(0)):l);now.bare=l==null&&now.guest.figure();if(now.guest.figure())now.page=8;now.view.jump();}
        figure.act=now.act;figure.plain();now.guest.prepare(figure);show();
    }
    private void show(){
        if(maid!=null)maid.forget();
        if(now.guest.figure())armor=-1;
        figure.avatar.set=armor<0?null:Gear.suit(armor);if(armor<0)figure.avatar.gear=Gear.NONE;if(armor<0&&now.guest.figure())now.guest.prepare(figure);
        if(!now.guest.figure()){figure.avatar.wear(shown());return;}
        // The same wood that stands in the world, never a living person.
        Look k=now.bare?Vitrine.bare():shown().copy();if(!now.bare)k.wood=1;figure.avatar.wear(k);
    }
    /** Shows shoes and stockings without the skirt over them. Only on the stage, and only while their page is open. */
    private static boolean peek;
    private Look shown(){if(!peek||now.page!=9)return now.draft;Look k=now.draft.copy();for(String s:new String[]{"skirt","underskirt","overskirt","drapery","flourish","bow"})k.edit(s).from=Look.NONE;return k;}
    private static int armor=-1;
    @Override public void m_86600_(){
        if(figure!=null){if(armor<0&&now.guest.figure())now.guest.prepare(figure);if(photo)figure.pose=pose;figure.tick();}if(maid!=null)maid.tick();Minstrel.tick(!leaving);
        var p=f_96541_.f_91074_;if(p==null)return;
        // Danger comes first. The draft waits.
        if(p.f_20916_>0||p.m_21224_()){p.m_5661_(Component.m_237115_("finest_fashion.salon.interrupted"),true);m_7379_();}
        else if(now.guest.gone()){p.m_5661_(Component.m_237115_("finest_fashion.salon.gone"),true);m_7379_();}
    }
    @Override public void m_7861_(){covers=false;airing=0;leaving=true;if(photo)develop();if(maid!=null)maid.leave();empty=1200;Taste.save();Portraits.settle();}
    @Override public void m_7379_(){f_96541_.m_91152_(null);}

    // ------------------------------------------------------------------ the draft
    private Look l(){return now.draft;}
    private void take(Look l){now.draft=l.copy();now.clean=now.draft.text();now.undo.clear();now.redo.clear();now.merge="";dyeing="";}
    private boolean dirty(){return !now.draft.text().equals(now.clean);}
    /** Every change goes through here. Changes with the same name in a row, such as one pull of a slider, are undone together. */
    void change(String merge,Runnable work){
        String before=now.draft.text();work.run();now.draft.tidy();if(before.equals(now.draft.text()))return;
        if(merge.isEmpty()||!merge.equals(now.merge)){now.undo.push(before);while(now.undo.size()>200)now.undo.removeLast();}
        now.merge=merge;now.redo.clear();now.bare=false;show();
        if(maid!=null)maid.tend(craft(merge),craft(merge).equals("color")?tint:-1);
    }
    /** What the stylist has to do with a change, and the color it was about. */
    private int tint=-1;
    private String craft(String merge){
        if(merge.startsWith("dye")||tint>=0&&merge.isEmpty()&&!dyeing.isEmpty())return "color";if(merge.equals("tailor"))return "tape";
        if(now.page==2)return "hair";if(now.page==11||merge.startsWith("fit")||merge.startsWith("strap"))return "tape";
        return switch(now.page){case 1,3->"jewel";case 6->"armor";case 10,12,13->"hem";case 9->now.slot.equals("nails")?"jewel":"hem";default->"gown";};
    }
    private void step(Deque<String> from,Deque<String> to){if(from.isEmpty())return;to.push(now.draft.text());now.draft=Look.parse(from.pop(),true);now.bare=false;now.merge="";dyeing="";show();Minstrel.sound(Minstrel.SILK);}
    /** Asks first if the draft would be lost. */
    private void guard(Runnable next){
        if(!dirty()){next.run();return;}
        ask("Unsaved changes","“"+l().name+"” has changes that are neither worn nor saved.",new String[]{"Save them","Discard","Stay here"},i->{
            if(i==0)save(next);else if(i==1)next.run();});
    }
    private void choose(Look l){guard(()->{take(l);now.bare=false;if(maid==null)show();else maid.bring(l.base,()->{show();Minstrel.sound(Minstrel.SILK);});});}
    private void say(String s){toast=s;toasted=System.nanoTime();}
    private void save(Runnable then){
        if(!l().custom()){name("Save as a look of your own",l().name.equals(Catalog.card(l().base).title())?"My "+l().name.replaceFirst("^The ",""):l().name,n->{Look c=l().copy();c.id=fresh();c.name=n;keep(c,then);});return;}
        keep(l().copy(),then);
    }
    private void keep(Look c,Runnable then){
        if(!Closet.save(c)){say("The wardrobe is full. "+Trunk.MOST+" looks fit in.");return;}
        now.draft=c.copy();now.clean=c.text();say("“"+c.name+"” is saved in your wardrobe");Minstrel.sound(Minstrel.CHIME);if(then!=null)then.run();
    }
    private static String fresh(){return "l"+Long.toString(System.currentTimeMillis(),36)+Integer.toString(new Random().nextInt(1296),36);}
    private void wear(){
        if(maid!=null)maid.hurry();if(now.bare){now.bare=false;show();}now.guest.dress(l().copy());now.clean=l().text();Minstrel.sound(Minstrel.CHIME);
        if(!now.guest.figure()){Notice.show(l(),l().name,"Now wearing");m_7379_();}else say("The mannequin is dressed");
    }

    // ------------------------------------------------------------------ input
    private float unit(){return b.k;}
    private void place(double x,double y){var w=f_96541_.m_91268_();mx=(float)(x*w.m_85441_()/w.m_85445_())/unit();my=(float)(y*w.m_85442_()/w.m_85446_())/unit();}
    @Override public void m_94757_(double x,double y){place(x,y);}
    @Override public boolean m_6375_(double x,double y,int n){place(x,y);press=held=true;button=n;grab="";grabX=mx;grabY=my;focus="";return true;}
    @Override public boolean m_6348_(double x,double y,int n){place(x,y);held=false;grab="";return true;}
    @Override public boolean m_7979_(double x,double y,int n,double dx,double dy){place(x,y);return true;}
    @Override public boolean m_6050_(double x,double y,double d){place(x,y);wheel+=(float)d;return true;}
    @Override public boolean m_5534_(char c,int m){
        if(field.isEmpty()||Character.isISOControl(c)||c==0xa7)return false;
        if(all){typing="";caret=0;all=false;}
        if(typing.length()<48){typing=typing.substring(0,caret)+c+typing.substring(caret);caret++;}return true;
    }
    @Override public boolean m_7933_(int key,int scan,int m){
        boolean ctrl=m_96637_();
        if(!field.isEmpty()){
            if(all&&(key==GLFW.GLFW_KEY_BACKSPACE||key==GLFW.GLFW_KEY_DELETE||ctrl&&key==GLFW.GLFW_KEY_V)){typing="";caret=0;}
            if(ctrl&&key==GLFW.GLFW_KEY_A){all=!typing.isEmpty();return true;}
            if(!ctrl||key==GLFW.GLFW_KEY_V)all=false;
            switch(key){
                case GLFW.GLFW_KEY_BACKSPACE->{if(caret>0){int n=ctrl?caret:1;typing=typing.substring(0,caret-n)+typing.substring(caret);caret-=n;}}
                case GLFW.GLFW_KEY_DELETE->{if(caret<typing.length())typing=typing.substring(0,caret)+typing.substring(caret+1);}
                case GLFW.GLFW_KEY_LEFT->caret=Math.max(0,caret-1);case GLFW.GLFW_KEY_RIGHT->caret=Math.min(typing.length(),caret+1);
                case GLFW.GLFW_KEY_HOME->caret=0;case GLFW.GLFW_KEY_END->caret=typing.length();
                case GLFW.GLFW_KEY_V->{if(ctrl){String s=Look.clean(f_96541_.f_91068_.m_90876_(),48);s=s.substring(0,Math.min(s.length(),48-typing.length()));typing=typing.substring(0,caret)+s+typing.substring(caret);caret+=s.length();}}
                case GLFW.GLFW_KEY_ENTER,GLFW.GLFW_KEY_KP_ENTER->{if(dialog!=null)activate="dialog0";field="";}
                case GLFW.GLFW_KEY_ESCAPE->{field="";if(dialog!=null)shut();}
                case GLFW.GLFW_KEY_TAB->field="";
                default->{}
            }
            return true;
        }
        if(photo&&dialog==null&&(key==GLFW.GLFW_KEY_ESCAPE||key==GLFW.GLFW_KEY_P)){develop();return true;}
        if(photo&&(ctrl||key==GLFW.GLFW_KEY_ENTER||key==GLFW.GLFW_KEY_SPACE||key==GLFW.GLFW_KEY_TAB)){if(key==GLFW.GLFW_KEY_ENTER||key==GLFW.GLFW_KEY_SPACE)snap=3;return true;}
        if(!photo&&key==GLFW.GLFW_KEY_P&&!ctrl&&dialog==null){pictures();return true;}
        if(key==GLFW.GLFW_KEY_ESCAPE){if(!dyeing.isEmpty())dyeing="";else if(dialog!=null)shut();else m_7379_();return true;}
        if(FinestFashion.Events.open.m_90832_(key,scan)&&dialog==null){m_7379_();return true;}
        if(ctrl&&dialog!=null)return true;
        if(ctrl&&key==GLFW.GLFW_KEY_Z){if(m_96638_())step(now.redo,now.undo);else step(now.undo,now.redo);return true;}
        if(ctrl&&key==GLFW.GLFW_KEY_Y){step(now.redo,now.undo);return true;}
        if(ctrl&&key==GLFW.GLFW_KEY_S&&dialog==null){save(null);return true;}
        if(key==GLFW.GLFW_KEY_TAB&&!order.isEmpty()){int i=order.indexOf(focus)+(m_96638_()?-1:1);focus=order.get(Math.floorMod(i,order.size()));return true;}
        if(key==GLFW.GLFW_KEY_ENTER||key==GLFW.GLFW_KEY_KP_ENTER||key==GLFW.GLFW_KEY_SPACE){if(!focus.isEmpty())activate=focus;return true;}
        if(key==GLFW.GLFW_KEY_BACKSPACE&&dialog==null){back();return true;}
        float s=m_96638_()?1:0;
        switch(key){
            case GLFW.GLFW_KEY_LEFT->{if(focus.startsWith("~"))activate=focus+"-";else now.view.turn(-15,0);}
            case GLFW.GLFW_KEY_RIGHT->{if(focus.startsWith("~"))activate=focus+"+";else now.view.turn(15,0);}
            case GLFW.GLFW_KEY_UP->{if(s>0)now.view.move(0,.12f);else now.view.turn(0,6);}
            case GLFW.GLFW_KEY_DOWN->{if(s>0)now.view.move(0,-.12f);else now.view.turn(0,-6);}
            case GLFW.GLFW_KEY_EQUAL,GLFW.GLFW_KEY_KP_ADD->now.view.zoom(.85f);case GLFW.GLFW_KEY_MINUS,GLFW.GLFW_KEY_KP_SUBTRACT->now.view.zoom(1.18f);
            case GLFW.GLFW_KEY_HOME->now.view.aim(0,4,4.25f,1.02f);
            default->{return super.m_7933_(key,scan,m);}
        }
        return true;
    }

    // ------------------------------------------------------------------ building blocks
    private boolean over(float x,float y,float w,float h){return !inert&&mx>=x&&mx<x+w&&my>=y&&my<y+h&&b.seen(mx,my,.01f,.01f);}
    /** Whether something is used at this moment, by mouse or by keyboard. */
    private boolean hit(String id,float x,float y,float w,float h){
        if(inert)return false;
        if(b.seen(x,y,w,h))order.add(id);
        if(activate.equals(id)){activate="";Minstrel.sound(Minstrel.TAP);return true;}
        if(press&&button==0&&over(x,y,w,h)){press=false;grab=id;Minstrel.sound(Minstrel.TAP);return true;}
        return false;
    }
    private void ring(String id,float x,float y,float w,float h){if(focus.equals(id)&&!inert)b.frame("focus",x-5,y-5,w+10,h+10,16,WHITE);}
    boolean button(String id,String text,String icon,float x,float y,float w,float h,boolean on,boolean able,String hint){
        boolean hover=able&&over(x,y,w,h),hit=able&&hit(id,x,y,w,h);
        b.frame(!able?"button_off":on?"button_on":hover?"button_hover":"button",x,y,w,h,14,WHITE);ring(id,x,y,w,h);
        int c=!able?0x90805a38:on?CREAM:INK;float size=Math.min(20,h*.44f),is=icon==null?0:Math.min(h*.62f,34);String s=text==null?"":b.fit(text,w-22-(icon==null?0:is+4),size,PLAIN);
        float total=b.width(s,size,PLAIN)+(icon==null?0:is+(s.isEmpty()?0:6)),at=x+(w-total)/2;
        if(icon!=null){b.icon(icon,at,y+(h-is)/2,is,c);at+=is+6;}
        b.text(s,at,y+h/2+size*.33f,size,PLAIN,c);
        if(over(x,y,w,h)&&hint!=null)tip=hint;return hit;
    }
    boolean chip(String id,String text,float x,float y,float w,boolean on){
        boolean hit=hit(id,x,y,w,32);b.frame(on?"chip_on":"chip",x,y,w,32,15,over(x,y,w,32)&&!on?0xffffffff:on?WHITE:0xe8ffffff);ring(id,x,y,w,32);b.center(text,x+w/2,y+21.5f,17,PLAIN,on?CREAM:INK);return hit;
    }
    /** Choices side by side, in as many lines as they need. Returns the height. */
    float chips(String id,String[] names,IntPredicate on,IntConsumer pick,float x,float y,float w){
        // One line if they can be moved together a little.
        float all=-4;for(String n:names)all+=b.width(n,17,PLAIN)+27;float pad=all>w&&all-names.length*13<=w?23-(all-w)/names.length-.1f:23;
        float at=x,top=y;for(int i=0;i<names.length;i++){float s=b.width(names[i],17,PLAIN)+pad;if(at+s>x+w+1&&at>x){at=x;top+=37;}if(chip(id+i,names[i],at,top,s,on.test(i)))pick.accept(i);at+=s+4;}return top-y+40;
    }
    boolean toggle(String id,String text,boolean on,float x,float y,float w,boolean able){
        boolean hit=able&&hit(id,x,y,w,38);if(over(x,y,w,38)&&able)b.fill(x-4,y,w+8,38,0x24b78014);ring(id,x,y,w,38);
        b.text(b.fit(text,w-84,19,PLAIN),x+2,y+25,19,PLAIN,able?INK:0x90805a38);b.piece(on?"toggle_on":"toggle_off",x+w-68,y+2,66,35.5f,able?WHITE:0x70ffffff);return hit;
    }
    /** Returns the new value, or NaN while nothing changes. */
    float slider(String id,String text,String value,float v,float x,float y,float w){
        b.text(text,x+2,y+16,17,PLAIN,INK);b.text(value,x+w-2-b.width(value,16,ITALIC),y+16,16,ITALIC,SOFT);
        float t=y+24;String me="~"+id;boolean down=hit(me,x,t-4,w,26);if(down)activate="";ring(me,x,t-2,w,22);
        b.frame("track",x,t+3,w,12,5,WHITE);if(v>.01f)b.frame("track_on",x,t+3,Math.max(12,14+(w-14)*v),12,5,WHITE);b.piece("knob",x+(w-26)*v-3,t-7,32,32,WHITE);
        if(activate.equals(me+"-")||activate.equals(me+"+")){float n=Math.max(0,Math.min(1,v+(activate.endsWith("+")?.05f:-.05f)));activate="";return n;}
        if(grab.equals(me)&&held){float n=Math.max(0,Math.min(1,(mx-x-13)/(w-26)));if(Math.abs(n-v)>.0005f)return n;}
        return Float.NaN;
    }
    void heading(String s,float x,float y,float w){b.text(s,x,y+20,22,BOLDER,ACCENT);float t=b.width(s,22,BOLDER);b.fade(x+t+12,y+13,w-t-12,1.6f,0xffb78014,0x28b78014,0x28b78014,0xffb78014);}
    private static final int PLAIN=Quill.PLAIN,BOLDER=Quill.BOLD,ITALIC=Quill.ITALIC,HAND=Quill.HAND;
    /** The page that scrolls has nothing to show yet, as the next look is still being made. */
    private boolean waiting;
    /** A part of a page that scrolls. content draws from a height and returns where it ended. */
    private String sought="";
    private void scroll(String id,float x,float y,float w,float h,DoubleUnaryOperator content){
        float at=now.scroll.getOrDefault(id,0f);waiting=false;b.clip(x,y,w,h);float end=(float)content.applyAsDouble(y-at),all=end-(y-at);b.unclip();float most=Math.max(0,all-h);
        // One line of text is shorter than the list that comes back. The place in the list is kept for it.
        if(waiting){waiting=false;if(over(x,y,w,h)&&wheel!=0){now.scroll.put(id,Math.max(0,at-wheel*92));wheel=0;}return;}
        if(over(x,y,w,h)&&wheel!=0){at-=wheel*92;wheel=0;}
        if(most>0){float bar=Math.max(40,h*h/all),bx=x+w-9,by=y+(h-bar)*(at/most);b.frame("track",bx,y,9,h,4,0xb0ffffff);
            if(!inert&&press&&mx>=bx-6&&mx<bx+14&&my>=y&&my<y+h){press=false;grab="bar"+id;}
            if(grab.equals("bar"+id)&&held)at=(my-y-bar/2)/(h-bar)*most;b.frame("button_on",bx-2,by,13,bar,6,WHITE);}
        // The chosen thing stays in view when the keyboard walks through a long page.
        now.scroll.put(id,Math.max(0,Math.min(most,at)));
    }
    private void portrait(Portraits.Cell c,float x,float y,float w,float h){
        if(c==null){float t=(System.nanoTime()/1e9f)%1.6f/1.6f;b.icon("gown",x+w/2-24,y+h/2-24,48,(int)(40+40*Math.sin(t*Math.PI*2))<<24|0x7a5a3a);return;}
        b.image(c.texture(),x,y,w,h,c.u0(),c.v0(),c.u1(),c.v1(),WHITE);
    }

    // ------------------------------------------------------------------ the page
    @Override public void m_88315_(GuiGraphics g,int px,int py,float partial){
        uncurtain();g.m_280262_();var w=f_96541_.m_91268_();int pw=w.m_85441_(),ph=w.m_85442_();order.clear();tip="";
        float k=Math.max(.42f,Math.min(ph/1080f,pw/1660f))*Taste.page;partial=f_96541_.m_91296_();boolean room=Brush.open()&&Chamber.ready();
        float alive=(System.nanoTime()-opened)/1e9f;
        if(room){if(born==0){born=alive;Chamber.set(Taste.light);}Chamber.paint(now.view,figure,maid,partial,Taste.light,Taste.ambience);Portraits.work();Portraits.settle();}
        b.begin(k,pw,ph);
        try{
            if(!room){b.fill(0,0,b.w,b.h,0xff1d120b);b.center(Chamber.failed()?"The chamber could not be opened on this graphics card.":"The chamber is being prepared…",b.w/2,b.h/2,28,ITALIC,0xffe9d7b0);if(Chamber.failed())plainRoom(partial);}
            if(room||Chamber.failed()){
                float in=Math.min(1,(alive-born)*2.2f);b.alpha=in;inert=dialog!=null||in<.3f;
                if(photo)studio();else{b.fade(0,b.h-150,b.w,150,0,0,0x70180c06,0x70180c06);top();left();right();bottom();inert=false;colors();}
                if(dialog!=null){b.fill(0,0,b.w,b.h,0x78180c06);dialog.run();}
                stage();if(born>0&&alive-born<.5f)b.fill(0,0,b.w,b.h,(int)(255*(1-(alive-born)*2))<<24|0x1d120b);
            }
            hint();
            covers=true;airing=airing==0?System.nanoTime():airing;
        }finally{b.end();press=false;wheel=0;activate="";g.m_280262_();}
    }
    /** Without the chamber the lady still stands on the page. */
    private void plainRoom(float partial){}
    /** What nothing else took belongs to the room: turning, moving and coming closer. */
    private void stage(){
        if(dialog!=null){wheel=0;return;}
        if(press){press=false;grab="stage";grabX=mx;grabY=my;dyeing="";}
        if(grab.equals("stage")&&held){float dx=mx-grabX,dy=my-grabY;grabX=mx;grabY=my;if(button==0)now.view.turn(-dx*.38f,dy*.24f);else now.view.move(-dx*.0021f*now.view.far/4,dy*.0024f*now.view.far/4);}
        if(wheel!=0){now.view.zoom((float)Math.pow(.86,wheel));wheel=0;}
    }
    private void hint(){
        if(!tip.isEmpty()&&grab.isEmpty()){var lines=b.wrap(tip,340,17,PLAIN);float w=0;for(String s:lines)w=Math.max(w,b.width(s,17,PLAIN));float h=lines.size()*22+20,x=Math.min(b.w-w-44,mx+16),y=my+26+h>b.h?my-h-12:my+26;b.frame("note",x,y,w+36,h,14,WHITE);for(int i=0;i<lines.size();i++)b.text(lines.get(i),x+18,y+27+i*22,17,PLAIN,0xfff3e4c6);}
        float t=(System.nanoTime()-toasted)/1e9f;if(!toast.isEmpty()&&t<3.6f){b.alpha=Math.min(1,Math.min(t*5,(3.6f-t)*2));float w=b.width(toast,21,ITALIC)+64;b.frame("note",b.w/2-w/2,132,w,52,18,WHITE);b.center(toast,b.w/2,165,21,ITALIC,0xfff3e4c6);b.alpha=1;}
    }
    private float side(){return Math.min(470,b.w*.30f);}
    private void top(){
        float c=b.w/2,w=Math.min(620,b.w-2*side()-150);b.piece("ribbon",c-w/2,10,w,w*.121f,WHITE);b.center("The Dressing Salon",c,10+w*.079f,w*.058f,HAND,INK);
        String s=now.guest.figure()?now.guest.title().equals("wooden mannequin")?"Dressing the wooden mannequin":"Dressing the mannequin “"+now.guest.title()+"”":"Dressing "+now.guest.title();float t=b.width(s,18,ITALIC)+40;b.frame("chip",c-t/2,16+w*.108f,t,30,14,0xf0ffffff);b.center(s,c,16+w*.108f+20.5f,18,ITALIC,INK);
        float x=b.w-side()-20;if(button("gear",null,"gear",x-56,18,46,46,false,true,"Settings of the salon and of the mod"))settings();
        x=side()+20;if(button("close",null,"close",x+10,18,46,46,false,true,"Leave the salon. Your draft waits for you here."))m_7379_();
        if(button("photo",null,"camera",b.w-side()-20-112,18,46,46,false,true,"Photography: hides the pages and lets her pose (P)"))pictures();
    }

    // ------------------------------------------------------------------ left: the wardrobe
    private static final String[] SHELVES={"Presets","My looks","Favorites","Rotation"},MOODS=moods();
    /** Only what the wardrobe holds now. */
    private static String[] moods(){var out=new ArrayList<String>(List.of("All"));for(String m:new String[]{"Court","Garden","Day","Night","Winter","Couture","Evening","Bridal"})if(Catalog.ids().stream().anyMatch(o->Catalog.card(o).mood().equals(m.toLowerCase(Locale.ROOT))))out.add(m);return out.toArray(new String[0]);}
    private static final String[] WHO=IntStream.range(0,Catalog.PEOPLE.length).filter(i->Catalog.ids().stream().anyMatch(o->Catalog.card(o).person()==i)).mapToObj(i->Catalog.PEOPLE[i]).toArray(String[]::new);
    private void left(){
        float x=16,y=16,w=side(),h=b.h-32;b.frame("panel",x,y,w,h,104,WHITE);if(over(x,y,w,h)&&press&&button!=0)press=false;
        float ix=x+30,iw=w-60;b.center("Wardrobe",x+w/2,y+58,40,HAND,INK);b.piece("divider",x+w/2-130,y+65,260,26,WHITE);
        float q=(iw-9)/4;for(int i=0;i<4;i++)if(tab("shelf"+i,SHELVES[i],ix+i*(q+3),y+94,q,now.shelf==i)){now.shelf=i;Minstrel.sound(Minstrel.PAGE);}
        float t=y+142;
        if(now.shelf!=3){
            search(ix,t,iw);t+=46;
            if(now.shelf==0){t+=chips("mood",MOODS,i->now.mood.equals(i==0?"":MOODS[i].toLowerCase(Locale.ROOT)),i->now.mood=i==0?"":MOODS[i].toLowerCase(Locale.ROOT),ix,t,iw);
                String[] who=WHO;t+=chips("who",who,i->now.who.equals(who[i]),i->now.who=now.who.equals(who[i])?"":who[i],ix,t,iw);}
        }
        float end=y+h-(now.shelf==1?130:80);float from=t+4;
        scroll("shelf"+now.shelf,ix-6,from,iw+16,end-from,now.shelf==3?v->rotation(ix,(float)v,iw):v->cards(ix,(float)v,iw));
        t=y+h-(now.shelf==1?122:72);
        if(now.shelf==1){float z=(iw-8)/2;if(button("import","Import","import",ix,t,z,42,false,true,"Add a look from the clipboard or from a file"))imports();if(button("export","Export","export",ix+z+8,t,z,42,false,true,"Share the look on the stage as text or as a file"))exports();t+=50;}
        if(button("none",now.guest.figure()?"Undress the mannequin":"Wear no outfit","person",ix,t,iw,42,false,now.guest.look()!=null,now.guest.figure()?"Bare wood":"Back to your own skin. Nothing is lost."))guard(()->{now.guest.dress(null);if(now.guest.figure()){now.bare=true;show();}Look keep=l();now.clean=keep.text();say(now.guest.figure()?"The mannequin stands bare":"You are in your own clothes again");});
    }
    private boolean tab(String id,String s,float x,float y,float w,boolean on){boolean hit=hit(id,x,y,w,38);b.frame(on?"button_on":over(x,y,w,38)?"button_hover":"button",x,y,w,38,12,WHITE);ring(id,x,y,w,38);b.center(b.fit(s,w-8,17,PLAIN),x+w/2,y+25,17,PLAIN,on?CREAM:INK);return hit;}
    private void search(float x,float y,float w){now.search=search("search","Search",now.search,x,y,w);}
    /** A field that narrows a list. Returns what stands in it. */
    private String search(String id,String empty,String s,float x,float y,float w){
        b.frame("field",x,y,w,38,12,WHITE);b.icon("search",x+6,y+5,28,SOFT);boolean mine=field.equals(id);
        if(hit(id,x,y,w-(s.isEmpty()?0:38),38)){field=id;typing=s;caret=typing.length();all=false;mine=true;}else if(mine&&press&&!over(x,y,w,38)){field="";mine=false;}
        if(mine)s=typing;ring(id,x,y,w,38);b.text(s.isEmpty()&&!mine?empty:b.fit(s,w-84,18,PLAIN),x+40,y+25,18,s.isEmpty()&&!mine?ITALIC:PLAIN,s.isEmpty()?SOFT:INK);if(mine)cursor(x+40,y+8,18);
        if(!s.isEmpty()){if(hit("clear"+id,x+w-34,y+4,30,30)){s=typing="";caret=0;}b.icon("close",x+w-32,y+6,26,SOFT);}return s;
    }
    private void cursor(float x,float y,float size){caret=Math.min(caret,typing.length());if((System.nanoTime()/500_000_000L)%2==0)b.fill(x+b.width(typing.substring(0,caret),size,PLAIN),y,1.6f,size*1.2f,INK);}
    private List<Look> shelf(){
        var t=Closet.trunk;var out=new ArrayList<Look>();
        if(now.shelf==0)for(String id:Catalog.ids()){Look l=t.look(id);if(l!=null)out.add(l);}
        if(now.shelf==1)out.addAll(t.saved.values());
        if(now.shelf==2)for(String k:t.favorites){Look l=t.look(k);if(l!=null)out.add(l);}
        String find=now.search.toLowerCase(Locale.ROOT).strip();
        out.removeIf(l->{var c=Catalog.card(l.base);if(now.shelf==0&&!now.mood.isEmpty()&&!c.mood().equals(now.mood)||now.shelf==0&&!now.who.isEmpty()&&!Catalog.PEOPLE[c.person()].equals(now.who))return true;
            return !find.isEmpty()&&!(l.name+" "+c.title()+" "+Catalog.PEOPLE[c.person()]+" "+c.mood()).toLowerCase(Locale.ROOT).contains(find);});
        return out;
    }
    private double cards(float x,float y,float w){
        var list=shelf();var t=Closet.trunk;
        if(list.isEmpty()){String s=now.search.isEmpty()?now.shelf==1?"Nothing here yet. Change a preset and choose “Save as my look”.":now.shelf==2?"Touch the heart on a look to keep it here.":"No preset matches.":"Nothing by that name.";b.piece("crest",x+w/2-105,y+16,210,91,0xc0ffffff);float at=y+140;for(String line:b.wrap(s,w-40,19,ITALIC)){b.center(line,x+w/2,at,19,ITALIC,SOFT);at+=26;}return at;}
        float gap=8,cw=(w-2*gap)/3,ch=cw*1.33f+44;
        for(int i=0;i<list.size();i++){
            Look l=list.get(i);String key=Trunk.key(l);float cx=x+i%3*(cw+gap),cy=y+4+i/3*(ch+gap);if(!b.seen(cx,cy,cw,ch))continue;
            boolean on=key.equals(Trunk.key(now.draft)),hover=over(cx,cy,cw,ch);boolean liked=t.favorites.contains(key),turning=t.rotation.contains(key);
            boolean heart=over(cx+cw-34,cy+4,30,30),pin=over(cx+4,cy+4,30,30);
            if(heart){if(hit("heart"+key,cx+cw-34,cy+4,30,30)){if(liked)t.favorites.remove(key);else t.favorites.add(key);Closet.lists();}tip=liked?"Remove from favorites":"Add to favorites";}
            else if(pin){if(hit("pin"+key,cx+4,cy+4,30,30)){if(turning)t.rotation.remove(key);else t.rotation.add(key);Closet.lists();}tip=turning?"In the rotation of the two outfit keys. Touch to take it out.":"Add to the rotation of the two outfit keys";}
            else if(hit("card"+key,cx,cy,cw,ch))choose(l);
            b.frame(on?"card_on":hover?"card_hover":"card",cx,cy,cw,ch,18,WHITE);ring("card"+key,cx,cy,cw,ch);portrait(Portraits.get(l),cx+5,cy+6,cw-10,(cw-10)*1.333f);
            if(liked||hover)b.icon(liked?"heart_on":"heart",cx+cw-32,cy+6,26,liked?ACCENT:0xb0754a22);if(turning||hover)b.icon("pin",cx+6,cy+6,24,turning?GOLD:0x80754a22);
            if(key.equals(t.worn)&&!now.guest.figure()){b.piece("knob",cx+cw-34,cy+cw*1.33f-26,30,30,WHITE);b.icon("check",cx+cw-30,cy+cw*1.33f-22,22,ACCENT);}
            var lines=b.wrap(l.name,cw-10,15.5f,PLAIN);for(int n=0;n<Math.min(2,lines.size());n++)b.center(n==1&&lines.size()>2?b.fit(lines.get(1)+" "+lines.get(2),cw-10,15.5f,PLAIN):b.fit(lines.get(n),cw-10,15.5f,PLAIN),cx+cw/2,cy+ch-(lines.size()>1?26:17)+n*17,15.5f,PLAIN,INK);
        }
        return y+8+(list.size()+2)/3*(ch+gap);
    }
    private double rotation(float x,float y,float w){
        var r=Closet.trunk.rotation;for(String line:b.wrap("The keys for the previous and the next outfit walk through this list.",w,17,ITALIC)){y+=21;b.text(line,x,y,17,ITALIC,SOFT);}y+=12;
        boolean none=r.contains("none");if(toggle("rnone","Also my own skin",none,x,y,w,true)){if(none)r.remove("none");else r.add("none");Closet.lists();}y+=46;
        String on=Closet.trunk.worn.isEmpty()?"none":Closet.trunk.worn;int here=r.indexOf(on),count=(int)r.stream().filter(k->k.equals("none")||Closet.trunk.has(k)).count();
        b.text(count==0?"":count==1?"One outfit":count+" outfits"+(here>=0?", number "+(here+1)+" is worn now":""),x,y+14,16.5f,PLAIN,INK);y+=24;
        float rh=92;int from=-1,to=-1;
        for(int i=0;i<r.size();i++){
            String key=r.get(i);Look l=Closet.trunk.look(key);if(!b.seen(x,y,w,rh)){y+=rh+6;continue;}
            boolean worn=key.equals(on),stage=l!=null&&key.equals(Trunk.key(now.draft)),pulled=grab.equals("rcard"+key)&&held;
            boolean up=over(x+w-40,y+8,34,24),down=over(x+w-40,y+34,34,24),out=over(x+w-40,y+61,34,26);
            if(up){if(hit("rup"+key,x+w-40,y+8,34,24)&&i>0){from=i;to=i-1;}tip="Earlier";}else if(down){if(hit("rdown"+key,x+w-40,y+34,34,24)&&i<r.size()-1){from=i;to=i+1;}tip="Later";}
            else if(out){if(hit("rout"+key,x+w-40,y+61,34,26)){r.remove(i);Closet.lists();return y+rh;}tip="Take it out of the rotation";}
            else if(hit("rcard"+key,x,y,w-44,rh)){if(l!=null&&!stage)choose(l);}
            // Pulled up or down, a card changes places with its neighbours.
            if(pulled&&Math.abs(my-grabY)>14){if(my<y-4&&i>0){from=i;to=i-1;}else if(my>y+rh+4&&i<r.size()-1){from=i;to=i+1;}}
            b.frame(stage?"card_on":over(x,y,w-44,rh)?"card_hover":"card",x,y,w,rh,16,pulled?0xd0ffffff:WHITE);ring("rcard"+key,x,y,w,rh);
            float ph=rh-12,pw=ph*.75f;if(l!=null)portrait(Portraits.get(l),x+32,y+6,pw,ph);else b.icon("person",x+32+pw/2-20,y+rh/2-20,40,SOFT);
            b.center(""+(i+1),x+17,y+rh/2+7,20,ITALIC,worn?ACCENT:SOFT);float tx=x+pw+44,tw=w-pw-94;
            var lines=b.wrap(l==null?"My own skin":l.name,tw,18,PLAIN);for(int n=0;n<Math.min(2,lines.size());n++)b.text(b.fit(n==1&&lines.size()>2?lines.get(1)+" "+lines.get(2):lines.get(n),tw,18,PLAIN),tx,y+30+n*20,18,PLAIN,INK);
            String state=worn&&stage?"worn, and on the stage":worn?"worn now":stage?"on the stage":l!=null&&l.custom()?"your own look":l==null?"":Catalog.PEOPLE[Catalog.card(l.base).person()];b.text(state,tx,y+30+Math.min(2,lines.size())*20,16,ITALIC,worn?ACCENT:stage?GOLD:SOFT);
            if(worn){b.piece("knob",x+32+pw-20,y+ph-20,28,28,WHITE);b.icon("check",x+32+pw-17,y+ph-17,22,ACCENT);}
            b.icon("up",x+w-36,y+7,26,i>0?up?ACCENT:INK:0x50754a22);b.icon("down",x+w-36,y+33,26,i<r.size()-1?down?ACCENT:INK:0x50754a22);b.icon("close",x+w-36,y+61,26,ACCENT);y+=rh+6;
        }
        if(from>=0){Collections.swap(r,from,to);Closet.lists();Minstrel.sound(Minstrel.TAP);}
        y+=4;String mine=Trunk.key(now.draft);boolean kept=l().custom()?Closet.trunk.has(mine):true;
        if(button("radd",r.contains(mine)?"The look on the stage is in it":"Add the look on the stage","pin",x,y,w,42,false,!r.contains(mine)&&kept,kept?null:"Save the look first")){r.add(mine);Closet.lists();}y+=48;
        if(r.isEmpty()){b.text("The rotation is empty.",x,y+22,18,ITALIC,SOFT);y+=30;}
        float z=(w-8)/2;if(button("rall","All presets",null,x,y+6,z,40,false,true,null)){for(String id:Catalog.ids())if(!r.contains(id))r.add(id);Closet.lists();}
        if(button("rclear","Empty",null,x+z+8,y+6,z,40,false,!r.isEmpty(),null)){r.clear();Closet.lists();}
        return y+56;
    }

    // ------------------------------------------------------------------ right: the look
    /** The pages, by their numbers, with the pieces that belong to each. The numbers never change. How they are arranged stands in GROUP. */
    private static final String[] PAGES={"This outfit","Face","Hair","Hats & jewels","Top","Gloves","Armor","Movement","Mannequin","Shoes","Handheld","Figure","Skirts","Bows & trims","Fans","Colors","Changes"};
    private static final String[][] SLOTS={{},{},{},{"headwear","veil","earrings","necklace"},{"bodice","jacket","collar","sleeves","waist","ornament"},{"gloves","stole","handpiece"},{},{},{},{"shoes","hosiery","nails"},{"handbag","umbrella"},{},{"skirt","underskirt","overskirt","drapery"},{"flourish","bow","ribbons"},{"fan"},{},{}};
    private static final String[] GROUPS={"Character","Clothing","Accessories","Finishing","Movement"},EMBLEM={"person","gown","bag","drop","walk"},ABOUT={"Who she is: figure, face and hair","The outfit and every piece of it","Hats and jewels, gloves and wraps, fans, handbags and umbrellas, shoes","The colors of the whole outfit, your armor, and what you have changed","How she stands, walks, runs and rides"};
    private static final int[][] GROUP={{11,1,2},{0,4,12,13},{3,5,14,10,9},{15,6,16},{7,8}};
    static String slotName(String s){return switch(s){case "headwear"->"Headwear";case "veil"->"Veil";case "earrings"->"Earrings";case "necklace"->"Necklace";case "bodice"->"Bodice";case "collar"->"Collar";case "waist"->"Waist";case "ornament"->"Ornament";
        case "sleeves"->"Sleeves";case "jacket"->"Jacket";case "handbag"->"Handbag";case "umbrella"->"Umbrella";case "underskirt"->"Underskirt";case "skirt"->"Skirt";case "overskirt"->"Overskirt";case "drapery"->"Drapery";case "flourish"->"Flourish";case "bow"->"Bow";case "gloves"->"Gloves";case "stole"->"Stole or wrap";case "handpiece"->"Muff or cord";
        case "ribbons"->"Ribbons";case "fan"->"Fan";case "shoes"->"Shoes";case "hosiery"->"Stockings";case "nails"->"Nails";case "face"->"Face";default->"Hair";};}
    private void right(){
        float w=side(),x=b.w-w-16,y=16,h=b.h-32;b.frame("panel",x,y,w,h,104,WHITE);if(over(x,y,w,h)&&press&&button!=0)press=false;
        float ix=x+30,iw=w-60;Look l=l();var card=Catalog.card(l.base);
        b.center(b.fit(l.name,iw-96,34,HAND),x+w/2,y+56,34,HAND,INK);if(l.custom()){float t=b.width(b.fit(l.name,iw-96,34,HAND),34,HAND)/2;if(hit("rename",x+w/2+t+4,y+30,34,34))name("A new name",l.name,n->change("",()->l().name=n));b.icon("edit",x+w/2+t+8,y+36,24,SOFT);}
        b.center((l.custom()?"your own look, from "+card.title():Catalog.PEOPLE[card.person()])+(dirty()?"  ·  changed":""),x+w/2,y+80,17,ITALIC,dirty()?ACCENT:SOFT);
        if(activate.matches("page\\d+")){int i=Integer.parseInt(activate.substring(4));activate="";if(i<PAGES.length)go(i);}
        if(now.page==8&&!now.guest.figure()||now.page>=PAGES.length)now.page=0;
        float t=y+92;int g=group(now.page);float q=(iw-16)/5;
        for(int k=0;k<5;k++)if(emblem("group"+k,GROUPS[k],EMBLEM[k],ix+k*(q+4),t,q,g==k,ABOUT[k])&&k!=g)go(k==4&&now.guest.figure()?8:now.last[k]);
        t+=58;g=group(now.page);var leaves=GROUP[g];int n=g==4&&!now.guest.figure()?1:leaves.length;
        if(n>1){leaves(leaves,ix,t,iw);t+=42;}
        var slots=SLOTS[now.page];if(slots.length==0)now.open="";else if(!List.of(slots).contains(now.open))now.open=chosen(now.page);if(slots.length>0)now.slot=now.open;
        boolean ready=figure.ready();if(slots.length>1)t=pick(slots,ix,t,iw);if(!now.open.isEmpty()||now.page==2)t=card(now.page==2?"hair":now.open,ix,t,iw);
        if(ready)offered=parts();var parts=now.page==2||!now.open.isEmpty()?offered:List.<String>of();if(!parts.contains(now.part))now.part="Style";
        if(parts.size()>1){q=(iw-(parts.size()-1)*4)/parts.size();for(int k=0;k<parts.size();k++){String s=parts.get(k);if(tab("part"+s,s,ix+k*(q+4),t,q,now.part.equals(s))){now.part=s;dyeing="";}}t+=43;}
        t+=3;float end=y+h-132;String id="page"+now.page+now.open+now.part+(now.find.isEmpty()?"":"?");if(!now.find.equals(sought)){sought=now.find;if(!sought.isEmpty())now.scroll.remove(id);}
        scroll(id,ix-6,t,iw+16,end-t,v->{float f=(float)v;return switch(now.page){case 1->face(ix,f,iw);case 2->hair(ix,f,iw);case 3,4,5,9,10,12,13,14->now.open.equals("hosiery")||now.open.equals("nails")?legs(ix,f,iw):now.open.equals("handbag")?bags(ix,f,iw):piece(ix,f,iw);
            case 6->armor(ix,f,iw);case 7->movement(ix,f,iw);case 8->{under=f;pageX=ix;pageW=iw;now.guest.page(this);yield under;}case 11->figures(ix,f,iw);case 15->palette(ix,f,iw);case 16->changes(ix,f,iw);default->overview(ix,f,iw);};});
        float z=46;t=y+h-124;
        if(button("undo",null,"undo",ix,t,z,44,false,!now.undo.isEmpty(),"Undo (Ctrl+Z)"))step(now.undo,now.redo);if(button("redo",null,"redo",ix+z+6,t,z,44,false,!now.redo.isEmpty(),"Do it again (Ctrl+Y)"))step(now.redo,now.undo);
        boolean own=l.custom()||!l.equals(Look.preset(l.base));if(button("reset",null,"reset",ix+2*(z+6),t,z,44,false,own,"Back to the original preset. Asks first."))reset();
        if(button("save",l.custom()?"Save changes":"Save as my look","save",ix+3*(z+6),t,iw-3*(z+6),44,false,!l.custom()||dirty(),l.custom()?"Save the changes to “"+l.name+"” (Ctrl+S)":"Keeps it in your own wardrobe (Ctrl+S)"))save(null);
        if(button("wear",now.guest.figure()?"Dress the mannequin":"Wear this outfit","gown",ix,t+52,iw,52,true,true,null))wear();
    }
    /** While the tailor works on a change, the page keeps the parts it had. */
    private List<String> offered=List.of();
    private static int group(int page){for(int k=0;k<GROUP.length;k++)for(int i:GROUP[k])if(i==page)return k;return 0;}
    /** The piece of a page that was looked at last, or else the first one she wears. */
    private String chosen(int page){
        String s=now.chosen.get(page);if(s!=null)return s;
        for(String o:SLOTS[page]){String f=l().source(o);if(f!=null&&!f.equals(Look.NONE)&&(!o.equals("fan")||l().on(Look.FAN)))return o;}return SLOTS[page][0];
    }
    /** Remembers this place, so that Backspace leads back to it. */
    private void mark(){String s=now.page+" "+(now.open.isEmpty()?"-":now.open)+" "+now.part;if(!s.equals(now.trail.peek()))now.trail.push(s);while(now.trail.size()>30)now.trail.removeLast();}
    /** Turns to a page. The view follows to what the page is about. */
    private void go(int i){
        if(now.page==i)return;mark();turn(i,SLOTS[i].length==0?"":chosen(i));
    }
    private void turn(int i,String piece){
        int was=now.page;now.page=i;now.last[group(i)]=i;now.open=piece;now.find="";dyeing="";if(field.equals("find"))field="";if(!piece.isEmpty()){now.slot=piece;now.chosen.put(i,piece);}
        if(peek&&(was==9||i==9))figure.avatar.wear(shown());Minstrel.sound(Minstrel.PAGE);
        if(!piece.isEmpty())frame(piece);else if(i==1||i==2)now.view.aim(now.view.yaw,3,2.05f,1.62f);else if(was!=i)now.view.aim(now.view.yaw,4,4.25f,1.02f);
    }
    /** Opens one piece, from whatever page. */
    private void open(String slot){
        int to=slot.equals("face")?1:slot.equals("hair")?2:0;for(int k=0;k<SLOTS.length;k++)if(List.of(SLOTS[k]).contains(slot))to=k;
        if(now.page==to&&now.open.equals(slot))return;mark();turn(to,SLOTS[to].length==0?"":slot);
    }
    /** To where she was before, with the same piece and the same tab. */
    private void back(){if(now.trail.isEmpty())return;String[] a=now.trail.pop().split(" ");int i=Integer.parseInt(a[0]);if(i==8&&!now.guest.figure())return;turn(i,a[1].equals("-")?"":a[1]);now.part=a[2];}
    /** The pages of a group in one line. Each is as wide as its name asks for. */
    private void leaves(int[] list,float x,float y,float w){
        float size=16.5f,sum=0;int n=list.length;for(int i:list)sum+=b.width(PAGES[i],size,PLAIN);float room=w-(n-1)*4-n*8;if(sum>room){size*=room/sum;sum=room;}float pad=(w-(n-1)*4-sum)/n;
        for(int i:list){float q=b.width(PAGES[i],size,PLAIN)+pad;boolean on=now.page==i;if(hit("leaf"+i,x,y,q,36))go(i);b.frame(on?"button_on":over(x,y,q,36)?"button_hover":"button",x,y,q,36,12,WHITE);ring("leaf"+i,x,y,q,36);b.center(PAGES[i],x+q/2,y+23.5f,size,PLAIN,on?CREAM:INK);x+=q+4;}
    }
    private String wornKey="";private final Map<String,Boolean> wearing=new HashMap<>();
    private boolean wears(String slot){
        if(slot.equals("hosiery"))return Body.hosed(l());if(slot.equals("nails")){var p=l().piece(slot);return p==null||!Look.NONE.equals(p.from);}if(slot.equals("handbag"))return Purse.kind(l())!=null;
        String key=l().text();if(!key.equals(wornKey)){wornKey=key;wearing.clear();}return wearing.computeIfAbsent(slot,this::worn);
    }
    /** The pieces of a page. A golden dot means that she wears one, a ring that the place is empty. */
    private float pick(String[] slots,float x,float y,float w){
        boolean ready=figure.ready();var list=Arrays.stream(slots).filter(s->s.equals("handbag")||s.equals("hosiery")||s.equals("nails")||Catalog.sources().stream().anyMatch(o->Composer.offers(o,s))).toList();
        int c=list.size()==4||list.size()<3?list.size():3;float q=(w-(c-1)*5)/c;
        for(int i=0;i<list.size();i++){
            String s=list.get(i);float cx=x+i%c*(q+5),cy=y+i/c*37;boolean here=now.open.equals(s),on=ready&&wears(s),up=over(cx,cy,q,34);
            if(hit("open"+s,cx,cy,q,34))open(s);b.frame(here?"chip_on":up?"button_hover":"chip",cx,cy,q,34,15,WHITE);ring("open"+s,cx,cy,q,34);b.piece(on?"dot_on":"dot",cx+7,cy+8,18,18,WHITE);
            String name=slotName(s);float size=Math.min(17,17*(q-36)/b.width(name,17,PLAIN));b.center(name,cx+q/2+9,cy+22.5f,size,PLAIN,here?CREAM:on?INK:SOFT);if(up&&ready)tip=slotName(s)+": "+from(s,on);
        }
        return y+(list.size()+c-1)/c*37+3;
    }
    /** A group of pages: its picture with its name under it. */
    private boolean emblem(String id,String s,String icon,float x,float y,float w,boolean on,String hint){
        boolean hover=over(x,y,w,54),hit=hit(id,x,y,w,54);b.frame(on?"button_on":hover?"button_hover":"button",x,y,w,54,14,WHITE);ring(id,x,y,w,54);int c=on?CREAM:INK;float size=Math.min(16,16*(w-14)/b.width(s,16,PLAIN));
        b.icon(icon,x+w/2-14,y+4,28,c);b.center(s,x+w/2,y+46,size,PLAIN,c);if(hover)tip=hint;return hit;
    }
    /** What can be set for the piece that is open. Only what it really offers. */
    private List<String> parts(){
        if(now.page==2)return List.of("Style","Colors","Fit");if(now.open.equals("handbag"))return Purse.kind(l())==null?List.of():List.of("Style","Carry","Colors","Fit");
        if(now.open.isEmpty()||now.open.equals("hosiery")||now.open.equals("nails")||!worn(now.open))return List.of();
        return now.open.equals("umbrella")?List.of("Style","Carry","Colors","Fit"):now.open.equals("fan")?List.of("Style","Carry","Colors"):now.open.equals("stole")&&cloths("stole").isEmpty()?List.of():List.of("Style","Colors","Fit");
    }
    /** What a piece is made of, as far as it can be dyed. */
    private List<Catalog.Cloth> tints(String slot){
        var seen=new HashSet<Integer>();boolean hair=slot.equals("hair"),bag=slot.equals("handbag");
        return cloths(slot).stream().filter(c->bag||(hair?"hgmps".indexOf(c.fabric())>=0:c.fabric()!='k'&&c.fabric()!='f')&&seen.add(c.number())).toList();
    }
    /** The piece in hand: its picture, its name, where it comes from, its colors to touch, and the switch that puts it on. */
    private float card(String slot,float x,float y,float w){
        boolean ready=figure.ready(),bag=slot.equals("handbag"),hose=slot.equals("hosiery")||slot.equals("nails"),hair=slot.equals("hair"),fixed=hose||hair||slot.equals("skirt")||slot.equals("bodice"),on=hose||hair||(ready?wears(slot):!Look.NONE.equals(l().source(slot)));
        float h=88;b.frame("card",x,y,w,h,18,WHITE);String f=l().source(slot);
        // An empty place shows what could be there.
        if(ready&&!on||f==null)f=bag?Catalog.OPTIONS.get(slot).get(0):Catalog.sources().stream().filter(o->Composer.offers(o,slot)).findFirst().orElse(null);
        if(hose||f==null||!bag&&Catalog.card(f)==null)b.icon(slot.equals("nails")?"glove":slot.equals("hosiery")?"shoe":"gown",x+20,y+20,48,SOFT);
        else{float[] c=crop(slot);float pw=76,ph=pw*(c[3]-c[1])*4/3/(c[2]-c[0]);if(ph>76){pw*=76/ph;ph=76;}var p=Portraits.get(sample(slot,f));float keep=b.alpha;if(!on)b.alpha*=.45f;portrait(p==null?null:p.crop(c[0],c[1],c[2],c[3]),x+44-pw/2,y+h/2-ph/2,pw,ph);b.alpha=keep;}
        float tx=x+92,room=w-92-(fixed?12:82);b.text(b.fit(slotName(slot),room,21,BOLDER),tx,y+25,21,BOLDER,ACCENT);b.text(b.fit(from(slot,on),room,16,ITALIC),tx,y+45,16,ITALIC,SOFT);if(over(tx,y+28,room,20))tip=from(slot,on);
        if(!fixed&&sway("on"+slot,on,x+w-76,y+6)){flip(slot,on);return y+h+6;}
        var piece=l().piece(slot);boolean changed=piece!=null&&!piece.plain();
        if(changed&&button("own"+slot,null,"reset",x+w-46,y+48,38,34,false,true,"Back to the preset's own "+slotName(slot).toLowerCase(Locale.ROOT))){dyeing="";change("",()->{if(bag)unbag();else if(slot.equals("umbrella"))unshade();else l().pieces.remove(slot);});return y+h+6;}
        if(on&&ready&&!hose){var list=tints(slot);int most=(int)((w-92-(changed?52:12))/33),n=list.size()>most?most-1:list.size();
            for(int i=0;i<n;i++){var c=list.get(i);int is=dyed(slot,c.number());float cx=tx+i*33;boolean mine=dyeing.equals(slot+" "+c.number());int color=is>=0?is:c.color();
                if(hit("tint"+slot+c.number(),cx,y+52,30,30))tint(slot,c.number(),color,y+30);b.piece("swatch",cx,y+52,30,30,0xff000000|color);b.piece(mine?"swatch_on":"swatch_ring",cx,y+52,30,30,WHITE);ring("tint"+slot+c.number(),cx,y+52,30,30);if(over(cx,y+52,30,30))tip=label(slot,c)+". Touch it to choose a color.";}
            if(n<list.size()){float cx=tx+n*33;if(hit("tints"+slot,cx,y+52,32,30)&&parts().contains("Colors"))now.part="Colors";b.center("+"+(list.size()-n),cx+16,y+73,17,PLAIN,SOFT);if(over(cx,y+52,32,30))tip="All its colors";}
        }
        return y+h+6;
    }
    /** Opens the colors for one cloth, or closes them again. */
    private void tint(String slot,int cloth,int c,float y){
        if(dyeing.equals(slot+" "+cloth)){dyeing="";return;}dyeing=slot+" "+cloth;pickY=y;float[] h=java.awt.Color.RGBtoHSB(c>>16&255,c>>8&255,c&255,null);hue=h[0];sat=h[1];val=h[2];
    }
    /** A switch without words. */
    private boolean sway(String id,boolean on,float x,float y){boolean hit=hit(id,x,y,68,38);b.piece(on?"toggle_on":"toggle_off",x+1,y+1,66,35.5f,WHITE);ring(id,x,y,68,38);if(over(x,y,68,38))tip=on?"Take it off":"Put it on";return hit;}
    private void flip(String slot,boolean on){
        if(slot.equals("umbrella")){if(on)change("",()->{unshade();dyeing="";});else{put(slot,true);frame(slot);}return;}
        if(!slot.equals("handbag")){put(slot,!on);return;}
        change("",()->{if(on){unbag();dyeing="";}else{l().edit("handbag").from="chandelle";frame("handbag");}});
    }
    /** Where a piece comes from and what was done to it, in a few words. */
    private String from(String slot,boolean on){
        Look l=l();var p=l.piece(slot);String f=l.source(slot),s;
        if(slot.equals("handbag")){var k=Purse.kind(l);if(k==null)return "none, choose one";s=k.title();}
        else if(slot.equals("hosiery"))return HOSENAME[Math.max(0,HOSE.indexOf(p==null?null:p.from))];else if(slot.equals("nails"))return FINISHNAME[Math.max(0,FINISH.indexOf(p==null||p.from==null?"natural":p.from))];
        else if(slot.equals("umbrella")&&!on)return "none, choose one";else if(!on)return "not worn";else if(slot.equals("hair")&&f!=null){var c=Catalog.card(f);s=(Composer.style(l)==1?c.hairOn():c.hairOff())+", "+c.title();}
        else s=f==null||Catalog.card(f)==null?"":Catalog.card(f).title();
        if(p!=null){if(!p.dye.isEmpty())s+=" · recolored";if(p.placed())s+=" · fitted";if(p.locked)s+=" · locked";}return s;
    }
    private float wait(float x,float y){waiting=true;b.text("A moment, the tailor is at work…",x,y+24,18,ITALIC,SOFT);return y+40;}
    private float peeking(float x,float y,float w){if(toggle("peek","Look without the skirt",peek,x,y,w,true)){peek=!peek;figure.avatar.wear(shown());}if(over(x,y,w,38))tip="Only here on the stage, to see shoes and stockings";return y+46;}
    /** Where the page of a guest goes on. */
    float under;
    private void reset(){ask("Back to the original?","Every change to “"+l().name+"” is taken back and "+Catalog.card(l().base).title()+" looks as it was designed. Undo brings your changes back.",new String[]{"Reset","Keep my changes"},i->{if(i==0){dyeing="";change("",()->{Look p=Look.preset(l().base);p.id=l().id;if(l().custom())p.name=l().name;now.draft=p;});Minstrel.sound(Minstrel.SILK);}});}
    /** Switches this preset really has, with names taken from what they show. */
    private static final int[] BITS={Look.GRAND,Look.GLOVES,Look.HAT,Look.VEIL,Look.OUTER,Look.EXTRA};
    private final Map<String,List<Object[]>> switches=new HashMap<>();
    private List<Object[]> switches(String base){
        var made=switches.get(base);if(made!=null)return made;
        var out=new ArrayList<Object[]>();if(!figure.ready())return out;
        for(int bit:BITS){
            if(bit==Look.HAT&&Composer.paired(base)){out.add(new Object[]{bit,"Hat with its hairstyle"});continue;}
            if(bit==Look.OUTER&&(base.equals("violet")||base.equals("crimson")||base.equals("empress"))){out.add(new Object[]{bit,base.equals("violet")?"Lace stole":"Fur stole"});continue;}
            var names=new LinkedHashSet<String>();boolean any=false;for(var p:Composer.dress(base))if(((p.on|p.off)&bit)!=0){any=true;if((p.on&bit)!=0&&!p.component.equals("hair"))names.add(slotName(p.component));}
            if(!any)continue;String s=bit==Look.GRAND?"Grand skirt":bit==Look.GLOVES?"Gloves":names.isEmpty()?"Extra":String.join(", ",names.stream().limit(2).toList());out.add(new Object[]{bit,s});
        }
        switches.put(base,out);return out;
    }
    /** The outfit as its designer made it, and everything she wears at a glance. */
    private double overview(float x,float y,float w){
        if(!figure.ready())return wait(x,y);Look l=l();
        var bits=switches(l.base);if(!bits.isEmpty()){heading("Details",x,y,w);y+=32;for(var s:bits){int bit=(int)s[0];if(toggle("bit"+bit,(String)s[1],l.on(bit),x,y,w,true))change("",()->{l().state^=bit;exclusive(bit);});y+=40;}y+=6;}
        heading("What she wears",x,y,w);y+=34;var list=new ArrayList<String>();list.add("hair");for(int k:new int[]{3,4,5,12,13,14,10,9})for(String s:SLOTS[k])if(!s.equals("hosiery")&&!s.equals("nails")&&wears(s))list.add(s);
        float gap=6,cw=(w-3*gap)/4,ph=cw-14,ch=ph+32;
        for(int i=0;i<list.size();i++){
            String s=list.get(i),f=l.source(s);float cx=x+i%4*(cw+gap),cy=y+i/4*(ch+gap);if(!b.seen(cx,cy,cw,ch))continue;boolean up=over(cx,cy,cw,ch);
            if(hit("wears"+s,cx,cy,cw,ch)){open(s);return y+(list.size()+3)/4*(ch+gap)+10;}b.frame(up?"card_hover":"card",cx,cy,cw,ch,16,WHITE);ring("wears"+s,cx,cy,cw,ch);
            float[] c=crop(s);float pw=cw-10,h=pw*(c[3]-c[1])*4/3/(c[2]-c[0]);if(h>ph){pw*=ph/h;h=ph;}var p=f==null?null:Portraits.get(sample(s,f));portrait(p==null?null:p.crop(c[0],c[1],c[2],c[3]),cx+cw/2-pw/2,cy+5+(ph-h)/2,pw,h);
            String name=slotName(s);float size=Math.min(16,16*(cw-8)/b.width(name,16,PLAIN));b.center(name,cx+cw/2,cy+ch-10,size,PLAIN,INK);if(up)tip=from(s,true);
        }
        return y+(list.size()+3)/4*(ch+gap)+10;
    }
    /** Colors of the whole outfit. Cloths that are alike change together. */
    private double palette(float x,float y,float w){
        if(!figure.ready())return wait(x,y);heading("The whole outfit",x,y,w);y+=34;var f=families();for(int i=0;i<f.size();i++)y=dye("family",i,f.get(i).name,f.get(i).own.get(0).cloth.color(),x,y,w);
        return words("Cloths that are alike change together here. The colors of a single piece stand on its own card.",x,y,w)+10;
    }
    /** What is different from the preset, piece by piece. */
    private double changes(float x,float y,float w){
        Look l=l();heading("Changed pieces",x,y,w);y+=34;boolean any=false;
        if(l.shape!=null){any=true;b.text("Figure",x+2,y+24,18,PLAIN,INK);b.text(b.fit(Catalog.figures().getOrDefault(l.shape,""),w-190,16,ITALIC),x+140,y+24,16,ITALIC,SOFT);if(hit("gotofigure",x,y,w-46,38)){go(11);return y+400;}ring("gotofigure",x,y,w-46,38);if(over(x,y,w-46,38))b.fill(x-4,y,w-42,38,0x24b78014);if(button("undofigure",null,"reset",x+w-42,y,40,36,false,true,"Back to the preset's own")){change("",()->l().shape=null);return y+400;}y+=40;}
        for(String slot:Look.SLOTS){var p=l.piece(slot);if(p==null||p.plain())continue;any=true;
            String s=slot.equals("handbag")&&Purse.KINDS.containsKey(p.from)?Purse.KINDS.get(p.from).title():p.from==null?"recolored or fitted":p.from.equals(Look.NONE)?"left off":Catalog.card(p.from)==null?words(p.from):Catalog.card(p.from).title();b.text(slotName(slot),x+2,y+24,18,PLAIN,INK);b.text(b.fit(s,w-190,16,ITALIC),x+140,y+24,16,ITALIC,SOFT);
            if(hit("goto"+slot,x,y,w-46,38)){open(slot);return y+400;}ring("goto"+slot,x,y,w-46,38);if(over(x,y,w-46,38)){b.fill(x-4,y,w-42,38,0x24b78014);tip="Open this piece. Backspace leads back here.";}
            if(button("undo"+slot,null,"reset",x+w-42,y,40,36,false,true,"Back to the preset's own")){change("",()->{if(slot.equals("handbag"))unbag();else if(slot.equals("umbrella"))unshade();else l().pieces.remove(slot);});return y+400;}y+=40;}
        if(!any)y=words("Nothing yet. Every piece can be exchanged for one of another outfit, dyed and fitted.",x,y-10,w);
        if(l.custom()){y+=8;heading("This look",x,y,w);y+=36;float z=(w-8)/2;if(button("dup","Copy","copy",x,y,z,42,false,true,"A second look with the same clothes"))name("Name of the copy",l.name+" II",n->{Look k=l().copy();k.id=fresh();k.name=n;keep(k,null);});
            if(button("del","Delete","trash",x+z+8,y,z,42,false,true,null))ask("Delete this look?","“"+l.name+"” leaves your wardrobe for good.",new String[]{"Delete","Keep it"},i->{if(i==0){Closet.delete(l().id);take(Look.preset(l().base));show();say("Deleted");}});y+=50;}
        return y+10;
    }
    /** Her figure. Everything she wears is fitted to it, whichever outfit it comes from. */
    private double figures(float x,float y,float w){
        heading("Figure",x,y,w);y+=34;var list=new ArrayList<String>(List.of(""));list.addAll(Catalog.figures().keySet());Look own=l().copy();own.shape=null;String suits=own.figure();
        y+=gallery("figure",list,o->{Look p=Look.preset(Catalog.known("mayfaircheck")?"mayfaircheck":Catalog.ids().get(0));p.shape=o.isEmpty()?suits:o;return p;},o->o.isEmpty()?l().shape==null:o.equals(l().shape),o->o.isEmpty()?"What suits the outfit":Catalog.figures().get(o),o->change("",()->l().shape=o.isEmpty()?null:o),"figure",x,y,w);
        return words("Every garment is fitted to the figure you choose. In the game nothing else changes: she is as fast, as strong and as easy to hit as before.",x,y-6,w)+10;
    }
    private static String words(String kind){return switch(kind){case "silk"->"silk";case "sheer"->"sheer tights";case "net"->"net";case "wool"->"wool";case "pearl"->"pearl";case "gloss"->"glossy";default->kind;};}
    private final Map<String,List<Catalog.Cloth>> made=new HashMap<>();
    /** What a component of the draft is made of, largest first. */
    private List<Catalog.Cloth> cloths(String slot){
        var p=l().piece(slot);return made.computeIfAbsent(slot+" "+l().source(slot)+" "+l().state+" "+(p==null?0:p.style),k->Composer.cloths(Composer.pick(l(),slot)));
    }
    /** One cloth of one component. */
    private record Scrap(String slot,Catalog.Cloth cloth){}
    /** Cloths of the outfit that belong together because they have nearly the same color. */
    private static final class Family {String name;float[] tone=new float[3];char kind;final List<Scrap> own=new ArrayList<>();}
    private String familyKey="";private List<Family> families=List.of();
    private List<Family> families(){
        var key=new StringBuilder().append(l().base).append(l().state);for(String s:Look.SLOTS)key.append(l().source(s)).append(worn(s));
        if(key.toString().equals(familyKey))return families;
        var out=new ArrayList<Family>();
        for(String slot:new String[]{"overskirt","skirt","jacket","bodice","stole","underskirt","sleeves","drapery","collar","flourish","gloves","waist","bow","headwear","veil","ribbons","handpiece","ornament","necklace","earrings","shoes"}){
            if(!worn(slot))continue;
            for(var c:cloths(slot)){
                char f=c.fabric();if(f=='k'||f=='f'||f=='h')continue;char kind=f=='m'||f=='p'||f=='g'?f:'c';float[] t=new float[3];Dye.lab(c.color(),t);Family in=null;
                for(var e:out)if(e.kind==kind&&(kind!='c'||Math.abs(e.tone[0]-t[0])<.24f&&Math.hypot(e.tone[1]-t[1],e.tone[2]-t[2])<.055))  {in=e;break;}
                if(in==null){if(kind=='c'&&out.stream().filter(e->e.kind=='c').count()>=5)continue;in=new Family();in.tone=t;in.kind=kind;out.add(in);}
                in.own.add(new Scrap(slot,c));
            }
        }
        out.sort(Comparator.comparingInt(e->"cmpg".indexOf(e.kind)));String[] n={"Main fabric","Second fabric","Third fabric","Fourth fabric","Fifth fabric"};
        for(int i=0;i<out.size();i++){var e=out.get(i);e.name=e.kind=='m'?"Metal":e.kind=='p'?"Pearls":e.kind=='g'?"Jewels":n[i];}
        familyKey=key.toString();return families=out;
    }
    /** The color a cloth was dyed with, or -1. A family answers for its first cloth. */
    private int dyed(String slot,int cloth){
        if(slot.equals("family")){var f=families();if(cloth>=f.size())return -1;var s=f.get(cloth).own.get(0);return dyed(s.slot,s.cloth.number());}
        var p=l().piece(slot);return p==null?-1:p.dye.getOrDefault(cloth,-1);
    }
    private void dye(String slot,int cloth,int c){
        if(!slot.equals("family")){if(c<0){l().edit(slot).dye.remove(cloth);if(cloth<1000)l().edit(slot).dye.remove(1000+cloth);}else l().edit(slot).dye.put(cloth,c);return;}
        var all=families();if(cloth>=all.size())return;var f=all.get(cloth);float[] to=new float[3],t=new float[3];if(c>=0)Dye.lab(c,to);
        // Lighter and darker relatives stay lighter and darker.
        float first=0;for(var s:f.own){if(c<0){dye(s.slot,s.cloth.number(),-1);continue;}
            Dye.lab(s.cloth.color(),t);if(first==0)first=t[0];float k=Math.max(.6f,Math.min(1.35f,t[0]/Math.max(.05f,first))),L=Math.min(.98f,to[0]*k);dye(s.slot,s.cloth.number(),s==f.own.get(0)?c:Dye.rgb(L,to[1]*Math.min(1,k),to[2]*Math.min(1,k)));}
    }
    /** A muff needs both hands, so the fan is put away, and the other way round. */
    private void exclusive(int bit){
        if(l().source("handpiece")==null||!Composer.offers(l().source("handpiece"),"handpiece"))return;
        if(bit==Look.FAN&&l().on(Look.FAN))l().state&=~Look.OUTER;if(bit==Look.OUTER&&l().on(Look.OUTER))l().state&=~Look.FAN;
    }
    // Which part of a portrait shows a component: left, top, right, bottom.
    private static float[] crop(String slot){return switch(slot){case "hair","headwear","veil"->new float[]{.24f,.0f,.76f,.40f};case "face","earrings","necklace"->new float[]{.34f,.09f,.66f,.33f};case "bodice","collar","waist","ornament","jacket"->new float[]{.26f,.21f,.74f,.57f};
        case "sleeves","gloves","stole","handpiece","ribbons","fan"->new float[]{.16f,.22f,.84f,.73f};case "shoes"->new float[]{.32f,.77f,.68f,.96f};case "handbag","umbrella"->new float[]{0,.125f,1,.875f};case "figure"->new float[]{.14f,.0f,.86f,1};default->new float[]{0,.36f,1,1};};}
    /** Small pictures to choose from, with their full names. */
    private float gallery(String id,List<String> outfits,Function<String,Look> picture,Predicate<String> on,Function<String,String> label,Consumer<String> pick,String slot,float x,float y,float w){
        int row=slot.equals("face")?4:3;float gap=7,cw=(w-(row-1)*gap)/row;float[] c=crop(slot);float ph=(cw-8)*(c[3]-c[1])*4/3/(c[2]-c[0]),ch=ph+(row==4?34:50);
        for(int i=0;i<outfits.size();i++){
            String o=outfits.get(i);float cx=x+i%row*(cw+gap),cy=y+i/row*(ch+gap);if(!b.seen(cx,cy,cw,ch))continue;
            if(hit(id+o,cx,cy,cw,ch))pick.accept(o);b.frame(on.test(o)?"card_on":over(cx,cy,cw,ch)?"card_hover":"card",cx,cy,cw,ch,16,WHITE);ring(id+o,cx,cy,cw,ch);
            var p=Portraits.get(picture.apply(o));portrait(p==null?null:p.crop(c[0],c[1],c[2],c[3]),cx+4,cy+5,cw-8,ph);String s=label.apply(o);var lines=b.wrap(s,cw-10,16,PLAIN);
            if(lines.size()<2||row==4)b.center(b.fit(s,cw-8,16,PLAIN),cx+cw/2,cy+ch-(row==4?11:19),16,PLAIN,INK);
            else{b.center(b.fit(lines.get(0),cw-8,16,PLAIN),cx+cw/2,cy+ch-27,16,PLAIN,INK);b.center(b.fit(lines.size()>2?lines.get(1)+" "+lines.get(2):lines.get(1),cw-8,16,PLAIN),cx+cw/2,cy+ch-10,16,PLAIN,INK);}
            if(over(cx,cy,cw,ch))tip=s;
        }
        return (outfits.size()+row-1)/row*(ch+gap)+4;
    }
    /** The field above a gallery. Returns what fits to the words in it. */
    private List<String> sift(List<String> list,Function<String,String> label,float x,float y,float w){
        now.find=search("find","Search by outfit, person or mood",now.find,x,y,w);String find=now.find.toLowerCase(Locale.ROOT).strip();if(find.isEmpty())return list;
        var out=list.stream().filter(o->{var c=Catalog.card(Catalog.card(o)==null?o.substring(0,o.length()-1):o);return (label.apply(o)+" "+c.title()+" "+Catalog.PEOPLE[c.person()]+" "+c.mood()).toLowerCase(Locale.ROOT).contains(find);}).toList();
        if(out.isEmpty())b.text("Nothing by that name.",x+2,y+66,18,ITALIC,SOFT);return out;
    }
    private static final int[] IRIS={0x6f95c4,0x55a39c,0x9c2f38,0x555560,0x6f8fae,0x6fb0c0,0x7b5a3a,0x5d3520,0x5d857c};
    private double face(float x,float y,float w){
        if(now.guest.figure()){heading("Face",x,y,w);return words("The face of a mannequin is plain wood, whatever it wears. Hair, hats and jewels are on the other pages.",x,y+30,w);}
        heading("Portrait",x,y,w);y+=34;var list=new ArrayList<String>();for(String o:Catalog.sources())if(Composer.offers(o,"face"))list.add(o);String who=Composer.portrait(l());
        y+=gallery("face",list,o->sample("face",o),o->o.equals(who),o->Catalog.single(o)?Catalog.card(o).title().replaceFirst("'s Face$",""):Catalog.PEOPLE[Catalog.card(o).person()],o->change("",()->l().edit("face").from=o.equals(l().base)?null:o),"face",x,y,w);
        heading("Expression",x,y,w);y+=34;y+=chips("mood_",new String[]{"Serene","Smile","Stern","Wistful"},i->l().mood==i,i->change("",()->l().mood=i),x,y,w);
        heading("Complexion",x,y,w);y+=34;var own=Catalog.complexion(who);int skin=own==null?0xf6ddd2:own.color();
        y=dye("face",2001,"Eyes",IRIS[Catalog.card(who).person()],x,y,w);y=dye("face",2002,"Lips",0xc4767a,x,y,w);y=dye("face",2003,"Skin, on the whole figure",skin,x,y,w);return y+10;
    }
    /** Outfits that inherit a hairstyle are shown only once. */
    private static String same(String o,int style){
        if(style==0&&(o.equals("couturiere")||Wardrobe.STYLED.contains(o))||style==1&&o.equals("porcelain"))return "crimson1";
        if(style==0&&(o.equals("winter")||o.equals("rose")||o.equals("crimson")))return "violet0";
        // Hair with a file of its own is shown there.
        var one=Catalog.known(o)?Catalog.asset(o,"hair",false,false,style):null;if(one!=null&&one.home()!=null)return same(one.home(),Catalog.single(one.home())?1:style);
        // Presets put together from assets may wear the same hair.
        if(Catalog.mixed(o)){var a=Catalog.asset(o,"hair",false,false,style);if(a!=null)for(var b:Catalog.asset(a.id()))if(Catalog.known(b.outfit())&&!b.outfit().equals(o)&&Catalog.ids().indexOf(b.outfit())<Catalog.ids().indexOf(o))return same(b.outfit(),b.form().contains("style0")?0:1);}
        return o+style;
    }
    private double hair(float x,float y,float w){
        if(!figure.ready()&&!(now.part.equals("Style")&&figure.avatar.dressed()))return wait(x,y);if(now.part.equals("Fit"))return fit("hair",x,y,w)+10;String from=l().source("hair");
        if(now.part.equals("Style")){var c0=Catalog.card(l().base);b.text("Made for this outfit",x+2,y+16,17,ITALIC,SOFT);y+=26;y+=chips("style",new String[]{c0.hairOn(),c0.hairOff()},i->Composer.style(l())==1-i&&l().own("hair"),i->change("",()->{var p=l().edit("hair");p.from=null;p.style=-1;l().retint("hair");int bit=Composer.paired(l().base)?Look.HAT:Look.HAIR;if(i==0)l().state|=bit;else l().state&=~bit;}),x,y,w)+4;var list=new LinkedHashSet<String>();
        for(int k=1;k>=0;k--)for(String o:Catalog.sources())if(Catalog.known(o)&&(!Catalog.mixed(o)||Composer.offers(o,"hair"))||k==1&&Composer.offers(o,"hair"))list.add(same(o,k));String chosen=from==null?"":same(from,Composer.style(l()));
        Function<String,String> name=s->{var c=Catalog.card(s.substring(0,s.length()-1));return s.endsWith("1")?c.hairOn():c.hairOff();};var found=sift(new ArrayList<>(list),name,x,y,w);y+=48;
        return y+10+gallery("hair",found,s->{String o=s.substring(0,s.length()-1);Look p=sample("hair",o);int bit=Composer.paired(o)?Look.HAT:Look.HAIR;if(s.endsWith("1"))p.state|=bit;else p.state&=~bit;return p;},s->s.equals(chosen),
            name,
            s->change("",()->{var p=l().edit("hair");String o=s.substring(0,s.length()-1);p.from=o.equals(l().base)?null:o;p.style=s.charAt(s.length()-1)-'0';l().retint("hair");}),"hair",x,y,w);}
        var seen=new HashSet<Integer>();
        if(from!=null&&figure.ready())for(var c:cloths("hair")){if(c.fabric()!='h'&&c.fabric()!='g'&&c.fabric()!='m'&&c.fabric()!='p'&&c.fabric()!='s'||!seen.add(c.number()))continue;
            y=dye("hair",c.number(),label("hair",c),c.color(),x,y,w);if(c.fabric()=='h'){int base=l().piece("hair")!=null&&l().piece("hair").dye.containsKey(c.number())?-2:c.light();if(l().piece("hair")!=null&&l().piece("hair").dye.containsKey(c.number()))y=dye("hair",1000+c.number(),"   Highlights",c.light(),x,y,w);}}
        return y+10;
    }
    /** Names for cloths that the makers of a piece only counted. */
    private static final Map<String,String> PLAINLY=Map.of("silks","fabric","cloths","fabric","threads","embroidery","trims","trim","petals","flowers","leaves","leaves");
    private final Map<String,String> called=new HashMap<>();
    /** What a cloth of the open piece is called. Several of a kind are counted in the order in which they stand. */
    private String label(String slot,Catalog.Cloth c){
        String key=slot+l().source(slot)+l().state+" "+c.number(),s=called.get(key);if(s!=null)return s;if(called.size()>600)called.clear();
        var all=tints(slot);var kinds=new HashMap<String,Integer>();var seen=new HashMap<String,Integer>();for(var o:all)kinds.merge(label(o),1,Integer::sum);
        for(var o:all){String n=label(o);int k=seen.merge(n,1,Integer::sum);if(kinds.get(n)>1){int i=n.indexOf(" · ");n=i<0?n+" "+k:n.substring(0,i)+" "+k+n.substring(i);}called.put(slot+l().source(slot)+l().state+" "+o.number(),n);}
        return called.getOrDefault(key,label(c));
    }
    private static String label(Catalog.Cloth c){String n=c.name().replace('_',' ').replaceAll("(?<=[a-z]{4})[a-d]$","");var m=java.util.regex.Pattern.compile("([a-z]+) ?\\d+").matcher(n);if(m.matches()&&PLAINLY.containsKey(m.group(1)))n=PLAINLY.get(m.group(1));String f=Catalog.fabric(c.fabric()).toLowerCase(Locale.ROOT);return Character.toUpperCase(n.charAt(0))+n.substring(1)+(n.contains(f)?"":" · "+f);}
    /** One dyed cloth: its name and a swatch that opens the colors. */
    private float dye(String slot,int cloth,String name,int original,float x,float y,float w){
        int is=dyed(slot,cloth);boolean dyed=is>=0;int c=dyed?is:original;String id="dye"+slot+cloth;boolean on=dyeing.equals(slot+" "+cloth);
        if(hit(id,x,y,w-(dyed?46:0),40))tint(slot,cloth,c,y);
        if(over(x,y,w-46,40)||on)b.fill(x-4,y,w+8,40,on?0x44b78014:0x24b78014);ring(id,x,y,w,40);if(on)pickY=y;
        b.piece("swatch",x+2,y+3,34,34,0xff000000|c);b.piece(on?"swatch_on":"swatch_ring",x+2,y+3,34,34,WHITE);b.text(b.fit(name,w-100,18,PLAIN),x+46,y+26,18,PLAIN,INK);
        if(dyed&&button("orig"+slot+cloth,null,"reset",x+w-40,y+2,38,36,false,true,"The original color"))change("",()->dye(slot,cloth,-1));
        return y+44;
    }
    private float pickY;
    private static final int[] PALETTE={0xf7efe2,0xe9d9bd,0xd9b877,0xb98a3e,0x8a5a2c,0x5a3a24,0x2e211a,0x17141a,
        0xf1d3cd,0xdf9f9c,0xc56f74,0xa3323f,0x6f1626,0x3f0f1c,0x7c2f5a,0x4d2348, 0xd9cfe6,0xa593c4,0x6f5a9c,0x3f3570,0x23264f,0x2f4d86,0x6f94bf,0xc3d6e4,
        0xcfdccf,0x9db59a,0x5f8268,0x2f5a45,0x16382d,0x6b6b33,0xb1a45c,0x8d9096};
    private static final int[] HAIR={0xf3e3bf,0xe4c88d,0xcfa45f,0xa87a42,0x7d5432,0x5a3a25,0x3a261b,0x1d1614,0xc9703a,0xa4492c,0x7a2b25,0xd9d3cb,0xa9a3a5,0xe3b9bd,0x6a4a78,0x3d4a6e},
        SKIN={0xfdf0e8,0xf9dfd6,0xf3d0bf,0xe8bb9f,0xd9a282,0xc08562,0x9d6646,0x774932,0x57352a,0x3d2620},EYES={0x7f5f9e,0x5e7fb0,0x6f9fc0,0x5f8d74,0x8a9a4f,0xb08a45,0x8a5a35,0x4d3324,0x6d6f78,0xa23f4a,0x2c2a33,0xc07fa0};
    /** The colors float over the room beside the page. */
    private void colors(){
        if(dyeing.isEmpty()||dialog!=null)return;
        String slot=dyeing.split(" ")[0];int cloth=Integer.parseInt(dyeing.split(" ")[1]);int[] row=slot.equals("face")?cloth==2003?SKIN:cloth==2001?EYES:PALETTE:slot.equals("hair")?HAIR:PALETTE;
        float w=330,rows=(row.length+7)/8,h=292+rows*36,x=b.w-side()-w-26,y=Math.max(90,Math.min(b.h-h-110,pickY-120));b.frame("panel_small",x,y,w,h,46,WHITE);float ix=x+26,iw=w-52;
        int is=dyed(slot,cloth);
        for(int i=0;i<row.length;i++){float cx=ix+i%8*(iw/8),cy=y+26+i/8*36;boolean on=is==row[i];int c=row[i];if(hit("tone"+i,cx,cy,34,34)){float[] q=java.awt.Color.RGBtoHSB(c>>16&255,c>>8&255,c&255,null);hue=q[0];sat=q[1];val=q[2];paint(slot,cloth,c,"");}
            b.piece("swatch",cx,cy,33,33,0xff000000|c);b.piece(on?"swatch_on":"swatch_ring",cx,cy,33,33,WHITE);ring("tone"+i,cx,cy,33,33);}
        float t=y+34+rows*36,sh=140;int pure=0xff000000|java.awt.Color.HSBtoRGB(hue,1,1);b.fade(ix,t,iw,sh,WHITE,pure,pure,WHITE);b.fade(ix,t,iw,sh,0,0,0xff000000,0xff000000);b.frame("frame",ix-5,t-5,iw+10,sh+10,12,WHITE);
        if(!inert&&press&&over(ix,t,iw,sh)){press=false;grab="shade";}
        if(grab.equals("shade")&&held){sat=Math.max(0,Math.min(1,(mx-ix)/iw));val=Math.max(0,Math.min(1,1-(my-t)/sh));paint(slot,cloth,java.awt.Color.HSBtoRGB(hue,sat,val)&0xffffff,"mix"+dyeing);}
        b.piece("swatch_ring",ix+sat*iw-10,t+(1-val)*sh-10,20,20,WHITE);t+=sh+14;
        for(int i=0;i<12;i++){int a=0xff000000|java.awt.Color.HSBtoRGB(i/12f,.85f,.95f),c=0xff000000|java.awt.Color.HSBtoRGB((i+1)/12f,.85f,.95f);b.fade(ix+i*iw/12,t,iw/12,18,a,c,c,a);}b.frame("frame",ix-4,t-4,iw+8,26,8,WHITE);
        if(!inert&&press&&over(ix,t-4,iw,26)){press=false;grab="hue";}
        if(grab.equals("hue")&&held){hue=Math.max(0,Math.min(.999f,(mx-ix)/iw));if(sat<.05f)sat=.4f;if(val<.05f)val=.5f;paint(slot,cloth,java.awt.Color.HSBtoRGB(hue,sat,val)&0xffffff,"mix"+dyeing);}
        b.piece("knob",ix+hue*iw-15,t-7,32,32,WHITE);t+=32;int c=java.awt.Color.HSBtoRGB(hue,sat,val)&0xffffff;b.piece("swatch",ix,t,34,34,0xff000000|c);b.piece("swatch_ring",ix,t,34,34,WHITE);b.text(String.format("#%06X",c),ix+44,t+23,17,PLAIN,SOFT);
        if(button("dyedone","Done",null,ix+iw-96,t-2,96,38,false,true,null))dyeing="";if(press&&over(x,y,w,h))press=false;if(over(x,y,w,h))wheel=0;
    }
    private void paint(String slot,int cloth,int c,String merge){change(merge,()->dye(slot,cloth,c));}

    // ------------------------------------------------------------------ one component
    private boolean worn(String slot){
        Look l=l();String from=l.source(slot);if(from==null)return false;if(slot.equals("fan"))return l.on(Look.FAN);var p=l.piece(slot);
        if(slot.equals("stole")&&(from.equals("violet")||from.equals("crimson")||from.equals("empress")))return l.on(Look.OUTER)||p!=null&&p.from!=null;
        return !Composer.pick(l,slot).isEmpty();
    }
    private void put(String slot,boolean on){
        change("",()->{Look l=l();var p=l.edit(slot);
            if(!on){if(slot.equals("fan")){l.state&=~Look.FAN;return;}p.from=Look.NONE;return;}
            if(Look.NONE.equals(p.from))p.from=null;if(slot.equals("fan")){l.state|=Look.FAN;exclusive(Look.FAN);return;}
            // The preset may keep this piece behind one of its switches.
            for(int bit:new int[]{0,Look.OUTER,Look.HAT,Look.VEIL,Look.EXTRA,Look.GLOVES,Look.GRAND}){l.state^=bit;if(worn(slot)){if(slot.equals("handpiece"))l.state&=~Look.FAN;return;}l.state^=bit;}
            for(String o:Catalog.sources())if(Composer.offers(o,slot)){p.from=o;return;}});
    }
    /** A preset that shows this piece well. */
    private static Look sample(String slot,String o){
        if(slot.equals("handbag")||slot.equals("umbrella")){Look p=new Look();p.base="violet";p.wood=3;p.edit(slot).from=o;return p;}
        Look p=Look.preset(Catalog.known(o)?o:Catalog.ids().get(0));if(!Catalog.known(o))p.edit(slot).from=o;if(slot.equals("fan"))p.state=p.state&~Look.OUTER|Look.FAN;if(slot.equals("stole")||slot.equals("handpiece"))p.state=p.state&~Look.FAN|Look.OUTER;if(slot.equals("gloves"))p.state|=Look.GLOVES;
        if(slot.equals("shoes"))for(String s:new String[]{"skirt","underskirt","overskirt","drapery","flourish","bow"})p.edit(s).from=Look.NONE;return p;
    }
    /** One piece: other versions of it, its colors or its fit. */
    private double piece(float x,float y,float w){
        String slot=now.open;boolean ready=figure.ready();if(!ready&&!(now.part.equals("Style")&&figure.avatar.dressed()))return wait(x,y);boolean on=ready?worn(slot):!Look.NONE.equals(l().source(slot))&&l().source(slot)!=null;
        if(on&&now.part.equals("Fit"))return fit(slot,x,y,w)+10;
        if(on&&slot.equals("umbrella")&&now.part.equals("Carry"))return shades(x,y,w);
        if(on&&slot.equals("fan")&&now.part.equals("Carry")){heading("How she holds it",x,y,w);y+=34;return y+10+chips("fanpose",new String[]{"Resting","Open","Before the face","Fanning"},i->l().pose==i,i->change("",()->l().pose=i),x,y,w);}
        if(on&&now.part.equals("Colors")){
            boolean any=false;for(var c:tints(slot)){any=true;y=dye(slot,c.number(),label(slot,c),c.color(),x,y,w);}
            return any?y+10:words("This piece keeps its own colors.",x,y,w)+10;
        }
        if(slot.equals("shoes"))y=peeking(x,y,w);
        var list=new ArrayList<String>();if(Composer.offers(l().base,slot))list.add(l().base);for(String o:Catalog.sources())if(!o.equals(l().base)&&Composer.offers(o,slot))list.add(o);String from=l().source(slot);
        Function<String,String> name=o->Catalog.card(o).title();boolean many=list.size()>9;if(!many)now.find="";var found=many?sift(list,name,x,y,w):list;if(many)y+=48;
        return y+10+gallery("from"+slot,found,o->sample(slot,o),o->on&&o.equals(from),name,o->change("",()->{var p=l().edit(slot);boolean own=o.equals(l().base);p.from=own?null:o;if(!o.equals(from))l().retint(slot);if(slot.equals("skirt"))lining(o);if(slot.equals("fan"))l().state|=Look.FAN;else if(own&&!worn(slot))put(slot,true);}),slot,x,y,w);
    }
    private static final String[] HOSENAME={"as the gown has them","silk","sheer tights","net","wool","pearled","none"},FINISHNAME={"natural","matte","glossy","pearl","none"};
    private static final List<String> HOSE=Arrays.asList(null,"silk","sheer","net","wool","pearl",Look.NONE),FINISH=List.of("natural","matte","gloss","pearl",Look.NONE);
    private static final int[] POLISH={0xf0c2bd,0xd88f96,0xb03a4e,0x7a1f35,0x4c1e3c,0x2a2228,0xf4ece4,0xc9a35a,0x6f8fae,0x3e6b52};
    private double legs(float x,float y,float w){
        y=peeking(x,y,w);var p=l().piece(now.open);String is=p==null?null:p.from;
        if(now.open.equals("hosiery")){
            heading("Kind",x,y,w);y+=34;y+=chips("hose",new String[]{"As the gown has them","Silk","Sheer tights","Net","Wool","Pearled","None"},i->Objects.equals(is,HOSE.get(i)),i->change("",()->l().edit("hosiery").from=HOSE.get(i)),x,y,w);
            if(!Body.hosed(l())){return words(is==null?"This gown is worn with bare legs. Choose a kind to add some.":"Bare legs.",x,y,w)+10;}
            heading("Colors",x,y,w);y+=34;y=dye("hosiery",Body.SILK,"Stockings",Body.hue(l(),is),x,y,w);return words("They stay the same under every skirt and in every pair of shoes.",x,y+6,w)+10;
        }
        heading("Finish",x,y,w);y+=34;String kind=is==null?"natural":is;
        y+=chips("nailkind",new String[]{"Natural","Matte","Glossy","Pearl","None"},i->FINISH.get(i).equals(kind),i->change("",()->{var e=l().edit("nails");e.from=i==0?null:FINISH.get(i);}),x,y,w);
        if(kind.equals(Look.NONE))return words("Her nails keep the color of her skin.",x,y,w)+10;
        heading("Colors",x,y,w);y+=34;y=dye("nails",Body.NAIL,"Nails",kind.equals("natural")?0xeec1bb:0xb03a4e,x,y,w);y+=6;
        float s=(w-9*5)/10;for(int i=0;i<10;i++){int c=POLISH[i];float cx=x+i*(s+5);if(hit("polish"+i,cx,y,s,s))change("",()->{var e=l().edit("nails");if(e.from==null)e.from="gloss";e.dye.put(Body.NAIL,c);});b.piece("swatch",cx,y,s,s,0xff000000|c);b.piece(p!=null&&p.dye.getOrDefault(Body.NAIL,-1)==c?"swatch_on":"swatch_ring",cx,y,s,s,WHITE);}y+=s+10;
        return worn("gloves")?words("She wears gloves now. Her nails show as soon as they come off.",x,y,w)+10:y+10;
    }
    private void unbag(){var l=l();l.pieces.remove("handbag");l.carry=l.arm=0;l.strap=1;l.strike=false;}
    private void unshade(){var l=l();l.pieces.remove("umbrella");l.shade=l.grasp=0;}
    /** How she carries an umbrella, and in which hand. */
    private double shades(float x,float y,float w){
        Look l=l();heading("How she carries it",x,y,w);y+=34;y+=chips("shade",new String[]{"Open, over the shoulder","Open, above her head","Closed, at her side"},i->l.shade==i,i->change("",()->l().shade=i),x,y,w);
        heading("Which hand",x,y,w);y+=34;y+=chips("shadehand",new String[]{"The free one","Left","Right"},i->l.grasp==i,i->change("",()->l().grasp=i),x,y,w);
        if(l.on(Look.OUTER)&&worn("handpiece"))y=words("Both her hands are taken by what she carries before her, so the umbrella waits until that is put away.",x,y-6,w);
        else if(l.on(Look.FAN)&&Purse.kind(l)!=null)y=words("One hand has the fan and one the umbrella, so the bag hangs on her arm.",x,y-6,w);
        return words("Things from your inventory always come first, then the fan. She puts the umbrella away to swim, climb, glide or fight, and closed also to ride. It comes back by itself. It is only for show: it keeps off neither rain nor blows, and it is not drawn while you look through your own eyes.",x,y,w)+10;
    }
    private static final String[] WAYS={"","In the hand","In the crook of the arm","On the shoulder","Across the body","As a clutch"};
    /** The handbags. They belong to no outfit, so nothing is worn here until one is chosen. */
    private double bags(float x,float y,float w){
        Look l=l();var is=Purse.kind(l);if(!figure.ready()&&!(now.part.equals("Style")&&figure.avatar.dressed()))return wait(x,y);
        if(is!=null)switch(now.part){
            case "Fit"->{return fit("handbag",x,y,w)+10;}
            case "Colors"->{for(var c:tints("handbag"))y=dye("handbag",c.number(),label("handbag",c),c.color(),x,y,w);return y+10;}
            case "Carry"->{
                heading("How she carries it",x,y,w);y+=34;var ways=is.ways();var names=new String[ways.size()];for(int i=0;i<names.length;i++)names[i]=WAYS[ways.get(i)];int way=Purse.way(l,is);
                y+=chips("carry",names,i->ways.get(i)==way,i->change("",()->l().carry=ways.get(i)==is.usual()?0:ways.get(i)),x,y,w);
                heading("Which arm",x,y,w);y+=34;y+=chips("bagarm",new String[]{"The free one","Left","Right"},i->l().arm==i,i->change("",()->l().arm=i),x,y,w);
                y=words("A hand that holds something from your inventory always comes first. The bag then changes to the other arm.",x,y-6,w);
                if(is.eyeX()>0){float c=slider("strap","Length of the strap",Math.round(l.strap*100)+" %",(l.strap-.7f)/.7f,x,y,w);if(c==c)change("strap",()->{float to=.7f+.7f*c;l().strap=Math.abs(to-1)<.012f?1:to;});y+=54;}
                if(!now.guest.figure()){
                    if(toggle("strike","Swing it at foes",l.strike,x,y,w,true))change("",()->l().strike=!l().strike);y+=42;
                    y=words("Whoever strikes with an empty hand swings the bag. Only the movement changes, never damage or speed.",x,y,w);
                }
                return y+10;
            }
            default->{}
        }
        y+=gallery("bag",Catalog.OPTIONS.get("handbag"),o->sample("handbag",o),o->is!=null&&o.equals(is.id()),o->Purse.KINDS.get(o).house(),o->{change("",()->{var p=l().edit("handbag");if(!o.equals(p.from)){p.dye.clear();l().carry=0;}p.from=o;});frame("handbag");},"handbag",x,y,w);
        if(is==null)return words("A handbag goes with every outfit and is saved with your own looks. No preset brings one.",x,y,w)+10;
        b.text(is.title(),x+2,y+16,21,ITALIC,INK);return words(is.words(),x,y+22,w)+10;
    }
    /** A skirt that opens at the front brings what is worn beneath it, and takes it along again. */
    private void lining(String o){
        var l=l();var old=l.piece("underskirt");if(old!=null&&(Look.NONE.equals(old.from)||!old.dye.isEmpty()))return;
        l.pieces.remove("underskirt");if(!o.equals(l.base)){if(Composer.offers(o,"underskirt"))l.edit("underskirt").from=o;else if(l.source("underskirt")!=null)l.edit("underskirt").from=Look.NONE;}
    }
    private void frame(String slot){float yaw=now.view.yaw;switch(slot){case "headwear","veil","earrings","necklace","collar"->now.view.aim(yaw,3,1.95f,1.60f);case "bodice","jacket","sleeves","waist","ornament","stole","gloves","handpiece","fan","ribbons"->now.view.aim(yaw,3,2.3f,1.25f);case "shoes","hosiery"->now.view.aim(yaw,10,2.0f,.32f);case "nails"->now.view.aim(yaw,8,1.55f,1.02f);case "bow"->now.view.aim(168,6,2.9f,.98f);case "handbag"->now.view.aim(l().arm==2?-32:32,5,3.3f,.90f);case "umbrella"->now.view.aim(l().grasp==2?-28:28,5,4.7f,1.16f);default->now.view.aim(yaw,5,3.7f,.92f);}}
    private boolean fine;
    /** One measure of a piece: what it is called, its limits, its rest and how it reads. */
    private record Tape(String name,float lo,float hi,float rest,java.util.function.Function<Look.Piece,Float> get,java.util.function.BiConsumer<Look.Piece,Float> set){
        String text(float v){return rest==1?Math.round(v*100)+" %":Math.abs(v)<.005f?"0":hi>10?String.format(Locale.ROOT,"%+.0f\u00b0",v):String.format(Locale.ROOT,"%+.2f",v);}
    }
    private static final List<Tape> TAPES=List.of(
        new Tape("Sideways",-3,3,0,p->p.x,(p,v)->p.x=v),new Tape("Height",-3,3,0,p->-p.y,(p,v)->p.y=-v),new Tape("Depth",-3,3,0,p->p.z,(p,v)->p.z=v),new Tape("Size",.6f,1.5f,1,p->p.size,(p,v)->p.size=v),
        new Tape("Width",.6f,1.5f,1,p->p.wide,(p,v)->p.wide=v),new Tape("Length",.6f,1.5f,1,p->p.high,(p,v)->p.high=v),new Tape("Fullness",.6f,1.5f,1,p->p.deep,(p,v)->p.deep=v),
        new Tape("Tilt forward",-45,45,0,p->p.pitch,(p,v)->p.pitch=v),new Tape("Turn",-45,45,0,p->p.yaw,(p,v)->p.yaw=v),new Tape("Tilt sideways",-45,45,0,p->p.roll,(p,v)->p.roll=v));
    /** Measure to Fit, then moving, scaling and turning by hand. Always within limits that keep the figure together. */
    private float fit(String slot,float x,float y,float w){
        var p=l().piece(slot);boolean lock=p!=null&&p.locked;
        if(button("measure"+slot,l().measured?"Measured to fit":"Measure to Fit","fit",x,y,w,40,l().measured,true,"Fits everything she wears to everything else. Locked pieces stay as they are."))tailor();
        y=words(l().measured?"Every piece is measured against the others. Touch it again for the simple fit.":"Lets the pieces of different outfits lie on each other without gaps.",x,y+42,w);if(toggle("lock"+slot,"Lock this piece",lock,x,y,w,true))change("",()->l().edit(slot).locked=!lock);
        y+=50;
        for(int i=0;i<(fine?TAPES.size():4);i++){
            if(i==4)y=finer(slot,x,y,w);var t=TAPES.get(i);float v=p==null?t.rest:t.get.apply(p),c=slider("fit"+slot+i,t.name,t.text(v),(v-t.lo)/(t.hi-t.lo),x,y,w);
            if(c==c)change("fit"+slot+i,()->{float to=t.lo+c*(t.hi-t.lo);if(Math.abs(to-t.rest)<(t.hi-t.lo)*.014f)to=t.rest;t.set.accept(l().edit(slot),to);});y+=54;}
        if(!fine)y=finer(slot,x,y,w);
        if(button("unfit"+slot,"Undo adjustments","fit",x,y,w,40,false,p!=null&&p.placed(),"Back to the tailor's own fit"))change("",()->l().edit(slot).unplace());return y+48;
    }
    private float finer(String slot,float x,float y,float w){if(toggle("fine"+slot,"Fine adjustments",fine,x,y,w,true))fine=!fine;if(over(x,y,w,38))tip="Width, length, fullness and three ways to tilt";return y+46;}
    private void carriage(String id){change("",()->l().carriage=id.equals(l().base)?null:id);act(Figure.WALK);}
    void tailor(){boolean on=!l().measured;change("tailor",()->l().measured=on);say(on?"Measured. Every piece now fits the others":"The simple fit is back");}
    private double armor(float x,float y,float w){
        if(now.guest.figure()){y=now.guest.armor(this,x,y,w);heading("Visor",x,y,w);y+=34;return y+10+chips("visor",new String[]{"Open","Closed"},i->l().visor==1?i==1:i==0,i->change("",()->l().visor=i),x,y,w);}
        heading("Your real equipment",x,y,w);y+=32;if(toggle("armor","Show it, tailored to the gown",l().armor,x,y,w,true))change("",()->l().armor=!l().armor);y+=46;
        for(String s:b.wrap("What you really wear in the game appears cut for this outfit. Protection and wear never change.",w,16.5f,ITALIC)){y+=20;b.text(s,x+2,y,16.5f,ITALIC,SOFT);}y+=18;
        heading("Visor",x,y,w);y+=34;y+=chips("visor",new String[]{"Open","Closed","Closed in combat"},i->l().visor==i,i->change("",()->l().visor=i),x,y,w);
        heading("Try on",x,y,w);y+=30;b.text("Only here on the stage. Nothing is given to you.",x+2,y+16,16.5f,ITALIC,SOFT);y+=30;
        String[] n={"None","Leather","Chainmail","Iron","Gold","Diamond","Netherite"};y+=chips("suit",n,i->armor==i-1,i->{armor=i-1;show();Minstrel.sound(Minstrel.TAP);},x,y,w);
        if(armor>=0&&!l().armor){b.text("Hidden, because equipment is switched off above.",x+2,y+18,16.5f,ITALIC,ACCENT);y+=30;}return y+10;
    }
    private double movement(float x,float y,float w){
        heading("Standing",x,y,w);y+=34;y+=chips("idle",new String[]{"Composed, hands folded","Classic"},i->l().idle==i,i->{change("",()->l().idle=i);act(Figure.IDLE);},x,y,w);
        heading("Walking",x,y,w);y+=34;y+=chips("walk",new String[]{"Graceful","Slow and stately","Classic"},i->l().walk==WALK[i],i->{change("",()->l().walk=WALK[i]);act(Figure.WALK);},x,y,w);
        if(!now.guest.figure()){heading("Regal walk",x,y,w);y+=34;boolean able=Closet.linked;
            if(toggle("regal","Walk in procession",Closet.trunk.regal,x,y,w,able))Closet.regal(!Closet.trunk.regal,Closet.trunk.pace);if(!able&&over(x,y,w,38))tip="Only a world or server with this mod can change your pace.";y+=46;
            float c=slider("pace","Pace",String.format(Locale.ROOT,"%.2f blocks a second",Closet.trunk.pace/100f),(Closet.trunk.pace-Regal.LEAST)/(float)(Regal.MOST-Regal.LEAST),x,y,w);if(c==c&&able)Closet.regal(Closet.trunk.regal,Math.round(Regal.LEAST+c*(Regal.MOST-Regal.LEAST)));y+=60;}
        var cut=figure==null?null:Train.worn(figure.avatar.outfit());
        if(cut!=null){heading("Train",x,y,w);y+=34;float c=slider("train","Length of the train",String.format(Locale.ROOT,"%.1f blocks",(cut.step*(Train.ROWS-1)*l().train+Train.FROM)*.9375f/16*figure.avatar.outfit().build.tall),(l().train-Train.LEAST)/(Train.MOST-Train.LEAST),x,y,w);if(c==c)change("train",()->{float to=Train.LEAST+c*(Train.MOST-Train.LEAST);l().train=Math.abs(to-1)<.012f?1:to;});y+=60;}
        heading("Sprinting",x,y,w);y+=34;y+=chips("sprint",new String[]{"Runway run","Gathered skirts"},i->l().sprint==i,i->{change("",()->l().sprint=i);act(Figure.RUN);},x,y,w);
        heading("Riding",x,y,w);y+=34;y+=chips("ride",new String[]{"Sidesaddle","Astride"},i->l().ride==i,i->change("",()->l().ride=i),x,y,w);
        heading("Moves like",x,y,w);y+=34;{var ids=Catalog.ids();int at=ids.indexOf(l().moves());
            if(button("carriageback","<",null,x,y,44,40,false,true,"The outfit before"))carriage(ids.get(Math.floorMod(at-1,ids.size())));
            b.center(Catalog.card(l().moves()).title(),x+w/2,y+26,18,PLAIN,INK);
            if(button("carriagenext",">",null,x+w-44,y,44,40,false,true,"The next outfit"))carriage(ids.get(Math.floorMod(at+1,ids.size())));y+=52;}
        for(String s:b.wrap("How fast you move only changes in the regal walk. Sprinting ends it. The buttons below the stage show each movement.",w,16.5f,ITALIC)){y+=20;b.text(s,x+2,y,16.5f,ITALIC,SOFT);}y+=20;
        if(now.guest.figure())return words("A mannequin keeps the pose from its own page. These movements belong to the look and show when somebody wears it.",x,y-12,w)+10;
        heading("Greeting",x,y,w);y+=34;if(button("curtsy2","Curtsy to the players around you","curtsy",x,y,w,42,false,!now.guest.figure(),"Everyone near you sees it. You must be dressed and stand still."))Closet.gesture(Gait.SALUTE);return y+54;
    }
    /** Room for the page of a guest. */
    float pageX,pageW;
    /** A quiet explanation. Returns where it ended. */
    float words(String s,float x,float y,float w){for(String t:b.wrap(s,w,16.5f,ITALIC)){y+=20;b.text(t,x+2,y,16.5f,ITALIC,SOFT);}return y+12;}
    void label(String s,float x,float y){b.text(s,x+2,y+17,18,PLAIN,INK);}
    void note(String s,float x,float y){b.text(s,x,y+17,16.5f,ITALIC,SOFT);}
    /** Whether a slider is being pulled. */
    boolean pulling(){return held&&grab.startsWith("~");}
    void act(int a){now.act=figure.act=a;if(a!=Figure.TURN){figure.yaw=figure.oldYaw=0;}}

    // ------------------------------------------------------------------ below: stage
    private static final String[] ACT={"Stand","Walk","Run","Leap","On guard","Turn"},ACTICON={"front","walk","run","leap","sword","turn"};private static final int[] ACTS={Figure.IDLE,Figure.WALK,Figure.RUN,Figure.LEAP,Figure.GUARD,Figure.TURN};
    private void bottom(){
        float free=b.w-2*side()-64,c=b.w/2,s=Math.min(52,(free-40)/7.6f),gap=5,w=7*s+6*gap,x=c-w/2,y=b.h-68;
        for(int i=0;i<6;i++)if(button("act"+i,null,ACTICON[i],x+i*(s+gap),y,s,50,now.act==ACTS[i],true,ACT[i]))act(ACTS[i]);
        if(button("act6",null,"curtsy",x+6*(s+gap),y,s,50,false,true,"Curtsy")){act(Figure.IDLE);figure.avatar.gait.play(Gait.SALUTE);}
        String[] n={"front","back","portrait","full"},t={"From the front","From behind","Her face","The whole figure"};w=8*s+7*gap+14;x=c-w/2;y-=56;
        for(int i=0;i<4;i++)if(button("view"+i,null,n[i],x+i*(s+gap),y,s,48,false,true,t[i])){if(i==0)now.view.aim(0,now.view.pitch,now.view.far,now.view.high);else if(i==1)now.view.aim(180,now.view.pitch,now.view.far,now.view.high);else if(i==2)now.view.aim(0,2,1.5f,1.62f);else now.view.aim(0,4,4.25f,1.02f);}
        String[] li={"sun","candle","rose","neutral"};x+=4*(s+gap)+14;for(int i=0;i<4;i++)if(button("light"+i,null,li[i],x+i*(s+gap),y,s,48,Taste.light==i,true,Taste.LIGHTS[i]))Taste.light=i;
    }

    // ------------------------------------------------------------------ photography
    private static final String[] POSES={"Natural","Composed","Open arms","Presenting","Dancing","Greeting","Striding","On guard"};private int pose;
    private void pictures(){
        photo=true;var v=now.view;before=new float[]{v.yaw,v.pitch,v.far,v.high,v.side};actBefore=now.act;lightBefore=Taste.light;pose=0;stirred=System.nanoTime();dyeing="";figure.act=Figure.IDLE;Minstrel.sound(Minstrel.PAGE);
    }
    /** Back to work, with everything as it was. */
    private void develop(){
        photo=false;var v=now.view;v.aim(before[0],before[1],before[2],before[3]);v.side=before[4];Taste.light=lightBefore;pose=0;figure.pose=0;figure.yaw=figure.oldYaw=0;act(actBefore);if(now.guest.figure())now.guest.prepare(figure);Minstrel.sound(Minstrel.PAGE);
    }
    private void studio(){
        if(snap>0){
            // One picture without any words, then the shutter.
            if(--snap==0){var mc=f_96541_;net.minecraft.client.Screenshot.m_92289_(mc.f_91069_,mc.m_91385_(),m->mc.execute(()->say("The picture is in the folder screenshots")));Minstrel.sound(Minstrel.CHIME);}
            return;
        }
        if(mx!=lastX||my!=lastY||press||wheel!=0){lastX=mx;lastY=my;stirred=System.nanoTime();}
        float still=(System.nanoTime()-stirred)/1e9f,seen=Math.max(0,Math.min(1,(3.2f-still)*2));inert=false;if(seen<=0)return;float keep=b.alpha;b.alpha=keep*seen;
        float w=Math.min(980,b.w-60),x=b.w/2-w/2,h=172,y=b.h-h-18;b.frame("panel_small",x,y,w,h,46,WHITE);if(over(x,y,w,h)&&press&&button!=0)press=false;
        float ix=x+30,iw=w-60,ty=y+22;
        ty+=chips("pose",POSES,i->figure.act==Figure.IDLE&&pose==i,i->{pose=i;figure.act=Figure.IDLE;figure.yaw=figure.oldYaw=0;},ix,ty,iw);
        String[] moves={"Walk","Run","Leap","Turn","Curtsy"};int[] acts={Figure.WALK,Figure.RUN,Figure.LEAP,Figure.TURN,-1};float half=iw*.46f;
        chips("move",moves,i->acts[i]>=0&&figure.act==acts[i],i->{pose=0;figure.yaw=figure.oldYaw=0;if(acts[i]<0){figure.act=Figure.IDLE;figure.avatar.gait.play(Gait.SALUTE);}else figure.act=acts[i];},ix,ty,half);
        chips("plight",new String[]{"Morning","Candles","Rose","Neutral"},i->Taste.light==i,i->Taste.light=i,ix+half+14,ty,iw-half-14);ty=y+h-58;
        float z=(iw-24)/4;if(button("snap","Take the picture","view",ix,ty,z,42,true,true,"Also Enter or Space. It is saved in the folder screenshots."))snap=3;
        if(button("maid",Taste.stylist?Stylist.NAME+" may stay":Stylist.NAME+" is away","person",ix+z+8,ty,z,42,Taste.stylist,true,"Whether the stylist is in the picture"))Taste.stylist=!Taste.stylist;
        if(button("vfull","The whole figure","full",ix+2*(z+8),ty,z,42,false,true,"Drag to turn, right button to move, wheel to come closer"))now.view.aim(0,4,4.25f,1.02f);
        if(button("develop","Back to the salon","close",ix+3*(z+8),ty,z,42,false,true,"Everything will be as you left it (Esc)"))develop();
        b.alpha=keep;
    }

    // ------------------------------------------------------------------ dialogs
    private void shut(){dialog=null;field="";dialogName="";}
    private float[] sheet(String title,float w,float h){float x=b.w/2-w/2,y=b.h/2-h/2;b.frame("panel",x,y,w,h,92,WHITE);b.center(b.fit(title,w-120,34,HAND),x+w/2,y+62,34,HAND,INK);b.piece("divider",x+w/2-130,y+72,260,26,WHITE);return new float[]{x+38,y+112,w-76,y+h};}
    void ask(String title,String text,String[] answers,IntConsumer then){
        dialog=()->{var lines=b.wrap(text,464,19,PLAIN);float[] a=sheet(title,540,200+lines.size()*26);float y=a[1];for(String s:lines){b.center(s,b.w/2,y+16,19,PLAIN,INK);y+=26;}
            float w=(a[2]-8*(answers.length-1))/answers.length;for(int i=0;i<answers.length;i++)if(button("dialog"+i,answers[i],null,a[0]+i*(w+8),a[3]-78,w,46,i==0,true,null)){shut();then.accept(i);return;}};
    }
    void name(String title,String first,Consumer<String> then){
        field="name";typing=first;caret=first.length();all=true;
        dialog=()->{float[] a=sheet(title,540,270);b.frame("field",a[0],a[1]+4,a[2],48,14,WHITE);boolean mine=field.equals("name");if(hit("name",a[0],a[1]+4,a[2],48)){field="name";caret=typing.length();all=false;}if(all&&mine)b.fill(a[0]+14,a[1]+12,b.width(typing,22,PLAIN)+4,31,0x60b78014);b.text(typing,a[0]+16,a[1]+35,22,PLAIN,INK);if(mine)cursor(a[0]+16,a[1]+14,22);
            String n=Look.clean(typing,32);float w=(a[2]-8)/2;if(button("dialog0","Save","check",a[0],a[3]-78,w,46,true,!n.isEmpty(),null)){shut();then.accept(n);return;}if(button("dialog1","Cancel",null,a[0]+w+8,a[3]-78,w,46,false,true,null))shut();};
    }
    private void settings(){
        dialog=()->{float[] a=sheet("Settings",620,Math.min(b.h-60,790));float x=a[0],w=a[2];
            scroll("settings",x-6,a[1]-4,w+16,a[3]-a[1]-86,v->{float y=(float)v;
                heading("Picture",x,y,w);y+=34;y+=chips("quality",new String[]{"Highest quality","Fine","Light"},i->Taste.quality==i,i->Taste.quality=i,x,y,w);
                if(toggle("ambience","Dust, sunbeams and moving flames in the salon",Taste.ambience,x,y,w,true))Taste.ambience=!Taste.ambience;y+=42;
                if(toggle("stylist",Stylist.NAME+", the stylist of the salon",Taste.stylist,x,y,w,true))Taste.stylist=!Taste.stylist;if(over(x,y,w,38))tip="Without her every change is made at once.";y+=42;
                if(toggle("mirror","Reflections in the standing mirror",Taste.mirror,x,y,w,true))Taste.mirror=!Taste.mirror;y+=42;
                float c=slider("size","Size of the letters and buttons",Math.round(Taste.page*100)+" %",(Taste.page-.8f)/.4f,x,y,w);if(c==c&&!held)Taste.page=.8f+.4f*c;else if(c==c)wish=.8f+.4f*c;if(!held&&wish>0){Taste.page=wish;wish=0;}y+=58;
                heading("Sound",x,y,w);y+=34;c=slider("music","Music of the salon",Math.round(Taste.music*100)+" %",Taste.music,x,y,w);if(c==c)Taste.music=c;y+=54;c=slider("sounds","Small sounds",Math.round(Taste.sounds*100)+" %",Taste.sounds,x,y,w);if(c==c)Taste.sounds=c;y+=60;
                heading("In the world",x,y,w);y+=34;c=slider("motion","Liveliness of cloth and hair",Math.round(Taste.motion*100)+" %",Taste.motion,x,y,w);if(c==c)Taste.motion=c;y+=56;
                if(toggle("others","Show the outfits of other players",Taste.others,x,y,w,true))Taste.others=!Taste.others;y+=42;if(toggle("combat","Guarded stance after a fight",Taste.combat,x,y,w,true))Taste.combat=!Taste.combat;y+=42;if(toggle("glint","Shimmer of enchanted armor",Taste.glint,x,y,w,true))Taste.glint=!Taste.glint;return y+50;});
            if(button("dialog0","Done","check",x+w/2-110,a[3]-78,220,46,true,true,null)){shut();Taste.save();}};
    }
    private float wish;
    // ------------------------------------------------------------------ sharing looks
    private static Path folder(){Path f=Taste.folder();return f==null?null:f.resolve("looks");}
    private void exports(){
        Look l=l().copy();l.id="";
        dialog=()->{float[] a=sheet("Share “"+b.fit(l.name,260,30,ITALIC)+"”",560,340);float y=a[1];for(String s:b.wrap("A shared look is a short text with names and numbers. It contains no program and works for everyone who has this mod.",a[2],18,PLAIN)){b.center(s,b.w/2,y+16,18,PLAIN,SOFT);y+=24;}
            float w=(a[2]-8)/2;if(button("dialog0","Copy as text","copy",a[0],y+14,w,48,true,true,null)){f_96541_.f_91068_.m_90911_(l.text());shut();say("Copied. Paste it wherever you like.");return;}
            if(button("tofile","Write a file","export",a[0]+w+8,y+14,w,48,false,true,"config/finest_fashion/looks")){String n=file(l);shut();say(n==null?"The file could not be written":"Written to config/finest_fashion/looks/"+n);return;}
            if(button("dialog1","Cancel",null,b.w/2-90,a[3]-78,180,44,false,true,null))shut();};
    }
    private static String file(Look l){
        String base=l.name.toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9]+","-").replaceAll("^-+|-+$","");if(base.isEmpty())base="look";Path f=folder();if(f==null)return null;
        String n=base+".json";for(int i=2;Files.exists(f.resolve(n))&&i<1000;i++)n=base+"-"+i+".json";
        return Taste.write("looks/"+n,new com.google.gson.GsonBuilder().setPrettyPrinting().create().toJson(l.json()))?n:null;
    }
    private List<Path> found=List.of();
    private void imports(){
        try{Path f=folder();if(f!=null){Files.createDirectories(f);try(var s=Files.list(f)){found=s.filter(p->p.getFileName().toString().endsWith(".json")&&Files.isRegularFile(p)).sorted().limit(200).toList();}}}catch(IOException e){found=List.of();}
        dialog=()->{float[] a=sheet("Import a look",600,560);float x=a[0],w=a[2];if(button("clip","From the clipboard","import",x,a[1],w,48,true,true,null)){receive(f_96541_.f_91068_.m_90876_());return;}
            b.text("Files in config/finest_fashion/looks",x+2,a[1]+80,17,ITALIC,SOFT);
            scroll("files",x-6,a[1]+92,w+16,a[3]-a[1]-180,v->{float y=(float)v;if(found.isEmpty()){b.text("The folder is empty.",x+2,y+24,18,ITALIC,SOFT);return y+30;}
                for(Path p:found){String n=p.getFileName().toString();if(hit("file"+n,x,y,w,40)){try{receive(Files.size(p)>4L*Look.LIMIT?"":Files.readString(p));}catch(IOException e){say("The file could not be read");}return y;}b.frame(over(x,y,w,40)?"card_hover":"card",x,y,w,40,14,WHITE);b.text(b.fit(n,w-30,18,PLAIN),x+14,y+26,18,PLAIN,INK);y+=45;}return y;});
            if(button("dialog1","Cancel",null,b.w/2-90,a[3]-78,180,44,false,true,null))shut();};
    }
    /** Everything from outside is checked before it is shown. */
    private void receive(String text){
        var notes=new Look.Notes();Look l=text==null||text.isBlank()?null:Look.parse(text.strip(),false,notes);
        if(l==null){ask("This is no look","The text is not a look of Finest Fashion, or it is damaged or too long. Nothing was changed.",new String[]{"All right"},i->{});return;}
        l.id=fresh();shut();
        Runnable take=()->guard(()->{take(l);now.clean="";show();say("“"+l.name+"” stands on the stage. Save it to keep it.");});
        if(notes.isEmpty())take.run();else ask("Some things are missing here",String.join(". ",notes.subList(0,Math.min(5,notes.size())))+". The rest can be used.",new String[]{"Use the rest","Cancel"},i->{if(i==0)take.run();});
    }
}
