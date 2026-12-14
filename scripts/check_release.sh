#!/usr/bin/env bash
# Validate the editable files as they stand. Do NOT regenerate them before validating.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p reports outputs/prototype-fab
repo=$PWD
export LC_ALL=C.UTF-8
tmp=$(mktemp -d)
export XDG_CACHE_HOME="$tmp/cache" XDG_CONFIG_HOME="$tmp/config" XDG_DATA_HOME="$tmp/data"
cd hardware
kicad-cli version | tee ../reports/KiCad.txt
kicad-cli sch erc --severity-all --exit-code-violations -o ../reports/ERC.txt Blackbox.kicad_sch
kicad-cli pcb drc --all-track-errors --refill-zones --schematic-parity --severity-all --exit-code-violations -o ../reports/DRC.txt Blackbox.kicad_pcb
kicad-cli sch export netlist --format kicadxml -o "$tmp/audit.xml" Blackbox.kicad_sch
kicad-cli sch export bom --fields Reference,Value,MPN,Footprint,QUANTITY --labels References,Value,MPN,Footprint,Qty --group-by MPN,Value,Footprint --exclude-dnp -o ../outputs/BOM.csv Blackbox.kicad_sch
kicad-cli sch export pdf -o ../outputs/Blackbox-Schematic.pdf Blackbox.kicad_sch
kicad-cli pcb export pos --format ascii --units mm --side front --exclude-dnp -o ../outputs/Blackbox-Front.pos Blackbox.kicad_pcb
kicad-cli pcb export svg --drill-shape-opt 1 --layers F.Fab,Edge.Cuts --mode-single --black-and-white --page-size-mode 2 --exclude-drawing-sheet -o ../outputs/Assembly-Top.svg Blackbox.kicad_pcb
kicad-cli pcb export svg --layers F.Mask,F.Silkscreen,Edge.Cuts --mode-single --black-and-white --page-size-mode 2 --exclude-drawing-sheet -o ../outputs/Solder-Top.svg Blackbox.kicad_pcb
kicad-cli pcb export gerbers --no-protel-ext --check-zones --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts -o ../outputs/prototype-fab/ Blackbox.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th --generate-report --report-path ../reports/Drill.txt --excellon-units mm -o ../outputs/prototype-fab/ Blackbox.kicad_pcb
cd "$repo"
# Expand the SVG canvas only; stock board-fit mode crops U1 overhang and J3 card envelope.
/usr/bin/python3 - <<'END'
import re
from pathlib import Path
p=Path('outputs/Assembly-Top.svg')
s=p.read_text()
s,n=re.subn(r'width="[^"]+mm" height="[^"]+mm" viewBox="[^"]+"','width="44.5mm" height="57mm" viewBox="-1 -7 44.5 57"',s,count=1)
if n!=1:raise SystemExit('Review KiCad SVG canvas before release')
p.write_text(s)
END
/usr/bin/python3 scripts/audit.py "$tmp/audit.xml" | tee reports/Hardware-audit.txt
/usr/bin/python3 scripts/layout_metrics.py | tee reports/Layout-G.txt

/usr/bin/python3 scripts/pack_fabrication.py
