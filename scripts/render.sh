#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p previews
# Requires official KiCad STEP libraries installed and KICAD10_3DMODEL_DIR set.
kicad-cli pcb render --width 1900 --height 1570 --side top --rotate 12,0,-8 --zoom .792 --background opaque --quality high -o previews/Blackbox-3D-front.png hardware/Blackbox.kicad_pcb
kicad-cli pcb render --width 1900 --height 1570 --side bottom --rotate 9,0,5 --zoom .798 --background opaque --quality high -o previews/Blackbox-3D-back.png hardware/Blackbox.kicad_pcb
/usr/bin/python3 scripts/copper_overview.py hardware/Blackbox.kicad_pcb previews/Blackbox-RevE-Copper-View.svg E
inkscape previews/Blackbox-RevE-Copper-View.svg -o previews/Blackbox-RevE-Copper-View.png
