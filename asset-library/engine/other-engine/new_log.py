"""Reserve an independent agent sequence. Call once at the start of an approved generation."""
import datetime,re,sys
from pathlib import Path
folder=Path(__file__).resolve().parents[3]/'build-log'
if len(sys.argv)!=2 or not re.fullmatch('[a-z][a-z0-9_]*',sys.argv[1]):raise SystemExit('Example: python asset-library/engine/other-engine/new_log.py claude')
agent=sys.argv[1]
while True:
    seq=1+max([int(m[1]) for f in folder.iterdir() if (m:=re.fullmatch(agent+r'-(\d+)\.md',f.name))],default=0)
    log=folder/f'{agent}-{seq:03d}.md'
    try:
        with log.open('x',encoding='utf8') as f:
            f.write(f'# {agent} / {seq:03d}\n\n{datetime.datetime.now(datetime.timezone.utc).isoformat()} UTC\n\nStatus — in progress\n')
            for field in ['Request and approved scope','Starting revision and references','Design decisions and tradeoffs','Files and reusable components','Validation commands and results','Output name and SHA-256','Limitations and next task']:
                f.write(f'\n## {field}\n\n')
        print(log)
        break
    except FileExistsError:continue
