package dev.finestfashion;

import com.google.gson.*;
import java.util.*;
import java.util.function.Consumer;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.syncher.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.*;
import net.minecraft.sounds.*;
import net.minecraft.util.Mth;
import net.minecraft.world.*;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.*;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.network.NetworkHooks;
import net.minecraftforge.registries.*;

/**
 * A wooden figure that wears a look. It never walks, thinks or owns real equipment: everything it shows is a picture made from checked text.
 * Only the server changes it, and only for players who may.
 */
public final class Mannequin extends Entity {
    private static final DeferredRegister<EntityType<?>> ENTITIES=DeferredRegister.create(ForgeRegistries.ENTITY_TYPES,"finest_fashion");
    private static final DeferredRegister<Item> ITEMS=DeferredRegister.create(ForgeRegistries.ITEMS,"finest_fashion");
    static final RegistryObject<EntityType<Mannequin>> TYPE=ENTITIES.register("mannequin",()->EntityType.Builder.<Mannequin>m_20704_(Mannequin::new,MobCategory.MISC).m_20699_(.7f,2.05f).m_20702_(10).m_20717_(20).setShouldReceiveVelocityUpdates(false).m_20712_("finest_fashion:mannequin"));
    static final RegistryObject<Item> ITEM=ITEMS.register("mannequin",()->new Boxed(new Item.Properties().m_41487_(16)));
    static void register(){
        var bus=FMLJavaModLoadingContext.get().getModEventBus();ENTITIES.register(bus);ITEMS.register(bus);
        bus.addListener((BuildCreativeModeTabContentsEvent e)->{if(e.getTabKey()==CreativeModeTabs.f_256791_)e.m_246342_(new ItemStack(ITEM.get()));});
    }

    // ------------------------------------------------------------------ what it shows besides the look
    static final int NAME=32;
    /** Pose, stand, name plate and things in its hands. Kinds of armor as in Gear, -1 for none. */
    static final class Setup {
        int pose=1;boolean stand=true,plate;String name="";final int[] armor={-1,-1,-1,-1};final String[] hands={"",""};final boolean[] glint=new boolean[2];
        String text(){
            var o=new JsonObject();o.addProperty("pose",pose);o.addProperty("stand",stand);if(plate)o.addProperty("plate",true);if(!name.isEmpty())o.addProperty("name",name);
            var a=new JsonArray();for(int k:armor)a.add(k);o.add("armor",a);var h=new JsonArray();for(String s:hands)h.add(s);o.add("hands",h);var g=new JsonArray();for(boolean b:glint)g.add(b);o.add("glint",g);return o.toString();
        }
        /** Everything out of range falls back to its default. */
        static Setup parse(String text){
            Setup s=new Setup();if(text==null||text.isEmpty()||text.length()>1000)return s;
            try{
                var o=JsonParser.parseString(text).getAsJsonObject();
                if(o.has("pose")){int p=o.get("pose").getAsInt();if(p>0&&p<POSES)s.pose=p;}
                if(o.has("stand"))s.stand=o.get("stand").getAsBoolean();if(o.has("plate"))s.plate=o.get("plate").getAsBoolean();
                if(o.has("name"))s.name=Look.clean(o.get("name").getAsString(),NAME);
                if(o.has("armor")){var a=o.getAsJsonArray("armor");for(int i=0;i<4&&i<a.size();i++){int k=a.get(i).getAsInt();s.armor[i]=k>=0&&k<6?k:-1;}}
                if(o.has("hands")){var a=o.getAsJsonArray("hands");for(int i=0;i<2&&i<a.size();i++){String id=a.get(i).getAsString();s.hands[i]=item(id)==null?"":id;}}
                if(o.has("glint")){var a=o.getAsJsonArray("glint");for(int i=0;i<2&&i<a.size();i++)s.glint[i]=a.get(i).getAsBoolean();}
            }catch(RuntimeException|StackOverflowError e){return new Setup();}
            return s;
        }
        private static Item item(String id){
            if(id.isEmpty()||id.length()>100)return null;var r=ResourceLocation.m_135820_(id);if(r==null||!ForgeRegistries.ITEMS.containsKey(r))return null;Item i=ForgeRegistries.ITEMS.getValue(r);return i==Items.f_41852_?null:i;
        }
        /** A picture of the item. It is never given to anybody. */
        ItemStack hand(int i){Item it=item(hands[i]);if(it==null)return ItemStack.f_41583_;var s=new ItemStack(it);if(glint[i])s.m_41784_().m_128365_("Enchantments",new net.minecraft.nbt.ListTag(){{add(new CompoundTag());}});return s;}
        void hold(int i,ItemStack s){var id=s.m_41619_()?null:ForgeRegistries.ITEMS.getKey(s.m_41720_());hands[i]=id==null?"":id.toString();glint[i]=!s.m_41619_()&&s.m_41790_();}
    }
    static final int POSES=8;

