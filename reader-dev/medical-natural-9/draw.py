import base as b
from base import *
def init(*a):
 b.H(*a);globals()['im']=b.im;globals()['d']=b.d
def T(title,sub,foot,left,right):
 init(title,sub,foot);zone(64,220,765,960,left);zone(787,220,1536,960,right)
def poly(points,fill,edge=None,w=3):
 d.polygon(points,fill=fill)
 if edge:line(points+[points[0]],edge,w)
def B(p,q,r,s):return Bezier(p,q,r,s)
def curved(points,col,w=7):line(points,col,w)
def eye(cx,cy,shift=0,r=1):
 x=lambda n:cx+round(n*r);y=lambda n:cy+round(n*r)
 p=B((x(-122),y(0)),(x(-65),y(-76)),(x(65),y(-76)),(x(122),y(0)))+B((x(122),y(0)),(x(65),y(66)),(x(-65),y(66)),(x(-122),y(0)))
 poly(p,'#fffaf3','#54685d',5)
 ell(x(shift),cy,round(40*r),round(40*r),'#6a9791','#456e6b',3)
 ell(x(shift),cy,round(18*r),round(18*r),'#223d40')
 ell(x(shift+11),y(-13),round(7*r),round(7*r),'white')
def brain(cx,cy,s=1):
 # continuous softly curved stylized brain, color represents one organ, not mapped centers.
 xx=lambda a:cx+int(s*a); yy=lambda a:cy+int(s*a)
 def C(a,b,c,d):return B((xx(a[0]),yy(a[1])),(xx(b[0]),yy(b[1])),(xx(c[0]),yy(c[1])),(xx(d[0]),yy(d[1])))
 pts=C((-154,34),(-183,-22),(-125,-104),(-69,-108))+C((-69,-108),(-18,-122),(56,-115),(111,-71))+C((111,-71),(166,-42),(177,22),(134,64))+C((134,64),(111,85),(78,92),(45,84))+C((45,84),(17,107),(-11,111),(-38,96))+C((-38,96),(-97,99),(-143,76),(-154,34))
 rr((xx(15),yy(69),xx(59),yy(130)),'#bd9180',15)
 poly(pts,'#d3a496','#93675d',4)
 # smoothly varied gyri without identifying precise brain regions
 for p0,p1,p2,p3 in [
 ((-129,-28),(-96,-73),(-75,-44),(-56,-71)),
 ((-68,-87),(-30,-38),(-4,-82),(27,-58)),
 ((38,-83),(94,-80),(111,-42),(95,-17)),
 ((-125,12),(-97,-13),(-53,13),(-64,45)),
 ((-43,-8),(-3,-34),(28,-15),(43,20)),
 ((64,-15),(105,-36),(124,14),(103,35)),
 ((-25,54),(3,47),(11,75),(44,61)),
 ((57,51),(83,41),(104,69),(124,48))]:
  curved(C(p0,p1,p2,p3),'#a8796c',5)
  # subtle gently graded visible lobe highlighting
  curved(C(p0,p1,p2,p3),'#b98b7c',2)
def skinbase(x,y,X,Y,phase=0):
 # continuous simplified layered skin with gentle surface ridges
 xs=range(x,X+1);surf=[(i,y+int(12*math.sin((i-x)/27+phase))) for i in xs]
 poly(surf+[(X,y+91),(x,y+91)],'#f0c0ac','#a97867',2)
 d.rectangle((x,y+91,X,Y),fill='#efdeca');line([(x,y+91),(X,y+91)],'#c49378',3)
 return surf
