"""1S LiPo pouch 44 x 28 x 6 mm on the back of the board, with a 2-wire lead
into a JST PHR-2 plug mated with J3 (JST S2B-PH-K side entry, B.Cu).

Board placement (board coordinates, mm, h = height below the board bottom):
  pouch centre (PX, PY) = (115.09, 59.53); overall X PX-22 .. PX+22, Y PY-14 .. PY+14,
  h 0.3 .. 6.3 (0.3 mm thermal pad gap)
    sealed head   first 3 mm at -X (west), 4.0 thick, PCM under yellow tape, wires leave its -X face
    cell body     the other 41 mm, full 6.0 thick
  covers RT1's 4 x 4 B.Cu pad at (103.75, 64.02); clears SW2 (Y > 81.56), J3 (X > 143.4),
  J4 (now bottom right, Y > 84.1) and the front-part THT legs at the top and bottom edges.
  J3 pins at X 150.2, Y 79.13 (1, BAT+) and 77.13 (2, GND); the header body runs -X to its
  mouth at X 143.95. The PHR-2 plug (5.8 wide x 4.5 thick) sits in it and shows 3.0 mm
  out of the mouth. Red/black 1.0 mm leads leave the head toward J4, turn down past the
  pouch's bottom corner (below J4) and run back +X along the pouch's bottom edge into the plug.

Outputs (argument = output dir):
  LiPo_1S_44x28x6_JST_J3.step      model frame of footprint airio_local:MECH_LiPo_1S_44x28x6_JST
                                   (B.Cu, origin = pouch centre (PX, PY), rot 0):
                                   x = X - PX, y = Y - PY, z = h (KiCad flips back-side models)
  LiPo_1S_44x28x6_JST_J3_board.stl kicad-cli STEP-export frame: X, -Y, Z from board bottom (z = -h)
"""
import math, sys
from OCP.gp import gp_Pnt, gp_Dir, gp_Ax2, gp_Vec, gp_Trsf, gp_Circ
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepBuilderAPI import (BRepBuilderAPI_Transform, BRepBuilderAPI_MakeEdge,
                                BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeFace)
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipe
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.TopoDS import TopoDS_Compound, TopoDS
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRep import BRep_Builder
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GC import GC_MakeArcOfCircle
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TDataStd import TDataStd_Name

OUT = sys.argv[1]
PX, PY = 115.09, 59.53        # pouch centre (board coords), Dec 28: 5 mm west of Max's 120.09
OX, OY = PX, PY               # footprint origin = pouch centre

# ---- geometry in (X, Y, h) board coords ----
XH, X0, X1 = PX - 22, PX - 19, PX + 22      # head face, head/cell joint, cell +X end
Y0, Y1 = PY - 14, PY + 14
GAP, T_CELL, T_HEAD = 0.3, 6.0, 4.0
J3_MOUTH = 143.95
PIN1_Y, PIN2_Y = 79.13, 77.13
PLUG_OUT, PLUG_W, PLUG_T = 3.0, 5.8, 4.5
H_WIRE = GAP + 0.15 + PLUG_T / 2       # wire centreline height = plug centre
D_WIRE = 1.0


def box(x0, x1, y0, y1, h0, h1):
    return BRepPrimAPI_MakeBox(gp_Pnt(min(x0, x1), min(y0, y1), min(h0, h1)),
                               abs(x1 - x0), abs(y1 - y0), abs(h1 - h0)).Shape()


def fillet_all(shape, r):
    f = BRepFilletAPI_MakeFillet(shape)
    e = TopExp_Explorer(shape, TopAbs_EDGE)
    while e.More():
        f.Add(r, TopoDS.Edge(e.Current())); e.Next()
    return f.Shape()


def lead_path(ye, xc1, r1, yt, r2, xend, xstart):
    """-X out of the head face, 90 deg bend r1 to +Y, straight down, 90 deg bend r2 to +X, run to the plug.
    Returns (kind, points) segments in board (X, Y)."""
    q = math.sqrt(0.5)
    yc = ye + r1
    xv = xc1 - r1
    y1 = yt - r2
    return [("L", (xstart, ye), (xc1, ye)),
            ("A", (xc1, ye), (xc1 - r1 * q, yc - r1 * q), (xv, yc)),
            ("L", (xv, yc), (xv, y1)),
            ("A", (xv, y1), (xv + r2 - r2 * q, y1 + r2 * q), (xv + r2, yt)),
            ("L", (xv + r2, yt), (xend, yt))]


def wire_tube(segs, h):
    mw = BRepBuilderAPI_MakeWire()
    P = lambda p: gp_Pnt(p[0], p[1], h)
    for sg in segs:
        if sg[0] == "L":
            mw.Add(BRepBuilderAPI_MakeEdge(P(sg[1]), P(sg[2])).Edge())
        else:
            mw.Add(BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(P(sg[1]), P(sg[2]), P(sg[3])).Value()).Edge())
    path = mw.Wire()
    (x0, y0), (x1, y1) = segs[0][1], segs[0][2]
    L = math.hypot(x1 - x0, y1 - y0)
    circ = gp_Circ(gp_Ax2(P(segs[0][1]), gp_Dir((x1 - x0) / L, (y1 - y0) / L, 0)), D_WIRE / 2)
    prof = BRepBuilderAPI_MakeFace(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circ).Edge()).Wire()).Face()
    return BRepOffsetAPI_MakePipe(path, prof).Shape()


