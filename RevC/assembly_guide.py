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
pdf='A2_RevC_Assembly_KO.pdf'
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
def start(n,title,subtitle):
    ctx('BeginPage',P)(None)
    box(0,0,W,H,white);box(42,37,16,4,teal)
    text(66,43,'A2   /   REV C2    •      ASSEMBLY   +   WIRING',10,teal,True)
    text(510,43,f'{n:02}   /   11',10,gray,True)
    text(42,94,title,26,ink,True);text(42,122,subtitle,13,gray)
    line(42,790,553,790,k='CAD8DF',w=.7)
    text(42,810,'A2   /   배선·조립 가이드     •     Rev C2  ·  RC 필터형 04  ·  Case 05P',10,gray)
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
gold='E4B35E'; metal='9FB3BD'; board='16625A'; red='B03737'; plum='76508D'; muted='D8E7E9'
def ring(x,y,r,k=ink):
    dot(x,y,k,r);dot(x,y,white,r*.63);dot(x,y,ink,r*.35)
def label(x,y,w,t,k=ink,s=11):
    box(x,y,w,23,k);mid(x+w/2,y+15,t,s,white,True,w-5)
def screw(x,y,r=5):
    dot(x,y,gray,r+1);dot(x,y,'D9E2E7',r);line(x-r*.65,y,x+r*.65,y,k=gray,w=1);line(x,y-r*.65,x,y+r*.65,k=gray,w=1)
def pins(x,y,n,dy=15):
    box(x-6,y-6+min(0,(n-1)*dy),12,(n-1)*abs(dy)+12,ink)
    for i in range(n):
        if i:dot(x,y+dy*i,gold,3)
        else:box(x-3,y-3,6,6,gold)
def step(y,n,t,desc):
    dot(54,y-4,teal,11);mid(54,y,str(n),11,white)
    text(75,y,t,13,ink,True);text(75,y+19,desc,11.8,gray)
def check(y,t):
    box(44,y-10,11,11,teal);box(45.3,y-8.7,8.4,8.4,white);text(66,y,t,12)
def can(x,y,r):
    dot(x,y,ink,r);dot(x,y,metal,r*.8);dot(x,y,'CFDCE0',r*.69)
    for b in [0,2.094,4.189]:line(x,y,x+r*.55*math.cos(b),y+r*.55*math.sin(b),k=gray,w=1)
start(1,'A2 헤드폰 앰프 배선과 조립','스테레오 1대  /  Rev C2 앰프 2장 + P1B 보호 보드 1장 + RC 필터 1조  /  케이스 05P')
box(42,147,511,323,pale)
mid(297,168,'후면   ·   위에서 내려다본 모습',11,gray)
box(108,189,379,222,ink);box(112,194,371,212,muted);box(296,194,3,212,metal)
for side in [0,1]:
    xx=64 if not side else 486
    box(xx,207,45,183,ink)
    for j in range(18):box(xx+3,210+j*10,39,6,gray)
    x=[103,396][side]
    box(x,230,96,138,board)
    for dx in (6,90):
        for dy in (6,132):screw(x+dx,230+dy,3)
    for a,b,r in [(83,41,14),(73,17,9),(15,27,6)]:
        can(x+(b if not side else 84-b)*1.14,230+(120-a if not side else a)*1.15,r)
    for u in (57,91):box(x+(0 if not side else 87),230+(120-u if not side else u)*1.15-7,9,14,ink)
    label(x+19,291,58,['앰프  L','앰프  R'][side])
    for j in range(3):box(x+22+j*18,342 if not side else 255,11,5,gold)
    mid(xx+22,401,'방열판',10,ink)
for x,t,k in [(170,'L',gray),(207,'R',red),(347,'FUSE',ink),(389,'DC',orange)]:
    box(x-8,182,16,22,k);mid(x,218,t,10,k)
box(214,248,60,95,blue);box(227,252,34,13,'E18654');box(238,312,13,24,gold)
label(217,277,54,'보호 P1B',ink,10)
box(317,263,70,84,'A26A41');box(330,295,24,44,ink);box(360,280,6,44,gold)
label(321,271,62,'RC 필터',ink,10)
for x,t in [(246,'볼륨'),(349,'6.35 mm 잭')]:
    ring(x,410,15 if x==246 else 10);mid(x,441,t,11)