def r048():
 T('指纹为什么从小就各不相同？','胎儿时期的表皮隆起会逐步形成，局部发育差异使纹理不同','匿名皮肤纹理生长的概念，不是真实个人指纹；不涉及辨认、鉴定或技术。','皮肤表面的纹理如何生长','局部差异使纹理形状不同')
 # longitudinal conceptual skin section, raised ridge topology
 x=120;X=708;y=510;Y=760
 surf=[(i,y-27*(.5+.5*math.cos((i-x)/44*2*math.pi))) for i in range(x,X+1)]
 deep=[(i,y+93-10*math.cos((i-x)/44*2*math.pi)) for i in range(x,X+1)]
 poly(surf+list(reversed(deep)),'#e9b49d','#a57564',3)
 poly(deep+[(X,Y),(x,Y)],'#f1e3cf','#c7a88b',3)
 for j in range(13):
  for k in range(3):
   ell(x+23+j*43+(k%2)*7,y+25+k*21,5,5,'#bd806c')
 txt(414,375,'发育中的表皮',35,INK,'mt',True)
 for xx in (252,428,604):arrow((xx,535),(xx,478),ORANGE,5,15)
 txt(414,802,'表皮局部隆起形成皮肤嵴',30,INK,'mt',True)
 txt(414,857,'发育信号与局部生长条件共同影响形状',26,MID,'mt')
 # anonymous broad patterned surfaces, only representative segments, not complete fingerprints
 for iy,yy in enumerate((346,642)):
  rr((830,yy,1493,yy+215),'#f3dfcb',20,'#dab9a4')
  for i in range(8):
   y0=yy+24+i*23
   pts=[(x,y0+int((13 if iy==0 else 24)*math.sin((x-860)/(74 if iy==0 else 100)+i*.25))) for x in range(857,1467)]
   line(pts,'#976b56',5)
  txt(1160,yy+232,'不同局部发育的一种可能纹理' if iy==0 else '另一种局部纹理（匿名）',27,MID,'mt')
 txt(1160,918,'微小的差异逐步累积，形成多样纹理',27,INK,'mt',True);S(48)
def r067():
 T('为什么痒觉有时会引起笑？','触觉与大脑的感觉、情绪和动作网络共同参与','一般皮肤触觉与大脑反应示意；笑不一定表示开心或同意，反应因人而异。','皮肤感受触觉','大脑处理并出现动作反应')
 skinbase(113,500,710,810)
 # sparse skin receptors / sensory nerve branching
 for j,x in enumerate((210,400,590)):
  ell(x,635,24,18,'#e1c081','#a77748',4)
  yy=704+j*32
  line(B((x,650),(x,yy-12),(x+25,yy),(x+42,yy))+[(690,yy)],ORANGE,6)
 for x in (175,290,405,520,635):
  arrow((x,412),(x,480),'#6f9fab',5,16)
 txt(414,358,'皮肤感受到轻微接触的变化',29,INK,'mt',True)
 txt(414,850,'感觉神经把触觉信息送往大脑',30,INK,'mt',True)
 txt(414,902,'示意神经末梢，不指具体触发部位',25,MID,'mt')
 brain(1160,470,1.28)
 # flow boxes
 pill(844,660,1007,722,'触觉信息',z=26);pill(1061,660,1261,722,'大脑多个网络',z=26);pill(1314,660,1476,722,'笑的动作',z=26)
 arrow((1007,691),(1058,691),TEAL,5,17);arrow((1261,691),(1311,691),TEAL,5,17)
 txt(1160,775,'感觉、情绪与运动调节共同参与',31,INK,'mt',True)
 txt(1160,847,'有时会出现不由自主的笑',29,MID,'mt')
 txt(1160,900,'但笑不一定代表愉快',30,ORANGE,'mt',True);S(67)
def r073():
 T('为什么大笑时有时会流泪？','强烈情绪可能伴随泪腺分泌增加，泪液也可能溢出眼睑','情绪性泪液与自然排流关系的定性示意；大笑并非一定流泪，非测量或操作。','强烈情绪可能伴随泪液','泪液增多与自然排流')
 # close view of a laughing eye with continuous tear track on adjacent cheek.
 cheek=B((154,409),(207,327),(488,323),(649,417))+B((649,417),(737,544),(689,728),(517,785))+B((517,785),(354,829),(177,729),(154,409))
 poly(cheek,'#e7bda5','#b5927e',3)
 # gently curved eyelid, skin warmly shaded; no identifiable person.
 curved(B((215,532),(332,426),(480,434),(584,525)),'#70594d',7)
 curved(B((215,532),(350,584),(478,584),(584,525)),'#825f50',8)
 curved(B((236,558),(338,609),(463,599),(548,551)),'#c28e7c',4)
 curved(B((245,413),(347,381),(466,393),(552,420)),'#8b6b5d',9)
 # pooled tear on lower lid, track remains connected as it flows down cheek
 curved(B((243,548),(337,574),(471,574),(552,547)),'#6d9aa5',6)
 curved(B((515,557),(527,615),(503,655),(520,714)),'#75acb9',10)
 drop(519,722,20,'#75acb9')
 txt(414,841,'强烈情绪有时伴随泪腺分泌增加',28,INK,'mt',True)
 txt(414,900,'不代表每个人大笑都流泪',26,MID,'mt')
 # qualitative secretion vs drainage. same drainage, larger secretion may overflow
 for i,y in enumerate((340,630)):
  rr((832,y,1488,y+230),'#e7efeb',20)
  txt(1160,y+15,'一般情况下' if i==0 else '分泌有时增加的情况',29,INK,'mt',True)
  # continuous tear film container as abstract balance, not human structure
  rr((923,y+83,1357,y+180),'#fcfcf4',18,'#9ebcb7',3)
  d.rectangle((926,y+142 if not i else y+84,1354,y+177),fill='#9ec9d1')
  arrow((1010,y+45),(1010,y+110),BLUE,6 if not i else 12,18)
  arrow((1357,y+157),(1453,y+157),TEAL,7,18)
  if i:
   curved(B((948,y+86),(901,y+78),(897,y+130),(892,y+157)),'#619caf',11);drop(892,y+170,15,'#619caf')
  txt(861,y+205,'泪液',24,BLUE);txt(1403,y+205,'自然排流',24,TEAL,'mt')
 txt(1160,916,'当泪液超过排流能力，可能溢到眼外',28,INK,'mt',True);S(73)
