from design import *
import re,zipfile,xml.etree.ElementTree as ET
nets={(node.get('ref'),int(node.get('pin'))):net.get('name').lstrip('/') for net in ET.parse('A2_Protect.xml').findall('nets/net') for node in net.findall('node')}
assert nets=={(ref,k):v for ref,p in parts.items() for k,v in p[4].items()}
assert 'Found 0 DRC violations' in Path('drc.txt').read_text()
assert 'Found 0 unconnected pads' in Path('drc.txt').read_text()
assert 'Found 0 Footprint errors' in Path('drc.txt').read_text()
assert 'Errors 0  Warnings 0' in Path('erc.txt').read_text()
drill=Path('fab/A2_Protect-NPTH.drl').read_text()
assert 'T1C3.200' in drill
assert {(float(x)-100+91,float(y)-50+55) for x,y in re.findall(r'X([\d.]+)Y-([\d.]+)',drill)}=={(x,y) for x in (94.5,139.5) for y in (58.5,133.5)}
print('pins:',len(nets),'holes: 4')
def pack(out,files,root):
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as f:
        for p in files:
            if p.is_file():f.write(p,p.relative_to(root))
    with zipfile.ZipFile(out) as f:
        assert f.testzip() is None
        print(out,len(f.namelist()))
pack('A2_Protect_Gerber_review.zip',Path('fab').glob('*'),'fab')
case=Path('../Case')
cf=[*case.glob('STL/*.stl'),*[case/s for s in ['README.md','preview.html','case.py','viewer.template','validation.txt','SK85_mount.svg','DC_wiring.svg']]]
pack('../A2_RevC_Case.zip',cf,case)
os.chdir('..')
assert 'Found 0 DRC violations' in Path('drc.rpt').read_text()
assert 'Found 0 unconnected pads' in Path('drc.rpt').read_text()
assert 'Found 0 Footprint errors' in Path('drc.rpt').read_text()
assert 'Errors 0  Warnings 0' in Path('erc.rpt').read_text()
pack('A2_RevC_Gerber.zip',Path('fab').glob('*'),'fab')
files=[p for p in Path('Protection').glob('*') if p.suffix not in ('.kicad_prl','.tmp')]
files+=[Path(x) for x in ['A2_PCB_BOM.csv','positions.csv','erc.rpt','drc.rpt','A2_channel.net','DigiKey/A2_RevC_Full_BOM.html','README.md','Direct_DC.md','A2_RevC_Operation_KO.pdf','A2_RevC_Case.zip','DigiKey/A2_RevC_Full_BOM.zip','A2_RevC_Assembly_KO.pdf','Assembly.pdf','A2_RevC_Gerber.zip','A2_channel.kicad_sch','A2_channel.kicad_pro','A2_channel.kicad_pcb','A2_channel_tb.cir','A2_simulation.md','A2_channel.pdf','fp-lib-table','sym-lib-table']]
for folder in ['JLCPCB','A2.pretty','OPA551_PSPICE_AIO','Case','Protection/fab']:
    files.extend(p for p in Path(folder).glob('*') if not p.name.startswith('.'))
# The amplifier SPICE model is a separately distributed third-party file.
files=[p for p in files if 'OPA551_PSPICE_AIO' not in p.parts]
pack('A2_RevC_05P_review.zip',files,Path('.'))
