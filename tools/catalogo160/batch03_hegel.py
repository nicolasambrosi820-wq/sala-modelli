import os
exec(open(os.path.join(os.path.dirname(__file__),'batch03_elac.py'),encoding='utf-8-sig').read().split('for cfg in CONFIGS:')[0])
P=[('Black metal',(.026,.028,.030),.5,.4,0),('Anodized face',(.037,.038,.041),.34,.5,0),('Machined knobs',(.029,.031,.034),.29,.7,0),('Unused',(.012,.012,.014),.3,0,0),('Rubber',(.009,.010,.011),.82,0,0),('Vent recess',(.002,.003,.004),.9,0,0),('Brass',(.50,.29,.07),.27,.85,2),('Red insulator',(.29,.012,.013),.38,0,0),('Aluminium',(.47,.49,.51),.31,.8,2),('Display white',(.76,.80,.85),.3,0,0),('Glass',(.007,.009,.012),.16,.22,0),('Black rear',(.023,.026,.029),.58,.3,0)]
CONFIGS=[('Hegel_H190v',.430,.120,.410,0),('Hegel_H400',.430,.150,.440,1),('Hegel_H600',.430,.171,.445,2)]
def letters(n,st,x,y,z,size):
 bpy.ops.object.text_add(location=(x,y,z),rotation=(pi/2,0,0));o=bpy.context.object;o.data.body=st;o.data.align_x='CENTER';o.data.align_y='CENTER';o.data.size=size;o.data.extrude=.00002;bpy.ops.object.convert(target='MESH');finish(bpy.context.object,n,9)
def amp(cfg):
 name,w,H,D,i=cfg;foot=[.014,.018,.022][i];F=-D/2+.011;B=D/2-.006;h=H-foot;z=foot+h/2
 box('Powder-coated enclosure',(0,(F+B)/2,z),(w-.004,B-F,h),0,.002)
 box('Anodized front panel',(0,F-.005,z),(w,.014,h),1,.003)
 box('Top panel seam',(0,.003,H-.0018),(w-.006,D-.028,.0035),0,.001)
 for x,y in [(-.149,.128),(.149,.128),(0,-.135)]:
  cyl('Isolation foot',(x,y,foot/2),.020 if i==0 else .024,foot,4,64)
  cyl('Metal foot rim',(x,y,foot-.003),.0205 if i==0 else .0245,.005,1,64)
 for s in [-1,1]:
  x=s*.150;r=[.023,.024,.027][i]
  lathe('Control mounting collar',x,F-.012,z,[(r+.002,0),(r+.002,.001),(r,.002),(r-.001,.003)],5,N=64)
  lathe('Machined control',x,F-.012,z,[(r-.001,.003),(r,.005),(r,.018),(r-.001,.020),(.0001,.020)],2,N=96)
  letters('Control label','SOURCE' if s<0 else 'VOLUME',x,F-.0125,z-r-.008,.0038)
 sw=[.119,.134,.138][i];sh=[.027,.032,.035][i]
 box('Flush smoked display',(0,F-.0122,z),(sw,.0018,sh),10,.0011)
 letters('Display text','NETWORK    36',0,F-.0133,z,.0095 if i==0 else .011)
 if i==0:
  lathe('Headphone jack',.192,F-.012,z-.029,[(.005,0),(.005,.001),(.0032,.002),(.0032,.0002)],8,N=40)
  lathe('Headphone recess',.192,F-.012,z-.029,[(.0032,.0002),(.0001,.0002)],5,N=40)
 # Distinct photographed ventilation arrays. Recess faces are individual meshes.
 for s in [-1,1]:
  if i==0:
   for row in range(4):
    for col in range(9):box('Vent slot',(s*.100+(col-4)*.009,.030+row*.023,H+.00005),(.005,.018,.0002),5,.00009)
  else:
   for row in range(12 if i==1 else 14):
    for col in range(13 if i==1 else 15):
     x=s*.103+(col-(6 if i==1 else 7))*.008;y=-.002+(row-(5.5 if i==1 else 6.5))*.010
     cyl('Vent perforation',(x,y,H+.00005),.0025,.0002,5,16)
 box('Rear panel',(0,B+.001,z),(w-.008,.003,h-.006),11,.001)
 return (w,H,D)
for cfg in CONFIGS:
 reset();size=amp(cfg);export2(cfg[0]);render2(cfg[0],size)

