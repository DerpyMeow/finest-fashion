package dev.finestfashion;

import java.net.*;
import java.nio.file.*;
import java.util.*;

/** A dedicated server has no client classes. Everything it touches must load, verify and work without them. */
public final class ServerCheck {
    public static void main(String[] a)throws Exception{
        var urls=new ArrayList<URL>();for(String p:System.getProperty("java.class.path").split(java.io.File.pathSeparator))urls.add(Path.of(p).toUri().toURL());
        var loader=new URLClassLoader(urls.toArray(new URL[0]),ClassLoader.getPlatformClassLoader()){
            @Override protected Class<?> loadClass(String n,boolean r)throws ClassNotFoundException{
                if(n.startsWith("net.minecraft.client.")||n.startsWith("com.mojang.blaze3d.")||n.startsWith("net.minecraftforge.client.")&&!n.startsWith("net.minecraftforge.client.extensions.")||n.startsWith("org.lwjgl."))throw new ClassNotFoundException("not on a server: "+n);
                return super.loadClass(n,r);}};
        // Forge asks the main class only for its constructor, and looks through all methods of the listeners.
        Class<?> main=Class.forName("dev.finestfashion.FinestFashion",true,loader);main.getDeclaredConstructor();
        for(String n:new String[]{"Mail","Mail$Doors","Mail$Up","Mail$Down","Mannequin","Mannequin$Boxed","Mannequin$Setup","Look","Look$Piece","Trunk","Chronicle","Catalog"}){
            Class<?> c=Class.forName("dev.finestfashion."+n,false,loader);c.getDeclaredMethods();c.getDeclaredFields();c.getDeclaredConstructors();
        }
        // A look is read, checked and written, and a wardrobe kept, exactly as the server does it.
        var look=loader.loadClass("dev.finestfashion.Look");var parse=look.getDeclaredMethod("parse",String.class,boolean.class);parse.setAccessible(true);var text=look.getDeclaredMethod("text");text.setAccessible(true);
        for(String id:new String[]{"violet","empress","blossom"}){Object l=parse.invoke(null,"{\"finest_fashion\":1,\"base\":\""+id+"\"}",true);if(l==null||!((String)text.invoke(l)).contains(id))throw new AssertionError(id);}
        var trunk=loader.loadClass("dev.finestfashion.Trunk");var make=trunk.getDeclaredConstructor();make.setAccessible(true);var t=make.newInstance();var tt=trunk.getDeclaredMethod("text");tt.setAccessible(true);tt.invoke(t);
        var setup=loader.loadClass("dev.finestfashion.Mannequin$Setup").getDeclaredMethod("parse",String.class);setup.setAccessible(true);setup.invoke(null,"{\"pose\":3}");
        System.out.println("Server classes work without a client");
    }
}
