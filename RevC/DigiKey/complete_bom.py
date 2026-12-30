"""Stereo Rev C / Case 05P. Run after build.py; catalog prices are snapshots."""
from pathlib import Path
import csv,html,zipfile
D=Path(__file__).resolve().parent
def read(p):
    with (D/p).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
files=[]
def save(name,rows):
    path=D/('A2_RevC_'+name)
    files.append(path)
    with path.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    assert len(read(path))==len(rows)-1
allrows=[]
def add(group,ref,spec,q,status='X',unit='개',maker='',mpn='',dk='',price='',note='',url='',fp=''):
    allrows.append([group,ref,spec,int(q),unit,status,maker,mpn,dk,price,int(price)*int(q) if price else '',note,url,fp])
for r in read('RevC_DigiKey.csv'):
    ref=r['위치']
    if ref in ('Harness','DC wiring','Enclosure','RC hardware'):continue
    if ref in ('Protection','Protection supply','Positive splice','Star splice'):continue
    if ref=='Heatsink':
        add('방열',ref,'160×75×40 mm, 수직 핀, 좌우 각 1',2,'B','개','Fischer Elektronik','SK 85 75 SA','5496-SK8575SA-ND',22853,'Marketplace 별도 배송. M3 탭 가공 및 실물 방열 시험 필요','https://www.digikey.kr/en/products/detail/fischer-elektronik/SK-85-75-SA/25835197')
        continue
    if ref in ('R4','R7'):
        add('AMP',ref,r['설계 사양'],2,note='기존 후보 제외: '+r['검토 사항 (mm)'],fp=r['PCB footprint'])
        continue
    group='RC' if ref in ('RS','RB','CF1','CF2') else r['구분']
    add(group,ref,r['설계 사양'],r['필요량'],r['등급'],'개',r['제조사'],r['MPN'],r['DigiKey Part Number'],r['단가 KRW'],r['검토 사항 (mm)'],r['DigiKey Korea URL'],r['PCB footprint'])
pcb=read('../A2_PCB_BOM.csv')
refs=[ref for r in allrows if r[0]=='AMP' for ref in r[1].split(',')]
assert sorted(refs)==sorted(r['Reference'] for r in pcb if not r['Reference'].startswith('H'))
assert all(r[3]==2*len(r[1].split(',')) for r in allrows if r[0]=='AMP')
add('제작','PCB L/R','A2_channel 120×84 mm, 2층 1.6 mm, 동일 보드',2,'제작','장',note='JLCPCB 등 별도 제작. 조립 발주 시 중복 구매 주의')
for file in sorted((D.parent/'Case/STL').glob('0[1-8]*.stl')):
    add('출력',file.name,'Case 05P · '+{'03':'덮개','06':'접착식 발 또는 고무발','07':'후면 파일럿, 실측 후 확대'}.get(file.name,'기본 출력물'),{'03':2,'06':8}.get(file.name[:2],1),'출력')
assert sum(r[3] for r in allrows if r[0]=='출력')==17
for line in """전원|AC cord|어댑터에 맞는 국내용 AC 코드, 동봉 시 제외|1|개
패널|Knob|Ø36 mm 예시, 볼륨 축 형상과 체결 확인|1|개
패널|Fixings|볼륨·잭·퓨즈 홀더 패널 너트 및 절연 와셔, 동봉분 제외|1|세트
배선|J1/J2/J3|2.54 mm 2핀 암 하우징, 좌우 각 3|6|개
배선|P1|볼륨용 2.54 mm 3핀 암 하우징, 좌우 각 1|2|개
배선|Contacts|암 압착 단자, 전선·전류·헤더 적합성 확인, 완성 하네스면 제외|24|개
배선|DC|좌우 전원 꼬임쌍 2조 및 DC 잭·퓨즈·필터 배선, 실측 절단|1|세트
배선|Signal|RCA·볼륨 차폐선, 릴레이·잭·감시선 및 슬리브 독립 귀환선|1|세트
배선|Insulation|열수축 튜브·절연 슬리브·단자 커버·배선 타이|1|세트
배선|Positive splice|RS 후단 +BUS 절연 접속점 (보호 J1-1 포함 7선)|1|개
배선|Star splice|CF1 음극 스타점 (보호 J1-2 포함 8선)|1|개
방열|Sink screws|M3×0.5, 브래킷 6 + 스페이서 3 + 와셔 + 물림 4~5 mm|8|개
방열|Spacer|3 mm 내열 M3 스페이서|8|개
방열|Sink washer|M3 와셔|8|개
방열|Q1|TO-247 절연 부싱·고정 나사 및 와셔, 패드는 별도 행|2|조
방열|U2|TO-220 키트에 없는 절연 부싱·고정구만 보충|2|조
방열|Support|좌우 금속 받침 및 접촉 보호 가드, 실물에 맞춤|2|조
체결|Seam|M3×35 + 얇은 와셔·너트|4|조
체결|H1–H4|PCB M3×8 + 절연 와셔|8|조
체결|Panels|전후면 M3×10 낮은 둥근머리|16|개
체결|Lid|덮개 M3×10 낮은 둥근머리|10|개
체결|RC mount|M3×14 + 와셔·너트|4|조
체결|RC lug|M3×8 및 절연 납땜 러그|4|조
체결|CF1|폭 2.5 mm 내열 케이블 타이|2|개
소모품|Assembly|절연 완충재·비부식성 전자용 고정제·발 접착재·납땜재|1|세트""".splitlines():
    g,n,s,q,u=line.split('|')
    add(g,n,s,q,unit=u)
