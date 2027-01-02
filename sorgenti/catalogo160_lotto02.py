import bpy, math, sys, struct, zlib, os, random
from mathutils import Vector
from math import sin, cos, pi
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'batch02');os.makedirs(OUT,exist_ok=True)
# Product-specific dimensions and layout measured or estimated individually from the references.
# cabinet W,H,D incl terminal, plinth footprint & height, driver centers, rear ports.
SPEAKERS=[
 ('KEF_Q1_Meta',.180,.302,.277,0,0,[(.155,.076,'coax2')],.215,.096,.050),
 ('KEF_Q3_Meta',.210,.357,.305,0,0,[(.177,.092,'coax2')],.257,.104,.056),
 ('KEF_Q7_Meta',.210,.950,.315,.317,.051,[(.879,.084,'coax3'),(.660,.085,'bass'),(.441,.085,'bass')],.310,.159,.052),
 ('KEF_Q11_Meta',.210,1.061,.380,.317,.051,[(.953,.084,'coax3'),(.737,.085,'bass'),(.535,.085,'bass'),(.333,.085,'bass')],.306,.151,.054),
]
# amps: official W/H/D and individual meter window, controls and rear layout.
AMPS=[('Yamaha_A_S2200',.435,.157,.463,.146,.034,1),('Yamaha_A_S3200',.435,.180,.464,.248,.054,2)]
P=[('black vinyl',(.024,.025,.027),.57,0,1),('waveguide',(.038,.040,.043),.52,.1,0),('rubber',(.011,.012,.014),.78,0,0),('cone',(.060,.063,.071),.40,.55,0),('dark frame',(.020,.021,.024),.55,.1,0),('inside',(.003,.004,.005),.92,0,0),('brass',(.49,.26,.055),.25,.84,2),('red ring',(.24,.016,.018),.35,0,0),('steel',(.28,.29,.31),.35,.8,2),('brushed silver',(.53,.55,.57),.39,.68,2),('black gloss',(.012,.012,.015),.22,.25,0),('meter ivory',(.51,.43,.27),.55,0,0),('needle',(.62,.10,.032),.44,0,0),('screen dark',(.007,.009,.013),.18,.15,0)]
M=[]; objects=[]
def reset():
 global M,objects
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 M=[];objects=[]
 for nam,col,rough,metal,group in P:
  m=bpy.data.materials.new(nam);m.use_nodes=True;m.diffuse_color=(*col,1)
  n=m.node_tree.nodes;pr=n.get('Principled BSDF');pr.inputs['Base Color'].default_value=(*col,1);pr.inputs['Roughness'].default_value=rough;pr.inputs['Metallic'].default_value=metal
  if nam in ('black vinyl','brushed silver'):
   tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=125;tex.inputs['Detail'].default_value=2
   co=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(12,12,.18) if nam=='black vinyl' else (.3,22,22)
   ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*(c*.66 for c in col),1);ramp.color_ramp.elements[1].color=(*(c*1.12 for c in col),1)
   l=m.node_tree.links;l.new(co.outputs['Generated'],v.inputs[0]);l.new(v.outputs['Vector'],tex.inputs['Vector']);l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs['Color'],pr.inputs['Base Color'])
   bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.06;bump.inputs['Distance'].default_value=.00005;l.new(tex.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],pr.inputs['Normal'])
  M.append(m)
def finish(o,n,m):
 o.name=n;o.data.materials.clear();o.data.materials.append(M[m]);objects.append(o);return o
def box(n,loc,dim,m,b=.001):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if b:
  v=o.modifiers.new('Machined edges','BEVEL');v.width=b;v.segments=2
  v=o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return finish(o,n,m)
def lathe(n,x,y,z,profile,m,rear=False,N=72):
 vs=[];fs=[]
 for r,d in profile:
  for i in range(N):
   a=2*pi*i/N;vs.append((x+r*cos(a),y+(d if rear else -d),z+r*sin(a)))
 for k in range(len(profile)-1):
  for i in range(N):
   a=k*N+i;b=k*N+(i+1)%N;c=(k+1)*N+(i+1)%N;d=(k+1)*N+i
   fs.append((d,c,b,a) if rear else (a,b,c,d))
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o)
 for p in me.polygons:p.use_smooth=True
 return finish(o,n,m)
