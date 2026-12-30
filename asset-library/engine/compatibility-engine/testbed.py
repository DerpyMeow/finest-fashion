"""Decides where a test game may run: on which graphics card and on which monitor. Every tool that starts Minecraft goes through showcase.start, which asks here.

python asset-library/engine/compatibility-engine/testbed.py            prepares everything and proves it with a tiny window, without Minecraft
python asset-library/engine/compatibility-engine/testbed.py --remove   takes the driver profile and the copy of Java away again

The owner wants test games on the RTX 3050 and on one Dell monitor only (TESTBED below). On a computer with two NVIDIA cards the driver gives every OpenGL program the faster one, whatever monitor its window is on. So test games run with a copy of Java under a name of its own, finest-test-java.exe, and only that name has a profile in the driver. Nothing global changes, and no installed game or other Java program is touched.
Testbed.java goes into the game as a Java agent. It opens the window without borders on the chosen monitor, never takes the focus, and ends the game before its first picture if the driver gave it another card.
FINEST_TESTBED=off lets the tools run on a computer without this hardware."""
from pathlib import Path
import ctypes as C,json,os,shutil,subprocess,sys,tempfile,zipfile
here=Path(__file__).resolve().parent;root=here.parents[2]
TESTBED=dict(card='RTX 3050',monitor='DEL400D')     # DEL400D is the DELL 1905FP, 1280x1024, connected to the RTX 3050
SECOND=dict(card='',monitor='DEL41F6')              # the owner's other computer: DEL41F6 is the DELL S2721H, its second monitor. Any graphics card will do there
STORE=root/'asset-library/engine/build/testbed';NAME='finest-test-java.exe';PROFILE='Finest Fashion test games'
CARD_SETTING=0x20D0F3E6                             # OGL_IMPLICIT_GPU_AFFINITY, "OpenGL rendering GPU" in the NVIDIA control panel
MC=Path(os.environ.get('APPDATA','.'))/'.minecraft/libraries'
U=C.c_uint;S=C.c_ubyte*4096;P=C.c_void_p
class Value(C.Structure):_fields_=[('raw',C.c_ubyte*4100)]
class Values(C.Structure):_fields_=[('version',U),('n',U),('type',U),('default',Value),('v',Value*100)]
class Setting(C.Structure):_fields_=[('version',U),('name',S),('id',U),('type',U),('loc',U),('curpre',U),('preok',U),('pre',Value),('cur',Value)]
class Profile(C.Structure):_fields_=[('version',U),('name',S),('gpu',U),('predefined',U),('apps',U),('settings',U)]
class App(C.Structure):_fields_=[('version',U),('predefined',U),('name',S),('friendly',S),('launcher',S)]
def words(s,kind=S):b=(s+'\0').encode('utf-16le');return kind(*b)
def text(v):return bytes(v)[:4096].decode('utf-16le').split('\0')[0]
class Driver:
    """The settings of the NVIDIA driver, through the same library its control panel uses."""
    def __enter__(self):
        self.q=C.CDLL('nvapi64.dll').nvapi_QueryInterface;self.q.restype=P;self.q.argtypes=[U];self.call('start',0x0150E828);self.h=P();self.call('session',0x0694D52E,C.byref(self.h));self.call('load',0x375DBD6B,self.h);return self
    def __exit__(self,*_):self.call('end',0xDAD9CFF8,self.h)
    def call(self,what,number,*a,fail=True):
        p=self.q(number)
        if not p:raise OSError(f'The driver has no function for: {what}')
        r=C.CFUNCTYPE(C.c_int,*[U if isinstance(x,int) else P for x in a])(p)(*a)
        if r and fail:raise OSError(f'The driver refused: {what} ({r})')
        return r
    def cards(self):
        v=Values();v.version=C.sizeof(Values)|1<<16;n=U(100);self.call('list of cards',0x2EC39F90,CARD_SETTING,C.byref(n),C.byref(v));return [text(v.v[i].raw) for i in range(n.value)]
    def find(self):p=P();return p if not self.call('profile',0x7E4A9A0B,self.h,words(PROFILE),C.byref(p),fail=False) else None
    def value(self,p):s=Setting();s.version=C.sizeof(Setting)|1<<16;return '' if self.call('read',0x73BF8338,self.h,p,CARD_SETTING,C.byref(s),fail=False) else text(s.cur.raw)
    def set(self,card):
        p=self.find()
        if p is None:
            d=Profile();d.version=C.sizeof(Profile)|1<<16;d.name=words(PROFILE);p=P();self.call('new profile',0xCC176068,self.h,C.byref(d),C.byref(p))
            a=App();a.version=C.sizeof(App)|1<<16;a.name=words(NAME);a.friendly=words(PROFILE);self.call('new program',0x4347A9DE,self.h,p,C.byref(a))
        if self.value(p)!=card:
            s=Setting();s.version=C.sizeof(Setting)|1<<16;s.id=CARD_SETTING;s.type=3;s.cur=Value(words(card,C.c_ubyte*4100));self.call('card',0x577DD202,self.h,p,C.byref(s))
        self.call('save',0xFCBC7E14,self.h)
    def remove(self):
        p=self.find()
        if p is not None:self.call('delete profile',0x17093206,self.h,p);self.call('save',0xFCBC7E14,self.h)
