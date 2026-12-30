"""Render Korean guide with macOS Core Text and Quartz."""
import ctypes as c, math, csv, os
from pathlib import Path
os.chdir(Path(__file__).parent)
P,D,I,L=c.c_void_p,c.c_double,c.c_int,c.c_long
class Rect(c.Structure):
    _fields_=[(n,D) for n in 'xywh']
libs=[c.CDLL(f'/System/Library/Frameworks/{k}.framework/{k}') for k in ('CoreFoundation','CoreGraphics','CoreText','ImageIO')]
def fn(name,ret,*args):
    f=next(getattr(lib,name) for lib in libs if hasattr(lib,name))
    f.restype=ret;f.argtypes=args
    return f
def string(t):return fn('CFStringCreateWithCString',P,P,c.c_char_p,I)(None,t.encode(),0x8000100)
def url(path):
    b=os.path.abspath(path).encode()
    return fn('CFURLCreateFromFileSystemRepresentation',P,P,c.c_char_p,L,I)(None,b,len(b),0)
def doc(path):return fn('CGPDFDocumentCreateWithURL',P,P)(url(path))
def get(d,n):return fn('CGPDFDocumentGetPage',P,P,L)(d,n)
def size(p):return fn('CGPDFPageGetBoxRect',Rect,P,I)(p,0)
def ctx(k,*types):return lambda *v:fn('CGContext'+k,None,P,*types)(C,*v)
def key(n):return P.in_dll(libs[2],n)
W,H=595,842
pdf='A2_RevC_Operation_KO.pdf'
C=fn('CGPDFContextCreateWithURL',P,P,P,P)(url(pdf),c.byref(Rect(0,0,W,H)),None)
def rgb(k):return [int(k[j:j+2],16)/255 for j in (0,2,4)]
ink='132E40'; teal='00766E'; orange='B64B1D'; gray='476273'; pale='EDF5F5'; white='FFFFFF'; blue='215DA0'
def fill(k):ctx('SetRGBFillColor',D,D,D,D)(*rgb(k),1)
def box(x,y,w,h,k=pale):fill(k);ctx('FillRect',Rect)(Rect(x,H-y-h,w,h))
def dot(x,y,k=teal,r=3):fill(k);ctx('FillEllipseInRect',Rect)(Rect(x-r,H-y-r,2*r,2*r))
def line(*ps,k=teal,w=1.6):
    ctx('SetRGBStrokeColor',D,D,D,D)(*rgb(k),1);ctx('SetLineWidth',D)(w)
    ctx('MoveToPoint',D,D)(ps[0],H-ps[1])
    for x,y in zip(ps[2::2],ps[3::2]):ctx('AddLineToPoint',D,D)(x,H-y)
    ctx('StrokePath')()
def arrow(x,y,u,v,k=teal):
    a=math.atan2(v-y,u-x)
    line(x,y,u,v,k=k)
    for b in [a-.5,a+.5]:line(u,v,u-7*math.cos(b),v-7*math.sin(b),k=k)
def text(x,y,t,s=12,k=ink,b=False,center=False,limit=None):
    font=fn('CTFontCreateWithName',P,P,D,P)(string('AppleSDGothicNeo-Bold' if b else 'AppleSDGothicNeo-Regular'),s,None)
    a=fn('CFDictionaryCreate',P,P,P,P,L,P,P)(None,(P*2)(key('kCTFontAttributeName'),key('kCTForegroundColorFromContextAttributeName')),(P*2)(font,P.in_dll(libs[0],'kCFBooleanTrue')),2,None,None)
    attr=fn('CFAttributedStringCreate',P,P,P,P)(None,string(t),a)
    l=fn('CTLineCreateWithAttributedString',P,P)(attr)
    width=fn('CTLineGetTypographicBounds',D,P,P,P,P)(l,None,None,None)
    if center:x-=width/2
    if x+width>W-38 or x<38 or (limit and width>limit):print('fit',round(x),round(width),t)
    fill(k);ctx('SetTextPosition',D,D)(x,H-y);fn('CTLineDraw',None,P,P)(l,C)
def mid(x,y,t,s=11,k=ink,b=True,limit=None):text(x,y,t,s,k,b,True,limit)
PAGES=17
def start(n,title,subtitle):
    ctx('BeginPage',P)(None)
    box(0,0,W,H,white);box(42,37,16,4,teal)
    text(66,43,'A2   /   REV C2    •      HEADPHONE AMPLIFIER',10,teal,True)
    text(510,43,f'{n:02}   /   {PAGES}',10,gray,True)
    text(42,94,title,26,ink,True);text(42,122,subtitle,13,gray)
    line(42,790,553,790,k='CAD8DF',w=.7)
    text(42,810,'A2   /   회로 동작 가이드     •     Rev C2  ·  RC 필터형 04  ·  Case 05P',10,gray)
    text(462,810,'설계 검토용 시제품',10,gray)
def end():ctx('EndPage')()
def section(y,title,*rows):
    text(42,y,title,16,teal,True)
    for j,row in enumerate(rows):text(42,y+25+j*20,row,12.4)
def note(y,title,*rows):
    box(42,y,511,48+19*len(rows),ink);text(57,y+25,title,13,'84E2CC',True)
    for i,row in enumerate(rows):text(57,y+47+i*19,row,11.6,white)
def node(x,y,w,t,sub,k=teal):
    box(x,y,w,53,k);mid(x+w/2,y+21,t,12,white,True,w-6);mid(x+w/2,y+40,sub,10.5,white,False,w-6)
def wave(x,y,width,amp,cycles=2,k=teal):
    line(x,y,x+width,y,k='A0B6BD',w=.8)
    line(*(v for i in range(161) for v in (x+i*width/160,y-amp*math.sin(2*math.pi*cycles*i/160))),k=k,w=2)
def table(y,widths,rows):
    for i,row in enumerate(rows):
        box(42,y+30*i,511,30,ink if not i else pale if i%2 else 'F6F9FA')
        x=42
        for w,t in zip(widths,row):
            mid(x+w/2,y+19+30*i,t,11.3,white if not i else ink,not i,w-5);x+=w
def cap(x,y):
    for u in (x-4,x+4):line(u,y-13,u,y+13,k=ink,w=2.5)
def resistor(x,y,t):
    box(x-23,y-8,46,16,white);line(x-23,y-8,x+23,y-8,x+23,y+8,x-23,y+8,x-23,y-8,k=ink)
    mid(x,y+4,t,10)
# Hand-drawn functional schematic. Repeated labels are common nets.
ctx('BeginPage',P)(c.byref(Rect(0,0,842,595)))
W,H=842,595
box(0,0,W,H,white)
box(42,30,16,4,teal)
text(66,36,'A2   /   REV C2    •      HEADPHONE AMPLIFIER',10,teal,True)
text(756,36,f'01   /   {PAGES}',10,gray,True)
text(42,78,'헤드폰 앰프 한 채널의 전체 회로',25,ink,True)
for x,k,t in [(528,teal,'음악 신호'),(630,blue,'피드백'),(719,orange,'전원·기준')]:
    line(x,73,x+18,73,k=k,w=2.5);text(x+25,77,t,10,k,True)
text(42,104,'왼쪽 J1에서 시작해 청록색 선을 따라가세요. 파란색 선은 Q1의 출력 전압을 U1으로 돌려보냅니다.',12,gray)
box(42,123,758,251,pale)
def ground(x,y):
    for i,r in enumerate([8,5,2]):line(x-r,y+3*i,x+r,y+3*i,k=gray,w=1.2)
def vr(x,y):
    box(x-5,y-11,10,22,white)
    line(x-5,y-11,x+5,y-11,x+5,y+11,x-5,y+11,x-5,y-11,k=ink,w=1.3)
def vc(x,y):
    box(x-2,y-3,4,6,pale)
    for dy in [-3,3]:line(x-9,y+dy,x+9,y+dy,k=ink,w=1.8)
def pin(x,y,k=teal):
    dot(x,y,k,4);dot(x,y,white,2.2)
for x,t in [(56,'입력과 볼륨   /   03'),(219,'전압 증폭   /   04'),(413,'전류 구동   /   05'),(610,'앰프 출력   /   06')]:
    text(x,146,t,11,teal,True)
