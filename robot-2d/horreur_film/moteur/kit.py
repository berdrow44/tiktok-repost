# kit 3D do remake (Blender 5.2 em segundo plano). Convencao: trilho ao longo de Y, topo do trilho z=0, metros.
import bpy, math, random, json, os, sys
random.seed(82)   # encaixe das texturas igual em todos os processos (sem isso a textura pula na emenda dos trechos)
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
AQ=os.path.dirname(os.path.abspath(__file__)); TEX=AQ+'/tex/'; W,H=1080,1920; G=0.7175
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in c)
def cor4(h,a=1): return (*lin(h),a)
# ---------------------------------------------------------------- cena
def cena(amostras=32,mb=True,esc=100):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene; r=sc.render; r.engine='BLENDER_EEVEE'; r.resolution_x,r.resolution_y=W,H; r.resolution_percentage=esc; r.fps=30
    im=r.image_settings; im.file_format='PNG'; im.color_mode='RGB'; im.compression=15
    e=sc.eevee; e.taa_render_samples=amostras; e.use_raytracing=False; e.use_shadows=True; e.shadow_ray_count=1; e.shadow_step_count=6
    for a,v in (('shadow_resolution_scale',1.0),('use_volumetric_shadows',False),('light_threshold',0.01)):
        try: setattr(e,a,v)
        except Exception: pass
    r.use_motion_blur=mb
    try: r.motion_blur_shutter=0.12; r.motion_blur_position='START'
    except Exception: pass
    v=sc.view_settings; v.view_transform='Standard'; v.look='None'; v.exposure=0; v.gamma=1
    return sc
def mundo(ceu='ceu_dia',amb='#5468F0',forca=0.8,rot=0,elev=0,brilho=1.0,chao='#B27C9C',solv=None):
    """ceu so para a camera; luz ambiente em duas cores (cima = amb, baixo = chao)"""
    sc=bpy.context.scene; w=bpy.data.worlds.new('mundo'); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; n.clear()
    out=n.new('ShaderNodeOutputWorld'); mixs=n.new('ShaderNodeMixShader'); lp=n.new('ShaderNodeLightPath'); b1=n.new('ShaderNodeBackground'); b2=n.new('ShaderNodeBackground')
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.radians(elev),0,math.radians(rot))
    im=n.new('ShaderNodeTexEnvironment'); im.image=img(ceu); im.interpolation='Cubic'
    l.new(tc.outputs['Generated'],mp.inputs[0]); l.new(mp.outputs[0],im.inputs[0]); sai=im.outputs[0]
    if solv: sai=halo(n,l,tc,sai,solv)
    l.new(sai,b2.inputs[0]); b2.inputs[1].default_value=brilho
    sx=n.new('ShaderNodeSeparateXYZ'); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-0.35; mr.inputs[2].default_value=0.35; mc=n.new('ShaderNodeMix'); mc.data_type='RGBA'
    l.new(tc.outputs['Generated'],sx.inputs[0]); l.new(sx.outputs[2],mr.inputs[0]); l.new(mr.outputs[0],mc.inputs[0]); mc.inputs[6].default_value=cor4(chao); mc.inputs[7].default_value=cor4(amb)
    l.new(mc.outputs[2],b1.inputs[0]); b1.inputs[1].default_value=forca
    l.new(lp.outputs['Is Camera Ray'],mixs.inputs[0]); l.new(b1.outputs[0],mixs.inputs[1]); l.new(b2.outputs[0],mixs.inputs[2]); l.new(mixs.outputs[0],out.inputs[0]); return w
def halo(n,l,tc,c,solv):
    """solv=(direcao, [(expoente,forca,cor),...]) clarao do sol pintado no ceu"""
    d,cam=solv; d=Vector(d).normalized(); nm=n.new('ShaderNodeVectorMath'); nm.operation='NORMALIZE'; l.new(tc.outputs['Generated'],nm.inputs[0]); dt=n.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; l.new(nm.outputs[0],dt.inputs[0]); dt.inputs[1].default_value=d
    mx=n.new('ShaderNodeMath'); mx.operation='MAXIMUM'; mx.inputs[1].default_value=0; l.new(dt.outputs['Value'],mx.inputs[0])
    for e,f,h in cam:
        p=n.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=e; l.new(mx.outputs[0],p.inputs[0]); k=n.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=f; l.new(p.outputs[0],k.inputs[0]); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; l.new(k.outputs[0],x.inputs[0]); l.new(c,x.inputs[6]); x.inputs[7].default_value=cor4(h); c=x.outputs[2]
    return c
