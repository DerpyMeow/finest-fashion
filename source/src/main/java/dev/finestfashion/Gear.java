package dev.finestfashion;

import java.util.function.Function;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.*;
import net.minecraft.world.item.armortrim.ArmorTrim;

/** The real armor somebody wears, as far as it can be seen. Only appearance is read, nothing is ever changed. */
record Gear(Piece head,Piece chest,Piece legs,Piece feet) {
    static final int LEATHER=0,MAIL=1,IRON=2,GOLD=3,DIAMOND=4,NETHERITE=5;
    static final String[] KINDS={"leather","chainmail","iron","gold","diamond","netherite"};
    /** kind: which construction. color: of leather, else -1. trim: pattern 0 to 15, or -1. metal: color of the trim. */
    record Piece(int kind,int color,boolean glint,int trim,int metal){
        static Piece of(int kind){return new Piece(kind,kind==LEATHER?0xa06540:-1,false,-1,-1);}
    }
    static final Gear NONE=new Gear(null,null,null,null);
    boolean none(){return head==null&&chest==null&&legs==null&&feet==null;}
    Piece at(int i){return switch(i){case 0->head;case 1->chest;case 2->legs;default->feet;};}
    static Gear suit(int kind){var p=Piece.of(kind);return new Gear(p,p,p,p);}

    static Gear of(Function<EquipmentSlot,ItemStack> worn){
        Piece a=piece(worn.apply(EquipmentSlot.HEAD),EquipmentSlot.HEAD),b=piece(worn.apply(EquipmentSlot.CHEST),EquipmentSlot.CHEST),
            c=piece(worn.apply(EquipmentSlot.LEGS),EquipmentSlot.LEGS),d=piece(worn.apply(EquipmentSlot.FEET),EquipmentSlot.FEET);
        return a==null&&b==null&&c==null&&d==null?NONE:new Gear(a,b,c,d);
    }
    /** Elytra, pumpkins and heads are no armor. The game draws those itself. */
    static Piece piece(ItemStack s,EquipmentSlot slot){
        if(s==null||s.m_41619_()||!(s.m_41720_() instanceof ArmorItem armor)||armor.m_40402_()!=slot)return null;
        var m=armor.m_40401_();int kind=NETHERITE,color=-1;
        if(m==ArmorMaterials.LEATHER)kind=LEATHER;else if(m==ArmorMaterials.CHAIN)kind=MAIL;else if(m==ArmorMaterials.IRON)kind=IRON;
        else if(m==ArmorMaterials.GOLD)kind=GOLD;else if(m==ArmorMaterials.DIAMOND)kind=DIAMOND;
        else if(m==ArmorMaterials.TURTLE){kind=LEATHER;color=0x4f9a4a;}
        if(kind==LEATHER&&color<0)color=armor instanceof DyeableLeatherItem dyed?dyed.m_41121_(s)&0xffffff:0xa06540;
        int trim=-1,metal=-1;
        var tag=s.m_41783_();var level=Minecraft.m_91087_().f_91073_;
        if(tag!=null&&tag.m_128441_("Trim")&&level!=null){
            var t=ArmorTrim.m_266285_(level.m_9598_(),s);
            if(t.isPresent()){
                String name=t.get().m_266429_().m_203334_().f_266052_().m_135815_();
                trim=TRIMS.indexOf(name);if(trim<0)trim=Math.floorMod(name.hashCode(),TRIMS.size());
                var material=t.get().m_266210_().m_203334_();var style=material.f_266021_().m_7383_().m_131135_();
                metal=switch(material.f_265854_()){
                    case "quartz"->0xe9ddd0;case "iron"->0xd6dcdf;case "netherite"->0x5a4b50;case "redstone"->0xb0170c;case "copper"->0xc9744f;
                    case "gold"->0xf2c53d;case "emerald"->0x17b14a;case "diamond"->0x73f0dc;case "lapis"->0x2f58a8;case "amethyst"->0xa865d8;
                    default->style==null?0xe8e8e8:style.m_131265_();};
            }
        }
        return new Piece(kind,color,s.m_41790_(),trim,metal);
    }
    /** In the order of the tiles of armor/trim.png. */
    static final java.util.List<String> TRIMS=java.util.List.of("coast","sentry","dune","wild","ward","eye","vex","tide","snout","rib","spire","wayfinder","shaper","silence","raiser","host");
}
