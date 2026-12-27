package net.minecraft.client.gui.components; import net.minecraft.network.chat.Component;
public class Button extends AbstractButton{
 public interface OnPress{void m_93750_(Button b);} OnPress press;
 public void click(){if(f_93623_&&f_93624_)press.m_93750_(this);}
 public static Builder m_253074_(Component c,OnPress p){return new Builder(c,p);}
 public static class Builder{final Button b=new Button();Builder(Component c,OnPress p){b.message=c;b.press=p;}
  public Builder m_252987_(int x,int y,int w,int h){b.x=x;b.y=y;b.w=w;b.h=h;return this;}public Button m_253136_(){return b;}}}
