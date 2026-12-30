from design import *
import pcbnew as p,sys,math
b=p.BOARD()
def pt(x,y):return p.VECTOR2I_MM(x+100,y+50)
nets={}
def net(s):
    if s not in nets:
        nets[s]=p.NETINFO_ITEM(b,'/'+s)
        b.Add(nets[s])
    return nets[s]
def line(a,z,layer=p.Edge_Cuts):
    l=p.PCB_SHAPE(b);l.SetStart(pt(*a));l.SetEnd(pt(*z));l.SetLayer(layer);l.SetWidth(100000);b.Add(l)
for a,z in [((0,0),(52,0)),((52,0),(52,82)),((52,82),(0,82)),((0,82),(0,0))]:line(a,z)
pads=[]
lib='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
for ref,(val,fp,x,y,ns,_) in parts.items():
    group,foot=fp.split(':')
    f=p.FootprintLoad(lib+group+'.pretty',foot)
    f.SetFPID(p.LIB_ID(group,foot))
    f.SetReference(ref);f.SetValue(val);f.SetPosition(pt(x,y))
    f.SetPath(p.KIID_PATH('/'+uid(ref)))
    f.Value().SetVisible(False)
    t=f.Reference()
    t.SetTextSize(p.VECTOR2I_MM(.8,.8));t.SetTextThickness(125000)
    t.SetPosition(pt(x,y-1.6))
    if ref.startswith('H'):t.SetVisible(False);f.SetExcludedFromBOM(False)
    if ref in ['K1','U1','U2','U3','C10','J2','J3','J1']:
        dx,dy={'K1':(3.8,-2.7),'U1':(-2,-3.1),'U2':(0,-5.4),'U3':(0,-3.8),'C10':(14,-7.6)}.get(ref,(0,-2.4))
        t.SetPosition(pt(x+dx,y+dy))
    elif ref[0] in 'QD' or '2010' in fp or '1210' in fp:t.SetPosition(pt(x,y-2.25))
    if ref=='C1':t.SetPosition(pt(x+3.6,y-2.3))
    if ref in ('R25','R26'):
        f.SetOrientationDegrees(-90)
        t.SetTextAngleDegrees(0);t.SetPosition(pt(x,25))
    b.Add(f)
    for pad in f.Pads():
        s=ns[int(pad.GetNumber())] if ns else '#'
        if ns:pad.SetNet(net(s))
        pos=pad.GetPosition();size=pad.GetSize()
        pads.append((s,round(pos.x/1e6-100,4),round(pos.y/1e6-50,4),size.x/2e6,size.y/2e6,pad.GetDrillSize().x>0,ref))
def mark(x,y,s):
    t=p.PCB_TEXT(b);t.SetText(s);t.SetPosition(pt(x,y));t.SetLayer(p.F_SilkS);t.SetTextSize(p.VECTOR2I_MM(.85,.85));t.SetTextThickness(140000);b.Add(t)
mark(26,1.5,'A2  /  PROTECT   P1B')
mark(26,80.7,'L + R    36V')
for x,l in [(4,'L'),(48,'R')]:
    mark(x,10,l+' I/O')
    for i,t in enumerate(['IN','OUT']):mark(x+(3.6 if x==4 else -3.6),15+i*2.54,t)
mark(5,63,'1 +BUS');mark(5,65,'2 GND')
def trace(s,z,u,v,width):
    t=p.PCB_TRACK(b);t.SetNet(nets[s]);t.SetLayer([p.F_Cu,p.B_Cu][z]);t.SetStart(pt(*u));t.SetEnd(pt(*v));t.SetWidth(round(width*1e6));b.Add(t)
def via(s,u):
    t=p.PCB_VIA(b);t.SetNet(nets[s]);t.SetPosition(pt(*u));t.SetWidth(650000);t.SetDrill(300000);b.Add(t)
if 'route' in sys.argv:exec(Path('route.py').read_text())
zone=p.ZONE(b);zone.SetLayer(p.B_Cu);zone.SetNet(nets['GND']);zone.SetLocalClearance(300000);zone.SetMinThickness(250000)
zone.Outline().NewOutline()
for x,y in [(.65,.65),(51.35,.65),(51.35,81.35),(.65,81.35)]:zone.Outline().Append(pt(x,y))
b.Add(zone)
p.SaveBoard(name+'.kicad_pcb',b)
