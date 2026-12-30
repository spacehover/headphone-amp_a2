"""Generate the single-sheet, fully wired P1B drawing. Units: 50 mil, y down."""
from design import *
from collections import defaultdict
root=uid('root')
lib=[];items=[];ends=defaultdict(set);lines=defaultdict(list);labels={}
def mm(n):return round(n*1.27,4)
def xy(x,y):return f'{mm(x)} {mm(y)}'
def fx(s=1.27):return f'(effects(font(size {s} {s})))'
stroke='(stroke(width 0.254)(type default))'
def poly(*points):
    return '(polyline(pts'+''.join(f'(xy {xy(x,-y)})' for x,y in points)+')'+stroke+'(fill(type none)))'
def rect(w,h):return f'(rectangle(start {xy(-w,h)})(end {xy(w,-h)}){stroke}(fill(type background)))'
def prop(k,v,x,y,hide=False):
    return f'(property "{k}" "{v}"(at {xy(x,y)} 0)(effects(font(size 1.27 1.27))'+('(hide yes)' if hide else '')+'))'
def place(r,x,y,shape,ports,tx,ty,hide=False):
    v,fp,_,_,ns,names=parts[r]
    assert set(ports)==set(ns),r
    pp='';inst=''
    for (num,net),label in zip(ns.items(),names):
        a,b,angle,length=ports[num]
        ends[net].add((x+a,y+b))
        tp='open_collector' if label.endswith('_OUT') else 'passive'
        if hide:label='~'
        pp+=f'(pin {tp} line(at {xy(a,-b)} {angle})(length {mm(length)})(name "{label}" {fx(1.15)})(number "{num}" {fx(1.05)}))'
        inst+=f'(pin "{num}"(uuid "{uid(r+":"+str(num))}"))'
    def props(a,b,d):
        return prop('Reference',r,a+tx,b+d*ty)+prop('Value',v,a+tx,b+d*(ty+2))+prop('Footprint',fp,a,b,True)+prop('Datasheet','',a,b,True)
    opt='(pin_numbers(hide yes))' if hide and r!='K1' else ''
    lib.append(f'(symbol "Protect:{r}" {opt}(pin_names(offset 0.8))(in_bom yes)(on_board yes)'+props(0,0,-1)+f'(symbol "{r}_0_1"{shape})(symbol "{r}_1_1"{pp}))')
    items.append(f'(symbol(lib_id "Protect:{r}")(at {xy(x,y)} 0)(unit 1)(in_bom yes)(on_board yes)(dnp no)(uuid "{uid(r)}")'+props(x,y,1)+inst+f'(instances(project "{name}"(path "/{root}"(reference "{r}")(unit 1)))))')
def passive(r,x,y,h=False,flip=False,dx=6):
    a,b=((-4,0,0,2),(4,0,180,2)) if h else ((0,-4,270,2),(0,4,90,2))
    shape=rect(2,.8) if h else rect(.8,2)
    if r[0]=='C':
        shape=poly((0,-2),(0,-.45))+poly((0,.45),(0,2))
        for j in [-.45,.45]:shape+=poly((-1.6,j),(1.6,j))
    if r[0]=='D':
        k=-1 if flip else 1
        shape=poly((0,-2),(0,-1.2))+poly((0,1.2),(0,2))
        shape+=poly((-1.4,1.2*k),(1.4,1.2*k),(0,-1.2*k),(-1.4,1.2*k))
        shape+=poly((-1.5,-1.2*k),(1.5,-1.2*k))
        if r=='D3':shape+=poly((-1.5,-.5*k),(-1.5,-1.2*k))+poly((1.5,-1.2*k),(1.5,-1.9*k))
        if r=='D4':
            for j in (-1,0):shape+=poly((2,j),(3.3,j-1.3),(2.6,j-1.3))
    place(r,x,y,shape,{1:b if flip else a,2:a if flip else b},0 if h else dx,-4 if h else -1,True)