# J1 and external volume divider
line(60,187,93,187,93,250);pin(60,187);ground(93,250)
mid(60,175,'J1');vr(93,212);arrow(118,212,98,212)
mid(134,241,'P1  10 kΩ',10)
line(118,212,150,212);cap(154,212);line(158,212,232,212)
mid(151,190,'C1  2.2 µF',10)
line(192,212,192,277,k=orange);dot(192,212);vr(192,245)
text(143,255,'R1  47 kΩ',9,ink,True);mid(192,289,'VREF',10,orange)
wave(64,309,84,8,2);mid(106,335,'작은 입력 신호',10,gray)
# Feedback, local compensation and gate drive
line(232,190,232,272,305,231,232,190,k=ink,w=2)
text(239,216,'+',13);text(239,255,'−',13);mid(260,235,'U1',13);mid(267,181,'OPA551',11)
line(305,231,463,231);resistor(355,231,'R2');mid(355,213,'220 Ω',10)
line(232,250,218,250,218,333,474,333,474,277,k=blue)
line(218,294,263,294,k=blue);cap(267,294);line(271,294,317,294,317,231,k=blue)
dot(218,294,blue);dot(317,231);mid(267,319,'C2  100 pF',10,blue)
resistor(352,333,'R4');mid(352,356,'6.34 kΩ',10,blue)
dot(218,333,blue);line(218,333,218,358,290,358,k=blue);resistor(250,358,'R5  2 kΩ')
cap(294,358);line(298,358,310,358,k=blue);ground(310,358)
mid(297,343,'C4  100 µF',9,blue);mid(281,369,'+',10,orange)
# N-channel MOSFET: insulated gate, drain and source
line(463,211,463,237,k=ink,w=2)
for y in [209,220,231]:line(469,y,469,y+8,k=ink,w=2)
line(469,213,474,213,474,181,k=orange);pin(474,181,orange)
mid(474,171,'+BUS',10,orange)
line(469,235,474,235,474,277);line(469,224,489,224,489,245,474,245,k=ink)
arrow(485,224,470,224,ink);dot(474,245)
text(447,223,'G',9);text(480,207,'D',9);text(482,262,'S',10,teal,True)
text(501,214,'Q1',13,ink,True);text(501,229,'IRFP240',10,gray,True)
line(397,231,397,277,474,277);vr(397,254)
mid(397,191,'R3',10);mid(397,204,'100 kΩ',9)
line(433,231,433,277);box(427,249,12,12,pale)
line(425,261,433,249,441,261,425,261,k=ink)
line(423,246,426,249,440,249,443,252,k=ink)
mid(433,191,'D1',10);mid(433,204,'10 V',9)
for x in (397,433):
    for y in (231,277):dot(x,y)
dot(474,277);line(474,277,535,277);cap(539,277);text(518,271,'+',10,orange,True)
mid(543,255,'C3  4,700 µF',10)
line(543,277,681,277);resistor(592,277,'R6');mid(597,300,'0.47 Ω',10)
line(511,277,511,325,k=orange);dot(511,277);pin(511,325,orange);mid(511,344,'S → U2',10,orange)
# The amplifier ends at J2. Pin 2 is grounded on the PCB, not wired externally.
def amp_output(x,y):
    box(x,y-17,103,66,white)
    mid(x+51,y-26,'J2  ·  앰프 출력',12,ink)
    for dy,k,t in [(0,teal,'1   신호 출력'),(32,gray,'2   0 V  (미사용)')]:
        line(x-18,y+dy,x+12,y+dy,k=k);pin(x+12,y+dy,k)
        text(x+24,y+dy+4,t,10.5,k,True)
    line(x-18,y+32,x-18,y+45,k=gray);ground(x-18,y+45)
    mid(x+51,y+72,'1번만 보호 보드로',10.5,teal)

line(644,277,644,337);dot(644,277);vr(644,308);ground(644,337);mid(644,360,'R8  10 kΩ',10)
amp_output(699,277)
wave(622,175,91,13,2);text(724,179,'출력 파형',10,gray)
# Lower strip: auxiliary networks
for x,w,t in [(42,238,'기준 전압  /  03'),(290,236,'정전류 회로  /  05'),(536,264,'기판 전원  /  07')]:
    box(x,386,w,139,pale);text(x+13,407,t,11,teal,True)
line(63,448,251,448,k=orange);resistor(119,448,'R10');resistor(214,448,'R11')
mid(72,434,'+BUS',10,orange);mid(119,471,'11 kΩ',10);mid(214,471,'10 kΩ',10)
dot(166,448,orange);mid(166,434,'VREF',10,orange)
line(166,448,166,494,k=orange);vc(166,474);ground(166,494);ground(251,448)
text(179,489,'C5  47 µF',10);text(151,469,'+',9,orange)
mid(161,515,'36 V 입력에서 약 17.14 V',10,gray)
line(312,451,505,451,k=orange);pin(312,451,orange);mid(312,437,'S',11,orange)
box(339,429,83,44,ink);mid(380,447,'U2  LM317',11,white);mid(380,464,'IN       ADJ      OUT',9,white)
line(380,473,380,487,k=orange);ground(380,487)
resistor(464,451,'R7');mid(464,477,'2.94 Ω',10);ground(505,451)
mid(408,515,'1.25 V / 2.94 Ω ≈ 0.425 A',10,gray)
line(554,438,782,438,k=orange);line(554,490,782,490,k=gray)
text(548,430,'J3-1',9,orange,True);text(548,505,'J3-2',9,gray,True)
text(747,430,'+BUS',10,orange,True);ground(782,490)
for x,t,v in [(590,'C6','100 nF'),(656,'C7','10 µF'),(722,'C8','470 µF')]:
    line(x,438,x,490,k=orange);vc(x,465);dot(x,438,orange);dot(x,490,gray)
    text(x+12,457,t,10,ink,True);text(x+12,474,v,9)
    if x>590:text(x-12,457,'+',9,orange)
mid(673,515,'U1과 Q1에 공급하는 전압을 안정화',10,gray)
line(42,541,800,541,k='CAD8DF',w=.8)
text(42,560,'같은 이름의 점은 서로 연결됩니다.  S = Q1 소스   /   +BUS = 외부 필터를 거친 전원   /   접지 기호 = 0 V',10.5,ink,True)
text(42,578,'동작 설명용 그림입니다. U1의 전원 핀과 신호 귀환선은 생략했습니다. 좌우 채널에는 이 회로를 하나씩 사용합니다.',10,gray)
end()
W,H=595,842
start(2,'작은 음악 신호가 헤드폰을 울리기까지','A2는 음악의 파형을 따라가면서, 헤드폰을 움직일 전류를 36 V 전원에서 가져옵니다.')
box(42,152,511,224,pale)
for j,(name,sub) in enumerate([('입력','J1 · 볼륨'),('전압 조절','U1 · OPA551'),('전류 구동','Q1 + U2'),('출력','C3 · R6 · J2')]):
    x=54+126*j
    node(x,200,106,name,sub,ink if j in (0,3) else teal)
    if j<3:arrow(x+106,226,x+124,226)
