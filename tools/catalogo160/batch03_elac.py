import bpy, math, sys, struct, zlib, os, random
from mathutils import Vector
from math import sin,cos,pi
src=os.path.join(os.path.dirname(__file__),'batch02.py')
exec(open(src,encoding='utf-8-sig').read().split('for cfg in SPEAKERS+AMPS:')[0])
OUT=os.path.join(os.path.dirname(__file__),'batch03');os.makedirs(OUT,exist_ok=True)
P=[
 ('Black ash vinyl',(.018,.017,.016),.63,0,0),('Satin black baffle',(.017,.018,.020),.58,0,0),
 ('Waveguide resin',(.015,.016,.018),.55,0,0),('Aramid weave',(.034,.033,.031),.59,.06,0),
 ('Rubber surround',(.015,.016,.017),.76,0,0),('Deep black',(.004,.004,.004),.9,0,0),
 ('Brass',(.50,.29,.07),.27,.85,2),('Red insulator',(.29,.012,.013),.38,0,0),
 ('Aluminium',(.47,.49,.51),.31,.8,2),('Black dust cap',(.025,.027,.029),.64,0,0),
 ('Tweeter dome',(.28,.29,.30),.38,.73,2),('Black frame',(.038,.041,.045),.52,0,0)]
CONFIGS=[
 ('Elac_Debut_3_0_DB53',.172,.311,.267,0,[(0,.237,.054,'tweet'),(0,.108,.073,'woofer')],[(.235,.047)],.078),
 ('Elac_Debut_3_0_DB63',.195,.339,.298,0,[(0,.270,.054,'tweet'),(0,.123,.087,'woofer')],[(.255,.057)],.083),
 ('Elac_Debut_3_0_DF53',.172,1.030,.246,.027,[(0,.943,.054,'tweet'),(0,.807,.073,'woofer'),(0,.657,.073,'woofer'),(0,.507,.073,'woofer')],[(.390,.046),(.240,.046)],.105),
 ('Elac_Debut_3_0_DF63',.195,1.094,.268,.029,[(0,.998,.058,'tweet'),(0,.843,.087,'woofer'),(0,.661,.087,'woofer'),(0,.479,.087,'woofer')],[(.411,.053),(.253,.053)],.112),
 ('Elac_Debut_3_0_DC53',.482,.172,.234,0,[(-.139,.086,.073,'woofer'),(0,.086,.054,'tweet'),(.139,.086,.073,'woofer')],[],.081)]
def materials():
 reset()
 # anisotropic ash grain and actual weave, shader-space details in the inspection render.
 for idx in [0,3]:
  m=M[idx];n=m.node_tree.nodes;pr=n.get('Principled BSDF');L=m.node_tree.links
  tc=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(35,35,0.65) if idx==0 else (1,1,1)
  L.new(tc.outputs['Generated'],v.inputs[0]);tex=n.new('ShaderNodeTexNoise' if idx==0 else 'ShaderNodeTexChecker');tex.inputs['Scale'].default_value=38 if idx==0 else 96;L.new(v.outputs['Vector'],tex.inputs['Vector'])
  if idx==0:
   tex.inputs['Detail'].default_value=4;r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.009,.008,.008,1);r.color_ramp.elements[1].color=(.027,.025,.023,1);L.new(tex.outputs['Fac'],r.inputs[0]);L.new(r.outputs['Color'],pr.inputs['Base Color'])
  else:
   tex.inputs['Color1'].default_value=(.046,.044,.040,1);tex.inputs['Color2'].default_value=(.019,.018,.017,1);L.new(tex.outputs['Color'],pr.inputs['Base Color'])
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.23 if idx==0 else .19;bump.inputs['Distance'].default_value=.00011 if idx==0 else .000065;L.new(tex.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],pr.inputs['Normal'])
def wire(name,pts,r,m):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=3;c.bevel_depth=r;c.bevel_resolution=3
 sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');finish(bpy.context.object,name,m)