def cyl(n,loc,r,h,m,N=40):
 bpy.ops.mesh.primitive_cylinder_add(vertices=N,radius=r,depth=h,location=loc);o=bpy.context.object
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 return finish(o,n,m)
def apply(o):
 bpy.context.view_layer.objects.active=o
 for v in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=v.name)
def hole(c,x,y,z,r,depth):
 bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=r,depth=depth,location=(x,y,z),rotation=(pi/2,0,0));o=bpy.context.object
 bpy.context.view_layer.objects.active=c;v=c.modifiers.new('Acoustic recess','BOOLEAN');v.object=o;v.operation='DIFFERENCE';bpy.ops.object.modifier_apply(modifier=v.name);bpy.data.objects.remove(o,do_unlink=True)
def speaker(cfg):
 name,w,H,D,pw,base,drivers,port_z,term_z,pr=cfg
 bodyD=D-.013;F=-bodyD/2;B=bodyD/2
 cab=box('Cabinet',(0,0,base+H/2),(w,bodyD,H),0,.0009);apply(cab)
 for z,r,k in drivers:hole(cab,0,F,z,r,.052)
 hole(cab,0,B,port_z,pr,.09)
 # Rear bevel seam and recessed port
 for z,r,k in drivers:
  def L(n,prof,m,N=72):return lathe(n,0,F,z,[(r*a,r*b) for a,b in prof],m,N=N)
  if k=='coax2':
   L('Outer flush face',[(1,-.025),(.99,.004),(.92,.006),(.88,-.012)],4)
   L('Z-flex surround',[(.88,-.012),(.85,.018),(.81,.021),(.76,-.022)],2)
   # Radial ribs of the Z-flex suspension, not painted discs.
   for i in range(40):
    a=2*pi*i/40;o=box('Surround radial rib',(.825*r*cos(a),F-r*.024,z+.825*r*sin(a)),(.070*r,.016*r,.022*r),4,.00032);o.rotation_euler.y=-a
   L('Aluminium coax cone',[(.76,-.022),(.68,-.046),(.5,-.102),(.30,-.162),(.18,-.173)],3)
   for i in range(8):
    a=2*pi*i/8;o=box('Cone stiffening rib',(.46*r*cos(a),F+r*.113,z+.46*r*sin(a)),(.22*r,.0014,.001),1,.00025);o.rotation_euler.y=-a
   rt=.155 if r<.08 else .132
   L('Tweeter housing',[(.20,-.173),(.18,-.128),(rt,-.116)],4)
   L('Vented dome',[(rt,-.116),(rt*.8,-.095),(rt*.45,-.071),(.001,-.064)],8)
   for i in range(8):
    a=2*pi*i/8;o=box('Tangerine guide vane',(rt*r*.67*cos(a),F+r*.085,z+rt*r*.67*sin(a)),(rt*r*.76,.0011,.00072),4,.00024);o.rotation_euler.y=-a
  elif k=='coax3':
   L('Shadow flare',[(1,-.02),(.99,.002),(.88,.003),(.72,-.025),(.60,-.076),(.56,-.11)],1)
   L('Decoupled mid surround',[(.60,-.09),(.56,-.074),(.51,-.092),(.47,-.128)],2)
   L('Mid cone',[(.49,-.128),(.38,-.20),(.22,-.25),(.13,-.23)],3)
   L('Tweeter housing',[(.18,-.24),(.15,-.20),(.112,-.17)],4)
   L('Vented tweeter',[(.112,-.17),(.09,-.13),(.052,-.10),(.001,-.085)],8)
   for i in range(8):
    a=2*pi*i/8;o=box('Tangerine guide vane',(.008*cos(a),F+r*.105,z+.008*sin(a)),(.008,.0012,.00065),4,.0002);o.rotation_euler.y=-a
  else:
   L('Hybrid bass frame',[(1,-.025),(.99,.001),(.93,.007),(.87,-.015),(.83,-.028)],1)
   L('Rubber roll',[(.87,-.016),(.83,.015),(.79,.034),(.75,.031),(.70,-.025)],2)
   L('Concave hybrid cone',[(.70,-.025),(.64,-.068),(.48,-.093),(.22,-.105),(.001,-.108)],3)
 # Port and terminals, cardinal product-specific position.
 lathe('Flared rear port',0,B,port_z,[(pr,-.001),(pr*.99,.001),(pr*.92,.001),(pr*.83,-.004),(pr*.69,-.012),(pr*.60,-.027),(pr*.58,-.045)],1,True)
 lathe('Dark port opening',0,B,port_z,[(pr*.58,-.045),(.0001,-.045)],5,True)
 tw=.094 if w>=.21 else .083;th=.062
 box('Recessed terminal surround',(0,B+.001,term_z),(tw,.003,th),4,.002)
 box('Dark terminal well',(0,B+.003,term_z),(tw*.78,.001,th*.66),5,.001)
 for x,m in [(-tw*.17,4),(tw*.17,7)]:
  lathe('Binding post',x,B,term_z,[(.009,.003),(.009,.005),(.007,.008),(.007,.010),(.004,.010)],m,True,40)
  lathe('Gold plated connector',x,B,term_z,[(.005,.007),(.006,.009),(.006,.010),(.003,.010)],6,True,40)
 for x in [-tw*.43,tw*.43]:
  for z in [term_z-th*.40,term_z+th*.40]:lathe('Fastener',x,B,z,[(.0025,.002),(.0025,.0035),(.0001,.0035)],8,True,20)
 if base:
  # Manufacturer outrigger plinth: two transverse feet, black rounded ends and four spikes.
  for y in [-bodyD*.39,bodyD*.39]:
   box('Outrigger plinth',(0,y,.034),(pw,.055,.022),4,.009)
   for x in [-pw*.42,pw*.42]:
    bpy.ops.mesh.primitive_cone_add(vertices=36,radius1=.006,radius2=.013,depth=.023,location=(x,y,.0115));finish(bpy.context.object,'Tapered isolator',2)
  box('Recessed base',(0,0,.045),(w*.95,bodyD*.94,.012),4,.002)
 return (w if not pw else pw,H+base,D)