    private static final EntityDataAccessor<String> LOOK=SynchedEntityData.m_135353_(Mannequin.class,EntityDataSerializers.f_135030_),SETUP=SynchedEntityData.m_135353_(Mannequin.class,EntityDataSerializers.f_135030_),KEEPER=SynchedEntityData.m_135353_(Mannequin.class,EntityDataSerializers.f_135030_);
    private static final EntityDataAccessor<Optional<UUID>> OWNER=SynchedEntityData.m_135353_(Mannequin.class,EntityDataSerializers.f_135041_);
    private static final EntityDataAccessor<Boolean> LOCKED=SynchedEntityData.m_135353_(Mannequin.class,EntityDataSerializers.f_135035_);
    private long struck;private boolean falling;
    /** Read once per change, not once per frame. */
    private String lookText,setupText;private Look look;private Setup setup=new Setup();
    /** Counts the last blow, for a short wobble on the player's side. */
    int wobble=-100;
    public Mannequin(EntityType<? extends Mannequin> type,Level level){super(type,level);}
    @Override protected void m_8097_(){f_19804_.m_135372_(LOOK,"");f_19804_.m_135372_(SETUP,"");f_19804_.m_135372_(KEEPER,"");f_19804_.m_135372_(OWNER,Optional.empty());f_19804_.m_135372_(LOCKED,false);}
    Look look(){String t=f_19804_.m_135370_(LOOK);if(!t.equals(lookText)){lookText=t;look=t.isEmpty()?null:Look.parse(t,true);}return look;}
    Setup setup(){String t=f_19804_.m_135370_(SETUP);if(!t.equals(setupText)){setupText=t;setup=Setup.parse(t);}return setup;}
    String keeper(){return f_19804_.m_135370_(KEEPER);}
    boolean locked(){return f_19804_.m_135370_(LOCKED);}
    boolean owns(Player p){var o=f_19804_.m_135370_(OWNER);return o.isEmpty()||o.get().equals(p.m_20148_())||p.m_20310_(2);}
    /** Whether somebody may dress, turn or take it. */
    boolean may(Player p){return !p.m_5833_()&&p.m_36326_()&&(!locked()||owns(p));}
    boolean near(Player p){return !m_213877_()&&p.m_9236_()==m_9236_()&&p.m_20280_(this)<100;}

    // ------------------------------------------------------------------ changes, on the server
    /** An edit from the salon. text: only what is meant to change. Everything is checked again here. */
    static void edit(ServerPlayer p,int id,String text){
        if(!(p.m_284548_().m_6815_(id) instanceof Mannequin m))return;
        if(!m.near(p)||!m.may(p)){p.m_5661_(m.refusal(),true);return;}
        try{
            var o=JsonParser.parseString(text).getAsJsonObject();
            if(o.has("look")){String t=o.get("look").getAsString();if(t.isEmpty())m.f_19804_.m_135381_(LOOK,"");else{Look l=Look.parse(t,true);if(l!=null)m.f_19804_.m_135381_(LOOK,l.text());}}
            if(o.has("setup"))m.f_19804_.m_135381_(SETUP,Setup.parse(o.get("setup").getAsString()).text());
            if(o.has("yaw")){float y=o.get("yaw").getAsFloat();if(Float.isFinite(y))m.face(y);}
            if(o.has("locked")&&m.owns(p)){
                boolean lock=o.get("locked").getAsBoolean();
                // Somebody who locks a figure without an owner becomes its owner.
                if(lock&&m.f_19804_.m_135370_(OWNER).isEmpty())m.belong(p);m.f_19804_.m_135381_(LOCKED,lock);
            }
        }catch(RuntimeException|StackOverflowError e){/* No edit at all. */}
    }
    private void face(float y){m_146922_(Mth.m_14177_(y));f_19859_=m_146908_();f_19812_=true;}
    private void belong(Player p){f_19804_.m_135381_(OWNER,Optional.of(p.m_20148_()));f_19804_.m_135381_(KEEPER,p.m_36316_().getName());}
    private Component refusal(){return keeper().isEmpty()||!locked()?Component.m_237115_("finest_fashion.mannequin.far"):Component.m_237110_("finest_fashion.mannequin.locked",keeper());}

