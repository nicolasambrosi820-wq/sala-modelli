import os,json
root=os.path.dirname(os.path.abspath(__file__))
source=open(os.path.join(root,'batch03_elac.py'),encoding='utf-8-sig').read().split('for cfg in CONFIGS:')[0]
exec(source)
OUT=os.path.join(root,'batch04');os.makedirs(OUT,exist_ok=True)
rows=json.load(open(os.path.join(root,'batch04.json')))
CONFIGS=[(n,w/1000,h/1000,d/1000) for n,h,w,d,*rest in rows]
P.extend([('Graphite',(.088,.09,.105),.4,.4,1),('Alloy',(.62,.64,.65),.37,.6,2),('Polypropylene',(.029,.032,.039),.53,.1,0),('Lacquer',(.009,.009,.011),.19,.25,1)])
exec(source[source.index('def export2'):source.index(' S=1024;T=256;pixels=')].replace('export2','meshOnly')+' S=1024;T=256\n'+source[source.index(' V=[];UV=[];NO='):source.index('def render2')])
def build(i):
 materials()
 name,W,H,D=CONFIGS[i];drivers,places=rows[i][-2:]
 evo=6<=i<=13;zx=40<=i<=46;qx=34<=i<=39;lx=27<=i<=33
 d11=14<=i<=21;old=i>=48;silver=14<=i<=26 or old
 center=W>H;tower=H>.7
 slot=i in [6,7,8,9,11,15,16,17,18,19,20,21,23,24,25,26]
 base=(.048 if i in (3,4,8,9) else .027 if tower else .016 if not center else .010) if slot or tower else 0
 w=W-(.068 if i in (8,9) else .028 if tower and zx else .009 if i==38 else 0)
 F=-D/2+.011;B=D/2-.022;z0=(H+base)/2
 curve=.17 if old or d11 and not center else .10 if zx or evo else 0
 def body(n,y1,y2,width,m,r,taper=False):
  o=box(n,(0,(y1+y2)/2,z0),(width,y2-y1,H-base),m,0)
  if taper:
   bpy.context.view_layer.objects.active=o
   bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.subdivide(number_cuts=7);bpy.ops.object.mode_set(mode='OBJECT')
   for v in o.data.vertices:v.co.x*=1-curve*(v.co.y/(y2-y1)+.5)**2
  mod=o.modifiers.new('Roundover','BEVEL');mod.width=r;mod.segments=5;mod.limit_method='ANGLE'
  o.modifiers.new('Surface normals','WEIGHTED_NORMAL');apply(o);return o
 baffle=.019 if not (qx or zx or evo) else .039
 cab=body('Vented cabinet',F+baffle,B,w,15 if zx else 0,.005 if curve or qx else .0015,curve>0)
 face=body('Front baffle',F,F+baffle,w-.0004,15 if d11 or zx or old else 1,.017 if zx or evo or qx else .002)
 if base:
  if slot or zx:
   box('Floating plinth',(0,(F+B)/2,base*.29),(w*.99,(B-F)*.98,base*.48),2,.002)
   box('Slot duct',(0,(F+B)/2,base*.73),(w*.79,(B-F)*.76,base*.54),5,.001)
  if tower:
   for y in (F+.035,B-.035):
    for sign in (-1,1):
     xx=sign*(W/2-(.012 if i in (8,9) or zx else .019))
     if i in (3,4,8,9,11) or qx or zx:
      box('Stabiliser',(xx*.78,y,base*.77),(W*.29,.029,.012),11,.003)
     cyl('Lock nut',(xx,y,.011),.009,.013,12,12);cyl('Foot',(xx,y,base*.36),.006,base*.72,2)
 def ribs(x,z,r,count,depth):
  vs=[];fs=[]
  for k in range(count):
   a=2*pi*k/count;j=len(vs)
   for rad,ang,dy in [(.84,-.38,0),(.99,-.48,0),(.99,.48,0),(.84,.38,0),(.94,0,.0023)]:
    t=a+ang*2*pi/count;vs.append((x+r*rad*cos(t),F-depth-dy,z+r*rad*sin(t)))
   for u in range(4):fs.append((j+u,j+(u+1)%4,j+4))
  me=bpy.data.meshes.new('Ridges');me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new('Radial damping fins',me);bpy.context.collection.objects.link(o);finish(o,'Radial damping fins',12 if zx or lx else 11)
 for j,(code,pos) in enumerate(zip(drivers,places)):
  x=int(pos)/1000-W/2 if center else 0;z=H/2+base/2 if center else int(pos)/1000
  if i==12 and j in [1,2]:z=.174 if j==1 else .074
  tweet=code.startswith('t');amt=code.startswith('r');mid=code=='50';side=code=='300'
  r=(.044 if i in [11,12,13] else .054) if amt else .045 if mid else (.038 if old else .048 if lx or qx or zx else .055 if d11 else .048) if tweet else int(code)*.00052
  if i in (20,21,22):r=min(r,.048 if tweet else .071)
  if i in (27,32):r=.044 if tweet else .059
  if i==41 and tweet:r=.045
  start=len(objects)
  def L(n,prof,m,N=72):return lathe(n,x,F,z,[(a*r,b*r) for a,b in prof],m,N=N)
  if not side:
   hole(face,x,F,z,r*.858,.105)
   if r*.34>baffle:hole(cab,x,F,z,r*.858,.115)
  rim=8 if silver else 12 if zx or lx else 11
  L('Trim',[(1,-.005),(1,.018),(.984,.035),(.93,.04),(.89,.034),(.83,.013)],rim)
  if silver:L('Bright edge',[(.96,.041),(.94,.046),(.91,.042),(.898,.037)],13)
  if (lx or qx or zx) and not tweet and not side:ribs(x,z,r,48,.04*r)
  if amt:
   L('AMT mount',[(.92,.032),(.8,.03),(0,.03)],2)
   a=.035 if i<=10 else .030
   box('AMT recess',(x,F-.0026,z),(a*2.12,.0016,a*1.14),5,.0006)
   for k in range(13):box('Folded diaphragm',(x,F-.0038,z+a*(k-6)/14),(a*1.93,.0007,a*.042),6,.00015)
   for k in (-1,0,1):box('AMT brace',(x+a*.52*k,F-.0045,z),(.0018,.001,a),2,.0002)
  elif tweet or mid:
   q=(.025 if mid else .019 if code=='t38' else .0125)/r
   L('Waveguide',[(.925,.035),(.82,.029),(.7,.012),(.55,-.04),(q,-.091)],2 if not zx else 12)
   if code=='t38':
    L('Ring diaphragm',[(q,-.09),(.86*q,.014),(.69*q,.034),(.5*q,-.049),(.40*q,-.086)],4)
    L('Phase plug',[(.41*q,-.09),(.32*q,.021),(.19*q,.082),(0,.114)],15)
   else:L('Textile dome',[(q*cos(k*pi/24),-.091+q*.59*sin(k*pi/24)) for k in range(13)],9)
   if old:
    for k in range(6):lathe('Fastener',x+r*.94*cos(k*pi/3),F,z+r*.94*sin(k*pi/3),[(.003,.002),(.002,.0027),(0,.0027)],2,N=10)
  else:
   L('Roll surround',[(.9,.033),(.839,.025),(.823,.054),(.79,.079),(.75,.085),(.708,.072),(.677,.042),(.66,.009)],4)
   cone=13 if zx else 14 if lx or qx or i<6 or i==47 else 3
   L('Diaphragm',[(.67,.011),(.575,-.059),(.45,-.151),(.3,-.239),(.21,-.276),(0,-.309)],cone)
   if not (lx or qx or zx):L('Dust dome',[(.33,-.218),(.302,-.173),(.229,-.134),(.15,-.11),(0,-.096)],15 if d11 or old else 9)
  if side:
   bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=r*.85,depth=.17,location=(w/2,0,z),rotation=(0,pi/2,0));tool=bpy.context.object
   bpy.context.view_layer.objects.active=cab;cut=cab.modifiers.new('Side recess','BOOLEAN');cut.object=tool;cut.operation='DIFFERENCE';bpy.ops.object.modifier_apply(modifier=cut.name);bpy.data.objects.remove(tool,do_unlink=True)
   for o in objects[start:]:
    for v in o.data.vertices:v.co.x,v.co.y=w/2+F-v.co.y,v.co.x
 def rearPort(x,z,r,oval=False):
  start=len(objects)
  lathe('Flare',x,B,z,[(r*1.25,0),(r*1.2,.002),(r,.002),(r*.86,-.003),(r*.78,-.012),(r*.76,-.044),(0,-.045)],2,True)
  lathe('Tunnel',x,B,z,[(r*.77,-.01),(r*.76,-.038),(0,-.039)],5,True)
  if oval:
   for o in objects[start:]:
    for v in o.data.vertices:v.co.z=z+(v.co.z-z)*1.51
  bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=r,depth=.113,location=(x,B,z),rotation=(pi/2,0,0));tool=bpy.context.object
  if oval:tool.scale.y=1.51
  bpy.context.view_layer.objects.active=cab;cut=cab.modifiers.new('Rear vent','BOOLEAN');cut.object=tool;cut.operation='DIFFERENCE';bpy.ops.object.modifier_apply(modifier=cut.name);bpy.data.objects.remove(tool,do_unlink=True)
 if i in (10,12,13,39,45,46):
  for sign in (-1,1):rearPort(sign*W*.254,H*.49,.024)
 elif i in (48,29,30,31,36,37,38,42,43,44):
  for v in ((.8,.49) if i==48 else (.82,.606) if lx else (.76,.35) if i!=38 else (.56,.276)):rearPort(0,H*v,.034 if not lx else .031,qx or zx)
 elif i in (0,1,2,3,4,14,22,27,28,34,35,40,41,49):rearPort(0,H*(.66 if qx or zx else .786 if not tower else .85),min(.037,W*.158),qx or zx)
 tz=.09 if tower else H*.5 if center else .072 if H>.27 else .058
 tx=-W*.27 if i in (20,21) else 0
 if qx or zx:tz=.058 if not tower else .102
 if i in (14,22):
  lathe('Terminal cup',tx,B,tz,[(.039,0),(.038,.003),(.031,.004),(0,.003)],2,True)
 else:
  width=.103 if lx or zx or qx else .034 if i<=5 or i in (15,16,47) else .08
  box('Terminal panel',(tx,B+.001,tz),(width,.004,.079 if not tower else .103),2,.0015)
  if zx or qx or lx:lathe('Socket well',tx,B,tz,[(.041,.003),(.037,.005),(.034,.004),(0,.004)],5,True)
 if i<=5 or i in (15,16,47):pins=[(0,-.019),(0,.019)]
 elif lx and tower:pins=[(-.033,0),(-.012,0),(.012,0),(.033,0)]
 elif (tower and (qx or zx or d11) or i in (11,12,13,23,24,25,26,48,49)):
  pins=[(x,z) for z in (-.018,.018) for x in (-.014,.014)]
  for x in [-.014,.014]:box('Bi-wire link',(tx+x,B+.009,tz),(.009,.0015,.04),8 if qx or zx else 6,.0004)
 else:pins=[(-.016,0),(.016,0)]
 for k,(x,z) in enumerate(pins):
  for profile,m,N in [([(.008,.002),(.008,.008),(.005,.009)],7 if k%2 else 4,24),([(.005,.008),(.005,.012),(.007,.012),(.007,.019),(.006,.021),(.003,.021),(.003,.014),(0,.014)],8 if zx or qx else 6,16)]:
   lathe('Binding post',tx+x,B,tz+z,profile,m,True,N)
 bpy.context.view_layer.update()
for i in (list(map(int,sys.argv[sys.argv.index('--')+1:])) if '--' in sys.argv else range(50)):
 build(i);name=CONFIGS[i][0]
 (export2 if i==0 else meshOnly)(name)
 if os.getenv("SALA_RENDER") and i in (7,16,30,38,44):render2(name,CONFIGS[i][1:])



