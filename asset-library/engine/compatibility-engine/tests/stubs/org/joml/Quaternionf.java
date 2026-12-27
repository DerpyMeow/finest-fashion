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
 public Quaternionf rotateX(float a){return mul(new Quaternionf().rotationX(a));}
 public Quaternionf rotateY(float a){return mul(new Quaternionf().rotationY(a));}
 public Quaternionf rotateZ(float a){return mul(new Quaternionf().rotationZ(a));}
 public Quaternionf slerp(Quaternionfc other,float t,Quaternionf r){return r.set(new Quaternionf().set(this).slerp(other,t));}
 /** The shortest turn from one direction to another. */
 public Quaternionf rotationTo(float a,float b,float c,float d,float e,float f){
  double l=1/Math.sqrt((a*a+b*b+c*c)*(double)(d*d+e*e+f*f)),s=(a*d+b*e+c*f)*l;
  if(s<-.999999){double ux=0,uy=c,uz=-b;if(ux*ux+uy*uy+uz*uz<1e-9){ux=-c;uy=0;uz=a;}double n=Math.sqrt(ux*ux+uy*uy+uz*uz);return put(ux/n,uy/n,uz/n,0);}
  double w1=Math.sqrt((1+s)/2),k=l/(2*w1);return put((b*f-c*e)*k,(c*d-a*f)*k,(a*e-b*d)*k,w1);
 }
}
