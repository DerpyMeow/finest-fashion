package net.minecraft.world.phys.shapes;
import java.util.*;import net.minecraft.core.BlockPos;import net.minecraft.world.level.Level;import net.minecraft.world.phys.AABB;
/** Four posts of half a block each, as stairs and slabs are made of. */
public class VoxelShape{final List<AABB> boxes=new ArrayList<>();
 public VoxelShape(Level.Ground g,BlockPos p){for(int i=0;i<4;i++){double x=(i&1)*.5,z=(i>>1)*.5,h=Math.min(1,g.top(p.x+x+.25,p.z+z+.25)-p.y);if(h>0)boxes.add(new AABB(x,0,z,x+.5,h,z+.5));}}
 public boolean m_83281_(){return boxes.isEmpty();}public List<AABB> m_83299_(){return boxes;}}