def amp(cfg):
 name,w,h,d,mw,mh,nxlr=cfg
 foot=.012 if nxlr==1 else .018;F=-d/2+.037;B=d/2-.012;bodyH=h-foot
 box('Chassis',(0,(F+B)/2,foot+bodyH/2),(w-.009,B-F,bodyH),4,.002)
 box('Brushed aluminium front', (0,F-.005,foot+bodyH/2),(w,.009,bodyH),9,.0015)
 for x in [-w*.485,w*.485]:box('Piano black wood cheek',(x,(F+B)/2,foot+bodyH/2),(.013,B-F-.004,bodyH-.001),10,.002)
 box('Top brushed metal cover',(0,(F+B)/2,h-.002),(w-.029,B-F-.004,.004),9,.001)
 for x in [-.15,0,.15]:
  for i in range(5 if x else 4):box('Top ventilation slit',(x+(i-2)*.012,(F+B)/2+.02,h-.00015),(.0017,.24 if x else .15,.0005),5,.0002)
 for x in [-.168,.168]:
  for y in [F+.049,B-.05]:cyl('Machined isolation foot',(x,y,foot/2),.023,foot,8)
 f=F-.0095;meterz=foot+bodyH*(.66 if nxlr==1 else .62)
 box('Dual analogue meter bezel',(-.015,f-.0008,meterz),(mw+.006,.002,mh+.006),10,.001)
 box('Dual warm meter face',(-.015,f-.0021,meterz),(mw,.001,mh),11,.001)
 for side in [-1,1]:
  center=-.015+side*mw*.25
  for i in range(13):
   x=center+(i-6)*mw*.033
   box('Calibrated meter tick',(x,f-.0028,meterz+mh*.16),(.0006,.0005,mh*(.11 if i%3==0 else .06)),5,0)
  pivot=meterz-mh*.31
  o=box('Meter needle',(center-mw*.035,f-.0031,pivot+mh*.23),(.00075,.0006,mh*.64),12,.00012);o.rotation_euler.y=-.63
 def knob(x,z,r,depth):
  lathe('Machined knob',x,f,z,[(r,0),(r,depth-.001),(r*.97,depth),(r*.03,depth+.0004),(.0001,depth+.0004)],9,N=64)
  box('Knob marker',(x,f-depth-.0007,z+r*.76),(.001,.0005,r*.14),4,.0002)
 knob(.166,foot+bodyH*.69,.026,.027)
 knob(.082,foot+bodyH*.25,.014,.017)
 for x in [-.103,-.075,-.047] if nxlr==1 else [-.132,-.102,-.072]:knob(x,foot+bodyH*.25,.006,.010)
 for x in [-.017,.017,.051] if nxlr==1 else [-.035,0,.035]:
  box('Lever control',(x,f-.006,foot+bodyH*.25),(.008,.014,.024),9,.0015)
 for x in [-.181,.165] if nxlr==1 else [-.181,.125,.165]:
  box('Toggle switch',(x,f-.004,foot+bodyH*.22),(.006,.008,.013),9,.001)
 lathe('Headphone jack',-.159,f,foot+bodyH*.25,[(.005,0),(.005,.0015),(.003,.0015),(.003,0)],6,N=40)
 lathe('Standby lamp',-.181,f,foot+bodyH*.34,[(.0016,0),(.0016,.0004),(.0001,.0004)],11,N=20)
 # Analogue rear panels intentionally differ for the two models.
 for side in [-1,1]:
  x0=side*(.178 if nxlr==2 else (.178 if side<0 else .113))
  for col in [-1,1]:
   for lev in [.25,.45]:
    x=x0+col*.013;z=foot+bodyH*lev
    lathe('Speaker binding post',x,B,z,[(.010,0),(.010,.004),(.007,.008),(.007,.011),(.004,.011)],7 if col>0 else 4,True,40)
    lathe('Speaker brass terminal',x,B,z,[(.005,.005),(.006,.010),(.003,.010)],6,True,32)
 for i in range(nxlr*2):
  x=-.067+i*.026;z=foot+bodyH*.73
  lathe('Balanced input housing',x,B,z,[(.010,0),(.010,.002),(.008,.002),(.008,-.001)],8,True,40)
  for a in [pi/2,pi*7/6,pi*11/6]:lathe('XLR pin socket',x+.0037*cos(a),B,z+.0037*sin(a),[(.0013,0),(.0013,.001),(.0001,.001)],5,True,16)
 rcas=[-.125,-.103,-.081,-.019,.003,.025,.047,.069] if nxlr==1 else [-.132,-.110,.032,.054,.076,.098,.120]
 for x in rcas:
  for z in [foot+bodyH*.48,foot+bodyH*.60]:lathe('RCA gold socket',x,B,z,[(.0044,0),(.0044,.004),(.003,.004),(.002,-.001)],6,True,24)
 box('IEC power inlet',(.05 if nxlr==2 else .165,B+.001,foot+bodyH*.19),(.026,.002,.020),5,.002)
 return (w,h,d)
