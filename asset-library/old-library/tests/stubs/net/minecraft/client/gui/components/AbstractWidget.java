package net.minecraft.client.gui.components; import net.minecraft.network.chat.Component;
public abstract class AbstractWidget implements net.minecraft.client.gui.components.events.GuiEventListener,Renderable,net.minecraft.client.gui.narration.NarratableEntry{
 public boolean f_93623_=true,f_93624_=true;public Component message;public int x,y,w,h;
 public void m_93666_(Component c){message=c;}}
