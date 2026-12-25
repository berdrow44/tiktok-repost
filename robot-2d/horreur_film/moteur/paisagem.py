# paisagem comum: planalto com beirada estratificada, mesas, serras no horizonte, plumas de fumaca, passaros
from kit import *
def nz(x,y,s): return noise.noise(Vector((x,y,s)))
def estrato(nome,tex,esc,neb=None,emi=0.0,rug=0.95): return mtex(nome,tex,esc,rug=rug,esp=0.03,neblina=neb,emi=emi)
def beirada(nome,pts,ztopo,prof,m,mt,sentido=1,passo=4.0,rug=5.0,degraus=((0,0),(0.08,0.02),(0.30,0.10),(0.55,0.30),(1.0,0.55)),larg=0.5,longe=2600,seed=1,uvx=1.0):
    """parede de canion por uma polilinha (x,y); o planalto fica do lado 'sentido' da linha; degraus (fracao da profundidade, recuo relativo para o vao)"""
    P=np.array(pts,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s=np.arange(0,L[-1],passo); X=np.c_[np.interp(s,L,P[:,0]),np.interp(s,L,P[:,1])]; T=np.gradient(X,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N=np.c_[-T[:,1],T[:,0]]*-sentido
    zs=[]; k=26; fr=np.linspace(0,1,k); rec=np.interp(fr,[d[0] for d in degraus],[d[1] for d in degraus]); V=[];U=[]
    for i,(p,n) in enumerate(zip(X,N)):
        a=rug*(nz(s[i]*0.022,0,seed)*1.6+0.7*nz(s[i]*0.085,2,seed)+0.35*nz(s[i]*0.25,4,seed))
        for j,f in enumerate(fr):
            c=rug*0.35*nz(s[i]*0.06,f*9,seed+5)+rug*0.16*nz(s[i]*0.2,f*22,seed+7); d=a+(c if j else 0)+rec[j]*prof*larg; q=p+n*d; V.append((q[0],q[1],ztopo-f*prof+(0.6*nz(s[i]*.05,0,seed+9) if not j else 0))); U.append((s[i]*uvx,-f*prof))
    V=np.array(V);U=np.array(U); F=np.array([(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(len(X)-1) for j in range(k-1)])
    if sentido<0: F=F[:,::-1]
    malha(nome,V,F,m,U[F].reshape(-1,2))
    # topo
    r=[0,6,20,60,180,600,longe]; VT=[]
    for i,(p,n) in enumerate(zip(X,N)):
        e=V[i*k]
        for j,d in enumerate(r): q=e[:2]-n*d; VT.append((q[0],q[1],e[2]+(0.5*nz(q[0]*.03,q[1]*.03,seed) if 0<j<5 else 0)))
    VT=np.array(VT); kk=len(r); F=np.array([(i*kk+j,(i+1)*kk+j,(i+1)*kk+j+1,i*kk+j+1) for i in range(len(X)-1) for j in range(kk-1)]); malha(nome+'_t',VT,F if sentido>0 else F[:,::-1],mt,VT[F][:,:,:2].reshape(-1,2),liso=True)
    return V
def mesa(p,r,h,m,seed=1,rx=1.0,ang=0.0,tal=0.22,n=72):
    """meseta: paredes em terracos, topo chato, tala na base"""
    pf=[(1.0+tal*2.2,0.0),(1.0+tal*1.2,0.10),(1.0+tal*.55,0.24),(1.0+tal*.42,0.27),(1.0+tal*.40,0.48),(1.0+tal*.22,0.52),(1.0+tal*.18,0.74),(1.0,0.78),(0.97,0.985),(0.93,1.0),(0.0,1.0)]; a=np.linspace(0,2*np.pi,n,endpoint=False); V=[];U=[]
    for j,(rr,z) in enumerate(pf):
        for i,t in enumerate(a):
            d=1+0.16*nz(math.cos(t)*1.6+seed*3.1,math.sin(t)*1.6,1)+0.07*nz(math.cos(t)*5,math.sin(t)*5,seed)+0.035*nz(math.cos(t)*14,math.sin(t)*14,seed+j*.4); x=rr*d*r*math.cos(t)*rx; y=rr*d*r*math.sin(t); ca,sa=math.cos(ang),math.sin(ang); V.append((p[0]+x*ca-y*sa,p[1]+x*sa+y*ca,p[2]+z*h)); U.append((t/(2*np.pi)*r*6.28,z*h))
    V=np.array(V);U=np.array(U);F=[];uv=[]
    for j in range(len(pf)-1):
        for i in range(n):
            i2=(i+1)%n; F.append((j*n+i,j*n+i2,(j+1)*n+i2,(j+1)*n+i)); w=6.28*r; uv+=[U[j*n+i],(U[j*n+i2][0]+(w if i2==0 else 0),U[j*n+i2][1]),(U[(j+1)*n+i2][0]+(w if i2==0 else 0),U[(j+1)*n+i2][1]),U[(j+1)*n+i]]
    return malha('mesa',V,np.array(F),m,uv)
def serra(cor,dist,h,yaw0,yaw1,seed=1,z=-3,c=(0,0),passo=0.6,cor_base=None):
    """silhueta de montanha azul em arco, emissiva"""
    V=[];C=[]; a1,b1=np.array(lin(cor)),np.array(lin(cor_base or cor))
    for yw in np.arange(yaw0,yaw1,passo):
        t=math.radians(yw); x,y=c[0]-math.sin(t)*dist,c[1]+math.cos(t)*dist; e=h*(0.30+0.70*max(0,0.35+1.5*nz(yw*0.055,0,seed))+0.16*nz(yw*0.22,3,seed)+0.05*nz(yw*.9,5,seed)); V+=[(x,y,z-dist*.02),(x,y,z+max(e,h*.06))]; C+=[b1,a1]
    F=np.array([(2*j,2*j+1,2*j+3,2*j+2) for j in range(len(V)//2-1)]); m=bpy.data.materials.new('serra'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission'); at=n.new('ShaderNodeAttribute'); at.attribute_name='cor'; l.new(at.outputs['Color'],e.inputs[0]); l.new(e.outputs[0],o.inputs[0]); ob=malha('serra',V,F,m,cor=np.array(C)); ob.visible_shadow=False; return ob
def moitas(P,t,seed=1,pal=('#4E7A62','#6C9A74','#3E6656')): return pedras('moitas',np.asarray(P,float),np.asarray(t,float),seed,1,pal=list(pal),ach=(0.5,0.8))
_sp={}
def mat_fumo(nome,claro='#FFFFFF',escuro='#A9A6C8',alfa=1.0,emi=0.75,tex='fumo',lado=0.0):
    m=bpy.data.materials.new(nome); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); mx=n.new('ShaderNodeMixShader'); tr=n.new('ShaderNodeBsdfTransparent'); em=n.new('ShaderNodeEmission'); t=n.new('ShaderNodeTexImage'); t.image=img(tex,False); c=n.new('ShaderNodeMix'); c.data_type='RGBA'; c.inputs[6].default_value=cor4(escuro); c.inputs[7].default_value=cor4(claro); sr=n.new('ShaderNodeSeparateColor'); l.new(t.outputs[0],sr.inputs[0]); l.new(sr.outputs[0],c.inputs[0]); l.new(c.outputs[2],em.inputs[0])
    if lado:
        ob=n.new('ShaderNodeObjectInfo'); s2=n.new('ShaderNodeSeparateColor'); l.new(ob.outputs['Color'],s2.inputs[0]); a1=n.new('ShaderNodeMath'); a1.operation='MULTIPLY_ADD'; l.new(sr.outputs[0],a1.inputs[0]); a1.inputs[1].default_value=1-lado*.55; a1.inputs[2].default_value=-lado*.22; a2=n.new('ShaderNodeMath'); a2.operation='MULTIPLY_ADD'; a2.use_clamp=True; l.new(s2.outputs[0],a2.inputs[0]); a2.inputs[1].default_value=lado; l.new(a1.outputs[0],a2.inputs[2]); l.new(a2.outputs[0],c.inputs[0]); em.inputs[1].default_value=1.0
    oi=n.new('ShaderNodeObjectInfo'); k=n.new('ShaderNodeMath'); k.operation='MULTIPLY'; l.new(t.outputs[1],k.inputs[0]); l.new(oi.outputs['Alpha'],k.inputs[1]); k2=n.new('ShaderNodeMath'); k2.operation='MULTIPLY'; k2.inputs[1].default_value=alfa; l.new(k.outputs[0],k2.inputs[0]); l.new(k2.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0])
    try: m.surface_render_method='BLENDED'; m.use_transparency_overlap=True
    except Exception: pass
    return m
def pluma(orig,q0,q1,m,vida=60,taxa=1.0,vel=(0,0,2.0),dv=0.35,r0=0.6,r1=4.0,seed=1,alfa=1.0,adianta=None,acomp=True,entra=0.08,sai=0.45,giro=0.012,parent=None,luz=None,freio=None):
    """baforadas em planos virados para a camera. orig(q)->(x,y,z). tempo em quadros; vel em m/s"""
    r=rng_(seed); adianta=vida if adianta is None else adianta; n=int((q1-q0+adianta)*taxa); cam=bpy.context.scene.camera; obs=[]
    V=[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)]
    for i in range(n):
        qn=q0-adianta+i/taxa; vd=vida*r.uniform(0.75,1.2); 
        if qn+vd<q0: continue
        k=int(r.integers(0,4)); u0,v0=(k%2)*0.5,(k//2)*0.5; fl=r.random()<.5; uv=[(u0,v0),(u0+.5,v0),(u0+.5,v0+.5),(u0,v0+.5)]; uv=[uv[1],uv[0],uv[3],uv[2]] if fl else uv
        o=malha('fumo',V,[(0,1,2,3)],m,uv); o.visible_shadow=False; o.rotation_mode='QUATERNION'; v=np.array(vel)*r.uniform(0.8,1.2)+r.normal(0,dv,3); p0=np.array(orig(max(qn,q0-adianta)),float); an=r.uniform(0,6.28); gi=r.normal(0,giro); esc=r.uniform(0.8,1.25)
        a=max(q0,int(math.floor(qn))); b=min(q1,int(math.ceil(qn+vd)))
        for q in range(a,b+1):
            t=min(max((q-qn)/vd,0),1); s=(q-qn)/30; p=p0+v*s*(1-0.28*t)+(np.array(freio[0])*(1-math.exp(-max(q-qn,0)/freio[1])) if freio else 0); L=1.0 if luz is None else float(np.clip(.5+.5*np.tanh(1.5*np.dot((v-np.array(vel))*s,luz)/max(r0+(r1-r0)*t,.3)*1.6+.25*(t-.5)),0,1)); e=(r0+(r1-r0)*(1-(1-t)**2))*esc; al=alfa*min(t/entra,1)*min((1-t)/sai,1); obs.append((o,q,p,e,an+gi*(q-qn),max(al,0),L))
        o['ini'],o['fim']=a,b
    PL.append(obs); return obs
PL=[]
def rng_(s): return np.random.default_rng(s)
def assenta(scene):
    """chamado a cada quadro: posiciona as baforadas do quadro"""
    q=scene.frame_current; cam=scene.camera; cq=cam.matrix_world.to_quaternion()
    for o in _todos: o.hide_render=True
    for o,p,e,an,al,L in _porq.get(q,[]): o.hide_render=False; o.location=p; o.scale=(e,e,e); o.rotation_quaternion=cq@Quaternion((0,0,1),an); o.color=(L,L,L,al)
_porq={};_todos=[]
def fecha_plumas():
    s=set()
    for obs in PL:
        for o,q,p,e,an,al,L in obs:
            _porq.setdefault(q,[]).append((o,p,e,an,al,L)); s.add(o)
    _todos.extend(s)
def passaros(P,cor='#1C1A2C',env=1.2,seed=1,esc=1.0):
    """silhuetas batendo asa (via assenta2)"""
    m=mat('passaro',cor,1,esp=0); r=rng_(seed); out=[]
    for i,(p,v) in enumerate(P):
        o=malha('pas',[(-env,0,0.0),(-env*.45,0,.22),(0,-.12,0),(env*.45,0,.22),(env,0,0),(0,.12,0)],[(0,1,5),(1,2,5),(2,3,5),(3,4,5)],m); o.visible_shadow=False; o.scale=(esc,)*3; out.append((o,np.array(p,float),np.array(v,float),r.uniform(0,6),r.uniform(.3,.5)))
    return out
from camadas import camadas
CAM={'rocha_fogo':(21,42),'rocha_longe':(21,42),'rocha_noite':(22,42),'noite_longe':(22,42),'rocha_roxa':(23,42),'roxa_longe':(23,42),'rocha_rosa':(24,30),'rocha_sol':(26,42),'rocha_fio':(27,54),'rocha_c4a':(27,54),'rocha_c4b':(27,54),'rocha_viva':(27,54)}
def penhasco(nome,pts,ztopo,prof,m,mt,vao,cam=None,alt=18.0,passo=2.0,relevo=1.1,rug=2.2,perfil=((0,0),(1,.15)),seed=1,longe=1500,topo=True,lasca=.35,uvw=None,ondz=0.0,blocos=0.0,rampa=None):
    """parede em camadas: cada estrato da textura vira um degrau 3D. vao=(x,y): para que lado fica o abismo. alt=altura em m de um ladrilho da textura; perfil (fracao, avanco em m para o vao)"""
    cam=cam or CAM.get(m.get('tex'),(21,42)); P=np.array(pts,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s=np.arange(0,L[-1]+passo*.5,passo); X=np.c_[np.interp(s,L,P[:,0]),np.interp(s,L,P[:,1])]; T=np.gradient(X,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N=np.c_[-T[:,1],T[:,0]]
    if (N[0]*np.array(vao)).sum()<0: N=-N; vira=True
    else: vira=False
    C=camadas(*cam); lin_=[]; k=0; z=0.0
    while z<prof:
        for a,b,t,r in C:
            za,zb=(k+a)*alt,(k+b)*alt
            if za>=prof: break
            lin_+=[(za,r,k+a,1),(min(zb,prof),r,min(k+b,prof/alt),0)]
        k+=1; z=k*alt
    J=len(lin_); fr=np.array([l[0]/prof for l in lin_]); pf=np.interp(fr,[p[0] for p in perfil],[p[1] for p in perfil]); rr=np.array([l[1] for l in lin_]); vv=np.array([l[2] for l in lin_]); zz=np.array([l[0] for l in lin_]); n_=len(X); V=np.zeros((n_,J,3)); uvw=uvw or alt*2
    nl=np.random.default_rng(seed).uniform(0,50,J//2+1)
    for i in range(n_):
        a=rug*(nz(s[i]*0.020,0,seed)*1.6+0.75*nz(s[i]*0.075,2,seed)); bl=blocos*(round(3*nz(s[i]*.11,7,seed))/3) if blocos else 0
        c=np.array([nz(s[i]*0.13,nl[j]*1.0,seed+5)*.8+nz(s[i]*0.45,nl[j]*1.7,seed+6)*.5 for j in range(J//2)]); c=np.repeat(c,2)[:J]; d=a+bl+pf+rr*relevo+c*relevo*lasca; V[i,:,0]=X[i,0]+N[i,0]*d; V[i,:,1]=X[i,1]+N[i,1]*d; V[i,:,2]=ztopo-zz+(ondz*nz(s[i]*.03,1,seed+8) if ondz else 0)+(np.interp(s[i],[p[0] for p in rampa[0]],[p[1] for p in rampa[0]])*np.exp(-zz/rampa[1]) if rampa else 0)
    U=np.zeros((n_,J,2)); U[...,0]=s[:,None]/uvw; U[...,1]=-vv[None]; I=np.arange(n_*J).reshape(n_,J); F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
    if vira: F=F[:,::-1]
    V=V.reshape(-1,3); U=U.reshape(-1,2); o=malha(nome,V,F[:,::-1],m,U[F[:,::-1]].reshape(-1,2))
    if topo:
        r=sorted({v for v in (0,4,14,45,140,500,longe) if v<=longe}); E=V.reshape(n_,J,3)[:,0]; VT=np.zeros((n_,len(r),3))
        for j,d in enumerate(r): VT[:,j,:2]=E[:,:2]-N*d; VT[:,j,2]=E[:,2]+[(.5*nz(q[0]*.03,q[1]*.03,seed) if 0<j<3 else 0) for q in VT[:,j]]
        I=np.arange(n_*len(r)).reshape(n_,len(r)); F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); F=F if vira else F[:,::-1]; VT=VT.reshape(-1,3); malha(nome+'_t',VT,F,mt,VT[F][:,:,:2].reshape(-1,2),liso=True)
    return V.reshape(n_,J,3)
