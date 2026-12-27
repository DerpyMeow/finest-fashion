package dev.finestfashion;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.world.entity.LivingEntity;
import java.util.Arrays;
/** The model of the game, posed as the game does it for the movements that the checks play. */
final class Puppet {
 static void pose(ModelPart[] m,LivingEntity p,float stride,float speed,float time){
  for(ModelPart q:m){q.f_104200_=q.f_104201_=q.f_104202_=q.f_104203_=q.f_104204_=q.f_104205_=0;}
  ModelPart head=m[0],body=m[2],left=m[3],right=m[4];
  left.f_104200_=5;right.f_104200_=-5;left.f_104201_=right.f_104201_=2;
  double c=Math.cos(stride*.6662)*speed;right.f_104203_=(float)-c;left.f_104203_=(float)c;
  if(p.m_20159_()){right.f_104203_-=.628f;left.f_104203_-=.628f;}
  if(p.m_6047_()){body.f_104203_=.5f;right.f_104203_+=.4f;left.f_104203_+=.4f;head.f_104201_=4.2f;body.f_104201_=3.2f;left.f_104201_=right.f_104201_=5.2f;}
  float a=(float)(Math.cos(time*.09)*.05+.05),b=(float)Math.sin(time*.067)*.05f;right.f_104205_+=a;left.f_104205_-=a;right.f_104203_+=b;left.f_104203_-=b;
  if(p.m_6067_())head.f_104203_=-.785f;if(p.m_21255_())head.f_104203_=-.785f;
 }
 /** Where the middle of the figure lies at each tenth of a pixel, from -1 downwards. In a crouch the hips swing far back, otherwise it is the axis. */
 static float[] axis(Loom l,boolean crouch,int rows){
  float[] mid=new float[rows];if(!crouch)return mid;
  Arrays.fill(mid,99);
  for(int b=0;b<l.used;b++){var c=l.bolts.get(b);if(c.mesh==null||c.slot!=2&&c.slot!=5)continue;
   for(int i=0;i<c.mesh.weight.length;i++){float x=c.data[i*6]*16,z=c.data[i*6+2]*16;int h=(int)((c.data[i*6+1]*16+1)*10);if(Math.abs(x)>1.6f||h<0||h>=rows)continue;for(int k=Math.max(0,h-6);k<Math.min(rows,h+7);k++)mid[k]=Math.min(mid[k],z);}}
  float last=0;for(int h=0;h<rows;h++){if(mid[h]<90)last=mid[h]+4.5f;mid[h]=last;}
  return mid;
 }
}
