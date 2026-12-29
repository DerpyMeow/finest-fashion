package com.mojang.blaze3d.vertex;
public class PoseStack{
 /** Whether poses move anything. Off for the reference streams. */
 public static boolean real;
 public int depth;Pose p=new Pose();private final java.util.ArrayDeque<Pose> below=new java.util.ArrayDeque<>();
 public static final class Pose{org.joml.Matrix4f a=new org.joml.Matrix4f();org.joml.Matrix3f b=new org.joml.Matrix3f();public org.joml.Matrix4f m_252922_(){return a;} public org.joml.Matrix3f m_252943_(){return b;}}
 public Pose m_85850_(){return p;}
 public void m_85836_(){depth++;if(real){below.push(p);Pose q=new Pose();q.a=new org.joml.Matrix4f(p.a);q.b=new org.joml.Matrix3f(p.b);p=q;}}
 public void m_85849_(){depth--;if(real)p=below.pop();}
 public void m_252880_(float x,float y,float z){if(real)p.a.move(x,y,z);}
 public void m_85841_(float x,float y,float z){if(real)p.a.scale(x,y,z);}
 public float lastAngle;
 public void m_252781_(org.joml.Quaternionf q){lastAngle=q.angle;if(real){p.a.turn(q);p.b.turn(q);}}
}
