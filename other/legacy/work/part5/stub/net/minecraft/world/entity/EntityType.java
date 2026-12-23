package net.minecraft.world.entity; public class EntityType<T extends Entity>{public static class Zombie extends Mob implements net.minecraft.world.entity.monster.Enemy{}
 public String m_20675_(){return "entity.minecraft.zombie";}
 public static java.util.Optional<EntityType<?>> m_20632_(String s){return java.util.Optional.of(new EntityType<>());}
 public Entity m_20615_(net.minecraft.world.level.Level l){var m=new Zombie();m.level=(net.minecraft.server.level.ServerLevel)l;return m;}
}