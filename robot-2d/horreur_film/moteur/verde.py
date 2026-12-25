# verde.py : planta de verdade. Folhas soltas, capim em laminas, trigo com espiga; tudo balanca com o vento (onda que atravessa a cena)
from kit import *
def rg(s): return np.random.default_rng(s)
VENTO=[True]; _VE=[]   # quem balanca
def mfolha(nome,trans=.40,rug=.6):
    """folha: metade da luz atravessa (contraluz acende a copa)"""
    if nome in bpy.data.materials: return bpy.data.materials[nome]
    m=bpy.data.materials.new(nome); m.use_nodes=True; m['ref']=1; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; o=n['Material Output']; a=n.new('ShaderNodeAttribute'); a.attribute_name='cor'; l.new(a.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rug; b.inputs['Specular IOR Level'].default_value=.35
    t=n.new('ShaderNodeBsdfTranslucent'); h=n.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value=.485; h.inputs['Saturation'].default_value=1.15; h.inputs['Value'].default_value=1.35; l.new(a.outputs['Color'],h.inputs['Color']); l.new(h.outputs[0],t.inputs[0]); x=n.new('ShaderNodeMixShader'); x.inputs[0].default_value=trans; l.new(b.outputs[0],x.inputs[1]); l.new(t.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0]); return m
def vento(o,V,forca,raiz=0.,k=.55,w=2.3,dirv=(1,.25),alt=1.):
    """onda viajante com duas formas: desloc = A(z).[sen(kx).cos(wt) - cos(kx).sen(wt)]"""
    if not VENTO[0]: return o
    z=np.clip(V[:,2]-raiz,0,None)/alt; A=forca*np.minimum(z,1.6)**1.6; f=k*(V[:,0]*.9+V[:,1]*.45); r=np.sin(V[:,0]*13.7+V[:,1]*7.3)*.5; o.shape_key_add(name='b')
    for nm,g in (('s',np.sin(f+r)),('c',np.cos(f+r))):
        s=o.shape_key_add(name=nm); U=V.astype(np.float32).copy(); U[:,0]+=A*g*dirv[0]; U[:,1]+=A*g*dirv[1]; U[:,2]-=A*A*.35; s.data.foreach_set('co',U.ravel()); s.slider_min=-1
    try: o.cycles.use_deform_motion=False
    except Exception: pass
    _VE.append((o,w)); return o
def fixa_cor(o,n=16):
    """cor da planta vira material fixo (n tons). Malha que balanca e recarregada a cada quadro e a placa de video, com pouca memoria, perdia o atributo 'cor': saia preta"""
    me=o.data; at=me.color_attributes.get('cor')
    if at is None or at.domain!='POINT' or not me.materials or me.materials[0] is None: return
    m0=me.materials[0]; ats=[x for x in m0.node_tree.nodes if x.type=='ATTRIBUTE' and x.attribute_name=='cor']
    if not ats or len(me.materials)>1: return
    c=np.empty(len(me.vertices)*4,np.float32); at.data.foreach_get('color',c); c=c.reshape(-1,4)[:,:3]; nl=len(me.loops); lv=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',lv); nf=len(me.polygons); st=np.empty(nf,np.int32); me.polygons.foreach_get('loop_start',st); tt=np.empty(nf,np.int32); me.polygons.foreach_get('loop_total',tt)
    F=np.add.reduceat(c[lv],st,axis=0)/tt[:,None]; r=np.random.default_rng(1); am=F[r.integers(0,nf,min(nf,6000))]; K=am[np.argsort(am.sum(1))[np.linspace(0,len(am)-1,n).astype(int)]].copy()
    for _ in range(12):
        d=((am[:,None]-K[None])**2).sum(2).argmin(1)
        for k in range(n):
            if (d==k).any(): K[k]=am[d==k].mean(0)
    ix=np.concatenate([((F[i:i+50000,None]-K[None])**2).sum(2).argmin(1) for i in range(0,nf,50000)]).astype(np.int32); me.materials.clear()
    for k in range(n):
        m=m0.copy(); m.name=f'{m0.name}_t{k}'; g=m.node_tree
        for x in [x for x in g.nodes if x.type=='ATTRIBUTE' and x.attribute_name=='cor']:
            y=g.nodes.new('ShaderNodeRGB'); y.outputs[0].default_value=(*[float(v) for v in K[k]],1)
            for l in list(x.outputs['Color'].links): g.links.new(y.outputs[0],l.to_socket)
            g.nodes.remove(x)
        me.materials.append(m)
    me.polygons.foreach_set('material_index',ix); me.update()