    // ------------------------------------------------------------------ in the world
    @Override public InteractionResult m_6096_(Player p,InteractionHand hand){
        if(hand!=InteractionHand.MAIN_HAND||p.m_5833_())return InteractionResult.PASS;
        if(!may(p)){if(!m_9236_().f_46443_)p.m_5661_(refusal(),true);return InteractionResult.m_19078_(m_9236_().f_46443_);}
        if(p.m_6144_()){if(!m_9236_().f_46443_){face(Math.round(m_146908_()/22.5f)*22.5f+22.5f);m_5496_(SoundEvents.f_12638_,.6f,.9f);}return InteractionResult.m_19078_(m_9236_().f_46443_);}
        if(m_9236_().f_46443_)DistExecutor.unsafeRunWhenOn(Dist.CLIENT,()->()->Vitrine.open(this));
        return InteractionResult.m_19078_(m_9236_().f_46443_);
    }
    /** Two quick blows take it down, as with an armor stand. What it wears stays with it. Nothing else can harm it. */
    @Override public boolean m_6469_(DamageSource source,float amount){
        if(m_9236_().f_46443_||m_213877_()||!(source.m_7639_() instanceof ServerPlayer p)||source.m_269014_())return false;
        if(!may(p)){p.m_5661_(refusal(),true);return false;}
        long now=m_9236_().m_46467_();
        if(!p.m_7500_()&&now-struck>8){struck=now;m_9236_().m_7605_(this,(byte)32);m_5496_(SoundEvents.f_12634_,.8f,.9f);m_146852_(GameEvent.f_223706_,p);return true;}
        ((ServerLevel)m_9236_()).m_8767_(new BlockParticleOption(ParticleTypes.f_123794_,Blocks.f_50705_.m_49966_()),m_20185_(),m_20227_(.6),m_20189_(),12,.2,.45,.2,.04);m_5496_(SoundEvents.f_12630_,1,.95f);
        // In creative mode only a dressed figure is worth keeping.
        if(!p.m_7500_()||!f_19804_.m_135370_(LOOK).isEmpty()){var s=boxed();if(!p.m_150109_().m_36054_(s))m_19983_(s);}
        m_146852_(GameEvent.f_223707_,p);m_146870_();return true;
    }
    @Override public void m_7822_(byte n){if(n==32)wobble=f_19797_;else super.m_7822_(n);}
    private ItemStack boxed(){
        var s=new ItemStack(ITEM.get());var t=new CompoundTag();if(!f_19804_.m_135370_(LOOK).isEmpty())t.m_128359_("Look",f_19804_.m_135370_(LOOK));if(!f_19804_.m_135370_(SETUP).isEmpty())t.m_128359_("Setup",f_19804_.m_135370_(SETUP));
        if(!t.m_128456_())s.m_41784_().m_128365_("Mannequin",t);return s;
    }
    /** It stands still. Every now and then it looks whether the floor is still there. */
    @Override public void m_8119_(){
        if(f_19803_){super.m_8119_();return;}
        if(m_9236_().f_46443_)return;
        if(m_20186_()<m_9236_().m_141937_()-64){m_146870_();return;}
        if(!falling&&(f_19797_+m_19879_()&15)!=0)return;
        falling=m_9236_().m_45756_(this,m_20191_().m_82386_(0,-.06,0));
        if(falling){m_20334_(0,Math.max(-2,m_20184_().f_82480_-.04),0);m_6478_(MoverType.SELF,m_20184_());if(m_20096_()){falling=false;m_20256_(Vec3.f_82478_);}f_19812_=true;}
    }
    @Override public boolean m_6087_(){return !m_213877_();}
    @Override public boolean m_6094_(){return false;}
    @Override public boolean m_6063_(){return false;}
    @Override public boolean m_6128_(){return true;}
    @Override public boolean m_5825_(){return true;}
    @Override public boolean m_6051_(){return false;}
    @Override public net.minecraft.world.level.material.PushReaction m_7752_(){return net.minecraft.world.level.material.PushReaction.NORMAL;}
    @Override protected boolean m_7341_(Entity e){return false;}
    @Override public ItemStack m_142340_(){return boxed();}
    @Override public Component m_7755_(){String n=setup().name;return n.isEmpty()?super.m_7755_():Component.m_237113_(n);}
    @Override protected float m_6380_(Pose pose,EntityDimensions size){return 1.62f;}
    @Override public AABB m_6921_(){return m_20191_().m_82377_(1.1,.5,1.1);}
    @Override protected void m_7378_(CompoundTag t){
        Look l=t.m_128441_("Look")?Look.parse(t.m_128461_("Look"),true):null;f_19804_.m_135381_(LOOK,l==null?"":l.text());f_19804_.m_135381_(SETUP,Setup.parse(t.m_128461_("Setup")).text());
        f_19804_.m_135381_(OWNER,t.m_128403_("Owner")?Optional.of(t.m_128342_("Owner")):Optional.empty());f_19804_.m_135381_(KEEPER,Look.clean(t.m_128461_("OwnerName"),NAME));f_19804_.m_135381_(LOCKED,t.m_128471_("Locked"));
    }
    @Override protected void m_7380_(CompoundTag t){
        t.m_128359_("Look",f_19804_.m_135370_(LOOK));t.m_128359_("Setup",f_19804_.m_135370_(SETUP));f_19804_.m_135370_(OWNER).ifPresent(u->t.m_128362_("Owner",u));t.m_128359_("OwnerName",keeper());t.m_128379_("Locked",locked());
    }
    @Override public Packet<ClientGamePacketListener> m_5654_(){return NetworkHooks.getEntitySpawningPacket(this);}

