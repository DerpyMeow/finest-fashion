package dev.finestfashion;
import static dev.finestfashion.FinestFashion.*;
import net.minecraftforge.client.event.*;
import java.util.*;

/** The figures: which one a look gets, what old saves become, and every preset on every figure in motion. */
public class FigureCheck extends LookCheck {
 static float[] span(Wardrobe w,int slot){float lo=1e9f,hi=-1e9f;for(var q:w.parts)if(q.slot==slot)for(int j=1;j<q.mesh.v.length;j+=8){lo=Math.min(lo,q.mesh.v[j]*16);hi=Math.max(hi,q.mesh.v[j]*16);}return new float[]{lo,hi};}
 void wear(Look l){l.tidy();Avatar.self.look=l;Avatar.self.shown=null;Avatar.self.change(true);}
 void verify()throws Exception{
  var all=Catalog.figures();assert all.containsKey(Catalog.CLASSIC)&&Catalog.measures(Catalog.CLASSIC)==null&&all.size()>=3:all;
  for(String id:all.keySet())if(!id.equals(Catalog.CLASSIC)){
   Look l=Look.preset("winter");l.shape=id;Stature s=Stature.of(l);assert s!=Stature.CLASSIC&&Stature.of(l)==s:id;
   assert s.hip<s.knee&&s.knee<s.ankle&&s.hip>7&&s.ankle<24&&s.tall>=1&&s.tall<1.12f&&s.hipGirth>s.kneeGirth&&s.kneeGirth>s.ankleGirth:id+" "+s.hip+" "+s.knee+" "+s.ankle+" "+s.hipGirth+" "+s.kneeGirth+" "+s.ankleGirth;
  }
  // Who gets which figure: chosen by hand, the preset's own, or the one that suits a short skirt.
  String brief=Catalog.ids().stream().filter(o->Catalog.legged(o)!=null).findFirst().orElseThrow(),legs=Catalog.legged(brief);
  Look a=Look.preset("winter");assert a.figure().equals(Catalog.CLASSIC)&&Stature.of(a)==Stature.CLASSIC&&!a.altered();
  a.edit("skirt").from=brief;assert a.figure().equals(legs);a.shape=Catalog.CLASSIC;assert Stature.of(a)==Stature.CLASSIC;
  Look b=Look.preset(brief);assert b.figure().equals(legs)&&!b.altered();b.shape=Catalog.CLASSIC;assert b.altered();
  // Its choice is saved. A look from before 2.6 names no figure, and an unknown one falls back with a note.
  Look c=Look.parse(b.text(),false);assert c.shape.equals(Catalog.CLASSIC)&&c.text().equals(b.text());
  String old=Look.preset("scarletregent").text();assert !old.contains("\"figure\"")&&Look.parse(old,false).shape==null;
  var notes=new Look.Notes();Look odd=Look.parse(b.text().replace("\""+Catalog.CLASSIC+"\"","\"1-1-999\""),false,notes);assert odd!=null&&odd.shape==null&&notes.size()==1:notes;
  // A preset without a file of its own can still be undressed piece by piece.
  int bare=0;for(String id:Catalog.ids())if(Catalog.mixed(id)&&Integer.getInteger("share",0)==0)for(String slot:Look.SLOTS)if(Catalog.home(id,slot)!=null){Look l=Look.preset(id);l.edit(slot).from=Look.NONE;l.tidy();assert Composer.make(l).wardrobe.parts.length>0:id+" without "+slot;bare++;}
  assert bare>0||Integer.getInteger("share",0)!=0:"No preset borrows its pieces";
  // Every preset on every figure, in every kind of movement. The feet stay on the ground, and nothing loses its place.
  Setup.layers(new EntityRenderersEvent.AddLayers());d=Events.active.get(EntityRenderersEvent.AddLayers.current);step();Events.worn=true;int made=0;
  int share=Integer.getInteger("share",0),of=Integer.getInteger("of",1);var ids=Catalog.ids();
  for(int n=share;n<ids.size();n+=of){
   Look first=Look.preset(ids.get(n));first.shape=Catalog.CLASSIC;wear(first);float[][] was=new float[21][];for(int k=0;k<21;k++)was[k]=span(Wardrobe.current,k);int parts=Wardrobe.current.parts.length;
   for(String id:all.keySet()){
    Look l=Look.preset(ids.get(n));l.shape=id;wear(l);Wardrobe w=Wardrobe.current;assert w.build==Stature.of(l)&&w.parts.length==parts:l.base+" "+id;
    for(int k=0;k<21;k++){float[] is=span(w,k);if(was[k][0]>1e8f)continue;assert is[0]>-26&&is[1]<Math.max(24.6f,was[k][1]+.6f):l.base+" "+id+" slot "+k+" "+Arrays.toString(is)+" "+Arrays.toString(was[k]);}
    for(var q:w.parts)for(float f:q.mesh.v)assert f==f&&Math.abs(f)<100:l.base+" "+id;
    for(int m=0;m<4;m++){p.run=m==1;p.crouch=m==2;p.ride=m==3;for(int i=0;i<3;i++){step();draw();}}p.run=p.crouch=p.ride=false;made++;
   }
  }
  System.out.println("FigureCheck: "+all.size()+" figures, "+made+" dressed figures in four movements");
 }
 public static void main(String[] a)throws Exception{new FigureCheck().verify();}
}
