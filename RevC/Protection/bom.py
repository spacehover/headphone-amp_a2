from design import *
from collections import defaultdict
items=defaultdict(list)
for ref,(val,fp,x,y,ns,_) in parts.items():
    if ref.startswith('H'):continue
    note=''
    if ref[0]=='R':note='0.1% thin film' if int(ref[1:])<=13 else '1%, check working voltage and pulse'
    if ref[0]=='C':note='X7R >=25V unless specified; verify effective capacitance at bias'
    note={'C10':'Low leakage polyester film >=25V, P27.5, max 29x13x25 mm; verify real body',
    'K1':'Omron standard G5V-2 12V 288 ohm, not latching. Verify NC/NO and DC interruption',
    'U1':'RECOM SIP3 positive, 17-72V input. Check no-load regulation and ripple',
    'U2':'TI LM339B SOIC14; verify offset and bias','U3':'TI LM393B SOIC8; verify offset and bias',
    'Q2':'Confirm worst-case timer leakage, pin 1=G 2=S 3=D',
    'D1':'Schottky SOD-123; check clamp voltage','D3':'12V Zener SOD-123 check relay pulse energy'}.get(ref,note)
    if ref in ['J2','J3']:val='IN / OUT'
    if ref in ('R25','R26'):note='SQP500JB-47R candidate; verify >=0.7 J, repeated pulses, temperature and body clearance'
    items[val,fp,note].append(ref)
with open('Protection_BOM.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['Reference','Specification','Qty','Footprint','Review before ordering'])
    for (v,fp,note),refs in items.items():w.writerow([' '.join(refs),v,len(refs),fp,note])
    w.writerows([['PCB','A2_Protect P1B',1,'52x82x1.6 mm','Two layers'],['Mount','M3x6 + insulating washer',4,'','Trial fit in 05P bosses'],['PWR','2 way 2.54 mm female harness',1,'','Independent pair from +BUS and star'],['IO links','2 way 2.54 mm female housing with contacts',2,'','1 from amp J2-1; 2 to jack TIP or RING. Not a straight cable.']])
assert len({r for refs in items.values() for r in refs})==len(parts)-4
print('populated:',len(parts)-4)
