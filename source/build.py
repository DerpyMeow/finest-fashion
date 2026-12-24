"""Run the cumulative release checks and publish only a verified candidate."""
from pathlib import Path
import hashlib, os, subprocess, sys, shutil, zipfile, tempfile
here=Path(__file__).resolve().parent
root=here.parent
# The Atelier experiment has its own name. The accepted release stays in other/atelier-baseline.
NAME="Finest-Fashion-Atelier.jar"

def build():
    output=here/'build/libs/Finest-Fashion-Atelier-6.3.0-atelier.2-Forge-1.20.1.jar'
    latest=root/'latest-jar'
    latest.mkdir(exist_ok=True)
    subprocess.run([sys.executable,str(root/'library/wardrobe.py'),'build','-o',str(output)],cwd=root/'library',check=True)
    with zipfile.ZipFile(output) as jar:
        if jar.testzip() or b'Finest Fashion' not in jar.read('META-INF/mods.toml'):raise ValueError('Broken mod or name')
        ids=jar.read('assets/finest_fashion/wardrobe/index.txt').splitlines()
        if ids!=[b'winter',b'rose',b'emerald',b'celestial',b'accused',b'empress',b'couturiere',b'sapphire',b'porcelain',b'rosempress',b'reverie',b'rosarium',b'nocturne',b'verdant',b'mourning',b'woodland',b'burgundy',b'sovereign',b'frost',b'blossom']:raise ValueError('Catalog missing or reordered')
    sys.path.insert(0,str(root/'library'))
    import forge_check
    count=forge_check.check(output)
    print('NOT COMPARED WITH FORGE. Its libraries were not found. Start the game once before trusting this JAR.' if count is None else f'All {count} outside references and all classes match Forge',flush=True)
    with tempfile.TemporaryDirectory(dir=latest) as d:
        stage=Path(d)/'candidate'
        shutil.copyfile(output,stage)
        os.replace(stage,latest/NAME)
    # This directory is reserved for the one distributable. Two copies in a mods folder would stop the game.
    # Another JAR is only removed while the same bytes are kept in other/atelier-baseline.
    digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    kept={digest(f) for f in (root/'other/atelier-baseline').glob('*.jar')}
    for f in latest.glob('*.jar'):
        if f.name==NAME:continue
        if digest(f) in kept:f.unlink()
        else:print('Left in place, no backup found:',f)
    print('Published',latest/NAME)
if __name__=='__main__':build()
