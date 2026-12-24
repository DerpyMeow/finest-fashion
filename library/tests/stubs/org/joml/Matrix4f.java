package org.joml;
/** Moves points only when PoseStack.real is on. The reference streams are drawn without any pose. */
public class Matrix4f implements Matrix4fc{
 public float[] m={1,0,0,0, 0,1,0,0, 0,0,1,0};
 public Matrix4f(){} public Matrix4f(Matrix4fc o){m=((Matrix4f)o).m.clone();}
 public Vector3f transformPosition(float x,float y,float z,Vector3f v){v.x=m[0]*x+m[1]*y+m[2]*z+m[3];v.y=m[4]*x+m[5]*y+m[6]*z+m[7];v.z=m[8]*x+m[9]*y+m[10]*z+m[11];return v;}
 public void move(float x,float y,float z){for(int r=0;r<12;r+=4)m[r+3]+=m[r]*x+m[r+1]*y+m[r+2]*z;}
 public void turn(Quaternionf q){Matrix3f.turn(m,4,q);}
}
