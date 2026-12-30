"""Writes airio_local.pretty/MECH_LiPo_1S_44x28x6_JST.kicad_mod (front-authored library copy)
and, with --board-block FILE, the same footprint as placed on B.Cu at the pouch centre rot 0, ready
to paste into gemini-airio.kicad_pcb before its final ')'."""
import uuid, sys
U = lambda: str(uuid.uuid4())
OX, OY = 115.09, 59.53
PX0 = 140.95                   # plug back face X (J3 mouth 143.95 - 3.0)
DESC = ("3D mechanical reference (board only, no copper): 1S LiPo pouch 44 x 28 x 6.0 mm on the back, "
        "0.3 mm thermal pad gap over RT1's B.Cu pad, red/black 2-wire lead into a JST PHR-2 plug mated with J3. "
        "Place on the back at (115.09, 59.53), rotation 0 (J3 at 150.2, 79.13 rot 90).")

def fp(back):
    L = (lambda l: "B." + l) if back else (lambda l: "F." + l)
    sy = 1 if back else -1          # stored B.Cu footprints are already flipped top/bottom
    mir = " (justify mirror)" if back else ""
    def prop(n, v, layer):
        return (f'\t\t(property "{n}" "{v}"\n\t\t\t(at 0 0 0)\n\t\t\t(layer "{layer}")\n\t\t\t(hide yes)\n'
                f'\t\t\t(uuid "{U()}")\n\t\t\t(effects (font (size 1.27 1.27)){mir})\n\t\t)\n')
    head = (f'\t(footprint "airio_local:MECH_LiPo_1S_44x28x6_JST"\n\t\t(layer "B.Cu")\n\t\t(uuid "{U()}")\n\t\t(at {OX} {OY})\n'
            if back else
            '(footprint "MECH_LiPo_1S_44x28x6_JST"\n\t(version 20241229)\n\t(generator "pcbnew")\n\t(generator_version "10.0")\n\t(layer "F.Cu")\n')
    y = lambda v: round(sy * v, 3)
    body = (f'\t\t(descr "{DESC}")\n\t\t(tags "battery LiPo pouch mechanical 3D")\n'
            + prop("Reference", "MECH_LIPO", L("SilkS")) + prop("Value", "LiPo_1S_44x28x6_JST", L("Fab"))
            + prop("Datasheet", "", L("Fab")) + prop("Description", DESC, L("Fab"))
            + '\t\t(attr board_only exclude_from_pos_files exclude_from_bom)\n'
            + f'\t\t(fp_rect (start -22 {y(-14)}) (end 22 {y(14)}) (stroke (width 0.1) (type default)) (fill no) (layer "{L("Fab")}") (uuid "{U()}"))\n'
            + f'\t\t(fp_line (start -19 {y(-13)}) (end -19 {y(13)}) (stroke (width 0.1) (type dash)) (layer "{L("Fab")}") (uuid "{U()}"))\n'
            + f'\t\t(fp_rect (start {round(PX0 - OX, 3)} {y(round(75.23 - OY, 3))}) (end {round(PX0 + 3 - OX, 3)} {y(round(81.03 - OY, 3))}) (stroke (width 0.1) (type default)) (fill no) (layer "{L("Fab")}") (uuid "{U()}"))\n'
            + f'\t\t(fp_text user "LiPo 44x28x6 to J3"\n\t\t\t(at 0 0 0)\n\t\t\t(layer "{L("Fab")}")\n\t\t\t(uuid "{U()}")\n'
              f'\t\t\t(effects (font (size 1.5 1.5) (thickness 0.15)){mir})\n\t\t)\n'
            + '\t\t(embedded_fonts no)\n'
            + '\t\t(model "${KIPRJMOD}/3dmodels/LiPo_1S_44x28x6_JST_J3.step"\n'
              '\t\t\t(offset (xyz 0 0 0))\n\t\t\t(scale (xyz 1 1 1))\n\t\t\t(rotate (xyz 0 0 0))\n\t\t)\n\t)\n')
    if not back:
        body = body.replace("\n\t\t", "\n\t").replace("\t\t(descr", "\t(descr", 1)
        body = body[:-3] + ")\n"
    return head + body

open("airio_local.pretty/MECH_LiPo_1S_44x28x6_JST.kicad_mod", "w", encoding="utf8", newline="\n").write(fp(False))
if len(sys.argv) > 2 and sys.argv[1] == "--board-block":
    open(sys.argv[2], "w", encoding="utf8", newline="\n").write(fp(True))
