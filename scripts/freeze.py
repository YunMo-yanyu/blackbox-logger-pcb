"""Optional: refresh project-local footprints from KiCad's standard library."""
from design import *
import os,re
libroot=Path(os.environ.get('KICAD10_FOOTPRINT_DIR','/usr/share/kicad/footprints'))
dest=HW/'Blackbox.pretty'; dest.mkdir(exist_ok=True)
for d in components.values():
    l,n=d['origin'].split(':')
    txt=(libroot/(l+'.pretty')/(n+'.kicad_mod')).read_text()
    if d['ref']=='U1':
        # Antenna overhang: exclude only silk primitives beyond edge. Replace pin 1 marker.
        def clean(m):
            s=m.group(0)
            if '(layer "F.SilkS")' in s and ('(start ' in s and '-13.21)' in s or '(fp_poly' in s):return ''
            return s
        txt=re.sub(r'\n\t\(fp_(?:line|poly)\n.*?\n\t\)',clean,txt,flags=re.S)
    if d['ref']=='J4':
        # Move ONLY the ground toes 40 um away from locating holes, keep their size.
        # Use direct copper under the four paired ground pads beside the shell tabs.
        def gnd(m):
            return m.group(0).replace('-3.68)','-3.72)').replace('(uuid','(zone_connect 2)\n\t\t(uuid')
        txt=re.sub(r'\n\t\(pad "(?:A1|A12|B1|B12)" smd.*?\n\t\)',gnd,txt,flags=re.S)
    if d['ref']=='D1':txt=txt.replace('(at 0 -2 0)\n\t\t(layer "F.Fab")','(at 0 2 0)\n\t\t(layer "F.Fab")')
    if d['ref'].startswith('TP'):
        prefix,rest=txt.split('(fp_text user',1)
        txt=prefix+'(fp_text user'+rest.replace('(at 0 -1.65 0)','(at 0 0 0)').replace('(size 1 1)','(size 0.44 0.44)').replace('(thickness 0.15)','(thickness 0.08)')
    (dest/(n+'.kicad_mod')).write_text(txt)
(HW/'fp-lib-table').write_text('(fp_lib_table\n  (version 7)\n  (lib (name "Blackbox")(type "KiCad")(uri "${KIPRJMOD}/Blackbox.pretty")(options "")(descr "KiCad standard footprints, Rev B snapshot"))\n)\n')