def r076():
 T('为什么两只眼球能协调运动？','脑的运动控制信号协调眼外肌，共同调整眼球朝向','眼球朝向概念非实际肌肉、神经路径或训练；面对远处同向、近处可会聚。','同向看向一侧','看近处时两眼可以向内会聚')
 for i,(cx,shift) in enumerate([(414,42),(1160,0)]):
  brain(cx,423,.76)
  txt(cx,555,'脑协调两眼的运动',30,INK,'mt',True)
  arrow((cx-35,605),(cx-143,650),TEAL,5,16);arrow((cx+35,605),(cx+143,650),TEAL,5,16)
  if i==0:
   eye(cx-148,723,42,.89);eye(cx+148,723,42,.89)
   arrow((cx-172,819),(cx-96,819),ORANGE,5,17);arrow((cx+123,819),(cx+199,819),ORANGE,5,17)
   txt(cx,880,'两个眼球转向同一侧',28,INK,'mt',True)
  else:
   eye(cx-148,723,42,.89);eye(cx+148,723,-42,.89)
   arrow((cx-190,819),(cx-110,819),ORANGE,5,17);arrow((cx+190,819),(cx+110,819),ORANGE,5,17)
   txt(cx,880,'两个眼球向鼻侧转动',28,INK,'mt',True)
 S(76)
def r083():
 init('眼角的小孔有什么作用？','泪腺产生泪液，眼表泪液可通过鼻侧的两个泪点自然排走','简化正常泪液通路，鼻侧上下泪点在眼睑边缘；非诊断、触碰、检查或操作指导。')
 zone(64,220,1536,960,'眼表泪液的自然流动（以一只眼为例）')
 # central eye with anatomy, enlarged nasal corner right
 xx=620;yy=590
 # outer upper lacrimal gland
 gland=[(185,364),(232,342),(290,363),(314,408),(285,452),(231,459),(184,428)]
 poly(gland,'#e0b485','#a47e58',4)
 for px,py in [(218,383),(265,391),(241,424)]:ell(px,py,20,16,'#e8c695','#b28b64',2)
 # broad eye
 ep=B((300,588),(450,425),(755,425),(935,588))+B((935,588),(755,742),(450,742),(300,588))
 poly(ep,'#fffefa','#7b655a',6)
 ell(620,588,95,95,'#81b2a7','#517b72',4);ell(620,588,38,38,'#314d49');ell(648,551,17,17,'white')
 # gland secretions along superior lid into ocular surface
 patharrow(B((255,451),(280,485),(332,499),(379,521)),BLUE,7,20)
 patharrow(B((367,524),(510,474),(756,493),(892,571)),BLUE,6,18)
 patharrow(B((370,640),(525,695),(752,684),(891,607)),BLUE,6,18)
 # two puncta at medial lid margins and canals join at lacrimal sac
 for p in [(893,566),(893,611)]:ell(*p,10,10,'#2b6e87','#fdfdf9',2)
 line(B((893,566),(938,543),(966,575),(1000,593)),BLUE,8)
 line(B((893,611),(944,636),(966,615),(1000,593)),BLUE,8)
 rr((990,563,1038,671),'#b9d3d8',18,'#467e8b',4)
 patharrow(B((1014,668),(1016,748),(1041,818),(1112,838)),BLUE,9,22)
 # nose indicated simply outlined not invasive anatomical image
 curved(B((1403,417),(1400,540),(1444,681),(1480,749)),'#b49886',5)
 curved(B((1480,749),(1500,774),(1461,798),(1436,795)),'#b49886',5)
 # labels anchored in whitespace
 txt(190,322,'泪腺',31,INK,'mt',True)
 txt(618,386,'泪液铺在眼表',29,BLUE,'mt',True)
 txt(1055,453,'鼻侧（内眼角）',29,INK,'mt',True)
 line([(1071,489),(1011,527),(902,558)],MID,3)
 txt(1222,548,'上下两个泪点',30,INK,'mt',True);line([(1116,572),(1064,535),(903,566)],MID,3);line([(1116,579),(1071,627),(903,611)],MID,3)
 txt(1222,656,'泪囊',27,INK,'mt');line([(1176,674),(1042,642)],MID,3)
 txt(1231,840,'泪液流向鼻腔',30,BLUE,'mt',True)
 txt(789,922,'泪点是自然排流通路的入口，不是产生泪液的地方',30,INK,'mt',True);S(83)

