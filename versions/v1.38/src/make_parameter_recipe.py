from pathlib import Path
import json
P=Path(__file__).resolve().parents[1]
r=json.loads((P/'reference/v137_recipe.json').read_text());params={}
def mm(x):return f'{float(x):.9g} mm'
def param(n,v,comment):
 e=mm(v) if isinstance(v,(int,float)) else v
 if n in params:assert params[n]['expression']==e,(n,e,params[n])
 else:params[n]={'expression':e,'comment':comment}
 return n
core={
'Case_X':(0,'Front XY datum, housing center X'),
'Case_Y':(-3.65,'Front XY datum, housing center Y'),
'Case_Length':(60,'Housing length X, excluding lanyard'),
'Case_Width':(41.1,'Housing width Y'),
'Body_Depth':(38,'Housing front to lid seam Z'),
'Wall_Thickness':(2.4,'Long side wall thickness Y'),
'End_Wall_Thickness':(3.9,'USB/Grove end wall thickness X'),
'Front_Panel_Thickness':(2.4,'Front face thickness Z'),
'Lid_Thickness':(2.5,'Back lid thickness Z'),
'Case_Corner_Radius':(2.4,'Outer corners radius'),
'Lid_Corner_Radius':(2.25,'Lid corners radius'),
'Screw_Diameter':(2.3,'Nominal self-tapping screw diameter'),
'Screw_Pilot_Diameter':('Screw_Diameter - 0.26 mm','Pilot hole diameter; verify with print coupon'),
'Screw_Boss_Diameter':(4.9,'Ordinary screw boss outside diameter'),
'Screw_Clearance_Diameter':('Screw_Diameter + 0.7 mm','Back lid clearance'),
'Clamp_Screw_Clearance_Diameter':('Screw_Diameter + 0.4 mm','Clamp clearance'),
'Print_Clearance':(.3,'Radial button running clearance, not universal printer compensation'),
'Button_Stem_Diameter':(4.6,'Printed button stem diameter'),
'Button_Flange_Diameter':(6.3,'Printed captive flange diameter'),
'Button_Pin_Diameter':(2.1,'Printed activation tip diameter'),
'Button_Bore_Diameter':('Button_Stem_Diameter + 2 * Print_Clearance','Running bore diameter'),
'Button_Flange_Pocket_Diameter':('Button_Flange_Diameter + 2 * (Print_Clearance + 0.05 mm)','Captive flange relief diameter'),
'PCB_Mount_Height':(4.48,'Top of PCB support posts'),
'LCD_X':(6.705,'Front window center X'),
'LCD_Y':(0,'Front window center Y'),
'LCD_Width':(33.1,'Front window total X width'),
'LCD_Height':(19.,'Front window total Y height'),
'LCD_Radius':(.2,'Front window corner radius'),
'LCD_Z':(-.5,'Cut start Z, slight overrun in front'),
'LCD_Depth':('Front_Panel_Thickness + 3.1 mm','Extruded cut depth'),
'USR3_X':(-15.05,'Button-side face horizontal coordinate global X'),
'USR3_Y':(7.55,'Button-side face vertical coordinate global Z'),
'PH2_X':(-9.3,'Divider passage location global X'),
'PH2_Y':(11.55,'Divider passage center height global Z'),
'PH2_Width':(11.8,'Divider passage X width'),
'PH2_Height':(9.5,'Divider passage Z height'),
'PH2_Depth':(2.95,'Through divider and adjacent carrier ledge, Y'),
'PH2_Divider_Depth':(1.6,'Initial divider cut depth Y'),
'PH2_Cut_Y':(-13.725,'Through ledge cut center global Y'),
'PH2_Divider_Cut_Y':(-14.4,'Initial divider cut center global Y'),
'Third_Screw_X':(-.35,'Third screw center X, external of PCB'),
'Third_Screw_Y':(13.85,'Third screw center Y'),
'Third_Screw_Boss_Height':(7.5,'Third screw boss top Z'),
'Third_Screw_Boss_Diameter':(5.3,'Third screw boss outside diameter'),
'LCD_Actual_Width':(32.17,'Measured LCD envelope, reference only'),
'LCD_Actual_Height':(17.62,'Measured LCD envelope, reference only'),
'LCD_Actual_X':(6.705,'Assumed physical LCD center X, fit photo'),
'LCD_Actual_Y':(0,'Assumed physical LCD center Y, fit photo'),
'PCB_Hole_Diameter':(2.5,'Manufacturer PCB nominal mounting hole diameter'),
}
for n,(v,c) in core.items():param(n,v,c)
# Add common positions so repeated cuts, supports, and hardware share them.
for i,(x,y) in enumerate([(-20.85,-10),(-20.85,10)],1):
 for ax,val in zip('XY',(x,y)):param(f'PCB_Screw{i}_{ax}',val,f'Housing PCB screw {i} center {ax}')
