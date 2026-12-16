import json, re, shutil, os
from pathlib import Path
D=Path('draft'); m=json.loads((D/'meta.json').read_text()); run=os.environ['DRAFT_RUN'];assert re.fullmatch(r'\d+',run)
assert isinstance(m['name'],str) and 0<len(m['name'])<=120 and m['category'] in ('theory','figures')
assert isinstance(m['time'],int) and 1<=m['time']<=240
assert isinstance(m['keys'],list) and 1<=len(m['keys'])<=100 and all(isinstance(k,str) and re.fullmatch('[A-E]+',k) and k==''.join(sorted(set(k))) for k in m['keys'])
assert isinstance(m['page_count'],int) and 1<=m['page_count']<=60
id='paper_gh_'+run; base='assets/'+id+'/'; dest=Path('public')/base; dest.mkdir(parents=True,exist_ok=True)
files=['paper.pdf','answers.pdf']+[f'page_{i}.jpg' for i in range(1,m['page_count']+1)]
for f in files:
    src=D/f; assert src.is_file() and not src.is_symlink() and src.stat().st_size<25*1024*1024
    with src.open('rb') as r: assert r.read(5).startswith(b'%PDF-' if f.endswith('.pdf') else b'\xff\xd8')
    shutil.copyfile(src,dest/f)
config=Path('public/config.json'); bank=json.loads(config.read_text());bank[id]={k:m[k] for k in ['name','category','title','desc','keys','time']};bank[id].update(pages=[base+f for f in files[2:]],pdf=base+files[0],answers=base+files[1]);config.write_text(json.dumps(bank,ensure_ascii=False,indent=2)+'\n')
