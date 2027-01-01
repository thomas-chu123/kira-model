import adsk.core,adsk.fusion,math
def run(_context):
 app=adsk.core.Application.get();d=adsk.fusion.Design.cast(app.activeProduct);root=d.rootComponent
 assert root.attributes.itemByName('KIRA','version').value=='v1.38'
 comps={o.component.name:o.component for g in root.occurrences for o in g.component.occurrences}
 H=comps['01_Housing'];L=comps['02_Back_Lid'];up=d.userParameters
 def outside(c,x,y,z):
  return c.bRepBodies.item(0).pointContainment(adsk.core.Point3D.create(x/10,y/10,z/10))==adsk.fusion.PointContainment.PointOutsidePointContainment
 def chk(c,xyz,want):
  v=outside(c,*xyz);assert v==want,(c.name,xyz,want,v)
 def test(name,changes,before,after):
  old={p:up.itemByName(p).expression for p in changes}
  for c,xyz,want in before:chk(c,xyz,want)
  try:
   for p,e in changes.items():up.itemByName(p).expression=e
   assert d.computeAll(),name
   for c,xyz,want in after:chk(c,xyz,want)
  finally:
   for p,e in old.items():up.itemByName(p).expression=e
   assert d.computeAll(),name+' restore'
  for c,xyz,want in before:chk(c,xyz,want)
  print('PASS',name,changes,flush=True)
 test('LCD one-sided change, other 3 edges and USB-C unchanged',{'LCD_Width':'32.9 mm','LCD_X':'6.605 mm'},
  [(H,(23.155,0,1),True),(H,(-9.9,0,1),False),(H,(-9.8,0,1),True),(H,(0,9.4,1),True),(H,(0,9.6,1),False),(H,(29,6.65,8.375),True),(H,(29,6.85,8.375),False)],
  [(H,(23.155,0,1),False),(H,(23.005,0,1),True),(H,(-9.9,0,1),False),(H,(-9.8,0,1),True),(H,(0,9.4,1),True),(H,(0,9.6,1),False),(H,(29,6.65,8.375),True),(H,(29,6.85,8.375),False)])
 test('USB-C independent width',{'USB_C_Width':'13.9 mm'},[(H,(29,6.85,8.375),False)],[(H,(29,6.85,8.375),True)])
 test('USB-C independent horizontal position',{'USB_C_X':'0.2 mm'},[(H,(29,-6.65,8.375),True),(H,(29,6.85,8.375),False)],[(H,(29,-6.65,8.375),False),(H,(29,6.85,8.375),True)])
 test('Grove independent width',{'Grove_Width':'14.4 mm'},[(H,(-29,7.15,8.68),False)],[(H,(-29,7.15,8.68),True)])
 test('Shared screw diameter: housing pilot and lid clearance',{'Screw_Diameter':'2.4 mm'},[(H,(-19.805,-10,3.5),False),(L,(-25.875,-9,39),False)],[(H,(-19.805,-10,3.5),True),(L,(-25.875,-9,39),True)])
 test('Running clearance grows USR bore',{'Print_Clearance':'0.35 mm'},[(H,(-11.725,-7,.5),False)],[(H,(-11.725,-7,.5),True)])
 test('Independent USR1 hole location',{'USR1_X':'-14.15 mm'},[(H,(-16.9,-7,.5),True)],[(H,(-16.9,-7,.5),False)])
 test('PH2 height; simultaneous divider and shelf cut',{'PH2_Height':'9.7 mm'},[(H,(-9.3,-14.4,16.35),False)],[(H,(-9.3,-14.4,16.35),True)])
 test('Front panel thickness and support height linked',{'Front_Panel_Thickness':'2.5 mm'},[(H,(0,11,2.45),True)],[(H,(0,11,2.45),False)])
 test('Wall thickness inner cavity only',{'Wall_Thickness':'2.5 mm'},[(H,(18,14.45,20),True)],[(H,(18,14.45,20),False)])
 old=up.itemByName('Lid_Thickness').expression
 try:
  up.itemByName('Lid_Thickness').expression='2.6 mm';assert d.computeAll()
  assert abs(L.bRepBodies.item(0).boundingBox.maxPoint.z*10-40.6)<.001
 finally:
  up.itemByName('Lid_Thickness').expression=old;assert d.computeAll()
 assert abs(L.bRepBodies.item(0).boundingBox.maxPoint.z*10-40.5)<.001
 print('PASS lid thickness change and restore')
 test('USR3 inward flange pocket, independent diameter',{'USR3_Pocket_Diameter':'7.2 mm'},[(H,(-12.05,15.0,7.55),True),(H,(-12.05,16.5,7.55),False),(H,(-11.5,15.0,7.55),False)],[(H,(-12.05,15.0,7.55),True),(H,(-12.05,16.5,7.55),False),(H,(-11.5,15.0,7.55),True)])
 assert abs(H.bRepBodies.item(0).volume*1000-25386.215726)<.03
 print('All altered parameters restored; exact original housing volume')
