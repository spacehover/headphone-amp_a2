"""A2 Rev C stereo case, mm. Run with Python + manifold3d 4 + numpy."""
from pathlib import Path
import sys,math,struct,collections,json,base64,re
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'.a2-cad'))
import numpy as np
from manifold3d import Manifold as M, CircularQuality
quality=CircularQuality(segments=32)
OUT=D/'STL'; OUT.mkdir(exist_ok=True)
# Panel-mount bushing cutouts, NOT plug diameters. 0 = blank.
VOL,HP,RCA,DC=7.4,10.0,4.0,4.0
PILOT=2.6
W,H=164,72
# SK 85 75 SA: front-to-back, vertical extrusion, outward depth, base
SY,SZ,SL,SH,SD,BASE=14,18,160,75,40,10
MY=(SY+10,SY+SL-10)
MZ=(SZ+15,SZ+42)
PAD=0.30
EDGE=3+1.67-PAD # PCB edge outside the side-wall plane
def sx(right,x):
    return W-x if right else x
def cover(right):
    return [(x,y) for x in (8,156) for y in (12,175)]+[(sx(right,156),93.5)]
face=[(x,z) for x in (8,156) for z in (11,61)]
def amp(right):
    return [(sx(right,x-EDGE),y) for x in (5,79) for y in (39,149)]
FUSE=4.0 # panel holder pilot
def ports(right):
    # local x from front left of the corresponding tray
    return [(80,DC,12.4,'DC','222b31'),(43,FUSE,13.0,'FUSE','25292a')] if right else [
        (54,RCA,10.4,'L','f6f6ee'),(86,RCA,10.4,'R','ce3830')]
def box(x,y,z,a,b,c):return M.cube((a,b,c)).translate((x,y,z))
def rod(x,y,z,d,h,axis='z'):
    return M.cylinder(h,d/2,quality=quality).rotate({'x':(0,90,0),'y':(-90,0,0),'z':(0,0,0)}[axis]).translate((x,y,z))
def slot(x,y,z,w,length,h):
    return rod(x,y,z,w,h) + box(x-w/2,y,z,w,length,h) + rod(x,y+length,z,w,h)
def union(seq):
    while len(seq)>1:seq=[a+b for a,b in zip(seq[::2],seq[1::2])]+(seq[-1:] if len(seq)%2 else [])
    return seq[0]
protect_holes=[(x,y) for x in (94.5,139.5) for y in (58.5,133.5)]
def tray(right):
    inner=0 if right else 149
    def side(x,width):return W-width-x if right else x
    pos=[box(side(-5,169),3,0,169,181,3.6),box(side(0,3),3,0,3,181,10)]
    neg=[]
    for x,y in cover(right):
        pos.append(box(x-6,y-6,0,12,12,H))
        neg.append(rod(x,y,57,PILOT,17))
    for x in [0,149]:
        pos.extend([box(x,170,0,15,14,H),box(x,3,0,15,14,H)])
    for x,z in face:
        neg.extend([rod(x,1,z,PILOT,14,'y'),rod(x,172,z,PILOT,14,'y')])
    # Heatsink screws enter from inside the tray.
    for y in MY:
        pos.append(box(side(0,6),y-7,0,6,14,H))
        for z in MZ:neg.append(rod(side(-1,8),y,z,3.7,8,'x'))
    for y in (36,93.5):
        pos.append(box(inner,y-6,0,15,12,30))
        neg.append(rod(inner-1,y,16,3.6,17,'x'))
    for y in (10,177):neg.append(rod(inner-1,y,36,3.6,17,'x'))
    for x,y in amp(right):
        pos.extend([rod(x,y,0,8,14),rod(x,y,0,10,5)])
        neg.append(rod(x,y,1.8,PILOT,14))
    for x in range(12,72,8):
        for y in (44,79,114):neg.append(slot(sx(right,x),y,-1,4,26,6))
    for x in range(100,134,8):
        for y in (68,100):neg.append(slot(sx(right,x),y,-1,4,18,6))
    if right:
        for x in (22,73):
            for y in (62,99):neg.append(slot(x,y,-1,4,12,6))
    else:
        for x,y in protect_holes:
            pos.append(rod(x,y,0,8,7))
            neg.append(rod(x,y,1,PILOT,7))
    return union(pos)-union(neg)