mid(297,461,'전면   ·   조작하는 사람 쪽',10,gray)
section(505,'전면을 몸 쪽에 두고 작업하세요.',
'왼쪽과 오른쪽은 전면에서 바라본 기준입니다. 위 그림과 달리 후면을 정면으로 마주 보면',
'단자 순서가 뒤집힙니다. 그림은 위치를 설명하기 위한 것으로 가공용 도면이 아닙니다.')
table(581,[100,411],[['쪽','작업 순서'],['02 – 04','케이스와 패널 → 기판 방향·납땜 → 방열판과 전기 절연'],['05 – 09','RC 브래킷 → 전원 분배 → RCA와 볼륨 → 보호 보드와 헤드폰 잭'],['10 – 11','무전원 대조표 → 분리 시험 → 더미 부하 시험과 마감']])
note(715,'아직 실물 검증 전입니다.','외부 절연 DC 전원만 사용합니다. 조립·재배선 중에는 어댑터와 헤드폰을 빼 두세요.')
end()

start(2,'트레이를 먼저 조이고 패널을 맞춥니다','기판을 넣기 전에 중앙 이음부를 체결합니다. 양쪽 패널의 각인은 바깥으로 향합니다.')
box(42,150,511,255,pale)
for y,back in [(193,False),(319,True)]:
    text(56,y-15,'후면에서 본 순서' if back else '전면에서 본 순서',12,teal,True)
    box(65,y,466,64,ink);box(297,y,2,64,gray)
    for x in [76,286,310,520]:
        for h in [10,54]:screw(x,y+h,3)
    for pos,t,k,r in ([(84,'DC 36 V',orange,11),(121,'퓨즈',gray,12),(242,'R · 빨강',red,10),(274,'L · 흰색',white,10)] if back else [(119,'2련 볼륨',metal,23),(209,'헤드폰',metal,13)]):
        x=65+pos*466/328
        ring(x,y+32,r,k)
        if r==23:dot(x,y+32,gray,19);line(x,y+16,x,y+26,k=white,w=2)
        mid(x,y+79,t,10)
table(424,[141,193,177],[['위치','체결 부품','필요 수량'],['트레이 01 + 02','M3×35 · 얇은 와셔와 너트','4조'],['전후면 / 덮개','M3×10 낮은 둥근머리','16개 / 10개'],['앰프 / 보호 보드','M3×8 / M3×6 · 절연 와셔','8조 / 4조'],['RC 브래킷 / 러그','M3×14 볼트 세트 / M3×8','4조 / 4개']])
step(605,1,'시험편 00에서 나사산과 단자 구멍을 먼저 확인합니다.','Ø2.6 보스는 M3×0.5 탭을 사용합니다. 각 트레이 아래에 높이 10 mm 발을 4개씩 붙입니다.')
step(662,2,'실제 잭과 너트를 대 보고 패널을 분리한 상태에서 가공합니다.','후면 07은 Ø4 예비 구멍입니다. 전면 Ø7.4 / 10도 확정값이 아니므로 부싱과 키 홈을 재세요.')
note(713,'공구를 쓰기 전에','기판과 금속 가루가 섞이지 않게 하세요. 가공 후 버와 칩을 제거하고 단자 몸체를 절연합니다.')
end()

start(3,'기판의 방향과 극성을 확인합니다','그림은 회전하기 전 앰프 한 장의 부품면입니다. 사각 패드를 1번으로 보고 실크와 대조하세요.')
box(42,150,511,337,pale)
mid(297,173,'이 모서리가 방열판 쪽입니다',11,teal)
bx,by,z=104,192,3.22
box(bx,by,120*z,84*z,board)
for row in csv.DictReader(open('A2_PCB_BOM.csv')):
    a=row['Reference'];x=bx+float(row['Board_X_mm'])*z;y=by+float(row['Board_Y_mm'])*z
    if a[0]=='H':screw(x,y,5)
    if a in ['P1','J1','J2','J3']:
        pins(x,y,3 if a=='P1' else 2,8.2)
        mid(x+(-29 if a in ['P1','J1'] else 31),y+8,a,12)
        line(x+(-21 if x<200 else 21),y,x+(-7 if x<200 else 7),y,k=gold)
    if a in ['Q1','U2']:
        w=51 if a=='Q1' else 34
        box(x-7,by-4,w,24,ink);mid(x-7+w/2,by+12,a,11,white)
    if a=='U1':
        box(x-5,y-5,35,35,ink);dot(x,y,gold,2);mid(x+12,y+15,a,10,white)
    if a in ['C3','C4','C5','C7','C8']:
        d,pitch={'C3':(25,10),'C4':(10,5),'C5':(8,3.5),'C7':(6.3,2.5),'C8':(16,7.5)}[a]
        u=x+z*pitch/2;can(u,y,d*z/2);dot(u,y,ink,8.5);mid(u,y+3,a,9,white)
    if a=='C1':label(x-5,y-12,83,'C1',orange)
    if a in ['R6','R7']:label(x,y-8,65,a,gray,10)
    if a=='D1':label(x-3,y-10,33,a,ink,9);box(x,y-9,3,21,white)
