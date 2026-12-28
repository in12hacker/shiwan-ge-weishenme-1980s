import unittest,copy,subprocess,re,json,os
from pathlib import Path
from paper_fidelity_minimal import *
class Test(unittest.TestCase):
 def fixture(self):
  a={'n':1,'title':'甲题？','paras':['甲乙。丙丁。','戊己。'],'py':['jiǎ yǐ bǐng dīng','wù jǐ'],'anchors':[{'a':['甲乙'],'b':['丙丁']},{'a':[],'b':['己']}],'chars':9,'author':'甲','notes':[{'kind':'progress','title':'未改','text':'旧注','sources':[]}],'rare':['乙'],'publicSafeView':False,'publicArchiveOnly':False}
  p=[phtml({'t':t,'py':py,'anchors':an})for t,py,an in zip(a['paras'],a['py'],a['anchors'])];body=p[0]+'<figure data-after-paragraph="1"><img src="old.webp"><figcaption>原图</figcaption></figure>'+p[1]+'<div class="author">（甲）</div>';s='<h1>甲题？</h1><div class="body">'+body+'</div><aside class="kids-answer-block" data-safety-note><h2>旧标题</h2><p>旧安全提醒</p></aside><div class="foot">尾</div>';return a,s
 def test_transform_layout_safety_source(self):
  old,s=self.fixture();op={'changes':[{'kind':'split','p':1,'after':'甲乙。'},{'kind':'insert_before','p':2,'text':'提问？','py':'tí wèn'},{'kind':'replace','p':2,'old':'己','new':'庚','py':'gēng'}],'corrections':[{'after':2,'text':'现代说明','sources':['https://example.com']}],'safetyTail':[]};a,E,orig,m,layout,title,new=transform(old,op);self.assertEqual(a['paras'],['甲乙。','丙丁。','提问？','戊庚。']);self.assertEqual(m,{1:2,2:4});self.assertNotIn('paperFigureAfterMap',a);self.assertEqual(old['notes'],a['notes']);dyn=sync_safety(a,s,s);out=edit_static(s,old,a,E,orig,m,layout,title,new,dyn,'single');self.assertIn('data-after-paragraph="2"',out);self.assertIn('data-paper-correction="2"',out);self.assertEqual(out.count('旧安全提醒'),1);self.assertEqual(len(a['paperSafetyTail']),1);self.assertEqual(len(body_paras(out)),4);self.assertIn('src="old.webp"',out)
 def test_list_split_insert_after_and_card_guard(self):
  old,s=self.fixture();a,E,orig,m,layout,title,new=transform(old,{'changes':[{'kind':'split','p':1,'after':['甲乙。']},{'kind':'insert_after','p':1,'text':'后问？','py':'hòu wèn'}]});self.assertEqual(a['paras'],['甲乙。','丙丁。','后问？','戊己。']);self.assertEqual(m,{1:3,2:4});dyn=sync_safety(a,s,s);out=edit_static(s,old,a,E,orig,m,layout,title,new,dyn,'single');self.assertIn('data-after-paragraph="3"',out);self.assertRaises(AssertionError,old_card_records,'<aside data-safety-note><h2>旧</h2><p>一</p><p>二</p></aside>')
 def test_guard_and_exact(self):
  old,_=self.fixture();x=copy.deepcopy(old);x['publicSafeView']=True;self.assertRaises(AssertionError,transform,x,{'changes':[]});self.assertRaises(AssertionError,transform,old,{'changes':[{'kind':'replace','p':1,'old':'甲','new':'丙'}]});self.assertRaises(AssertionError,transform,old,{'changes':[{'kind':'split','p':1,'after':'不存在'}]})
 def test_unicode_and_merge(self):
  old,_=self.fixture();a,E,orig,m,layout,title,new=transform(old,{'changes':[{'kind':'replace','p':2,'old':'戊己','new':'𩽾𩾌','py':'ān kāng'},{'kind':'merge','p':1,'next':2}]});self.assertEqual(a['py'][0],'jiǎ yǐ bǐng dīng ān kāng');self.assertEqual(N(a['paras'][0]),6);self.assertIn('<ruby>𩽾<rt>ān</rt>',ruby(a['paras'][0],a['py'][0]));self.assertEqual(m,{1:1,2:1});self.assertNotIn('paperFigureAfterMap',a)
 def test_production_app_minimal_shared_regression(self):
  p=Path(os.environ.get('SWHY_REPO_ROOT','recovered-book'))/'电子版/assets/app.js';old=p.read_text();new=patch_app(old,True,True);self.assertNotEqual(old,new);self.assertIn('var anchor = placed[picture.after] || paras[picture.after - 1];',new);self.assertIn('var n=Number(item.after);',new);self.assertNotIn('paperFigureAfterMap',new)
  self.assertIn("readText = safeRead ?",new);self.assertIn("readLabel = safeRead ? '听安全提示' : '听阅读版';",new)
  start=old.index('  function rich(text, py, rare) {');end=old.index('\n  /*',start);oldrich=old[start:end];start=new.index('  function paperHan(ch)');end=new.index('\n  /*',start);newrich=new[start:end]
  script="function esc(x){return String(x)}; var prior=(function(){"+oldrich+";return rich;})(); var now=(function(){"+newrich+";return rich;})(); var assert=require('assert'); assert.strictEqual(prior('甲、乙䶄!','jiǎ yǐ píng'),now('甲、乙䶄!','jiǎ yǐ píng'));assert.strictEqual(now('𩽾𩾌甲','ān kāng jiǎ'),'<ruby>𩽾<rt>ān</rt></ruby><wbr><ruby>𩾌<rt>kāng</rt></ruby><wbr><ruby>甲<rt>jiǎ</rt></ruby><wbr>');assert.strictEqual(now('𩽾𩾌甲',null),'𩽾𩾌甲');"
  subprocess.run(['node','-e',script],check=True)
if __name__=='__main__':unittest.main()
