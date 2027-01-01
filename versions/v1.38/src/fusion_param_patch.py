# This module is appended to v1.37 native feature builder, overriding primitive creation.
# All functional profile placements and dimensions use actual driving Fusion sketch dimensions.
# Rounded rectangles are constrained rectangular sketches extruded then filleted, not fixed spline sketches.
def scalar(n):return f'{float(n):.9g}'
def linear(a,expr,b):
 a=round(a,8);b=round(b,8)
 if abs(a)<1e-8:return f'{scalar(b)} mm'
 if abs(a-1)<1e-8:res=f'({expr})'
 elif abs(a+1)<1e-8:res=f'-({expr})'
 else:res=f'{scalar(a)} * ({expr})'
 if abs(b)>1e-8:res+=f' + ({scalar(b)} mm)'
 return res
def coord(a,b,exprx,expry,c):
 terms=[]
 if abs(a)>1e-8:terms.append(linear(a,exprx,0))
 if abs(b)>1e-8:terms.append(linear(b,expry,0))
 if abs(c)>1e-8 or not terms:terms.append(f'{scalar(c)} mm')
 return ' + '.join(terms)
def get_param_plane(comp,m,z,expr,name):
 p0=q(m,0,0,z);d=vec(m);axis=max(range(3),key=lambda i:abs(d[i]))
 base=[comp.yZConstructionPlane,comp.xZConstructionPlane,comp.xYConstructionPlane][axis]
 norm=base.geometry.normal;normal=[norm.x,norm.y,norm.z]
 a=sum(normal[i]*d[i] for i in range(3));b=sum(normal[i]*(p0[i]-z*d[i]) for i in range(3))
 offs=linear(a,expr,b)
 # parametric plane even if zero, when controlled by parameter; base plane only for exact static zero.
 if abs(a*z+b)<1e-8 and expr.strip() in ['0 mm','0.0 mm']:return base
 inp=comp.constructionPlanes.createInput()
 assert inp.setByOffset(base,VAL(offs)),offs
 pl=comp.constructionPlanes.add(inp);pl.name=f'PL{comp.constructionPlanes.count:03d}_{name}';pl.isLightBulbOn=False
 return pl
def anchor(sk):
 a=sk.sketchPoints.add(P(-10,-10,0));a.isFixed=True
 return a
def dd(sk,a,b,orient,point,expr):
 dim=sk.sketchDimensions.addDistanceDimension(a,b,orient,point,True)
 assert dim,(sk.name,expr)
 dim.parameter.expression=expr
 return dim
def profile_map(sk,m,z):
 # map original local profile x/y into native sketch coordinates in mm.
 p0=skp(sk,m,0,0,z);px=skp(sk,m,1,0,z);py=skp(sk,m,0,1,z)
 return (round((px.x-p0.x)*10,7),round((py.x-p0.x)*10,7),round(p0.x*10,7),round((px.y-p0.y)*10,7),round((py.y-p0.y)*10,7),round(p0.y*10,7))
def center_expr(sk,m,z,dx,dy):
 a,b,c,d,e,f=profile_map(sk,m,z)
 return coord(a,b,dx,dy,c),coord(d,e,dx,dy,f)
def drive_center(sk,pt,a,xx,yy):
 g=pt.geometry;ax=a.geometry
 dd(sk,a,pt,F.DimensionOrientations.HorizontalDimensionOrientation,P((g.x+ax.x)/2,g.y-.3,0),f'100 mm + ({xx})')
 dd(sk,a,pt,F.DimensionOrientations.VerticalDimensionOrientation,P(g.x-.3,(g.y+ax.y)/2,0),f'100 mm + ({yy})')
def drive_circle(comp,m,z,ze,x,y,xe,ye,r,diam_expr,name):
 pl=get_param_plane(comp,m,z,ze,name)
 sk=comp.sketches.add(pl);sk.name=f'SK{comp.sketches.count:03d}_{name}'
 c=sk.sketchCurves.sketchCircles.addByCenterRadius(skp(sk,m,x,y,z),r/10)
 a=anchor(sk)
 xx,yy=center_expr(sk,m,z,xe,ye)
 drive_center(sk,c.centerSketchPoint,a,xx,yy)
 dia=sk.sketchDimensions.addDiameterDimension(c,P(c.centerSketchPoint.geometry.x+r/10+.15,c.centerSketchPoint.geometry.y+.15,0),True)
 assert dia,(sk.name,'diameter')
 dia.parameter.expression=diam_expr
 assert sk.profiles.count==1,(sk.name,sk.profiles.count)
 return sk,pl