def r085():
 T('耳朵为什么能听见声音？','空气的振动经过鼓膜与听小骨，引起耳蜗内的液体和感觉细胞变化','左为普通听觉通路简图；右为真实小鼠耳蜗荧光，非人耳或实际听觉活动，不作诊疗。','声音怎样传到耳蜗','真实耳蜗感觉细胞研究')
 # auricle profile and auditory canal anatomical cross section
 p1=B((170,565),(79,440),(128,361),(211,373))+B((211,373),(322,388),(318,510),(256,551))+B((256,551),(287,610),(240,689),(183,650))+B((183,650),(134,619),(174,596),(170,565))
 poly(p1,'#e6bda5','#a17664',4)
 curved(B((201,415),(260,439),(229,493),(190,500)),'#b18470',8)
 rr((222,511,433,570),'#eacdb7',18,'#a77b65',3)
 rr((230,525,425,557),'#fff7e7',12)
 line([(433,499),(452,580)],'#447f87',12)
 # middle ear cavity, drum and cochlea drawn first, then connected ossicles.
 rr((438,430,615,622),'#f6e3cc',23,'#c5a98a',3)
 line([(426,499),(448,580)],'#447f87',9)
 ell(638,542,80,83,'#c1d5cd','#5e938c',4)
 pts=[]
 for j in range(270):
  th=j/269*math.pi*3.7;r=66*(1-j/310);pts.append((638+r*math.cos(th),542+r*math.sin(th)))
 curved(pts,TEAL,8)
 # Each ossicle shares a visible contact point with its neighbor; stapes meets conceptual oval window.
 line([(437,539),(477,484),(508,474)],'#986e4c',11);ell(508,474,17,13,'#d8b683','#986e4c',3)
 line([(508,474),(543,507),(558,534)],'#986e4c',11);ell(543,507,14,16,'#d8b683','#986e4c',3)
 rr((564,520,582,550),'#a9c8cb',4,'#4f8b91',2)
 line([(558,534),(573,523),(573,545),(558,534)],'#986e4c',7)
 patharrow(B((662,612),(683,635),(696,648),(713,685)),ORANGE,8,19)
 for y in (505,539,573):arrow((85,y),(153,y),BLUE,5,15)
 # separate text labels in open rows, thin precise leaders
 txt(176,341,'外耳',28,INK,'mt',True);txt(333,645,'外耳道',27,INK,'mt');line([(333,637),(333,572)],MID,3)
 txt(410,370,'鼓膜',28,INK,'mt',True);line([(410,414),(441,497)],MID,3)
 txt(540,360,'三块听小骨',27,INK,'mt',True);line([(540,411),(519,456)],MID,3)
 txt(632,403,'耳蜗',28,INK,'mt',True);line([(645,442),(650,458)],MID,3)
 txt(594,706,'神经信号（概念）',24,ORANGE,'mt',True)
 pill(117,790,711,859,'声波 → 鼓膜与听小骨 → 耳蜗',z=27)
 txt(414,903,'感觉细胞将振动变化转成神经信号',26,INK,'mt',True)
 photo('asset-085-cochlea.jpg',(890,330,1430,830))
 txt(1160,848,'真实小鼠耳蜗荧光影像',28,INK,'mt',True)
 txt(1160,901,'绿色是荧光显示，不是自然颜色',24,MID,'mt')
 S(85)