mid(298,479,'단자 위치도  •  일부 소형 부품은 생략했습니다. 핀 순서는 10쪽을 보세요.',10,gray)
step(519,1,'낮은 부품부터 납땜합니다.','저항과 다이오드 → 소형 콘덴서와 IC → 헤더와 대형 콘덴서 순입니다. Q1과 U2는 아직 고정하지 마세요.')
step(576,2,'전해 콘덴서의 + 표기, D1의 띠, U1의 1번을 확인합니다.','C3의 +는 S 쪽, D1의 띠는 게이트 쪽입니다. 보호 보드는 작은 표면실장 부품부터 작업합니다.')
step(633,3,'부품면을 위로 유지하고 좌우를 반대로 돌립니다.','왼쪽은 반시계 90°, 오른쪽은 시계 90°입니다. 보드 가장자리가 패널 밖으로 약 4.4 mm 나옵니다.')
note(698,'앰프 P1과 보호 보드 P1B','앰프에 인쇄된 P1은 볼륨 단자입니다. 보호 보드 P1B는 별도 기판의 버전 이름입니다.',
'보호 기판은 릴레이가 전면, 큰 필름 콘덴서 C10이 후면을 향하도록 왼쪽 트레이에 놓습니다.')
end()
start(4,'방열판과 금속 탭 사이를 절연합니다','방열판 한 쪽에 같은 채널의 Q1과 U2를 붙입니다. 나사와 탭이 직접 닿지 않게 하세요.')
box(42,148,511,238,pale)
text(58,174,'소자 체결  /  옆에서 본 분해도',12,teal,True)
for x,t in [(101,'나사'),(181,'절연 부싱'),(262,'소자 탭'),(357,'절연 패드'),(469,'금속 베이스')]:
    mid(x,209,t,11)
    line(x,215,x,232,k=metal,w=1)
box(70,268,18,31,gray);box(88,278,53,11,gray)
for x in range(99,140,5):line(x,277,x-4,290,k=ink,w=.8)
for y in (258,293):box(166,y,12,17,orange)
box(177,266,29,9,gold);box(177,293,29,9,gold)
for y,h in [(235,37),(296,44)]:box(252,y,19,h,metal)
box(225,309,46,38,ink)
for x in (234,246,258):box(x,347,3,15,gray)
for y,h in [(235,38),(295,52)]:box(350,y,10,h,teal)
box(429,230,52,120,gray)
for j in range(7):box(481,230+j*18,49,10,gray)
box(429,277,31,13,pale)
for x,u in [(143,161),(208,245),(277,343),(366,421)]:arrow(x,284,u,284,blue)
mid(396,370,'한 소자마다 패드와 부싱을 각각 사용',11,teal)
section(422,'케이스를 고정하는 나사와 소자용 나사는 별개입니다.',
'SK 85 75 SA 두 개의 평평한 면을 안쪽에 두고 핀을 수직으로 세웁니다. 앞끝에서 뒤로',
'10 / 150 mm, 밑면에서 위로 15 / 42 mm의 네 교점은 케이스 체결용입니다. 실물과 대조하세요.')
step(518,1,'트레이 안쪽에서 브래킷 → 3 mm 내열 스페이서 → 금속 베이스 순으로 조입니다.','M3 나사는 베이스에 약 4~5 mm 물리되 바닥에 닿지 않게 합니다. 방열판 무게는 별도로 받치세요.')
step(574,2,'Q1과 U2를 기판에 끼워 탭 구멍을 실물에 표시한 뒤 분리해 가공합니다.','패드 두께와 리드 높이에 따라 달라집니다. 리드가 휘어 당기지 않게 위치를 정한 뒤 납땜하세요.')
step(630,3,'절연은 조립 전과 최종 체결 후에 두 번 확인합니다.','Q1 탭은 드레인(+BUS), U2 탭은 OUT입니다. 전원이 없는 상태에서 각 탭과 방열판 간 절연을 잽니다.')
note(697,'탭과 방열판 사이에 도통이 확인되면 전원을 넣지 마세요.','부싱의 목이 탭 구멍 안으로 들어갔는지, 패드가 밀리거나 찢어지지 않았는지 확인하세요.',
'탭은 서로 다른 전위입니다. 방열판을 0 V 귀환선이나 배선 지지대로 사용하지 않습니다.')
end()

