"""Two players in one world: the host's game opens it, the guest's game joins, and each compares what it shows of the other.

python asset-library/engine/compatibility-engine/duet.py [--jar X.jar] [--guest-jar Y.jar] [--shots FOLDER] [-o report.txt]

Both are test games on the graphics card and the monitor of testbed.py. The world takes guests from this computer only, not from the network, and nobody signs in anywhere.
The guest comes twice, so somebody who comes back is tested as well."""
from pathlib import Path
import argparse,shutil,subprocess,sys,tempfile,time
here=Path(__file__).resolve().parent;root=here.parents[2]
sys.path[:0]=[str(here),str(here.parent/'other-engine'),str(root/'instruct/showcase')]
import showcase,stress
DOOR=25599
A='{"finest_fashion":1,"base":"rose","switches":98,"components":{"umbrella":{"from":"asset","asset":"8-4-11"},"fan":{"from":"asset","asset":"8-2-46"}}}'
B='{"finest_fashion":1,"base":"reverie","switches":55,"components":{"handbag":{"from":"asset","asset":"8-3-9","color":"#6a2036"}},"walk":"stately"}'
HOST=f'''camera 1
command gamerule sendCommandFeedback false
command tp Showcase 0 -60 0 0 0
put {A}
host {DOOR}
await in 120
people
command tp Guest 2 -60 0 0 0
say placed
expect {B}
orbit 0 10 5 1.2
sleep 2500
reel host_still 1 100
say seen
await walks
reel host_walk 6 250
await curtsy
reel host_curtsy 6 250
put mourning
say changed
await changed2
expect nocturne
put
say bare
await bare2
expect nobody
put scarletregent
say dressed
await gone 60
sleep 3000
expect nobody
people
say free
await in2 170
people
expect nobody
command tp Guest 2 -60 0 0 0
sleep 1500
say placed2
await over 90
watch host_with_guest 4
state host
quit
'''
GUEST=f'''camera 1
put {B}
say in
await placed
people
expect {A}
orbit 0 10 5 1.2
sleep 2500
reel guest_still 1 100
await seen
say walks
keys forward
sleep 1800
keys back
sleep 1800
keys
gesture 1
say curtsy
await changed
expect mourning
put nocturne
say changed2
await bare
expect nobody
put
say bare2
await dressed
expect scarletregent
watch guest_with_host 4
state guest
quit
'''
AGAIN='''camera 1
say in2
await placed2
expect scarletregent
people
say over
quit
'''
def play(work,number,name,jar,helper,plan,share,join):
    make=subprocess.Popen
    def ready(cmd,cwd,**k):
        (cwd/'plan.txt').write_text(plan,encoding='utf8');(cwd/'presets.txt').write_text('rose');(cwd/'looks.txt').write_text('')
        cmd=[name if c=='Showcase' else c for c in cmd];cmd=[cmd[0],f'-DstressShare={share}',*([f'-DstressJoin={DOOR}'] if join else []),*cmd[1:]]
        return make(cmd,cwd=cwd,**k)
    showcase.subprocess=type('S',(),dict(Popen=staticmethod(ready),STDOUT=subprocess.STDOUT))
    try:return showcase.start(work,number,jar.resolve(),helper,[],None)
    finally:showcase.subprocess=subprocess
def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);p.add_argument('--jar',type=Path,default=root/'latest-jar/Finest-Fashion.jar');p.add_argument('--guest-jar',type=Path);p.add_argument('--shots',type=Path);p.add_argument('--logs',type=Path,help='keeps everything both games wrote here');p.add_argument('-o','--output',type=Path);o=p.parse_args();games=[]
    with tempfile.TemporaryDirectory(prefix='duet',ignore_cleanup_errors=True) as t:
        work=Path(t);share=work/'share';share.mkdir();helper=stress.helper(work);begin=time.time();bad=False;text=[]
        try:
            games.append(('host',*play(work,0,'Showcase',o.jar,helper,HOST,share,False)));games.append(('guest',*play(work,1,'Guest',o.guest_jar or o.jar,helper,GUEST,share,True)))
            games[1][2].wait(300);(share/'gone').write_text('')
            while not (share/'free').exists() and games[0][2].poll() is None and time.time()-begin<300:time.sleep(.2)
            if (share/'free').exists():games.append(('again',*play(work,2,'Guest',o.guest_jar or o.jar,helper,AGAIN,share,True)))
            for g in games:g[2].wait(300)
        except subprocess.TimeoutExpired:bad=True
        finally:
            for g in games:
                if g[2].poll() is None:g[2].kill();g[2].wait()
        for who,game,run in games:
            log=(game/'log.txt').read_text(errors='replace');rows=[l[l.index('STRESS ')+7:] for l in log.splitlines() if 'STRESS ' in l];mine=[l for l in log.splitlines() if 'finestfashion' in l and ('Exception' in l or 'at dev.' in l) and 'stress.Stress' not in l]
            if o.logs:o.logs.mkdir(parents=True,exist_ok=True);(o.logs/f'{who}.txt').write_text(log,encoding='utf8')
            wrong='DONE' not in rows or any('NOT SEEN' in r or 'FAIL' in r for r in rows) or bool(mine);bad|=wrong;text+=[f'== {who} ended={run.returncode}',*rows,*mine[:20],*(log.splitlines()[-25:] if 'DONE' not in rows else [])]
            if o.shots and (game/'shots').is_dir():o.shots.mkdir(parents=True,exist_ok=True);[shutil.copy(f,o.shots) for f in (game/'shots').glob('*.rgba')]
        text+=[f'{"FAILED" if bad else "passed"} after {time.time()-begin:.0f} s'];print('\n'.join(text))
        if o.output:o.output.write_text('\n'.join(text)+'\n',encoding='utf8')
        sys.exit(bad)
if __name__=='__main__':main()
