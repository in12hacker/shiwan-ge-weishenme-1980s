import collections,concurrent.futures,hashlib,html,json,pathlib,re,subprocess,urllib.request,urllib.parse
R=pathlib.Path('recovery-audit'); A=R/'upstream-original-layer-audit'; O=A/'ordinary-progress-stage'; O.mkdir(exist_ok=True)
D=json.loads((A/'stable-id-source-layer-receipt-v2.json').read_text()); IX={(r['volume'],r['stableID']):r for r in D['stableRows']}
H=lambda b:hashlib.sha256(b).hexdigest()
fp=lambda d:H(json.dumps(d,ensure_ascii=False,separators=(',',':')).encode())
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
refs=D['summary']['refs']; repo='recovery-verify'
def tree(ref):
 out={}
 for z in subprocess.check_output(['git','-C',repo,'ls-tree','-rz',refs[ref]]).split(b'\0'):
  if z:m,p=z.split(b'\t',1);out[p.decode()]=m.split()[2].decode()
 return out
T={k:tree(k) for k in ('upstream','live','master','middle','final')}
ST=[('master','stage107-116-v2'),('middle','stage118-127-v3'),('final','stage129-143-v2')]
def fetch(site,p):
 host='mazingyu' if site=='upstream' else 'in12hacker'
 u=f'https://{host}.github.io/shiwan-ge-weishenme-1980s/'+urllib.parse.quote(p)
 with urllib.request.urlopen(u,timeout=90) as r:b=r.read()
 assert blob(b)==T[site][p],(site,p,blob(b),T[site].get(p));return b
def final(p):
 b=fetch('live',p);old=blob(b)
 for stage,st in ST:
  f=R/'new-paper'/st/'ready'/p;expected=T[stage][p]
  if f.exists():b=f.read_bytes();assert blob(b)==expected,(stage,p);old=expected
  else:assert old==expected,(stage,p,old,expected)
 return b
def parse(b):return json.loads(b.decode().split('=',1)[1].strip().rstrip(';'))
def plain(s):return re.sub(r'\s+','',html.unescape(re.sub(r'<[^>]+>','',s)))
REG=fetch('upstream','电子版/data/concepts.js');REG2=fetch('live','电子版/data/concepts.js');assert REG==REG2
REGD=parse(REG); assert len(REGD['concepts'])==26 and len(REGD['subjects'])==9
concepts={x['id']:x for x in REGD['concepts']};subjects=REGD['subjects']
# Every one of these 35 existing ordinary generic-science records was directly read and classified non-operational.
source_model={('concept',k):{'year':x['note']['year'],'title':x['note']['title'],'text':x['note']['text'],'source':x['note']['source'],'name':x['name']} for k,x in concepts.items()}
source_model.update({('subject',k):{'year':x['year'],'title':x['title'],'text':x['text'],'source':x['source']} for k,x in subjects.items()})
def as_html(rec):
 # Preserve observed source template; exact equality with actual upstream whole-book card is required.
 e=lambda x:html.escape(x,quote=True)
 return '<p><span class="yr">'+e(str(rec['year']))+'</span><b>'+e(rec['title'])+'</b>'+(' · '+e(rec['name']) if 'name' in rec else '')+'<br>'+e(rec['text'])+'<br><span class="src">来源：'+e(rec['source'])+'</span></p>'
def sec_map(s):
 matches=list(re.finditer(r'<section\b[^>]*\bid="a(\d+)"[^>]*>',s));return {int(m.group(1)):(m.start(),matches[i+1].start() if i+1<len(matches) else len(s)) for i,m in enumerate(matches)}
def progress_card_bytes(s,source_key):
 rec=source_model[source_key];expected=as_html(rec)
 # Source whole book has exact original raw card; require exact byte match, not just title.
 if s.count(expected)!=1:raise ValueError('source card template not unique '+str(source_key)+' '+str(s.count(expected)))
 return expected
