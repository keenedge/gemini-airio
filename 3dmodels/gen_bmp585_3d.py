import cadquery as cq
S=3.25; TS=0.34
sub = cq.Workplane("XY").box(S,S,TS-0.03,centered=(True,True,False)).translate((0,0,0.03)).edges("|Z").fillet(0.05)
# pin1 dot on top of substrate (top view top-left -> model (-x,+y)), 0.275 dia recess-look: small cylinder
dot = cq.Workplane("XY").circle(0.1375).extrude(0.01).translate((-S/2+0.275,S/2-0.275,TS))
lid = (cq.Workplane("XY").workplane(offset=TS).circle(3.05/2).extrude(0.81-TS)
       .faces(">Z").workplane().circle(2.55/2).extrude(0.80)
       .faces(">Z").workplane().circle(3.0/2).extrude(1.86-1.61))
lid = lid.cut(cq.Workplane("XY").workplane(offset=1.86-0.35).circle(2.2/2).extrude(0.4))
gel = cq.Workplane("XY").workplane(offset=1.86-0.35).circle(2.2/2-0.001).extrude(0.02)
# pads (bottom, model coords: Y up => footprint y negated)
pads=[(1,-1.225,-1.1,0.55,0.8),(2,-1.225,0,0.55,0.8),(3,-1.225,1.1,0.55,0.8),(4,0,1.225,0.8,0.55),
      (5,1.225,1.1,0.55,0.8),(6,1.225,0,0.55,0.8),(7,1.225,-1.1,0.55,0.8),(8,0,-1.225,0.8,0.55)]
pw=None
for n,x,y,w,h in pads:
    p=cq.Workplane("XY").box(w,h,0.03,centered=(True,True,False)).translate((x,-y,0))
    pw=p if pw is None else pw.union(p)
a=cq.Assembly(name="BMP585")
a.add(sub,name="substrate",color=cq.Color(0.15,0.25,0.15))
a.add(dot,name="pin1",color=cq.Color(0.9,0.9,0.9))
a.add(lid,name="lid",color=cq.Color(0.8,0.8,0.82))
a.add(gel,name="gel",color=cq.Color(0.1,0.1,0.1))
a.add(pw,name="pads",color=cq.Color(0.85,0.7,0.3))
a.save("/tmp/work/Bosch_BMP585_LGA-8_3.25x3.25mm.step")
comp = sub.union(dot).union(lid).union(gel).union(pw)
cq.exporters.export(comp,"/tmp/work/Bosch_BMP585_LGA-8_3.25x3.25mm.stl",tolerance=0.01,angularTolerance=0.1)
bb=comp.val().BoundingBox(); print(bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax)
