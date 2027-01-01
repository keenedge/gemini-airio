# PAM8906 MSOP-10 3D model, dims per Diodes DS44739 Rev.1-2 p.10 (typ values)
import cadquery as cq
D=3.0; E1=3.0; A1=0.10; A2=0.86; b=0.20; c=0.15; e=0.5; E=4.90; L=0.60
body = (cq.Workplane("XY").box(E1,D,A2,centered=(True,True,False)).translate((0,0,A1))
        .edges("|Z").fillet(0.08))
# pin-1 dimple, top view top-left -> model (-x,+y)
dimple = cq.Workplane("XY").circle(0.2).extrude(0.02).translate((-E1/2+0.5,D/2-0.5,A1+A2-0.02))
body = body.cut(dimple)
zs = A1+0.35  # lead exit height
def lead(side,y):
    s = 1 if side>0 else -1
    x0=E1/2; xt=E/2
    sh = cq.Workplane("XY").box(0.30,b,c,centered=(False,True,False)).translate((x0-0.05,0,zs))
    ri = cq.Workplane("XY").box(c,b,zs+c,centered=(False,True,False)).translate((x0+0.25-c,0,0))
    ft = cq.Workplane("XY").box(xt-(x0+0.25-c),b,c,centered=(False,True,False)).translate((x0+0.25-c,0,0))
    l = sh.union(ri).union(ft)
    if s<0: l = l.mirror("YZ")
    return l.translate((0,y,0))
leads=None
# footprint y (down) for pins 1..5 = -1.0..+1.0 ; model y = -footprint y
for i in range(5):
    fy=-1.0+i*e
    for side in (-1,1):
        l=lead(side,-fy); leads=l if leads is None else leads.union(l)
a=cq.Assembly(name="PAM8906_MSOP-10")
a.add(body,name="body",color=cq.Color(0.12,0.12,0.12))
a.add(dimple,name="pin1",color=cq.Color(0.35,0.35,0.35))
a.add(leads,name="leads",color=cq.Color(0.82,0.82,0.84))
out="./PAM8906_MSOP-10_3x3mm_P0.5mm"
a.save(out+".step")
comp=body.union(leads)
cq.exporters.export(comp,out+".stl",tolerance=0.01,angularTolerance=0.1)
bb=comp.val().BoundingBox(); print(bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax)
