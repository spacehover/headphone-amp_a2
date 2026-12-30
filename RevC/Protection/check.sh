set -eu
python3 sch.py
python3 board.py route
kicad-cli sch erc A2_Protect.kicad_sch -o erc.txt
kicad-cli pcb drc --refill-zones --save-board --schematic-parity A2_Protect.kicad_pcb -o drc.txt
kicad-cli sch export pdf A2_Protect.kicad_sch -o A2_Protect.pdf
kicad-cli pcb export pdf -l F.Silkscreen,F.Mask,Edge.Cuts --mode-single -o Assembly.pdf A2_Protect.kicad_pcb
