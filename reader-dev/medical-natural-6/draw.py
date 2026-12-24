import base as b
from base import *
def init(*a):
 b.H(*a);globals()['im']=b.im;globals()['d']=b.d
def T(title,sub,foot,left,right):
 init(title,sub,foot);zone(64,220,765,960,left);zone(787,220,1536,960,right)
def poly(pts,fill,edge=None,w=3):
 d.polygon(pts,fill=fill)
 if edge:line(pts+[pts[0]],edge,w)
def B(p,q,r,s):return Bezier(p,q,r,s)
def S(vol,n):
 f=P/f'medicine{vol}-{n:03}.png';im.save(f,optimize=True);im.resize((390,273),Image.Resampling.LANCZOS).save(P/f'medicine{vol}-{n:03}-390.png');print(vol,n,hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
def r090():
 T('鼻尖和耳朵为什么常容易感到冷？','外露表面会与周围较冷空气交换热量，局部血流也会影响供热','正常散热和血流调节的概念，不是脸部实测温度；各部位温度因人及环境而异。','突出而外露的身体部位','皮肤表面热量与血流')
 # smoothly traced anatomical profile with actual ear and nose attached
 head=B((319,355),(431,284),(632,342),(668,490))+B((668,490),(713,639),(594,725),(574,783))+B((574,783),(554,830),(575,869),(638,900))+[(351,900)]+B((351,900),(388,833),(389,782),(375,744))+B((375,744),(310,733),(289,715),(280,680))+B((280,680),(253,663),(240,662),(254,631))+B((254,631),(221,625),(214,610),(232,592))+B((232,592),(202,565),(231,533),(261,502))+B((261,502),(262,454),(281,402),(319,355))
 poly(head,'#ead0b4','#a78368',4)
 # natural cartilage ear - anatomically continuous and curved
 e=B((513,510),(564,478),(603,507),(594,569))+B((594,569),(587,634),(547,655),(533,610))+B((533,610),(507,575),(504,541),(513,510))
 poly(e,'#ddb095','#ac8169',4);cur=B((533,532),(569,512),(577,539),(553,563));line(cur,'#b98a72',6)
 line(B((532,570),(561,570),(549,598),(547,612)),'#b98a72',5)
 # closed eye and nose profile clearly
 line(B((284,485),(316,468),(351,474),(375,485)),'#715c4f',5)
 line(B((293,503),(327,508),(344,506),(362,500)),'#705c4e',4)
 line(B((244,595),(262,582),(283,581),(291,597)),'#b58a71',5)
 line(B((253,632),(283,630),(302,631),(315,638)),'#987260',4)
 # outward heat arrows originate at actual outer surface; not contact actions
 for a,q in [((225,573),(120,551)),((232,594),(131,630)),((593,515),(699,444)),((597,560),(712,555)),((580,620),(688,674))]:arrow(a,q,ORANGE,7,20)
 txt(129,483,'鼻尖',29,INK,'mt',True);line([(147,519),(223,566)],MID,3)
 txt(607,325,'耳廓',29,INK,'mt',True);line([(601,365),(580,506)],MID,3)
 txt(414,914,'面积较突出、常直接暴露于空气',27,INK,'mt',True)
 # generic skin cross sections same area, cold-induced skin blood flow reduction
 for i,y in enumerate([350,660]):
  rr((827,y,1496,y+237),'#ecf1ec',18)
  txt(1160,y+13,'皮肤有持续血流携带体内热量' if not i else '较冷环境下局部血流可能减少',27,INK,'mt',True)
  # skin block with outer boundary and compliant vessel
  d.rectangle((855,y+70,1468,y+150),fill='#eac2aa');d.rectangle((855,y+150,1468,y+201),fill='#f0debd')
  for xx in (1000,1160,1320):arrow((xx,y+75),(xx,y+(52 if not i else 63)),ORANGE,5,13 if not i else 8)
  cy=y+173
  rr((930,cy-13 if not i else cy-5,1380,cy+13 if not i else cy+5),'#aa6457',12 if not i else 5)
  arrow((945,cy),(1358,cy), '#f4dfc8',7 if not i else 3,14 if not i else 8)
  txt(1160,y+211,'较多热量随血流到达表层' if not i else '传到体表的热量可能减少',25,MID,'mt')
 txt(1160,924,'散热与供热共同影响局部皮温',28,INK,'mt',True);S(1,90)
def r094():
 T('为什么长时间说话后声音有时会变沙哑？','声带发音时反复振动，持续用声可能使振动状态发生变化','声带振动及声波形态仅定性概念，不是声学测量、喉部检查或发声训练。','喉内两片声带振动发声','声音的振动规律有时会变')
 # two anatomical simplified superior views of opposing vocal folds, with posterior opening indicated.
 for j,(yy,lab) in enumerate([(350,'声带较分开'),(640,'声带较靠近')]):
  rr((125,yy,704,yy+228),'#eedbc9',23,'#cba98c',3)
  # laryngeal section outline and muscle tissue
  ell(414,yy+119,184,91,'#d49680','#a36e5d',4)
  ell(414,yy+119,125,75,'#465e5e')
  inner=60 if not j else 13
  # paired smooth folds, their inner edges form the central slit
  pL=B((414,yy+45),(350,yy+67),(319,yy+85),(331,yy+162))+B((331,yy+162),(357,yy+169),(386,yy+181),(414-inner,yy+190))+B((414-inner,yy+190),(414-inner,yy+145),(414-inner,yy+83),(414,yy+45))
  pR=[(828-x,y) for x,y in pL]
  poly(pL,'#f5e4d6','#b58d79',3);poly(pR,'#f5e4d6','#b58d79',3)
  txt(414,yy-25,lab,27,INK,'mt',True)
  # arrows at left margin represent alternating tissue movement concept, not technique
  if j==0:
   arrow((278,yy+112),(231,yy+112),TEAL,5,15);arrow((550,yy+112),(597,yy+112),TEAL,5,15)
  else:
   arrow((231,yy+112),(278,yy+112),TEAL,5,15);arrow((597,yy+112),(550,yy+112),TEAL,5,15)
 txt(412,916,'气流使两片声带重复振动而发声',27,INK,'mt',True)
 for j,y in enumerate([350,650]):
  rr((832,y,1488,y+233),'#e7eeeb',20)
  txt(1160,y+12,'较规则的振动示例' if not j else '振动状态有所改变的示例',30,INK,'mt',True)
  cy=y+118;x0=864;X=1455
  line([(x0,cy),(X,cy)],'#9bb0a8',2)
  pts=[]
  for x in range(x0,X+1):
   t=(x-x0)/88*2*math.pi
   y0=cy+(47*math.sin(t) if not j else (31+16*math.sin(t*.23))*math.sin(t+0.4*math.sin(t*.8))+9*math.sin(2.9*t))
   pts.append((x,round(y0)))
  line(pts,TEAL if not j else ORANGE,7)
  arrow((x0,y+187),(X,y+187),MID,4,15)
  txt(1160,y+195,'同样时间范围，非实际声音波形',24,MID,'mt')
 txt(1160,920,'持续发声后的瞬时状态因人而异',27,INK,'mt',True);S(1,94)
def r108():
 T('饱腹后为什么同样的食物有时不那么诱人？','饱腹状态及食物感受会共同影响大脑对食物的愉悦感','照片是同一食物外观；愉悦与味道强弱是不同概念，图非进食实验、评价数据或饮食建议。','同一种食物，感受可能不同','感觉与奖赏并不是一回事')
 # true neutral food example; use already licensed original photo, no new download
 photo('../1723/asset-014-congee.jpg',(125,330,705,690))
 txt(414,726,'同一真实食物外观',30,INK,'mt',True)
 pill(116,802,704,870,'食物本身没有因此改变',z=26)
 txt(414,920,'照片不表示实际个人喜好',25,MID,'mt')
 # qualitative two pathways and same taste stimulus
 pill(836,330,1128,407,'食物的感觉信息','#dbe7de',28)
 pill(1190,330,1490,407,'身体的饱腹状态','#e8dcc4',28)
 arrow((984,407),(1132,484),TEAL,6,19);arrow((1340,407),(1196,484),ORANGE,6,19)
 pill(986,489,1336,563,'大脑的综合感受','#d9e9e5',31)
 for j,yy in enumerate([605,767]):
  txt(865,yy+5,'一种较饿的情况' if not j else '一种已饱的情况',27,INK,'lt',True)
  d.rounded_rectangle((871,yy+49,1452,yy+100),radius=18,fill='#e1ebe5')
  d.rounded_rectangle((871,yy+49,871+(492 if j==0 else 233),yy+100),radius=18,fill=TEAL if not j else '#92b4ae')
  txt(1160,yy+110,'可能觉得更诱人' if not j else '可能愉悦感较低',25,MID,'mt')
 txt(1160,918,'仅示意愉悦感变化，不代表味觉强度',27,INK,'mt',True);S(1,108)

def hairfol(x0,y0,cx,depth,stage,haircolor='#544d3c',pigment=None):
 # center of follicle is a smooth vertical slightly curved tube with lower bulb.
 root=(cx-14,y0+depth);top=(cx,y0)
 path=B(root,(cx-25,y0+depth*.65),(cx-6,y0+depth*.33),top)
 line(path,'#a47b67',40);line(path,'#ebbeaa',27)
 if stage==0:ell(root[0],root[1],24,29,'#bf8b72','#9b715e',3)
 elif stage==1:ell(root[0],root[1],18,19,'#c29b84','#9b715e',3)
 else:ell(root[0],root[1],13,14,'#dfc2aa','#a78a76',3)
 # retained hair shaft, follicle shortened in later phases
 line(path,haircolor,9)
 if stage==2:
  ell(root[0],root[1]-8,9,9,haircolor)
 # hair shaft leaves skin surface without manipulation
 curved=B((cx,y0),(cx+10,y0-34),(cx+7,y0-56),(cx+14,y0-78))
 line(curved,haircolor,9)
 if pigment is not None:
  for dx,dy in [(-10,-15),(8,-16),(-13,1),(11,3),(-5,14),(7,15)]:
   ell(root[0]+dx,root[1]+dy,4,4,pigment)
 return root
def r059():
 T('为什么正常头发也会自然脱落？','毛囊会经历生长、退行和休止等阶段，各根头发不同步更新','真图是人毛囊组织切面，并非同根毛发的连续观察；右是一般生长周期概念，不是诊断或处理。','真实人毛囊组织','同一毛囊的不同周期阶段')
 photo('asset-059-follicle.jpg',(99,345,730,810))
 txt(414,828,'真实人毛囊组织显微图',30,INK,'mt',True)
 txt(414,893,'不据此判断具体周期阶段',27,MID,'mt')
 # one continuous aligned biological time sequence
 d.rounded_rectangle((830,505,1490,829),radius=16,fill='#ecdcc4')
 d.rectangle((830,505,1490,563),fill='#ecc0a7')
 line([(830,505),(1490,505)],'#ad8671',4)
 for j,(cx,dep) in enumerate([(944,270),(1160,178),(1376,115)]):
  hairfol(830,505,cx,dep,j)
  txt(cx,383,['生长期','退行期','休止期'][j],29,INK,'mt',True)
  if j==0:arrow((cx+53,720),(cx+53,612),ORANGE,5,16)
  if j==2:arrow((cx+56,492),(cx+56,441),TEAL,5,16)
 for j,x in enumerate([1055,1270]):arrow((x-23,407),(x+23,407),TEAL,5,14)
 txt(944,844,'毛干生长',25,MID,'mt')
 txt(1160,844,'毛囊缩短',25,MID,'mt')
 txt(1376,844,'旧毛可自然脱落',24,MID,'mt')
 txt(1160,908,'毛囊可进入新一轮生长，周期不同步',28,INK,'mt',True)
 S(1,59)
def hexcell(cx,cy,rx,ry,fill,edge='#d2a78d'):
 pts=[(round(cx+rx*math.cos(math.pi*2*k/6)),round(cy+ry*math.sin(math.pi*2*k/6))) for k in range(6)]
 poly(pts,fill,edge,2)
def epidermis(x,y,X,Y,extra=False):
 # cells of epidermis arise above shared basal layer; equal number of pigment cells shown.
 d.rectangle((x,y,X,Y),fill='#efc9aa')
 for j in range(3):
  for i in range(8):
   cx=x+42+i*74+(j%2)*0;cy=y+32+j*44
   hexcell(cx,cy,40,26,'#f1cfb4' if not(j==0 and extra and 3<=i<=5) else '#d6aa7b')
   ell(cx,cy+5,6,4,'#b58f7d')
 # pigment cells in basal layer, same number/placement
 for k,cx in enumerate((x+175,x+390)):
  ell(cx,y+144,16,10,'#916747')
  for dx,dy in [(-28,-35),(24,-37),(-6,-55)]:
   curved=B((cx,y+144),(cx+dx*.4,y+134),(cx+dx,y+144+dy),(cx+dx,y+144+dy))
   line(curved,'#916747',4)
 # melanin granules in nearby epidermal keratinocytes, not count/data
 for i,j in [(2,2),(5,1)]:
  cx=x+42+i*74;cy=y+32+j*44
  for dx,dy in [(-12,-7),(0,-10),(12,-7)]:ell(cx+dx,cy+dy,4,4,'#916747')
 if extra:
  for i in (3,4,5):
   cx=x+42+i*74;cy=y+32
   for dx,dy in [(-12,-7),(0,-12),(12,-7),(-9,10),(9,10)]:ell(cx+dx,cy+dy,5,5,'#916747')
 line([(x,y+160),(X,y+160)],'#b28a73',3)
def r136():
 T('为什么有些人皮肤上会有雀斑？','局部表皮细胞内黑色素较集中，遗传差异与自然日光相关','真实脸颊自然色素斑外观；右为普通表皮色素概念，不作斑点识别、诊断、美容或暴晒建议。','真实皮肤色素外观','表皮中色素分布的差异')
 photo('asset-136-freckles.jpg',(116,363,713,800))
 txt(414,834,'真实脸颊雀斑外观',29,INK,'mt',True)
 txt(414,895,'原生小照片仅作辅助，不放大',26,MID,'mt')
 for j,y in enumerate((345,650)):
  txt(1160,y+5,'分布相对均匀的一种情况' if not j else '局部色素较集中时',30,INK,'mt',True)
  epidermis(853,y+62,1468,y+222,bool(j))
  txt(1160,y+237,'相同数目的示意色素细胞（深棕）' if not j else '表皮角质细胞内局部黑色素较多',26,MID,'mt')
 txt(1160,922,'遗传倾向和自然日光可影响色素表现',26,INK,'mt',True);S(1,136)
def pigmentfol(cx,y,light=False):
 # color at growing hair bulb and new hair shaft only
 root=(cx,y+243);top=(cx,y)
 path=B(root,(cx-13,y+167),(cx-4,y+68),top)
 line(path,'#ac826b',65);line(path,'#f0c6b1',47)
 ell(root[0],root[1],39,41,'#c89379','#9f765f',3)
 # growing shaft visibly continuous with hair matrix
 c='#d8d5c8' if light else '#584235'
 line(path,c,25);line(B(top,(cx+3,y-35),(cx+5,y-77),(cx+8,y-120)),c,25)
 # pigment deposit in newly produced shaft and adjacent pigment cells at bulb
 for dx,dy in [(-19,-20),(18,-20),(-23,0),(20,1),(-10,20),(10,20)]:
  ell(cx+dx,root[1]+dy,5 if not light else 4,5 if not light else 4,'#79543c' if not light else '#b6a18e')
 # smooth pigment cells adjacent to shaft
 for px in (cx-19,cx+19):ell(px,root[1]-26,9,11,'#86644b' if not light else '#b7a291')
def r061():
 T('头发的颜色为什么有时会较早变浅？','新长毛干的黑色素可能减少，变化与个体和遗传差异相关','真照片仅为深浅发丝自然外观，不代表同一个毛囊的变化追踪或青少年个体原因，不作医学判断。','真实深浅发丝的自然外观','毛囊形成新毛干时的色素差别')
 photo('asset-061-grayhair.jpg',(101,330,727,840));txt(414,866,'自然深浅发丝并存的真实照片',28,INK,'mt',True)
 # matched follicle shape, pigment differs; same anatomy no progressive conversion arrow.
 d.rectangle((829,505,1490,839),fill='#ecdcc4');d.rectangle((829,505,1490,577),fill='#ecc0a7');line([(829,505),(1490,505)],'#ac846c',4)
 for j,cx in enumerate((993,1326)):
  txt(cx,336,'新毛干色素较多' if not j else '新毛干色素较少',29,INK,'mt',True)
  pigmentfol(cx,505,bool(j))
  txt(cx,837,'毛球区形成毛干色素',24,MID,'mt')
  txt(cx,875,'新毛干颜色较深' if not j else '新毛干颜色较浅',26,INK,'mt',True)
 txt(1160,916,'已经长出的毛干通常不会整根立即变色',24,INK,'mt',True);S(2,61)
if __name__=='__main__':
 import sys
 for n in map(int,sys.argv[1:]):globals()[f'r{n:03}']()