for part in read('../Protection/Protection_BOM.csv'):
    ref=part['Reference']
    if ref=='R25 R26':
        add('P1B 보호','R25,R26',part['Specification'],part['Qty'],'B','개','YAGEO','SQP500JB-47R','47W-5-ND','965',part['Review before ordering'],'https://www.digikey.kr/ko/products/detail/yageo/SQP500JB-47R/18671',part['Footprint'])
        continue
    add('P1B 보호',ref,part['Specification'],part['Qty'],'제작' if ref=='PCB' else 'X',note=part['Review before ordering'],fp=part['Footprint'])
head=['구분','위치 / 품목','설계 사양','수량','단위','상태','제조사','MPN','DigiKey Part Number','참고 단가 KRW','참고 소계 KRW','검토 사항','DigiKey URL','PCB footprint']
save('Full_BOM.csv',[head]+allrows)
for grade in ('A','B'):
    rows=[r for r in allrows if r[5]==grade]
    assert all(r[8] and r[10] for r in rows) and len({r[8] for r in rows})==len(rows)
    print(grade,len(rows),sum(r[3] for r in rows),sum(r[10] for r in rows))
    save(grade+('_order' if grade=='A' else '_review_only')+'.csv',[[head[8],'Quantity','Customer Reference']]+[[r[8],r[3],'A2 '+r[1].replace(',',' ')] for r in rows])
assert {r[8]:r[3] for r in allrows if r[5]=='A'}=={r['DigiKey Part Number']:int(r['Quantity']) for r in read('A2_RevC_A_order.csv')}
print(len(allrows),sum(r[5]=='X' for r in allrows))
page=files[0].with_suffix('.html')
def cell(i,v):
    t=html.escape(str(v))
    if i==12 and t:t=f'<a href="{t}">디지키 ↗</a>'
    return '<td>'+t+'</td>'
body=''.join('<tr class="'+r[5]+'">'+''.join(cell(i,v) for i,v in enumerate(r))+'</tr>' for r in allrows)
page.write_text("""<!doctype html><html lang="ko"><meta charset="utf-8"><title>A2 Rev C • 전체 BOM</title>
<style>body{font:14px system-ui;margin:24px;color:#16313a}table{border-collapse:collapse}th,td{padding:9px;border-bottom:1px solid #ccd;min-width:48px}th{position:sticky;top:0;background:#183d49;color:white}td:nth-child(3),td:nth-child(12){min-width:230px}.A{background:#e6f6ec}.B{background:#fff6da}.X{background:#ffedeb}input,select{padding:8px;margin:8px}</style>
<h1>A2 Rev C · Case 05P / 스테레오 1대</h1>
<p>A: 기본 사양·치수 대조, 주문용 CSV (앰프 부품만 포함) · B: 검토용 후보, 발주 보류 · X: 미선정 또는 실측 필요 (보호 P1B 미선정 부품 등, 가격 제외) · 제작/출력: 별도 준비</p>
<p>전체 CSV는 업로드 금지. R4·R7은 부적합 후보 제외. Q1 연속 DC 안전동작영역, 퓨즈와 보호회로, 방열 및 절연 확인 전 운전 금지. 예비품 제외.</p>
<select onchange="filterRows()"><option value="">전체 상태</option>""" + ''.join(f'<option>{g}</option>' for g in ['A','B','X','제작','출력'])+"""</select><input placeholder="품번·위치 검색" oninput="filterRows()"><b></b> · 가격 있는 행만 합산 (기존 조사값, 실시간 아님, 배송·세금 별도)
<table><thead><tr>"""+''.join('<th>'+v+'</th>' for v in head)+"""</tr></thead><tbody>"""+body+"""</tbody></table>
<script>function filterRows(){let n=0,s=0,g=document.querySelector('select').value,q=document.querySelector('input').value.toLowerCase();for(const r of document.querySelectorAll('tbody tr')){r.hidden=!!((g&&r.className!==g)||!r.textContent.toLowerCase().includes(q));if(!r.hidden){n++;s+=Number(r.cells[10].textContent)}}document.querySelector('b').textContent=n+'행 / '+s.toLocaleString()+'원'}filterRows()</script></html>""",encoding='utf-8')
files.append(page)
z=D/'A2_RevC_Full_BOM.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
    for p in files:f.write(p,p.name)
with zipfile.ZipFile(z) as f:assert f.testzip() is None
