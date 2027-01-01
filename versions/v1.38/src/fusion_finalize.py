import adsk.core,adsk.fusion
C=adsk.core;F=adsk.fusion
def run(_context):
 app=C.Application.get();d=F.Design.cast(app.activeProduct);root=d.rootComponent
 assert root.attributes.itemByName('KIRA','version').value=='v1.38'
 comps={o.component.name:o.component for g in root.occurrences for o in g.component.occurrences}
 f=comps['01_Housing'].features.extrudeFeatures.item(38)
 p=f.extentOne.distance
 u=d.userParameters.add('Third_Driver_Relief_Depth',C.ValueInput.createByString(p.expression),'mm','Third driver access depth, linked to body depth')
 p.expression=u.name
 # Assign appearance colors for legibility, not physical material properties.
 base=app.materialLibraries.item(0).appearances.itemByName('ABS(白色)');assert base
 def appearance(name,rgb):
  a=d.appearances.itemByName(name) or d.appearances.addByCopy(base,name)
  C.ColorProperty.cast(a.appearanceProperties.itemById('opaque_albedo')).value=C.Color.create(*rgb,255)
  return a
 colors={'Shell':appearance('KIRA_Beige_Visual',(213,194,159)),'Black':appearance('KIRA_Black_Visual',(32,36,43)),'PCB':appearance('KIRA_PCB_Green_Visual',(26,104,72)),'Module':appearance('KIRA_Electronics_Blue_Visual',(43,78,126)),'Battery':appearance('KIRA_Battery_Gold_Visual',(217,172,64)),'Hardware':appearance('KIRA_Hardware_Grey_Visual',(143,150,157)),'Amplifier':appearance('KIRA_Amplifier_Purple_Visual',(121,63,137))}
 for group in root.occurrences:
  for o in group.component.occurrences:
   c=o.component;i=int(c.name[:2]);key='Shell' if i in [1,6,7] else ('Black' if i in [2,3,4,5,9,25] else ('PCB' if i==8 else ('Battery' if i==24 else ('Amplifier' if i==26 else ('Hardware' if i>=27 or i==11 else 'Module')))))
   c.bRepBodies.item(0).appearance=colors[key]
   if i==2 or 30<=i<=33:o.isLightBulbOn=False
 favorites=['LCD_Width','LCD_Height','LCD_X','LCD_Y','LCD_Actual_Width','LCD_Actual_Height','Wall_Thickness','End_Wall_Thickness','Front_Panel_Thickness','Lid_Thickness','Case_Length','Case_Width','Body_Depth','Screw_Diameter','Screw_Pilot_Diameter','Print_Clearance','PH2_X','PH2_Y','PH2_Width','PH2_Height','USB_C_X','USB_C_Y','USB_C_Width','USB_C_Height','Grove_X','Grove_Y','Grove_Width','Grove_Height','PCB_Screw1_X','PCB_Screw1_Y','PCB_Screw2_X','PCB_Screw2_Y','Third_Screw_X','Third_Screw_Y','USR1_X','USR1_Y','USR2_X','USR2_Y','USR3_X','USR3_Y']
 for k in favorites:
  p=d.userParameters.itemByName(k)
  if p:p.isFavorite=True
 assert d.computeAll()
 app.activeViewport.fit()
 print('Parameter count',d.userParameters.count,'sketches',sum(c.sketches.count for c in comps.values()),'fully constrained',sum(s.isFullyConstrained for c in comps.values() for s in c.sketches),'favorites',sum(p.isFavorite for p in d.userParameters))
