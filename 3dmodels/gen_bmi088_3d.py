# Bosch BMI088 LGA-16 4.5x3.0x0.95mm 3D model, dims from BST-BMI088-DS000-19 Fig. 10.
# Oriented to match vario:Bosch_BMI088_LGA-16_3x4.5mm_P0.5mm (landscape, pin 1 top-left). Model Y = -footprint Y.
import cadquery as cq, sys
out = sys.argv[1]; N = "Bosch_BMI088_LGA-16_3x4.5mm_P0.5mm"
LX, LY, H, PT = 4.5, 3.0, 0.95, 0.02
body = cq.Workplane("XY").box(LX, LY, H - PT, centered=(True, True, False)).translate((0, 0, PT)).edges("|Z").fillet(0.05)
dot = cq.Workplane("XY").circle(0.15).extrude(0.01).translate((-1.85, 1.1, H))
# package pads: rows 0.25 x 0.475 at y = +/-2.33/2; end pads 0.475 x 0.25 at x = +/-3.83/2
pads = [(-1.5 + 0.5 * i, -1.165, 0.25, 0.475) for i in range(7)] + [(1.915, 0, 0.475, 0.25)] + \
       [(1.5 - 0.5 * i, 1.165, 0.25, 0.475) for i in range(7)] + [(-1.915, 0, 0.475, 0.25)]
pw = None
for x, y, w, h in pads:
    p = cq.Workplane("XY").box(w, h, PT, centered=(True, True, False)).translate((x, -y, 0))
    pw = p if pw is None else pw.union(p)
a = cq.Assembly(name="BMI088")
a.add(body, name="body", color=cq.Color(0.12, 0.12, 0.12))
a.add(dot, name="pin1", color=cq.Color(0.9, 0.9, 0.9))
a.add(pw, name="pads", color=cq.Color(0.85, 0.7, 0.3))
a.save(f"{out}/{N}.step")
comp = body.union(dot).union(pw)
cq.exporters.export(comp, f"{out}/{N}.stl", tolerance=0.01, angularTolerance=0.1)
bb = comp.val().BoundingBox(); print(bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)