mid(359,175,'36 V 전원',11,orange);arrow(359,182,359,198,orange)
line(359,253,359,282,233,282,k=blue);arrow(233,282,233,255,blue)
mid(296,302,'실제 출력 전압을 되돌려 비교',11,blue)
wave(65,322,85,9);wave(443,322,85,31)
mid(107,361,'입력 파형');mid(485,369,'J2-1 출력 파형')
section(420,'손으로 수도꼭지를 조절한다고 생각해 보세요.',
'볼륨은 원하는 물의 양을 정하고, U1은 실제 흐름을 살피는 조절자입니다. Q1은 전원에서',
'부하로 흐르는 전류를 조절하는 밸브에 해당합니다. 음악은 지시를 내리고, 전원은 일을 합니다.',
'실제로 U1이 비교하는 것은 전류량이 아니라 Q1 소스의 전압입니다.')
section(550,'한 장의 회로도가 한쪽 귀를 담당합니다.',
'왼쪽과 오른쪽에 같은 기판을 한 장씩 씁니다. 볼륨은 한 축에 연결된 두 저항을 동시에',
'움직입니다. 전원과 0 V는 공유하지만 좌우 음악 신호를 합치지는 않습니다.')
note(674,'이 안내서의 기준','3~6쪽은 증폭, 7~8쪽은 전원과 출력, 9~15쪽은 보호회로, 16~17쪽은 전체 연결과 동작 한계입니다.',
'앰프 부품은 1쪽, 보호 보드 부품은 10쪽 회로도에서 찾아보세요. 두 기판의 부품 번호는 서로 다릅니다.')
end()
start(3,'왜 무음인데 17 V가 보일까요?','한쪽 방향의 전원만 써도 음악 파형이 위아래로 움직일 수 있도록 출발점을 올려 둡니다.')
box(42,151,511,218,pale)
mid(117,181,'볼륨 통과 후');mid(407,181,'U1의 + 입력')
wave(67,226,100,23);wave(354,226,109,23,k=orange)
mid(117,271,'0 V 중심',11,teal);mid(408,271,'약 17.14 V 중심',11,orange)
line(62,310,213,310);cap(217,310);line(221,310,524,310)
mid(105,298,'P1 와이퍼');mid(217,290,'C1   2.2 µF');mid(488,296,'U1 (+)')
dot(318,310);line(318,310,318,342,393,342);resistor(356,342,'R1')
text(401,346,'VREF',11,orange,True);mid(241,346,'47 kΩ',11,gray)
section(410,'①  P1은 신호를 키우지 않고 줄입니다.',
'후면 RCA에서 J1으로 들어온 음악은 10 kΩ 볼륨을 거칩니다. 가운데 움직이는 접점인',
'와이퍼에서 원래 신호의 일부를 꺼냅니다. 볼륨을 최대로 하면 거의 전부가 전달됩니다.')
section(518,'②  C1은 앞뒤의 직류 전압을 분리합니다.',
'콘덴서는 충전이 끝나면 일정한 전류를 거의 흘리지 않지만, 전압 변화는 전달합니다.',
'그래서 볼륨 쪽은 0 V 부근에 두고, 반대편은 R1을 통해 기준 전압에 맞출 수 있습니다.')
section(626,'③  R10과 R11이 기준 전압을 정합니다.',
'36 V를 11 kΩ과 10 kΩ으로 나누면 36 × 10 / (11 + 10) ≈ 17.14 V입니다.',
'C5(47 µF)는 이 기준점의 흔들림을 줄입니다. 기준 전압은 실제 기판 전원에 비례합니다.')
note(706,'VREF는 접지가 아닙니다.','헤드폰의 공통선은 0 V로 돌아갑니다. 17 V가 걸린 내부 노드에 연결하지 않습니다.')
end()
start(4,'중역 이득 4.17배는 어떻게 정해질까요?','출력의 일부를 다시 입력으로 보내 오차를 줄이는 방식을 음의 피드백이라고 합니다.')
box(42,150,511,238,pale)
line(67,212,166,212);mid(108,201,'C1에서')
line(166,180,166,300,267,240,166,180,k=ink,w=2)
text(175,217,'+',14);text(175,275,'−',14);mid(210,244,'U1',13)
line(267,240,372,240);resistor(326,240,'R2');mid(326,221,'220 Ω')
node(372,207,85,'Q1','소스 팔로어');line(457,240,527,240)
mid(498,219,'S 출력');dot(488,240)
line(488,240,488,327,130,327,130,270,166,270,k=blue);resistor(370,327,'R4')
mid(370,354,'6.34 kΩ',11,blue)
dot(130,327,blue);line(130,327,130,360,213,360,k=blue);resistor(174,360,'R5')
cap(217,360);line(221,360,252,360,k=blue);text(258,364,'0 V',11)
mid(174,343,'2 kΩ',10);mid(247,382,'C4   100 µF',10)
mid(205,353,'+',12,orange)
line(280,240,280,309,227,309,k=orange);line(219,309,130,309,k=orange)
cap(223,309);dot(280,240,orange);dot(130,309,blue)
text(292,313,'C2   100 pF · 고주파 보상',11,orange,True)
mid(307,171,'C4의 + 단자는 R5 쪽, − 단자는 0 V 쪽입니다.',11,gray,False)
section(427,'스스로 오차를 고치는 과정',
'음악 신호가 올라가 + 입력이 더 높아지면 U1은 Q1의 제어 단자(게이트) 전압을 높입니다.',
'소스 S의 전압도 오르고, R4를 거쳐 − 입력이 따라 올라갑니다. 반대로 너무 높아지면',
'U1은 구동을 줄입니다. 이 되먹임은 Q1에서 생기는 전압 차이까지 보정합니다.')
text(42,521,'Q1의 게이트와 소스 사이에서 R3은 전하가 빠질 길을 만들고, D1은 과도한 전압 차이를 제한합니다.',11,gray)
section(551,'직류와 음악에서 이득이 다른 이유',
'무음 상태에서는 C4가 직류를 막아 R5 쪽으로 전류가 거의 흐르지 않습니다. 따라서',
'S는 약 17.14 V를 그대로 따라갑니다. 음악의 중역에서는 C4가 신호를 잘 통과시켜',
'R4와 R5의 비율이 전압 이득을 정합니다. 17.14 V 자체를 4.17배로 키우지는 않습니다.')
note(676,'중역 이득 = 1 + R4 / R5 = 1 + 6.34 / 2.00 = 4.17배','볼륨을 통과한 0.10 Vrms 신호는 S에서 약 0.417 Vrms가 됩니다. R2는 게이트 충전 전류를',
'제한하고 C2는 빠른 변화를 보정합니다. 실제 발진 여부는 배선까지 포함해 확인해야 합니다.')
end()
start(5,'소리가 없어도 뜨거운 이유','Class A 출력단은 신호가 없을 때도 전류를 흘려 Q1이 계속 켜져 있도록 합니다.')
box(42,150,511,241,pale)
mid(143,174,'+36 V',12,orange);arrow(143,181,143,198,orange)
node(72,199,142,'Q1  ·  IRFP240','전류를 조절하는 밸브')
line(143,252,143,286);dot(143,269);arrow(143,269,285,269)
mid(243,258,'S → C3 → 부하')
node(72,286,142,'U2  ·  LM317','일정한 전류를 흡수',ink)
line(143,339,143,364,230,364);resistor(184,364,'R7');text(236,368,'0 V',11)
mid(412,185,'Q1 전류  /  1 kHz 예시',12)
wave(325,265,181,51,1.5)
line(325,330,506,330,k=gray,w=1)
text(326,207,'약 0.78 A',10,teal);text(381,257,'평균 약 0.425 A',10,gray)
text(328,346,'0 A',10,gray);mid(419,372,'가장 낮을 때도 0 A보다 큽니다.',11,teal)
section(428,'U2와 R7은 약 425 mA를 계속 흘립니다.',
'LM317은 OUT과 ADJ 사이를 약 1.25 V로 유지합니다. ADJ를 0 V에 연결하고 OUT과',
'0 V 사이에 R7을 두면 전류는 약 1.25 V / 2.94 Ω = 0.425 A입니다. 이 회로에서 U2는',
'전원 전압을 낮추는 용도가 아니라, S에서 일정한 전류를 빼내는 역할입니다.')
section(552,'헤드폰 전류는 두 전류의 차이입니다.',
'Q1이 0.675 A를 공급하면 U2로 빠지는 0.425 A를 빼고 약 0.250 A가 부하로 갑니다.',
'Q1이 0.175 A만 공급하면 반대로 약 0.250 A가 부하 쪽에서 돌아옵니다. 작은 보조 전류를',
'무시한 순간값 예시입니다. Q1이 꺼지거나 U2에 필요한 전압이 부족해지면 이 관계가 깨집니다.')
note(675,'무음 발열  /  이상적인 36 V 전원, 채널당 계산','Q1 약 8.01 W + U2 약 6.75 W = 방열판 한쪽에 약 14.8 W. R7에서도 약 0.53 W가 납니다.',
'Q1과 U2의 금속 탭은 서로 다른 전압입니다. 각각 절연하고 방열판과의 절연을 확인합니다.')
end()
start(6,'앰프 출력에서 직류를 어떻게 걸러낼까요?','C3 양쪽의 파형을 비교해 보세요. 충전이 끝나면 J2-1의 신호는 약 0 V를 중심으로 움직입니다.')
box(42,150,511,234,pale)
mid(123,176,'S  ·  약 17 V 중심');mid(453,176,'J2  ·  약 0 V 중심')
wave(65,209,116,19,k=orange);wave(397,209,116,19)
mid(290,207,'같은 모양, 다른 기준점',11,gray)
line(66,280,131,280);cap(135,280);line(139,280,312,280)
text(111,272,'+',12,orange,True);mid(135,252,'C3   4,700 µF')
resistor(216,280,'R6');mid(216,260,'0.47 Ω')
dot(267,280);line(267,280,267,351,193,351);resistor(227,351,'R8')
mid(230,334,'10 kΩ');text(166,355,'0 V',11)
line(312,280,384,280);mid(332,266,'COM',10,teal)
mid(74,266,'S',11,orange);amp_output(402,280)
section(423,'C3가 충전되면 직류 경로가 끊깁니다.',
'플러스 단자는 S 쪽입니다. C3 양단에 무음 전압 차이가 형성되면, 헤드폰 쪽에는 주로',
'전압의 변화만 전달됩니다. R8은 잭을 빼도 출력의 기준을 0 V로 잡습니다. R6은 부하와',
'직렬이므로 신호가 조금 줄어듭니다. 32 Ω에서는 4.17 × 32 / 32.47 ≈ 4.11배입니다.')
section(546,'전원을 켠 직후에는 왜 기다려야 할까요?',
'처음에는 C3가 충전되지 않아 S의 전압 변화가 J2-1에도 나타납니다. 이때 헤드폰을',
'직접 연결하면 충전 전류가 헤드폰으로 흐릅니다. 그래서 앰프 출력은 먼저 보호 보드로',
'보내고, 양쪽 채널의 직류와 전원이 안정된 뒤에만 헤드폰에 연결합니다.')
note(675,'앰프 J2-1을 보호 보드 입력에 연결하세요. 잭은 보호 보드 출력에만 연결하세요.','앰프 J2-2는 기판 내부에서 0 V에 연결됩니다. 외부 배선은 하지 마세요. 보호 회로도는 10쪽입니다.',
'양극성 직류 검출과 차단을 더미 부하에서 확인하기 전에는 헤드폰을 연결하지 마세요.')
end()
start(7,'전원에 섞인 잡음은 어떻게 줄일까요?','좌우 기판은 전원을 공유합니다. 기판 앞의 공용 RC 필터가 전원 전압의 작은 출렁임을 줄입니다.')
box(42,150,511,218,pale)
text(58,187,'DC +',11,orange,True);line(87,184,445,184,k=orange)
resistor(122,184,'F1');resistor(199,184,'RS');mid(122,211,'퓨즈');mid(199,211,'0.22 Ω')
mid(300,171,'+BUS',11,orange)
line(89,321,433,321,k=blue);text(57,325,'0 V',11,blue)
for x,name,val in [(245,'CF1','2,200 µF'),(306,'CF2','100 nF'),(366,'RB','4.7 kΩ')]:
    dot(x,184,orange);dot(x,321,blue)
    line(x,184,x,224,k=orange);line(x,236,x,321,k=blue)
    if x<360:
        for y in [224,236]:line(x-12,y,x+12,y,k=ink,w=2)
    else:box(x-6,214,12,32,ink)
    mid(x+24,269,name,10);mid(x+24,285,val,9)