for i,(x,y) in enumerate([(-27.4,-9),(-27.4,9),(27.4,-9),(27.4,9)],1):
 for ax,val in zip('XY',(x,y)):param(f'Lid_Screw{i}_{ax}',val,f'Back lid and housing screw {i} center {ax}')
for i,y in enumerate([-7,7],1):
 param(f'USR{i}_X',-14.35,f'Front USR{i} hole center X');param(f'USR{i}_Y',y,f'Front USR{i} hole center Y')
def leaves(n):
 op=n['op']
 if op in ('rotate','translate'):return leaves(n['a'])
 if op in ('join','cut','intersect'):return leaves(n['a'])+leaves(n['b'])
 return [n]
def annotate(n,name,expose=False,over=None):
 over=over or {};n['name']=name
 op=n['op'];d={}
 if op=='rr':d={'X':n['cx'],'Y':n['cy'],'Width':n['w'],'Height':n['h'],'Z':n['z0'],'Depth':n['z1']-n['z0'],'Radius':n['r']}
 elif op=='circle':d={'X':n['x'],'Y':n['y'],'Diameter':2*n['r'],'Z':n['z0'],'Depth':n['z1']-n['z0']}
 elif op=='cone':d={'X':n['x'],'Y':n['y'],'D1':2*n['r0'],'D2':2*n['r1'],'Z':n['z0'],'Depth':n['h']}
 elif op=='poly':d={'Z':n['z0'],'Depth':n['z1']-n['z0']}
 n['dim']={}
 for key,value in d.items():
  if key in over:expr=over[key]
  elif expose and (key!='Radius' or value>0):expr=param(name+'_'+key,value,f'{name}: {key} in local profile frame (mm)')
  else:expr=mm(value)
  n['dim'][key]=expr
def at(k,i,name,expose=False,over=None):
 annotate(leaves(r['printed'].get(k,r['references'].get(k)))[i-1],name,expose,over)
H='01_Housing';L='02_Back_Lid'
at(H,1,'Case',False,{'X':'Case_X','Y':'Case_Y','Width':'Case_Length','Height':'Case_Width','Radius':'Case_Corner_Radius','Depth':'Body_Depth'})
at(H,2,'Cavity',False,{'X':'Case_X','Y':'Case_Y','Width':'Case_Length-2*End_Wall_Thickness','Height':'Case_Width-2*Wall_Thickness','Z':'Front_Panel_Thickness','Depth':'Body_Depth-Front_Panel_Thickness+0.5 mm'})
at(H,3,'LCD',False,{k:'LCD_'+k for k in ['X','Y','Width','Height','Z','Depth','Radius']})
for i,index in enumerate([4,6],1):
 at(H,index,f'USR{i}',True,{'X':f'USR{i}_X','Y':f'USR{i}_Y','Diameter':'Button_Bore_Diameter','Depth':'Front_Panel_Thickness+3.1 mm'})
 at(H,index+1,f'USR{i}_Pocket',True,{'X':f'USR{i}_X','Y':f'USR{i}_Y','Diameter':'Button_Flange_Pocket_Diameter'})
at(H,8,'Microphone',True)
at(H,9,'Microphone_Pocket',True,{'X':'Microphone_X','Y':'Microphone_Y'})
for i,index in enumerate([10,12],1):
 loc={'X':f'PCB_Screw{i}_X','Y':f'PCB_Screw{i}_Y'}
 at(H,index,f'PCB_Boss{i}',False,{**loc,'Diameter':'Screw_Boss_Diameter','Z':'Front_Panel_Thickness-0.25 mm','Depth':'PCB_Mount_Height-Front_Panel_Thickness+0.25 mm'})
 at(H,index+1,f'PCB_Pilot{i}',True,{**loc,'Diameter':'Screw_Pilot_Diameter','Depth':f'PCB_Mount_Height-PCB_Pilot{i}_Z+0.22 mm'})
