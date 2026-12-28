"""YDP290H001-V3 screen + FPC folded in a C-bend back into J5 (Amphenol F32Q).

Datasheet p.5 mechanical drawing:
  glass 70.95 x 31.1 x 0.8, CF 68.9, POL 68.25 x 30.5, AA 66.85 x 29.1
  FPC tail 14.3 +-0.3 from glass edge to tip, 12.0 wide, tip stiffener 3.5 long x 12.5 wide,
  0.3 thick incl. PI stiffener, contacts 24 x 0.5 pitch.

Build frame (u, v, z), mm, relative to J5 origin:
  u = board X - J5.x   (+u points from J5 toward the screen's FPC edge, the J5 mouth side)
  v = -(board Y - J5.y)  (3D "up the board")
  z = height above the board top surface
"""
import math, sys
from OCP.gp import gp_Pnt, gp_Dir, gp_Ax2, gp_Ax1, gp_Trsf, gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TDataStd import TDataStd_Name

OUT = sys.argv[1]  # output dir

# ---- placement (from earlier MECH_LCD placement + J5 on the board) ----
J5_X, J5_Y = 151.115, 64.06
SCREEN_CX = 122.35 - J5_X        # screen centre, u
Z_GLASS = 3.6                    # glass underside above board top (earlier placement)
BOARD_T = 1.6

# ---- datasheet dims ----
L_GLASS, W_GLASS = 70.95, 31.1
L_CF, L_POL, W_POL = 68.9, 68.25, 30.5
L_AA, W_AA = 66.85, 29.1
T_TFT, T_CF, T_POL = 0.3, 0.3, 0.2          # sums to 0.8
FPC_LEN = 14.3                               # glass edge -> tip
FPC_W, TIP_W, TIP_L = 12.0, 12.5, 3.5
T_FLEX, T_TIP = 0.12, 0.30
BOND = 1.5                                   # FPC overlap on the TFT ledge

# ---- connector side (J5 footprint fab: body local y -2.25..+2.25, mouth at +y = +u) ----
U_TIP = -1.9          # FPC tip seated near the back of the contacts
Z_SLOT = 1.0          # FPC centreline in the connector slot

def box(u0, u1, v0, v1, z0, z1):
    return BRepPrimAPI_MakeBox(gp_Pnt(min(u0,u1), min(v0,v1), min(z0,z1)),
                               abs(u1-u0), abs(v1-v0), abs(z1-z0)).Shape()

u_edge = SCREEN_CX + L_GLASS/2            # FPC-side glass edge
u_far = SCREEN_CX - L_GLASS/2
z_tft_top = Z_GLASS + T_TFT
z_top_c = z_tft_top + T_FLEX/2            # FPC centreline where it leaves the ledge
r = (z_top_c - Z_SLOT)/2                  # bend radius (centreline)
zc = (z_top_c + Z_SLOT)/2
# L1 + pi r + L2 = FPC_LEN ; L1 = ub - u_edge ; L2 = ub - U_TIP
ub = (FPC_LEN - math.pi*r + u_edge + U_TIP)/2
L1, L2 = ub - u_edge, ub - U_TIP
assert L1 >= 0, L1

parts = []  # (name, shape, rgb)
# glass stack (CF / POL flush with the far end, ledge on the FPC side)
parts.append(("TFT glass", box(u_far, u_edge, -W_GLASS/2, W_GLASS/2, Z_GLASS, z_tft_top), (0.55,0.60,0.58)))
z_cf = z_tft_top + T_CF
parts.append(("CF glass", box(u_far, u_far+L_CF, -W_GLASS/2, W_GLASS/2, z_tft_top, z_cf), (0.62,0.66,0.64)))
pol0 = u_far + (L_CF-L_POL)/2
parts.append(("Polarizer", box(pol0, pol0+L_POL, -W_POL/2, W_POL/2, z_cf, z_cf+T_POL-0.01), (0.20,0.22,0.22)))
aa0 = u_far + (L_CF-L_AA)/2
parts.append(("Active area", box(aa0, aa0+L_AA, -W_AA/2, W_AA/2, z_cf+T_POL-0.01, z_cf+T_POL), (0.80,0.83,0.78)))
# driver IC on the ledge (COG, approximate)
ledge0 = u_far + L_CF
parts.append(("ST7305 COG", box(ledge0+0.15, u_edge-BOND-0.1, -8, 8, z_tft_top, z_tft_top+0.25), (0.08,0.08,0.08)))