parts = []
cell = fillet_all(box(X0, X1, Y0, Y1, GAP, GAP + T_CELL), 1.2)
parts.append(("LiPo pouch", cell, (0.66, 0.68, 0.71)))
parts.append(("Pouch label", box(X0 + 6, X1 - 5, Y0 + 4, Y1 - 4, GAP + T_CELL, GAP + T_CELL + 0.05), (0.10, 0.22, 0.50)))
hy0, hy1 = Y0 + 1.0, Y1 - 1.0
head = fillet_all(box(XH, X0 + 0.5, hy0, hy1, GAP + (T_CELL - T_HEAD) / 2 - 0.6, GAP + (T_CELL + T_HEAD) / 2 - 0.6), 0.6)
parts.append(("PCM head tape", head, (0.95, 0.72, 0.10)))

# plug: visible part out of the J3 mouth, plus 2 mm hidden inside the header cavity
pc = (PIN1_Y + PIN2_Y) / 2
px0 = J3_MOUTH - PLUG_OUT
parts.append(("PHR-2 plug", box(px0, J3_MOUTH + 2.0, pc - PLUG_W / 2, pc + PLUG_W / 2, GAP + 0.15, GAP + 0.15 + PLUG_T), (0.94, 0.92, 0.84)))
parts.append(("PHR-2 latch", box(px0 + 0.6, J3_MOUTH, pc - 1.2, pc + 1.2, GAP + 0.15 + PLUG_T, GAP + 0.15 + PLUG_T + 0.35), (0.94, 0.92, 0.84)))

# leads, red = BAT+ to pin 1, black = GND to pin 2. Both leave the head face 1 mm toward J4,
# bend down (first bends concentric: black inner r 1.2, red outer r 2.3), drop past the pouch's
# bottom-left corner below J4, bend back to +X (black r 1.2 inner, red r 2.3) and run straight to
# the plug at the pin heights. Centreline gap >= 1.1 mm (checked below).
H = H_WIRE
XC1 = XH - 1.0
leads = [("Lead GND (black)", lead_path(Y1 - 1.5, XC1, 1.2, PIN2_Y, 1.2, px0 + 0.5, XH + 0.5), (0.08, 0.08, 0.08)),
         ("Lead BAT+ (red)",  lead_path(Y1 - 2.6, XC1, 2.3, PIN1_Y, 2.3, px0 + 0.5, XH + 0.5), (0.80, 0.08, 0.06))]
for name, segs, rgb in leads:
    parts.append((name, wire_tube(segs, H), rgb))


def sample(segs, n=60):
    out = []
    for sg in segs:
        if sg[0] == "L":
            (a0, b0), (a1, b1) = sg[1], sg[2]
            out += [(a0 + (a1 - a0) * i / n, b0 + (b1 - b0) * i / n) for i in range(n + 1)]
        else:
            c = GC_MakeArcOfCircle(gp_Pnt(*sg[1], 0), gp_Pnt(*sg[2], 0), gp_Pnt(*sg[3], 0)).Value()
            f, l = c.FirstParameter(), c.LastParameter()
            out += [(c.Value(f + (l - f) * i / n).X(), c.Value(f + (l - f) * i / n).Y()) for i in range(n + 1)]
    return out
sb, sr = sample(leads[0][1]), sample(leads[1][1])
dmin = min(math.dist(p, q) for p in sb for q in sr)
print("lead centreline min gap %.2f mm; red lead min X %.2f" % (dmin, min(p[0] for p in sr)))
assert dmin >= D_WIRE + 0.05


def xf(shape, t):
    return BRepBuilderAPI_Transform(shape, t, True).Shape()


def compound(shapes):
    c = TopoDS_Compound(); b = BRep_Builder(); b.MakeCompound(c)
    for s in shapes: b.Add(c, s)
    return c

# (X, Y, h) -> footprint model frame (X-OX, Y-OY, h)
t_model = gp_Trsf(); t_model.SetTranslation(gp_Vec(-OX, -OY, 0))
# (X, Y, h) -> STEP-export frame (X, -Y, -h): mirror in the XY plane... use 180 deg about X
t_board = gp_Trsf(); t_board.SetMirror(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(0, 1, 0)))  # Y -> -Y
t_board2 = gp_Trsf(); t_board2.SetMirror(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)))  # Z -> -Z

doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
for name, s, rgb in parts:
    lab = st.AddShape(xf(s, t_model), False)
    TDataStd_Name.Set_s(lab, TCollection_ExtendedString(name))
    ct.SetColor(lab, Quantity_Color(*rgb, Quantity_TOC_RGB), XCAFDoc_ColorType.XCAFDoc_ColorSurf)
w = STEPCAFControl_Writer(); w.SetColorMode(True); w.SetNameMode(True)
w.Transfer(doc, STEPControl_AsIs)
assert w.Write(OUT + "/LiPo_1S_44x28x6_JST_J3.step") == 1

board = compound([xf(xf(s, t_board), t_board2) for _, s, _ in parts])
BRepMesh_IncrementalMesh(board, 0.02, False, 0.2, True)
sw = StlAPI_Writer(); sw.ASCIIMode = False
assert sw.Write(board, OUT + "/LiPo_1S_44x28x6_JST_J3_board.stl")
bb = Bnd_Box(); BRepBndLib.Add_s(board, bb)
m = bb.CornerMin(); M = bb.CornerMax()
print("STL bbox", [round(v, 2) for v in (m.X(), m.Y(), m.Z(), M.X(), M.Y(), M.Z())])
