package org.joml;
public class Matrix3f implements Matrix3fc{
 public float[] m={1,0,0, 0,1,0, 0,0,1};
 public Matrix3f set(Matrix3fc o){m=((Matrix3f)o).m.clone();return this;}
 public Matrix3f(){} public Matrix3f(Matrix3fc o){m=((Matrix3f)o).m.clone();}
 public Vector3f transform(float x,float y,float z,Vector3f v){v.x=m[0]*x+m[1]*y+m[2]*z;v.y=m[3]*x+m[4]*y+m[5]*z;v.z=m[6]*x+m[7]*y+m[8]*z;return v;}
 public void turn(Quaternionf q){turn(m,3,q);}
 static void turn(float[] m,int n,Quaternionf q){
  Vector3f[] c={new Vector3f().set(1,0,0),new Vector3f().set(0,1,0),new Vector3f().set(0,0,1)};for(var v:c)q.transform(v);
  for(int r=0;r<3*n;r+=n){float a=m[r],b=m[r+1],d=m[r+2];for(int k=0;k<3;k++)m[r+k]=a*c[k].x+b*c[k].y+d*c[k].z;}
 }
 public Matrix3f rotate(Quaternionfc q){turn((Quaternionf)q);return this;}
 public Matrix3f rotateX(float a){return rotate(new Quaternionf().rotationX(a));} public Matrix3f rotateZ(float a){return rotate(new Quaternionf().rotationZ(a));}
 public Matrix3f rotateY(float a){return rotate(new Quaternionf().rotationY(a));} public Vector3f transform(Vector3f v){return transform(v.x,v.y,v.z,v);}
 public Matrix3f rotationX(float a){m=new float[]{1,0,0, 0,1,0, 0,0,1};return rotateX(a);}
 public Matrix3f scale(float x,float y,float z){for(int r=0;r<9;r+=3){m[r]*=x;m[r+1]*=y;m[r+2]*=z;}return this;}
}
