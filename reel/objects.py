"""objects.py NAME OUTDIR: black and white Blender stills used as inserts (no real brand, bank or banknote)."""
import bpy, sys, math, os; from mathutils import Vector
N,O=sys.argv[-2:]; H=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; R=math.radians
def mat(n,v,r=.5,m=0,e=0):
    a=bpy.data.materials.new(n); a.use_nodes=True; b=a.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(v,v,v,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if e: b.inputs['Emission Color'].default_value=(1,1,1,1); b.inputs['Emission Strength'].default_value=e
    return a
def put(o,m): o.data.materials.append(m); return o
def box(l,s,m,rot=(0,0,0),b=.03):
    bpy.ops.mesh.primitive_cube_add(size=1,location=l,rotation=rot); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); q=o.modifiers.new('b','BEVEL'); q.width=b; q.segments=4; [setattr(p,'use_smooth',True) for p in o.data.polygons]; return put(o,m)
def cyl(l,r,d,m,rot=(0,0,0),b=.02,v=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=l,rotation=rot,vertices=v); o=bpy.context.object; q=o.modifiers.new('b','BEVEL'); q.width=b; q.segments=3; q.limit_method='ANGLE'; [setattr(p,'use_smooth',len(p.vertices)==4) for p in o.data.polygons]; return put(o,m)
def light(l,to,e,s):
    d=bpy.data.lights.new('l','AREA'); d.energy=e; d.size=s; o=bpy.data.objects.new('l',d); S.collection.objects.link(o); o.location=l; o.rotation_euler=(Vector(to)-Vector(l)).to_track_quat('-Z','Y').to_euler()
def text(t,l,size,m,rot=(0,0,0),ex=.01,par=None):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=size; c.extrude=ex; c.align_x='CENTER'; c.align_y='CENTER'; c.font=bpy.data.fonts.load(H+'/../fonts/private/GraphikArabic-Bold.otf'); o=bpy.data.objects.new('t',c); S.collection.objects.link(o); o.location=l; o.rotation_euler=rot; c.materials.append(m); o.parent=par; return o
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam
def look(l,to,f): cam.location=l; cam.rotation_euler=(Vector(to)-Vector(l)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=f
W,K,G,L=mat('w',.82,.45),mat('k',.012,.32),mat('g',.35,.5),mat('m',.75,.22,1); size=(720,1280); film=False; bg=.02
def man(x,z,climb):
    sk=mat('suit',.045,.55); hd=mat('hd',.6,.6); r=R(8)*climb; bpy.ops.mesh.primitive_uv_sphere_add(radius=.13,location=(x+.05*climb,-.1,z+1.16)); [setattr(p,'use_smooth',True) for p in bpy.context.object.data.polygons]; put(bpy.context.object,hd); box((x+.02*climb,-.1,z+.76),(.27,.36,.56),sk,(0,r,0),.1)
    if climb: box((x-.05,.0,z+.25),(.15,.15,.56),sk,(0,r,0),.05); box((x+.2,-.2,z+.48),(.42,.15,.16),sk,(0,R(-12),0),.05); box((x+.4,-.2,z+.35),(.14,.14,.3),sk,b=.05); box((x-.02,-.33,z+.72),(.11,.11,.52),sk,(0,R(-22),0),.05)
    else: box((x,.0,z+.25),(.15,.15,.56),sk,b=.05); box((x,-.2,z+.25),(.15,.15,.56),sk,b=.05); box((x,-.33,z+.72),(.11,.11,.54),sk,b=.05); box((x,.13,z+.72),(.11,.11,.54),sk,b=.05)
def card():
    e=bpy.data.objects.new('e',None); S.collection.objects.link(e); Q=mat('q',.85,.4,0,.35); P=[box((0,0,0),(3.37,2.125,.045),K,b=.02),box((-1.05,.18,.03),(.46,.36,.02),L,b=.03)]
    for y in(.09,.18,.27): P.append(box((-1.05,y,.042),(.46,.008,.004),K,b=0))
    for r in(.12,.2,.28): bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.014,location=(1.2,.68,.026)); P.append(put(bpy.context.object,L))
    for o in P: o.parent=e
    text('5019  7000  2505  0690',(0,-.28,.025),.235,Q,par=e); text('CREDIT CARD',(-.86,.78,.025),.17,Q,par=e); text('12/29',(-1.15,-.72,.025),.15,Q,par=e); return e
if N=='cardonly':
    film=True; size=(1080,960); e=card(); e.rotation_euler=(R(62),R(-14),R(24)); light((-4,-3,5),(0,0,0),420,2.5); light((4,1,2),(0,0,0),260,1.2); light((-2,-6,3.5),(0,0,0),330,.7); look((0,-9,.6),(0,0,0),75)
if N.startswith('fall'):   # fall00..fall15: the giant card tips over the man
    k=int(N[4:])/15; e=card(); e.scale=(1.5,1.5,1.5); e.rotation_euler=(R(90),0,R(54)); piv=bpy.data.objects.new('p',None); S.collection.objects.link(piv); piv.location=(1.0,0,0); e.parent=piv; e.location=(0,0,1.6); piv.rotation_euler=(0,-(k**2.2)*R(66),0)
    man(-.95,-1.45*max(0,(k-.62)/.38)**.8,0); box((0,0,-.1),(40,40,.2),mat('f',.09,.3),b=0); light((-5,-4,6),(0,0,1.4),900,1.5); light((2,-8,4),(.6,0,1.7),700,2); size=(540,960); look((-2.4,-11,1.7),(.1,0,1.25),50)
