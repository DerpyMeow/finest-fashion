"""Bakes the assets of the vampire queen into pending. python publish.py [TYPE ...]

Every asset keeps the ID it got the first time (ids.json). An approved one is opened for its next version by asset.py edit first."""
import json,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent;engine=here.parents[1];sys.path[:0]=[str(engine),str(engine.parent/'other-engine')]
from generators import vesper
NAMES={'1-1':'Vampire Queen Figure','1-2':"Carmilla's Face",'1-3':'Crimson Winged Coiffure','2-1':'Gold Blade Coronet','2-3':'Long Gold Point Earrings','3-1':'Crimson Winged Bodice','3-2':'Ivory Bat-Wing Collar','3-3':'Gold Blade Gorget','4-1':'Bladed Crimson Sleeves','5-1':'Black Column Underskirt','5-2':'Crimson Satin Column Skirt','5-3':'Crimson Satin Gown with a Ceremonial Train','5-4':'Sweeping Crimson Panels'}
def run(*a):
    r=subprocess.run([sys.executable,str(engine/'asset.py'),*a],capture_output=True,text=True,encoding='utf8',errors='replace');return r.returncode,(r.stdout+r.stderr).strip()
def main():
    f=here/'ids.json';ids=json.loads(f.read_text()) if f.is_file() else {};specs=vesper.draft();want=sys.argv[1:] or list(specs)
    for t in want:
        if t not in ids:
            c,o=run('new',t,NAMES[t]);m=re.search(re.escape(t)+r'-\d+',o);assert not c and m,o;ids[t]=m[0];f.write_text(json.dumps(ids,indent=1))
    def one(t):
        r=here.parents[2]/'build'/f'vq-{t}.json';r.parent.mkdir(exist_ok=True);r.write_text(json.dumps(specs[t]));return t,ids[t],*run('recipe',ids[t],str(r))
    with ThreadPoolExecutor(3) as p:
        for t,i,c,o in p.map(one,want):print(t,i,'ok' if not c else 'FAILED',o.splitlines()[-1][:300] if o else '')
if __name__=='__main__':main()
