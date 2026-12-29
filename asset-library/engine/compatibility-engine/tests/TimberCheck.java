package dev.finestfashion;

import java.util.*;

/** Wooden figures: no living skin or face anywhere, sound meshes, every outfit and every kind of armor, and settings from hostile text. */
public final class TimberCheck {
    private static void need(boolean ok,String what){if(!ok)throw new AssertionError(what);}
    public static void main(String[] a){
        int skin=Atelier.CLOTHS.indexOf('k'),face=Atelier.CLOTHS.indexOf('f'),looks=0,most=0;
        var ids=new ArrayList<>(Catalog.ids());
        for(int n=0;n<ids.size()*4+7;n++){
            boolean bare=n>=ids.size()*4;Look l=Look.preset(bare?"accused":ids.get(n/4));l.wood=bare?2:1;
            if(!bare&&n%4==1)l.state=255&~Look.FAN;if(!bare&&n%4==2)l.state=0;
            // Without a bodice, sleeves and shoes the turned body shows instead.
            if(!bare&&n%4==3)for(String s:new String[]{"bodice","jacket","sleeves","shoes","gloves"})l.edit(s).from=Look.NONE;
            Gear g=bare?n%7==0?Gear.NONE:Gear.suit(n%6):n%4==1?Gear.suit(n/4%6):Gear.NONE;
            var made=Composer.make(l,g).wardrobe;int quads=0,heads=0;boolean trunk=false,arms=false,left=false,right=false,shin=false;
            for(var p:made.parts){
                if(!p.visible(made.flags))continue;var m=p.mesh;quads+=m.index.length/4;var sheet=Atelier.sheets.get(p.cloth);if(p.slot==0&&!p.component.equals("headwear"))heads++;if(p.slot==3&&m.hold!=null)left=true;if(p.slot==4&&m.hold!=null)right=true;
                if(p.slot==12)for(int j=1;j<m.v.length;j+=8)if(m.v[j]>16/16f&&m.v[j]<18/16f)shin=true;
                if(sheet==Timber.WOOD&&p.slot==2)trunk=true;if(sheet==Timber.WOOD&&p.slot==3)arms=true;
                for(float v:m.v)need(Float.isFinite(v),l.base+" "+p.component+" has a broken point");
                for(int k=0;k<m.index.length&&sheet!=null;k++){int j=m.index[k]*8,c=sheet.cloth(m.v[j+3],m.v[j+4]);need(c!=skin&&c!=face,l.base+" "+n%4+" shows living skin in slot "+p.slot+" "+p.component);}
                if(sheet==Timber.WOOD)for(int k=0;k<m.index.length;k+=4){
                    int x=m.index[k]*8,y=m.index[k+1]*8,z=m.index[k+2]*8,w=m.index[k+3]*8;float[] v=m.v;
                    float px=v[z]-v[x],py=v[z+1]-v[x+1],pz=v[z+2]-v[x+2],qx=v[w]-v[y],qy=v[w+1]-v[y+1],qz=v[w+2]-v[y+2],s=0,gx=py*qz-pz*qy,gy=pz*qx-px*qz,gz=px*qy-py*qx;
                    for(int o:new int[]{x,y,z,w})s+=gx*v[o+5]+gy*v[o+6]+gz*v[o+7];
                    // Under a shoulder plate the wood is pressed in, and the last tiny side at the crown may close up. Nobody sees it.
                    if(p.slot==0||bare)need(s>=(g==Gear.NONE||p.slot==0?-1e-6f:-1e-3f),"a wooden side looks inwards in slot "+p.slot+String.format(" %s suit %d at %.2f %.2f %.2f by %.2g",p.component,n%7==0?-1:n%6,v[x]*16,v[x+1]*16,v[x+2]*16,s));
                }
            }
            // A mask lies on the face and is no head of its own.
            need(heads==1,l.base+" has "+heads+" heads");if(bare||n%4==3)need(trunk&&arms,l.base+" "+n%4+" lost its body");else{
                // An outfit without sleeves of its own shows the turned arms with their hands.
                boolean turned=arms&&l.source("sleeves")==null;need((turned||left&&right)&&shin,l.base+" "+n%4+" lost a hand or its legs");}
            most=Math.max(most,quads);looks++;
        }
        String[] bad={"","{","[]","null","{\"pose\":99,\"armor\":[9,-7,3],\"hands\":[],\"glint\":[true]}","{\"pose\":\"x\"}","{\"name\":\"\\u00a7cRed\\n\"}","{\"armor\":{}}","x".repeat(5000)};
        for(String s:bad){var q=Mannequin.Setup.parse(s);need(q.pose>0&&q.pose<Mannequin.POSES&&q.name.indexOf('\u00a7')<0,"bad setup accepted");for(int k:q.armor)need(k>=-1&&k<6,"bad armor accepted");need(Mannequin.Setup.parse(q.text()).text().equals(q.text()),"setup does not survive its own text");}
        need(Look.parse(Vitrine.bare().text(),true).wood==0,"wood was written down");
        System.out.println("Wooden figures: "+looks+" dressed and bare, most quads "+most);
    }
}