class Display(C.Structure):_fields_=[('cb',U),('name',C.c_wchar*32),('string',C.c_wchar*128),('flags',U),('id',C.c_wchar*128),('key',C.c_wchar*128)]
def connected(monitor):
    """Whether a monitor is part of the desktop."""
    ask=C.windll.user32.EnumDisplayDevicesW;i=0
    while True:
        d=Display();d.cb=C.sizeof(d)
        if not ask(None,i,C.byref(d),0):return False
        i+=1;m=Display();m.cb=C.sizeof(m)
        if d.flags&1 and ask(d.name,0,C.byref(m),1) and f'#{monitor}#' in m.id:return True
def bench():
    """Takes the second computer's rule where only its monitor is connected."""
    if not connected(TESTBED['monitor']) and connected(SECOND['monitor']):TESTBED.update(SECOND)
def single():
    """With one NVIDIA card there is nothing to choose, so the driver keeps its settings."""
    return len(subprocess.run(['nvidia-smi','--query-gpu=name','--format=csv,noheader'],capture_output=True,text=True).stdout.split('\n'))<=2
def display():
    """The name of the chosen monitor today, such as \\\\.\\DISPLAY7. It must hang on the chosen card."""
    ask=C.windll.user32.EnumDisplayDevicesW;i=0
    while True:
        d=Display();d.cb=C.sizeof(d)
        if not ask(None,i,C.byref(d),0):break
        i+=1;m=Display();m.cb=C.sizeof(m)
        if d.flags&1 and ask(d.name,0,C.byref(m),1) and f"#{TESTBED['monitor']}#" in m.id:
            if TESTBED['card'] not in d.string:sys.exit(f"The monitor {TESTBED['monitor']} hangs on {d.string} and not on {TESTBED['card']}. No test game is started.")
            return d.name
    sys.exit(f"The monitor {TESTBED['monitor']} is not connected. No test game is started. See TESTBED in {Path(__file__).name}.")
def identity():
    """The number the driver gives the chosen card, 0x2582 for the RTX 3050."""
    r=subprocess.run(['nvidia-smi','--query-gpu=name,pci.device_id,driver_version','--format=csv,noheader'],capture_output=True,text=True).stdout.splitlines()
    for l in r:
        n,d,v=(x.strip() for x in l.split(','))
        if TESTBED['card'] in n:return d[2:].upper(),f'{n}, driver {v}'
    sys.exit(f"There is no {TESTBED['card']} in this computer. No test game is started. FINEST_TESTBED=off turns this rule off.")
