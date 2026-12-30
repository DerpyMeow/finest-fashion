package net.minecraft.world.level.block.state;
import net.minecraft.core.BlockPos;import net.minecraft.world.level.*;import net.minecraft.world.phys.shapes.VoxelShape;
public class BlockState{final Level.Ground g;final BlockPos p;public BlockState(Level.Ground g,BlockPos p){this.g=g;this.p=p;}
 public VoxelShape m_60812_(BlockGetter w,BlockPos q){return new VoxelShape(g,p);}}