start(5,'오른쪽 트레이에 RC 필터를 조립합니다','어댑터에서 오는 전압 변동을 줄이는 부분입니다. 이 그림에서는 위가 후면, 아래가 전면입니다.')
box(42,150,511,299,pale)
box(77,185,199,234,'AD7951');mid(177,174,'후면  ↑',11,ink)
for x in (94,260):
    for y in (231,374):screw(x,y)
def lug(x,y):
    dot(x,y,ink,10);dot(x,y,gold,8);screw(x,y,3)
line(123,204,220,204,k=white,w=3);box(148,196,48,16,'F9DA98');mid(172,208,'RB',10)
for x in (123,220):lug(x,204)
line(227,273,227,383,k=white,w=3);box(216,302,22,50,'F9DA98');mid(227,331,'RS',10)
for y in (273,383):lug(227,y)
box(133,250,34,16,red);mid(150,262,'CF2',10,white)
box(113,284,71,116,ink);box(119,284,6,116,metal)
for x in (133,162):box(x,273,5,11,gray)
for y in (305,351):box(108,y,81,8,metal)
mid(149,338,'CF1',13,white)
mid(149,387,'벤트 ↓',10,white)
for y,t,sub in [(204,'RB  ·  4.7 kΩ / 1 W','뒤쪽 가로 저항. 전하를 빼는 경로'),(254,'CF2  ·  100 nF / 100 V','무극성 필름, 리드가 위로'),(304,'CF1  ·  2,200 µF / 63 V','전해 콘덴서, 단자 뒤쪽 / 벤트 앞쪽'),(354,'RS  ·  0.22 Ω','세로 저항. 뒤쪽은 퓨즈에서 오는 선'),(404,'RS 앞쪽  →  +BUS','필터를 지난 전원이 여기서 나갑니다.')]:
    text(301,y,t,12,teal,True);text(301,y+17,sub,11,gray)
mid(177,438,'전면  ↓',11,ink)
step(486,1,'08 브래킷을 체결하기 전에 바닥 홈에 내열 타이 두 개를 끼웁니다.','지름 22 mm, 길이 37 mm 이하의 CF1을 눕히고 2.5 mm 타이로 고정합니다. 벤트는 막지 마세요.')
step(548,2,'저항과 러그를 브래킷 밖에서 납땜하고 절연한 뒤 고정합니다.','러그는 M3×8로 조이고 저항은 바닥에서 띄웁니다. 나사 자체로 전류를 흘리지 않습니다.')
step(610,3,'브래킷은 M3×14 네 조로 고정합니다.','오른쪽 트레이 앞 왼쪽 기준 x=22 / 73, y=65 / 109 mm입니다. 아래 돌출은 발 높이보다 낮게 합니다.')
note(685,'그림은 배치도입니다. 전기 연결은 다음 쪽을 보세요.','CF1의 +와 − 위치는 실제 부품 표시를 확인합니다. 리드 위치나 그림의 색으로 극성을 정하지 마세요.',
'CF2는 리드를 절연하고 비부식성 전자용 고정제로 고정합니다. 케이스 안에서 움직이면 안 됩니다.')
end()

start(6,'전원은 두 공통점에서 나눕니다','주황은 +BUS, 파랑은 0 V입니다. 세 기판의 전원선은 각각 한 쌍씩 꼬아 따로 보냅니다.')
box(42,149,511,292,pale)
label(56,181,66,'DC 잭 +',orange);label(148,181,55,'F1',ink);label(229,181,56,'RS',ink)
arrow(122,192,148,192,orange);arrow(203,192,229,192,orange);line(285,192,342,192,342,229,72,229,k=orange,w=2.5)
label(56,366,66,'DC 잭 −',blue)
line(122,377,342,377,k=blue,w=2.5)
text(62,221,'+BUS',11,orange,True);text(133,402,'0 V 스타점  ·  CF1 음극',11,blue,True)
for x,t in [(150,'CF1'),(217,'CF2'),(283,'RB')]:
    line(x,229,x,284,k=orange);line(x,319,x,377,k=blue)
    label(x-23,284,46,t,ink);line(x,307,x,319,k=blue)
    dot(x,229,orange);dot(x,377,blue)
