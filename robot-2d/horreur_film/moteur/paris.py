# paris.py : Paris de 1901: torre, predios, dirigivel, hotel, multidao de telhados
import os
from kit import *; import paisagem as L, natureza as N
def rg(s): return np.random.default_rng(s)
_T={}
def ferro(): return mat('ferro_t','#A8623E',rug=.7,esp=.25)
def viga(V,F,a,b,w):
    """barra quadrada de a ate b"""
    a,b=np.array(a,float),np.array(b,float); d=b-a; n=np.linalg.norm(d); d/=n+1e-9; u=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]); u/=np.linalg.norm(u); v=np.cross(d,u); k=len(V)*1; i0=sum(len(x) for x in V)
    V.append(np.array([p+s*u*w/2+t*v*w/2 for p in (a,b) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))])); F.append(np.array([(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,3,2,1),(4,5,6,7)])+i0)
def torre(p=(0,0,0),s=1.,det=1):
    """Torre Eiffel em treliça, 300 m * s"""
    V,F=[],[]; Z=[0,14,28,42,57,72,86,100,115,135,155,175,195,215,235,255,276]; meia=lambda z:62.5*math.exp(-z/64.)+2.2*(1-z/300.)+1.2 if z<115 else 62.5*math.exp(-115/64.)*math.exp(-(z-115)/88.)+3.0; larg=lambda z:max(1.5,25*(1-z/125.)*.5+1.6) if z<115 else 0
    for i in range(len(Z)-1):
        z0,z1=Z[i],Z[i+1]; h0,h1=meia(z0),meia(z1)
        if z1<=115:
            l0,l1=larg(z0)*1.0,larg(z1)*1.0
            for sx in (-1,1):
                for sy in (-1,1):
                    q0=[(sx*(h0-a*l0*2),sy*(h0-b*l0*2),z0) for a,b in ((0,0),(1,0),(1,1),(0,1))]; q1=[(sx*(h1-a*l1*2),sy*(h1-b*l1*2),z1) for a,b in ((0,0),(1,0),(1,1),(0,1))]
                    for k in range(4): k2=(k+1)%4; viga(V,F,q0[k],q1[k],1.7); viga(V,F,q0[k],q1[k2],.75); viga(V,F,q0[k2],q1[k],.75); viga(V,F,q1[k],q1[k2],.9)
        else:
            q0=[(a*h0,b*h0,z0) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]; q1=[(a*h1,b*h1,z1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
            for k in range(4): k2=(k+1)%4; viga(V,F,q0[k],q1[k],1.5); viga(V,F,q0[k],q1[k2],.7); viga(V,F,q0[k2],q1[k],.7); viga(V,F,q1[k],q1[k2],.8)
    for sg in (-1,1):   # arcos da base
        for eixo in (0,1):
            A=[]; B=[]
            for t in np.linspace(0,math.pi,17): x=math.cos(t)*36; z=9+math.sin(t)*36; y=sg*(meia(z)-1); A.append((x,y,z) if eixo==0 else (y,x,z)); z2=9+math.sin(t)*40; x2=math.cos(t)*40; y2=sg*(meia(min(z2,56))-1); B.append((x2,y2,z2) if eixo==0 else (y2,x2,z2))
            for i in range(16): viga(V,F,A[i],A[i+1],1.3); viga(V,F,B[i],B[i+1],1.3); viga(V,F,A[i],B[i+1],.6); viga(V,F,B[i],A[i+1],.6)
    o=malha('torre',np.concatenate(V)*s,np.concatenate(F),ferro()); o.location=p; v=o
    for z,h,e in ((57,35,5),(115,20,4.5),(276,8.5,4)): caixa('plat',(2*h*s,2*h*s,e*s),(p[0],p[1],p[2]+(z+e/2)*s),mat('ferro2','#8E4E34',rug=.7),bis=.6*s); caixa('beira',(2*h*s+2*s,2*h*s+2*s,1.1*s),(p[0],p[1],p[2]+(z+e)*s),mat('ferro3','#C88A5A',rug=.6),bis=.2*s)
    caixa('topo',(9*s,9*s,8*s),(p[0],p[1],p[2]+285*s),mat('ferro2','#8E4E34',rug=.7),bis=.5*s); torno('cup',[(5*s,0),(4.6*s,2*s),(3*s,5*s),(.8*s,7*s),(.5*s,22*s),(.01,24*s)],(p[0],p[1],p[2]+289*s),mat('ferro3','#C88A5A',rug=.6),n=16)
    if det:
        for sx in (-1,1):
            for sy in (-1,1): caixa('sapata',(30*s,30*s,8*s),(p[0]+sx*49*s,p[1]+sy*49*s,p[2]+2*s),mtex('sap','marmore',(.05,.05),tinta='#E8D0B0'),bis=1.*s)
def predio(p,w,d,h,rot=0,k=1,lod=0):
    """bloco haussmann com mansarda, chamines e lucarnas"""
    v=vazio('pr',p); v.rotation_euler=(0,0,rot); f='paris%d'%k; m=mtex('fac%d'%k,f,(1/18.,1/18.),alt=f,fb=.25,rug=.9,esp=.05) if ('fac%d'%k) not in _T else _T['fac%d'%k]; _T['fac%d'%k]=m; z=_T.setdefault('zin',mtex('zin','zinco',(.10,.10),alt='zinco',fb=.4,rug=.5,esp=.35,tinta='#DCE6F4',cor_mul=1.15))
    x,y=w/2,d/2; C=[(-x,-y),(x,-y),(x,y),(-x,y)]; V=[];F=[];uv=[]; u=0
    for i in range(4): a,b=C[i],C[(i+1)%4]; l=math.hypot(b[0]-a[0],b[1]-a[1]); n=len(V); V+=[(*a,0),(*b,0),(*b,h),(*a,h)]; F.append((n,n+1,n+2,n+3)); vs=round(l/3.)*3./l if l>3 else 1; uv+=[(u,0),(u+l*vs,0),(u+l*vs,h),(u,h)]; u=0
    malha('fac',V,F,m,uv,pai=v); caixa('corn',(w+.9,d+.9,.5),(0,0,h),mat('corn','#FFF1D8',rug=.8),pai=v,bis=.05); mh=h*.17+1.2; r=1.3; V=[(sx*x,sy*y,h+.2) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(sx*(x-r),sy*(y-r),h+mh) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]; F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]; uv=[]
    for f_ in F: P=np.array([V[i] for i in f_]); a=0 if abs(P[1][0]-P[0][0])>abs(P[1][1]-P[0][1]) else 1; uv+=[(q[a]*1.0,q[2]*1.0 if f_!=F[-1] else q[1-a]) for q in P]
    malha('mans',V,F,z,uv,pai=v)
    if lod<2:
        n=max(1,int(w/3.2)); lm=mat('luc','#F4E8D2',rug=.8); lv=mat('lucv','#4A5A86',rug=.2,esp=.6)
        for i in range(n):
            X=-w/2+w*(i+.5)/n
            for sy in (-1,1): caixa('luc',(1.3,1.2,1.9),(X,sy*(y-.55),h+1.15),lm,pai=v,bis=.05); caixa('lucv',(.8,.06,1.2),(X,sy*(y+.07),h+1.15),lv,pai=v,bis=0); caixa('luct',(1.6,1.5,.16),(X,sy*(y-.5),h+2.15),z,pai=v,bis=.03)
        r_=random.Random(int(p[0]*7+p[1]*13)); tb=mat('tij','#B8664A',rug=.9); pt=mat('pote','#D98A5C',rug=.8)
        for i in range(max(2,int(w/7))):
            X=r_.uniform(-x+2,x-2); Y=r_.uniform(-y+2,y-2); caixa('cham',(2.2,.8,2.2),(X,Y,h+mh+.8),tb,pai=v,bis=.05); [cil('pote',.17,.7,(X-.8+j*.4,Y,h+mh+2.2),pt,n=10,r2=.13,pai=v) for j in range(5)]
    return v
def cidade(area,passo=(26,24),fora=None,seed=1,h=(15,22),lod=1,rua=8,var=.12):
    r=rg(seed); X=np.arange(area[0],area[1],passo[0]); Y=np.arange(area[2],area[3],passo[1])
    for i,x in enumerate(X):
        for j,y in enumerate(Y):
            if fora is not None and fora(x,y): continue
            predio((x+r.uniform(-1,1),y+r.uniform(-1,1),0),passo[0]-rua+r.uniform(0,2.5),passo[1]-rua+r.uniform(0,2),r.uniform(*h),r.normal(0,var),1+int(r.integers(2)),lod)
def verde(p,s=1.,seed=0): return arv(p,s,seed)
def arv(p,s=1.,seed=0,pal=('#6EA04A','#8CBE58','#4F8442','#A6CC66')):
    r=rg(seed); p=np.array(p,float); tubo('tr',[p,p+[0,0,2.2*s]],.16*s,mat('tr','#7A5440',rug=.9),10); n=14; a=r.uniform(0,6.28,n); u=np.sqrt(r.uniform(0,1,n)); P=np.c_[p[0]+np.cos(a)*u*1.2*s,p[1]+np.sin(a)*u*1.2*s,p[2]+(2.1+r.uniform(0,2.0,n)*(1-.4*u))*s]; return L.pedras('copa',P,r.uniform(.65,1.05,n)*s,seed,2,pal=list(pal),ach=(.8,1.),irr=(.35,.2))
def chao(tex='paralele',esc=.3,tinta='#E8D8D8',tam=1500,neb=('#EFE0D6',150,1100,1.),mul=1.1):
    m=mtex('chao',tex,(esc,esc),alt=tex,fb=.4,rug=.9,esp=.08,tinta=tinta,cor_mul=mul,neblina=neb); V=[(-tam,-tam,0),(tam,-tam,0),(tam,tam,0),(-tam,tam,0)]; return malha('chao',V,[(0,1,2,3)],m,[v[:2] for v in V])
def sena(y=0,larg=60,tam=1600,rot=0,z=.02):
    m=mtex('agua','ceu_paris',(.0011,.004),rug=.12,esp=.8,tinta='#7FB4D8',cor_mul=1.05); v=vazio('rio',(0,y,z)); v.rotation_euler=(0,0,rot); V=[(-tam,-larg/2,0),(tam,-larg/2,0),(tam,larg/2,0),(-tam,larg/2,0)]; malha('rio',V,[(0,1,2,3)],m,[(a[0],a[1]) for a in V],pai=v); mg=mtex('cais','marmore',(.12,.12),tinta='#E4CDAE')
    for s in (-1,1): caixa('cais',(2*tam,2.2,3.),(0,s*(larg/2+1),.6),mg,pai=v,eixo=0)
    return v
def dirigivel(cor=1,pai=None,s=1.,cintas=True):
    """balao amarelo de 33 m (aqui 14 m, para caber no quadro), quilha de bambu, motor, helice e cesto. Anda para +x. z=0 no fundo do cesto"""
    v=vazio('dir',(0,0,0),pai); k=vazio('dirk',(0,0,0),v); k.scale=(s,)*3; sd=mtex('seda','seda',(8,2),alt='seda',fb=.35,rug=.45,esp=.45,cor_mul=1.12); Lb,Rb=14.0,2.05; ZB=6.1; t=np.linspace(0,1,34); pf=[(max(.012,Rb*(math.sin(math.pi*u**.86))**.62),(u-.5)*Lb) for u in t]
    b=torno('balao',pf,(0,0,ZB),sd,(0,math.pi/2,0),56,pai=k); cz=mat('corda_d','#6A4A32',rug=.9); bb=mtex('bambu','dormente',(2,3),alt='dormente_alt',rug=.6,tinta='#E8B878',cor_mul=1.7); ac=mat('aco_d','#8E94A8',rug=.35,met=.8,esp=.7)
    cinta=mat('cinta','#B8862E',rug=.6); [torno('cinta',[(pf[i][0]*1.004,-.07),(pf[i][0]*1.012,0),(pf[i][0]*1.004,.07)],(pf[i][1],0,ZB),cinta,(0,math.pi/2,0),56,pai=k) for i in ((9,16,23) if cintas else ())]
    q0,q1=-4.8,4.8; secao=lambda x:(.34*(1-(abs(x)/4.95)**2.2)+.04); N_=[(x,secao(x)) for x in np.linspace(q0,q1,17)]; zq=2.35; tri=lambda x,w:[(x,-w,zq-w*.5),(x,w,zq-w*.5),(x,0,zq+w*1.0)]
    for i in range(16):
        A,B=tri(*N_[i]),tri(*N_[i+1])
        for j in range(3): tubo('q',[A[j],B[j]],.030,bb,8,k); tubo('q',[A[j],B[(j+1)%3]],.012,ac,5,k); tubo('q',[B[j],B[(j+1)%3]],.020,bb,6,k)
    for x in np.linspace(-4.4,4.4,12):   # cordas ate o balao
        u=(x*1.18/Lb)+.5; r=Rb*(math.sin(math.pi*u**.86))**.62
        for s_ in (-1,1): tubo('c',[(x,s_*secao(x)*.6,zq+.1),(x*1.18,s_*r*.93,ZB-r*.36)],.010,cz,5,k)
    mt=vazio('motor',(-1.25,0,zq+.02),k); caixa('bloco',(.52,.30,.26),(0,0,.05),mat('mot','#5A6078',rug=.4,met=.6),pai=mt,bis=.03)
    for i in range(4): cil('cil',.062,.30,(-.18+i*.12,0,.30),mat('mot2','#B8743A',rug=.35,met=.7),pai=mt,n=20,bis=.01); cil('tp',.040,.05,(-.18+i*.12,0,.47),ac,pai=mt,n=14); [cil('al',.074,.014,(-.18+i*.12,0,.20+j*.05),ac,pai=mt,n=18) for j in range(5)]
    cil('vol',.17,.045,(.32,0,.05),ac,(0,math.pi/2,0),pai=mt,n=28,bis=.008); tubo('esc',[(-.26,-.12,.10),(-.5,-.20,.02),(-.8,-.22,.03)],.030,mat('esc','#8A5A3A',rug=.4,met=.6),10,mt); tubo('eixo',[(-.3,0,.05),(-3.75,0,.02)],.022,ac,8,mt)
    h=vazio('helice',(-5.05,0,zq),k); 
    for a in (0,math.pi): malha('pa',[(0,-.05,0),(0,.05,0),(.10,.24,1.05),(.02,.20,1.55),(-.08,-.18,1.05),(-.02,-.14,1.5)],[(0,1,2,4),(4,2,3,5)],mat('pa','#C88A4A',rug=.5),pai=h).rotation_euler=(a,0,0)
    cil('cub',.10,.2,(0,0,0),ac,(0,math.pi/2,0),pai=h,n=18)
    lm=vazio('leme',(-5.6,0,ZB-1.2),k); malha('leme',[(0,0,1.0),(-1.7,0,1.25),(-1.9,0,-.55),(0,0,-1.0)],[(0,1,2,3)],mtex('lonal','lona',(.8,.8),rug=.8,tinta='#F4E4C0',cor_mul=1.3),[(0,1),(1,1),(1,0),(0,0)],pai=lm)
    cs=vazio('cesto',(1.55,0,0),k); vm=mtex('vime','tabuado9',(2.2,2.2),alt='tabuado9_alt',fb=.8,rug=.8,tinta='#E0AE62',cor_mul=1.9); torno('cesto',[(.02,.02),(.40,.02),(.44,.10),(.47,.95),(.52,1.0),(.49,1.05),(.43,.95),(.38,.12),(.02,.10)],(0,0,0),vm,n=24,pai=cs); [tubo('sup',[(math.cos(a)*.47,math.sin(a)*.47,1.0),(math.cos(a)*.20,math.sin(a)*.20,zq-.05)],.012,cz,6,cs) for a in (.785,2.356,3.927,5.498)]; torno('aro',[(.47,.98),(.53,1.0),(.53,1.05),(.47,1.07)],(0,0,0),mat('aroc','#8A5430',rug=.6),n=24,pai=cs)
    return D_(v=v,k=k,helice=h,leme=lm,cesto=cs,balao=b,motor=mt)
class D_(dict): __getattr__=dict.get
def voa(d,pos,q0,q1,giro=lambda q:1.):
    """pos(q)->(x,y,z,rumo,arfagem,rolagem)"""
    a=0
    for q in range(q0-2,q1+3):
        x,y,z,r,i,j=pos(q); d.v.location=(x,y,z); d.v.rotation_euler=(j,i,r); d.v.keyframe_insert('location',frame=q); d.v.keyframe_insert('rotation_euler',frame=q); a+=1.05*giro(q); d.helice.rotation_euler=(a,0,0); d.helice.keyframe_insert('rotation_euler',frame=q); d.leme.rotation_euler=(0,0,.12*math.sin(q*.06)); d.leme.keyframe_insert('rotation_euler',frame=q)
    [reta(o) for o in (d.v,d.helice,d.leme)]
def bandeiras(a,b,n=16,cor=('#3E68C8','#FFFFFF','#E0403C')):
    a,b=np.array(a,float),np.array(b,float); P=[a+(b-a)*t+np.array([0,0,-1.6*4*t*(1-t)*np.linalg.norm(b-a)*.06]) for t in np.linspace(0,1,n*2+1)]; tubo('fio',P,.012,mat('fiob','#5A4650'),5)
    for i in range(n): p,q=P[2*i],P[2*i+1]; malha('bd',[p,q,(p+q)/2-[0,0,.55*np.linalg.norm(q-p)*1.6]],[(0,1,2)],mat('bd%d'%(i%3),cor[i%3],rug=.8,emi=.12))
def poste(p,h=3.6):
    m=mat('pretop','#2E3A44',rug=.5,met=.4); torno('po',[(.17,0),(.17,.15),(.09,.35),(.055,.6),(.045,h*.9),(.09,h*.92),(.05,h*.95)],p,m,n=16); torno('lam',[(.06,0),(.20,.42),(.05,.55),(.01,.7)],(p[0],p[1],p[2]+h*.95),mat('lamp','#FFF2C8',emi=.6),n=6)

# ---------------------------------------------------------------- v02
import verde as VD
def arv(p,s=1.,seed=0,pal=('#5E8E3E','#7AAA4C','#4A7434','#9CC05E')):
    """arvore de rua: tronco que afina, galhos e copa redonda de folhas soltas. longe tem menos folhas, maiores"""
    r=rg(seed); p=np.array(p,float); mt=VD.mcasca('#A88468'); d=float(np.hypot(p[0],p[1])); lo=d>60; topo=p+[r.uniform(-.1,.1)*s,0,2.3*s]; VD.galho([p-[0,0,.1],p+[0,0,.5*s],p+[.05*s,0,1.3*s],topo],[.24*s,.16*s,.13*s,.09*s],mt,6 if lo else 12,seed); E_=[]; R_=[]
    for i in range(5 if lo else 11): a=i*2.4+r.uniform(0,.5); u=math.sqrt((i+.5)/11); e=topo+np.array([math.cos(a)*u*1.05,math.sin(a)*u*1.05,.15+1.5*(1-.55*u)*r.uniform(.45,1)])*s; E_.append(e); R_.append(r.uniform(.52,.72)*s*(1.35 if lo else 1)); None if lo else VD.galho([topo-[0,0,.3*s],(topo+e)/2,e],[.06*s,.035*s,.012*s],mt,6,seed+i)
    v=VD.VENTO[0]; VD.VENTO[0]=v and d<26; o=VD.copa(np.array(E_),np.array(R_),s,seed,pal,.10 if lo else (1. if d<26 else .5),.42 if lo else (.13 if d<26 else .19),mt=VD.mfolha('folha_p'),forca=.035,base=p[2]+1.6*s,alt=3.); VD.VENTO[0]=v; return o
def verde(p,s=1.,seed=0): return arv(p,s,seed)
def nuvens(L_,cor='#FFFFFF'):
    """nuvens soltas no ar: [(x,y,z,largura,qual)]; ficam atras do dirigivel e dao profundidade"""
    for x,y,z,w,k in L_:
        n='nuv%d'%k; m=bpy.data.materials.get(n)
        if not m:
            m=bpy.data.materials.new(n); m.use_nodes=True; m['ref']=1; N_=m.node_tree.nodes; l=m.node_tree.links; N_.clear(); o=N_.new('ShaderNodeOutputMaterial'); t=N_.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.dirname(os.path.abspath(__file__))+'/tex/nuvem4_%d.webp'%k); e=N_.new('ShaderNodeEmission'); a=N_.new('ShaderNodeBsdfTransparent'); x_=N_.new('ShaderNodeMixShader'); l.new(t.outputs[0],e.inputs[0]); l.new(t.outputs[1],x_.inputs[0]); l.new(a.outputs[0],x_.inputs[1]); l.new(e.outputs[0],x_.inputs[2]); l.new(x_.outputs[0],o.inputs[0])
        h=w*.557; o=malha('nuv',[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],[(0,1,2,3)],m,[(0,0),(1,0),(1,1),(0,1)]); o['semz']=1; o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
def canteiro(p,w=1.3,seed=1,cores=('#E8524A','#F2B83E','#FFFFFF','#D85A9A')):
    """jardineira de pedra com flores, para o primeiro plano"""
    import joias as JO
    r=rg(seed); m=mtex('cant','marmore',(1,1),tinta='#E8D4BC'); caixa('jd',(w,.36,.34),(p[0],p[1],p[2]+.17),m,eixo=0,bis=.03); caixa('jd2',(w+.08,.44,.07),(p[0],p[1],p[2]+.35),m,eixo=0,bis=.02); x=np.linspace(-w*.42,w*.42,int(w*9)); VD.capim(np.array([(p[0]+a,p[1]+r.uniform(-.1,.1),p[2]+.36) for a in x]),r.uniform(.10,.18,len(x)),seed,('#5E8E3E','#7AAA4C','#4A7434','#9CC05E'),(12,20),.010,.03); [JO.flor((p[0]+a,p[1]+r.uniform(-.12,.12),p[2]+.33),r.uniform(.8,1.15),cores[int(r.integers(len(cores)))],seed+i) for i,a in enumerate(x)]