def sol(d=(-0.55,0.5,-0.65),forca=3.6,cor='#FFE9CC',ang=0.6):
    L=bpy.data.lights.new('sol','SUN'); L.energy=forca; L.color=lin(cor); L.angle=math.radians(ang)
    try: L.use_shadow_jitter=False; L.shadow_maximum_resolution=0.002
    except Exception: pass
    o=bpy.data.objects.new('sol',L); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(d).normalized().to_track_quat('-Z','Y'); liga(o); return o
def luz(p,forca=50,cor='#FFC060',raio=0.1,som=False):
    L=bpy.data.lights.new('pt','POINT'); L.energy=forca; L.color=lin(cor); L.shadow_soft_size=raio; L.use_shadow=som; o=bpy.data.objects.new('pt',L); o.location=p; liga(o); return o
def liga(o,pai=None):
    bpy.context.scene.collection.objects.link(o)
    if pai: o.parent=pai
    return o
def vazio(nome='v',p=(0,0,0),pai=None): o=bpy.data.objects.new(nome,None); o.location=p; return liga(o,pai)
_im={}
def img(n,cs=True):
    if n not in _im: _im[n]=bpy.data.images.load(TEX+n+'.webp'); _im[n].colorspace_settings.name='sRGB' if cs else 'Non-Color'
    return _im[n]
# ---------------------------------------------------------------- materiais
_m={}
def mat(nome,cor='#808080',rug=0.75,met=0.0,emi=0.0,esp=0.3,cor_emi=None,atrib=None):
    """cor chapada (ou atributo de cor por vertice)"""
    k=(nome,cor,rug,met,emi,esp,cor_emi,atrib)
    if k in _m: return _m[k]
    m=bpy.data.materials.new(nome); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    b.inputs['Base Color'].default_value=cor4(cor); b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=met; b.inputs['Specular IOR Level'].default_value=esp
    if emi: b.inputs['Emission Color'].default_value=cor4(cor_emi or cor); b.inputs['Emission Strength'].default_value=emi
    if atrib: a=n.new('ShaderNodeAttribute'); a.attribute_name=atrib; l.new(a.outputs['Color'],b.inputs['Base Color'])
    _m[k]=m; return m