    // ------------------------------------------------------------------ carried
    static final class Boxed extends Item {
        Boxed(Properties p){super(p);}
        @Override public InteractionResult m_6225_(UseOnContext c){
            var level=c.m_43725_();var player=c.m_43723_();
            var at=new net.minecraft.world.item.context.BlockPlaceContext(c).m_8083_();
            Vec3 spot=Vec3.m_82539_(at);
            // On top of a block it stands where the player points, so figures can be grouped freely.
            if(c.m_43719_()==net.minecraft.core.Direction.UP)spot=c.m_43720_();
            else if(c.m_43719_()==net.minecraft.core.Direction.DOWN)return InteractionResult.FAIL;
            AABB box=TYPE.get().m_20680_().m_20393_(spot);
            if(!level.m_45756_(null,box.m_82406_(.02))||!level.m_45976_(Mannequin.class,box).isEmpty())return InteractionResult.FAIL;
            var s=c.m_43722_();
            if(level instanceof ServerLevel server){
                if(player!=null&&!player.m_36204_(at,c.m_43719_(),s))return InteractionResult.FAIL;
                var m=TYPE.get().m_20615_(server);if(m==null)return InteractionResult.FAIL;
                float yaw=Mth.m_14143_((Mth.m_14177_(c.m_7074_()-180)+11.25f)/22.5f)*22.5f;m.m_7678_(spot.f_82479_,spot.f_82480_,spot.f_82481_,yaw,0);
                var t=s.m_41783_()==null?null:s.m_41783_().m_128469_("Mannequin");
                if(t!=null&&t.m_128441_("Look")){Look l=Look.parse(t.m_128461_("Look"),true);if(l!=null)m.f_19804_.m_135381_(LOOK,l.text());}
                m.f_19804_.m_135381_(SETUP,Setup.parse(t==null?"":t.m_128461_("Setup")).text());
                if(s.m_41788_()){var n=m.setup();n.name=Look.clean(s.m_41786_().getString(),NAME);n.plate=true;m.f_19804_.m_135381_(SETUP,n.text());}
                if(player!=null){m.belong(player);m.f_19804_.m_135381_(LOCKED,true);}
                server.m_47205_(m);m.m_5496_(SoundEvents.f_12635_,.8f,.85f);m.m_146852_(GameEvent.f_157810_,player);
            }
            if(player==null||!player.m_150110_().f_35937_)s.m_41774_(1);
            return InteractionResult.m_19078_(level.f_46443_);
        }
        @Override public void m_7373_(ItemStack s,Level level,List<Component> lines,TooltipFlag flag){
            var t=s.m_41783_()==null?null:s.m_41783_().m_128469_("Mannequin");if(t==null||!t.m_128441_("Look"))return;
            Look l=Look.parse(t.m_128461_("Look"),true);if(l!=null)lines.add(Component.m_237110_("finest_fashion.mannequin.wears",l.name).m_130940_(net.minecraft.ChatFormatting.GRAY));
        }
    }
}