def anima(q0,q1):
    """grava o balanco nos quadros do clipe"""
    [fixa_cor(o) for o,_ in _VE]
    for o,w in _VE:
        kb=o.data.shape_keys.key_blocks
        for q in range(q0-1,q1+2):
            t=q/30.; raj=.72+.28*math.sin(t*.63+1.1); kb['s'].value=math.cos(w*t)*raj+.25; kb['c'].value=-math.sin(w*t)*raj; kb['s'].keyframe_insert('value',frame=q); kb['c'].keyframe_insert('value',frame=q)
        reta(o.data.shape_keys)
def folhas(nome,C,N,tam,cor,mt,larg=.42,dobra=.22,seed=0,bal=None):
    """uma malha com todas as folhas: centro C, normal N, tamanho, cor (n,3)"""
    r=rg(seed); n=len(C); N=N/(np.linalg.norm(N,axis=1)[:,None]+1e-9); t=r.normal(size=(n,3)); t-=N*(t*N).sum(1)[:,None]; t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; b=np.cross(N,t); L=tam[:,None]; P=[(-.5,0,0),(-.12,-larg*.5,dobra),(-.12,larg*.5,dobra),(.26,-larg*.36,dobra*.6),(.26,larg*.36,dobra*.6),(.55,0,-.10),(-.12,0,0),(.26,0,-.02)]
    V=np.stack([C+L*(t*u+b*v+N*w) for u,v,w in P],1); I=np.arange(n)[:,None]*8; F=np.concatenate([I+list(f) for f in ((0,1,6),(0,6,2),(1,3,7),(1,7,6),(6,7,4),(6,4,2),(3,5,7),(7,5,4))]); K=np.repeat(cor,8,0).reshape(n,8,3)*np.array([.8,1,1,1.04,1.04,1.1,.78,.82])[None,:,None]; V=V.reshape(-1,3); o=malha(nome,V,F,mt,cor=K.reshape(-1,3),liso=True); return o,V
def copa(E_,R_,s,seed,pal,dens=1.,tam=.15,mt=None,forca=.07,base=0.,alt=4.):
    """E_: centros dos tufos, R_: raios. folhas na casca e por dentro, claras em cima e escuras no miolo"""
    r=rg(seed+77); C=[];N=[];K=[];pc=np.array([lin(c) for c in pal]); z0,z1=E_[:,2].min(),E_[:,2].max()+.4*s
    for e,ra in zip(E_,R_):
        n=int(170*dens*(ra/(.5*s))**2)+12; d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d[:,2]=np.where(d[:,2]<-.25,-d[:,2]*.6,d[:,2]); rr=ra*r.uniform(.45,1.08,n)**.6; p=e+d*rr[:,None]*[1.15,1.1,.62]; C.append(p); N.append(d*.8+r.normal(size=(n,3))*.45+[0,0,.45]); q=.42+.34*(rr/ra)**2*np.clip(d[:,2]+.5,0,1.3)+.38*np.clip((p[:,2]-z0)/(z1-z0),0,1); K.append(pc[r.integers(0,len(pal),n)]*(q*r.uniform(.82,1.18,n))[:,None])
    C=np.concatenate(C); o,V=folhas('copa_f',C,np.concatenate(N),tam*s*r.uniform(.7,1.25,len(C)),np.concatenate(K),mt or mfolha('folha_c'),seed=seed); return vento(o,V,forca*s,base,.8,2.0,alt=alt*s)
