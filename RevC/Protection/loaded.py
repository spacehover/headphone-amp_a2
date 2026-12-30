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
import os
os.chdir(Path(__file__).resolve().parent.parent)
deck = Path('A2_channel_tb.cir').read_text().replace('VCC vcc 0 36','VCC vcc 0 35.62').replace('RLOAD out 0 32',"""* Protection P1B run state with ideal contact
Vaux aux 0 12
Rsense out lp 196k
Rup lp aux 100k
Rdn lp 0 68k
Cfirst lp 0 4.7u
Rsecond lp monitor 100k
Csecond monitor 0 2.2u
Rjack out 0 390
RLOAD out 0 32""")


def command(line):
    if lib.ngSpice_Command(line.encode()):
        raise RuntimeError(line)


loaded = [False]


def load(freq=1000, load_r=32, cap='1f', pulse=False, rms_in=1.95):
    command('destroy all')
    if loaded[0]:
        command('remcirc')
    loaded[0] = True
    src = 'PULSE(-0.1 0.1 1u 100n 100n 49.9u 100u)' if pulse else f'SIN(0 {rms_in*math.sqrt(2)} {freq})'
    lines = deck.replace('SIN(0 2.75771645 1000)', src).replace('out 0 32', f'out 0 {load_r}').replace('out 0 1f', f'out 0 {cap}').encode().splitlines()
    if lib.ngSpice_Circ((c.c_char_p * (len(lines)+1))(*lines)):
        raise RuntimeError('circuit load')


def vec(name):
    p = lib.ngGet_Vec_Info(name.encode())
    if not p or p.contents.length < 1:
        raise RuntimeError(name)
    v = p.contents
    if v.flags & 2:
        return [math.hypot(v.complex[2*i], v.complex[2*i+1]) for i in range(v.length)]
    return v.real[:v.length]


def transient(step, end, start):
    command(f'tran {step} {end} {start} {step}')
    t = vec('time')
    if t[-1] < end * 0.99999:
        raise RuntimeError('incomplete transient')
    return t


def rms(t, y):
    area = sum((b-a)*(u*u+v*v)/2 for a,b,u,v in zip(t,t[1:],y,y[1:]))
    return math.sqrt(area/(t[-1]-t[0]))


def report(*fields):
    print(','.join(f'{x:.8g}' if isinstance(x,float) else str(x) for x in fields), flush=True)


import cmath
import bisect
def thd(t,y,start,hz):
    samples=[]
    for j in range(2000):
        x=start+j/(500*hz)
        i=bisect.bisect_left(t,x)
        samples.append(y[i-1]+(y[i]-y[i-1])*(x-t[i-1])/(t[i]-t[i-1]))
    h=[abs(sum(v*cmath.exp(-2j*math.pi*n*i/500) for i,v in enumerate(samples))) for n in range(1,11)]
    return 100*math.sqrt(sum(a*a for a in h[1:]))/h[0]

load(load_r='1G')
command('op')
report('open_jack_V',vec('out')[0])
load()
command('op')
report('DC_node','V_or_A')
for name in ['vref','sense','drive','reg','out','vq#branch','vcc#branch']:
    report(name, vec(name)[0])
report('input_Vrms','sine_Hz','gain_AC','output_Vrms','power_W','S_min_V','S_max_V','Id_min_A','Id_max_A','dropout_margin_V','drive_max_V','THD2_10_pct')
for rms_in, hz in [(a,h) for a in (1.95,1.96) for h in (20,1000,20000)]:
    load(hz, rms_in=rms_in)
    command(f'ac lin 3 {hz-1} {hz+1}')
    gain = vec('out')[1]
    # Measure the final four complete periods.
    cycles = max(12, round(0.04*hz)+4)
    # Keep the HF run short; AC coupling starts at the DC operating point.
    cycles = min(cycles, 80)
    start = (cycles-4)/hz
    t = transient(1/(500*hz), cycles/hz, start-0.01/hz)
    out, s, i, reg = map(vec, ('out','sense','vq#branch','reg'))
    k = next(j for j,x in enumerate(t) if x >= start)
    if k == 0:
        raise RuntimeError('missing start sample')
    first = out[k-1]+(out[k]-out[k-1])*(start-t[k-1])/(t[k]-t[k-1])
    vrms = rms([start]+t[k:], [first]+out[k:])
    s, i, reg = s[k:], i[k:], reg[k:]
    report(rms_in,hz,gain,vrms,vrms**2/32,min(s),max(s),min(i),max(i),min(a-b-3 for a,b in zip(s,reg)),max(vec('drive')[k:]),thd(t,out,start,hz))