text(222,218,'+',11,orange,True)
line(419,184,419,296,k=orange);dot(419,184,orange)
line(433,205,433,321,k=blue)
for y in (240,296):box(431,y-6,4,5,pale)
for i,(name,jack) in enumerate([('좌 앰프','J3'),('우 앰프','J3'),('보호 P1B','J1')]):
    y=184+56*i
    if i:dot(419,y,orange)
    if i:line(419,y,429,y,430,y-3,433,y-4,436,y-3,437,y,445,y,k=orange)
    line(433,y+21,445,y+21,k=blue);dot(433,y+21,blue)
    box(445,y-13,100,47,white)
    mid(471,y+14,name,10)
    text(497,y+4,jack+'-1  +',10,orange,True)
    text(497,y+25,jack+'-2  0 V',10,blue,True)
mid(297,354,'각 기판의 0 V와 잭 슬리브는 CF1 음극 스타점에 별도 선으로 연결합니다.',11,gray)
section(407,'저항은 급한 변화를 늦추고, 콘덴서는 전하를 저장합니다.',
'RS를 통과한 뒤 CF1이 전하를 저장했다가 전압이 내려갈 때 내놓습니다. CF2는 더 빠른',
'변화를 줄이는 역할입니다. RB는 전원을 끈 뒤 남은 전하가 빠져나갈 길을 만듭니다.',
'각 앰프에서는 C6·C7·C8이 U1과 Q1 가까이에서 추가로 전원을 안정시킵니다.')
table(505,[117,128,135,131],[['어댑터 리플','직결 시 출력','RC 적용 시 출력','감소율'],['120 Hz','1.059 mV','0.749 mV','약 29%'],['1 kHz','5.032 mV','1.181 mV','약 77%']])
text(42,617,'두 채널 모델에 100 mVrms의 전원 리플을 넣은 계산입니다. 출력은 한 채널의 실효값입니다.',11,gray)
text(42,638,'그림은 세 기판의 전원 연결도입니다. 리플과 전압 강하 계산에는 P1B 변환기와 릴레이의 소비전류를 넣지 않았습니다.',10.7,gray)
note(666,'잡음을 줄이는 대신 작은 전압 손실이 생깁니다.','두 채널 합계 약 0.875 A에서 RS만의 전압 강하는 약 0.19 V입니다. 배선과 전원 저항까지',
'포함한 기판 입력은 약 35.62 V입니다. 퓨즈·어댑터의 돌입전류 대응과 DC 차단 정격은 별도 검증합니다.')
end()
start(8,'32 Ω에서 2 W라는 숫자 읽기','보호 보드를 제외한 앰프 한 채널의 36 V 모의시험입니다. P1B 연결 결과는 9쪽에 있습니다.')
box(42,151,511,221,pale)
text(59,176,'주파수 응답    /    1 kHz를 0 dB로 놓은 상대 크기',12,ink,True)
X=lambda f:95+425*(math.log10(f)-1)/4
Y=lambda d:211-d*140
box(X(20),190,X(20000)-X(20),143,'D7ECE7')
for d in (0,-.3,-.6):
    line(95,Y(d),520,Y(d),k='B2C9CC',w=.8);text(57,Y(d)+4,f'{d:.1f}',10,gray)
for f,t in [(10,'10 Hz'),(100,'100'),(1000,'1 kHz'),(10000,'10 k'),(100000,'100 k')]:
    line(X(f),190,X(f),333,k='BDD0D1',w=.6);mid(X(f),352,t,10,gray)