def fet(r,x,y):
    shape=poly((-2,-1.5),(-2,1.5))+poly((0,-2),(0,-1.3),(-1,-1.3),(-1,1.3),(0,1.3),(0,2))
    shape+=poly((-1,0),(0,0),(0,1.3))+poly((-.45,-.4),(-1,0),(-.45,.4))
    place(r,x,y,shape,{1:(-5,0,0,3),2:(0,5,90,3),3:(0,-5,270,3)},5,-1,True)
def wire(n,*pts):
    for a,b in zip(pts,pts[1:]):
        assert (a[0]==b[0]) != (a[1]==b[1]),(n,a,b)
        lines[n].append((a,b))
def label(n,x,y):labels[n]=(x,y)
def v(r,x,y,top,bottom,flip=False,dx=6):
    passive(r,x,y,flip=flip,dx=dx)
    ns=parts[r][4]
    wire(ns[2 if flip else 1],(x,top),(x,y-4))
    wire(ns[1 if flip else 2],(x,y+4),(x,bottom))
def title(x,y,t,size=1.8):
    items.append(f'(text "{t}"(exclude_from_sim no)(at {xy(x,y)} 0)(effects(font(size {size} {size})(bold yes))(justify left bottom))(uuid "{uid(t)}"))')
title(14,16,'A2    /    P1B      •      STEREO HEADPHONE PROTECTION',2.6)
title(143,16,'01    DELAY   /   RESET   /   GATE')
title(233,16,'02    DPDT RELAY   /   COIL DRIVER')
title(22,115,'03    THRESHOLDS   /   WINDOW DETECTOR')
title(166,115,'04    DC FILTERS')
title(272,115,'05    AUDIO I/O')
# Common supplies. The two returns are physically joined on the left.
place('J1',21,29,rect(5,5),{1:(9,-3,180,4),2:(-9,3,0,4)},0,-9)
wire('BUS',(30,26),(43,26));label('BUS',33,26)
wire('GND',(12,32),(12,197),(288,197))
wire('GND',(12,99),(305,99))
place('U1',55,26,rect(8,5),{1:(-12,0,0,4),2:(0,9,90,4),3:(12,0,180,4)},0,-9)
wire('GND',(55,35),(55,99))
wire('V12',(67,26),(296,26));label('V12',81,26)
v('C1',39,46,26,99,dx=7)
v('C2',72,50,26,99)
v('R12',32,47,26,57,dx=-7)
v('R13',29,77,57,99,dx=-6)
v('C9',47,77,57,99,dx=-6)
wire('UV',(29,57),(104,57));label('UV',58,57)
# U3 A monitors UV. U3 B releases the gate after TIME rises.
place('U3',118,68,rect(10,16),{
  1:(14,-11,180,4),2:(-14,-5,0,4),3:(-14,-11,0,4),4:(0,20,90,4),
  5:(14,10,180,4),6:(-14,4,0,4),7:(14,1,180,4),8:(0,-20,270,4)},-7,-22)
