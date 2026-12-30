package net.minecraft.world.level;
import net.minecraft.core.BlockPos;import net.minecraft.world.level.block.state.BlockState;
/** A world of plain columns for StepCheck: for each column how high it is, in half blocks. */
public class Level implements BlockGetter{
 public interface Ground{double top(double x,double z);}
 public final Ground ground;public Level(Ground g){ground=g;}
 public BlockState m_8055_(BlockPos p){return new BlockState(ground,p);}
}
