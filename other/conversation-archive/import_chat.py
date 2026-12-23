from pathlib import Path
import json,sys
def extract(c):
    rows=c['mapping']
    key=c['current_node']
    seen=set()
    parts=[]
    while key:
        if key in seen:raise ValueError('Cycle in mapping')
        seen.add(key)
        node=rows[key]
        m=node.get('message') or {}
        role=m.get('author',{}).get('role')
        content=m.get('content') or {}
        if role in ('user','assistant') and m.get('recipient') in (None,'all') and m.get('channel') in (None,'final') and not (m.get('metadata') or {}).get('is_visually_hidden_from_conversation') and content.get('content_type') in ('text','multimodal_text'):
            text=[]
            for v in content.get('parts',[]):
                if isinstance(v,str):text.append(v)
                elif isinstance(v,dict) and v.get('asset_pointer'):text.append('[attachment '+str(v['asset_pointer'])+']')
            if text:parts.append('## '+role+'\n\n'+'\n'.join(text))
        key=node.get('parent')
    return '\n\n'.join(reversed(parts))
if __name__=='__main__':
    chats=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    if len(sys.argv)==2:
        for i,c in enumerate(chats):print(i,c.get('title'))
    else:
        i=int(sys.argv[2])
        if not 0<=i<len(chats):raise ValueError('Index out of range')
        text=extract(chats[i])
        if not text:raise ValueError('No supported visible messages')
        p=Path(__file__).resolve().parent/'private/transcript.md'
        p.parent.mkdir(exist_ok=True)
        with p.open('x',encoding='utf8') as f:f.write(text)