wire('V12',(118,26),(118,48));wire('GND',(118,88),(118,99))
v('C4',100,49,26,99,dx=-6)
passive('R22',86,40,h=True)
wire('UV',(63,57),(63,40),(82,40))
wire('OK',(90,40),(142,40),(142,57))
wire('OK',(132,57),(157,57),(157,61),(163,61));label('OK',146,57)
v('R14',150,41,26,57,dx=-4)
wire('HI',(82,143),(82,63),(104,63));wire('HI',(82,72),(104,72))
# Delay
fet('Q1',168,61);fet('Q2',188,61)
v('R15',168,42,26,56)
wire('RESET',(168,56),(178,56),(178,61),(183,61));label('RESET',170,56)
for x in (168,188):wire('GND',(x,66),(x,99))
v('R16',188,46,35,56,True,dx=5)
label('DIS',188,54)
v('R17',207,31,26,37)
wire('TIME',(188,35),(198,35),(198,37),(215,37))
wire('TIME',(198,37),(198,78),(132,78));label('TIME',174,78)
v('R18',207,57,37,99,dx=-4)
v('C10',215,69,37,99,dx=6.5)
wire('GATE',(132,69),(137,69),(137,90),(293,90),(293,84),(300,84))
v('D1',142,69,57,90)
v('R19',159,42,26,90,dx=4)
passive('R20',178,94);wire('GND',(178,98),(178,99))
label('GATE',219,90)
# K1: both contact sets shown at rest. All pin numbers match the footprint.
shape=rect(17,17)+poly((-6,-11),(6,-11),(6,-7),(-6,-7),(-6,-11))
shape+=poly((17,-13),(-10,-13),(-10,-9),(-6,-9))
shape+=poly((6,-9),(10,-9),(10,-5),(17,-5))
for x in (-9,9):
    shape+=poly((x-6,17),(x-6,5))
    shape+=poly((x,17),(x,0),(x-6,5))+poly((x+6,17),(x+6,5))
ports={1:(21,-13,180,4),16:(21,-5,180,4)}
for i,n in enumerate([6,4,8,11,13,9]):ports[n]=(-15+i*6,21,90,4)
place('K1',249,54,shape,ports,0,-24,True)

for x in (234,252):
    for j,t in enumerate(('NC','C','NO')):title(x+6*j-1,58 if j!=1 else 53,t,1.15)

wire('V12',(270,41),(273,41),(273,26))
wire('COIL',(270,49),(273,49),(273,66),(312,66));label('COIL',290,66)
v('D3',279,36,26,46,True)
v('D2',279,56,46,66)
label('CLAMP',279,47)
v('R21',296,36,26,46)
wire('LED',(296,46),(312,46));label('LED',301,46)
v('D4',296,56,46,66,True,dx=7)
v('D5',312,58,46,66,dx=5)
fet('Q3',305,84)
wire('COIL',(305,66),(305,79));wire('GND',(305,89),(305,99))
# References and four open-collector outputs
wire('V12',(227,26),(227,119),(64,119))
v('R9',64,131,119,143)
v('R10',64,158,143,175)
v('R11',64,187,175,197)
wire('HI',(64,143),(98,143));label('HI',70,143)
wire('HI',(82,143),(82,171),(98,171))
wire('LO',(64,175),(88,175),(88,151),(98,151));label('LO',70,175)
wire('LO',(88,175),(88,179),(98,179))
wire('OK',(154,57),(154,107),(94,107),(94,183))
for y in (139,155,167,183):wire('OK',(94,y),(98,y))
ports={3:(0,-28,270,4),12:(0,28,90,4)}
for n,y in [(1,139),(7,143),(4,151),(2,155),(14,167),(9,171),(10,179),(13,183)]:
    ports[n]=(-16,y-161,0,4)
for n,y in [(6,139),(5,147),(8,171),(11,179)]:ports[n]=(16,y-161,180,4)
place('U2',114,161,rect(12,24),ports,-8,-33)
wire('V12',(114,119),(114,133));wire('GND',(114,189),(114,197))
v('C3',140,130,119,197)
wire('GND',(140,161),(219,161),(219,197))
for i,s in enumerate('LR'):
    y=143+32*i;g=161 if not i else 197
    com=240+i*18;label(s+"_NC",com-6,130)
    wire(s+'_COM',(com,75),(com,y),(296,y))
    wire(s+'_COM',(209,y),(com,y));label(s+'_COM',224,y)
    wire(s+'_NO',(com+6,75),(com+6,y+8),(296,y+8));label(s+'_NO',266,y+8)
    v('R'+str(25+i),com-6,189,75,197)
    v('R'+str(23+i),274+14*i,191,y+8,197,dx=7)
    place('J'+str(2+i),307,y+4,rect(7,7),{1:(-11,-4,0,4),2:(-11,4,0,4)},0,-11)
    passive('R'+str(1+4*i),205,y,True,True)
    wire(s+'_LP',(201,y),(175,y));label(s+'_LP',187,y)
    v('R'+str(2+4*i),191+6*i,y-11+3*i,119 if not i else 158,y,dx=-6)
    if i:wire('V12',(213,119),(213,158),(197,158))
    v('R'+str(3+4*i),191,y+10,y,g,True)
    v('C'+str(5+2*i),178,y+10,y,g,True,dx=6)
    passive('R'+str(4+4*i),171,y,True,True)
    wire(s+'_DC',(167,y),(135,y));label(s+'_DC',146,y)
    wire(s+'_DC',(130,y-4),(135,y-4),(135,y+4),(130,y+4))
    v('C'+str(6+2*i),156,y+10,y,g,True)