for i in [14,15]:at(H,i,f'PCB_Support{i-13}',False,{'Z':'Front_Panel_Thickness-0.25 mm','Depth':'PCB_Mount_Height-Front_Panel_Thickness+0.25 mm'})
at(H,16,'USB_C',True);at(H,17,'Grove',True)
at(H,18,'USR3',True,{'X':'USR3_X+15.05 mm','Y':'USR3_Y-7.55 mm','Diameter':'Button_Bore_Diameter'})
at(H,19,'USR3_Pocket',True,{'X':'USR3_X+15.05 mm','Y':'USR3_Y-7.55 mm','Diameter':'Button_Flange_Pocket_Diameter'})
at(H,20,'Power_Slider',True)
for i,n in [(21,'Lanyard_Base'),(22,'Lanyard_Ring'),(23,'Lanyard_Join')]:at(H,i,n,False)
at(H,24,'Lanyard_Hole',True)
at(H,25,'Battery_Divider',True)
at(H,26,'Divider_Grove_End',True);at(H,27,'Divider_USB_End',True)
at(H,28,'PH2_Divider',False,{'X':'PH2_X','Y':'PH2_Divider_Cut_Y','Width':'PH2_Width','Height':'PH2_Divider_Depth','Z':'PH2_Y-PH2_Height/2','Depth':'PH2_Height'})
for i,n in [(29,'Battery_Stop_A'),(30,'Battery_Stop_B'),(31,'Carrier_Ledge_A'),(32,'Carrier_Ledge_B')]:at(H,i,n,False)
at(H,33,'PH2_Passage',False,{'X':'PH2_X','Y':'PH2_Cut_Y','Width':'PH2_Width','Height':'PH2_Depth','Z':'PH2_Y-PH2_Height/2','Depth':'PH2_Height'})
at(H,34,'Third_Screw_Boss',False,{'X':'Third_Screw_X','Y':'Third_Screw_Y','Diameter':'Third_Screw_Boss_Diameter','Z':'Front_Panel_Thickness-0.25 mm','Depth':'Third_Screw_Boss_Height-Front_Panel_Thickness+0.25 mm'})
at(H,35,'Third_Boss_Clip',False,{'Depth':'Third_Screw_Boss_Height'})
at(H,36,'Third_Pilot',True,{'X':'Third_Screw_X','Y':'Third_Screw_Y','Diameter':'Screw_Pilot_Diameter','Depth':'Third_Screw_Boss_Height-Third_Pilot_Z+0.2 mm'})
at(H,37,'Third_Head_Relief',True,{'X':'Third_Screw_X','Y':'Third_Screw_Y','Z':'Third_Screw_Boss_Height'})
at(H,38,'Third_Relief_Trim',False,{'Z':'Third_Head_Relief_Z','Depth':'Third_Head_Relief_Depth'} if 'Third_Head_Relief_Z' in params else {'Z':'Third_Screw_Boss_Height','Depth':'Third_Head_Relief_Depth'})
at(H,39,'Third_Driver_Relief',True,{'X':'Third_Screw_X','Y':'Third_Screw_Y','Z':'Third_Screw_Boss_Height+Third_Head_Relief_Depth','Depth':'Body_Depth+0.2 mm-Third_Screw_Boss_Height-Third_Head_Relief_Depth'})
for i,index in enumerate([40,42,44,46],1):
 loc={'X':f'Lid_Screw{i}_X','Y':f'Lid_Screw{i}_Y'}
 at(H,index,f'Lid_Boss{i}',False,{**loc,'Diameter':'Screw_Boss_Diameter','Z':'Body_Depth-6.2 mm','Depth':'6.2 mm'})
 at(H,index+1,f'Lid_Pilot{i}',True,{**loc,'Diameter':'Screw_Pilot_Diameter','Z':'Body_Depth-5.2 mm','Depth':'5.5 mm'})
at(L,1,'Lid',False,{'X':'Case_X','Y':'Case_Y','Width':'Case_Length-0.3 mm','Height':'Case_Width-0.3 mm','Radius':'Lid_Corner_Radius','Z':'Body_Depth','Depth':'Lid_Thickness'})
for i in range(1,5):at(L,i+1,f'Lid_Clearance{i}',True,{'X':f'Lid_Screw{i}_X','Y':f'Lid_Screw{i}_Y','Diameter':'Screw_Clearance_Diameter','Z':'Body_Depth-0.1 mm','Depth':'Lid_Thickness+0.4 mm'})
for i in [6,7]:at(L,i,f'Lid_Tongue{i-5}',False,{'Z':'Body_Depth-0.9 mm','Depth':'1.05 mm'})
for i in range(8,20):
 name=(f'Speaker_Slot{i-7}' if i<=12 else f'Amp_Vent{i-12}' if i<=17 else 'RESET_Access' if i==18 else 'BOOT_Access')
 at(L,i,name,True,{'Z':'Body_Depth-0.1 mm','Depth':'Lid_Thickness+0.4 mm'})