def drive_rect(comp,n,m):
 z=n['z0'];d=n['dim'];name=n['name'];pl=get_param_plane(comp,m,z,d['Z'],name)
 sk=comp.sketches.add(pl);sk.name=f'SK{comp.sketches.count:03d}_{name}'
 cx,cy,w,h=[n[k] for k in ['cx','cy','w','h']]
 ps=[skp(sk,m,x,y,z) for x in [cx-w/2,cx+w/2] for y in [cy-h/2,cy+h/2]]
 x0=min(p.x for p in ps);x1=max(p.x for p in ps);y0=min(p.y for p in ps);y1=max(p.y for p in ps)
 ls=sk.sketchCurves.sketchLines.addTwoPointRectangle(P(x0,y0,0),P(x1,y1,0))
 # addTwoPointRectangle creates H/V rectangle geometry; add driving size and position.
 # Shared corner vertices are returned as SketchPoints; select extrema.
 pts=[p for l in ls for p in [l.startSketchPoint,l.endSketchPoint]]
 low=min(pts,key=lambda p:(round(p.geometry.x,8),round(p.geometry.y,8)))
 high=max(pts,key=lambda p:(round(p.geometry.x,8),round(p.geometry.y,8)))
 a,b,c,ax,by,cc=profile_map(sk,m,z)
 xx,yy=center_expr(sk,m,z,d['X'],d['Y'])
 ew=d['Width'] if abs(a)>.5 else d['Height'];eh=d['Height'] if abs(by)>.5 else d['Width']
 # width+height constrained diagonally, signed sketch min coordinates are controlled from fixed datum.
 anch=anchor(sk)
 dd(sk,low,high,F.DimensionOrientations.HorizontalDimensionOrientation,P((x0+x1)/2,y1+.3,0),ew)
 dd(sk,low,high,F.DimensionOrientations.VerticalDimensionOrientation,P(x1+.3,(y0+y1)/2,0),eh)
 drive_center(sk,low,anch,f'({xx}) - ({ew})/2',f'({yy}) - ({eh})/2')
 assert sk.profiles.count==1,(sk.name,sk.profiles.count)
 return sk,pl
def round_edges(comp,b,n,m):
 if n['r']<=0:return b
 axis=vec(m);edges=C.ObjectCollection.create()
 for e in b.edges:
  if not e.startVertex or not e.endVertex:continue
  a=e.startVertex.geometry;z=e.endVertex.geometry
  v=[z.x-a.x,z.y-a.y,z.z-a.z];ll=math.sqrt(sum(x*x for x in v))
  if ll>1e-6 and abs(sum(x*y for x,y in zip(v,axis))/ll)>.999999:edges.add(e)
 assert edges.count==4,(n['name'],edges.count)
 fs=comp.features.filletFeatures;inp=fs.createInput();inp.edgeSetInputs.addConstantRadiusEdgeSet(edges,VAL(n['dim']['Radius']),False)
 f=fs.add(inp);f.name='FILLET_'+n['name']
 assert f.bodies.count==1,(f.name,f.bodies.count)
 return f.bodies.item(0)
def param_leaf(comp,n,m):
 name=n['name'];d=n['dim'];op=n['op']
 if op=='cone':
  s0,p0=drive_circle(comp,m,n['z0'],d['Z'],n['x'],n['y'],d['X'],d['Y'],n['r0'],d['D1'],name+'_Base')
  s1,p1=drive_circle(comp,m,n['z0']+n['h'],f"({d['Z']})+({d['Depth']})",n['x'],n['y'],d['X'],d['Y'],n['r1'],d['D2'],name+'_Top')
  fs=comp.features.loftFeatures;li=fs.createInput(F.FeatureOperations.NewBodyFeatureOperation);li.loftSections.add(s0.profiles.item(0));li.loftSections.add(s1.profiles.item(0))
  f=fs.add(li);f.name='LOFT_'+name;s0.isVisible=False;s1.isVisible=False
 else:
  if op=='circle':sk,pl=drive_circle(comp,m,n['z0'],d['Z'],n['x'],n['y'],d['X'],d['Y'],n['r'],d['Diameter'],name)
  elif op=='rr':sk,pl=drive_rect(comp,n,m)
  else:sk,pl=sketch_profile(comp,n,m,name) # irregular wedges from v1.37
  fs=comp.features.extrudeFeatures;inp=fs.createInput(sk.profiles.item(0),F.FeatureOperations.NewBodyFeatureOperation)
  norm=pl.geometry.normal;axis=vec(m);dot=sum(a*b for a,b in zip(axis,[norm.x,norm.y,norm.z]))
  direc=F.ExtentDirections.PositiveExtentDirection if dot>0 else F.ExtentDirections.NegativeExtentDirection
  inp.setOneSideExtent(F.DistanceExtentDefinition.create(VAL(d['Depth'])),direc);f=fs.add(inp);f.name='EX_'+name;sk.isVisible=False
 assert f.bodies.count==1,(f.name,f.bodies.count)
 b=f.bodies.item(0)
 if op=='rr':b=round_edges(comp,b,n,m)
 b.name='Tool_'+name
 return b
leaf=param_leaf
def run(_context):
 app=C.Application.get()
 if _START:
  doc=app.documents.add(C.DocumentTypes.FusionDesignDocumentType);d=F.Design.cast(app.activeProduct)
  d.designType=F.DesignTypes.ParametricDesignType;d.rootComponent.attributes.add('KIRA','version','v1.38')
  for name,p in _PARAMS.items():
   u=d.userParameters.add(name,VAL(p['expression']),'mm',p['comment'])
   assert u,(name,p)
  for k in ['LCD_Width','LCD_Height','LCD_X','LCD_Y','Wall_Thickness','End_Wall_Thickness','Front_Panel_Thickness','Lid_Thickness','Screw_Diameter','Print_Clearance','USB_C_Width','USB_C_Height','Grove_Width','Grove_Height','PH2_Width','PH2_Height']:
   u=d.userParameters.itemByName(k)
   if u:u.isFavorite=True
  print('User parameters',d.userParameters.count,flush=True)
 else:
  d=F.Design.cast(app.activeProduct)
  assert d and d.rootComponent.attributes.itemByName('KIRA','version') and d.rootComponent.attributes.itemByName('KIRA','version').value=='v1.38','Activate KIRA v1.38 first'
 root=d.rootComponent
 nodes=dict(_RECIPE['printed'],**_RECIPE['references'])
 for k,limit in _TASKS:build_component(root,k,nodes[k],limit)
 app.activeViewport.fit()
 print('Timeline',d.timeline.count,'root groups',root.occurrences.count,flush=True)