text(134,279,'+',11,orange,True);text(134,321,'−',11,blue,True)
for j,t in enumerate(['왼쪽 앰프 J3','오른쪽 앰프 J3','보호 보드 J1']):
    y=174+70*j
    box(408,y,131,53,white);text(420,y+17,t,11,ink,True)
    text(420,y+33,'1   +BUS',10,orange,True);text(420,y+47,'2   0 V',10,blue,True)
    line(342,229,358,229,358,y+29,408,y+29,k=orange)
    line(342,377,382,377,382,y+43,408,y+43,k=blue)
    dot(358,y+29,orange);dot(382,y+43,blue)
line(342,377,382,377,382,403,408,403,k=blue);dot(382,377,blue);label(408,391,131,'잭 SLEEVE',blue)
dot(358,229,orange)
mid(296,429,'같은 색의 점이 있는 곳만 접속합니다. 다른 색 선이 교차해도 연결하지 않습니다.',10,gray)
table(460,[110,401],[['공통점','한 지점에 연결하는 선  /  나란히 연결, 직렬 아님'],['+BUS  ·  7선','RS 출력, CF1 +, CF2, RB, 좌·우 앰프 J3-1, 보호 J1-1'],['0 V  ·  8선','DC −, CF1 −, CF2, RB, 좌·우 앰프 J3-2, 보호 J1-2, 잭 슬리브']])
section(587,'후면 DC 잭의 극성을 먼저 측정하세요.',
'전원 잭은 스위치 접점이 있을 수 있습니다. 플러그를 꽂은 상태에서 실제 +와 − 단자를 식별합니다.',
'DC + 바로 뒤에 퓨즈를 넣고 RS까지 짧게 잇습니다. 두 공통점은 각각 절연하고 고정합니다.',
'동시 충전 모형에서 약 0.72 A가 흐릅니다. 보호 J1-2는 짧은 전용선으로 스타점에 잇습니다.')
note(678,'역극성 보호가 없습니다.','외부 절연·정전압 36 V, 전류 제한·단락 보호형을 사용하세요. 2 A는 설계 기준입니다.',
'5×20 mm 지연형 1.5 A는 후보입니다. 퓨즈와 홀더의 DC 48 V 이상 정격·차단용량·돌입전류를 확인하세요.')
end()
start(7,'RCA 입력과 볼륨을 채널별로 잇습니다','왼쪽은 흰색 RCA, 오른쪽은 빨간색 RCA입니다. 볼륨의 두 저항부는 같은 축으로 움직입니다.')
box(42,149,511,292,pale)
for j,k in enumerate([teal,red]):
    y=192+j*136
    mid(93,y-19,['RCA  L','RCA  R'][j],12,k)
    ring(93,y+20,21,k);dot(93,y+20,gold,6)
    box(197,y-7,136,94,ink);mid(265,y+10,['왼쪽 앰프','오른쪽 앰프'][j],11,white)
    for n,t in enumerate(['J1-1','J1-2']):
        v=y+25+n*28
        text(207,v+4,t,10,white,True)
        line(93 if not n else 109,y+20 if not n else y+34,151,y+20 if not n else y+34,151,v,197,v,k=k if not n else blue,w=2)
    for n,t in enumerate(['입력 끝','와이퍼','0 V 끝']):
        v=y+25+n*23
        text(301,v+4,'P1-'+str(n+1),10,white,True)
        line(333,v,428,v,k=[k,plum,blue][n],w=2)
        dot(428,v,gold,5);text(442,v+4,t,11,ink,True)
    mid(454,y+6,['볼륨 A열','볼륨 B열'][j],11,k)
    mid(116,y+73,'중앙 신호 / 외곽 0 V',10,gray)
