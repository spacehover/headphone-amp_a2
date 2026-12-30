"""Run from the project directory with Python 3 and KiCad's libngspice."""
import ctypes as c
import math
import os
import sys
from pathlib import Path

lib = c.CDLL(os.getenv('NGSPICE_LIB', '/Applications/KiCad/KiCad.app/Contents/PlugIns/sim/libngspice.0.dylib'))
P = c.POINTER(c.c_double)


class Vector(c.Structure):
    _fields_ = [('name', c.c_char_p), ('type', c.c_int), ('flags', c.c_short),
                ('real', P), ('complex', P), ('length', c.c_int)]


@c.CFUNCTYPE(c.c_int, c.c_char_p, c.c_int, c.c_void_p)
def log(msg, ident, data):
    if msg.startswith(b'stderr') or b'ngspice-' in msg:
        print(msg.decode(errors='replace'), file=sys.stderr, flush=True)
    return 0


lib.ngSpice_Init(log, None, None, None, None, None, None)
lib.ngGet_Vec_Info.restype = c.POINTER(Vector)


def command(line):
    if lib.ngSpice_Command(line.encode()):
        raise RuntimeError(line)


def vec(name):
    p = lib.ngGet_Vec_Info(name.encode())
    if not p or p.contents.length < 1:
        raise RuntimeError(name)
    v = p.contents
    if v.flags & 2:
        return [math.hypot(v.complex[2*i], v.complex[2*i+1]) for i in range(v.length)]
    return v.real[:v.length]


from design import *
# Control-chain bench; COM voltages forced, not a contact or regulator model.
def deck(scenario):
    fault=18
    bus='PWL(0 0 .01 35.62 18 35.62 18.04 25 18.1 0)' if scenario=='shutdown' else 'PWL(0 0 .01 35.62)'
    lines=['P1B analog control bench','Vb BUS 0 '+bus,
           'Breg V12 0 V=12*min(1,max(0,(v(BUS)-15)/2))',
           '.model oc sw(ron=55 roff=1e12 vt=0 vh=0.0001)',
           '.model fet sw(ron=4 roff=1e12 vt=2 vh=.01)',
           '.model sd d(is=5u n=1.2)','Rcoil V12 COIL 288','Cgate GATE 0 100p','Creset RESET 0 100p']
    for side in 'LR':
        src='0'
        if scenario.startswith(side):src='PWL(0 0 18 0 18.00001 '+scenario[1:]+')'
        if scenario in ('music','bass70'):src='SIN(0 11.5 20 16)'
        if scenario=='stuck':src='1'
        if scenario=='pulse':src='PWL(0 0 18 0 18.001 2 18.5 2 18.501 0)'
        lines.append('V'+side+' '+side+'_COM 0 '+src)
    for ref,(val,fp,x,y,nets,pins) in parts.items():
        ns=['0' if k=='GND' else 'tm' if k=='TIME' else k for k in nets.values()]
        if ref in ('R23','R24','R25','R26'):continue # contacts omitted in forced-COM bench
        if ref[0] in 'RC':
            value=val.split()[0].replace('M','meg').replace('R','')
            lines.append(ref+' '+' '.join(ns)+' '+value)
        if scenario=='bass70' and ref in ['C5','C6','C7','C8']:lines[-1]=lines[-1].replace('4.7u','3.29u').replace('2.2u','1.54u')
        if ref in ['U2','U3']:
            m=dict(zip(pins,ns))
            for j in 'ABCD':
                if j+'-' in m:lines.append(f'S{ref}{j} '+m[j+'_OUT']+' 0 '+m[j+'-']+' '+m[j+'+']+' oc')
        if ref[0]=='Q':lines.append('S'+ref+' '+ns[2]+' 0 '+ns[0]+' 0 fet')
        if ref=='D1':lines.append('D1 GATE OK sd')
    lines+=['.options method=gear reltol=0.0001','.tran 0.2m '+('36' if scenario=='pulse' else '19')+' 0 0.2m','.end']
    return '\n'.join(lines)+'\n'
res=[]
for case in ['startup','stuck','music','bass70','L1','L-1','R1','R-1','L17','R-17','shutdown','pulse']:
    circuit=deck(case)
    if case=='pulse':Path('Protection_test.cir').write_text(circuit)
    lines=circuit.encode().splitlines()
    assert not lib.ngSpice_Circ((c.c_char_p*(len(lines)+1))(*lines))
    command('run')
    t=vec('time');gate=vec('gate')
    assert t[-1]>=18.99
    edges=[round(t[j],6) for j in range(1,len(t)) if (gate[j]>2)!=(gate[j-1]>2)]
    print(case,edges[:6],flush=True)
    assert len(edges)==(0 if case=='stuck' else 1 if case in ['startup','music','bass70'] else 3 if case=='pulse' else 2)
    if edges:assert 8<edges[0]<17
    res.append([case,*edges[:1],round(1000*(edges[1]-18),3) if len(edges)>1 else '',edges[2] if len(edges)>2 else ''] if edges else [case,'','',''])
    command('destroy all');command('remcirc')
with open('Protection_tests.csv','w') as f:
    csv.writer(f).writerows([['case','gate_on_s','gate_off_after_event_ms','gate_again_s']]+res)

# Both NC contacts closed: check pulse dissipation and the common return.
# Ideal source steps are a stress example, not the real amplifier turn-on.
with open('NC_charge.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['return_ohm','peak_total_A','peak_return_V','peak_each_W','each_J_2s'])
    for ret in (1e-6,0.05):
        lines=['P1B simultaneous NC charge','Vstep src 0 PWL(0 0 10u 17.14)',f'Rreturn star 0 {ret}']
        for i,side in enumerate('LR'):
            ref='R'+str(25+i)
            assert parts[ref][4]=={1:side+'_NC',2:'GND'}
            lines.extend([f'C{side} src cap{side} 4700u',f'R{side} cap{side} com{side} 0.47',
                          f'Rb{side} com{side} 0 10k',f'{ref} com{side} star '+parts[ref][0].split('R')[0]])
        lines+=['.tran 100u 2 0 100u','.end']
        data=[s.encode() for s in lines]
        assert not lib.ngSpice_Circ((c.c_char_p*(len(data)+1))(*data))
        command('run')
        time=vec('time');g=vec('star')
        powers=[(v-u)**2/47 for v,u in zip(vec('coml'),g)]
        energy=sum((b-a)*(x+y)/2 for a,b,x,y in zip(time,time[1:],powers,powers[1:]))
        assert time[-1]>=1.999 and .66<energy<.70
        w.writerow([ret,max(g)/ret,max(g),max(powers),energy])
        command('destroy all');command('remcirc')
