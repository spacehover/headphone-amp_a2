"""One stereo protection board. Board coordinates mm, looking at component side."""
from pathlib import Path
import os,csv,uuid
os.chdir(Path(__file__).parent)
name='A2_Protect'
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,name+'/'+s))
parts={}
def part(r,v,fp,x,y,nets,pins='',nums=None):
    ns=nets.split()
    assert len(ns)==len(pins.split() or ns)
    parts[r]=(v,fp,x,y,dict(zip(nums or range(1,len(ns)+1),ns)),pins.split() or ['1','2'])
def hdr(n,x,y,nets):
    k=len(nets.split())
    part('J'+str(n),['','BUS','LEFT','RIGHT'][n],f'Connector_PinHeader_2.54mm:PinHeader_1x0{k}_P2.54mm_Vertical',x,y,nets,'+BUS 0V' if n==1 else 'IN OUT')
def r(n,v,x,y,nets):part('R'+str(n),v,'Resistor_SMD:R_0805_2012Metric',x,y,nets)
def cap(n,v,x,y,nets,size='0805_2012'):part('C'+str(n),v,'Capacitor_SMD:C_'+size+'Metric',x,y,nets)
def diode(n,v,x,y,nets):part('D'+str(n),v,'Diode_SMD:D_SOD-123',x,y,nets,'K A')
def mos(n,x,y,nets):part('Q'+str(n),'2N7002','Package_TO_SOT_SMD:SOT-23',x,y,nets,'G S D')
hdr(1,4,57,'BUS GND')
hdr(2,4,15,'L_COM L_NO')
hdr(3,48,15,'R_COM R_NO')
part('K1','G5V-2 DC12','Relay_THT:Relay_DPDT_Omron_G5V-2',22,6,'V12 COIL L_COM L_NC L_NO R_COM R_NC R_NO','A1 A2 COM_L NC_L NO_L COM_R NC_R NO_R',[1,16,4,6,8,13,11,9])
part('U1','R-78HB12-0.5','Converter_DCDC:Converter_DCDC_RECOM_R-78HB-0.5_THT',11,56,'BUS GND V12','IN GND OUT')
cap(1,'1u 100V',10,51,'BUS GND','1210_3225')
cap(2,'10u 25V',17,51,'V12 GND','1210_3225')
part('U2','LM339B','Package_SO:SOIC-14_3.9x8.7mm_P1.27mm',26,36,
'OK OK V12 LO L_DC L_DC HI R_DC HI LO R_DC GND OK OK',
'B_OUT A_OUT VCC A- A+ B- B+ D- D+ C- C+ GND C_OUT D_OUT')
# LM339 pin map checked against TI SOIC top view
part('U3','LM393B','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',28,55,
'OK HI UV GND TIME HI GATE V12','A_OUT A- A+ GND B+ B- B_OUT VCC')
cap(3,'100n',19.5,34,'V12 GND')
cap(4,'100n',33.5,51,'V12 GND')
for i,s in enumerate('LR'):
    x=[10,42][i];m=i*4
    r(1+m,'196k',x,25,s+'_COM '+s+'_LP')
    r(2+m,'100k',x,29,'V12 '+s+'_LP')
    r(3+m,'68k',x,33,'GND '+s+'_LP')
    cap(5+2*i,'4.7u 50V',x,37,'GND '+s+'_LP','1210_3225')
    r(4+m,'100k',x,41,s+'_LP '+s+'_DC')
    cap(6+2*i,'2.2u 50V',x,45,'GND '+s+'_DC','1210_3225')
r(9,'20k',19,39,'V12 HI')
r(10,'301R',24,43,'HI LO')
r(11,'10k',31,43,'LO GND')
r(12,'71.5k',19,47,'BUS UV')
r(13,'10k',25,47,'UV GND')
cap(9,'10n',31,47,'UV GND')
r(14,'10k',35,32,'V12 OK')
mos(1,37,57,'OK GND RESET')
r(15,'47k',43,55,'V12 RESET')
mos(2,38,63,'RESET GND DIS')
r(16,'100R',32,63,'DIS TIME')
r(17,'2.7M',23,59,'V12 TIME')
r(18,'3.9M',24,63,'TIME GND')
part('C10','10u film 5%','Capacitor_THT:C_Rect_L29.0mm_W13.0mm_P27.50mm_MKT',12,73,'TIME GND')
r(19,'15k',43,52,'V12 GATE')
r(20,'220k',35,28.5,'GATE GND')
diode(1,'B5819W',34,36,'OK GATE')
mos(3,36,8,'GATE GND COIL')
diode(2,'1N4148W',35,14,'CLAMP COIL')
diode(3,'BZT52C12',35,20,'CLAMP V12')
r(21,'4.7k',12,9,'V12 LED')
part('D4','GREEN','LED_SMD:LED_0805_2012Metric',12,14,'COIL LED','K A')
for i,(x,y) in enumerate([(3.5,3.5),(48.5,3.5),(3.5,78.5),(48.5,78.5)]):
    part('H'+str(i+1),'M3','MountingHole:MountingHole_3.2mm_M3',x,y,'')
diode(5,'1N4148W',14,19,'LED COIL')
r(22,'1M',19,43,'UV OK')
for ref,x,side in [('R23',16,'L'),('R24',36,'R')]:
    part(ref,'390R 0.75W','Resistor_SMD:R_2010_5025Metric',x,24,side+'_NO GND')

# Keep the power resistor bodies outside the central sensing and timer area.
for ref,xx in {'R1':13,'R2':13,'R3':13,'C5':13,'R4':13,'C6':13,'C1':13.5,'C2':19,
               'R5':39,'R6':39,'R7':39,'C7':39,'R8':39,'C8':39,'R19':39}.items():
    val,fp,_,yy,ns,pn=parts[ref]
    parts[ref]=(val,fp,xx,yy+(2.5 if yy<=45 else 0),ns,pn)
for ref,x,side in [('R25',5.5,'L'),('R26',46.5,'R')]:
    part(ref,'47R 5W','Resistor_THT:R_Axial_Power_L25.0mm_W9.0mm_P30.48mm',x,21.5,side+'_NC GND')
