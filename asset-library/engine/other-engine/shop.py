"""Gives out the jobs of a build and takes from the shelf what is there already. Nothing in here has a say in how a file looks,
so a change to it does not make the wardrobe anew."""
import os
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
import shelf
def spare():
    """Free memory in GB, or None where it is not known."""
    if os.name!='nt':return None
    import ctypes
    class State(ctypes.Structure):_fields_=[('size',ctypes.c_uint32),('load',ctypes.c_uint32)]+[(k,ctypes.c_uint64) for k in('all','free','page','pagefree','own','ownfree','more')]
    q=State(size=ctypes.sizeof(State));ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(q));return min(q.free,q.pagefree)/2**30
def hands():
    """How many jobs run at once: most of the cores, and a gigabyte and a half of free memory for each, but never fewer than four."""
    most=(os.cpu_count() or 4)*3//4;return min(most,max(4,int(((spare() or 10)-2)/1.5)))
class Shop:
    """Gives out jobs. What lies on the shelf is taken from there. by: says for a job which Python made it. work: does the job."""
    def __init__(self,lib,by,work):self.lib,self.by,self.work=lib,by,work;self.pool=None;self.open=[];self.new=self.kept=0
    def ask(self,jobs):
        """jobs: (kind, name, what the job is given). The answers come in the same order from the function that is returned."""
        got={};todo=[]
        with ThreadPoolExecutor(8) as pool:found=list(pool.map(lambda j:shelf.lookup([*j],self.by(j),self.lib.digest),jobs))
        for i,(j,f) in enumerate(zip(jobs,found)):
            if f:got[i]=f;self.kept+=1
            else:todo.append((i,j))
        if todo and not self.pool:self.pool=ProcessPoolExecutor(hands())
        for i,j in todo:got[i]=(j,self.pool.submit(self.work,(*j,self.lib.wip)));self.new+=1
        def wait():
            for i,j in todo:
                pieces,told,read=got[i][1].result();pieces={k:shelf.Piece(*p) for k,p in pieces.items()};got[i]=pieces,told;self.open.append((j,read,pieces,told))
            return [got[i] for i in range(len(jobs))]
        return wait
    def close(self):
        """The records are written last, and only if nobody changed a file in the meantime."""
        if self.pool:self.pool.shutdown()
        before={k:self.lib.digest(k) for _,r,_,_ in self.open for k in r}
        if before:
            # The Python behind the jobs counts too. It was read when the build began.
            tools={k:d for k,d in dict(shelf._files).items() if k.endswith('.py')};shelf.unchanged(tools,tools.values())
            shelf.forget();changed=[k for k,d in before.items() if self.lib.digest(k)!=d]
            if changed:raise ValueError('Changed while the build was running, start it again: '+', '.join(changed[:9]))
        for j,read,pieces,told in self.open:shelf.keep([*j],self.by(j),{k:before[k] for k in read},pieces,told)
        self.open=[]
