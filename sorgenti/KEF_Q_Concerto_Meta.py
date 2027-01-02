import bpy, math, struct, zlib, os, sys
from mathutils import Vector
from math import sin, cos, pi
OUT=os.path.abspath(os.path.dirname(__file__))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
# Individual model: KEF Q Concerto Meta, satin black, derived from front, 3/4 and rear reference photographs.
# Coordinates metres, Blender front -Y, base Z=0. Cabinet depth estimated 301 mm, terminal envelope 315 mm.
palette=[('cabinet',(0.045,0.046,0.047),.43,0,1),('flare',(0.038,0.039,0.040),.43,.2,0),('rubber',(0.019,0.020,0.021),.70,0,0),('cone',(0.075,0.077,0.081),.30,.65,0),('edge',(0.025,0.026,0.027),.40,.1,0),('dark',(0.006,0.006,0.007),.85,0,0),('gold',(0.50,0.27,0.065),.22,.85,2),('red',(0.24,0.018,0.015),.35,0,0),('steel',(0.28,0.29,0.30),.28,.8,2)]
mats=[]
for name,col,rough,metal,group in palette:
    m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    mats.append(m)
objects=[]
def finish(o,name,mat):
    o.name=name;o.data.materials.clear();o.data.materials.append(mats[mat]);objects.append(o);return o
def box(name,loc,dim,mat,bevel=.001):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        b=o.modifiers.new('Real edge radius','BEVEL');b.width=bevel;b.segments=3
        n=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return finish(o,name,mat)
def lathe(name,cy,cz,profile,mat,back=False,n=96,cx=0):
    # profile: (radius, offset outward relative to panel)
    vertices=[];faces=[]
    for r,dep in profile:
        for i in range(n):
            a=2*pi*i/n; vertices.append((cx+r*cos(a),cy+(dep if back else -dep),cz+r*sin(a)))
    for k in range(len(profile)-1):
        for i in range(n):
            a=k*n+i;b=k*n+(i+1)%n;c=(k+1)*n+(i+1)%n;d=(k+1)*n+i
            faces.append((d,c,b,a) if back else (a,b,c,d))
    # Recalculate outward normals for arbitrary profile order.
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o)
    for p in mesh.polygons:p.use_smooth=True
    return finish(o,name,mat)
def cut(o,x,y,z,r,depth):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=depth,location=(x,y,z),rotation=(pi/2,0,0));c=bpy.context.object
    bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Recess','BOOLEAN');b.operation='DIFFERENCE';b.object=c;bpy.ops.object.modifier_apply(modifier=b.name);bpy.data.objects.remove(c,do_unlink=True)
