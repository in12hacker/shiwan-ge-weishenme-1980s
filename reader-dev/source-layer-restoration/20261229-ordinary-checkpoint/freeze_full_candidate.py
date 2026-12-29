from pathlib import Path
import json,hashlib,re,importlib.util
P=Path(__file__).resolve().parent;R=P/'ready';p=json.load(open(P/'candidate-plan.json'));r=json.load(open(P/'single-full-exact-insertion-receipt.json'));s=importlib.util.spec_from_file_location('apply_single',P/'apply_single.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
assert len(r)==len(p['candidates'])==1638 and all(x['status']=='pass' for x in r)
rr={(x['volume'],x['id']):x for x in r};assert len(rr)==1638;paths=[];cards=0;retained=0
for d in p['candidates']:
 x=rr[(d['vol'],d['id'])];path=d['finalBaseSinglePath'];b=(R/path).read_bytes();t=b.decode();assert x['path']==path and x['beforeGitBlob']==d['finalBaseSingleGitBlob'] and m.h(b)==x['afterSHA256'] and m.blob(b)==x['afterGitBlob']; keys=x['inserted'];assert sorted(map(tuple,keys+x['alreadyPresent']))==sorted(map(tuple,d['sourceOrdinaryProgressKeys']));
 if keys:
  c='\n'+'\n'.join(p['sourceCardRegistry'][str(tuple(k))]['originalHTML'] for k in keys)+'\n';at=x['insertCharOffset'];candidates=[c,'<h2>当代科学进展 · 按主题补注</h2>'+c];valid=[i for i in candidates if m.h(i.encode())==x['insertTextSHA256'] and t[at:at+len(i)]==i];assert len(valid)==1;old=(t[:at]+t[at+len(valid[0]):]).encode();assert m.h(old)==x['beforeSHA256'] and m.blob(old)==x['beforeGitBlob'];replayed,receipt=m.apply(old,d,p);assert replayed==b;cards+=len(keys)
 else:assert x['beforeSHA256']==x['afterSHA256'];old=b
 retained+=len(x['alreadyPresent']);paths.append(dict(path=path,beforeSHA256=x['beforeSHA256'],afterSHA256=x['afterSHA256'],beforeGitBlob=x['beforeGitBlob'],afterGitBlob=x['afterGitBlob']))
for x in p['filesDataWholeBookPlusGuardedPrint']:
 b=(R/x['path']).read_bytes();assert m.h(b)==x['candidateSHA256'] and m.blob(b)==x['candidateBlob'];paths.append(dict(path=x['path'],beforeSHA256=x['baseSHA256'],afterSHA256=x['candidateSHA256'],beforeGitBlob=x['baseBlob'],afterGitBlob=x['candidateBlob']))
assert len(paths)==len({x['path'] for x in paths})==1667;actual={str(x.relative_to(R)) for x in R.rglob('*') if x.is_file()};assert actual=={x['path'] for x in paths}, (len(actual),len(paths))
# All 69 denied and all 122 prior pending are blocked from this isolated candidate by its immutable route plan.
assert set(rr).isdisjoint({(x['vol'],x['id']) for x in p['held']}) and len(p['held'])==280
j=dict(status='isolated complete; pending independent final verification and prior official deployment; no refs changed',baseMaster=p['baseMaster'],basePages=p['basePages'],candidatePlanSHA256=m.h((P/'candidate-plan.json').read_bytes()),staticFullReceiptSHA256=m.h((P/'single-full-exact-insertion-receipt.json').read_bytes()),stableIDs=1638,held=280,individualSinglePaths=1638,aggregateAndRendererPaths=29,uniquePaths=1667,staticCardsInserted=cards,staticCardsAlreadyPresent=retained,wholeBookCardsInserted=p['scope']['bookInsertedCards'],sourceRegistrySHA256=p['sourceRegistrySHA256'],oldSourceNotesRetainedRatherThanNewScientificReliabilityReview=True,oldTextPinyinFiguresProtectionUnchanged=True,paths=paths)
f=P/'final-isolated-freeze-receipt.json';f.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n');print('PASS',len(rr),len(paths),'cards',cards,'retained',retained,m.h(f.read_bytes()))