def mtex(nome,tex,esc=(1,1),alt=None,fb=0.3,rug=0.8,esp=0.2,tinta=None,emi=0.0,uv='UV',grad=None,cor_mul=1.0,alfa=False,neblina=None):
    """textura por UV; tinta multiplica; neblina=(cor,dist0,dist1,max) mistura cor pela distancia da camera"""
    m=bpy.data.materials.new(nome); m['tex']=tex; m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=rug; b.inputs['Specular IOR Level'].default_value=esp
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(esc[0],esc[1],1); l.new(tc.outputs[uv],mp.inputs[0])
    t=n.new('ShaderNodeTexImage'); t.image=img(tex); l.new(mp.outputs[0],t.inputs[0]); c=t.outputs[0]
    if tinta: c=mult(m,c,tinta)
    if cor_mul!=1.0: c=mult(m,c,(cor_mul,)*3)
    if neblina: c,emn=nebl(m,c,neblina)
    l.new(c,b.inputs['Base Color'])
    if emi: l.new(c,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emi
    if neblina: l.new(emn[0],b.inputs['Emission Color']); l.new(emn[1],b.inputs['Emission Strength'])
    if alt:
        t2=n.new('ShaderNodeTexImage'); t2.image=img(alt,False); l.new(mp.outputs[0],t2.inputs[0]); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=fb; bp.inputs['Distance'].default_value=0.03; l.new(t2.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    if alfa: l.new(t.outputs[1],b.inputs['Alpha'])
    return m
def mult(m,c,hexa):
    n=m.node_tree.nodes; l=m.node_tree.links; x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; l.new(c,x.inputs[6]); x.inputs[7].default_value=(*hexa,1) if isinstance(hexa,tuple) else cor4(hexa); return x.outputs[2]
def nebl(m,c,ne):
    """neblina por distancia dentro do material: escurece o difuso e soma emissao da cor da neblina"""
    n=m.node_tree.nodes; l=m.node_tree.links; cd=n.new('ShaderNodeCameraData'); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=ne[1]; mr.inputs[2].default_value=ne[2]; mr.inputs[4].default_value=ne[3]; l.new(cd.outputs['View Distance'],mr.inputs[0])
    x=n.new('ShaderNodeMix'); x.data_type='RGBA'; l.new(mr.outputs[0],x.inputs[0]); l.new(c,x.inputs[6]); x.inputs[7].default_value=(0,0,0,1)
    k=n.new('ShaderNodeRGB'); k.outputs[0].default_value=cor4(ne[0]); return x.outputs[2],(k.outputs[0],mr.outputs[0])
def poe_neblina(mats,ne):
    for m in mats:
        b=m.node_tree.nodes.get('Principled BSDF')
        if not b or m.get('neb'): continue
        l=m.node_tree.links; i=b.inputs['Base Color']; n=m.node_tree.nodes
        if i.links: c=i.links[0].from_socket
        else: r=n.new('ShaderNodeRGB'); r.outputs[0].default_value=i.default_value; c=r.outputs[0]
        if b.inputs['Emission Strength'].default_value>0 or b.inputs['Emission Strength'].links: continue
        c,em=nebl(m,c,ne); l.new(c,i); l.new(em[0],b.inputs['Emission Color']); l.new(em[1],b.inputs['Emission Strength']); m['neb']=1
# ---------------------------------------------------------------- malhas
def malha(nome,V,F,mat=None,uv=None,liso=False,mi=None,cor=None,pai=None,mats=None):
    """V (n,3); F lista de faces ou array (m,k); uv por canto (na ordem dos indices de F) ; cor por vertice (n,3) linear"""
    me=bpy.data.meshes.new(nome); V=np.asarray(V,np.float32)
    if isinstance(F,np.ndarray):
        k=F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32)); me.update(calc_edges=True)
    else: me.from_pydata(V.tolist(),[],F); me.update()
    if uv is not None: u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    if cor is not None:
        a=me.color_attributes.new('cor','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[cor,np.ones(len(cor))].astype(np.float32).ravel())
    for mm in (mats or ([mat] if mat else [])): me.materials.append(mm)
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),bool(liso))); me.update()
    o=bpy.data.objects.new(nome,me); return liga(o,pai)
def bisel(o,l=0.01,s=2,ang=40):
    b=o.modifiers.new('b','BEVEL'); b.width=l; b.segments=s; b.limit_method='ANGLE'; b.angle_limit=math.radians(ang); return o
def caixa(nome,d,p=(0,0,0),mat=None,r=(0,0,0),bis=0.008,pai=None,uvm=1.0,eixo=None):
    """caixa centrada; UV em metros*uvm com o eixo comprido em u"""
    x,y,z=[a/2 for a in d]; C=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    F=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]; e=eixo if eixo is not None else int(np.argmax(d)); uv=[]; o2=random.random()*7; o3=random.random()*7
    for f in F:
        P=np.array([C[i] for i in f]); nr=np.cross(P[1]-P[0],P[2]-P[1]); k=int(np.argmax(np.abs(nr))); ax=[a for a in range(3) if a!=k]; u=e if e in ax else ax[0]; v=[a for a in ax if a!=u][0]
        uv+=[((p[u]+o2)*uvm,(p[v]+o3)*uvm) for p in P]
    o=malha(nome,C,F,mat,uv,pai=pai); o.location=p; o.rotation_euler=r
    if bis: bisel(o,min(bis,min(d)*0.4))
    return o
