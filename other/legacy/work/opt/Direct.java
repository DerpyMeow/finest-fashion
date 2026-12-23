package dev.mian.ronova.client.look;
import com.mojang.blaze3d.vertex.PoseStack;
import dev.mian.ronova.port.VertexConsumer;
import org.joml.Vector3f;
import java.util.Arrays;

/** Only for complete entity vertices with the vanilla field order. */
public final class Direct implements VertexConsumer {
 private static final int[] ENTITY={1,2,4,8,16,32};
 private final com.mojang.blaze3d.vertex.VertexConsumer buffer;
 private final Vector3f temp=new Vector3f();
 private float x,y,z,u,v,r,g,b,a;
 private int light,overlay;
 private Direct(com.mojang.blaze3d.vertex.VertexConsumer target){buffer=target;}
 public static VertexConsumer choose(VertexConsumer fallback,int[] order,com.mojang.blaze3d.vertex.VertexConsumer target){
  return Arrays.equals(ENTITY,order)&&target!=null?new Direct(target):fallback;
 }
 public Direct addVertex(PoseStack.Pose pose,float x,float y,float z){
  pose.m_252922_().transformPosition(x,y,z,temp);
  return addVertex(temp.x(),temp.y(),temp.z());
 }
 public Direct addVertex(float x,float y,float z){this.x=x;this.y=y;this.z=z;return this;}
 public Direct setColor(int r,int g,int b,int a){this.r=r/255f;this.g=g/255f;this.b=b/255f;this.a=a/255f;return this;}
 public Direct setUv(float u,float v){this.u=u;this.v=v;return this;}
 public Direct setOverlay(int i){overlay=i;return this;}
 public Direct setLight(int i){light=i;return this;}
 public Direct setUv1(int lo,int hi){overlay=(lo&65535)|(hi<<16);return this;}
 public Direct setUv2(int lo,int hi){light=(lo&65535)|(hi<<16);return this;}
 public Direct setNormal(PoseStack.Pose pose,float x,float y,float z){
  pose.m_252943_().transform(x,y,z,temp).normalize();
  return setNormal(temp.x(),temp.y(),temp.z());
 }
 public Direct setNormal(float nx,float ny,float nz){
  buffer.m_5954_(x,y,z,r,g,b,a,u,v,overlay,light,nx,ny,nz);return this;
 }
}