data=[(float(r[0]),float(r[2])) for r in list(csv.reader(open('A2_response.csv')))[1:]]
pts=[(X(f),Y(d)) for f,d in data if 9.999<f<100001 and 190<=Y(d)<=333]
line(*(v for p in pts for v in p),w=2.4)
mid(300,284,'색칠한 범위: 20 Hz ~ 20 kHz',11,teal)
section(411,'볼륨 최대, 입력 1.96 Vrms, 32 Ω 저항 부하',
'실효값(Vrms)은 같은 저항에서 같은 열을 내는 직류 전압에 해당합니다. 8 Vrms라면',
'전류는 8 / 32 = 0.25 Arms, 전력은 8 × 8 / 32 = 2 W입니다. 음량은 헤드폰 감도에도 달렸습니다.')
table(485,[130,135,123,123],[['정현파 주파수','출력 실효값','전력','1 kHz 대비 이득'],['20 Hz','8.014 V','2.007 W','−0.046 dB'],['1 kHz','8.054 V','2.027 W','0 dB'],['20 kHz','8.020 V','2.010 W','−0.036 dB']])
text(42,628,'이득 차이는 소신호 AC 해석, 전압과 전력은 정현파 과도 해석입니다. 그래프의 세로축은 확대했습니다.',11,gray)
note(664,'이 모의시험으로 보장할 수 없는 것','Q1과 U2는 근사 모델입니다. 실제 방열, 발진, 연속 안전 동작 영역, 전원 차단 시 출력은 미검증입니다.',
'전류 제한 전원과 충분한 정격의 더미 부하로 먼저 검사하세요. 2 W는 권장 청취 출력이 아닙니다.')
end()
start(9,'헤드폰을 연결해도 될 때만 켜집니다','P1B 보호 보드 한 장이 왼쪽과 오른쪽을 동시에 감시합니다. 아래 기호는 보호 보드 기준입니다.')
box(42,148,511,234,pale)
node(55,166,124,'좌우 COM','J2 · J3 각 1번')
node(55,244,124,'+BUS 감시','J1 · 약 33 V 기준',orange)
node(211,166,132,'U2  직류 감지','양쪽 모두 범위 안')
node(211,244,132,'U3  저전압 감지','전원 상태 확인',orange)
arrow(179,192,211,192);arrow(179,270,211,270,orange)
line(343,192,365,192,365,270,343,270);dot(365,231);arrow(365,231,398,231)
node(398,205,140,'OK + 기동 지연','U3 · C10 · Q1 · Q2',ink)
arrow(468,258,468,309)
node(398,310,140,'Q3 → K1','코일 12 V · 양쪽 전환')
mid(218,333,'고장 시 타이머를 초기화하고 코일 구동을 끕니다.',11,ink)
mid(218,354,'D4는 구동 표시등이며 실제 접점 상태를 읽지는 않습니다.',10,gray,False)
section(419,'양쪽이 모두 정상이어야 하는 이유',
'두 단계의 필터가 음악의 빠른 변화를 줄입니다. 한쪽이라도 지속적인 직류가 감지되면',
'양쪽을 모두 분리합니다. 전원이 회복되고 직류가 사라지면 다시 기다렸다가 연결합니다.')
table(492,[170,168,173],[['모의시험 조건','구동 신호 변화','뜻'],['정상 기동','약 15.24초 뒤 켜짐','초기 충전 대기'],['좌 또는 우 +1 V / −1 V','약 230 / 272 ms 뒤 꺼짐','고장 직류 검출'],['전원 하강 예시','약 11 ms 뒤 꺼짐','접점 이동 시간 별도']])
text(42,633,'전원 하강은 35.62 V에서 25 V까지 40 ms 동안 감소한다고 가정했습니다. 실제 어댑터마다 다릅니다.',10.8,gray)
note(661,'헤드폰 대신 저항으로 먼저 시험하세요.','접점이 닫힌 상태를 가정하면 35.62 V 전원, 32 Ω, 1 kHz, 1.96 Vrms 입력에서 약 2.02 W입니다.',
'실제 릴레이의 복귀 시간과 충격음은 미검증입니다. 출력 단락이나 과열을 막는 장치도 아닙니다.')
end()

def protection_sheet():
    global W,H
    W,H=1191,842
    ctx('BeginPage',P)(c.byref(Rect(0,0,W,H)))
    box(0,0,W,H,white);box(42,28,16,4,teal)
    text(66,34,'A2   /   REV C2    •      PROTECTION BOARD   P1B',10,teal,True)
    text(1094,34,f'10   /   {PAGES}',10,gray,True)
    text(42,78,'두 채널을 함께 지키는 보호회로',26,ink,True)
    for x,k,t in [(654,teal,'검출·오디오'),(802,blue,'제어·타이머'),(953,orange,'전원·기준 전압')]:
        line(x,73,x+22,73,k=k,w=2.5);text(x+31,77,t,12,k,True)
    def panel(x,y,w,title):
        box(x,y,w,316)
        text(x+17,y+25,title,14,teal,True)
    panel(42,103,585,'01    좌우 직류 감시   /   U2  LM339B')
    panel(642,103,507,'02    전원과 기준 전압   /   U1 · U3A')
    panel(42,434,585,'03    지연과 초기화   /   U3B  LM393B')
    panel(642,434,507,'04    코일 구동과 좌우 접점   /   K1  G5V-2 DC12')
    def tag(x,y,t,k=orange):
        mid(x,y,t,10.5,k)
    def shunt(x,y,t,k=teal,cap=False,h=48):
        line(x,y,x,y+h,k=k);dot(x,y,k);ground(x,y+h)
        (vc if cap else vr)(x,y+h/2)
        text(x+12,y+h/2+4,t,10,ink,True)
    def pull(x,y,t,net='12 V',h=48):
        line(x,y-h,x,y,k=orange);dot(x,y,orange)
        vr(x,y-h/2);tag(x,y-h-4,net)
        text(x+10,y-h/2+3,t,10,ink,True)
    def comp(x,y,t):
        line(x,y-23,x+43,y,x,y+23,x,y-23,k=ink)
        for dy,s in [(-10,'+'),(10,'−')]:mid(x+9,y+dy+3,s,11)
        mid(x+25,y-16,t,10,ink)
    for j,y in enumerate((207,343)):
        side='LR'[j]
        tag(80,y-10,side+'_COM',teal);pin(64,y)
        line(68,y,391,y)
        resistor(123,y,'196k');tag(123,y-14,'R'+str(1+4*j),ink)
        pull(170,y,'R%d  100k'%(2+4*j))
        shunt(170,y,'R%d  68k'%(3+4*j))
        shunt(242,y,'C%d  4.7µ'%(5+2*j),cap=True)
        resistor(299,y,'100k');tag(299,y-14,'R'+str(4+4*j),ink)
        shunt(333,y,'C%d  2.2µ'%(6+2*j),cap=True)
        tag(362,y-10,side+'_DC',teal)
        dot(391,y);line(451,y-19,391,y-19,391,y+19,451,y+19)
        for m,dy in enumerate((-29,29)):
            comp(451,y+dy,'U2'+'BADC'[2*j+m])
            line(426,y+(-40,40)[m],451,y+(-40,40)[m],k=orange)
            tag(412,y+(-40,40)[m]+4,['HI','LO'][m])
            line(494,y+dy,544,y+dy,544,y,k=blue)
        dot(544,y,blue);line(544,y,597,y,k=blue);tag(581,y-8,'OK',blue)
    # Power supply and bypass network
    line(664,167,749,167,k=orange);tag(692,156,'J1-1  BUS')
    shunt(679,167,'C1  1µ',orange,True,40)
    box(749,147,111,40,ink);mid(805,163,'U1  R-78HB12',11,white)
    mid(805,179,'IN      GND      OUT',9,white)
    line(805,187,805,207,k=gray);ground(805,207)
    line(860,167,1122,167,k=orange);tag(1100,155,'12 V')
    for x,t in [(881,'C2  10µ'),(966,'C3  100n'),(1056,'C4  100n')]:shunt(x,167,t,orange,True,40)
    text(663,231,'J1-2 = 0 V     •     U2와 U3의 전원은 12 V, 접지는 0 V입니다.',10,gray)
    line(658,243,1133,243,k='C0D6D8',w=.8)
    line(680,266,680,396,k=orange);tag(680,261,'12 V');ground(680,396)
    for yy,t in [(286,'R9   20k'),(331,'R10  301Ω'),(376,'R11  10k')]:
        vr(680,yy);text(691,yy+3,t,10,ink,True)
    for yy,t in [(308,'HI  4.079 V'),(354,'LO  3.960 V')]:
        dot(680,yy,orange);line(680,yy,723,yy,k=orange);tag(762,yy+4,t)
    pull(835,338,'R12  71.5k','BUS',60)
    shunt(835,338,'R13  10k',h=53);shunt(910,338,'C9  10n',cap=True,h=69)
    line(835,338,980,338);tag(946,329,'UV',teal)
    comp(980,348,'U3A');line(962,358,980,358,k=orange);tag(949,362,'HI')
    line(1023,348,1117,348,k=blue);tag(1102,340,'OK',blue)
    line(919,338,919,281,1059,281,1059,348,k=blue)
    dot(919,338);dot(1059,348,blue);resistor(989,281,'1M');tag(989,267,'R22',ink)
    mid(1014,400,'저전압이면 OK를 낮춤',10,gray)
    def fet(x,y,t):
        line(x-39,y,x-11,y,k=blue)
        line(x-11,y-13,x-11,y+13,k=ink,w=2)
        line(x,y-24,x,y-10,x-6,y-10,x-6,y+10,x,y+10,x,y+24,k=ink,w=1.8)
        ground(x,y+24);text(x+9,y+4,t,11,ink,True)
    pull(86,579,'R14  10k',h=63);tag(86,598,'OK',blue)
    line(64,579,134,579,k=blue);fet(173,579,'Q1')
    pull(173,535,'R15  47k',h=43)
    line(173,555,173,535,221,535,221,579,245,579,k=blue)
    tag(227,528,'RESET',blue);fet(284,579,'Q2')
    line(284,555,284,525,489,525,k=blue);vr(284,540)
    text(294,545,'R16  100Ω',10,ink,True)
    pull(374,525,'R17  2.7M',h=40);shunt(374,525,'R18  3.9M',blue,h=73)
    shunt(446,525,'C10  10µ',blue,True,89);tag(461,517,'TIME',blue)
    comp(489,535,'U3B');line(475,545,489,545,k=orange);tag(463,549,'HI')
    line(532,535,597,535,k=blue);tag(572,526,'GATE',blue)
    def diode(x,y,d,t,z=False):
        line(x,y-15,x,y-8,k=ink);line(x,y+8,x,y+15,k=ink)
        line(x-7,y-8*d,x+7,y-8*d,x,y+8*d,x-7,y-8*d,k=ink)
        line(x-8,y+8*d,x+8,y+8*d,k=ink,w=2)
        if z:line(x-8,y+4*d,x-8,y+8*d,x+8,y+8*d,x+8,y+12*d,k=ink)
        text(x+11,y+4,t,10,ink,True)
    line(59,623,610,623,k='C0D6D8',w=.8)
    line(79,687,291,687,k=blue);tag(97,677,'GATE',blue)
    pull(154,687,'R19  15k',h=39);shunt(154,687,'R20  220k',blue,h=40)
    line(291,687,291,682,k=blue);diode(291,667,-1,'D1')
    tag(291,646,'OK',blue)
    text(357,654,'이상이 생기면',12,blue,True)
    text(357,678,'D1이 GATE 전압을 낮추고,',11)
    text(357,698,'Q2가 C10을 방전합니다.',11)
    text(357,724,'Q1 · Q2 · Q3  =  2N7002',10,gray,True)
    # Coil and antiparallel LED protection
    line(679,503,883,503,k=orange);tag(768,492,'12 V')
    line(679,503,679,517,k=orange);diode(679,532,1,'D3  12 V',True)
    line(679,547,679,560,k=orange);diode(679,575,-1,'D2')
    line(679,590,679,607,883,607,k=blue)
    line(760,503,760,533,k=orange);dot(760,503,orange)
    box(747,533,26,45,white);line(747,533,773,533,773,578,747,578,747,533,k=ink)
    for i in range(4):line(751,545+i*8,769,539+i*8,k=ink)
    tag(742,526,'1',ink);tag(740,594,'16',ink);tag(789,557,'K1',ink)
    line(760,578,760,635,k=blue);dot(760,607,blue)
    line(883,503,883,548,825,548,k=orange);vr(883,525)
    text(809,527,'R21  4.7k',10,ink,True);dot(883,548,orange)
    for x,d,t in [(825,1,'D4'),(883,-1,'D5')]:
        line(x,548,x,561,k=orange);diode(x,576,d,t);line(x,591,x,607,k=blue)
    dot(825,607,blue);tag(820,625,'D4  녹색 LED',teal)
    fet(760,659,'Q3');line(671,659,721,659,k=blue);tag(694,650,'GATE',blue)
    text(664,710,'D2 · D3  코일 역기전력 제한',10.5,gray,True)
    text(664,730,'D5  표시등 역전압 보호',10.5,gray,True)
    line(915,478,915,734,k='C0D6D8',w=.8)
    for j,y in enumerate((525,653)):
        s='LR'[j]
        mid(979,y-34,['J2  왼쪽','J3  오른쪽'][j],11,ink)
        line(935,y,989,y,1047,y-17)
        tag(960,y-9,'1 · '+s+'_COM',teal);dot(989,y)
        tag(989,y+17,['4','13'][j],ink)
        for dy,name,pnum in [(-17,'NC',[6,11][j]),(20,'NO',[8,9][j])]:
            pin(1047,y+dy);line(1051,y+dy,1090,y+dy)
            tag(1069,y+dy-6,str(pnum),ink); 
            if name=='NC':
                line(1082,y+dy,1138,y+dy,1138,y+dy+10);resistor(1107,y+dy,'47Ω 5W')
                tag(1109,y+dy-13,'R%d'%(25+j),ink);ground(1138,y+dy+10)
            else:tag(1113,y+dy+4,'2 · '+s+'_NO',teal)
        shunt(1047,y+25,'R%d  390Ω'%(23+j),h=36)
        line(1047,y+24,1047,y+25)
    mid(1030,735,'코일 OFF 상태  /  COM → NC',10,gray)
    line(42,769,1149,769,k='CAD8DF',w=.8)
    text(42,794,'읽는 순서    좌우 COM과 BUS 감시  →  OK  →  TIME 충전  →  GATE  →  Q3와 K1 구동',13,ink,True)
    text(42,817,'같은 이름의 선은 서로 연결됩니다.  접지 기호 = 0 V   •   저항 Ω, 커패시터 F 기준   •   접점 숫자는 K1 본체 핀 번호입니다.   •   J2·J3 각 1번 IN / 2번 OUT',11,gray)
    end()
    W,H=595,842
