#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p previews
# Requires official KiCad STEP libraries installed and KICAD10_3DMODEL_DIR set.
kicad-cli pcb render --width 1900 --height 1570 --side top --rotate 12,0,-8 --zoom .696 --background opaque --quality high -o previews/Blackbox-3D-front.png hardware/Blackbox.kicad_pcb
kicad-cli pcb render --width 1900 --height 1570 --side bottom --rotate 9,0,5 --zoom .700 --background opaque --quality high -o previews/Blackbox-3D-back.png hardware/Blackbox.kicad_pcb

/usr/bin/python3 scripts/copper_overview.py hardware/Blackbox.kicad_pcb previews/Blackbox-RevH-Copper-View.svg H
inkscape previews/Blackbox-RevH-Copper-View.svg -o previews/Blackbox-RevH-Copper-View.png
/usr/bin/python3 scripts/change_map.py
inkscape previews/Blackbox-RevH-Sourcing.svg -o previews/Blackbox-RevH-Sourcing.png