def cil(nome,r,h,p=(0,0,0),mat=None,rot=(0,0,0),n=32,r2=None,pai=None,liso=True,tampa=True,bis=0):
    r2=r if r2 is None else r2; a=np.linspace(0,2*np.pi,n,endpoint=False); V=np.r_[np.c_[np.cos(a)*r,np.sin(a)*r,np.full(n,-h/2)],np.c_[np.cos(a)*r2,np.sin(a)*r2,np.full(n,h/2)]]
    F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; uv=[]
    for i in range(n): uv+=[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)]
    if tampa: F+=[tuple(range(n))[::-1],tuple(range(n,2*n))]; uv+=[(0.5+0.5*math.cos(a[i]),0.5+0.5*math.sin(a[i])) for i in range(n)][::-1]+[(0.5+0.5*math.cos(a[i]),0.5+0.5*math.sin(a[i])) for i in range(n)]
    o=malha(nome,V,F,mat,uv,pai=pai); o.location=p; o.rotation_euler=rot
    if liso: me=o.data; me.polygons.foreach_set('use_smooth',np.array([i<n for i in range(len(me.polygons))]))
    if bis: bisel(o,bis,2,50)
    return o
def torno(nome,perfil,p=(0,0,0),mat=None,rot=(0,0,0),n=40,pai=None,mats=None,mi=None,liso=True):
    """solido de revolucao em Z: perfil [(r,z),...]"""
    P=np.array(perfil,float); a=np.linspace(0,2*np.pi,n,endpoint=False); k=len(P); V=np.concatenate([np.c_[P[j,0]*np.cos(a),P[j,0]*np.sin(a),np.full(n,P[j,1])] for j in range(k)])
    F=np.array([(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)]); uv=[]
    for j in range(k-1):
        for i in range(n): uv+=[(i/n,j/(k-1)),((i+1)/n,j/(k-1)),((i+1)/n,(j+1)/(k-1)),(i/n,(j+1)/(k-1))]
    m=[mi[j] for j in range(k-1) for i in range(n)] if mi else None; o=malha(nome,V,F,mat,uv,liso,m,pai=pai,mats=mats); o.location=p; o.rotation_euler=rot
    if liso: 
        try: o.data.set_sharp_from_angle(angle=math.radians(38))
        except Exception: pass
    return o
def varre(nome,perfil,caminho,mat=None,mats=None,mi=None,fecha=True,uvm=1.0,pai=None,liso=False):
    """varre um perfil (x,z) por um caminho [(p,dir_lateral)]: perfil no plano lateral/vertical"""
    P=np.array(perfil,float); k=len(P); V=[];L=[0]
    for j,(p,lat) in enumerate(caminho):
        p=np.array(p,float); lat=np.array(lat,float); V.append(p+np.outer(P[:,0],lat)+np.outer(P[:,1],[0,0,1]))
        if j: L.append(L[-1]+np.linalg.norm(p-np.array(caminho[j-1][0])))
    V=np.concatenate(V); F=[];uv=[];m=[]; per=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=1))]
    for j in range(len(caminho)-1):
        for i in range(k if fecha else k-1):
            i2=(i+1)%k; F.append((j*k+i,j*k+i2,(j+1)*k+i2,(j+1)*k+i)); uv+=[(L[j]*uvm,per[i]*uvm),(L[j]*uvm,per[i+1]*uvm),(L[j+1]*uvm,per[i+1]*uvm),(L[j+1]*uvm,per[i]*uvm)]; m.append(mi[i] if mi else 0)
    if fecha: F+= []
    o=malha(nome,V,np.array(F),mat,uv,liso,m,pai=pai,mats=mats); return o
def tubo(nome,pts,r=0.02,mat=None,n=10,pai=None):
    """tubo por pontos 3D (curva bezier convertida)"""
    c=bpy.data.curves.new(nome,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=max(1,n//4); s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for i,p in enumerate(pts): s.points[i].co=(*p,1)
    if mat: c.materials.append(mat)
    o=bpy.data.objects.new(nome,c); return liga(o,pai)
def ico(sub=1):
    import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1.0); b.verts.ensure_lookup_table(); V=np.array([v.co[:] for v in b.verts]); F=np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); return V,F
