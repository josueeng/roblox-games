# prisma de vidro e celular em 3D na camera da filmagem (Blender/Cycles). uso: cena3d.py saida trabalho.json
# trabalho: {"larg":1080,"am":48,"amb":.45,"sol":2.6,"quadros":[{"n":0,"e":0.0,"e2":0.0,"luz":"l.npy"},...], "so":"tudo|prisma|celular|sombra"}
import bpy,sys,os,json,math,time,numpy as np,OpenEXR
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); import geo as g,exr,luzmapa
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/cena'); import luz2d
from texturas_ext import EXT
OUT,J=sys.argv[-2],json.load(open(sys.argv[-1])); os.makedirs(OUT,exist_ok=True); SO=J.get('so','tudo'); LARG=J['larg']
def guarda(arq,npz):                                  # EXR -> recorte compacto (so onde ha objeto), meia precisao
    c=OpenEXR.File(arq).channels(); k=list(c); a=c[k[0]].pixels if len(k)==1 else np.dstack([c[x].pixels for x in 'RGBA']); a=np.nan_to_num(a.astype('f4')); m=a[...,3]>1e-3; ys,xs=np.where(m.any(1))[0],np.where(m.any(0))[0]
    y0,y1,x0,x1=(ys[0],ys[-1]+1,xs[0],xs[-1]+1) if len(ys) else (0,1,0,1); c=a[y0:y1,x0:x1]; np.savez_compressed(npz,a=np.dstack([exr.poe(c[...,:3]),np.round(np.clip(c[...,3:],0,1)*255).astype('u1')]),yx=np.array([y0,x0]),hw=np.array(a.shape[:2]))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'; sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=J['am']; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.015