protection_sheet()

start(11,'릴레이가 출력의 목적지를 바꿉니다','앰프 J2-1에서 나온 신호는 보호 보드의 K1을 거쳐 충전 저항 또는 헤드폰으로 갑니다.')
for i,(title,k) in enumerate([('대기 · 고장  /  코일 OFF',orange),('재생  /  코일 ON',teal)]):
    x=42+260*i
    box(x,148,251,218)
    mid(x+125,175,title,13,k)
    mid(x+125,197,'왼쪽 한 채널  ·  접점 핀 번호',10,gray,False)
    line(x+15,266,x+73,266,k=k,w=2.5)
    mid(x+42,255,'앰프 출력',10)
    mid(x+73,287,'4 COM',10)
    dot(x+73,266,k,4)
    for j,(y,label,dest) in enumerate([(232,'6 NC','R25 → 0 V'),(300,'8 NO','헤드폰 L')]):
        col=k if i==j else gray
        dot(x+137,y,col,4);line(x+137,y,x+179,y,k=col)
        mid(x+149,y-10,label,10,col)
        mid(x+209,y+4,dest,11,col)
    line(x+73,266,x+137,232+68*i,k=k,w=3)
    mid(x+125,344,['충전 전류가 저항으로 흐릅니다.','음악 신호가 잭으로 흐릅니다.'][i],11,k)
section(399,'왜 처음부터 헤드폰에 연결하지 않을까요?',
'앰프 출력단은 약 17 V에서 동작합니다. 앰프 C3는 충전이 끝나면 직류를 막지만,',
'전원을 켠 직후에는 충전 전류가 흐릅니다. 이때 헤드폰 대신 보호 보드 R25·R26이 전류를 받습니다.',
'보호 보드는 스위치 앞의 COM을 보므로 헤드폰을 떼어 놓고도 이상을 감시할 수 있습니다.')
table(490,[139,124,124,124],[['보호 보드','1번 · IN → COM','내부 NC → 저항','2번 · OUT ← NO'],['J2  왼쪽','K1 4번','6번 → R25','8번 → TIP'],['J3  오른쪽','K1 13번','11번 → R26','9번 → RING']])
section(612,'두 채널은 한 코일로 전환됩니다',
'한쪽만 고장 나도 양쪽 소리가 함께 끊깁니다. 잭의 공통선은 스위치를 통하지 않고',
'전원 스타점으로 갑니다. 보호 보드 J1-2는 0 V이고, J2-2와 J3-2는 잭 출력입니다.')
note(680,'출력 분리와 전원 차단은 다릅니다',
'앰프 C3가 단락되어 약 17 V가 계속 걸리면 47 Ω 충전 저항에서 약 6 W가 발생할 수 있습니다.',
'이는 5 W 정격을 넘습니다. 고장이 지속되거나 반복되면 전원을 끄고 원인을 점검하세요.')
end()

start(12,'음악과 위험한 직류를 구별하는 법','음악은 위아래로 흔들립니다. 보호회로는 순간 높이보다 파형의 중심이 어디에 머무는지 봅니다.')
box(42,148,511,213)
for j,(base,col,lab) in enumerate([(215,teal,'정상  /  중심이 0 V'),(309,orange,'이상  /  중심이 위로 이동')]):
    text(58,base-34,lab,11,col,True)
    wave(60,base-14*j,148,14,4,col)
    line(60,base,208,base,k=gray,w=.7)
    arrow(222,base,252,base,col)
    line(266,base,366,base,k=gray,w=.8)
    line(266,base-19*j,366,base-19*j,k=col,w=2.6)
    mid(316,base+22,['평균 약 0 V','양의 직류 성분'][j],10,col)
    node(390,base-28,146,['허용 범위 안','상한 초과'][j],['감시 계속','OK를 낮춤'][j],col)