def rot_z(a): c,s=np.cos(a),np.sin(a); o=np.zeros_like(a); u=np.ones_like(a); return np.stack([np.stack([c,-s,o],-1),np.stack([s,c,o],-1),np.stack([o,o,u],-1)],-2)
PEDRA=['#A5583E','#8D4A3A','#B8694A','#8F868C','#A79C9C','#6F6268','#C69C74','#7E4A40','#9A5540','#B9AEAC','#D0AE86','#59505A']
def pedras(nome,P,tam,seed=0,sub=1,pal=PEDRA,ach=(0.45,0.75),mat_=None,cl=1.0,irr=(.30,.12)):
    """uma malha so com todas as pedras. P (n,3) base no chao; tam (n,) raio"""
    rng=np.random.default_rng(seed); V0,F0=ico(sub); nv=len(V0); n=len(P); formas=[]
    for k in range(10):
        d=np.array([noise.noise(Vector(v*1.3+k*7.1)) for v in V0]); d2=np.array([noise.noise(Vector(v*2.7+k*3.3)) for v in V0]); formas.append(V0*(1+irr[0]*d+irr[1]*d2)[:,None])
    formas=np.array(formas); f=rng.integers(0,10,n); e=np.c_[rng.uniform(0.85,1.35,n),rng.uniform(0.75,1.05,n),rng.uniform(*ach,n)]*tam[:,None]
    X=formas[f]*e[:,None,:]; R=rot_z(rng.uniform(0,6.28,n)); X=np.einsum('nij,nvj->nvi',R,X); X+=P[:,None,:]+np.array([0,0,1])*(e[:,2:3]*0.45)[:,None,:]
    F=(F0[None]+np.arange(n)[:,None,None]*nv).reshape(-1,3); C=np.array([lin(c) for c in pal])[rng.integers(0,len(pal),n)]*rng.uniform(0.80,1.15,(n,1))*cl; C=np.repeat(C,nv,0)
    m=mat_ or mat('pedra',rug=0.75,esp=0.25,atrib='cor'); return malha(nome,X.reshape(-1,3),F,m,liso=True,cor=C)
def memi(nome,tex,esc=(1,1),ganho=1.0):
    """cor final direto da pintura, sem luz"""
    m=bpy.data.materials.new(nome); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); out=n.new('ShaderNodeOutputMaterial'); uv=n.new('ShaderNodeUVMap'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(esc[0],esc[1],1); l.new(uv.outputs[0],mp.inputs[0]); t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{AQ}/tex/{tex}.webp',check_existing=True); l.new(mp.outputs[0],t.inputs[0]); e=n.new('ShaderNodeEmission'); e.inputs[1].default_value=ganho; l.new(t.outputs[0],e.inputs[0]); l.new(e.outputs[0],out.inputs[0]); m['tex']=tex; return m
def mpinta(nome,tex,esc=(1,1),som=(.19,.07,.35),soma=(0,0,.004),lim=(.36,.50),luz=(.84,1.10),neblina=None,tex_som=None):
    """textura com a SOMBRA PINTADA: o claro/escuro da luz vira mascara e a sombra ganha tinta propria (carmim), como nos fundos do original"""
    if nome in bpy.data.materials: return bpy.data.materials[nome]
    m=bpy.data.materials.new(nome); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); out=n.new('ShaderNodeOutputMaterial'); uv=n.new('ShaderNodeUVMap'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(esc[0],esc[1],1); l.new(uv.outputs[0],mp.inputs[0])
    t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{AQ}/tex/{tex}.webp',check_existing=True); l.new(mp.outputs[0],t.inputs[0]); d=n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(1,1,1,1); s2=n.new('ShaderNodeShaderToRGB'); l.new(d.outputs[0],s2.inputs[0]); bw=n.new('ShaderNodeRGBToBW'); l.new(s2.outputs[0],bw.inputs[0])
    def mr(a,b,c,e): x=n.new('ShaderNodeMapRange'); x.interpolation_type='SMOOTHSTEP' if (c,e)==(0,1) else 'LINEAR'; x.inputs[1].default_value=a; x.inputs[2].default_value=b; x.inputs[3].default_value=c; x.inputs[4].default_value=e; l.new(bw.outputs[0],x.inputs[0]); return x.outputs[0]
    def mul(a,b,op='MULTIPLY'):
        x=n.new('ShaderNodeVectorMath'); x.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,tuple): x.inputs[i].default_value=v
            else: l.new(v,x.inputs[i])
        return x.outputs[0]
    if tex_som: t2=n.new('ShaderNodeTexImage'); t2.image=bpy.data.images.load(f'{AQ}/tex/{tex_som}.webp',check_existing=True); l.new(mp.outputs[0],t2.inputs[0]); es=t2.outputs[0]
    else: es=mul(mul(t.outputs[0],tuple(som)),tuple(soma),'ADD')
    lk=mr(lim[1],1.0,luz[0],luz[1]); sc=n.new('ShaderNodeVectorMath'); sc.operation='SCALE'; l.new(t.outputs[0],sc.inputs[0]); l.new(lk,sc.inputs[3]); mx=n.new('ShaderNodeMix'); mx.data_type='VECTOR'; l.new(mr(lim[0],lim[1],0,1),mx.inputs[0]); l.new(es,mx.inputs[4]); l.new(sc.outputs[0],mx.inputs[5])
    e=n.new('ShaderNodeEmission'); l.new(mx.outputs[1],e.inputs[0]); l.new(e.outputs[0],out.inputs[0]); m['tex']=tex; return m