def r088():
 T('鼻子为什么能识别气味？','空气中的气味分子与嗅觉感受细胞相互作用，大脑处理这些信号','鼻内感受结构为普通概念；真研究影像是小鼠嗅觉神经元，不是人鼻或实际感受活动。','鼻腔上部的嗅觉细胞','真实嗅觉组织显微影像')
 # sagittal outer nose and mouth profile, nasal cavity above palate
 body=B((301,330),(346,338),(407,382),(418,439))+B((418,439),(424,479),(326,540),(264,577))+B((264,577),(247,592),(252,620),(299,626))+B((299,626),(299,689),(342,716),(414,720))+B((414,720),(447,778),(523,805),(679,819))
 poly([(690,347)]+body+[(690,819)],'#ebc5ad','#a27b66',4)
 cav=B((290,602),(336,553),(410,513),(508,502))+B((508,502),(599,490),(645,540),(636,600))+B((636,600),(575,632),(440,634),(290,602))
 poly(cav,'#f7f1d7','#a17e63',4)
 # Open nostril connects exterior to the nasal cavity, no sealed skin wall.
 poly([(253,594),(292,585),(328,579),(334,611),(289,615),(254,617)],'#f7f1d7')
 line([(253,594),(292,585),(328,579)],'#a17e63',3);line([(254,617),(289,615),(334,611)],'#a17e63',3)
 # turbinates: soft broad curved shelves
 for dy in (0,32):
  curved(B((445,548+dy),(509,526+dy),(571,536+dy),(593,557+dy)),'#d7b79b',12)
 # olfactory epithelium high region
 curved(B((471,506),(510,487),(560,484),(595,513)),TEAL,13)
 # olfactory bulb and connection
 ell(544,455,51,20,'#c7d7c4','#659c91',3)
 for qx in (516,540,565):
  line([(qx,486),(qx,467)],TEAL,4)
 arrow((590,455),(668,422),TEAL,8,20)
 # odor molecules inside cavity
 for px,py in [(273,605),(311,594),(348,584),(388,573),(408,550),(444,527),(479,516)]:ell(px,py,9,9,GOLD,'#b08a56',2)
 patharrow(B((260,607),(359,598),(403,559),(468,523)),ORANGE,5,16)
 txt(163,410,'气味分子',28,ORANGE,'mt',True);line([(200,450),(270,597)],ORANGE,3)
 txt(517,344,'嗅球及传脑信号',30,TEAL,'mt',True);line([(542,387),(545,434)],TEAL,3)
 txt(415,853,'嗅觉神经元位于鼻腔上部',30,INK,'mt',True)
 txt(415,904,'不同气味会形成不同的感受组合',26,MID,'mt')
 # photo native less than 590x600, scale only down
 photo('asset-088-olfactory.jpg',(900,328,1430,858))
 txt(1160,877,'真实小鼠嗅觉神经元荧光图',27,INK,'mt',True)
 txt(1160,919,'原作者标注保留，非自然色或反应记录',24,MID,'mt')
 S(88)
