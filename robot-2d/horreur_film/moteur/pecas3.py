# pecas3.py : objetos que importam na historia. Maiores, com cor propria (que nao aparece no fundo) e contorno, e que se mexem de verdade.
from malha3 import *
import natureza as N
def tinta3(cor,nome,rug=.4,met=.0,esp=.55): 
    k='h3_'+nome
    return bpy.data.materials.get(k) or misc(cor,k,rug,esp,met)
def contorna(o,px=4.2,em=()):
    """contorno em objeto parado ou com chaves (espessura acompanha a camera)"""
    d=o.modifiers.new('c','SOLIDIFY'); d.thickness=.01; d.offset=1; d.use_flip_normals=True; d.use_rim=False; d.material_offset=len(o.data.materials); o.data.materials.append(mcontorno()); CONT.append((o,px)); return o
CONT=[]
def acerta(q):
    if not CAM[0]: return
    C,f=CAM[0](q); 
    for o,px in CONT: b=o.matrix_world@(sum((Vector(c) for c in o.bound_box),Vector())/8); z=max((b-Vector(C)).length-max(o.dimensions)*.35,.3); o.modifiers['c'].thickness=min(max(px*z/f,.003),.05)
def corda(nome,pts,r=.055,cor=('#F2B63A','#C98A22'),n=15,volta=.22,vis=None,px=4.2,np_=None):
    """corda de tres pernas torcidas. pts(q)->(k,3)"""
    P0=pts.k; F=grade(np.zeros((P0,n,3)),n,P0,True); a=np.linspace(0,2*np.pi,n,endpoint=False)
    def fn(q):
        P=np.asarray(pts(q),float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.array([0,1.,0]) if abs(T[0][1])<.8 else np.array([1.,0,0]); V=[]; x=np.cross(T[0],u)
        for p,t,l in zip(P,T,s): x=x-t*np.dot(x,t); x/=np.linalg.norm(x)+1e-9; y=np.cross(t,x); R=r*(1+.17*np.cos(3*(a-l/volta*2.1))); V.append(p+np.outer(np.cos(a)*R,x)+np.outer(np.sin(a)*R,y))
        return np.concatenate(V)
    m=tinta3(cor[0],'corda'+cor[0],.75,0,.2); return Dina(nome,F,[m],[0]*len(F),fn,None,True,px,vis)
def pontos(k):
    def d(f): f.k=k; return f
    return d
def rigido(nome,partes,mats,mf,px=4.2,vis=None):
    """peca rigida: partes=[(V,F,mat)], mf(q)->(R 3x3, p)"""
    V=[];F=[];mi=[];n=0
    for v,f,m in partes: v=np.asarray(v,float).reshape(-1,3); V.append(v); F+=[tuple(int(i)+n for i in g) for g in f]; mi+=[m]*len(f); n+=len(v)
    B_=np.concatenate(V); sizes=[(len(np.asarray(v).reshape(-1,3)),len(f)) for v,f,_ in partes]
    def fn(q): R,p=mf(q); return B_@np.asarray(R).T+np.asarray(p,float)
    d=Dina(nome,F,mats,mi,fn,None,False,px,vis)
    def grupos(W):
        r=[];a=b=0
        for nv,nf in sizes: r.append(((b,b+nf),W[a:a+nv].mean(0))); a+=nv; b+=nf
        return r
    d.grupos=grupos; return d
def cx(d,c=(0,0,0),ch=.12):
    """caixa chanfrada como malha"""
    x,y,z=[a/2 for a in d]; k=min(d)*ch; V=[];F=[]
    for zz,e in ((-z,k),(-z+k,0),(z-k,0),(z,k)): V+=[(sx*(x-e-(k if t else 0)),sy*(y-e-(0 if t else k)),zz) for sx,sy,t in ((-1,-1,0),(-1,-1,1),(1,-1,1),(1,-1,0),(1,1,0),(1,1,1),(-1,1,1),(-1,1,0))]
    for j in range(3): F+=[(j*8+i,j*8+(i+1)%8,j*8+8+(i+1)%8,j*8+8+i) for i in range(8)]
    F+=[tuple(range(8))[::-1],tuple(range(24,32))]; return np.array(V)+np.array(c,float),F
def prisma(P,e,c=(0,0,0)):
    """contorno P (x,z) com espessura e em y"""
    n=len(P); V=[(x,y,z) for y in (-e/2,e/2) for x,z in P]; return np.array(V,float)+np.array(c,float),[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]
def tela(nome,arqs,qd,P,L,mat_rug=.6,moldura=None):
    """quadro pintado que muda no tempo: qd(q)->indice em arqs. P centro, L (largura, altura), virado para -Y"""
    m=mimg('t_'+nome,arqs[0],'#FFFFFF',mat_rug); o=malha(nome,[(-L[0]/2,0,-L[1]/2),(L[0]/2,0,-L[1]/2),(L[0]/2,0,L[1]/2),(-L[0]/2,0,L[1]/2)],[(0,1,2,3)],m,[(0,0),(1,0),(1,1),(0,1)]); o.location=P; im=[bpy.data.images.load(a,check_existing=True) for a in arqs]; n=m.node_tree.nodes['IMG']; EXTRA.append(lambda q:setattr(n,'image',im[int(np.clip(qd(q),0,len(im)-1))])); return o
EXTRA=[]

def letreiro(txt,P,larg,cor='#FFE9A8',rot=(math.pi/2,0,0),alt=None,esp=.035,pai=None,px=3.6,gordo=.012):
    """letra de verdade, com espessura, luz e contorno"""
    f=bpy.data.fonts.load(__import__('fontes').letreiro(),check_existing=True); c=bpy.data.curves.new('letra','FONT'); c.body=txt; c.font=f; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=esp; c.offset=gordo; c.bevel_depth=.006; c.size=1; o=bpy.data.objects.new('letra',c); liga(o,pai); bpy.context.view_layer.update(); k=min(larg/o.dimensions.x,(alt or 9)/o.dimensions.y); me=bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); o=bpy.data.objects.new('letra',me); liga(o,pai); me.materials.clear(); me.materials.append(tinta3(cor,'letra'+cor,.4,0,.5)); o.location=P; o.rotation_euler=rot; o.scale=(k,k,1); contorna(o,px); return o
