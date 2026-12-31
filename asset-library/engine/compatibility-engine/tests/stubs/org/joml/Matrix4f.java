package org.joml;
/** Moves points only when PoseStack.real is on. The reference streams are drawn without any pose. */
public class Matrix4f implements Matrix4fc{
 public float[] m={1,0,0,0, 0,1,0,0, 0,0,1,0};
 public float m10(){return m[1];} public float m11(){return m[5];} public float m12(){return m[9];}
 public Matrix4f set(Matrix4fc o){m=((Matrix4f)o).m.clone();return this;}
 public Matrix4f(){} public Matrix4f(Matrix4fc o){m=((Matrix4f)o).m.clone();}
 public Vector3f transformPosition(float x,float y,float z,Vector3f v){v.x=m[0]*x+m[1]*y+m[2]*z+m[3];v.y=m[4]*x+m[5]*y+m[6]*z+m[7];v.z=m[8]*x+m[9]*y+m[10]*z+m[11];return v;}
 public void move(float x,float y,float z){for(int r=0;r<12;r+=4)m[r+3]+=m[r]*x+m[r+1]*y+m[r+2]*z;}
 public void turn(Quaternionf q){Matrix3f.turn(m,4,q);}
 /** Only for poses, whose last row is 0 0 0 1. */
 public Matrix4f invert(Matrix4f r){
  float a=m[0],b=m[1],c=m[2],d=m[4],e=m[5],f=m[6],g=m[8],h=m[9],i=m[10],x=m[3],y=m[7],z=m[11],t=1/(a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g));
  float[] n={(e*i-f*h)*t,(c*h-b*i)*t,(b*f-c*e)*t,0,(f*g-d*i)*t,(a*i-c*g)*t,(c*d-a*f)*t,0,(d*h-e*g)*t,(b*g-a*h)*t,(a*e-b*d)*t,0};
  for(int k=0;k<12;k+=4)n[k+3]=-(n[k]*x+n[k+1]*y+n[k+2]*z);r.m=n;return r;
 }
 public Matrix4f mul(Matrix4fc o){
  float[] b=((Matrix4f)o).m,n=new float[12];
  for(int r=0;r<12;r+=4)for(int c=0;c<4;c++)n[r+c]=m[r]*b[c]+m[r+1]*b[4+c]+m[r+2]*b[8+c]+(c==3?m[r+3]:0);
  m=n;return this;
 }
 public Vector3f transformDirection(float x,float y,float z,Vector3f v){v.x=m[0]*x+m[1]*y+m[2]*z;v.y=m[4]*x+m[5]*y+m[6]*z;v.z=m[8]*x+m[9]*y+m[10]*z;return v;}
 public Vector3f transformPosition(Vector3f v){return transformPosition(v.x,v.y,v.z,v);}
 public Matrix4f mul(Matrix4fc o,Matrix4f r){r.m=new Matrix4f(this).mul(o).m;return r;}
 public Matrix4f rotate(Quaternionfc q){turn((Quaternionf)q);return this;}
 public Matrix4f rotateX(float a){return rotate(new Quaternionf().rotationX(a));} public Matrix4f rotateZ(float a){return rotate(new Quaternionf().rotationZ(a));}
 public Matrix4f scale(float x,float y,float z){for(int r=0;r<12;r+=4){m[r]*=x;m[r+1]*=y;m[r+2]*=z;}return this;} public Matrix4f scale(float f){return scale(f,f,f);}
 public Matrix4f translate(float x,float y,float z){move(x,y,z);return this;}
 public Matrix4f translation(Vector3fc v){m=new float[]{1,0,0,v.x(), 0,1,0,v.y(), 0,0,1,v.z()};return this;}
 public Vector3f transformDirection(Vector3f v){return transformDirection(v.x,v.y,v.z,v);}
}