def arvore(p,s=1.,seed=0,pal=('#5E7E3C','#7A9A48','#4A6A34','#96AE58','#B0B45E'),tr='#D8C6B4',dens=1.,tam=.15):
    """eucalipto: tronco torto de casca clara, galhos que afinam, copa em nuvens de folhas"""
    r=rg(seed); p=np.array(p,float); mt=bpy.data.materials.get('casca4') or mcasca(tr); alt=3.1*s; topo=p+[r.uniform(-.6,.6)*s,r.uniform(-.3,.3)*s,alt]; f0=r.uniform(0,6); ax=lambda t:p+(topo-p)*t+np.array([math.sin(t*3.6+f0)*.22*s*t**.6,math.cos(t*2.8+f0)*.12*s*t,0]); pts=[ax(t) for t in np.linspace(0,1,16)]; galho([pts[0]-[0,0,.15]]+pts,[.30*s]+[(.21*(1-.66*t)+.10*math.exp(-t*16))*s for t in np.linspace(0,1,16)],mt,14,seed); E_=[];R_=[]
    for k in range(6):
        a=k*1.10+r.uniform(0,.7); h=pts[7+(k*3)%8]; e=h+np.array([math.cos(a)*1.35*s,math.sin(a)*1.05*s,(.80+.45*r.random())*s]); m=(h+e)/2+np.array([0,0,-.10*s]); g=[h,h*.65+m*.35,m,m*.4+e*.6+[0,0,.06*s],e]; galho(g,[.075*s,.062*s,.050*s,.036*s,.018*s],mt,8,seed+k)
        for j in range(3): b=e+np.array([r.normal(0,.42),r.normal(0,.36),r.uniform(.02,.30)])*s; galho([g[3],(g[3]+b)/2+[0,0,.05*s],b],[.022*s,.014*s,.006*s],mt,5,seed+k*7+j); E_.append(b); R_.append(r.uniform(.40,.62)*s)
        E_.append(e+[0,0,.12*s]); R_.append(.55*s)
    d=float(np.hypot(p[0],p[1])); return copa(np.array(E_),np.array(R_),s,seed,pal,dens*(1. if d<24 else .6 if d<45 else .4),tam*(1. if d<24 else 1.3 if d<45 else 1.6),base=p[2]+1.2*s)
def galho(pts,rs,mt,n=10,seed=0):
    """tubo que afina, com casca enrugada na malha"""
    P=np.array(pts,float); m=len(P)
    if m<8: u=np.linspace(0,m-1,m*3); P2=np.stack([np.interp(u,range(m),P[:,i]) for i in range(3)],1); P2[1:-1]=(P2[:-2]+P2[1:-1]*2+P2[2:])/4; rs=np.interp(u,range(m),rs); P=P2; m=len(P)
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; ref=np.array([.3,1,.1]); A=np.cross(T,ref); A/=np.linalg.norm(A,axis=1)[:,None]; B=np.cross(T,A); a=np.linspace(0,2*np.pi,n,endpoint=False); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; V=[]
    for i in range(m): k=1+.07*np.sin(a*3+seed+i*.5)+.05*np.sin(a*5+i*.9); V.append(P[i]+(np.outer(np.cos(a)*k,A[i])+np.outer(np.sin(a)*k,B[i]))*rs[i])
    F=[];uv=[]
    for i in range(m-1):
        for j in range(n): j2=(j+1)%n; F.append((i*n+j,i*n+j2,(i+1)*n+j2,(i+1)*n+j)); uv+=[(j/n,L[i]),((j+1)/n,L[i]),((j+1)/n,L[i+1]),(j/n,L[i+1])]
    return malha('galho',np.concatenate(V),np.array(F),mt,uv,liso=True)
def mcasca(tr): m=mtex('casca4','casca',(1,.35),alt='casca',fb=.6,rug=.9,tinta=tr,cor_mul=1.15); return m
def capim(P,h,seed=0,pal=('#C9A650','#A8964A','#DCC070','#8A9450'),n=(12,22),larg=.012,forca=.05,seco=.5):
    """tufos: laminas curvas que saem de um ponto. P (m,3), h (m,) altura"""
    r=rg(seed); m=len(P); nb=r.integers(n[0],n[1],m); I=np.repeat(np.arange(m),nb); N=len(I); a=r.uniform(0,6.28,N); u=np.stack([np.cos(a),np.sin(a),0*a],1); la=np.stack([-np.sin(a),np.cos(a),0*a],1); hh=h[I]*r.uniform(.45,1.15,N); ab=r.uniform(.15,.95,N)*hh*.75; b=P[I]+u*(r.uniform(0,.16,N)*h[I])[:,None]; w=larg*(.7+.6*r.random(N))*np.clip(h[I]/.18,.6,2.2); V=[]
    for t,k in ((0,1.),(.34,.92),(.68,.62)): c=b+u*(ab*t**1.7)[:,None]+np.array([0,0,1.])*(hh*(t*1.25-.30*t*t))[:,None]; V+=[c-la*(w*k)[:,None],c+la*(w*k)[:,None]]
    V.append(b+u*ab[:,None]+np.array([0,0,1.])*(hh*.94)[:,None]); V=np.stack(V,1); i=np.arange(N)[:,None]*7; F=np.concatenate([i+[0,1,3],i+[0,3,2],i+[2,3,5],i+[2,5,4],i+[4,5,6]]); pc=np.array([lin(c) for c in pal]); K=pc[r.integers(0,len(pal),m)][I]*r.uniform(.75,1.2,(N,1)); K=K[:,None,:]*np.array([.42,.42,.85,.85,1.05,1.05,1.25])[None,:,None]; V=V.reshape(-1,3); o=malha('capim',V,F,mfolha('capim_m',.35,.7),cor=K.reshape(-1,3),liso=True); return vento(o,V,forca,0,1.1,2.8,alt=.35)
