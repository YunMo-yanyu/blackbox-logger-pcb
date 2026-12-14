"""Optional: refresh project-local footprints from KiCad's standard library."""
from design import *
import os,re
libroot=Path(os.environ.get('KICAD10_FOOTPRINT_DIR','/usr/share/kicad/footprints'))
dest=HW/'Blackbox.pretty'; dest.mkdir(exist_ok=True)
for d in components.values():
    l,n=d['origin'].split(':')
    if l=='Blackbox':continue # independently drawn local library part.
    txt=(libroot/(l+'.pretty')/(n+'.kicad_mod')).read_text()
    if d['ref']=='U1':
        # Antenna overhang: exclude only silk primitives beyond edge. Replace pin 1 marker.
        def clean(m):
            s=m.group(0)
            if '(layer "F.SilkS")' in s and ('(start ' in s and '-12.9)' in s or '(fp_poly' in s):return ''
            return s
        txt=re.sub(r'\n\t\(fp_(?:line|poly)\n.*?\n\t\)',clean,txt,flags=re.S)
        # Avoid unfilled open holes in the optional solder land. Place board GND
        # vias around it; retain the entire Cu / mask land and paste windows.
        txt,removed=re.subn(r'\n\t\(pad "41" thru_hole circle\n.*?\n\t\)', '', txt,flags=re.S)
        assert removed==12 and '(pad "41" smd rect' in txt
    if d['ref']=='J1':
        # Shorten only the silk marker by 0.25 mm, leaving space for a 1 mm 5V legend.
        txt=txt.replace('(end -2.435 -2.7)', '(end -2.435 -2.45)')
        # 0.25 mm over left tab instead of library 0.50 mm, tab unchanged.
        txt=txt.replace('-4.73 ','-4.48 ').replace('-4.63 ','-4.50 ')
    if d['ref']=='J4':
        txt=txt.replace('-4.7 3.9)','-4.7 2.28)').replace('4.7 3.9)','4.7 2.28)')
        txt=txt.replace('4.7 -1.9)','4.7 -2.3)').replace('4.7 0.1)','4.7 -0.9)')
        txt=txt.replace('4.7 -1.9)','4.7 -2.3)').replace('4.7 0.1)','4.7 -0.9)')
        # HRO C165948, drawing 2020.12.08. Datum to PCB edge 2.66 mm.
        # Pin centers 6.86 mm inboard; locating posts 5.79 mm inboard.
        txt=txt.replace('2.89 -2.6)','2.89 -3.13)').replace('0.65 0.65','0.60 0.60').replace('(drill 0.65)','(drill 0.60)')
        txt=txt.replace('3.25 -4.045','3.20 -4.045').replace('2.45 -4.045','2.40 -4.045').replace('-4.045)','-4.20)').replace(' 1.45)',' 1.14)')
        txt=txt.replace('4.32 -3.13)','4.325 -3.63)').replace('4.32 1.05)','4.325 0.55)').replace('oval 0.6 1.2)','oval 0.6 1.4)').replace('(size 1 1.6)','(size 1.1 1.9)')
        txt=txt.replace('${KICAD10_3DMODEL_DIR}/Connector_USB.3dshapes/USB_C_Receptacle_HRO_TYPE-C-31-M-12.step','${KIPRJMOD}/models/HRO-envelope.step')
        # Enlarge shell annuli to .25 mm, maintaining the HRO hole pattern.
        txt=txt.replace('(size 1 2.1)','(size 1.1 2.2)').replace('(size 1 1.6)','(size 1.1 1.7)')
        # Use direct copper under the four paired ground pads beside the shell tabs.
        def gnd(m):
            return m.group(0).replace('(uuid','(zone_connect 2)\n\t\t(uuid')
        txt=re.sub(r'\n\t\(pad "(?:A1|A12|B1|B12)" smd.*?\n\t\)',gnd,txt,flags=re.S)
    if d['ref'].startswith('SW'):
        # Clearance for top-side button locator. Keep both upper corner marks.
        txt=re.sub(r'\n\t\(fp_line\n\t\t\(start -2[.]1 -1[.]65\)\n\t\t\(end 2[.]1 -1[.]65\).*?\n\t\)', '', txt,flags=re.S)
    if d['ref'] in ('D1','D7'):txt=txt.replace('(at 0 -2 0)\n\t\t(layer "F.Fab")','(at 0 2 0)\n\t\t(layer "F.Fab")')
    if d['ref'] in ('D3','D4','D5','D6'):
        # UMW SOD323; .80 x .60 lands to provide visible hand-fillet toes.
        # Keep the KiCad STEP transform. No polarity symbol on a bidirectional clamp.
        txt=txt.replace('(at -1.05 0)','(at -1.10 0)').replace('(at 1.05 0)','(at 1.10 0)').replace('(size 0.6 0.45)','(size 0.80 0.60)')
        def symmetric(m):
            s=m.group(0)
            if '(layer "F.Fab")' in s and not any('(start '+x in s for x in ('-0.9 ','0.9 ')):return ''
            if '(layer "F.SilkS")' in s:
                if '(end -1.61 ' in s:return ''
                return s.replace('(start -1.61 ','(start -1.05 ')
            return s
        txt=re.sub(r'\n\t\(fp_line\n.*?\n\t\)',symmetric,txt,flags=re.S)
        prefix,rest=txt.split('(fp_text user',1)
        txt=prefix+'(fp_text user'+rest.replace('(at 0 -1.85 0)','(at 0 0 0)').replace('(size 1 1)','(size 0.45 0.45)').replace('(thickness 0.15)','(thickness 0.08)')
    if d['ref'].startswith('TP'):
        prefix,rest=txt.split('(fp_text user',1)
        txt=prefix+'(fp_text user'+rest.replace('(at 0 -1.65 0)','(at 0 0 0)').replace('(size 1 1)','(size 0.44 0.44)').replace('(thickness 0.15)','(thickness 0.08)')
    (dest/(n+'.kicad_mod')).write_text(txt)
(HW/'fp-lib-table').write_text('(fp_lib_table\n  (version 7)\n  (lib (name "Blackbox")(type "KiCad")(uri "${KIPRJMOD}/Blackbox.pretty")(options "")(descr "KiCad standard footprints, Rev G snapshot"))\n)\n')
