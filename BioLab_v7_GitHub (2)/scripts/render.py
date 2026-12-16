import os, json, re, sys, shutil, uuid
from pathlib import Path
import fitz
D=Path('draft'); D.mkdir(exist_ok=True)
def local(name):
    p=Path(os.environ[name]).resolve(); root=Path('papers').resolve()
    if not p.is_relative_to(root) or p.suffix.lower()!='.pdf': raise ValueError('PDF 必須在 papers/ 下')
    return p

def render(x, src, target, answers):
    out=fitz.open(); page=None; y=0; font=fitz.Font('china-t')
    def new():
        nonlocal page,y
        page=out.new_page(width=595,height=842); y=48
        page.insert_text((42,y),'BioLab | '+('參考答案與解析' if answers else '論文圖表判讀題'),fontname='china-t',fontsize=17,color=(.07,.24,.20));y+=32
    def line(text):
        nonlocal y
        for para in str(text).split('\n'):
            buf=''
            for ch in para:
                if font.text_length(buf+ch,fontsize=12)>510 and buf: put(buf);buf=ch
                else: buf+=ch
            put(buf)
    def put(text):
        nonlocal y
        if y>790:new()
        page.insert_text((42,y),text,fontname='china-t',fontsize=12);y+=19
    new();line(x['title']);line('來源：'+x['source']);y+=12
    if not answers:
        with fitz.open(src) as source:
            for f in x['figures']:
                if not 1<=f['page']<=len(source):raise ValueError('AI 圖表頁碼超出原論文')
                p=source[f['page']-1];a,b,c,d=f['box'];r=p.rect;clip=fitz.Rect(r.x0+a*r.width,r.y0+b*r.height,r.x0+c*r.width,r.y0+d*r.height);pix=p.get_pixmap(matrix=fitz.Matrix(2,2),clip=clip,alpha=False)
                scale=min(510/pix.width,560/pix.height);w,h=pix.width*scale,pix.height*scale
                if y+h+60>790:new()
                line(f['label']);
                if y+h>790:new()
                page.insert_image(fitz.Rect(42,y,42+w,y+h),pixmap=pix);y+=h+30
    for i,q in enumerate(x['questions'],1):
        if y>680:new()
        line(f'{i}. {q["stem"]}')
        for k,o in zip('ABCDE',q['options']):line(f'({k}) {o}')
        if answers:
            line('答案：'+q['key'])
            for k,e in zip('ABCDE',q['explanations']):line(f'{k}：{e}')
        y+=16
    out.save(target,garbage=4,deflate=True);out.close()

def finalize(name,cat,keys,time):
    if not name.strip() or len(name)>120 or cat not in ['figures','theory'] or not 1<=len(keys)<=100 or not all(re.fullmatch('[A-E]+',k) and k==''.join(sorted(set(k))) for k in keys) or not 1<=time<=240:raise ValueError('試卷資訊無效')
    with fitz.open(D/'paper.pdf') as p:
        if not 1<=len(p)<=60:raise ValueError('試卷頁數限制 1–60')
        for i,page in enumerate(p,1):page.get_pixmap(matrix=fitz.Matrix(1.6,1.6),alpha=False).save(D/f'page_{i}.jpg')
        pages=len(p)
    with fitz.open(D/'answers.pdf') as a:
        if not len(a):raise ValueError('詳解為空')
    meta={'name':name,'category':cat,'title':'一般理論題' if cat=='theory' else '圖表判讀題','desc':'管理員新增試卷','keys':keys,'time':time,'page_count':pages}
    (D/'meta.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='manual':
        shutil.copyfile(local('PAPER_PATH'),D/'paper.pdf');shutil.copyfile(local('ANSWER_PATH'),D/'answers.pdf');finalize(os.environ['EXAM_NAME'],os.environ['CATEGORY'],re.split(r'[,\s]+',os.environ['KEYS'].strip().upper()),int(os.environ['EXAM_TIME']))
    else:
        x=json.loads((D/'result.json').read_text());src=local('PAPER_PATH');render(x,src,D/'paper.pdf',False);render(x,src,D/'answers.pdf',True);finalize(x['title'][:120],'figures',[q['key'] for q in x['questions']],15*len(x['questions']))