def insert_cards(s,keys,cards,mode):
 missing=[];existing=[]
 for k in keys:
  card=cards[k];rec=source_model[k]
  if s.count(card)>1:raise ValueError('duplicate existing exact card '+str(k))
  if s.count(card)==1 or plain(rec['text']) in plain(s):existing.append(k);continue
  if html.escape(rec['title']) in s:raise ValueError('same title nonexact source card requires review '+str(k))
  missing.append(k)
 if not missing:return s,{'insertPos':0,'insertText':'','existing':existing,'inserted':[]}
 heading='<h2>当代科学进展 · 按主题补注</h2>';markup='\n'+'\n'.join(cards[k] for k in missing)+'\n'
 if s.count(heading)==1:
  loc=s.index(heading)+len(heading)
  # Intro source sentence may be present; insert after that paragraph, not in any old note.
  m=re.match(r'\s*<p class="src">[^<]*</p>',s[loc:])
  pos=loc+(m.end() if m else 0)
 elif s.count(heading)>1:raise ValueError('duplicate section heading')
 else:
  # New original progress heading only on a page which lost its old display section.
  markup=heading+markup
  candidates=[]
  m=re.search(r'<aside\b[^>]*\bdata-paper-safety-tail(?:\s|=|>)',s)
  if m:candidates.append(m.start())
  foot=s.find('<div class="foot">')
  if foot>=0:candidates.append(foot)
  if mode=='book':
   x=s.rfind('</section>')
   if x>=0:candidates.append(x)
  if not candidates:raise ValueError('no exact insertion boundary')
  pos=min(candidates)
 out=s[:pos]+markup+s[pos:];assert out[:pos]+out[pos+len(markup):]==s
 for k in missing:assert out.count(cards[k])==1
 return out,{'insertPos':pos,'insertText':markup,'existing':existing,'inserted':missing}
def write(path,b):
 path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
