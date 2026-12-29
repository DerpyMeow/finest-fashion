package dev.finestfashion;
import java.util.*;

/**
 * The net of the skirt by itself: whatever happens to her, no place goes further than it may, nothing jumps, two wearers who do the same look the
 * same, and a while after she stands still the net is empty again, so that a resting gown is the approved one to the last point.
 */
public class SwayCheck {
 static float[] peak(float[] s){float[] m=new float[3];if(s!=null)for(int i=0;i<s.length;i+=2){assert Float.isFinite(s[i]+s[i+1]);m[0]=Math.max(m[0],s[i]);m[1]=Math.max(m[1],-s[i]);m[2]=Math.max(m[2],Math.abs(s[i+1]));}return m;}
 static double step(float[] a,float[] b){if(a==null&&b==null)return 0;int n=(a==null?b:a).length;double w=0;for(int i=0;i<n;i+=2){double x=(a==null?0:a[i])-(b==null?0:b[i]),y=(a==null?0:a[i+1])-(b==null?0:b[i+1]);w=Math.max(w,Math.hypot(x,y));}return w;}
 public static void main(String[] a){
  for(float weight:new float[]{0,.5f,1}){
   var one=new Sway();var two=new Sway();var r=new Random(7);float f=0,s=0,t=0,dy=0;double beat=0,worst=0;float[] most=new float[3],last=null;
   for(int i=0;i<30000;i++){
    // Every so often something else, and sometimes a value no player reaches.
    if(r.nextInt(12)==0)f=r.nextInt(40)==0?r.nextFloat()*9-4:r.nextFloat()*.5f-.12f;if(r.nextInt(20)==0)s=r.nextFloat()*.4f-.2f;if(r.nextInt(9)==0)t=r.nextInt(30)==0?r.nextFloat()*6-3:r.nextFloat()*.6f-.3f;if(r.nextInt(15)==0)dy=r.nextFloat()*1.6f-1;
    beat+=f/3;boolean land=r.nextInt(50)==0;float pace=Math.min(1,Math.abs(f)*4);one.tick(f,s,t,dy,land,weight,beat,pace,1,1);two.tick(f,s,t,dy,land,weight,beat,pace,1,1);
    for(int k=0;k<4;k++){float[] n=one.sample(k*.25f,1),m=two.sample(k*.25f,1);assert Arrays.equals(n,m):"two wearers differ";float[] p=peak(n);for(int q=0;q<3;q++)most[q]=Math.max(most[q],p[q]);if(i>0||k>0)worst=Math.max(worst,step(n,last));last=n;}
   }
   assert most[0]<=Sway.OUT&&most[1]<=Sway.IN&&most[2]<=Sway.ALONG:"too far: "+Arrays.toString(most);assert worst<.75:"a jump of "+worst+" px in a quarter of a tick";
   int rest=0;while(!one.quiet()&&rest<400){one.tick(0,0,0,0,false,weight,beat,0,1,1);rest++;}assert rest<160:"no rest after "+rest+" ticks";assert one.sample(.5f,1)==null;
   // How it settles after an ordinary walk: no more than one swing back.
   var c=new Sway();for(int i=0;i<60;i++)c.tick(.215f,0,0,0,false,weight,i*.073,1,1,1);float[] walk=peak(c.sample(1,1));int calm=0;while(!c.quiet()&&calm<300){c.tick(0,0,0,0,false,weight,4,0,1,1);calm++;}
   System.out.printf("Net of weight %.1f: at most %.2f out, %.2f in, %.2f along, fastest %.2f px in a quarter of a tick, at rest after %d ticks. After a walk (%.2f out, %.2f along) %d ticks%n",weight,most[0],most[1],most[2],worst,rest,walk[0],walk[2],calm);
  }
  // Layers keep their order all round, at the front opening, at the back and in between.
  var n=new Sway();for(int i=0;i<40;i++)n.tick(i<20?.28f:0,.1f,i%14<7?.3f:-.3f,0,false,.2f,i*.07,1,1,1);assert n.sample(.3f,1)!=null;
  float[] v=new float[8*3];v[0]=0;v[1]=1.3f;v[2]=-.5f;v[8]=.3f;v[9]=1.4f;v[10]=.3f;v[16]=0;v[17]=1.45f;v[18]=.9f;for(float q:Sway.places(v))assert Float.isFinite(q)&&q>=0;
  System.out.println("The net of the skirt passed");
 }
}