mid(297,429,'기능별 연결도입니다. 실제 볼륨의 다리 순서나 앞·뒤 줄 배열을 뜻하지 않습니다.',10,gray)
section(477,'볼륨 단자는 저항계로 구분합니다.',
'전원과 배선을 분리한 10 kΩ A형 2련 볼륨에서 축을 돌려도 약 10 kΩ인 두 다리가 양 끝입니다.',
'나머지 접점이 와이퍼입니다. 두 줄을 따로 측정해 라벨을 붙이세요.')
step(570,1,'반시계로 끝까지 돌려 최소 음량에 놓습니다.','와이퍼와 거의 0 Ω인 끝은 P1-3, 반대쪽은 P1-1입니다. 와이퍼는 P1-2로 연결합니다.')
step(628,2,'차폐선을 전원선과 떨어뜨려 배선합니다.','RCA 중심은 J1-1, 바깥은 J1-2입니다. 볼륨 입력과 RCA 신호는 앰프 기판 안에서 연결됩니다.')
note(697,'전원을 넣기 전에 양쪽의 음량 방향을 대조하세요.','오른쪽 볼륨만 반대로 연결하면 한쪽은 커지고 다른 쪽은 작아집니다. 두 채널의 와이퍼를 서로',
'묶지 마세요. 전원선과 교차해야 하면 짧게 직각으로 지나가게 합니다.')
end()

start(8,'보호 보드를 앞뒤에 맞춰 고정합니다','부품면을 위로, K1을 전면으로 돌리면 왼쪽 채널 J2가 그림 오른쪽에 놓입니다. 사각 패드가 1번입니다.')
box(42,148,511,375,pale)
x0,y0,scale=174,182,3.82
def gx(x):return x0+(52-x)*scale
def gy(y):return y0+(82-y)*scale
def module(x,y,w,h,t,k,s=10):
    box(gx(x+w),gy(y+h),w*scale,h*scale,k);mid(gx(x+w/2),gy(y+h/2)+3,t,s,white,True)
box(x0,y0,52*scale,82*scale,blue)
for x in (3.5,48.5):
    for y in (3.5,78.5):screw(gx(x),gy(y),7)
mid(273,170,'후면  ↑',11,gray)
mid(273,514,'전면  ↓',11,gray)
module(11.25,66.5,29,13,'C10   필름',orange)
module(7.5,53.7,12,9,'U1',ink)
module(24,31.7,4,8.6,'U2',ink,8)
module(26,52.5,4,5,'U3',ink,8)
module(20.5,4.5,10.5,20.6,'K1',ink)
module(.75,24.24,9.5,25,'R25',orange)
module(41.75,24.24,9.5,25,'R26',orange)
for i,x,y,inputs,t in [(1,4,57,['+BUS','0 V'],'전원'),(2,4,15,['IN','OUT'],'왼쪽 채널'),(3,48,15,['IN','OUT'],'오른쪽 채널')]:
    xx,yy=gx(x),gy(y)
    pins(xx,yy,len(inputs),-scale*2.54)
    left=i==3
    a=100 if left else 460
    mid(a,yy-61,'J'+str(i)+'  ·  '+t,11,ink)
    for j,val in enumerate(inputs):
        v=yy-j*scale*2.54;u=yy-j*23
        c0=([orange,blue] if i==1 else [plum,teal])[j]
        line(xx,v,xx+(-29 if left else 29),v,xx+(-42 if left else 42),u,a+(36 if left else -36),u,k=c0)
        mid(a,u+4,str(j+1)+'   '+val,10,c0)
    for j in range(len(inputs)):
        if j:dot(xx,yy-j*scale*2.54,gold,3)
        else:box(xx-3,yy-3,6,6,gold)
mid(273,318,'P1B  /  52 × 82',9,white)
mid(273,391,'DPDT 릴레이',10,white)
step(552,1,'기판 구멍 네 개와 보스를 맞추고 절연 와셔와 M3×6으로 체결합니다.','홀 간격은 45 × 75 mm입니다. 밑면의 납땜 리드가 트레이에 닿지 않는지 먼저 확인하세요.')
step(611,2,'하네스를 꽂기 전에 번호표를 붙입니다.','세 헤더 모두 1번이 전면 쪽입니다. 기판을 돌렸다면 그림 대신 실제 사각 패드를 기준으로 하세요.')
note(686,'전원은 보호 보드 J1에만 연결합니다.','보호 J3은 오른쪽 릴레이 접점입니다. 앰프 J3과 달리 36 V를 넣는 곳이 아닙니다.',
'R25·R26은 47 Ω 전력저항입니다. 몸체를 기판에서 띄우고 배선과 플라스틱에서 떨어뜨리세요.')
end()
start(9,'릴레이와 헤드폰 잭을 연결합니다','보호 보드의 채널별 1번은 입력, 2번은 잭 출력입니다. 앰프와 2핀을 통째로 잇지 마세요.')
box(42,149,511,228,pale)
label(55,169,120,'앰프 출력',board);label(423,169,117,'헤드폰 잭',ink)
box(221,165,159,144,blue);mid(300,186,'보호 보드  P1B',12,white)
for i,(t,k,j,u) in enumerate([('왼쪽',teal,2,'TIP'),('오른쪽',red,3,'RING')]):
    y=220+i*63
    mid(114,y+4,t+'  J2-1',12,k)
    arrow(165,y,218,y,k);arrow(382,y,437,y,k)
    mid(300,y+4,f'J{j}-1   →   K1   →   J{j}-2',12,white)
    mid(484,y+4,u,12,k)
