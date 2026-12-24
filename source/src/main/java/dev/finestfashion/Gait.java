package dev.finestfashion;

/** How a figure carries herself. */
final class Gait {
    private float visor,oldVisor;
    /** Ticks since the last blow, given or taken. */
    int calm=999;
    void tick(Avatar a){
        Actor who=a.actor;Look l=a.look;
        calm=who.fighting?0:Math.min(999,calm+1);
        oldVisor=visor;
        boolean closed=l!=null&&(l.visor==1||l.visor==2&&calm<100);
        visor=Math.max(0,Math.min(1,visor+(closed?.13f:-.11f)));
    }
    /** 0 open, 1 closed. */
    float visor(float f){float v=oldVisor+(visor-oldVisor)*Math.max(0,Math.min(1,f));return v*v*(3-2*v);}
    void play(int gesture){}
}
