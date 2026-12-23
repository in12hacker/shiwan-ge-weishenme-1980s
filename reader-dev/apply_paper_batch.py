"""Restore independently inspected paper crops. Preserve old source bytes."""
import argparse,hashlib,html,json,re
from pathlib import Path
from PIL import Image
def sha(b):return hashlib.sha256(b).hexdigest()
def section(n):return r'<section class="article" id="a'+n+r'">[\s\S]*?</section>'
def apply(repo,manifest_path,base=None):
    rows=json.loads(manifest_path.read_text());delta={}
    def get(p):return delta[p] if p in delta else base(p) if base else (repo/p).read_bytes() if (repo/p).is_file() else None
    def put(p,b):
        if get(p)!=b:delta[p]=b
    fp=Path('电子版/data/illus.js');old=get(fp);s=old.decode();head,obj=s.split('=',1);ill=json.loads(obj.strip().rstrip(';'))
    for row in rows:
        assert row['role']=='historical-paper' and row['countModern']==False
        v=row['volume'];i=str(row['id']);n=i.zfill(3);name=row['path']; p=manifest_path.parent/name
        data=p.read_bytes();assert sha(data)==row['sha256'];assert Image.open(p).size==(row['pixelWidth'],row['pixelHeight'])
        new=Path('电子版/assets/illus')/v/name;put(new,data)
        prev=row['oldReplace'];assert len(prev)==1;prev=prev[0]
        src=Path('电子版/assets/illus')/v/prev;assert sha(get(src))==row['old_sha256']
        fig=ill['《十万个为什么》'+v][i];z=[t for t in fig if t['src'].endswith('/'+prev)];assert len(z)==1
        z[0].update(src=f'assets/illus/{v}/{name}',caption=row['caption'],page=row['printedPage'],reviewedCaption=True)
        caption=html.escape(row['caption'])
        def fix(t):
            pattern=r'<figure\b[^>]*>\s*<img\b[^>]*'+re.escape(prev)+r'"[^>]*>\s*<figcaption>.*?</figcaption>\s*</figure>'
            def emit(_):return f'<figure><img src="../../assets/illus/{v}/{name}" alt="{caption}" width="{row["pixelWidth"]}" height="{row["pixelHeight"]}" loading="lazy"><figcaption>{caption} · 原页第 {row["printedPage"]} 页</figcaption></figure>'
            t,k=re.subn(pattern,emit,t,flags=re.S);assert k==1,(v,n,k);return t
        page=Path('电子版/export')/v/(n+'.html');put(page,fix(get(page).decode()).encode())
        book=Path('电子版/export/books')/(v+'.html');booktext,k=re.subn(section(n),lambda m:fix(m[0]),get(book).decode());assert k==1;put(book,booktext.encode())
    put(fp,(head+'='+json.dumps(ill,ensure_ascii=False,separators=(',',':'))+';\n').encode())
    return delta
def main():
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);p.add_argument('--write',action='store_true');a=p.parse_args()
    for f,b in apply(a.repo,a.receipt).items():
        print(sha(b),f)
        if a.write:(a.repo/f).write_bytes(b)
if __name__=='__main__':main()
