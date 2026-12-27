package net.minecraft.client.gui.screens; import net.minecraft.client.gui.components.events.GuiEventListener;
public abstract class Screen{public final java.util.List<Object> widgets=new java.util.ArrayList<>();
 protected Screen(net.minecraft.network.chat.Component c){}protected void m_7856_(){}public void open(){widgets.clear();m_7856_();}
 protected <T extends GuiEventListener & net.minecraft.client.gui.components.Renderable & net.minecraft.client.gui.narration.NarratableEntry> T m_142416_(T t){widgets.add(t);return t;}
 public void m_7379_(){net.minecraft.client.Minecraft.m_91087_().m_91152_(null);}public boolean m_7043_(){return true;}}