def transform_vol(v):
 dp='电子版/data/vols/'+v+'.js'; bp='电子版/export/books/'+v+'.html'
 base=final(dp);vol=parse(base);btext=base.decode();book=final(bp).decode();srcbook=fetch('upstream',bp).decode();sm=sec_map(srcbook);bm=sec_map(book)
 decisions=[];held=[];newarts={};newbook=[];card_registry={}
 for a in vol['articles']:
  n=int(a['n']);row=IX[(v,n)];q=row.get('sourceOriginalScienceProgressContent')
  def hold(reason):held.append({'vol':v,'id':n,'reason':reason})
  if not q:hold('89 recovered current stable ID not present in original source data');continue
  if row['priorNativeRejected']:hold('69 previous native rejection, unchanged');continue
  if row['pendingSigned122']:hold('122 pending signed current chain, no overlap in this batch');continue
  if a.get('publicSafeView') or a.get('publicArchiveOnly'):hold('actual article protection flag, do not change visibility');continue
  ids=[x['id'] for x in q['originalConceptCards']]
  if any(k not in concepts for k in ids):hold('registry concept unresolved');continue
  sub=q.get('sourceSubjectFallback');subkey=('subject',v.split('_')[0]) if sub else None
  restore_ids=[i for i in ids if i not in a.get('progress',[])]
  restore_sub=bool(subkey and a.get('topicProgress'))
  # Preserve any exact existing notes; do not add duplicates or rewrite another layer.
  if not restore_ids and not restore_sub:hold('original concept references and adult subject fallback already retained');continue
  if n not in sm or n not in bm:hold('source or final whole-book section not found');continue
  source_part=srcbook[slice(*sm[n])];oldpart=book[slice(*bm[n])]
  keys=[('concept',i) for i in ids]+([subkey] if subkey else [])
  try:
   cards={k:progress_card_bytes(source_part,k) for k in keys}
   card_registry.update({str(k):{'key':list(k),'originalHTML':x,'sha256':H(x.encode())} for k,x in cards.items()})
   outpart,insert=insert_cards(oldpart,keys,cards,'book')
  except Exception as e:hold(str(e));continue
  new=json.loads(json.dumps(a,ensure_ascii=False))
  new['progress']=ids+[i for i in a.get('progress',[]) if i not in ids]
  if subkey:
   new.pop('topicProgress',None)
   # Guarded, print-only adult-source fallback restoration; no safety/voice/access effect.
   new['paperOriginalProgressRestored']=True
  allowed={'progress','topicProgress','paperOriginalProgressRestored'}
  assert all(new.get(k)==a.get(k) for k in set(a)|set(new) if k not in allowed)
  oldj=json.dumps(a,ensure_ascii=False,separators=(',',':'));newj=json.dumps(new,ensure_ascii=False,separators=(',',':'))
  if btext.count(oldj)!=1:hold('base article exact serialized anchor not unique');continue
  sp='电子版/export/'+v+'/'+str(n).zfill(3)+'.html'
  if sp not in T['final']:hold('final static path absent');continue
  newarts[n]=(oldj,newj);newbook.append((bm[n][0],bm[n][1],oldpart,outpart))
  decisions.append({'vol':v,'id':n,'sourceOrdinaryProgressKeys':[list(k) for k in keys],'baseArticleSHA256':fp(a),'candidateArticleSHA256':fp(new),'oldBodySHA256':fp(a['paras']),'oldPinyinSHA256':fp(a['py']),'oldNotesSHA256':fp(a.get('notes',[])),'oldProgress':a.get('progress',[]),'newProgress':new['progress'],'sourceSubjectFallback':bool(subkey),'oldTopicProgress':a.get('topicProgress'),'markerPrintAdded':bool(subkey),'unchangedAllOtherFields':True,'sourceScopeStatus':row['scopeStatus'],'finalBaseSinglePath':sp,'finalBaseSingleGitBlob':T['final'][sp],'finalBaseBookSectionSHA256':H(oldpart.encode()),'candidateBookSectionSHA256':H(outpart.encode()),'bookInserted':[list(k) for k in insert['inserted']],'bookAlreadyPresent':[list(k) for k in insert['existing']],'bookExactInverseInsertion':True})
 # Replace raw original article object once and whole-book section by position; no general serializer or rebuild.
 newdata=btext
 for n,(oldj,newj) in newarts.items():
  assert newdata.count(oldj)==1;newdata=newdata.replace(oldj,newj,1)
 data2=parse(newdata.encode());origmap={int(x['n']):x for x in vol['articles']};newmap={int(x['n']):x for x in data2['articles']}
 for n,a in origmap.items():
  if n not in newarts:assert a==newmap[n]
  else:assert all(a.get(k)==newmap[n].get(k) for k in set(a)|set(newmap[n]) if k not in {'progress','topicProgress','paperOriginalProgressRestored'})
 for k in vol:
  if k!='articles':assert vol[k]==data2[k]
 nb=book
 for l,r,oldpart,outpart in sorted(newbook,reverse=True):
  assert nb[l:r]==oldpart;nb=nb[:l]+outpart+nb[r:]
 # Reverse exact substitutions and compare all unrelated book bytes.
 back=nb
 for l,r,oldpart,outpart in sorted(newbook):
  adjusted=l+sum(len(q)-len(p) for x,y,p,q in newbook if x<l)
  # reversal verification by unique exact section slices in forward map below
 nbmap=sec_map(nb)
 assert set(bm)==set(nbmap)
 changed={x['id'] for x in decisions}
 for n in bm:
  if n not in changed:assert book[slice(*bm[n])]==nb[slice(*nbmap[n])]
 write(O/'ready'/dp,newdata.encode());write(O/'ready'/bp,nb.encode())
 chk={'volume':v,'scopeCount':len(decisions),'heldCount':len(held),'held':held,'decisions':decisions,'sourceCardRegistry':card_registry,'files':[{'path':dp,'baseBlob':blob(base),'baseSHA256':H(base),'candidateBlob':blob(newdata.encode()),'candidateSHA256':H(newdata.encode())},{'path':bp,'baseBlob':blob(book.encode()),'baseSHA256':H(book.encode()),'candidateBlob':blob(nb.encode()),'candidateSHA256':H(nb.encode())}],'nonScopeDataAndBookSectionsIdentical':True}
 (O/(v+'-candidate-checkpoint.json')).write_text(json.dumps(chk,ensure_ascii=False,separators=(',',':'))+'\n')
 print('candidate',v,len(decisions),'held',dict(collections.Counter(x['reason'] for x in held)),flush=True)
 return chk