# FPC: bonded strip on ledge + straight L1 + half-ring + straight to tip
t = T_FLEX
flex = box(u_edge-BOND, ub, -FPC_W/2, FPC_W/2, z_top_c-t/2, z_top_c+t/2)
ax = gp_Ax2(gp_Pnt(ub, -FPC_W/2, zc), gp_Dir(0,1,0), gp_Dir(0,0,1))   # sweep from +z through +u to -z
outer = BRepPrimAPI_MakeCylinder(ax, r+t/2, FPC_W, math.pi).Shape()
inner = BRepPrimAPI_MakeCylinder(ax, r-t/2, FPC_W, math.pi).Shape()
ring = BRepAlgoAPI_Cut(outer, inner).Shape()
flex = BRepAlgoAPI_Fuse(flex, ring).Shape()
flex = BRepAlgoAPI_Fuse(flex, box(U_TIP+TIP_L, ub, -FPC_W/2, FPC_W/2, Z_SLOT-t/2, Z_SLOT+t/2)).Shape()
parts.append(("FPC", flex, (0.85,0.45,0.08)))
# stiffened tip: 3.5 long, 12.5 wide, 0.3 thick, contacts underneath
z_tb = Z_SLOT - t/2
parts.append(("FPC stiffener", box(U_TIP, U_TIP+TIP_L, -TIP_W/2, TIP_W/2, z_tb+0.02, z_tb+T_TIP), (0.70,0.40,0.10)))
parts.append(("FPC contacts", box(U_TIP, U_TIP+2.5, -11.5/2-0.15, 11.5/2+0.15, z_tb, z_tb+0.02), (0.85,0.70,0.30)))

def xf(shape, trsf):
    return BRepBuilderAPI_Transform(shape, trsf, True).Shape()

# KiCad model frame for J5 (footprint rot 90): (xm, ym) = (v, -u)
t_model = gp_Trsf(); t_model.SetRotation(gp_Ax1(gp_Pnt(0,0,0), gp_Dir(0,0,1)), -math.pi/2)
# KiCad STEP-export frame: X = board X, Y = -board Y, Z from board bottom
t_board = gp_Trsf(); t_board.SetTranslation(gp_Vec(J5_X, -J5_Y, BOARD_T))

def compound(shapes):
    c = TopoDS_Compound(); b = BRep_Builder(); b.MakeCompound(c)
    for s in shapes: b.Add(c, s)
    return c

# ---- STEP with colours, J5 model frame ----
doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
for name, s, rgb in parts:
    lab = st.AddShape(xf(s, t_model), False)
    TDataStd_Name.Set_s(lab, TCollection_ExtendedString(name))
    ct.SetColor(lab, Quantity_Color(*rgb, Quantity_TOC_RGB), XCAFDoc_ColorType.XCAFDoc_ColorSurf)
w = STEPCAFControl_Writer(); w.SetColorMode(True); w.SetNameMode(True)
w.Transfer(doc, STEPControl_AsIs)
assert w.Write(OUT + "/YDP290H001_LCD_FPC_Cbend.step") == 1

# ---- STL, board frame (matches kicad-cli STEP export of the board) ----
board = compound([xf(s, t_board) for _, s, _ in parts])
BRepMesh_IncrementalMesh(board, 0.02, False, 0.2, True)
sw = StlAPI_Writer(); sw.ASCIIMode = False
assert sw.Write(board, OUT + "/YDP290H001_LCD_FPC_Cbend_board.stl")

bb = Bnd_Box(); BRepBndLib.Add_s(board, bb)
print("r=%.2f  L1=%.2f  pi*r=%.2f  L2=%.2f  sum=%.2f" % (r, L1, math.pi*r, L2, L1+math.pi*r+L2))
print("bend outer board X = %.3f (board edge 159.85)" % (J5_X + ub + r + t/2))
print("mouth board X = %.3f, glass edge board X = %.3f" % (J5_X+2.25, J5_X+u_edge))
m=bb.CornerMin();M=bb.CornerMax();print("STL bbox", [round(x,2) for x in (m.X(),m.Y(),m.Z(),M.X(),M.Y(),M.Z())])
