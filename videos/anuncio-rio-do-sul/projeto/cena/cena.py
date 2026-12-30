# Plano macro do prisma: vidro, mesa e luz fisicos (Blender/Cycles). uso: cena.py saida_dir q0 q1 passo LARGURA AMOSTRAS
import bpy,sys,os,math,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); import luz2d
a=sys.argv[1:] if '--' not in sys.argv else sys.argv[sys.argv.index('--')+1:]
OUT,Q0,Q1,ST,W,SP=a[0],int(a[1]),int(a[2]),int(a[3]),int(a[4]),int(a[5]); os.makedirs(OUT,exist_ok=True); N=108
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02
cy.max_bounces=14; cy.transmission_bounces=12; cy.glossy_bounces=8; cy.diffuse_bounces=3; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.blur_glossy=.4; cy.sample_clamp_indirect=6; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('T','4')); sc.render.resolution_x=W; sc.render.resolution_y=W*16//9; sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.render.use_persistent_data=True
def nodes(m): m.use_nodes=True; return m.node_tree.nodes,m.node_tree.links
# ambiente: sala com janelas, de tarde, escurecida
w=bpy.data.worlds.new('w'); sc.world=w; n,l=nodes(w); env=n.new('ShaderNodeTexEnvironment'); env.image=bpy.data.images.load(D+'/tex/photo_studio_loft_hall.hdr'); mp=n.new('ShaderNodeMapping'); tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Generated'],mp.inputs['Vector']); l.new(mp.outputs['Vector'],env.inputs['Vector']); mp.inputs['Rotation'].default_value=(0,0,math.radians(float(os.environ.get('RZ','200'))))
hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.55; mx=n.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[2].default_value=(.80,.93,1.12,1); bg=n['Background']; l.new(env.outputs['Color'],hs.inputs['Color']); l.new(hs.outputs['Color'],mx.inputs[1]); l.new(mx.outputs['Color'],bg.inputs['Color']); bg.inputs['Strength'].default_value=float(os.environ.get('AMB','.30'))
# mesa
x0,x1,y0,y1=luz2d.EXT; me=bpy.data.meshes.new('mesa'); g=60; me.from_pydata([(-g,-g,0),(g,-g,0),(g,g*1.6,0),(-g,g*1.6,0)],[],[(0,1,2,3)]); mesa=bpy.data.objects.new('mesa',me); sc.collection.objects.link(mesa); mt=bpy.data.materials.new('mesa'); me.materials.append(mt); n,l=nodes(mt); b=n['Principled BSDF']; geo=n.new('ShaderNodeNewGeometry')
def tex(f,esc,cs='Non-Color'):
    i=n.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f); i.image.colorspace_settings.name=cs; m=n.new('ShaderNodeMapping'); l.new(geo.outputs['Position'],m.inputs['Vector']); m.inputs['Scale'].default_value=(1/esc,1/esc,1); m.inputs['Location'].default_value=tuple(map(float,os.environ.get('TX','.31,.17').split(',')))+(0,); l.new(m.outputs['Vector'],i.inputs['Vector']); return i