mid(296,338,'앰프 쪽은 1번만 사용  /  보호 보드의 2번은 헤드폰 잭으로만 연결',12,orange)
mid(296,362,'K1 대기 시에는 입력이 R25 또는 R26으로 연결되고 잭은 분리됩니다.',10,gray)
text(42,412,'6.35 mm 스테레오 플러그  /  잭의 납땜 단자는 도통으로 식별',15,teal,True)
box(42,428,511,119,pale)
box(282,468,81,39,ink);box(363,482,26,11,gray)
box(99,475,183,25,metal);dot(98,487.5,metal,12.5)
box(126,475,5,25,ink);box(179,475,5,25,ink)
for x,t,k,y in [(106,'TIP  ·  L',teal,452),(155,'RING  ·  R',red,532),(234,'SLEEVE  ·  0 V',blue,452)]:
    line(x,488,x,y+5 if y<470 else y-12,k=k);dot(x,488,k);mid(x,y,t,10,k)
for i,(t,k) in enumerate([('보호 J2-2',teal),('보호 J3-2',red),('CF1 음극 스타점',blue)]):
    text(403,463+i*25,t,12,k,True)
section(587,'스위치 접점과 신호 접점을 구별하세요.',
'전원을 빼고 빈 TRS 플러그를 꽂습니다. 테스터로 TIP, RING, SLEEVE에 실제로 이어지는',
'단자를 찾습니다. 플러그를 넣으면 끊기는 스위치 단자는 사용하지 말고 절연합니다.')
note(682,'양쪽 앰프의 J2-2는 연결하지 않습니다.','앰프 J2-2는 접지입니다. 보호 보드 2번과 연결하면 출력이 단락됩니다. 슬리브는 스타점으로 보냅니다.',
'잭을 꽂거나 뺄 때는 전원을 끄고 릴레이가 분리되었는지 확인하세요.')
end()

start(10,'무전원 상태에서 한 선씩 대조합니다','보드 이름을 양쪽 케이블 끝에 적어 두세요. 단자 번호는 위아래 방향이 아니라 사각 패드부터 셉니다.')
table(150,[126,84,301],[['기판','단자','핀 순서  1 → 2 → 3'],['앰프 L / R','J1','RCA 중앙 신호  /  RCA 외곽 0 V'],['앰프 L / R','P1','볼륨 입력 끝  /  와이퍼  /  최소 음량 쪽 끝'],['앰프 L / R','J2','보호 J2-1 또는 J3-1  /  미연결'],['앰프 L / R','J3','+BUS  /  스타 0 V'],['보호 보드','J1','+BUS  /  스타 0 V'],['보호 보드','J2','왼쪽 앰프 J2-1  /  잭 TIP'],['보호 보드','J3','오른쪽 앰프 J2-1  /  잭 RING']])
text(42,460,'확인한 항목에 직접 표시하세요.',16,teal,True)
for j,t in enumerate(['어댑터를 뽑고 양쪽 J3와 필터 및 출력 콘덴서의 잔류 전압을 확인했다.',
'전원 극성, 퓨즈 정격과 홀더 절연, +BUS와 0 V 사이의 지속적인 단락 여부를 확인했다.',
'세 기판 모두 사각 패드부터 번호를 확인했고 앰프 J2-2는 양쪽 모두 비워 두었다.',
'보호 보드 단독 무전원에서 J2·J3 각 1번 대 0 V는 약 47 Ω, 2번 대 0 V는 약 390 Ω이다.',
'각 Q1과 U2의 금속 탭은 방열판과 절연되고, 리드에 눌림이나 당김이 없다.',
'볼륨은 최소, 헤드폰은 분리했다. 잭 좌우 출력과 공통 슬리브가 서로 단락되지 않았다.',
'납땜 브리지, 남은 금속 칩, 나사 돌출, 전선 눌림이 없고 열원과 통풍구가 비었다.']):check(495+j*26,t)
note(691,'테스터에서 소리가 났다면','콘덴서가 충전되는 동안 짧은 도통음이 날 수 있습니다. 저항이 계속 낮으면 전원을 넣지 말고',
'기판과 하네스를 분리해 원인을 찾으세요. 전원이 걸린 상태에서는 저항·도통 모드를 쓰지 않습니다.')
end()

