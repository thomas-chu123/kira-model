import adsk.core,adsk.fusion
def run(_context):
 d=adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct);root=d.rootComponent
 assert root.attributes.itemByName('KIRA','version').value=='v1.38'
 comps={o.component.name:o.component for g in root.occurrences for o in g.component.occurrences}
 up=d.userParameters
 def add(name,expression,comment):
  p=up.itemByName(name)
  if not p:p=up.add(name,adsk.core.ValueInput.createByString(expression),'mm',comment)
  assert p
  return p
 def alias(comp,index,base,diam=True,depth=True):
  s=comp.sketches.item(index);f=comp.features.extrudeFeatures.item(index)
  if diam:
   dims=[a for a in s.sketchDimensions if a.objectType=='adsk::fusion::SketchDiameterDimension']
   assert len(dims)==1,(s.name,[a.objectType for a in s.sketchDimensions])
   q=dims[0].parameter;name=base+'_Diameter'
   if q.expression!=name:
    add(name,q.expression,'Individual hole diameter, default linked to shared standard')
    q.expression=name
  if depth:
   q=f.extentOne.distance;name=base+'_Depth'
   if q.expression!=name and not (up.itemByName(name) and name in q.expression):
    add(name,q.expression,'Individual cut depth, default linked to shared standard')
    q.expression=name
 h=comps['01_Housing'];b=comps['02_Back_Lid'];p=comps['08_XIAO_PCB'];c=comps['07_PCB_Clamp']
 for index,name in [(3,'USR1'),(4,'USR1_Pocket'),(5,'USR2'),(6,'USR2_Pocket'),(10,'PCB_Pilot1'),(12,'PCB_Pilot2'),(17,'USR3'),(18,'USR3_Pocket'),(35,'Third_Pilot'),(40,'Lid_Pilot1'),(42,'Lid_Pilot2'),(44,'Lid_Pilot3'),(46,'Lid_Pilot4')]:
  alias(h,index,name)
 for i in range(1,5):alias(b,i,f'Lid_Clearance{i}')
 for i in range(7,19):
  name=f'Speaker_Slot{i-6}' if i<=11 else f'Amp_Vent{i-11}' if i<=16 else 'RESET_Access' if i==17 else 'BOOT_Access'
  alias(b,i,name,False,True)
 for i in range(1,5):alias(p,i,f'PCB_Actual_Hole{i}',True,True)
 # Clamp sketch index/feature order are aligned; its final hole is separately editable.
 alias(c,5,'Clamp_Hole',True,True)
 assert d.computeAll()
 print('User parameters after aliases',up.count)
 for k in ['LCD_Width','LCD_Height','Screw_Diameter','Print_Clearance','USR1_Diameter','Lid_Pilot1_Depth','Lid_Clearance1_Diameter','PH2_Height']:
  print(k,up.itemByName(k).expression)