cy.max_bounces=14; cy.transmission_bounces=12; cy.glossy_bounces=8; cy.diffuse_bounces=3; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.blur_glossy=.4; cy.sample_clamp_indirect=6; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('T','4')); sc.render.resolution_x=LARG; sc.render.resolution_y=LARG*16//9; sc.render.resolution_percentage=100; sc.render.film_transparent=True; cy.film_transparent_glass=False
sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='16'; sc.render.use_persistent_data=True
def nodes(m): m.use_nodes=True; return m.node_tree.nodes,m.node_tree.links
CEN=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/cena/tex/'
w=bpy.data.worlds.new('w'); sc.world=w; n,l=nodes(w); env=n.new('ShaderNodeTexEnvironment'); env.image=bpy.data.images.load(CEN+J.get('hdr','photo_studio_loft_hall.hdr')); mp=n.new('ShaderNodeMapping'); tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Generated'],mp.inputs['Vector']); l.new(mp.outputs['Vector'],env.inputs['Vector']); mp.inputs['Rotation'].default_value=(0,0,math.radians(J.get('rz',110)))
hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.45; bg=n['Background']; l.new(env.outputs['Color'],hs.inputs['Color']); l.new(hs.outputs['Color'],bg.inputs['Color']); bg.inputs['Strength'].default_value=J.get('ceu',.35)
# ---- mesa: invisivel para a camera, visivel atraves do vidro
x0,x1,y0,y1=EXT; me=bpy.data.meshes.new('mesa'); me.from_pydata([(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],[],[(0,1,2,3)]); mesa=bpy.data.objects.new('mesa',me); sc.collection.objects.link(mesa); mt=bpy.data.materials.new('mesa'); me.materials.append(mt); n,l=nodes(mt); n.remove(n['Principled BSDF']); geo=n.new('ShaderNodeNewGeometry')
def mapa(nome,cs,M):                                  # M: matriz 2x3 mesa -> uv
    i=n.new('ShaderNodeTexImage'); i.extension='EXTEND' if nome=='tabua' else 'CLIP'; i.interpolation='Cubic'; d=[]
    for k in range(2):
        v=n.new('ShaderNodeVectorMath'); v.operation='DOT_PRODUCT'; l.new(geo.outputs['Position'],v.inputs[0]); v.inputs[1].default_value=(M[k][0],M[k][1],0); a=n.new('ShaderNodeMath'); a.operation='ADD'; l.new(v.outputs['Value'],a.inputs[0]); a.inputs[1].default_value=M[k][2]; d.append(a)
    c=n.new('ShaderNodeCombineXYZ'); l.new(d[0].outputs[0],c.inputs[0]); l.new(d[1].outputs[0],c.inputs[1]); l.new(c.outputs[0],i.inputs['Vector']); return i
tb=mapa('tabua','sRGB',[[1/(x1-x0),0,-x0/(x1-x0)],[0,1/(y1-y0),-y0/(y1-y0)]]); tb.image=bpy.data.images.load(D+'/tabua.png')
E=J.get('ext_luz',[-22.,12.,-17.,29.]); T=np.linalg.inv(g.m2t()); U=np.array([[1/(E[1]-E[0]),0,-E[0]/(E[1]-E[0])],[0,1/(E[3]-E[2]),-E[2]/(E[3]-E[2])],[0,0,1]])@T; li=mapa('luz','lin',U.tolist())
mul=n.new('ShaderNodeVectorMath'); mul.operation='SCALE'; l.new(li.outputs['Color'],mul.inputs[0]); mul.inputs['Scale'].default_value=J['sol']; som=n.new('ShaderNodeVectorMath'); som.operation='ADD'; l.new(mul.outputs[0],som.inputs[0]); som.inputs[1].default_value=(J['amb'],)*3; pr2=n.new('ShaderNodeVectorMath'); pr2.operation='MULTIPLY'; l.new(som.outputs[0],pr2.inputs[0]); l.new(tb.outputs['Color'],pr2.inputs[1]); lp=n.new('ShaderNodeLightPath'); pf=n.new('ShaderNodeMath'); pf.operation='LESS_THAN'; l.new(lp.outputs['Ray Depth'],pf.inputs[0]); pf.inputs[1].default_value=1.5; mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY'; l.new(pf.outputs[0],mm.inputs[0]); l.new(lp.outputs['Is Glossy Ray'],mm.inputs[1]); mi=n.new('ShaderNodeMix'); mi.data_type='RGBA'; l.new(mm.outputs[0],mi.inputs['Factor']); l.new(pr2.outputs[0],mi.inputs[6]); mi.inputs[7].default_value=(.44*J['amb'],.40*J['amb'],.37*J['amb'],1); em=n.new('ShaderNodeEmission'); l.new(mi.outputs[2],em.inputs['Color']); l.new(em.outputs[0],n['Material Output'].inputs['Surface'])
mesa.visible_camera=False; mesa.visible_diffuse=True
# ---- prisma
Rr=g.LADO/math.sqrt(3); V=[(g.PR[0]+Rr*math.cos(t),g.PR[1]+Rr*math.sin(t)) for t in [math.radians(k)+luz2d.GIRO+g.BET for k in (-90,30,150)]]; e_=.012
pm=bpy.data.meshes.new('prisma'); pm.from_pydata([(x,y,e_) for x,y in V]+[(x,y,g.HP) for x,y in V],[],[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]); pr=bpy.data.objects.new('prisma',pm); sc.collection.objects.link(pr); bv=pr.modifiers.new('b','BEVEL'); bv.width=.075; bv.segments=3; bv.limit_method='NONE'; bv.harden_normals=True
gm=bpy.data.materials.new('vidro'); pm.materials.append(gm); n,l=nodes(gm); n.remove(n['Principled BSDF']); o=n['Material Output']; ns=n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.7; ns.inputs['Detail'].default_value=2; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.010; bp.inputs['Distance'].default_value=.05; l.new(ns.outputs[0],bp.inputs['Height']); ad=None
for c,i in (((1,0,0,1),1.500),((0,1,0,1),1.518),((0,0,1,1),1.540)):
    gl=n.new('ShaderNodeBsdfGlass'); gl.inputs['Color'].default_value=c; gl.inputs['IOR'].default_value=i; gl.inputs['Roughness'].default_value=.004; l.new(bp.outputs['Normal'],gl.inputs['Normal'])
    if ad is None: ad=gl.outputs[0]
    else: s=n.new('ShaderNodeAddShader'); l.new(ad,s.inputs[0]); l.new(gl.outputs[0],s.inputs[1]); ad=s.outputs[0]
l.new(ad,o.inputs['Surface'])
# ---- celular: aro dourado, moldura preta e vidro
def placa(nome,wd,ln,r,z0,z1,mat,bev,seg=20):
    P=[]
    for cx,cy,a0 in ((wd/2-r,ln/2-r,0),(-wd/2+r,ln/2-r,90),(-wd/2+r,-ln/2+r,180),(wd/2-r,-ln/2+r,270)):
        for k in range(seg+1): a=math.radians(a0+90*k/seg); P.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    m=bpy.data.meshes.new(nome); N=len(P); m.from_pydata([(x,y,z0) for x,y in P]+[(x,y,z1) for x,y in P],[],[tuple(range(N))[::-1],tuple(range(N,2*N))]+[(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)]); ob=bpy.data.objects.new(nome,m); sc.collection.objects.link(ob); m.materials.append(mat)
    if bev: b=ob.modifiers.new('b','BEVEL'); b.width=bev; b.segments=5; b.limit_method='ANGLE'; b.angle_limit=math.radians(50); b.harden_normals=True
    for f in m.polygons: f.use_smooth=True
    ob.location=(g.CE[0],g.CE[1],0); ob.rotation_euler=(0,0,g.EIX-math.pi/2); return ob
def pbr(nome,cor,met,rug,coat=0,spec=.5):
    m=bpy.data.materials.new(nome); n,l=nodes(m); b=n['Principled BSDF']; b.inputs['Base Color'].default_value=(*cor,1); b.inputs['Metallic'].default_value=met; b.inputs['Roughness'].default_value=rug; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.03; b.inputs['Specular IOR Level'].default_value=spec; return m
ouro=pbr('ouro',(.86,.60,.40),1,.27); preto=pbr('preto',(.004,.004,.005),0,.06,1.0); escuro=pbr('escuro',(.02,.018,.016),0,.5)
CEL=[placa('corpo',g.FW,g.FL,g.FR,.02,g.FA,ouro,.19),placa('vidro',g.FW-2*g.ARO,g.FL-2*g.ARO,g.FR-g.ARO,g.FA-.10,g.FA+.006,preto,.03)]
for y,c in ((3.6,1.5),(1.55,1.5)):                     # botoes laterais
    b=placa('botao',.16,c,.07,.32,.60,ouro,.03,6); a=g.EIX-math.pi/2; b.location=(g.CE[0]+math.cos(a)*(-g.FW/2-.02)-math.sin(a)*y,g.CE[1]+math.sin(a)*(-g.FW/2-.02)+math.cos(a)*y,0); CEL.append(b)
b=placa('botao',.16,2.4,.07,.32,.60,ouro,.03,6); a=g.EIX-math.pi/2; b.location=(g.CE[0]+math.cos(a)*(g.FW/2+.02)-math.sin(a)*2.9,g.CE[1]+math.sin(a)*(g.FW/2+.02)+math.cos(a)*2.9,0); CEL.append(b)
if SO=='prisma':
    for b in CEL: b.hide_render=True
if SO=='celular': pr.hide_render=True
# ---- janela a direita: brilho no aro e nas arestas do vidro
for nome,p,tam,en,cor in (('janela',(g.CE[0]+58,g.CE[1]+22,46),46,J.get('jan',5200.),(1,.97,.93)),('rebate',(g.CE[0]-50,g.CE[1]-8,30),40,J.get('reb',900.),(.88,.94,1))):
    la=bpy.data.lights.new(nome,'AREA'); la.size=tam; la.energy=en; la.color=cor; lo=bpy.data.objects.new(nome,la); sc.collection.objects.link(lo); lo.location=p; from mathutils import Vector; lo.rotation_euler=(Vector((g.CE[0],g.CE[1],0))-Vector(p)).to_track_quat('-Z','Y').to_euler()
# ---- camera
from mathutils import Matrix
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.lens=g.F1/1920*36; cam.clip_end=2000
def lente(e): return g.pose(e)[2]/1920*36
def pose(e): R,C,_=g.pose(e); M=np.eye(4); M[:3,0]=R[0]; M[:3,1]=-R[1]; M[:3,2]=-R[2]; M[:3,3]=C; return Matrix(M.tolist())
if SO=='sombra':                                       # oclusao dos objetos na mesa, vista de cima (razao com/sem objetos)
    cam.type='ORTHO'; cam.ortho_scale=y1-y0; co.location=((x0+x1)/2,(y0+y1)/2,200); co.rotation_euler=(0,0,0); sc.render.resolution_y=int((y1-y0)*J['ppc']); sc.render.resolution_x=int((x1-x0)*J['ppc']); mesa.visible_camera=True
    n,l=nodes(mt); df=n.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value=(.6,.6,.6,1); l.new(df.outputs[0],n['Material Output'].inputs['Surface'])
    for b in CEL+[pr]: b.visible_camera=False
    gl=pbr('claro',(.8,.8,.8),0,.5); pr.data.materials[0]=gl; pr.visible_shadow=True
    for nome,lista in (('sem',[]),('cel',CEL),('pri',[pr])):
        for b in CEL+[pr]: b.hide_render=b not in lista
        sc.render.filepath=f'{OUT}/{nome}'; bpy.ops.render.render(write_still=True)
    v={}
    for nome in ('sem','cel','pri'): c=OpenEXR.File(f'{OUT}/{nome}.exr').channels(); k=list(c); a=c[k[0]].pixels if len(k)==1 else np.dstack([c[x].pixels for x in 'RGBA']); v[nome]=a[...,:3].mean(-1).astype('f4')
    np.savez_compressed(f'{OUT}/sombra.npz',cel=v['cel']/v['sem'],pri=v['pri']/v['sem'],ppc=J['ppc']); print('SOMBRA_OK'); sys.exit()
im=None; ult=None
for q in J['quadros']:
    p=f"{OUT}/{q['n']:04d}"
    if os.path.exists(p+'.npz'): continue
    t0=time.time()
    if q['luz']!=ult:
        m=luzmapa.le(q['luz']); h,wd=m.shape[:2]; velha=im; im=bpy.data.images.new('luz%d'%q['n'],wd,h,float_buffer=True,is_data=False); im.colorspace_settings.name='Linear Rec.709'; buf=np.ones((h,wd,4),'f4'); buf[...,:3]=m[::-1]; im.pixels.foreach_set(buf.ravel()); im.update(); li.image=im; ult=q['luz']
        if velha: bpy.data.images.remove(velha)
    f=q['n']; co.animation_data_clear(); mexe=abs(q['e2']-q['e'])>4e-4; sc.render.use_motion_blur=mexe
    sc.frame_set(f); cam.animation_data_clear(); co.matrix_world=pose(q['e']); cam.lens=lente(q['e'])
    if mexe:                                            # obturador de 180 graus
        sc.render.motion_blur_shutter=1.0; sc.render.motion_blur_position='START'; co.rotation_mode='QUATERNION'
        for fr,e in ((f,q['e']),(f+1,q['e2'])): co.matrix_world=pose(e); co.keyframe_insert('location',frame=fr); co.keyframe_insert('rotation_quaternion',frame=fr); cam.lens=lente(e); cam.keyframe_insert('lens',frame=fr)
        try:
            for fc in list(co.animation_data.action.fcurves)+list(cam.animation_data.action.fcurves):
                for k in fc.keyframe_points: k.interpolation='LINEAR'
        except Exception: pass
        sc.frame_set(f)
    tmp=f'{OUT}/_tmp_{os.getpid()}'; cy.seed=J.get('semente',f); sc.render.filepath=tmp; bpy.ops.render.render(write_still=True); guarda(tmp+'.exr',p+'.npz'); print('quadro',f,'%.1fs'%(time.time()-t0),flush=True)
print('CENA_OK')
