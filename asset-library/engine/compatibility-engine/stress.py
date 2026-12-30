"""Measures frame time, memory and caches of the mod in the real game.

python asset-library/engine/compatibility-engine/stress.py --jar X.jar [--plan short|long|FILE] [--mods FOLDER] [--shader NAME] [-o report.txt]

The game runs in a temporary folder with a world of its own and a hidden window. Installed games, worlds and settings are only read.
--spikes tells what the drawing thread did during slow frames. The times themselves come from runs without it.
--mods copies the other mods of an installed game beside the JAR, --shader one of its shader packs, so its owner's setup can be measured.
Steps of a plan: chat, click WORDS (a link in the chat), notices on|off, aged N (after quit: makes the stored wardrobe one of an old version with N presets), trunk (rotation and looks), bind KEY KEY, camera N, bare, wear LOOK, watch NAME SECONDS, cycle ROUNDS MS, first next|previous|SEED MS (every outfit once without any warm-up: how long until it is there and the longest frame meanwhile), turn next|previous COUNT MS (what the two real keys go through), state NAME, crowd N, clear, salon, choose ROUNDS MS, mixed MS, portraits, leave, reload, quit, again (back into the same world), worn LOOK (this must be worn there),
visit (every page of the salon and its controls), keeps PAGE PIECE DOWN WORDS (another page, a search, a choice and undo: the place in the list must stay), taps PAGE PIECE COUNT MS DOWN (chooses things of a long list quickly, the list must stay where it is), press COUNT SEED (controls of the salon by chance), size W H,
orbit YAW PITCH FAR HIGH (a camera that goes along beside the player), keys forward sprint ... (held until the next line), spin DEGREES MS, reel NAME COUNT MS (pictures in a row, kept with --shots FOLDER), swing COUNT MS (strokes of the hand),
command ANYTHING (a command of the game),
modlist (the page of this mod in the list of mods; reel takes its picture),
host, say, await, put, gesture, tell NAME (writes down what one wears), expect LOOK or @NAME, people (two games together, see duet.py). LOOK is a preset or a look as it is saved, in one line.
"""
from pathlib import Path
import argparse,shutil,subprocess,sys,tempfile,time,zipfile
here=Path(__file__).resolve().parent;root=here.parents[2]
sys.path[:0]=[str(here),str(here.parent/'other-engine'),str(root/'instruct/showcase')]
import showcase,assetlib
SHORT='''camera 1
state start
bare
watch bare 4
wear reverie
watch reverie 5
wear scarletregent
watch scarletregent 5
cycle 2 350
state cycled
crowd 20
sleep 9000
watch crowd20 6
clear
state cleared
salon
watch salon 4
choose 2 250
mixed 250
portraits
state portraits
leave
sleep 1500
watch after 4
state after
quit
state title
'''
LONG=SHORT.replace('quit\nstate title\n','')+''.join(f'cycle 1 250\nsalon\nchoose 1 200\nmixed 200\nleave\nwatch round{i} 4\nstate round{i}\n' for i in range(1,13))+'reload\nwear scarletregent\nwatch reloaded 5\nstate reloaded\nquit\nstate title\n'
def helper(work):
    import forge_check
    libs=forge_check.libraries()
    if not libs:sys.exit('Minecraft 1.20.1 with Forge 47 is not installed on this computer.')
    out=work/'stress';out.mkdir();args=work/'javac.txt';args.write_text('-proc:none -nowarn -encoding UTF-8 --release 17 -d "%s" -cp "%s"\n'%(out.as_posix(),';'.join(p.as_posix() for p in libs)),encoding='utf8')
    r=subprocess.run([showcase.java(17,'javac'),f'@{args}',str(here/'Stress.java')],capture_output=True,text=True)
    if r.returncode:sys.exit('The helper could not be compiled:\n'+(r.stdout+r.stderr)[-3000:])
    jar=work/'stress.jar'
    with zipfile.ZipFile(jar,'w') as z:
        for c in out.rglob('*.class'):z.write(c,c.relative_to(out).as_posix())
        z.writestr('META-INF/mods.toml','modLoader="javafml"\nloaderVersion="[47,)"\nlicense="none"\n[[mods]]\nmodId="finest_stress"\nversion="1"\ndisplayName="Stress"\n');z.writestr('pack.mcmeta','{"pack":{"pack_format":15,"description":"stress"}}')
    return jar