mid(297,351,'COM 파형과 직류 성분의 개념도  ·  실제 필터에는 작은 교류 성분이 남습니다.',10,gray,False)
section(394,'첫 단계  /  두 번 평활하고 기준 전압을 더합니다',
'왼쪽은 R1~R3와 C5, 이어서 R4와 C6가 빠른 변화를 줄입니다. 오른쪽은 R5~R8과',
'C7·C8이 같은 일을 합니다. 12 V 단일 전원으로 음의 직류까지 구별하도록 R2와 R3가',
'검출 전압을 위로 옮깁니다. COM이 0 V일 때 비교기 입력은 약 4.026 V입니다.')
section(494,'두 번째 단계  /  U2가 위아래 경계를 확인합니다',
'R9~R11이 경계 두 개를 만듭니다. U2의 비교기 네 개가 좌우 각각의 상한과 하한을 봅니다.',
'충분히 시간이 지난 뒤의 검출 전압은 약 4.026 V + 0.171 × COM 직류 전압입니다.')
table(556,[160,181,170],[['COM 직류 예시','비교기 입력','판정'],['−1 V','3.855 V  <  LO 3.960 V','하한 이탈'],['0 V','4.026 V','정상'],['+1 V','4.197 V  >  HI 4.079 V','상한 이탈']])
note(689,'COM 기준 약 −0.383 ~ +0.314 V는 지속 직류에 대한 공칭 경계입니다',
'음악의 순간 최대값이나 정상 잭의 직류 목표(±10 mV 이내)와는 다릅니다. 20 Hz, 피크 11.5 V',
'정현파 모의시험에서는 필터 용량을 공칭의 70%로 줄인 경우에도 차단되지 않았습니다.')
end()

start(13,'전원이 약해질 때도 출력을 분리합니다','U1은 앰프 전원인 +BUS에서 보호회로와 릴레이 코일에 쓸 12 V를 만듭니다.')
box(42,148,511,198)
mid(297,176,'같은 33 V라도 직전 상태에 따라 결과가 달라집니다',13)
def bus_x(v):return 80+(v-31)*109
a,b=bus_x(32.68),bus_x(33.54)
box(a,193,b-a,112,'D8E7EB')
for x in (a,b):line(x,193,x,305,k=gray,w=.8)
arrow(80,220,b,220,orange);arrow(b,220,516,220);dot(b,220)
arrow(516,279,a,279);arrow(a,279,80,279,orange);dot(a,279,orange)
mid(155,209,'상승 중  ·  대기',11,orange);mid(433,209,'33.54 V부터 허용',11,teal)
mid(166,268,'32.68 V에서 차단',11,orange);mid(434,268,'하강 중  ·  허용 유지',11,teal)
mid((a+b)/2,251,'0.86 V',11,ink)
for v in range(31,36):mid(bus_x(v),326,str(v)+' V',10,gray)
section(381,'두 문턱 사이에서는 이전 판단을 유지합니다',
'R12와 R13이 전원 전압을 낮추고 C9가 짧은 잡음을 줄입니다. U3A는 이 전압을 HI와',
'비교합니다. OK가 높아지면 R22를 통해 검출 전압도 조금 올라갑니다. 따라서 전압이',
'올라올 때보다 더 낮아져야 차단됩니다. 이렇게 경계에서 반복 전환을 줄입니다.')
section(483,'OK 선은 여러 사람이 함께 누르는 정지 버튼과 같습니다',
'U2와 U3A의 출력은 문제가 있을 때만 공통선을 0 V 쪽으로 당깁니다. 다섯 비교기가',
'모두 손을 놓아야 R14가 OK를 12 V 쪽으로 올립니다. 그제야 대기 시간이 시작됩니다.')
table(547,[155,164,192],[['좌우 직류','전원 판정','OK와 다음 동작'],['모두 정상','허용','높음 → 지연 후 연결'],['어느 한쪽이라도 이탈','무관','낮음 → 분리 · 초기화'],['무관','저전압','낮음 → 분리 · 초기화']])
note(681,'어댑터를 뽑는 순간을 직접 감지하지는 않습니다',
'위 문턱은 12 V가 일정하고 직류 검사가 정상일 때의 계산값입니다. 전원 필터에 전하가 남으면',
'+BUS가 천천히 떨어지므로 플러그를 뽑은 뒤 실제로 분리되기까지 걸리는 시간도 달라집니다.')
end()

start(14,'연결은 천천히, 이상이 감지되면 바로 해제','정상일 때는 C10이 충전되기를 기다립니다. 이상이 감지되면 기다리지 않고 구동을 끕니다.')
box(42,148,511,219)
mid(297,173,'OK가 높아진 뒤의 C10 전압  /  초기 전압 0 V 가정',12)
def tx(t):return 88+10*t
def ty(v):return 322-17*v
line(88,187,88,322,529,322,k=gray,w=1)
line(88,ty(4.079),528,ty(4.079),k=orange)
line(*(v for i in range(177) for v in (tx(i/4),ty(7.091*(1-math.exp(-i/4/15.955))))),k=teal,w=2.6)
line(tx(13.66),ty(4.079),tx(13.66),322,k=gray,w=.9)
dot(tx(13.66),ty(4.079),orange,4)
text(100,242,'HI  4.079 V',11,orange,True)
text(236,279,'약 13.7초에 통과 → 코일 구동 허용',11,ink,True)
text(347,198,'최종 전압 약 7.09 V',11,teal,True)
for t in (0,10,20,30,40):mid(tx(t),342,str(t)+'초',10,gray)
for v in (0,2,4,6):mid(66,ty(v)+4,str(v)+' V',10,gray)
section(402,'01   정상  /  모래시계를 뒤집듯 다시 시간을 잽니다',
'OK가 높아지면 Q1이 켜지고 Q2가 꺼져 방전 전류가 끊깁니다. R17(2.7 MΩ)과',
'R18(3.9 MΩ)이 C10(10 µF)의 충전 속도를 정합니다. 두 저항의 병렬값에 용량을 곱한',
'시정수는 약 16초입니다. 최종 전압까지 기다리지 않고 HI를 넘는 순간 U3B가 출력을 놓습니다.')
section(504,'02   연결  /  Q3가 코일 전류를 흘립니다',
'R19가 게이트 전압을 올리면 Q3가 코일과 0 V를 연결합니다. 코일 전류는 약 42 mA',
'(12 V ÷ 288 Ω)입니다. D4가 켜져도 실제 접점이 움직였는지는 따로 확인해야 합니다.')
section(589,'03   이상  /  두 경로가 동시에 작동합니다',
'OK가 낮아지면 D1이 게이트를 낮춰 Q3를 끕니다. D2와 D3는 코일 전류가 끊길 때 생기는',
'전압을 제한합니다. 동시에 Q1이 꺼지고 R15가 Q2를 켜서 R16(100 Ω)을 통해 C10을 비웁니다.')
note(678,'왜 전원을 켜고 나서는 약 15.24초가 걸릴까요?',
'전원과 직류 검출 전압이 정상 범위에 들어오기까지 걸린 시간도 포함되기 때문입니다.',
'짧게 껐다 켜면 C10에 전하가 남을 수 있어 매번 같은 지연 시간이 보장되지는 않습니다.')
end()

start(15,'고장이 사라지면 어떻게 될까요?','양쪽 COM에 약 0.5초 동안 +2 V를 가한 모의시험입니다. 아래 시간은 전원을 켠 때부터 잽니다.')
tests={r['case']:r for r in csv.DictReader(Path('Protection/Protection_tests.csv').read_text().splitlines())}
pulse=tests['pulse']
on,off,again=float(pulse['gate_on_s']),18+float(pulse['gate_off_after_event_ms'])/1000,float(pulse['gate_again_s'])
box(42,148,511,213)
def px(t):return 116+11.5*t
for t in range(0,37,6):
    line(px(t),184,px(t),311,k='B7CBD1',w=.7)
    mid(px(t),328,str(t)+'초',10,gray)
