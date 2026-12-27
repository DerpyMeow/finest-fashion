"""Rebuild recipe ledgers and compare asset bytes with an optional expanded release."""
import ast,sys,hashlib
from pathlib import Path
from generators.build import ROOT,make,read,BONES
index={v:k for k,v in BONES.items()}
out=ROOT.parents[1]/'reference-material/asset-creation/geometry'
out.mkdir(exist_ok=True)
with (out/'functions.md').open('w',encoding='utf8') as f:
    f.write('# Function locator\n\nLine numbers refer to the accompanying Python sources. Rerun component_index.py after edits.\n')
    for p in sorted((ROOT/'generators').glob('*.py')):
        f.write('\n## '+p.name+'\n\n')
        for node in ast.parse(p.read_text(encoding='utf8')).body:
            if isinstance(node,ast.FunctionDef):
                f.write(f'* L{node.lineno} to {node.end_lineno} — `{node.name}({ast.unparse(node.args)})`\n')
for recipe in sorted((ROOT/'outfits').glob('*/*.json')):
    spec=read(recipe)
    name,data,atlas,panels,worst=make(recipe)
    # Looks added after the handoff have no golden copy.
    if '--golden' in sys.argv and (ROOT.parents[2]/'source/extracted/assets/rudbeckia/wardrobe'/(name+'.bin')).exists():
        for suffix,blob in [('bin',data),('png',atlas)]:
            target=ROOT.parents[2]/'source/extracted/assets/rudbeckia/wardrobe'/(name+'.'+suffix)
            if target.read_bytes()!=blob:raise ValueError(str(target))
    with (out/(name+'.md')).open('w',encoding='utf8') as f:
        f.write(f'# {name.title()} • component ledger\n\n`{recipe.relative_to(ROOT).as_posix()}` · {worst:,} peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.\n\n')
        f.write('Defaults — '+', '.join(spec.get('defaults',[]))+'\n\n')
        f.write('| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |\n|---|---|---|---|---|---|---|---|\n')
        for i,p in enumerate(panels):
            mode={128:'pulse',64:'streamer'}.get(p.effect,'alpha' if p.transparent else 'solid')
            f.write(f'|{i}|{p.id}|{index[p.bone]}|{p.on} / {p.off}|{mode}|{len(p.mesh.vertices)}|{len(p.mesh.faces)}|{p.motion}|\n')
        f.write('\n## Construction calls\n\nThe character and hairstyle profiles prepend their own panels. The list below follows the outfit definition.\n\n')
        for p in spec['pieces']:
            f.write('* `'+p['id']+'` → `'+p['kind']+'.'+p.get('part','pattern')+'` '+str({k:v for k,v in p.items() if k not in ['id','kind','part']})+'\n')
        f.write('\n## Outfit material definitions\n\n')
        for k,v in spec['materials'].items():f.write(f'* {k} — `{v}`\n')
    print(name,worst)