if N=='stand': film=True; size=(480,960); man(0,0,0); light((-4,-5,6),(0,0,1),420,2); light((5,-2,3),(0,0,1),200,2); look((-1.6,-10,1.5),(0,-.1,.64),170)
if N=='cube':
    film=True; size=(960,960); box((0,0,0),(2,2,1.1),W,(0,0,R(28)),.05); light((-4,-5,5),(0,0,0),480,2); light((5,-3,2),(0,0,0),160,2); look((0,-10,2.6),(0,0,0),95)
if N=='card':
    Q=mat('q',.85,.4,0,.35)
    e=bpy.data.objects.new('e',None); S.collection.objects.link(e)
    for o in [box((0,0,0),(3.37,2.125,.045),K,b=.02)]:
        for v in o.data.vertices: pass
        o.parent=e
    ch=box((-1.05,.18,.03),(.46,.36,.02),L,b=.03); ch.parent=e
    for y in(.09,.18,.27): q=box((-1.05,y,.042),(.46,.008,.004),K,b=0); q.parent=e
    text('5019  7000  2505  0690',(0,-.28,.025),.235,Q,par=e); text('CREDIT CARD',(-.86,.78,.025),.17,Q,par=e); text('12/29',(-1.15,-.72,.025),.15,Q,par=e)
    for r in(.12,.2,.28): bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.014,location=(1.2,.68,.026)); q=put(bpy.context.object,L); q.parent=e
    e.rotation_euler=(R(62),R(-14),R(24)); e.location=(0,0,1.75); box((0,0,-.1),(30,30,.2),mat('f',.05,.18),b=0); light((-4,-3,6),(0,0,1.5),420,2.5); light((4,1,3),(0,0,1.6),260,1.2); light((0,-5,1),(0,0,1.6),60,3); light((-2,-6,5),(0,0,1.7),330,.7); look((0,-9,2.3),(0,0,1.55),50)
if N in('clock','face','hour','minute'):
    film=N!='clock'
    cyl((0,0,0),2,.3,mat('rim',.03,.25),(R(90),0,0),.06); cyl((0,-.12,0),1.82,.12,W,(R(90),0,0),.01)
    for i in range(60):
        a=R(6*i); big=i%5==0; box((1.66*math.sin(a),-.19,1.66*math.cos(a)),(.07 if big else .025,.02,.24 if big else .11),K,(0,a,0),b=0)
    if N in('hour','minute'): [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type=='MESH']
    for a,l,w in {'clock':((R(150),1.0,.11),(0,1.45,.075)),'face':(),'hour':((0,1.0,.11),),'minute':((0,1.45,.075),)}[N]: box((l/2*math.sin(a)*.86,-.23 if l<1.2 else -.26,l/2*math.cos(a)*.86),(w,.03,l),K,(0,a,0),b=.01)
    cyl((0,-.29,0),.1,.05,K,(R(90),0,0)) if N!='hour' else None
    if N in('clock','face'): box((0,.3,0),(30,.1,30),mat('wall',.16,.8),b=0)
    None; light((-4,-4,5),(0,0,0),520,.8); light((4,-6,-2),(0,0,0),40,4); look((-.9,-9.6,-.5),(0,0,.1),58)
if N in('stairs','steps','man'):
    film=True; size=(1080,960)
    for i in range(9): h=.32*(i+1); box((-2.6+.66*i,0,h/2),(.66,1.7,h),W,b=.012)
    if N=='man': [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type=='MESH']; man(-2.6+.66*3,.32*4,1)
    light((-4,-5,6),(0,0,1),500,2); light((5,-2,5),(1,0,2),200,2); look((-1.6,-10,4.1),(.05,0,1.45),52)
if N[:5]=='money':
    film=True; size=(1080,960)
    pm,bd=mat('paper',.62,.7),mat('band',.04,.4)
    for x,n in((-1.75,2),(0,4),(1.75,6)) if N=='money' else [((-1.75,2),(0,4),(1.75,6))[int(N[5])]]:
        for i in range(n):
            r=R((i*37%9)-4); z=.17+.34*i; box((x,0,z),(1.35,.8,.32),pm,(0,0,r),.015); box((x,0,z),(.3,.815,.332),bd,(0,0,r),.01)
            for k in range(5): box((x,0,z-.12+.06*k),(1.354,.804,.006),G,(0,0,r),0)
    light((-4,-5,6),(0,0,1),480,2); light((5,-3,4),(0,0,1),220,2); look((-1.6,-10,3.6),(0,0,.98),62)
if N=='calendar':
    film=True; size=(1080,960); t=(R(-8),0,R(-9)); e=bpy.data.objects.new('e',None); S.collection.objects.link(e); red=mat('top',.03,.35)
    for o in(box((0,0,0),(2.6,.22,2.7),W,b=.06),box((0,-.03,1.12),(2.62,.24,.62),red,b=.05)): o.parent=e
    for x in(-.75,.75): q=cyl((x,-.05,1.45),.07,.5,L); q.parent=e
    for i in range(3): q=box((0,.03+.05*i,-.03*i-1.3),(2.5,.02,.12),W,b=.01); q.parent=e
    text('25',(0,-.125,-.25),1.75,K,(R(90),0,0),.012,e); text('\uFEEE\uFEF3\uFE8E\uFEE3',(0,-.165,1.06),.48,W,(R(90),0,0),.01,e); e.rotation_euler=(R(6),0,R(16)); light((-4,-5,5),(0,0,0),480,2); light((5,-3,2),(0,0,0),200,2); look((0,-10,.7),(0,0,.03),70)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(bg,bg,bg,1); S.render.engine='CYCLES'; S.cycles.samples=40 if N[:4]!='fall' else 28; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.render.film_transparent=film; S.render.resolution_x,S.render.resolution_y=size; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.4
S.render.threads_mode='FIXED'; S.render.threads=2; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=os.path.join(O,N+'.png'); bpy.ops.render.render(write_still=True)
