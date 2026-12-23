"""Incrementally project independently approved images, without altering article text.

Usage: python apply_reviewed_batch.py --repo <git working tree> --manifest <json>
          --review <json with per-file approval+sha256> [--write]
By default dry-run with output SHA256. No git/network mutation.
"""
import argparse, hashlib, html, io, json, re
from pathlib import Path
from PIL import Image

def sha(b):return hashlib.sha256(b).hexdigest()
def decode(b): return json.loads(b.decode().split('=',1)[1].strip().rstrip(';'))
def enc(b,obj): return (b.decode().split('=',1)[0]+'='+json.dumps(obj,ensure_ascii=False,separators=(',',':'))+';\n').encode()
def esc(s):return html.escape(str(s),quote=True)
def link(url,label):
    if not str(url).startswith('https://'): raise ValueError('HTTPS source required')
    return '<a href="'+esc(url)+'">'+esc(label)+'</a>'
def native_png(p): return Image.open(p).convert('RGB')
def approved_manifest(m,r,root):
    # A reviewer must bind every approval to actual bytes and both inspectable sizes.
    accept={x['sha256']:x for x in r}
    for row in m:
        p=(root/row['path']).resolve()
        assert p.is_file()
        h=sha(p.read_bytes());assert h==row['sha256'],row['key']
        a=accept[h];assert a['verdict']=='PASS' and a['native_reviewed'] and a['mobile_390_reviewed'],row['key']
        yield row,p
def section(n):return r'<section class="article" id="a'+n+r'">[\s\S]*?</section>'
def insert(s,figure,after):
    b=re.search(r'<div class="body"(?:\s[^>]*)?>[\s\S]*?(?=<div class="(?:figs|card|prog|foot)"|<aside|</section>)',s)
    assert b,'body missing'
    assert 'data-mechanism-reviewed' not in b.group(), 'existing reviewed main; explicit replacement needed'
    p=list(re.finditer(r'</p>',b.group()))
    assert after>0 and len(p)==after,(len(p),after)
    off=b.start()+p[-1].end()
    return s[:off]+figure+s[off:]
def credit(row):
    attrs=row.get('media_attribution',[])
    if isinstance(attrs,dict):attrs=[attrs]
    if not attrs:return '自主绘制科普示意，非照片。'
    parts=[]
    for a in attrs:
        author=a.get('author') or a.get('creator')
        lic=a.get('license')
        url=a.get('url') or a.get('source_url')
        license_url=a.get('license_url'); transformations=a.get('transformations')
        assert author and lic and url and license_url and transformations,'missing attribution'
        parts.append(link(url,author)+'，'+link(license_url,lic)+'；'+esc(transformations))
    return '图源：'+'；'.join(parts)+'。'+(esc(row['license_scope']) if row.get('license_scope') else '')
def srcs(row):
    out=[]
    for a in row.get('sources_additional',[]):
        if isinstance(a,dict):url=a.get('url') or a.get('source');label=a.get('label') or a.get('title') or '科学参考'
        elif isinstance(a,(list,tuple)):label,url=a
        else:url=a;label='科学参考'
        out.append(link(url,label))
    return ' '.join(out)
def apply(repo,rows,review,manifest_root,base=None):
    delta={}
    def get(p): return delta[p] if p in delta else base(p) if base else (repo/p).read_bytes() if (repo/p).is_file() else None
    def put(p,b):
        if get(p)!=b:delta[p]=b
    kp=Path('电子版/assets/kids-answer.js');kids=get(kp).decode()
    match=re.search(r'const approvedFigures = (\{.*?\});',kids)
    assert match
    mapping=json.loads(match[1])
    for x,path in approved_manifest(rows,review,manifest_root):
        assert x['role']=='science-main'
        vol,n=x['key'].split('/'); id=int(n);n=f'{id:03d}'
        assert not mapping.get(x['key']),('already approved',x['key'])
        v=decode(get(Path('电子版/data/vols')/(vol+'.js')))
        q=next(t for t in v['articles'] if t['n']==id);title=q['title'];after=len(q['paras'])
        assert title==x['title'],(title,x['title'])
        im=native_png(path);w,h=im.size
        buf=io.BytesIO();im.save(buf,format='WEBP',quality=90,method=6,exact=True)
        name=f'review-{path.stem}-{x["sha256"][:12]}.webp'
        put(Path('电子版/assets/supplement-figures')/name,buf.getvalue())
        cap=esc(x['caption']);alt=esc(x.get('alt') or x['caption'])
        source=x['source'];source_label=x.get('source_label') or '查阅科学参考'
        figure=(f'<figure class="swhy-added-fig swhy-evidence" data-new-illustration data-mechanism-reviewed data-after-paragraph="{after}"><div class="swhy-evidence-piece"><div class="swhy-mechanism-art"><img src="../../assets/supplement-figures/{name}" width="{w}" height="{h}" loading="lazy" alt="{alt}"></div><p><strong>{cap}</strong> {credit(x)} {link(source,source_label)}。 {srcs(x)}</p></div><figcaption>新增科普图｜科学主图｜{esc(title)}</figcaption></figure>')
        article=Path('电子版/export')/vol/(n+'.html')
        old=get(article).decode();new=insert(old,figure,after);assert new.replace(figure,'',1)==old
        put(article,new.encode())
        book=Path('电子版/export/books')/(vol+'.html')
        main=get(book).decode();main,k=re.subn(section(n),lambda m:insert(m[0],figure,after),main);assert k==1
        put(book,main.encode())
        mapping[x['key']]=[name]
    newkids=kids[:match.start(1)]+json.dumps(mapping,ensure_ascii=False,separators=(',',':'))+kids[match.end(1):]
    put(kp,newkids.encode())
    return delta
def main():
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--review',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args()
    m=json.loads(a.manifest.read_text());r=json.loads(a.review.read_text())
    if isinstance(m,dict):m=m['images']
    if isinstance(r,dict):r=r['images']
    d=apply(a.repo,m,r,a.manifest.parent)
    for p,b in d.items():
        print(sha(b),str(p))
        if a.write:
            dst=a.repo/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
if __name__=='__main__':main()