dif=tex(D+'/tex/gp_diffuse.jpg',34,'sRGB'); ro=tex(D+'/tex/gp_rough.jpg',34); no=tex(D+'/tex/gp_nor_gl.jpg',34); cc=n.new('ShaderNodeHueSaturation'); cc.inputs['Saturation'].default_value=.35; cc.inputs['Value'].default_value=float(os.environ.get('ALB','.95')); l.new(dif.outputs['Color'],cc.inputs['Color']); l.new(cc.outputs['Color'],b.inputs['Base Color']); l.new(ro.outputs['Color'],b.inputs['Roughness']); nm=n.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.55; l.new(no.outputs['Color'],nm.inputs['Color']); l.new(nm.outputs['Normal'],b.inputs['Normal'])
# luz do sol na mesa: mapa calculado x cor da mesa
li=n.new('ShaderNodeTexImage'); li.extension='CLIP'; li.interpolation='Cubic'; sep=n.new('ShaderNodeMapping'); l.new(geo.outputs['Position'],sep.inputs['Vector']); sep.inputs['Location'].default_value=(-x0/(x1-x0),-y0/(y1-y0),0); sep.inputs['Scale'].default_value=(1/(x1-x0),1/(y1-y0),1); l.new(sep.outputs['Vector'],li.inputs['Vector']); em=n.new('ShaderNodeMixRGB'); em.blend_type='MULTIPLY'; em.inputs[0].default_value=1; l.new(li.outputs['Color'],em.inputs[1]); l.new(cc.outputs['Color'],em.inputs[2]); l.new(em.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=float(os.environ.get('SOL','3.4'))
# prisma
V=[(luz2d.R*math.cos(t+luz2d.GIRO),luz2d.R*math.sin(t+luz2d.GIRO)) for t in map(math.radians,(-90,30,150))]; H=3.3; e=.012; pm=bpy.data.meshes.new('prisma'); pm.from_pydata([(x,y,e) for x,y in V]+[(x,y,H) for x,y in V],[],[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]); pr=bpy.data.objects.new('prisma',pm); sc.collection.objects.link(pr); bv=pr.modifiers.new('b','BEVEL'); bv.width=.055; bv.segments=3; bv.limit_method='NONE'; bv.harden_normals=True
gm=bpy.data.materials.new('vidro'); pm.materials.append(gm); n,l=nodes(gm); n.remove(n['Principled BSDF']); o=n['Material Output']; ns=n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.9; ns.inputs['Detail'].default_value=2; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.012; bp.inputs['Distance'].default_value=.05; l.new(ns.outputs[0],bp.inputs['Height']); ad=None
for c,i in (((1,0,0,1),1.598),((0,1,0,1),1.620),((0,0,1,1),1.652)):
    gl=n.new('ShaderNodeBsdfGlass'); gl.inputs['Color'].default_value=c; gl.inputs['IOR'].default_value=i; gl.inputs['Roughness'].default_value=.004; l.new(bp.outputs['Normal'],gl.inputs['Normal'])
    if ad is None: ad=gl.outputs[0]
    else: s=n.new('ShaderNodeAddShader'); l.new(ad,s.inputs[0]); l.new(gl.outputs[0],s.inputs[1]); ad=s.outputs[0]
l.new(ad,o.inputs['Surface'])
# camera macro
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.lens=62; cam.dof.use_dof=True; cam.dof.aperture_fstop=float(os.environ.get('FS','.075')); alvo=bpy.data.objects.new('a',None); sc.collection.objects.link(alvo); foco=bpy.data.objects.new('f',None); sc.collection.objects.link(foco); cam.dof.focus_object=foco; tk=co.constraints.new('TRACK_TO'); tk.target=alvo; tk.track_axis='TRACK_NEGATIVE_Z'; tk.up_axis='UP_Y'
ease=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1)); ease5=lambda x:1-(1-min(max(x,0),1))**4
AX,AY=map(float,os.environ.get('ALVO','.35,3.6').split(','))
def pose(q):
    k=q/(N-1); k=.5*k+.5*ease(k); az=math.radians(float(os.environ.get('AZ','-96'))+7*k); el=math.radians(46+2.5*k); d=36-6.2*k; alvo.location=(AX,AY-1.1*k,.3); co.location=(alvo.location[0]+d*math.cos(el)*math.cos(az),alvo.location[1]+d*math.cos(el)*math.sin(az),alvo.location[2]+d*math.sin(el)); foco.location=(0,.6,1.6)
# a fresta de luz espera, desliza ate o prisma e para; dentro do quadro ela anda meio intervalo (desfoque de movimento)
INI,DUR,S0=13,18,-4.6
def luz(q): x=min(max((q-INI)/DUR,0),1); x=4*x**3 if x<.5 else 1-(-2*x+2)**3/2; return S0*(1-x)
im=None
for q in range(Q0,Q1,ST):
    p=f'{OUT}/{q:04d}'
    if os.path.exists(p+'.exr'): continue
    pose(q); a0,a1=luz(q),luz(q+.5); J,px=(1,56) if abs(a1-a0)<1e-4 else (3,56) if abs(a1-a0)<.02 else (7,28); mp2=(sum(luz2d.mapa(a0+(a1-a0)*(j+.5)/J,px=px) for j in range(J))/J).astype('f4'); h,wd=mp2.shape[:2]
    velha=im; im=bpy.data.images.new(f'luz{q}',wd,h,float_buffer=True,is_data=False); im.colorspace_settings.name='Linear Rec.709'  # imagem nova a cada quadro: o Cycles nao rele uma imagem alterada
    buf=np.ones((h,wd,4),'f4'); buf[...,:3]=mp2[::-1]; im.pixels.foreach_set(buf.ravel()); im.update(); li.image=im
    if velha: bpy.data.images.remove(velha)
    cy.seed=q; sc.render.filepath=p; bpy.ops.render.render(write_still=True); print('quadro',q,flush=True)
print('CENA_OK')
