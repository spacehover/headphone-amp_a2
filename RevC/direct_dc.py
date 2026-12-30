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
deck = Path('A2_channel_tb.cir').read_text()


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


# Left/right arms with independent returns. RCA source referenced to local input ground.
# Common 0 = DC jack star. 32 ohm loads share a 20 milliohm sleeve wire.
import csv
body=deck[deck.index("RP1 line"):deck.index("RLOAD out")]
body=body.replace(' 0 ', ' ret ')
# Replace ground terminals only, not zero-valued sources. U2 behavioural voltage references local return.
body=body.replace('V(sense)','V(sense,ret)').replace('V(reg)','V(reg,ret)')
assert 'VQ vcc drain 0' in body
body=body.replace('C8 vcc ret 470u','R_ESR vcc cap 0.08\nC8 cap ret 470u')
for mode in ('direct','bulk','rc'):
    for source in ('supply','left'):
        supply=int(source=='supply')
        net=f"""Rev C stereo power path comparison - {mode} / {source}
.include OPA551_PSPICE_AIO/OPA551.LIB
.temp 27
.options reltol=1e-5
VADAPTER raw 0 DC 36 AC {supply}
Rcommon raw cable 0.18
Lcommon cable bus 1u
Rreturn sleeve 0 0.02
"""
        if mode=='rc':
            net=net.replace('Lcommon cable bus 1u','Lcommon cable fused 1u\nRfilter fused bus 0.22')
        if mode in ('bulk','rc'):
            net+='Rbulk bus bulk 0.06\nCbulk bulk 0 2200u\nRbleed bus 0 4.7k\nCbypass bus 0 100n\n'
        net+='.subckt amp vcc ret line out\n'+body+f""".ends amp
Vleft lin lg DC 0 AC {1-supply}
Vright rin rg 0
XL lp lg lin lo amp
XR rp rg rin ro amp
RLp bus lp 0.03
RLg lg 0 0.03
RRp bus rp 0.03
RRg rg 0 0.03
RphoneL lo sleeve 32
RphoneR ro sleeve 32
Erail rail 0 rp rg 1
EL left 0 lo sleeve 1
ER right 0 ro sleeve 1
.op
.ac dec 100 10 100k
.end
"""
        if mode in ('direct','rc') and source=='left':
            Path(mode+'_stereo.cir').write_text(net)
        lines=net.encode().splitlines()
        if lib.ngSpice_Circ((c.c_char_p*(len(lines)+1))(*lines)):raise RuntimeError('load')
        command('op')
        idle=-vec('vadapter#branch')[0]
        dc=vec('rail')[0]
        assert 0.8<idle<1 and 35<dc<36
        command('ac dec 100 10 100k')
        f,rail,left,right=map(vec,('frequency','rail','left','right'))
        assert len(f)==401
        if mode=='direct' and source=='supply':
            output=open('direct_ac.csv','w',newline='')
            writer=csv.writer(output)
            writer.writerow(['mode','AC_1V_source','idle_A','J3_DC_V','Hz','right_rail_V','left_out_V','right_out_V','R_over_L_dB_left_drive_only'])
        for j in range(len(f)):
            writer.writerow([mode,source,idle,dc,f[j],rail[j],left[j],right[j],20*math.log10(right[j]/left[j]) if not supply else ''])
        if source=='supply':
            if mode=='direct':
                results=open('RC_ripple.csv','w',newline='')
                summary=csv.writer(results)
                summary.writerow(['mode','J3_V','idle_A','frequency_Hz','adapter_mVrms','J3_mVrms','output_mVrms'])
            for hz in (50,60,100,120,1000,10000,100000):
                command(f'ac lin 2 {hz} {hz+1}')
                summary.writerow([mode,dc,idle,hz,100,100*vec('rail')[0],100*vec('right')[0]])
        command('destroy all')
        command('remcirc')
output.close()
results.close()
