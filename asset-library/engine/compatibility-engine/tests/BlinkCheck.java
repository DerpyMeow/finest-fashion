package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraftforge.client.event.*;
import java.util.*;

/** While the eyes are shut only the face changes its picture. A mask once went to another part of its texture with every blink. Every outfit, both hairstyles, every face, every hat. */
public class BlinkCheck extends GaitCheck {
 void verify(){
  Atelier.on=true;Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();
  int looks=0,shut=0;var bad=new TreeMap<String,Integer>();var all=new ArrayList<Look>();
  for(String id:Catalog.ids())for(int hair=0;hair<2;hair++){Look l=Look.preset(id);l.state=l.state&~Look.HAIR|Look.HAT|Look.VEIL|(hair==1?Look.HAIR:0);all.add(l);}
  for(String slot:new String[]{"face","headwear"})for(String s:Catalog.sources())if(Composer.offers(s,slot)){Look l=Look.preset("rose");l.edit(slot).from=s;l.state|=Look.HAT;all.add(l);}
  for(Look l:all){
   Avatar.self.look=l;Avatar.self.shown=null;Avatar.self.change(true);step();looks++;Loom loom=Avatar.at.loom;boolean any=false;
   for(int open=1;open>=0;open--){
    d.masked=true;loom.key=null;Puppet.pose(d.parts,p,tick,0,0);d.m_6494_(new PoseStack(),type->(x,y,z,r,g,b,a,u,v,o,n,nx,ny,nz)->{},137,p,0,0,.5f,open==1?1000:955+73,0,0);d.masked=false;
    for(int i=0;i<loom.used;i++){var c=loom.bolts.get(i);if(c.offset==0)continue;any=true;String of="?";for(var q:Wardrobe.current.parts)if(q.mesh==c.mesh)of=q.component;if(open==1||!of.equals("face"))bad.merge(of+" "+l.source("headwear"),1,Integer::sum);}
   }
   if(any)shut++;
  }
  System.out.println("Blinks: "+looks+" looks, "+shut+" change the picture of the face, "+bad.size()+" pieces beside it do "+bad);
  assert bad.isEmpty():bad;assert shut>0:"nobody blinks here";
 }
 public static void main(String[] a){new BlinkCheck().verify();}
}