def r092():
 T('舌头为什么能分辨味道？','味蕾内的味觉细胞感受食物中的物质，信号经神经传给大脑','左真实小鼠舌组织染色，非人舌或活动；右是味蕾概念。不存在固定的舌尖、舌根味区地图。','真实舌部味觉组织','味蕾如何感受味道？')
 photo('asset-092-tastebuds.jpg',(130,321,700,740))
 txt(414,758,'真实小鼠舌组织显微染色',28,INK,'mt',True)
 for i,(lab,col) in enumerate([('甜','#efc08b'),('酸','#d6d79a'),('咸','#b2ced7'),('苦','#c9b398'),('鲜','#d5c2d9')]):
  x=105+i*126;pill(x,824,x+116,885,lab,col,28)
 txt(414,914,'至少五种基本味觉',25,MID,'mt')
 # epithelium and bud embedded in skin wall, oral cavity above
 d.rectangle((837,435,1484,788),fill='#e9c5ad');d.rectangle((837,435,1484,478),fill='#e5a991')
 txt(1160,335,'口腔中的物质接触味孔',29,INK,'mt',True)
 for x,y in [(1055,380),(1118,390),(1160,388),(1202,390),(1265,380)]:ell(x,y,10,10,GOLD,'#a47b50',2)
 arrow((1160,407),(1160,432),ORANGE,5,16)
 # bud tapered from pore top to base, green-blue cluster
 bud=B((1150,435),(1035,470),(1026,686),(1160,716))+B((1160,716),(1294,686),(1285,470),(1170,435))
 poly(bud,'#dbe5cf','#799f92',4)
 # arranged elongated sensory cells and nuclei
 for i in range(-2,3):
  cx=1160+i*30
  p=B((1160+i*3,454),(cx-23,515),(cx-20,668),(1160+i*10,704))+B((1160+i*10,704),(cx+20,668),(cx+23,515),(1160+i*3,454))
  poly(p,'#9dbfb0' if i%2 else '#c9d5ad','#709687',3);ell(cx,588,7,13,'#617b70')
 # true pore at tip / cilia
 line([(1150,435),(1170,435)],'white',10)
 for x in (1155,1160,1165):line([(x,447),(x,427)],TEAL,3)
 for dx in (-45,0,45):line(B((1160+dx,699),(1160+dx,749),(1170,768),(1160,796)),ORANGE,5)
 patharrow([(1160,796),(1160,834),(1248,859)],ORANGE,7,18)
 txt(1310,491,'味孔',26,INK,'mt',True);line([(1275,486),(1174,436)],MID,3)
 txt(1346,625,'味觉细胞',27,INK,'mt',True);line([(1300,650),(1216,631)],MID,3)
 txt(1294,875,'感觉神经信号',25,ORANGE,'mt',True)
 txt(1160,921,'味觉细胞位于味蕾内，味蕾分布在舌面等多处',24,INK,'mt',True)
 S(92)
def follicle_panel(x,y,X,Y,contract=False):
 # top dermal surface; skin protrudes at hair entry after contraction
 hx=(x+X)//2+68
 surf=[(j,y+( -int(29*math.exp(-((j-hx)/60)**2)) if contract else 0)) for j in range(x,X+1)]
 poly(surf+[(X,y+67),(x,y+67)],'#e6b39c','#a67c69',2)
 d.rectangle((x,y+67,X,Y),fill='#eedbc2')
 # hair follicle and shaft continuous, same pore
 root=(hx-38 if contract else hx-93,min(y+198,Y-29));entry=(hx,y-29 if contract else y)
 t=(hx+8 if contract else hx+95,y-78 if contract else y-58)
 p0=root;p1=(root[0]+4,root[1]-65);p2=(entry[0]-12,entry[1]+62);p3=entry
 fol=B(p0,p1,p2,p3)
 line(fol,'#a57a67',39);line(fol,'#e0b59e',26)
 ell(root[0],root[1],18,23,'#b17b66','#8d665a',3)
 line(fol,'#5d4b3e',10);line(B(entry,(entry[0]+10,entry[1]-23),(t[0]-8,t[1]+18),t),'#5d4b3e',10)
 # arrector attaches dermis to lateral upper/middle follicle
 start=(hx-122 if contract else hx-180,y+(36 if contract else 58))
 end=(hx-31 if contract else hx-69,min(y+45 if contract else y+109,Y-46))
 line([start,end],'#a25a43',19 if contract else 12);line([start,end],'#c67b62',10 if contract else 5)
 txt(x+25,y+101,'立毛肌',24,ORANGE,'lt',True)
 line([(x+106,y+119),start],ORANGE,3)
 txt(hx+65,min(y+150,Y-46),'毛囊',24,INK,'lt',True);line([(hx+61,min(y+165,Y-22)),(root[0]+34,min(y+153,Y-32))],MID,3)
def r135():
 T('受冷时皮肤为什么会起鸡皮疙瘩？','自主神经可使连着毛囊的立毛肌收缩，牵拉毛囊和附近皮肤','真实手臂皮肤立毛外观，与普通毛囊剖面概念并列；冷或情绪有时引发立毛，不提供诱发方法。','真实皮肤立毛外观','毛囊与立毛肌的两种状态')
 photo('asset-135-goosebumps.jpg',(105,321,724,864))
 txt(414,884,'皮肤上的自然小隆起和立起毛发',28,INK,'mt',True)
 txt(1160,330,'立毛肌较放松',29,INK,'mt',True)
 follicle_panel(830,430,1488,653,False)
 txt(1160,665,'立毛肌收缩，牵拉毛囊',29,INK,'mt',True)
 follicle_panel(830,812,1488,948,True)
 # lower section depth must fit in zone; clip lower margin visually with footer? compact coordinates
 S(135)
if __name__=='__main__':
 import sys
 for n in map(int,sys.argv[1:]):globals()[f'r{n:03}']()
