package dev.finestfashion;

import java.util.List;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;

/** A few helpers for the panels of one frame. The render thread always works too, so it never waits for an idle one. */
final class Hands {
    private Hands(){}
    static final int COUNT=Math.max(0,Math.min(Runtime.getRuntime().availableProcessors()<16?3:5,Runtime.getRuntime().availableProcessors()/2-1));
    private static final ExecutorService pool=COUNT==0?null:Executors.newFixedThreadPool(COUNT,r->{
        Thread t=new Thread(r,"Finest Fashion sewing");t.setDaemon(true);t.setPriority(Thread.MAX_PRIORITY);return t;});
    /**
     * How urgent work beside the game is: as urgent as anything else on the computer, never less. The threads were once the least urgent of all.
     * On a computer with much to do they were then not served for seconds, and because Java waits for every thread before it tidies up, the whole game stood still with them.
     */
    static final int CALM=Thread.NORM_PRIORITY;
    private static final class Work implements Runnable {
        final Runnable[] list;final AtomicInteger next=new AtomicInteger(),done=new AtomicInteger();volatile Throwable failed;
        Work(List<? extends Runnable> list){this.list=list.toArray(new Runnable[0]);}
        public void run(){
            for(int i;(i=next.getAndIncrement())<list.length;){
                try{list[i].run();}catch(Throwable t){failed=t;}
                done.incrementAndGet();
            }
        }
    }
    /** Returns when every task has finished. */
    static void all(List<? extends Runnable> tasks){
        if(tasks.isEmpty())return;
        Work w=new Work(tasks);
        for(int i=Math.min(COUNT,tasks.size()-1);i>0;i--)pool.execute(w);
        w.run();
        // A helper that was sent away by the system in the middle of its work gets its turn back sooner if nobody spins on its processor.
        for(int i=0;w.done.get()<w.list.length;i++)if(i<4000)Thread.onSpinWait();else Thread.yield();
        if(w.failed!=null)throw new IllegalStateException("An outfit panel could not be drawn",w.failed);
    }
}
