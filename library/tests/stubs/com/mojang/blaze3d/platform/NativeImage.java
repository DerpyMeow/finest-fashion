package com.mojang.blaze3d.platform;
/** Pixels in plain memory, red in the lowest byte as in the game. */
public final class NativeImage implements AutoCloseable{
 final int w,h;final int[] a;
 public NativeImage(int w,int h,boolean c){this.w=w;this.h=h;a=new int[w*h];}
 public static NativeImage m_85058_(java.io.InputStream s)throws java.io.IOException{
  var b=javax.imageio.ImageIO.read(s);var n=new NativeImage(b.getWidth(),b.getHeight(),false);b.getRGB(0,0,n.w,n.h,n.a,0,n.w);
  for(int i=0;i<n.a.length;i++){int c=n.a[i];n.a[i]=c&0xff00ff00|(c&255)<<16|c>>16&255;}return n;}
 public int m_84982_(){return w;}public int m_85084_(){return h;}public int m_84985_(int x,int y){return a[y*w+x];}public void m_84988_(int x,int y,int c){a[y*w+x]=c;}
 public void m_85040_(int l,int x,int y,boolean c){}public void close(){}
}
