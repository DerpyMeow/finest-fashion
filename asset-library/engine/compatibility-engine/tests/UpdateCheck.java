package dev.finestfashion;
import com.sun.net.httpserver.HttpServer;
import java.net.*;
import java.util.*;

/** The question for a newer version against a small server on this computer: every kind of answer, slow ones and none at all. */
public class UpdateCheck {
 static void newer(boolean want,String a,String b){assert Herald.newer(a,b)==want:a+" newer than "+b+" should be "+want;}
 public static void main(String[] a)throws Exception{
  newer(true,"3.4.1","3.4.0");newer(true,"v3.4.1","3.4.0");newer(true,"3.10.0","3.9.0");newer(true,"4.0.0","3.99.99");newer(true,"3.5","3.4.9");newer(true,"3.4.0.1","3.4.0");newer(true,"V10.0.0","v9.9.9");newer(true,"3.4.0","3.4.0-rc.1");
  newer(false,"3.4.0","3.4.0");newer(false,"v3.4.0","3.4.0");newer(false,"3.4","3.4.0");newer(false,"3.9.0","3.10.0");newer(false,"3.3.9","3.4.0");newer(false,"3.4.0+7","3.4.0");newer(false,"3.5.0-beta","3.4.0");newer(false,"3.4.0-rc.2","3.4.0-rc.1");
  for(String bad:new String[]{"","latest","3","3.x.1","3.4.1 https://a.b","99999999999.0.0","-3.4.1","3..4","3.4.1\n3.4.2","۳.۴.۱","NaN","${version}"}){newer(false,bad,"3.4.0");newer(false,"9.0.0",bad);assert Herald.stable("{\"tag_name\":\""+bad.replace("\n","\\n")+"\"}")==null:bad;}
  assert "v3.4.1".equals(Herald.stable("{\"tag_name\":\"v3.4.1\",\"draft\":false,\"prerelease\":false,\"body\":\"https://somewhere.example\"}"))&&"3.4.1".equals(Herald.stable("{\"version\":\"3.4.1\"}"));
  for(String s:new String[]{"","null","[]","7","{}","{\"tag_name\":null}","{\"tag_name\":[\"3.4.1\",\"3.4.2\"]}","{\"tag_name\":{\"a\":1}}","{\"tag_name\":\"v3.4.1\",\"draft\":true}","{\"tag_name\":\"v3.4.1\",\"prerelease\":true}","{\"tag_name\":\"v3.4.1-beta.2\"}","<html>3.4.1</html>","{\"tag_name\":\"3.4.1\"","{\"message\":\"Not Found\"}"})assert Herald.stable(s)==null:s;
  var seen=Collections.synchronizedList(new ArrayList<String>());var s=HttpServer.create(new InetSocketAddress("127.0.0.1",0),0);s.setExecutor(java.util.concurrent.Executors.newCachedThreadPool(r->{var t=new Thread(r);t.setDaemon(true);return t;}));
  s.createContext("/",x->{
   String p=x.getRequestURI().getPath();seen.add(x.getRequestMethod()+" "+x.getRequestURI()+" "+new TreeMap<>(x.getRequestHeaders())+" "+x.getRequestBody().readAllBytes().length);byte[] b="{\"tag_name\":\"v3.4.1\"}".getBytes();int code=200;
   if(p.matches("/\\d+"))code=Integer.parseInt(p.substring(1));if(p.equals("/away"))x.getResponseHeaders().add("Location","/good");if(p.equals("/away"))code=302;
   if(p.equals("/huge")){x.sendResponseHeaders(200,0);try(var o=x.getResponseBody()){o.write("{\"tag_name\":\"v3.4.1\",\"body\":\"".getBytes());byte[] w=new byte[65536];Arrays.fill(w,(byte)'x');for(int i=0;i<64;i++)o.write(w);o.write("\"}".getBytes());}catch(java.io.IOException e){}return;}
   if(p.equals("/drip")){x.sendResponseHeaders(200,0);try(var o=x.getResponseBody()){for(int i=0;i<60;i++){o.write(' ');o.flush();Thread.sleep(500);}}catch(java.io.IOException|InterruptedException e){}return;}
   if(p.equals("/silent")){try{Thread.sleep(20000);}catch(InterruptedException e){}}
   x.sendResponseHeaders(code,code==204?-1:b.length);try(var o=x.getResponseBody()){if(code!=204)o.write(b);}});s.start();
  String at="http://127.0.0.1:"+s.getAddress().getPort();
  assert "v3.4.1".equals(Herald.latest(at+"/good"))&&"v3.4.1".equals(Herald.latest(at+"/away"));
  for(String p:new String[]{"/204","/403","/404","/429","/500","/503","/huge"})assert quiet(at+p)==null:p;
  // Nobody waits longer than the patience allows, however the other side behaves.
  var slow=new ArrayList<Thread>();for(String p:new String[]{"/silent","/drip"}){var t=new Thread(()->{long t0=System.nanoTime();String v=quiet(at+p);double sec=(System.nanoTime()-t0)/1e9;if(v!=null||sec>2.4*Herald.PATIENCE/1000)slow.add(null);System.out.println("  "+p+" was given up after "+String.format("%.1f",sec)+" s");});t.start();t.join();}
  assert slow.isEmpty():"Waited too long";
  s.stop(0);assert quiet(at+"/good")==null:"Nobody is there";assert quiet("http://nowhere.invalid/")==null&&quiet("https://nowhere.invalid/")==null;
  // Only a secure address, apart from this computer. What a player must never send is not sent.
  for(String u:new String[]{"http://example.org/latest","ftp://127.0.0.1/x","file:///C:/Windows/win.ini","nonsense"})assert quiet(u)==null:u;
  for(String q:seen){String l=q.toLowerCase(Locale.ROOT);assert q.startsWith("GET /")&&q.endsWith(" 0")&&!l.contains("authorization")&&!l.contains("token")&&!l.contains("cookie")&&!l.contains("?"):q;}
  assert Herald.SOURCE.startsWith("https://")&&!Herald.SOURCE.contains("@")&&!Herald.SOURCE.contains("?");
  System.out.println("updates ok: "+seen.size()+" questions, "+seen.get(0));
 }
 static String quiet(String u){try{return Herald.latest(u);}catch(java.io.IOException|RuntimeException e){return null;}}
}
