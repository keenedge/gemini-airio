# MMC5983MA LGA-16 3.0x3.0x1.0mm 3D model, dims from MMC5983MA Rev. A datasheet p.20.
# Oriented to match vario:MEMSIC_MMC5983MA_LGA-16_3x3mm_P0.5mm (pin 1 top-left). Model Y = -footprint Y.
import cadquery as cq, sys
out = sys.argv[1]; N = "MEMSIC_MMC5983MA_LGA-16_3x3mm_P0.5mm"
S, H, PT = 3.0, 1.0, 0.02
body = cq.Workplane("XY").box(S, S, H - PT, centered=(True, True, False)).translate((0, 0, PT)).edges("|Z").fillet(0.05)
dot = cq.Workplane("XY").circle(0.12).extrude(0.01).translate((-1.15, 1.15, H))
# package pads 0.325 (outward) x 0.25, inner edges 2.20 apart -> centre 1.2625 from package centre
c = 1.10 + 0.325 / 2; L, W = 0.325, 0.25
fp = []
for i, y in enumerate([-0.75, -0.25, 0.25, 0.75]): fp.append((-c, y, L, W))
for i, x in enumerate([-0.75, -0.25, 0.25, 0.75]): fp.append((x, c, W, L))
for i, y in enumerate([0.75, 0.25, -0.25, -0.75]): fp.append((c, y, L, W))
for i, x in enumerate([0.75, 0.25, -0.25, -0.75]): fp.append((x, -c, W, L))
pw = None
for x, y, w, h in fp:
    p = cq.Workplane("XY").box(w, h, PT, centered=(True, True, False)).translate((x, -y, 0))
    pw = p if pw is None else pw.union(p)
a = cq.Assembly(name="MMC5983MA")
a.add(body, name="body", color=cq.Color(0.1, 0.1, 0.1))
a.add(dot, name="pin1", color=cq.Color(0.9, 0.9, 0.9))
a.add(pw, name="pads", color=cq.Color(0.85, 0.7, 0.3))
a.save(f"{out}/{N}.step")
comp = body.union(dot).union(pw)
cq.exporters.export(comp, f"{out}/{N}.stl", tolerance=0.01, angularTolerance=0.1)
bb = comp.val().BoundingBox(); print(bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)