def model(cfg):
 name,w,H,D,foot,drivers,ports,tz=cfg
 bodyD=D-.008;F=-bodyD/2;B=bodyD/2;bh=H-foot
 cab=box('Black ash cabinet',(0,.003,foot+bh/2),(w,bodyD-.006,bh),0,.00075);apply(cab)
 face=box('Satin front baffle',(0,F+.003,foot+bh/2),(w,.006,bh),1,.00065);apply(face)
 for x,z,r,k in drivers:
  hole(cab,x,F+.01,z,r*.97,.072);hole(face,x,F,z,r*.98,.022)
  def L(n,prof,m,N=96):return lathe(n,x,F,z,[(r*a,r*b) for a,b in prof],m,N=N)
  if k=='tweet':
   L('Recessed shallow waveguide',[(1,-.005),(.99,.004),(.92,-.003),(.77,-.035),(.58,-.095),(.38,-.16),(.27,-.18),(.23,-.16)],2)
   L('Tweeter surround',[(.30,-.18),(.25,-.155),(.215,-.16),(.19,-.17)],4)
   L('Aluminium dome',[(.19,-.17),(.17,-.135),(.12,-.104),(.06,-.087),(.0001,-.082)],10)
   # Slim metal tweeter protector: two rails pass around the dome, join at top and bottom.
   for sign in [-1,1]:
    pts=[(x,F-.001,z+r*.56),(x+sign*.0017,F-.0016,z+r*.53),(x+sign*.002,F-.0017,z+r*.28),(x+sign*.0063,F-.002,z+r*.13),(x+sign*.0063,F-.002,z-r*.13),(x+sign*.002,F-.0017,z-r*.28),(x+sign*.0017,F-.0016,z-r*.53),(x,F-.001,z-r*.56)]
    wire('Tweeter steel guard',pts,.00062,8)
  else:
   L('Recessed outer mounting bezel',[(1,-.013),(.99,.004),(.94,.009),(.86,-.011),(.82,-.016)],11)
   L('Rubber rolled surround',[(.82,-.016),(.80,.018),(.76,.035),(.71,.028),(.67,-.020)],4)
   L('Woven aramid concave cone',[(.67,-.020),(.60,-.053),(.49,-.103),(.38,-.136),(.28,-.152)],3)
   L('Smooth convex dust cap',[(.29,-.152),(.26,-.124),(.20,-.098),(.12,-.082),(.0001,-.075)],9)
 for z,r in ports:
  hole(cab,0,B,z,r,.092)
  lathe('Dual flared bass port',0,B,z,[(r,-.002),(r,.001),(r*.94,.002),(r*.8,-.003),(r*.64,-.013),(r*.55,-.030),(r*.53,-.043)],2,True,96)
  lathe('Dark port throat',0,B,z,[(r*.53,-.043),(.0001,-.043)],5,True)
 # Real recessed mounting cup, fasteners, gold binding posts.
 tw=.080;th=.071
 box('Terminal cup edge',(0,B+.001,tz),(tw,.003,th),11,.002)
 box('Recessed cup well',(0,B+.003,tz),(tw*.78,.001,th*.73),5,.0015)
 for x,m in [(-.013,7),(.013,4)]:
  lathe('Binding post coloured gasket',x,B,tz,[(.006,.002),(.006,.004),(.005,.007),(.004,.008)],m,True,48)
  lathe('Binding post brass',x,B,tz,[(.005,.004),(.006,.006),(.006,.008),(.004,.010),(.002,.006)],6,True,48)
 for x in [-tw*.43,tw*.43]:
  for z in [tz-th*.42,tz+th*.42]:
   lathe('Terminal mounting screw',x,B,z,[(.0022,.002),(.0022,.003),(.0001,.003)],8,True,32)
   box('Screw slot',(x,B+.0034,z),(.0023,.001,.0005),5,0)
 if foot:
  for x in [-1,1]:
   for yy in [-1,1]:
    xx=x*(w/2+.011);y=yy*(bodyD/2-.022)
    box('Cast aluminium outrigger',(x*(w/2-.002),y,foot-.008),(.043,.027,.014),8,.003)
    cyl('Threaded adjustable foot',(xx,y,.013),.005,.019,8,48)
    cyl('Machined lock nut',(xx,y,.021),.011,.008,8,48)
    cyl('Round isolator pad',(xx,y,.003),.011,.006,4,48)
 return w+(0.045 if foot else 0),H,D