cab=box('Satin cabinet', (0,0,.2075),(.210,.301,.415),0,.0007)
# apply cabinet bevel first, then recessed drivers and reflex port
bpy.context.view_layer.objects.active=cab
for mod in list(cab.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
F=-.1505;B=.1505; top=.298; low=.107
cut(cab,0,F,top,.083,.045);cut(cab,0,F,low,.085,.045);cut(cab,0,B,.295,.052,.09)
# Uni-Q shadow flare, coaxial midrange, suspension and vented tweeter.
lathe('Shadow flare',F,top,[(.083,-.002),(.082,.0001),(.073,.0004),(.061,-.002),(.050,-.008),(.048,-.010)],1)
lathe('Mid surround',F,top,[(.050,-.009),(.047,-.007),(.044,-.007),(.041,-.010)],2)
lathe('Aluminium mid cone',F,top,[(.043,-.010),(.038,-.014),(.030,-.019),(.018,-.022),(.012,-.020)],3)
lathe('Tweeter ring',F,top,[(.015,-.020),(.013,-.016),(.011,-.014),(.0095,-.015)],4)
lathe('Tweeter dome',F,top,[(.0095,-.015),(.008,-.011),(.005,-.008),(.0001,-.0065)],3)
# Distinctive radial waveguide fins on the tweeter.
for i in range(8):
    a=2*pi*i/8; o=box('Waveguide fin',(.006*cos(a),F+.009,top+.006*sin(a)),(.009,.0015,.0009),4,.0003);o.rotation_euler.y=-a
# Lower driver with flat hybrid cone and curved rubber roll.
lathe('Woofer frame',F,low,[(.085,-.002),(.083,.0003),(.077,.0008),(.073,-.001),(.070,-.003)],1)
lathe('Woofer roll outer',F,low,[(.073,-.003),(.070,.0008),(.067,.0028),(.064,.0028),(.061,.0004),(.058,-.003)],2)
lathe('Hybrid woofer cone',F,low,[(.059,-.003),(.054,-.008),(.040,-.010),(.020,-.011),(.0001,-.0115)],3)
# Rear port, recessed terminal plate and two binding posts, no lettering/branding.
lathe('Rear flared reflex',B,.295,[(.052,-.001),(.051,.0007),(.047,.0007),(.043,-.003),(.036,-.010),(.030,-.023),(.029,-.05)],1,True)
lathe('Port dark interior',B,.295,[(.029,-.05),(.0001,-.05)],5,True)
box('Rear terminal plate',(0,B+.001,.079),(.100,.005,.060),4,.002)
for x,mat in [(-.022,4),(.022,7)]:
    lathe('Terminal collar',B,.079,[(.012,.003),(.012,.006),(.008,.010),(.008,.012),(.004,.012)],mat,True,48,x)
    lathe('Gold binding post',B,.079,[(.005,.009),(.006,.011),(.006,.014),(.002,.014),(.002,.010)],6,True,48,x)
for x in [-.043,.043]:
    for z in [.055,.103]:
        lathe('Plate screws',B,z,[(.003,.0035),(.003,.0045),(.0001,.0045)],8,True,24,x)
# Export SceneKit CASSA: three material groups, signed quantized positions, normalized UVs/normals, triangle indices.
# Texture atlas is generated procedurally from material and oriented lighting, not a copied product photograph.
S=256; px=[0.0]*(S*S*4)
for iy in range(S):
    row=min(len(palette)-1,iy//(S//len(palette)))
    rgb=palette[row][1]
    for ix in range(S):
        k=.63+.42*(ix/(S-1)); grain=(.98+.02*sin(ix*1.72+iy*.91)) if row==0 else 1
        off=(iy*S+ix)*4
        px[off:off+4]=[min(1,v*k*grain) for v in rgb]+[1]
im=bpy.data.images.new('Generated baked material atlas',width=S,height=S,alpha=True);im.pixels.foreach_set(px);im.filepath_raw=os.path.join(OUT,'c_KEF_Q_Concerto_Meta.png');im.file_format='PNG';im.save()
verts=[];uv=[];norm=[];sets=[[],[],[]];cache={}
deps=bpy.context.evaluated_depsgraph_get()
for o in objects:
    eo=o.evaluated_get(deps);me=eo.to_mesh();me.calc_loop_triangles()
    mat=mats.index(o.data.materials[0]);group=palette[mat][4]
    for t in me.loop_triangles:
        for li in t.loops:
            l=me.loops[li];p=o.matrix_world@me.vertices[l.vertex_index].co
            n=(o.matrix_world.to_3x3()@me.corner_normals[li].vector).normalized()
            # SceneKit front +Z, ground Y=0
            pp=tuple(round(v*20000) for v in (p.x,p.z,-p.y));nn=tuple(max(-127,min(127,round(v*127))) for v in (n.x,n.z,-n.y))
            light=max(0,min(1,.55+.40*n.dot(Vector((-.3,-.6,.74)).normalized())))
            uu=(round((.08+.84*light)*65535),round(((mat*(S//len(palette))+(S//len(palette))/2)/S)*65535))
            key=(pp,nn,uu);i=cache.get(key)
            if i is None:i=len(verts);cache[key]=i;verts.append(pp);norm.append(nn);uv.append(uu)
            sets[group].append(i)
    eo.to_mesh_clear()
short=len(verts)<65536
raw=struct.pack('<4I',len(verts)|(0x80000000 if short else 0),*[len(x) for x in sets])
raw+=b''.join(struct.pack('<3h',*p) for p in verts)+b''.join(struct.pack('<2H',*p) for p in uv)+b''.join(struct.pack('<4b',*p,0) for p in norm)
for ss in sets:raw+=struct.pack('<'+('H' if short else 'I')*len(ss),*ss)
with open(os.path.join(OUT,'KEF_Q_Concerto_Meta.cassa'),'wb') as f:f.write(b'CSZ1'+zlib.compress(raw,9))
print('SALA_EXPORT',len(verts),sum(map(len,sets))//3,len(raw))
# Save the editable source and render two inspection views.
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE';scene.render.resolution_x=720;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.world.color=(.22,.22,.22)
def point(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size in [((-.5,-.8,.85),12,.5),((.6,.2,.65),8,.4),((.1,-.5,.4),4,.4)]:
    bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;point(l,(0,0,.21))
bpy.ops.object.camera_add(location=(.62,-.86,.52));cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=.63;point(cam,(0,0,.205));scene.camera=cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'KEF_Q_Concerto_Meta.blend'))
scene.render.filepath=os.path.join(OUT,'front.png');bpy.ops.render.render(write_still=True)
cam.location=(.62,.86,.52);point(cam,(0,0,.205));scene.render.filepath=os.path.join(OUT,'rear.png');bpy.ops.render.render(write_still=True)