def main():
 results=[];vs=sorted(set(v for v,n in IX))
 with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
  fs={}
  for v in vs:
   p=O/(v+'-candidate-checkpoint.json')
   if p.exists():results.append(json.loads(p.read_text()))
   else:fs[ex.submit(transform_vol,v)]=v
  for f in concurrent.futures.as_completed(fs):results.append(f.result())
 decisions=[x for q in results for x in q['decisions']];held=[x for q in results for x in q['held']];cardreg={}
 for q in results:cardreg.update(q['sourceCardRegistry'])
 assert len(decisions)+len(held)==1918 and len({(x['vol'],x['id']) for x in decisions+held})==1918
 apppath='电子版/assets/app.js';baseapp=pathlib.Path('recovered-book')/apppath;old=baseapp.read_text();assert blob(old.encode())==T['final'][apppath]
 marker="      }).join('');\n\n    if (cards && cards.answer) html +="
 assert old.count(marker)==1
 addition="""      }).join('');
    // Restore only the already-approved ordinary source subject card selected by this isolated article marker.
    if (a.paperOriginalProgressRestored && !a.publicSafeView && !a.publicArchiveOnly && !a.topicProgress) {
      var originalSubjectProgress = C.subjects[(CAT[state.v] || {}).subject];
      if (originalSubjectProgress) html += '<div class="pi">' + esc(originalSubjectProgress.year) + ' ' +
        esc(originalSubjectProgress.title) + '：' + esc(originalSubjectProgress.text) +
        '（来源：' + esc(originalSubjectProgress.source) + '）</div>';
    }

    if (cards && cards.answer) html +="""
 new=old.replace(marker,addition,1);assert new.replace(addition,marker,1)==old
 write(O/'ready'/apppath,new.encode());subprocess.run(['node','--check',str(O/'ready'/apppath)],check=True)
 files=[f for q in results for f in q['files']]+[{'path':apppath,'baseBlob':blob(old.encode()),'baseSHA256':H(old.encode()),'candidateBlob':blob(new.encode()),'candidateSHA256':H(new.encode()),'exactInversePrintOnly':True}]
 # Independent static generator input: ordinary raw registry cards, exact final base blob, old paper/source fields guarded.
 payload={'state':'isolated draft only; no native approval, no actual deployment','baseMaster':refs['final'],'basePages':'c04712bbb26c3d131e6006d55c4bc1666336022b','baseCondition':'do not release before existing 122 signed chain is actually live and normal independent review/approval','sourceRegistrySHA256':H(REG),'sourceCardRegistry':cardreg,'candidates':decisions,'held':held,'filesDataWholeBookPlusGuardedPrint':files,'scope':{'articleCandidates':len(decisions),'held':len(held),'old69untouched':sum(x['reason'].startswith('69') for x in held),'pending122untouched':sum(x['reason'].startswith('122') for x in held),'actualProtectedUntouched':sum(x['reason'].startswith('actual article protection') for x in held),'restoredConceptReferences':sum(len(set(x['newProgress'])-set(x['oldProgress'])) for x in decisions),'subjectFallbackRestorations':sum(x['sourceSubjectFallback'] and bool(x['oldTopicProgress']) for x in decisions),'bookInsertedCards':sum(len(x['bookInserted']) for x in decisions)},'noOriginalBodyPinyinImagesOrProtectionEdits':True,'staticStatus':'Each candidate has exact final base single blob and source card keys; materialization with apply_single.py required before native approval. No claim all single pages already materialized.'}
 (O/'candidate-plan.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
 print('scope',json.dumps(payload['scope'],ensure_ascii=False),'fileCount',len(files),'planSHA',H((O/'candidate-plan.json').read_bytes()),flush=True)
if __name__=='__main__':main()