# ---------------------------------------------------------------- camera
def camera(clip,ini=None,fim=None,nome='cam'):
    d=json.load(open(f'{AQ}/cam/{clip}.json')); cd=bpy.data.cameras.new(nome); cd.sensor_fit='HORIZONTAL'; cd.sensor_width=36; cd.clip_start=0.02; cd.clip_end=12000 if clip=='C3' else 4000; o=bpy.data.objects.new(nome,cd); liga(o); bpy.context.scene.camera=o; o.rotation_mode='QUATERNION'; ant=None
    for k,q in enumerate(d['q']):
        Rm=np.array(d['R'][k]); M=Matrix([[Rm[i,0],-Rm[i,1],-Rm[i,2]] for i in range(3)]); qt=M.to_quaternion()
        if ant and ant.dot(qt)<0: qt=-qt
        ant=qt.copy(); o.location=d['C'][k]; o.rotation_quaternion=qt; o.keyframe_insert('location',frame=q); o.keyframe_insert('rotation_quaternion',frame=q); cd.lens=d['f'][k]*36/1080; cd.keyframe_insert('lens',frame=q)
    reta(o); reta(cd); return o
def fc(ob):
    ad=ob.animation_data
    if not ad or not ad.action: return []
    try: return list(ad.action.fcurves)
    except AttributeError: return [f for la in ad.action.layers for st in la.strips for cb in st.channelbags for f in cb.fcurves]
def reta(ob,modo='LINEAR'):
    for f in fc(ob):
        for k in f.keyframe_points: k.interpolation=modo
def chaves(ob,cam,vals,idx=-1,modo='LINEAR'):
    for q,v in vals:
        if idx>=0: getattr(ob,cam)[idx]=v
        else: setattr(ob,cam,v)
        ob.keyframe_insert(cam,frame=q,index=idx)
    reta(ob,modo)
def valor(m,nome,v=0.0): n=m.node_tree.nodes.new('ShaderNodeValue'); n.name=nome; n.outputs[0].default_value=v; return n
def chave_no(m,nome,vals):
    n=m.node_tree.nodes[nome].outputs[0]
    for q,v in vals: n.default_value=v; n.keyframe_insert('default_value',frame=q)
    reta(m.node_tree)
def render(qs,saida,pref='q'):
    sc=bpy.context.scene; import time; t0=time.time()
    for q in qs:
        sc.frame_set(q); sc.render.filepath=f'{saida}/{pref}{q:04d}.png'; bpy.ops.render.render(write_still=True)
    print('RENDER %d quadros %.1fs (%.2f s/q)'%(len(qs),time.time()-t0,(time.time()-t0)/max(1,len(qs))),flush=True)