def export(name):
 S=512;N=len(P);rows=S//N;pixels=[0.]*(S*S*4);rng=random.Random(33)
 for y in range(S):
  m=min(N-1,y//rows);col=P[m][1]
  for x in range(S):
   grain=(.90+.18*rng.random()) if m in [0,9] else (.97+.04*rng.random())
   shade=.72+.27*x/(S-1);o=(y*S+x)*4;pixels[o:o+4]=[min(1,c*shade*grain) for c in col]+[1.]
 im=bpy.data.images.new('Generated material atlas '+name,width=S,height=S,alpha=True);im.pixels.foreach_set(pixels);im.filepath_raw=os.path.join(OUT,'c_'+name+'.png');im.file_format='PNG';im.save()
 V=[];UV=[];NO=[];SETS=[[],[],[]];cache={};deps=bpy.context.evaluated_depsgraph_get()
 for o in objects:
  # Rear sockets on integrated amplifiers are rendered live by SALA from retro.txt.
  if name.startswith('Yamaha_') and o.name.startswith(('Speaker binding post','Speaker brass terminal','Balanced input housing','XLR pin socket','RCA gold socket','IEC power inlet')):continue
  eo=o.evaluated_get(deps);me=eo.to_mesh();me.calc_loop_triangles();mat=M.index(o.data.materials[0]);group=P[mat][4]
  for t in me.loop_triangles:
   for li in t.loops:
    p=o.matrix_world@me.vertices[me.loops[li].vertex_index].co;n=(o.matrix_world.to_3x3()@me.corner_normals[li].vector).normalized()
    pp=tuple(round(q*20000) for q in (p.x,p.z,-p.y));nn=tuple(max(-127,min(127,round(q*127))) for q in (n.x,n.z,-n.y))
    light=max(0,min(1,.55+.40*n.dot(Vector((-.3,-.6,.74)).normalized())))
    # Keep UV within its material row, vary along the surface for grain.
    v=(mat*rows+3+(rows-6)*((p.z*6+p.x*4+p.y*2)%1))/S
    uv=(round((.08+.84*light)*65535),round(v*65535));key=(pp,nn,uv);i=cache.get(key)
    if i is None:i=len(V);cache[key]=i;V.append(pp);UV.append(uv);NO.append(nn)
    SETS[group].append(i)
  eo.to_mesh_clear()
 short=len(V)<65536
 raw=struct.pack('<4I',len(V)|(0x80000000 if short else 0),*[len(x) for x in SETS])+b''.join(struct.pack('<3h',*p) for p in V)+b''.join(struct.pack('<2H',*p) for p in UV)+b''.join(struct.pack('<4b',*p,0) for p in NO)
 for ss in SETS:raw+=struct.pack('<'+('H' if short else 'I')*len(ss),*ss)
 open(os.path.join(OUT,name+'.cassa'),'wb').write(b'CSZ1'+zlib.compress(raw,9));print('SALA_EXPORT',name,len(V),sum(map(len,SETS))//3,flush=True)
def render(name,size):
 w,h,d=size;scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE';scene.render.resolution_x=560;scene.render.resolution_y=560;scene.render.resolution_percentage=100;scene.world.color=(.17,.17,.17)
 focus=Vector((0,0,h*.50));scale=max(w,h,d)
 def point(o):o.rotation_euler=(focus-o.location).to_track_quat('-Z','Y').to_euler()
 for loc,power,sz in [((-.8,-1.2,1.4),25,1.4),((1.1,.3,1.3),16,1.1),((.3,-1,.4),4,.6)]:
  bpy.ops.object.light_add(type='AREA',location=Vector(loc)*scale+focus);l=bpy.context.object;l.data.energy=power*scale*scale;l.data.size=sz*scale;point(l)
 bpy.ops.object.camera_add(location=Vector((.85,-1.6,.65))*scale+focus);c=bpy.context.object;c.data.type='ORTHO';c.data.ortho_scale=max(h*1.35,(w+d*.65)*1.35);point(c);scene.camera=c
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,name+'.blend'))
 for label,sign in [('front',-1),('rear',1)]:
  c.location=Vector((.85,sign*1.6,.65))*scale+focus;point(c);scene.render.filepath=os.path.join(OUT,name+'_'+label+'.png');bpy.ops.render.render(write_still=True)
for cfg in SPEAKERS+AMPS:
 reset();size=speaker(cfg) if cfg in SPEAKERS else amp(cfg);export(cfg[0])
 if '--export-only' not in sys.argv:render(cfg[0],size)