# Buttons follow the corresponding case hole center and nominal stem/flange diameter.
for i,k in enumerate(['03_USR1_Button','04_USR2_Button','05_USR3_Button'],1):
 loc={'X':f'USR{i}_X+14.35 mm','Y':f'USR{i}_Y'+('+7 mm' if i==1 else '-7 mm')} if i<3 else {'X':'USR3_X+15.05 mm','Y':'USR3_Y-7.55 mm'}
 at(k,1,f'USR{i}_Stem',False,{**loc,'Diameter':'Button_Stem_Diameter'})
 at(k,2,f'USR{i}_Chamfer',False,{**loc,'D1':'Button_Stem_Diameter','D2':'Button_Flange_Diameter'})
 at(k,3,f'USR{i}_Flange',False,{**loc,'Diameter':'Button_Flange_Diameter'})
 at(k,4,f'USR{i}_Activation_Pin',True,{**loc,'Diameter':'Button_Pin_Diameter'})
for i,n in enumerate(['Carrier_Battery_Wall','Carrier_Crossbar_A','Carrier_Button_Wall','Carrier_Crossbar_B','Carrier_Speaker_Ledge_A','Carrier_Speaker_Ledge_B','Carrier_Stop_A','Carrier_Stop_B'],1):at('06_Electronics_Carrier',i,n,False)
for i,n in enumerate(['Clamp_Foot','Clamp_Bridge','Clamp_Ring','Clamp_Ramp','Clamp_Pin','Clamp_Hole'],1):
 ov={}
 if i==3:ov={'X':'Third_Screw_X','Y':'Third_Screw_Y','Z':'Third_Screw_Boss_Height+0.05 mm','Depth':'2.35 mm'}
 if i==6:ov={'X':'Third_Screw_X','Y':'Third_Screw_Y','Diameter':'Clamp_Screw_Clearance_Diameter'}
 at('07_PCB_Clamp',i,n,i in [5,6],ov)
# Reference models: keep envelope dimensions separate from the housing opening.
for i,n in enumerate(leaves(r['references']['08_XIAO_PCB']),1):
 if i==1:annotate(n,'PCB_Outline',True)
 else:annotate(n,f'PCB_Actual_Hole{i-1}',True,{'Diameter':'PCB_Hole_Diameter'})
annotate(leaves(r['references']['09_LCD_32p17x17p62'])[0],'LCD_Actual',False,{'X':'LCD_Actual_X','Y':'LCD_Actual_Y','Width':'LCD_Actual_Width','Height':'LCD_Actual_Height'})
for k,n in r['references'].items():
 for i,leaf in enumerate(leaves(n),1):
  if 'dim' in leaf:continue
  idx=int(k[:2])
  if 27<=idx<=33:
   pos = {'X':f'PCB_Screw{idx-26}_X','Y':f'PCB_Screw{idx-26}_Y'} if idx<=28 else {'X':'Third_Screw_X','Y':'Third_Screw_Y'} if idx==29 else {'X':f'Lid_Screw{idx-29}_X','Y':f'Lid_Screw{idx-29}_Y'}
   if i==1:pos['Diameter']='Screw_Diameter+0.03 mm'
   if idx>=30:pos.update({'Z':'Body_Depth+Lid_Thickness-5 mm' if i==1 else 'Body_Depth+Lid_Thickness'})
   annotate(leaf,k+'_Shaft' if i==1 else k+'_Head',False,pos)
  elif idx>=34:
   annotate(leaf,k+('_Outer' if i==1 else '_Bore'),False,{'X':f'PCB_Screw{idx-33}_X','Y':f'PCB_Screw{idx-33}_Y'})
  else:
   annotate(leaf,k+'_'+str(i),False)
(P/'src/parameter_recipe.json').write_text(json.dumps(r,separators=(',',':')))
(P/'src/parameters.json').write_text(json.dumps(params,indent=2))
import csv
with (P/'parameter_table.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Name','Expression','Unit','Meaning']);w.writerows((k,v['expression'],'mm',v['comment']) for k,v in params.items())
print('Parameters',len(params),'Recipe',len(json.dumps(r)))
