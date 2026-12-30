package testbed;
import java.lang.reflect.Method;

/** What Testbed calls from inside GLFW and OpenGL. It lies beside the classes of Java itself, so the game can see it. */
public final class Place{
 static Method m(Class<?> c,String n,Class<?>... p)throws Exception{return c.getMethod(n,p);}
 static void hint(Class<?> g,int k,int v)throws Exception{m(g,"glfwWindowHint",int.class,int.class).invoke(null,k,v);}
 static RuntimeException stop(Object why){System.out.println("TESTBED STOP "+why);System.out.flush();Runtime.getRuntime().halt(7);return new RuntimeException();}
 public static long monitor(Class<?> g){try{
  var native32=Class.forName("org.lwjgl.glfw.GLFWNativeWin32",true,g.getClassLoader());var all=m(g,"glfwGetMonitors").invoke(null);var at=all.getClass().getMethod("get",int.class);int n=(int)all.getClass().getMethod("limit").invoke(all);
  for(int i=0;i<n;i++){long one=(long)at.invoke(all,i);if(System.getenv("TESTBED_SCREEN").equals(m(native32,"glfwGetWin32Adapter",long.class).invoke(null,one)))return one;}
  throw stop("monitor "+System.getenv("TESTBED_SCREEN")+" is missing");}catch(Exception e){throw stop(e);}}
 /** Hidden until it lies on the right monitor, without borders and without taking the focus. */
 public static void before(Class<?> g){try{String gl=System.getProperty("testbed.gl");if(gl!=null){hint(g,139266,gl.charAt(0)-48);hint(g,139267,gl.charAt(2)-48);}hint(g,0x20004,0);hint(g,0x20005,0);hint(g,0x2000C,0);hint(g,0x20001,0);hint(g,0x20006,0);}catch(Exception e){throw stop(e);}}
 public static void after(long w,Class<?> g){if(w==0)return;try{
  long one=monitor(g);int[] x=new int[1],y=new int[1],a=new int[1],b=new int[1];Class<?> L=long.class,I=int[].class;m(g,"glfwGetMonitorPos",L,I,I).invoke(null,one,x,y);
  var v=m(g,"glfwGetVideoMode",L).invoke(null,one);int vw=(int)v.getClass().getMethod("width").invoke(v),vh=(int)v.getClass().getMethod("height").invoke(v);m(g,"glfwGetWindowSize",L,I,I).invoke(null,w,a,b);
  if(a[0]>vw||b[0]>vh)throw stop("the window of "+a[0]+"x"+b[0]+" is larger than the monitor");
  int px=x[0]+(vw-a[0])/2,py=y[0]+(vh-b[0])/2;m(g,"glfwSetWindowPos",L,int.class,int.class).invoke(null,w,px,py);
  if(System.getenv("TESTBED_HIDDEN")==null)m(g,"glfwShowWindow",L).invoke(null,w);System.out.println("TESTBED window "+a[0]+"x"+b[0]+" at "+px+","+py+" on "+System.getenv("TESTBED_SCREEN")+" "+vw+"x"+vh);}catch(Exception e){throw stop(e);}}
 public static void card(Class<?> g){try{
  var c=Class.forName("org.lwjgl.opengl.GL11C",true,g.getClassLoader());var s=m(c,"glGetString",int.class);String is=(String)s.invoke(null,0x1F01);
  if(is==null||!is.contains(System.getenv("TESTBED_CARD")))throw stop("the driver gave "+is+" and not "+System.getenv("TESTBED_CARD"));System.out.println("TESTBED card "+is+", OpenGL "+s.invoke(null,0x1F02));}catch(Exception e){throw stop(e);}}
}
