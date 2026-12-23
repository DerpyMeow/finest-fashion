"""Run the cumulative release checks and publish only a verified candidate."""
from pathlib import Path
import os, subprocess, sys, shutil, zipfile, tempfile
here=Path(__file__).resolve().parent
root=here.parent

def build():
    output=here/'build/libs/Finest-Fashion-6.1.1-Forge-1.20.1.jar'
    latest=root/'latest-jar'
    latest.mkdir(exist_ok=True)
    subprocess.run([sys.executable,str(root/'library/wardrobe.py'),'build','-o',str(output)],cwd=root/'library',check=True)
    with zipfile.ZipFile(output) as jar:
        if jar.testzip() or b'Finest Fashion' not in jar.read('META-INF/mods.toml'):raise ValueError('Broken mod or name')
        ids=jar.read('assets/finest_fashion/wardrobe/index.txt').splitlines()
        if ids!=[b'winter',b'rose',b'emerald',b'celestial',b'accused',b'empress',b'couturiere',b'sapphire',b'porcelain',b'rosempress']:raise ValueError('Catalog missing or reordered')
    with tempfile.TemporaryDirectory(dir=latest) as d:
        stage=Path(d)/'candidate'
        shutil.copyfile(output,stage)
        os.replace(stage,latest/'Finest-Fashion.jar')
    # This directory is reserved for the one distributable.
    for f in latest.glob('*.jar'):
        if f.name!='Finest-Fashion.jar':f.unlink()
    print('Published',latest/'Finest-Fashion.jar')
if __name__=='__main__':build()
