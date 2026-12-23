package com.mojang.blaze3d.vertex;
public class PoseStack {
    public int top=0; public Pose part=null;
    public static class Pose { public final String key; public Pose(String k){key=k;} }
    public void m_85836_(){ if(top!=0)throw new AssertionError();top++;}
    public void m_85849_(){ if(top!=1||part==null)throw new AssertionError(); top--; part=null; }
}