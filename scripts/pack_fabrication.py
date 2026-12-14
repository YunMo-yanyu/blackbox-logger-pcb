"""Keep only PCB fabrication data in the shop archive; publish staged assembly list."""
from design import *
import zipfile,csv
out=ROOT/'outputs'; fab=out/'prototype-fab'
parts=sorted(fab.glob('*.gbr'))+sorted(fab.glob('*.drl'))
assert len(parts)==11
with zipfile.ZipFile(out/'Blackbox-RevE-JLC-OSP-Gerber.zip','w',zipfile.ZIP_DEFLATED) as z:
    for item in parts:z.write(item,arcname=item.name)
with zipfile.ZipFile(z.filename) as z:
    assert not z.testzip() and all(z.read(p.name)==p.read_bytes() for p in parts)
with (out/'Assembly-Stages.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['Stage','Reference','Value','MPN','Footprint','X from left (mm)','Y from top (mm)','CCW (deg)','Note'])
    for r,d in components.items():
        if d['mpn']=='—':continue
        stage='DNP' if d.get('dnp') else '2 - after CH9101U verification' if r=='R25' else '1'
        w.writerow([stage,r,d['val'],d['mpn'],d['fp'],*d['xy'],d['note']])
print('Gerber archive: 11 files, exact readback. R13 DNP; R25 populated in stage 2 only.')
