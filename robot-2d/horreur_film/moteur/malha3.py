# malha3.py : objetos de cenario refeitos a cada quadro (corda, pecas que se mexem), com contorno de espessura constante na tela
from kit import *
import pose3 as P3
def grade(V,nx,ny,fecha=False,vira=False):
    """V (ny,nx,3) -> faces"""
    F=[]
    for j in range(ny-1):
        for i in range(nx if fecha else nx-1): a,b,c,d=j*nx+i,j*nx+(i+1)%nx,(j+1)*nx+(i+1)%nx,(j+1)*nx+i; F.append((a,b,c,d) if not vira else (d,c,b,a))
    return np.array(F)
def esf(c,r,nx=20,ny=14,rot=None):
    a=np.linspace(0,2*np.pi,nx,endpoint=False); b=np.linspace(-np.pi/2+.02,np.pi/2-.02,ny); A,B=np.meshgrid(a,b); V=np.stack([np.cos(A)*np.cos(B),np.sin(A)*np.cos(B),np.sin(B)],-1)*np.array(r,float); V=V if rot is None else V@np.asarray(rot).T; return V+np.array(c,float),grade(V,nx,ny,True)
def torn(perf,nx=36,cen=(0,0,0),def_=None):
    p=np.array(perf,float); a=np.linspace(0,2*np.pi,nx,endpoint=False); V=np.stack([np.stack([r*np.cos(a),r*np.sin(a),np.full(nx,z)],-1) for r,z in p]); V=def_(V) if def_ else V; return V+np.array(cen,float),grade(V,nx,len(p),True)
def fita(pts,rs,n=8,fl=1.):
    """tubo por pontos com raio variavel (peca parada)"""
    P=np.array(pts,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; u=np.array([.3,.2,1.]); V=[]; a=np.linspace(0,2*np.pi,n,endpoint=False)
    for p,t,r in zip(P,T,rs): x=np.cross(t,u); x/=np.linalg.norm(x)+1e-9; y=np.cross(t,x); V.append(p+np.outer(np.cos(a)*r,x)+np.outer(np.sin(a)*r*fl,y))
    return np.array(V),grade(np.array(V),n,len(P),True)
def misc(cor,nome='pano3',rug=.72,esp=.25,met=0.,sss=0.):
    m=bpy.data.materials.new(nome); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=cor4(cor); b.inputs['Roughness'].default_value=rug; b.inputs['Specular IOR Level'].default_value=esp; b.inputs['Metallic'].default_value=met; m['ref']=1; return m
def mcontorno(cor='#2A1620'):
    if 'contorno3' in bpy.data.materials: return bpy.data.materials['contorno3']
    m=bpy.data.materials.new('contorno3'); m['ref']=1; m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=cor4(cor); t=n.new('ShaderNodeBsdfTransparent'); g=n.new('ShaderNodeNewGeometry'); lp=n.new('ShaderNodeLightPath'); s=n.new('ShaderNodeMath'); s.operation='SUBTRACT'; s.use_clamp=True; l.new(lp.outputs['Is Camera Ray'],s.inputs[0]); l.new(g.outputs['Backfacing'],s.inputs[1]); x=n.new('ShaderNodeMixShader'); l.new(s.outputs[0],x.inputs[0]); l.new(t.outputs[0],x.inputs[1]); l.new(e.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0]); return m
def mimg(nome,arq,cor=None,rug=.6,esp=.3,sss=0.):
    """imagem por cima de uma cor (rosto na cabeca, roupa no tronco)"""
    m=misc(cor or '#FFFFFF',nome,rug,esp); n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; t=n.new('ShaderNodeTexImage'); t.name='IMG'; t.extension='CLIP'; t.interpolation='Cubic'; t.image=bpy.data.images.load(arq,check_existing=False); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; l.new(t.outputs[1],x.inputs[0]); x.inputs[6].default_value=cor4(cor or '#FFFFFF'); l.new(t.outputs[0],x.inputs[7]); l.new(x.outputs[2],b.inputs['Base Color'])
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.05,.03,.03)
    return m
class Dina:
    """objeto de malha refeita por quadro: fn(q)->vertices. Guarda a velocidade para o borrao de movimento"""
    TODOS=[]
    def __init__(s,nome,F,mats,mi,fn,uv=None,liso=True,cont=0.,vis=None):
        s.fn=fn; s.vis=vis; V=fn(0 if not Dina.TODOS else Dina.TODOS[0].q0) if False else None; s.F=[tuple(int(i) for i in f) for f in F]; s.nome=nome; s.o=None; s.mats=mats; s.mi=mi; s.uv=uv; s.liso=liso; s.cont=cont; Dina.TODOS.append(s)
    def cria(s,V):
        if getattr(s,'grupos',None):
            for (i0,i1),ref in s.grupos(V):
                v=0.; 
                for f in s.F[i0:i1]: P=V[list(f)]-ref; v+=float(np.dot(P[0],np.cross(P[1]-P[0],P[2]-P[0])))
                if v<0: s.F[i0:i1]=[f[::-1] for f in s.F[i0:i1]]
        me=bpy.data.meshes.new(s.nome); me.from_pydata(V.tolist(),[],s.F); [me.materials.append(m) for m in s.mats]; me.polygons.foreach_set('material_index',np.asarray(s.mi,np.int32)); me.polygons.foreach_set('use_smooth',np.full(len(s.F),s.liso))
        if s.uv is not None: u=me.uv_layers.new(name='UVMap'); ix=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',ix); u.data.foreach_set('uv',np.asarray(s.uv,np.float32)[ix].ravel())
        me.attributes.new('velocity','FLOAT_VECTOR','POINT'); s.o=bpy.data.objects.new(s.nome,me); liga(s.o)
        if s.cont: me.materials.append(mcontorno()); d=s.o.modifiers.new('c','SOLIDIFY'); d.thickness=s.cont; d.offset=1; d.use_flip_normals=True; d.use_rim=False; d.material_offset=len(s.mats); d.use_quality_normals=False
    def vai(s,q):
        v=s.vis(q) if s.vis else True
        if v:
            V=s.fn(q); s.q=q
            if s.o is None: s.cria(V)
            W=s.fn(q+1) if not s.vis or s.vis(q+1) else V; me=s.o.data; me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.attributes['velocity'].data.foreach_set('vector',((W-V)*30).astype(np.float32).ravel()); me.update()
        if s.o: s.o.hide_render=not v; s.o.hide_viewport=not v
CAM=[None]
def quadro(q):
    for d in Dina.TODOS:
        d.vai(q)
        if d.o and d.cont and CAM[0]:
            C,f=CAM[0](q); n=len(d.o.data.vertices); c=np.empty(n*3,np.float32); d.o.data.vertices.foreach_get('co',c); z=np.linalg.norm(c.reshape(-1,3)[::7]-C,axis=1); z=float(np.percentile(z,20)); d.o.modifiers['c'].thickness=min(max(d.cont*z/f,.0035),.035)