def lid(right):
    if right:return lid(False).rotate((0,0,180)).translate((W,187,0))
    neg=[rod(x,y,-1,3.6,6) for x,y in cover(right)]
    for x in range(22,144,8):
        for y,length in [(23,24),(61,25),(112,16+int(9*math.sin((x-22)*math.pi/120))),(150,23)]:
            neg.append(slot(x,y,-1,4,length,6))
    return box(0,0,0,W,187,3)-union(neg)
def rear(right,trial=False):
    # Print with the rear face up. Reverse x to read labels from behind.
    plate=panel(right,True)
    glyph={'F':'111100110100100','U':'101101101101111','S':'111100111001111','E':'111100110100111','L':'100100100100111','R':'110101110101101','D':'110101101101110',
           'C':'111100100100111','3':'111001111001111','6':'111100111101111','V':'101101101101010'}
    for x,pilot,dia,label,_ in ports(right):
        size=dia if trial else pilot
        if size:plate-=rod(W-x,36,-1,size,5)
        word='DC 36V' if label=='DC' else label
        for j,char in enumerate(word):
            for k,v in enumerate(glyph.get(char,'')):
                if v=='1':
                    plate-=box(W-x+(4*j-2*len(word)+0.5+k%3)*1.55,52-1.55*(k//3),2.25,1.58,1.58,1)
    return plate
def panel(right,blank=False):
    # print back down, engraved face up; map (x,z,t) to (x,3-t,z)
    cut=[rod(x,z,-1,3.6,6) for x,z in face]
    if not blank:
        x=45 if right else 119
        dia=HP if right else VOL
        if dia:cut.append(rod(x,36,-1,dia,6))
        if right:
            for j in range(3):cut.append(box(104,30+5*j,2.2,36-7*j,1.5,2))
        else:
            for i in range(23):
                a=math.radians(-42+12*i)
                cut.append(rod(x+23*math.cos(a),36+23*math.sin(a),2.2,2 if i%5==1 else 1.25,2))
            # engraved A2
            for i,j in [(0,0),(0,1),(0,2),(0,3),(1,4),(2,4),(3,0),(3,1),(3,2),(3,3),(1,2),(2,2),
                        (5,4),(6,4),(7,4),(8,4),(8,3),(8,2),(7,2),(6,2),(5,2),(5,1),(5,0),(6,0),(7,0),(8,0)]:
                cut.append(box(26+i*3.5,27+j*3.5,2.2,3.1,3.1,2))
    return box(0,0,0,W,H,3)-union(cut)
def export(name,m):
    assert len(m.decompose())==1 and m.volume()>0,(name,m.status())
    m=m.translate(tuple(-v for v in m.bounding_box()[:3]))
    mesh=m.to_mesh();v=mesh.vert_properties[:,:3];t=mesh.tri_verts
    a=v[t];n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
    lengths=np.linalg.norm(n,axis=1)
    assert lengths.min()>0,(name,lengths.min())
    n/=lengths[:,None]
    arr=np.zeros(len(t),dtype=[('n','<f4',3),('v','<f4',(3,3)),('unused','<u2')])
    arr['v']=a;arr['n']=n
    f=OUT/(name+'.stl')
    f.write_bytes(name.encode().ljust(80)+struct.pack('<I',len(t))+arr.tobytes())
    xyz=np.frombuffer(f.read_bytes(),dtype=arr.dtype,offset=84)['v']
    _,idx=np.unique(xyz.reshape(-1,3),axis=0,return_inverse=True)
    idx=idx.reshape(-1,3)
    edges=collections.Counter((int(u),int(v)) for tri in idx for u,v in zip(tri,np.roll(tri,-1)))
    assert all(c==1 and edges[b,a]==1 for (a,b),c in edges.items()),name
    print(name,tuple(round(i,2) for i in m.bounding_box()[3:]),len(t),'triangles',round(m.volume()/1000,1),'cm3')
L,R=tray(False),tray(True)
top=lid(False);PL,PR=panel(False),panel(True)
for name,m in [('01_left',L),('02_right',R),('03_lid_print_2',top),('04_volume',PL),('05_headphone',PR),('optional_blank',panel(False,True))]:
    export(name,m)
for i,tag in enumerate(['rca','dc']):
    export('07_rear_'+tag+'_pilot',rear(i))
    export('optional_rear_'+tag+'_trial',rear(i,True))
test=box(0,0,0,150,22,3)+rod(9,11,0,9,14)
for x,d in [(9,PILOT),(24,3.6),(38,4),(53,VOL),(72,HP),(92,10.4),(115,12.4),(137,13.0)]:
    if d:test-=rod(x,11,-1,d,17)
export('00_fit_test',test)
export('06_foot_print_8',rod(0,0,0,18,10))
# RC carrier on the existing right tray tie slots; all coordinates in tray space.
mounts=[(x,y) for x in (22,73) for y in (65,109)]
terminals=[(63,62),(63,96),(31,117),(61,117)]
def carrier():
    base=box(17,51,3.6,61,72,4)
    # Open trough; 0.4 mm radial allowance for sleeve/shim.
    for y in (60,78,91):
        base+=box(27,y,7,24,4,7)-rod(39,y-1,19,22.8,6,'y')
    for y in (72,86):
        base-=box(24,y-2,3,30,4,2.2)
        for x in (24,50):base-=box(x,y-2,3,4,4,7)
    for x,y in mounts:base-=rod(x,y,3,3.6,6)
    for x,y in terminals:
        base+=rod(x,y,7,9,10)
        base-=rod(x,y,8,PILOT,11)
    # Slots for cable strain relief and air below the two axial resistors.
    for x in (60,67):base-=slot(x,71,3,3.5,16,6)
    for x in (39,47,55):base-=slot(x,111,3,3.5,7,6)
    # CF2 film capacitor: leads upward, body in a shallow insulating pocket.
    stand=box(33,97,7,12,8,8)-box(34.9,99.2,11,8.2,3.6,6)
    return base+stand
rc=carrier()
export('08_RC_carrier',rc)
# Virtual assembly: check envelopes, holes and print geometry.
scene=[]
def item(shape,color,offset=(0,0,0),group=0):
    mesh=shape.to_mesh()
    xyz=mesh.vert_properties[mesh.tri_verts,:3].astype('f4')
    normals=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-12)
    packed=np.concatenate([xyz,np.repeat(normals[:,None,:],3,axis=1)],axis=2).astype('<f4')
    scene.append([base64.b64encode(packed.tobytes()).decode(),color,offset,group])
def cyl(x,y,z,d,h):return rod(x,y,z,d,h)
def plate(x,y,z,w,d,holes):
    return box(x,y,z,w,d,1.6)-union([rod(a,b,z-1,3.2,4) for a,b in holes])
def check(a,b):
    assert (a^b).volume()<1e-5,(a.bounding_box(),b.bounding_box())
for i,(traypart,panelpart) in enumerate([(L,PL),(R,PR)]):
    dx=i*W
    def add(s,col,offs=(0,0,0),group=0):item(s.translate((dx,0,0)),col,offs,group)
    sign=1 if i else -1
    lid3=lid(i).translate((0,0,H))
    front=panelpart.rotate((90,0,0)).translate((0,3,0))
    back=rear(i).rotate((90,0,180)).translate((W,184,0))
    board=plate(W+EDGE-84 if i else -EDGE,34,14,84,120,amp(i))
    face_x=W+3 if i else -3
    sink=box(face_x if i else face_x-BASE,SY,SZ,BASE,SL,SH)
    for y in MY:
        for z in MZ:
            # Blind M3 tap envelope, not a drill diameter.
            sink-=rod(face_x-1 if i else face_x-6,y,z,3,7,'x')
    # Fins schematic; use full extrusion envelope for interference checks.
    outer=face_x if i else face_x-SD
    for y in range(SY+3,SY+SL,8):
        sink+=box(face_x+BASE if i else outer,y,SZ,SD-BASE,2,SH)
    envelope=box(outer,SY,SZ,SD,SL,SH)
    assert sink.bounding_box()==envelope.bounding_box()
    for part in (traypart,lid3,front,board,back):check(envelope,part)
    print('SK85 160x75x40 clearance OK; M3 from front/bottom:',[(y-SY,z-SZ) for y in MY for z in MZ])
    parts=[traypart,lid3,front,board,sink,back]
    if i:
        for x,y in mounts:
            bolt=rod(x,y,-1,3.4,10)
            check(traypart,bolt);check(rc,bolt)
        elements=[(rc,'ba8852'),(rod(39,59,19,22,37,'y'),'233e59'),
                  (rod(63,71.865,21,4.24,14.27,'y'),'99cda9'),
                  (rod(40.05,117,21,4.2,11.9,'x'),'68b5d1'),
                  (box(35.4,99.75,11,7.2,2.5,8),'c54233')]
        for part,col in elements:
            parts.append(part)
            add(part,col,(0,0,24),3)
        for y in (72,86):
            strap=rod(39,y-1.25,19,23.2,2.5,'y')-rod(39,y-2,19,22,4,'y')
            add(strap,'151e21',(0,0,24),3)
        for x,y in terminals+mounts:
            add(rod(x,y,17 if (x,y) in terminals else 7.6,5.6,2),'bfc4c6',(0,0,24),3)
        for y in (62,96):add(rod(63,min(y,84),21,0.8,12,'y'),'d9c3a2',(0,0,24),3)
        for x in (31,51):add(rod(x,117,21,.8,10,'x'),'d9c3a2',(0,0,24),3)
        print('RC: 4 tray slots and carrier bores aligned')
    else:
        # P1 PCB local origin at (91,55); J1 near right, coil at front
        guard=plate(91,55,7,52,82,protect_holes)
        parts.append(guard)
        add(guard,'155a83',(0,0,24),3)
        for x,y in protect_holes:
            check(guard,rod(x,y,6,3.1,5))
            check(traypart,rod(x,y,1.2,2.5,6))
            add(cyl(x,y,8.6,5.5,2),'d2dce4',(0,0,24),3)
        for x,y,w,h,z,c in [(20.5,4.5,10.5,20.6,12,'e3bd72'),(7.5,53.7,12,9,18,'34393f'),
                             (11.25,66.5,29,13,25,'b75432'),(24,31.7,4,8.6,2,'25292d'),
                             (26,52.5,4,5,2,'25292d'),(2.5,13.5,3,5.5,17,'ecece6'),
                             (0.75,24.24,9.5,25,13,'faf5e4'),(41.75,24.24,9.5,25,13,'faf5e4'),
                             (46.5,13.5,3,5.5,17,'ecece6'),(2.5,55.5,3,5.5,17,'ecece6')]:
            body=box(143-x-w,55+y,8.6,w,h,z)
            for other in parts:check(body,other)
            parts.append(body)
            add(body,c,(0,0,24),3)
        print('P1B 52x82 / four bosses / major package envelopes checked')
    for x,pilot,dia,label,color in ports(i):
        depth=52 if label=='FUSE' else 29
        parts.append(rod(x,184-depth,36,22,depth,'y'))
        if pilot:
            check(back,rod(x,183,36,pilot-.1,6,'y'))
        if label=='FUSE':
            cap=rod(x,187,36,20,9,'y')-box(x-6,194,35,12,3,2)
            add(cap,color,(0,44,0),5)
            add(rod(x,144,36,13,40,'y'),color,(0,44,0),5)
            continue
        add(rod(x,187,36,18 if i else 15,2,'y'),'b99562',(0,44,0),5)
        add(rod(x,189,36,15 if i else 10,7,'y')-rod(x,188,36,6.2,10,'y'),color,(0,44,0),5)
        if i:add(rod(x,189,36,2,6,'y'),'cdad6f',(0,44,0),5)
    parts.append(rod(45 if i else 119,3,36,26,42,'y'))
    for k,p in enumerate(parts):
        for q in parts[:k]:check(p,q)
    add(traypart,'273440')
    add(lid3,'354656',(0,0,85),1)
    add(front,'b1b7b7',(0,-49,0),2)
    add(back,'8596a0',(0,44,0),5)
    add(board,'157464',(0,0,24),3)
    add(sink,'30373e',(sign*38,0,0),4)
    for y in MY:
        for z in MZ:
            check(sink,rod(face_x-1 if i else face_x-5,y,z,2.9,6,"x"))
            x=W if i else -3
            add(rod(x,y,z,6,3,'x')-rod(x-1,y,z,3.6,5,'x'),'b99358',(sign*19,0,0),4)
            check(traypart,rod(W-7 if i else -1,y,z,3.5,8,'x'))
            check(traypart,rod(W-22 if i else 6,y,z,8,16,'x'))
    for a,b in cover(i):add(cyl(a,b,75,5.6,1.6),'13191f',(0,0,85),1)
    for a,b in face:
        add(rod(a,-1.6,b,5.6,1.6,'y'),'18252c',(0,-49,0),2)
        add(rod(a,187,b,5.6,1.6,'y'),'18252c',(0,44,0),5)
    if i:
        add(rod(45,-4,36,16,4,'y')-rod(45,-5,36,7,6,'y'),'cba86d',(0,-49,0),2)
    else:
        add(rod(119,-19,36,36,18,'y'),'28333b',(0,-49,0),2)
        add(box(118.3,-19.4,46,1.4,0.5,7),'f5b75c',(0,-49,0),2)
    # Rotate the two populated boards in opposite directions, never mirror copper.
    def xy(a,b):return sx(i,b-EDGE),154-a if i else 34+a
    for a,b,d,h in [(83,41,25,35),(72.75,17,16,27),(14.5,27,10,18),(26.75,63,8,12)]:
        x,y=xy(a,b)
        can=cyl(x,y,15.6,d,h)
        for p in parts:check(can,p)
        add(can,'293443',(0,0,24),3)
        add(cyl(x,y,15.6+h,d-2,0.25),'bcc8c8',(0,0,24),3)
    for a,w,h in [(57.45,16,21),(90.54,10,16)]:
        x,y=xy(a,1.67)
        chip=box(x-5.7 if i else x,y-w/2,19,5.7,w,h)
        for p in parts:check(chip,p)
        add(chip,'20232a',(0,0,24),3)
    for x,y in amp(i):add(cyl(x,y,15.6,5.5,2),'bec2bd',(0,0,24),3)
    x,y=xy(21.25,47)
    add(box(x-5.25,y-13.25,15.6,10.5,26.5,19),'b03a32',(0,0,24),3)
    print('Right' if i else 'Left', 'tray / side mounting / rear jack clearance OK')
check(L,R.translate((W,0,0)))
for i,base in enumerate((L,R)):
    for y,z in ((10,36),(36,16),(93.5,16),(177,36)):
        check(base,rod(-1 if i else 148,y,z,3.5,17,'x'))
    # Verify rear apertures at the intended assembled positions (rear view reverses x).
    for trial in (False,True):
        plate3=rear(i,trial).rotate((90,0,180)).translate((W,184,0))
        for x,pilot,dia,label,color in ports(i):
            bore=dia if trial else pilot
            if bore:check(plate3,rod(x,183,36,bore-0.1,6,'y'))
        for x,z in face:check(plate3,rod(x,183,z,3.5,6,'y'))
    for x,y in cover(i):check(lid(i),rod(x,y,-1,3.5,6))
print('Seam, covers, pilot and trial rear panel bores OK')
# Compare actual KiCad NPTH patterns, independent of file origins.
path=D.parent/'fab/A2_channel-NPTH.drl'
if path.exists():
    data=path.read_text()
    coords=re.findall(r'^X([\d.]+)Y(-?[\d.]+)',data,re.M)
    def relative(p):
        return sorted((round(x-min(a for a,b in p),3),round(y-min(b for a,b in p),3)) for x,y in p)
    for side in [False,True]:
        assert relative([(float(x),float(y)) for x,y in coords])==relative([(y,x) for x,y in amp(side)])
    print(path.name,'NPTH match')
(D/'preview.html').write_text((D/'viewer.template').read_text().replace('DATA_HERE',json.dumps(scene)))
print('Envelope checks passed')

# 1:1 marking aid, common to both sides; orient by the chassis front.
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="190mm" height="115mm" viewBox="0 0 190 115">',
     '<g transform="translate(15 16)" font-family="sans-serif" font-size="4">',
     '<text y="-6">SK 85 75 SA    |    160 x 75 mm    |    M3 x 4    |    1:1</text>',
     f'<rect width="{SL}" height="{SH}" fill="none" stroke="black" stroke-width=".25"/>',
     '<text transform="translate(-4 46) rotate(-90)">FRONT</text><text x="70" y="81">BOTTOM</text>']
for y in MY:
    for z in MZ:
        u,v=y-SY,z-SZ
        svg.append(f'<g transform="translate({u} {SH-v})"><path d="M-4 0H4M0 -4V4" stroke="black" stroke-width=".2"/><text text-anchor="middle" y="-6">{u}, {v}</text></g>')
svg.append('<path d="M0 90v4m0 -2h100m0 -2v4" stroke="black" stroke-width=".3"/><text x="104" y="93">100 mm check</text></g></svg>')
(D/'SK85_mount.svg').write_text(''.join(svg))