def export2(name):
 S=1024;T=256;pixels=[0.]*(S*S*4);rng=random.Random(18)
 for j,(nm,col,rough,metal,group) in enumerate(P):
  ox=(j%4)*T;oy=(j//4)*T
  grain=[rng.random() for _ in range(T)]
  for yy in range(T):
   for xx in range(T):
    if j==0:
     k=.73+.40*grain[xx]+.12*sin(xx*.17+sin(yy*.04)*.35)+.10*rng.random()
    elif j==3:
     a=(xx//3+yy//3)%2;v=(xx if a else yy)%3;k=(.74+.42*a)*(.75+.25*sin((v+.5)*pi/3))*(.96+.08*rng.random())
    else:k=.90+.18*rng.random()
    i=((oy+yy)*S+ox+xx)*4;pixels[i:i+4]=[min(1,c*k) for c in col]+[1.]
 im=bpy.data.images.new('Generated PBR-like colour atlas '+name,width=S,height=S,alpha=True);im.pixels.foreach_set(pixels);im.filepath_raw=os.path.join(OUT,'c_'+name+'.png');im.file_format='PNG';im.save()
 V=[];UV=[];NO=[];SETS=[[],[],[]];cache={};deps=bpy.context.evaluated_depsgraph_get()
 w,H,D=next((x[1:4] for x in CONFIGS if x[0]==name))
 for o in objects:
  eo=o.evaluated_get(deps);me=eo.to_mesh();me.calc_loop_triangles();mat=M.index(o.data.materials[0]);group=P[mat][4]
  for t in me.loop_triangles:
   for li in t.loops:
    p=o.matrix_world@me.vertices[me.loops[li].vertex_index].co;n=(o.matrix_world.to_3x3()@me.corner_normals[li].vector).normalized()
    pp=tuple(round(q*20000) for q in (p.x,p.z,-p.y));nn=tuple(max(-127,min(127,round(q*127))) for q in (n.x,n.z,-n.y))
    if mat==0:
     u=(p.y/D+.5) if abs(n.x)>.7 else (p.x/w+.5);v=(p.z/H) if abs(n.z)<.7 else p.y/D+.5
    elif mat==3:
     loc=me.vertices[me.loops[li].vertex_index].co;u=(loc.x/w+.5);v=(loc.z/H if H<.5 else (loc.z%0.18)/.18)
    else:
     u=.5+.4*n.x;v=.5+.4*n.z
    u=min(1,max(0,u));v=min(1,max(0,v))
    uv=(round(((mat%4)*T+4+(T-8)*u)/S*65535),round(((mat//4)*T+4+(T-8)*v)/S*65535));key=(pp,nn,uv)
    i=cache.get(key)
    if i is None:i=len(V);cache[key]=i;V.append(pp);UV.append(uv);NO.append(nn)
    SETS[group].append(i)
  eo.to_mesh_clear()
 short=len(V)<65536
 raw=struct.pack('<4I',len(V)|(0x80000000 if short else 0),*[len(x) for x in SETS])+b''.join(struct.pack('<3h',*p) for p in V)+b''.join(struct.pack('<2H',*p) for p in UV)+b''.join(struct.pack('<4b',*p,0) for p in NO)
 for ss in SETS:raw+=struct.pack('<'+('H' if short else 'I')*len(ss),*ss)
 open(os.path.join(OUT,name+'.cassa'),'wb').write(b'CSZ1'+zlib.compress(raw,9));print('SALA_EXPORT',name,len(V),sum(map(len,SETS))//3,flush=True)
def render2(name,size):
 w,h,d=size;scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE';scene.render.resolution_x=850;scene.render.resolution_y=850;scene.render.resolution_percentage=100;scene.world.color=(.20,.20,.20);scene.view_settings.exposure=-.25
 focus=Vector((0,0,h*.5));scale=max(w,h,d)
 def point(o):o.rotation_euler=(focus-o.location).to_track_quat('-Z','Y').to_euler()
 for loc,power,sz in [((-.8,-1.2,1.4),30,1.2),((1.1,.3,1.3),22,1.0),((.3,-1,.4),8,.6),((-.4,.9,.6),11,.7)]:
  bpy.ops.object.light_add(type='AREA',location=Vector(loc)*scale+focus);l=bpy.context.object;l.data.energy=power*scale*scale;l.data.size=sz*scale;point(l)
 bpy.ops.object.camera_add(location=Vector((.65,-1.65,.42))*scale+focus);c=bpy.context.object;c.data.type='ORTHO';c.data.ortho_scale=max(h*1.22,(w+d*.49)*1.25);point(c);scene.camera=c
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,name+'.blend'))
 for label,sign in [('front',-1),('rear',1)]:
  c.location=Vector((.65,sign*1.65,.42))*scale+focus;point(c);scene.render.filepath=os.path.join(OUT,name+'_'+label+'.png');bpy.ops.render.render(write_still=True)
for cfg in CONFIGS:
 materials();size=model(cfg);export2(cfg[0]);render2(cfg[0],size)


