package dev.finestfashion;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.toasts.*;

/** The small card at the upper corner that tells what is worn now. There is never more than one: a new outfit turns the same card over. */
final class Notice implements Toast {
    private static final float LONG=3200;
    private String name="",line="";private Look look;private long since=-1,turned;private boolean fresh=true;
    /** Shows a look, or the player's own skin for null. */
    static void show(Look l,String name,String line){
        var mc=Minecraft.m_91087_();if(mc.f_91074_==null||mc.m_91300_()==null)return;
        Notice n=mc.m_91300_().m_94926_(Notice.class,f_94894_);boolean add=n==null;if(add)n=new Notice();
        n.look=l==null?null:l.copy();n.name=name;n.line=line;n.fresh=true;if(add)mc.m_91300_().m_94922_(n);
    }
    @Override public int m_7828_(){return 190;}
    @Override public int m_94899_(){return 56;}
    @Override public Visibility m_7172_(GuiGraphics g,ToastComponent t,long time){
        if(fresh){fresh=false;turned=System.nanoTime();since=time;}
        var mc=Minecraft.m_91087_();var w=mc.m_91268_();g.m_280262_();
        if(look!=null&&!(mc.f_91080_ instanceof Salon)){Portraits.work();Portraits.settle();}
        if(Brush.open()){
            // The salon's own paper and letters, in the size of the menus.
            float s=(float)w.m_85449_(),k=s/2.05f;var m=g.m_280168_().m_85850_().m_252922_();float x=m.m30()*s/k,y=m.m31()*s/k,W=m_7828_()*s/k,H=m_94899_()*s/k;var b=new Brush();b.begin(k,w.m_85441_(),w.m_85442_());
            try{
                b.frame("panel",x+4,y+4,W-8,H-8,30,Brush.WHITE);float in=Math.min(1,(System.nanoTime()-turned)/2.2e8f),h=H-34,p=h*.75f;
                b.frame("card",x+16,y+15,p+8,h+4,12,Brush.WHITE);
                Portraits.Cell c=look==null?null:Portraits.get(look);b.alpha=in;
                if(c!=null){var q=c.crop(.12f,.02f,.88f,1f);b.image(q.texture(),x+19,y+18,p+2,h-2,q.u0(),q.v0(),q.u1(),q.v1(),Brush.WHITE);}else b.icon(look==null?"person":"gown",x+20+p/2-18,y+16+h/2-18,36,Brush.SOFT);
                float tx=x+p+38,tw=W-p-66;b.text(b.fit(line,tw,16,Quill.ITALIC),tx,y+H*.36f,16,Quill.ITALIC,Brush.ACCENT);b.fade(tx,y+H*.45f,tw,1.4f,0xffb78014,0x18b78014,0x18b78014,0xffb78014);
                var lines=b.wrap(name,tw,20,Quill.PLAIN);for(int i=0;i<Math.min(2,lines.size());i++)b.text(b.fit(i==1&&lines.size()>2?lines.get(1)+" "+lines.get(2):lines.get(i),tw,20,Quill.PLAIN),tx,y+H*(lines.size()>1?.63f:.70f)+i*21,20,Quill.PLAIN,Brush.INK);
                b.alpha=1;
            }finally{b.end();g.m_280262_();}
        }else g.m_280488_(mc.f_91062_,name,18,18,0xffffff);
        return time-since>=LONG*t.m_264542_()?Visibility.HIDE:Visibility.SHOW;
    }
}