label('GND',44,197)
for i in range(4):place('H'+str(i+1),21+i*10,183,'(circle(center 0 0)(radius 2)'+stroke+'(fill(type none)))',{},0,4)
title(16,160,'M3   /   NPTH')
title(16,209,'J1   1 = +BUS    2 = STAR GND       |       J2 / J3   1 = FROM AMP J2-1    2 = TO TIP / RING',1.55)
title(16,215,'Do not connect AMP J2-2.   Jack sleeve returns directly to the star point.',1.5)
title(16,221,'Solid dots indicate electrical junctions. Each net name appears only once.',1.4)
# Split only at same-net taps. Check physical connectivity without labels.
def on(p,a,b):
    return all(min(l,r)<=v<=max(l,r) for v,l,r in zip(p,a,b))
def emit():
    edges={};nodes={}
    for n,segs in lines.items():
        pts=ends[n]|{p for seg in segs for p in seg}
        graph=defaultdict(set)
        for a,b in segs:
            cut=sorted(p for p in pts if on(p,a,b))
            for u,v in zip(cut,cut[1:]):
                graph[u].add(v);graph[v].add(u)
                edges[u,v]=n
        for p in pts:
            assert p not in nodes, ('short',p,n,nodes.get(p))
            nodes[p]=n
            assert len(graph[p])+(p in ends[n])>=2, ('open',n,p)
            if len(graph[p])+(p in ends[n])>=3:
                items.append(f'(junction(at {xy(*p)})(diameter 0)(color 0 0 0 0)(uuid "{uid(str(p))}"))')
        seen=set();q=[next(iter(pts))]
        while q:
            p=q.pop()
            if p not in seen:seen.add(p);q.extend(graph[p])
        assert seen==pts, ('split',n,pts-seen)
        x,y=labels[n]
        assert any(on((x,y),a,b) for a,b in segs),n
        items.append(f'(label "{n}"(at {xy(x,y)} 0)(effects(font(size 1.2 1.2))(justify left bottom))(uuid "{uid("net"+n)}"))')
    assert set(ends)==set(lines)==set(labels)
    for (a,b),n in edges.items():
        for p,k in nodes.items():
            assert k==n or not on(p,a,b), ('collision',p,k,n)
        items.append(f'(wire(pts(xy {xy(*a)})(xy {xy(*b)}))(stroke(width 0)(type default))(uuid "{uid(str((a,b)))}"))')
    print(len(lib),'symbols',len(edges),'wires',len(labels),'nets')
emit()
assert len(lib)==len(parts)
P=Path
P('Protect.kicad_sym').write_text('(kicad_symbol_lib(version 20231120)(generator kicad_symbol_editor)\n'+'\n'.join(lib).replace('"Protect:','"')+')')
P(name+'.kicad_sch').write_text(f'(kicad_sch(version 20231120)(generator eeschema)(uuid "{root}")(paper "A3")(title_block(title "A2 Stereo Protection")(rev "P1B"))(lib_symbols\n'+'\n'.join(lib)+')\n'+'\n'.join(items)+'(sheet_instances(path "/"(page "1"))))')