def prepare():
    """Returns the Java to start, the switches it needs and the environment."""
    if os.getenv('FINEST_TESTBED')=='off':return None
    import showcase
    bench();number,_=identity();screen=display()
    if TESTBED['card'] and not single():
     with Driver() as d:
        card=next((c for c in d.cards() if f':{number}' in c.upper()),None)
        if not card:sys.exit('The driver does not offer '+TESTBED['card']+' for OpenGL. No test game is started.')
        p=d.find()
        if p is None or d.value(p)!=card:d.set(card)
    exe=STORE/'java/bin'/NAME
    if not exe.exists():
        home=Path(showcase.java(17,'java')).parents[1];new=STORE/'java.new';shutil.rmtree(new,ignore_errors=True);shutil.copytree(home,new,ignore=shutil.ignore_patterns('jmods','src.zip','include','man','demo'));shutil.copy(new/'bin/java.exe',new/'bin'/NAME);shutil.rmtree(STORE/'java',ignore_errors=True);new.rename(STORE/'java')
    jar=STORE/'testbed.jar';source=here/'Testbed.java'
    if not jar.exists() or jar.stat().st_mtime<max(source.stat().st_mtime,(here/'Place.java').stat().st_mtime):
        asm=MC/'org/ow2/asm/asm/9.5/asm-9.5.jar'
        with tempfile.TemporaryDirectory() as t:
            r=subprocess.run([showcase.java(17,'javac'),'-nowarn','--release','17','-cp',str(asm),'-d',t,str(source),str(here/'Place.java')],capture_output=True,text=True)
            if r.returncode:sys.exit(r.stdout+r.stderr)
            with zipfile.ZipFile(STORE/'place.jar','w') as z:z.write(Path(t)/'testbed/Place.class','testbed/Place.class')
            with zipfile.ZipFile(jar,'w') as z:
                z.writestr('META-INF/MANIFEST.MF','Manifest-Version: 1.0\nPremain-Class: testbed.Testbed\n')
                for c in Path(t).rglob('*.class'):
                    if c.name!='Place.class':z.write(c,c.relative_to(t).as_posix())
                with zipfile.ZipFile(asm) as a:
                    for n in a.namelist():
                        if n.startswith('org/') and n.endswith('.class'):z.writestr(n,a.read(n))
    return str(exe),[f'-javaagent:{jar}={STORE/"place.jar"}'],dict(TESTBED_CARD=TESTBED['card'],TESTBED_SCREEN=screen)
PROBE='''import org.lwjgl.glfw.*;import org.lwjgl.opengl.*;
public class Probe{public static void main(String[] a)throws Exception{GLFW.glfwInit();long w=GLFW.glfwCreateWindow(1280,720,"Finest Fashion test",0,0);GLFW.glfwMakeContextCurrent(w);GL.createCapabilities();
int[] x=new int[1],y=new int[1],v=new int[1],h=new int[1];GLFW.glfwGetWindowPos(w,x,y);GLFW.glfwGetWindowSize(w,v,h);System.out.println("card="+GL11.glGetString(GL11.GL_RENDERER)+" window="+x[0]+","+y[0]+" "+v[0]+"x"+h[0]+" focused="+GLFW.glfwGetWindowAttrib(w,GLFW.GLFW_FOCUSED));
for(int i=0;i<60;i++){GL11.glClearColor(.77f,.6f,.48f,1);GL11.glClear(16384);GLFW.glfwSwapBuffers(w);GLFW.glfwPollEvents();Thread.sleep(16);}GLFW.glfwTerminate();}}'''
def main():
    sys.path[:0]=[str(root/'instruct/showcase')]
    if '--remove' in sys.argv:
        with Driver() as d:d.remove()
        shutil.rmtree(STORE,ignore_errors=True);print('Removed.');return
    import showcase
    exe,more,env=prepare();print(identity()[1],'|',env['TESTBED_SCREEN'],'|',exe);cp=';'.join(str(p) for n in ('lwjgl','lwjgl-glfw','lwjgl-opengl') for p in (MC/'org/lwjgl'/n/'3.3.1').glob('*.jar') if 'x86' not in p.name and 'arm64' not in p.name)
    with tempfile.TemporaryDirectory() as t:
        (Path(t)/'Probe.java').write_text(PROBE);subprocess.run([showcase.java(17,'javac'),'-cp',cp,'-d',t,str(Path(t)/'Probe.java')],check=True);sys.exit(subprocess.run([exe,*more,'-cp',cp+';'+t,'Probe'],env=dict(os.environ,**env)).returncode)
if __name__=='__main__':main()