mid(79,214,'COM',11,orange);mid(79,284,'GATE',11,teal)
line(116,229,px(18),229,px(18),193,px(18.5),193,px(18.5),229,530,229,k=orange,w=2.3)
mid(px(18.25),179,'+2 V',11,orange)
line(116,304,px(on),304,px(on),267,px(off),267,px(off),304,px(again),304,px(again),267,530,267,w=2.5)
for t,label,shift in [(on,'구동',-16),(off,'해제',16),(again,'재구동',0)]:
    dot(px(t),267);mid(px(t)+shift,256,label,10,teal)
mid(297,351,'사건 시각을 표시한 상태도  ·  GATE는 2 V 통과 기준이며 실제 접점 파형이 아닙니다.',10,gray,False)
section(396,'고장은 짧아도 다시 기다립니다',
f'{on:.2f}초에 처음 구동됩니다. 18초에 직류가 생기면 약 {(off-18)*1000:.0f} ms 뒤 구동이 꺼집니다.',
f'18.5초경 직류가 사라져도 필터가 안정되고 C10이 다시 충전돼야 합니다. 재구동은 {again:.2f}초입니다.',
'고장 상태를 잠가 두지 않으므로 이상이 반복되면 연결과 분리도 자동으로 반복될 수 있습니다.')
section(501,'큰 직류일수록 필터가 경계에 빨리 도달합니다',
'다음은 재생 중 직류가 계속 걸린 경우입니다. 필터가 반응하기 전까지 부하는 직류에 노출됩니다.')
table(546,[157,171,183],[['시험 채널','양의 직류 → 해제','음의 직류 → 해제'],
['좌 또는 우  /  1 V 크기','+1 V  →  229.7 ms','−1 V  →  272.3 ms'],
['좌 +17 V  /  우 −17 V 별도','+17 V  →  38.9 ms','−17 V  →  43.4 ms']])
text(42,657,'ngspice 제어부 모델  ·  COM은 강제 전압, 비교기와 MOSFET은 스위치, 코일은 저항으로 대체했습니다.',10.5,gray)
note(681,'실물 확인  /  헤드폰을 연결하지 않은 상태에서 시작하세요',
'32 Ω 더미 부하로 기동·종료 시 잭 파형과 정상 직류를 확인하세요. 실제 접점 이동 시간, 접점 튐,',
'충격음은 모델에 없습니다. 위 고장 전압은 모의시험 조건이며 실물 출력에 인가하지 마세요.')
end()

start(16,'앰프에서 헤드폰까지, 신호를 따라가면','두 앰프의 출력은 보호 보드 한 장을 거칩니다. 아래 화살표는 재생 중의 신호 경로입니다.')
box(42,149,511,213)
for x,t in [(109,'앰프 Rev C2'),(297,'보호 보드 P1B'),(483,'헤드폰 잭')]:mid(x,175,t,12)
for i,(ch,j,out,k) in enumerate([('왼쪽','J2','TIP',teal),('오른쪽','J3','RING',blue)]):
    y=188+i*70
    node(55,y,109,ch+'  J2-1','신호 출력',k)
    arrow(164,y+26,202,y+26,k)
    node(202,y,190,j+'-1   →   K1   →   '+j+'-2','입력 COM                  출력 NO',ink)
    arrow(392,y+26,430,y+26,k)
    node(430,y,109,out,ch,k)
mid(297,341,'잭 SLEEVE → CF1 음극 스타점   /   양쪽 앰프 J2-2는 외부 배선 없음',11,gray)
section(399,'대기 중에는 충전 전류가 어디로 갈까요?',
'전원을 켜면 앰프의 C3가 충전됩니다. 이때 K1은 잭 대신 왼쪽 R25와 오른쪽 R26을',
'각 채널에 연결합니다. 두 저항의 전류는 보호 보드 J1-2를 통해 스타점으로 돌아갑니다.')
table(469,[162,169,180],[['동시 충전 모의시험','귀환 저항 약 0 Ω','귀환 저항 50 mΩ'],
['두 채널 합산 피크','0.722 A','0.721 A'],['귀환선 전압 강하 피크','약 0 V','36 mV'],
['저항 한 개의 피크 전력','6.13 W','6.10 W'],['저항 한 개의 첫 2초 에너지','0.680 J','0.679 J']])
text(42,643,'양쪽 Q1의 소스 전압이 10 µs 동안 0 → 17.14 V로 오르는 이상 접점 모형입니다. 실제 기동 파형은 다를 수 있습니다.',10.4,gray)
note(669,'앰프와 보호 보드의 두 핀을 그대로 연결하면 출력이 단락됩니다',
'앰프 J2-2는 접지이지만 보호 보드 J2-2와 J3-2는 신호 출력입니다. 1번만 앰프에서 받아야 합니다.',
'보호 J1-2는 짧은 전용선으로 스타점에 연결하세요. 잭 슬리브와 귀환선을 공유하지 않습니다.')
end()

start(17,'출력은 비슷한데 왜 전류 여유는 줄까요?','보호 보드의 영향을 구분하기 위해 두 경우 모두 앰프 전원을 35.62 V로 고정했습니다.')
table(150,[200,151,160],[['1 kHz  ·  32 Ω 부하','앰프 단독','P1B 연결 · 재생'],
['출력 실효값','8.054 V','8.045 V'],['부하 전력','2.027 W','2.022 W'],
['Q1 최소 전류','65.9 mA','37.0 mA'],['Q1 최대 전류','782.9 mA','811.6 mA']])
text(42,322,'입력 1.96 Vrms, 볼륨 최대, 이상 접점 기준입니다. 8쪽의 단독 시험은 전원이 36 V인 별도 조건입니다.',10.8,gray)
section(359,'헤드폰 외에도 전류가 흐르는 길이 있습니다',
'보호 보드의 R23·R24는 잭을 비웠을 때 출력의 직류 전압을 낮추는 390 Ω 저항입니다.',
'재생 중에는 각 채널의 32 Ω 부하와 병렬이므로 합성 저항은 약 29.6 Ω입니다.',
'출력 전압은 거의 같아도 더 많은 전류가 필요해 Q1 전류가 위아래로 더 크게 변합니다.')
box(42,451,511,120)
for x,t,clip,k in [(169,'정상 출력',False,teal),(426,'클리핑 예시',True,orange)]:
    mid(x,475,t,12,k)
    line(x-98,518,x+98,518,k='A0B6BD',w=.8)
    line(*(v for j in range(181) for v in (x-98+196*j/180,518-max(-29,min(29,(50 if clip else 26)*math.sin(j*math.pi/45))))),k=k,w=2)
mid(297,563,'파형의 원리를 보여 주는 그림입니다. 실제 클리핑 전압을 측정한 결과는 아닙니다.',10,gray,False)
section(605,'Class A 동작과 클리핑은 같은 기준이 아닙니다',
'Q1이 한 주기 내내 전류를 흘리면 Class A 조건을 만족합니다. 하지만 U1의 구동 전압이나',
'U2의 정전류 유지에 필요한 전압이 부족해도 파형의 끝이 잘릴 수 있습니다.')
note(682,'37 mA는 이 시험에서 Q1에 흐른 최소 전류입니다',
'이 값은 추가로 출력할 수 있는 전류나 무왜곡 보증값이 아닙니다. 실제 동작 한계는 전원과 온도,',
'소자 편차 및 부하에 따라 달라지므로 더미 부하와 오실로스코프로 먼저 확인하세요.')
end()
fn('CGPDFContextClose',None,P)(C)
d=doc(pdf);assert fn('CGPDFDocumentGetNumberOfPages',L,P)(d)==PAGES
print('PDF:',os.stat(pdf).st_size)
for n in range(1,PAGES+1):
    pg=get(d,n);r=size(pg);w,h=int(r.w),int(r.h)
    C=fn('CGBitmapContextCreate',P,P,L,L,L,L,P,I)(None,w,h,8,4*w,fn('CGColorSpaceCreateDeviceRGB',P)(),1)
    fill(white);ctx('FillRect',Rect)(r);ctx('DrawPDFPage',P)(pg)
    im=fn('CGBitmapContextCreateImage',P,P)(C)
    dest=fn('CGImageDestinationCreateWithURL',P,P,P,L,P)(url('../.a2-cad/a2guidecheck%d.png'%n),string('public.png'),1,None)
    fn('CGImageDestinationAddImage',None,P,P,P)(dest,im,None)
    assert fn('CGImageDestinationFinalize',I,P)(dest)
