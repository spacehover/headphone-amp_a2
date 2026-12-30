from pathlib import Path
import re, csv, math, html, urllib.parse
root=Path(__file__).resolve().parent
def read(name):
    with (root/name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def write(name,rows):
    with (root/name).open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows(rows)
parts=read('../JLCPCB/Stereo_BOM.csv')
ext=read('../JLCPCB/External.csv')
ext.insert(10,ext[9].copy())
for i,side in [(9,' R'),(10,' L')]:ext[i]['Item']+=side
assert [r['Designator'] for r in parts]==('C1 C2 C3 C4 C5 C6 C7 C8 D1 J1,J2,J3 P1 Q1 R1 R2 R3 R4 R5 R6 R7 R8 R10 R11 U1 U2').split()
fp={}
for board,path in [('AMP','A2_channel')]:
    for block in (root.parent/(path+'.kicad_pcb')).read_text().split('\n\t(footprint "')[1:]:
        block=block.split('\n\t)',1)[0]
        ref=re.search(r'property "Reference" "([^"]+)',block)[1]
        pads=re.findall(r'\(pad "\d+" thru_hole .*?\(at ([\d.-]+) ([\d.-]+).*?\(drill ([\d.]+)',block,re.S)
        if len(pads)<2: continue
        a,b=pads[:2]
        pitch=math.hypot(float(a[0])-float(b[0]),float(a[1])-float(b[1]))
        fp[board,ref]=(block.split('"')[0].split(':')[-1],round(pitch,3),a[2])
catalog=[s.split('|') for s in (root/'catalog.psv').read_text().splitlines()]
assert len(catalog)==len(parts)+len(ext)==47
data=[]
for i,(_,maker,mpn,dk,stock,price,status,note,url) in enumerate(catalog):
    if i<24:
        r=parts[i]
        board,ref,qty,spec=r['Board'],r['Designator'],int(r['Total']),r['Spec']
        pkg,pitch,hole=fp[board,ref.split(',')[0]]
        assert r['KiCad footprint']==pkg,(ref,pkg,r)
        for x in ref.split(','):
            assert fp[board,x]==(pkg,pitch,hole)
        if ref=='U1':pitch='2.54 / 7.62'
    else:
        r=ext[i-24]
        board,ref,qty,spec='EXT',r['Item'],int(r['Qty']),r['Notes']
        pkg=pitch=hole=''
    if not url:
        url='https://www.digikey.kr/ko/products/result?keywords='+urllib.parse.quote(maker)
        maker=''
    total=int(price)*qty if price and status!='X' else ''
    data.append([board,ref,spec,qty,status,maker,mpn,dk,stock,price,total,note,pkg,pitch,hole,url])
assert sum(r[3] for r in data[:24])==52
assert sum(len(r[1].split(',')) for r in data[:24])==len(fp)==26
headers=['구분','위치','설계 사양','필요량','등급','제조사','MPN','DigiKey Part Number','표시 재고','단가 KRW','참고 금액 KRW','검토 사항 (mm)','PCB footprint','홀 피치 mm','드릴 mm','DigiKey Korea URL']
write('RevC_DigiKey.csv',[headers]+data)
filters=[r for r in data if r[1] in ('RS','CF1','CF2','RB')]
assert len(filters)==4 and all(r[4]=='B' for r in filters)
write('RC_candidates.csv',[headers]+filters)
