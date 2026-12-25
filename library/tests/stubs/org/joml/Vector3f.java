package org.joml; public class Vector3f implements Vector3fc{public float x,y,z; public float x(){return x;} public float y(){return y;}public float z(){return z;}public Vector3f set(float a,float b,float c){x=a;y=b;z=c;return this;}public Vector3f normalize(){float len=(float)Math.sqrt(x*x+y*y+z*z);x/=len;y/=len;z/=len;return this;} public float lengthSquared(){return x*x+y*y+z*z;}
 public Vector3f(){} public Vector3f(float a,float b,float c){set(a,b,c);} public Vector3f(Vector3fc o){set(o);}
 public Vector3f set(Vector3fc o){return set(o.x(),o.y(),o.z());}
 public Vector3f add(float a,float b,float c){return set(x+a,y+b,z+c);} public Vector3f add(Vector3fc o){return add(o.x(),o.y(),o.z());}
 public Vector3f sub(float a,float b,float c){return set(x-a,y-b,z-c);} public Vector3f sub(Vector3fc o){return sub(o.x(),o.y(),o.z());}
 public Vector3f mul(float f){return set(x*f,y*f,z*f);}
 public float dot(Vector3fc o){return x*o.x()+y*o.y()+z*o.z();} public float length(){return (float)Math.sqrt(lengthSquared());}
 public Vector3f cross(Vector3fc o,Vector3f r){return r.set(y*o.z()-z*o.y(),z*o.x()-x*o.z(),x*o.y()-y*o.x());}
 public Vector3f lerp(Vector3fc o,float f,Vector3f r){return r.set(x+(o.x()-x)*f,y+(o.y()-y)*f,z+(o.z()-z)*f);} public Vector3f lerp(Vector3fc o,float f){return lerp(o,f,this);}
}