def trigo(area,n,seed=1,h=(.80,1.10),buraco=None,cor=('#8A5A1E','#D99A32','#FFD873'),perto=9.):
    """perto: haste, folha, espiga de graos e barba. longe: haste simples. o vento passa em ondas"""
    r=rg(seed); x=r.uniform(area[0],area[1],n); y=r.uniform(area[2]**.5 if area[2]>0 else 0,area[3]**.5,n)**2 if area[2]>0 else r.uniform(area[2],area[3],n)
    if buraco is not None: k=~buraco(x,y); x,y=x[k],y[k]
    p=(np.abs(y)<perto)&(np.abs(x)<9); c0,c1,c2=[np.array(lin(c)) for c in cor]; mt=mfolha('trigo_m',.30,.65); O=[]
    for lado,q in ((0,p),(1,~p)):
        X,Y=x[q],y[q]; m=len(X)
        if not m: continue
        H_=r.uniform(*h,m); dx=r.normal(.07,.07,m); dy=r.normal(0,.05,m); a=r.uniform(0,3.14,m); u=np.stack([np.cos(a),np.sin(a),0*a],1); u2=np.stack([-np.sin(a),np.cos(a),0*a],1); b=np.stack([X,Y,0*X],1); ee=.17 if lado==0 else .24; top=b+np.stack([dx,dy,H_],1); ini=b+np.stack([dx*.55,dy*.55,H_*(1-ee)],1); ax=top-ini; w=.0045+.0007*np.maximum(np.abs(Y),0); tom=r.uniform(.80,1.15,m)[:,None]; V=[];K=[];F=[]; nv=0
        def fita(A,B,l0,l1,ld,k0,k1):
            nonlocal nv
            V.extend([A-ld*l0,A+ld*l0,B+ld*l1,B-ld*l1]); K.extend([k0*tom]*2+[k1*tom]*2); F.extend([(nv,nv+1,nv+2),(nv,nv+2,nv+3)]); nv+=4
        W=w[:,None]; fita(b,(b+ini)/2+u*.01,W,W*.9,u,c0*.45*np.ones((m,3)),c1*.8*np.ones((m,3))); fita((b+ini)/2+u*.01,ini,W*.9,W*.7,u,c1*.8*np.ones((m,3)),c1*np.ones((m,3)))
        if lado==0:   # folha dobrada + espiga em 5 aneis de graos + barba
            f0=b+(ini-b)*.45; f1=f0+u2*.13+[0,0,.10]; f2=f0+u2*.26+[0,0,-.02]; fita(f0,f1,W*1.2,W*2.6,u,c1*.75*np.ones((m,3)),c1*np.ones((m,3))); fita(f1,f2,W*2.6,W*.2,u,c1*np.ones((m,3)),c2*np.ones((m,3)))
            for j in range(5):
                g=ini+ax*(j/5.); g2=ini+ax*((j+1.35)/5.)
                for ld in (u,u2):
                    for sg in (-1,1): e=g+ax*.13+ld*sg*W*(3.6-.35*j); nk=np.ones((m,3)); V.extend([g,e,g2,g+ax*.12]); K.extend([c1*.62*nk*tom,c2*nk*tom,c2*1.12*nk*tom,c1*.85*nk*tom]); F.extend([(nv,nv+1,nv+2),(nv,nv+2,nv+3)]); nv+=4
                for sg,ld in ((1,u),(-1,u2)): fita(g+ax*.2,g+ax*.62+ld*sg*W*6.5+[0,0,.035],W*.22,W*.05,u2,c2*np.ones((m,3)),c2*1.2*np.ones((m,3)))
        else: fita(ini,ini+ax*.45,W*.8,W*2.8,u,c1*np.ones((m,3)),c2*np.ones((m,3))); fita(ini+ax*.45,top,W*2.8,W*.2,u,c2*np.ones((m,3)),c2*1.1*np.ones((m,3)))
        VV=np.stack(V,1); KK=np.stack([np.broadcast_to(k,(m,3)) for k in K],1); I=np.arange(m)[:,None]*nv; FF=np.concatenate([I+list(f) for f in F]); VV=VV.reshape(-1,3); o=malha('trigo',VV,FF,mt,cor=KK.reshape(-1,3)); O.append(vento(o,VV,.11,0,.75,2.6,alt=.95))
    return O