start(11,'첫 전원 시험은 헤드폰 없이 합니다','전류 제한형 실험용 전원, 멀티미터, 오실로스코프, 좌우 더미 부하를 준비하세요.')
box(42,147,511,139,pale)
label(57,170,124,'왼쪽  TIP',teal);label(57,211,124,'오른쪽  RING',red)
for y,k in [(181,teal),(222,red)]:
    line(181,y,237,y,k=k);label(237,y-11,117,'32 Ω  /  10 W 이상',ink)
    line(354,y,398,y,k=blue)
line(398,181,398,222,k=blue);dot(398,201,blue);line(398,201,430,201,k=blue)
label(430,190,106,'SLEEVE',blue)
mid(297,263,'무유도 저항 두 개를 따로 연결합니다. 뜨거워지므로 인쇄물에서 멀리 두세요.',11,gray)
step(322,1,'보호 보드를 먼저 단독 시험합니다.','보호 J2-1과 J3-1을 0 V에 임시 연결하고 J1에 36 V를 인가합니다. 모형상 약 15초 뒤 구동됩니다.')
text(75,362,'접점 전환과 저전압 복귀를 계측합니다. DC 고장 시험은 분리한 보드에 전류 제한 신호원으로만 합니다.',11,gray)
step(398,2,'전원을 끄고 방전한 뒤 방열판을 장착한 앰프 한 채널씩 시험합니다.','임시 접지선을 빼고 앰프 J2-1을 연결합니다. 36 V 무신호에서 앰프 한 장의 전류는 약 0.43 A입니다.')
table(444,[151,164,196],[['측정 위치','기준·목표','측정 조건'],['앰프 R7 양단','1.20 ~ 1.30 V','무신호 · 직류'],['앰프 Q1 소스 S','기판 전압 × 10 / 21','36 V라면 약 17.1 V'],['TIP·RING 각각 ↔ 슬리브','직류 ±10 mV 이내 목표','릴레이 연결·무신호']])
step(600,3,'양 채널을 연결하고 기동·종료 때 잭 파형을 확인합니다.','릴레이 LED만 믿지 마세요. 더미 부하에서 작은 1 kHz 신호부터 올려 발진·클리핑·발열을 확인합니다.')
text(75,645,'이상이 없을 때 배선을 묶고 덮개를 닫습니다. 덮개를 닫은 상태에서도 온도와 바이어스를 다시 측정합니다.',11,gray)
note(676,'과전류·큰 직류·팝 노이즈·급격한 발열이 있으면 즉시 전원을 차단하세요.','보호 보드는 고장 시 전원 자체를 끊지 않습니다. 접점 복귀 시간, 지속 고장 시 R25·R26 발열과 Q1의',
'연속 안전 동작 영역이 미검증입니다. 실제 보호·열 시험을 마칠 때까지 헤드폰을 연결하지 마세요.')
end()
fn('CGPDFContextClose',None,P)(C)
d=doc(pdf);assert fn('CGPDFDocumentGetNumberOfPages',L,P)(d)==11
print('PDF:',os.stat(pdf).st_size)
for n in range(1,12):
    pg=get(d,n);r=size(pg);w,h=int(r.w),int(r.h)
    C=fn('CGBitmapContextCreate',P,P,L,L,L,L,P,I)(None,w,h,8,4*w,fn('CGColorSpaceCreateDeviceRGB',P)(),1)
    fill(white);ctx('FillRect',Rect)(r);ctx('DrawPDFPage',P)(pg)
    im=fn('CGBitmapContextCreateImage',P,P)(C)
    dest=fn('CGImageDestinationCreateWithURL',P,P,P,L,P)(url('../.a2-cad/assemblycheck%d.png'%n),string('public.png'),1,None)
    fn('CGImageDestinationAddImage',None,P,P,P)(dest,im,None)
    assert fn('CGImageDestinationFinalize',I,P)(dest)
