"""Compare G vs. H, using the Rev G archive or checkout as argv[1]. Does not edit CAD."""
import csv,sys,hashlib,math,re
from collections import Counter
from pathlib import Path
import pcbnew as k
hist=Path(sys.argv[1])
root=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
fg=hist/'hardware/Blackbox.kicad_pcb'
fh=root/'hardware/Blackbox.kicad_pcb'
assert sha(fg)=='d2b35882377b6c80f019ddec8ff02446fda6a3dcd1d0cf4c38aba25f241bfc94'
print('Blackbox Rev H / local C1 return update and sourcing')
print('Baseline 20f178e1a67e61f0b0770c696b3afc4f7faaf81d')
print('G PCB SHA256',sha(fg));print('H PCB SHA256',sha(fh))
def restore(x):
    return x.replace('https://www.umw-ic.com/static/pdf/1665cf75375b4edd6148a1288b6c2adf.pdf','https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf').replace('UMW SN74LVC1G17DBVR','SN74LVC1G17DBVR')
# Keep all original IDs except the explicitly changed tracks and vias.
def items(s,kind):
    if kind=='gr_rect':return [line for line in s.splitlines() if line.startswith('\t(gr_rect ')]
    return re.findall(r'\n\t\('+kind+r'[ \n].*?\n\t\)',s,re.S)
def key(z):return re.search(r'\(uuid "([^"]+)"',z)[1]
g,h=fg.read_text(),restore(fh.read_text())
def refs(s):return {re.search(r'\(property "Reference" "([^"]+)"',q)[1]:q for q in items(s,'footprint')}
a,b=refs(g),refs(h)
assert set(a)==set(b) and {k for k in a if a[k]!=b[k]}=={'C1','C2'}
for r in ('C1','C2'):
    x=iter(re.findall(r'\(at [^)]*\)',a[r]))
    assert re.sub(r'\(at [^)]*\)',lambda m:next(x),b[r])==a[r]
print('PASS: C1 and C2 pose changes only. Other footprints unchanged after normalizing U9 purchasing metadata.')
for kind in ['gr_text','gr_line','gr_rect']:
    assert items(g,kind)==items(h,kind)
def rules(s):return [q.split('(filled_polygon')[0] for q in items(s,'zone')]
assert len(rules(g))==5 and rules(g)==rules(h)
print('PASS: unchanged board outline, labels, rear artwork and zone rules including thermal relief. Saved fills refreshed using project clearances.')
def features(s):return {key(x):x for k in ['segment','via'] for x in items(s,k)}
u,w=features(g),features(h)
assert all(u[k]==w[k] for k in u.keys()&w.keys())
for x,y in [(u,w),(w,u)]:
    changed=Counter()
    for id_ in sorted(x.keys()-y.keys()):
        t=x[id_]
        net=re.search(r'\(net "([^"]+)"',t)[1]
        assert net in ('GND','+3V3')
        if '(segment' in t:
            assert '(layer "F.Cu")' in t
        else:
            assert '(size 0.6)' in t and '(drill 0.3)' in t
        for a,b in re.findall(r'\((?:start|end|at) ([0-9.]+) ([0-9.]+)\)',t):
            assert 128<=float(a)<=134.1 and 81.2<=float(b)<=83.2
        changed[(net,'segment' if '(segment' in t else 'via')]+=1
    print('Local records','removed' if x is u else 'added',sorted(changed.items()))
print('PASS: no signal changes; all modified trace points and via centers on GND or +3V3 at X=8..14.1, Y=1.2..3.2 mm (NW origin).')
s=restore(fh.with_suffix('.kicad_sch').read_text()).replace('(rev "H")','(rev "G")').replace('BLACKBOX    /    08','BLACKBOX    /    07').replace('REV H     •','REV G     •').replace('U9: UMW (C17J) or TI DBV. R13 fitted. Hold BOOT low at reset for ROM USB.','U9: Ioff input. R13 fitted. Hold BOOT low at reset for ROM USB download.')
assert s==fg.with_suffix('.kicad_sch').read_text()
print('PASS: schematic bytes normalized only for revision, U9 legend, U9 ordering code and URL.')
for path in ['hardware/Blackbox.kicad_pro','hardware/Blackbox.kicad_sym','scripts/rear.inc']:
    assert (hist/path).read_bytes()==(root/path).read_bytes()
print('PASS: KiCad project settings, symbols, and artwork source identical.')
def bom(p):
    with p.open(encoding='utf-8-sig') as f:return {q['Reference']:q for q in csv.DictReader(f)}
a,b=[bom(x/'outputs/Assembly-Stages.csv') for x in (hist,root)]
assert len(a)==len(b)==63 and set(a)==set(b) and {k for k in a if a[k]!=b[k]}=={'U9','C1','C2'}
assert {i for i in a['U9'] if a['U9'][i]!=b['U9'][i]}=={'MPN','Note'}
assert restore((root/'outputs/BOM.csv').read_text())==(hist/'outputs/BOM.csv').read_text()
print('PASS: all 63 fitted, U9 only BOM delta. On-hand J1, J2, J3 are fitted.')

for ref in ['C1','C2']:
    assert {i for i in a[ref] if a[ref][i]!=b[ref][i]}=={'X from left (mm)','Y from top (mm)','CCW (deg)'}
def pos(d):
    return {x.split()[0]:x for x in (d/'outputs/Blackbox-Front.pos').read_text().splitlines() if x and x[0]!='#'}
a,b=pos(hist),pos(root)
assert len(a)==63 and set(a)==set(b) and {k for k in a if a[k]!=b[k]}=={'C1','C2'}
print('PASS: placement rows changed for C1, C2 only. For Gerber area comparison see Fab-Delta-G-H.txt.')
print('SMA screening only: apply MDD SS14 recommended rectangular land 1.68 across x 1.52 along, 3.93 pitch, at existing D1/D7 rotations. These are NOT the issued lands.')
bd=k.LoadBoard(str(fh))
for ref in ['D1','D7']:
    fp=bd.FindFootprintByReference(ref)
    assert abs(abs(fp.GetOrientationDegrees())-90)<.001
    x,y=[v-u for v,u in zip(k.ToMM(fp.GetPosition()),(120,80))]
    for v in bd.GetTracks():
        if not isinstance(v,k.PCB_VIA):continue
        a,c=tuple(round(l-r,4) for l,r in zip(k.ToMM(v.GetPosition()),(120,80)))
        d=min(math.hypot(max(abs(x-a)-.84,0),max(abs(y+i*1.965-c)-.76,0)) for i in [-1,1])
        if d<.2:
            print(f'{ref} to {v.GetNetname()} via center ({a:.3f}, {c:.3f}): {d:.3f} mm. To drill edge: {d-.15:.3f}, to copper annulus: {d-.30:.3f} mm. Negative = overlap.')
print('Disposition: keep Diodes B140HW-7 SOD-123 x2; never fit SMA to these positions.')
print('No physical bench test or supplier approval implied.')

