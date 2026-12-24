from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
scope=json.loads((P/'scope.json').read_text());accepted=set(scope['approved_stable_ids'])
reviewp=P/'science-review.json';reviews={r['key']:r for r in json.loads(reviewp.read_text())['images']}
assert len(accepted)==9 and set(reviews)==accepted
entries=[];seen=set()
for k in sorted(accepted):
 n=int(k.split('/')[1]);f=P/f'manifest-medicine1-{n:03}.json';m=json.loads(f.read_text())[0];r=reviews[k]
 assert m['key']==k and m['role']=='science-main' and m['coverage_counted'] is True and r['verdict']=='PASS' and r['native_reviewed'] and r['mobile_390_reviewed'] and r['coverage_counted'] is True
 assert r['sha256']==m['sha256']==sha(P/m['path']) and m['mobile_sha256']==sha(P/m['mobile_path'])
 for path,sz in [(m['path'],(1600,1120)),(m['mobile_path'],(390,273))]:
  with Image.open(P/path) as im:assert im.size==sz;im.verify()
 for v in m['media_attribution']:
  assert v['sha256']==sha(P/v['path']) and all(v.get(a) for a in ('creator','license','license_url','original_url','source_url','transformations'))
  with Image.open(P/v['path']) as im:assert im.size==(v['width'],v['height']);im.verify()
  seen.add(v['sha256'])
 assert m['original_order_count'] is False
 m['review_state']='independent-review-passed'
 m['review']={'reviewer':'illustration_science','scientific_accuracy':'pass','explanatory_power':'pass','publication_quality':'pass','mobile_390':'pass','native_sha256':m['sha256'],'mobile_sha256':m['mobile_sha256']}
 f.write_text(json.dumps([m],ensure_ascii=False,indent=2)+'\n')
 entries.append({'key':k,'volume':m['volume'],'id':n,'role':m['role'],'manifest':f.name,'manifest_sha256':sha(f),'image_sha256':m['sha256'],'mobile_sha256':m['mobile_sha256']})
assert len(seen)==4 and len(entries)==9
g=P/'guide-suggestions-medical-natural-9.json';assert {r['key'] for r in json.loads(g.read_text())}==accepted
assert all(not (P/f'medicine1-{n:03}.png').exists() for n in (59,90,94,108,136))
assert not list(P.glob('*historical*.png'))
audit={'stage':'medical-natural-9','science_main_count':9,'new_original_article_count':0,'new_public_stable_id_count':0,'science_main_original_order_increment':0,'safety_aux':0,'deferred_other_six':scope['deferred_other_six'],'unique_true_photos':len(seen),'historical_paper_count':0,'old_body_or_figures_read':False,'guide_sha256':sha(g),'scope_sha256':sha(P/'scope.json'),'science_review_sha256':sha(reviewp),'entries':entries,'publication_state':'independently-science-reviewed-stage-only; no reader approval, integration, Git update, or website release'}
f=P/'audit-medical-natural-9.json';f.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
print('SCI',sha(reviewp),'guide',sha(g),'scope',sha(P/'scope.json'),'audit',sha(f))