def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);p.add_argument('--jar',type=Path,default=root/'latest-jar/Finest-Fashion.jar');p.add_argument('--plan',default='short');p.add_argument('--looks-of',type=Path,help='takes the mixed looks from this JAR, so that two versions wear the same');p.add_argument('--shots',type=Path,help='keeps the pictures of reel here');p.add_argument('--spikes',action='store_true');p.add_argument('--jvm',default='',help='more switches for Java, for example -XX:+PrintCompilation');p.add_argument('--log',type=Path,help='keeps everything the game wrote');p.add_argument('--looks',type=int,default=40,help='mixed looks');p.add_argument('--mods',type=Path);p.add_argument('--shader');p.add_argument('-o','--output',type=Path);o=p.parse_args()
    import compat
    plan={'short':SHORT,'long':LONG}.get(o.plan) or Path(o.plan).read_text(encoding='utf8')
    with zipfile.ZipFile(o.jar) as z:ids=[l.split('|')[0].split()[0] for l in z.read('assets/finest_fashion/wardrobe/presets.txt').decode().splitlines() if l.strip() and l[0]!='#'] if 'assets/finest_fashion/wardrobe/presets.txt' in z.namelist() else []
    if not ids:import assemble;ids=[p['id'] for p in assemble.presets()]
    with tempfile.TemporaryDirectory(prefix='stress',ignore_cleanup_errors=True) as t:
        work=Path(t);jar=helper(work);make=subprocess.Popen
        def ready(cmd,cwd,**k):
            (cwd/'plan.txt').write_text(plan,encoding='utf8');(cwd/'presets.txt').write_text(' '.join(ids));(cwd/'looks.txt').write_text('\n'.join(compat.texts((o.looks_of or o.jar).resolve(),o.looks,7).values()),encoding='utf8')
            if o.mods:
                for f in o.mods.glob('*.jar'):
                    if 'finest' not in f.name.lower():shutil.copy(f,cwd/'mods')
                if o.shader:(cwd/'shaderpacks').mkdir();shutil.copy(o.mods.parent/'shaderpacks'/o.shader,cwd/'shaderpacks');(cwd/'config/oculus.properties').write_text(f'enableShaders=true\nshaderPack={o.shader}\n')
            if o.spikes:cmd=[*cmd[:1],'-DstressSpikes=true',*cmd[1:]]
            if o.jvm:at=cmd.index('-cp');cmd=[*cmd[:at],*o.jvm.split(),*cmd[at:]]
            return make(cmd,cwd=cwd,**k)
        showcase.subprocess=type('S',(),dict(Popen=staticmethod(ready),STDOUT=subprocess.STDOUT));begin=time.time()
        try:game,run=showcase.start(work,0,o.jar.resolve(),jar,[],None)
        finally:showcase.subprocess=subprocess
        try:run.wait(3000)
        except subprocess.TimeoutExpired:pass
        finally:
            if run.poll() is None:run.kill();run.wait()
        log=(game/'log.txt').read_text(errors='replace');rows=[l[l.index('STRESS ')+7:] for l in log.splitlines() if 'STRESS ' in l];crash=[f.read_text(errors='replace')[:6000] for f in [*game.glob('crash-reports/*'),*game.glob('hs_err*')]]
        text='\n'.join(rows)+f'\nended={run.returncode} seconds={time.time()-begin:.0f}\n'+'\n'.join(crash)
        if o.shots and (game/'shots').is_dir():o.shots.mkdir(parents=True,exist_ok=True);[shutil.copy(f,o.shots) for f in (game/'shots').glob('*.rgba')]
        if o.output:o.output.write_text(text,encoding='utf8')
        if o.log:o.log.write_text(log,encoding='utf8')
        print(text)
        if 'DONE' not in rows:print('\n'.join(log.splitlines()[-40:]));sys.exit(1)
if __name__=='__main__':main()
