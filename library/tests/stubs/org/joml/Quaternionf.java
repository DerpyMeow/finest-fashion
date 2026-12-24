package org.joml;
public class Quaternionf implements Quaternionfc{
 public float angle,x,y,z,w=1;
 private Quaternionf put(double a,double b,double c,double d){x=(float)a;y=(float)b;z=(float)c;w=(float)d;return this;}
 public Quaternionf rotationX(float a){angle=a;return put(Math.sin(a/2),0,0,Math.cos(a/2));}
 public Quaternionf rotationY(float a){angle=a;return put(0,Math.sin(a/2),0,Math.cos(a/2));}
 public Quaternionf rotationZ(float a){angle=a;return put(0,0,Math.sin(a/2),Math.cos(a/2));}
 public Quaternionf mul(Quaternionf q){return put(w*q.x+x*q.w+y*q.z-z*q.y,w*q.y-x*q.z+y*q.w+z*q.x,w*q.z+x*q.y-y*q.x+z*q.w,w*q.w-x*q.x-y*q.y-z*q.z);}
 public Quaternionf rotationYXZ(float a,float b,float c){rotationY(a);mul(new Quaternionf().rotationX(b));mul(new Quaternionf().rotationZ(c));angle=b;return this;}
 public Quaternionf set(Quaternionfc o){Quaternionf q=(Quaternionf)o;return put(q.x,q.y,q.z,q.w);}
 public Quaternionf identity(){angle=0;return put(0,0,0,1);}
 public Quaternionf conjugate(){return put(-x,-y,-z,w);}
 public Quaternionf slerp(Quaternionfc other,float t){Quaternionf q=(Quaternionf)other;double c=x*q.x+y*q.y+z*q.z+w*q.w,a,b;double s=c<0?-1:1;c*=s;if(c>.99999){a=1-t;b=t;}else{double o=Math.acos(c),k=Math.sin(o);a=Math.sin((1-t)*o)/k;b=Math.sin(t*o)/k;}b*=s;
  double p=a*x+b*q.x,r=a*y+b*q.y,u=a*z+b*q.z,v=a*w+b*q.w,l=Math.sqrt(p*p+r*r+u*u+v*v);return put(p/l,r/l,u/l,v/l);}
 public Vector3f transform(Vector3f v){float a=v.x,b=v.y,c=v.z,tx=2*(y*c-z*b),ty=2*(z*a-x*c),tz=2*(x*b-y*a);v.x=a+w*tx+y*tz-z*ty;v.y=b+w*ty+z*tx-x*tz;v.z=c+w*tz+x*ty-y*tx;return v;}
}
