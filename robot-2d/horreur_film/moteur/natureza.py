# natureza.py : pecas de cenario novas (arvore, trigo, cerca, casa, caminhao, metralhadora, caixote)
from kit import *; import paisagem as L
def rg(s): return np.random.default_rng(s)
def arvore(p,s=1.,seed=0,pal=('#6E8A4A','#8AA25A','#56713C','#9DB06A'),tr='#C9B6A6'):
    r=rg(seed); p=np.array(p,float); mt=mtex('casca','casca',(1,.35),rug=.9,tinta=tr,cor_mul=1.25) if 'casca' not in bpy.data.materials else bpy.data.materials['casca']; base=p.copy(); topo=p+[r.uniform(-.5,.5)*s,r.uniform(-.3,.3)*s,3.1*s]; pts=[p+(topo-p)*t+np.array([math.sin(t*4+seed)*.14*s,0,0]) for t in np.linspace(0,1,9)]
    for i in range(8): d=(1-.62*i/8)*.17*s; a,b=np.array(pts[i]),np.array(pts[i+1]); tubo('tronco',[a-(b-a)*.12,b],d,mt,12)
    P=[];T=[]
    for k in range(5):
        a=k*1.27+r.uniform(0,.6); h=pts[5+k%4]; e=h+np.array([math.cos(a)*1.25*s,math.sin(a)*1.0*s,(.75+.35*r.random())*s]); m=(h+e)/2+[0,0,.12*s]; tubo('galho',[h,m,e],.045*s,mt,8)
        for j in range(8): P.append(e+np.array([r.normal(0,.50),r.normal(0,.46),r.normal(.05,.17)])*s); T.append(r.uniform(.30,.62)*s)
    return L.pedras('copa',np.array(P),np.array(T),seed,2,pal=list(pal),ach=(.42,.62),irr=(.55,.30))
def trigo(area,n,seed=1,h=(.80,1.10),buraco=None,cor=('#8A5A1E','#D99A32','#FFD873')):
    """hastes: base escura, ponta dourada e espiga"""
    r=rg(seed); x=r.uniform(area[0],area[1],n); y=r.uniform(area[2]**.5 if area[2]>0 else 0,area[3]**.5,n)**2 if area[2]>0 else r.uniform(area[2],area[3],n)
    if buraco is not None: k=~buraco(x,y); x,y=x[k],y[k]; n=len(x)
    H_=r.uniform(*h,n); a=r.uniform(0,3.14,n); w=.011+.004*r.random(n)+.0006*np.maximum(y,0); dx=r.normal(.06,.07,n); dy=r.normal(0,.05,n); u=np.c_[np.cos(a),np.sin(a),0*a]; b=np.c_[x,y,0*x]; m=b+np.c_[dx*.35,dy*.35,H_*.70]; t=b+np.c_[dx,dy,H_]
    V=np.stack([b-u*w[:,None]*.6,b+u*w[:,None]*.6,m+u*w[:,None]*.5,m-u*w[:,None]*.5,m+u*w[:,None]*2.4+(t-m)*.35,m-u*w[:,None]*2.4+(t-m)*.35,t],1); F_=[]
    I=np.arange(n)[:,None]*7; q=np.concatenate([I+[0,1,2,3],I+[3,2,4,5],I+[5,4,6,6]]); c0,c1,c2=[np.array(lin(c)) for c in cor]; k=r.uniform(.82,1.12,(n,1,1)); C=np.stack([c0*.55,c0*.55,c1,c1,c2,c2,c2*1.05])[None]*k
    q3=np.concatenate([I+[0,1,2],I+[0,2,3],I+[3,2,4],I+[3,4,5],I+[5,4,6]]); o=malha('trigo',V.reshape(-1,3),q3,mat('trigo_',rug=.9,esp=.05,atrib='cor'),cor=np.repeat(C,1,0).reshape(-1,3)); return o
def cerca(a,b,passo=2.4,h=1.15,seed=0,fios=3):
    a,b=np.array(a,float),np.array(b,float); n=max(1,int(np.linalg.norm(b-a)/passo)); r=rg(seed); m=mtex('mourao','dormente',(1,1.6),alt='dormente_alt',rug=.9,tinta='#D8B090'); T=[]
    for i in range(n+1): p=a+(b-a)*i/n; caixa('mourao',(.11,.10,h+.3),(p[0],p[1],p[2]+h/2-.12),m,(r.normal(0,.05),r.normal(0,.05),r.uniform(0,.4)),bis=.012); T.append(p)
    f=mat('arame','#5A4A50',rug=.5,met=.6)
    for k in range(fios):
        z=h*(.35+.27*k); pts=[]
        for i in range(n):
            for t in (0,.25,.5,.75): p=T[i]+(T[i+1]-T[i])*t; pts.append((p[0],p[1],p[2]+z-.10*t*(1-t)*4*.4))
        pts.append((*T[-1][:2],T[-1][2]+z)); tubo('fio',pts,.008,f,6)
def casa(p,s=1.,rot=0,par='#E4C9A0',tel='#B2452E'):
    v=vazio('casa',p); v.scale=(s,)*3; v.rotation_euler=(0,0,rot); mp=mtex('tab_casa','tabuado9',(.35,.35),alt='tabuado9_alt',fb=.5,rug=.9,tinta=par,cor_mul=1.7); mt=mtex('zinco'+tel,'verde_ond',(.5,.5),alt='verde_ond_alt',fb=.5,rug=.6,esp=.35,tinta=tel,cor_mul=1.9); mm=mtex('viga_c','dormente',(1,1),alt='dormente_alt',rug=.9); esc=mat('vao','#2A1A2C',rug=.6)
    caixa('corpo',(6,4,2.7),(0,0,1.45),mp,pai=v,eixo=0)
    malha('oitao',[(-3,-2,2.8),(-3,2,2.8),(-3,0,4.3),(3,-2,2.8),(3,2,2.8),(3,0,4.3)],[(0,2,1),(3,4,5)],mp,[(0,0),(2,1.5),(4,0),(0,0),(4,0),(2,1.5)],pai=v)
    for s_ in (-1,1): a=math.atan2(1.5,2); caixa('telha',(6.7,2.75,.07),(0,s_*1.12,3.62),mt,(-s_*a,0,0),pai=v,eixo=1)
    caixa('varanda',(6.7,1.9,.07),(0,-2.85,2.62),mt,(.20,0,0),pai=v,eixo=1); caixa('piso',(6.4,1.8,.20),(0,-2.8,.10),mm,pai=v,eixo=0); [caixa('pe',(.12,.12,2.35),(x,-3.6,1.3),mm,pai=v) for x in (-3,-1,1,3)]
    caixa('porta',(.95,.06,2.0),(0,-2.03,1.15),mat('porta','#3E6A58'),pai=v); 
    for x in (-1.9,1.9): caixa('jan',(1.0,.05,1.0),(x,-2.02,1.65),esc,pai=v); caixa('jan2',(1.2,.07,.10),(x,-2.05,1.10),mm,pai=v); caixa('jan3',(.06,.07,1.0),(x,-2.05,1.65),mm,pai=v); caixa('jan4',(1.0,.07,.06),(x,-2.05,1.65),mm,pai=v)
    caixa('cham',(.6,.6,1.5),(1.8,.6,4.4),mat('tijolo_c','#A84A38',rug=.9),pai=v); return v
def cata(p,h=8.,q0=0,q1=200,vel=.05):
    mm=mtex('aco_c','ferrugem',(1,1),rug=.7,cor_mul=1.7,tinta='#C8B8B0'); p=np.array(p,float); K=[]
    for sx in (-1,1):
        for sy in (-1,1): tubo('t',[p+[sx*1.0,sy*1.0,0],p+[sx*.16,sy*.16,h]],.05,mm,8); K.append((sx,sy))
    for k in range(6):
        z0,z1=h*k/6,h*(k+1)/6; w=lambda z:1.0-.84*z/h
        for a,b in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))): A=p+[a[0]*w(z0),a[1]*w(z0),z0]; B_=p+[b[0]*w(z1),b[1]*w(z1),z1]; tubo('x',[A,B_],.022,mm,6); tubo('h',[p+[a[0]*w(z1),a[1]*w(z1),z1],B_],.022,mm,6)
    v=vazio('roda',p+[0,-.45,h+.1]); m2=mat('pa','#D8D2DC',rug=.4,met=.5)
    for k in range(16): a=k*math.pi/8; o=caixa('pa',(.34,.02,1.15),(math.sin(a)*.95,0,math.cos(a)*.95),m2,(0,a,0),pai=v,bis=0); 
    cil('cubo',.16,.3,(0,0,0),mm,(math.pi/2,0,0),pai=v); chaves(v,'rotation_euler',[(q0,(0,0,0)),(q1,(0,vel*(q1-q0),0))]); caixa('leme',(.05,1.5,.7),p+[0,.9,h+.1],mat('leme','#B2452E'))
def caixote(p,d=(.7,.45,.42),rot=0,txt=None,pai=None,m=None):
    m=m or mtex('caixote','tabuado9',(1.1,1.1),alt='tabuado9_alt',fb=.6,rug=.85,tinta='#C8B27A',cor_mul=2.0); m2=mtex('ripa','dormente',(1.2,1.2),alt='dormente_alt',rug=.85,tinta='#B89A66',cor_mul=1.3); v=vazio('cx',p,pai); v.rotation_euler=(0,0,rot); x,y,z=d; caixa('c',d,(0,0,z/2),m,pai=v,eixo=0)
    for sx in (-1,1):
        for sy in (-1,1): caixa('r',(.06,.06,z+.02),(sx*(x/2-.01),sy*(y/2-.01),z/2),m2,pai=v)
    for zz in (.04,z-.04):
        for sy in (-1,1): caixa('r',(x+.04,.035,.07),(0,sy*(y/2+.01),zz),m2,pai=v)
        for sx in (-1,1): caixa('r',(.035,y+.04,.07),(sx*(x/2+.01),0,zz),m2,pai=v)
    return v
def metralha(p,rot=0,pai=None,s=1.,tripe=True):
    """metralhadora leve de prato, cano grosso; aponta para +y"""
    v=vazio('mg',p,pai); v.scale=(s,)*3; v.rotation_euler=(0,0,rot); a=mat('aco_mg','#3A3E4C',rug=.38,met=.75,esp=.6); b=mat('aco2','#5C6274',rug=.35,met=.8,esp=.6); w=mtex('cabo_mg','dormente',(2,2),alt='dormente_alt',rug=.6,tinta='#C8744A',cor_mul=1.1); R=(math.pi/2,0,0)
    cil('cano',.055,.74,(0,.52,.62),a,R,28,pai=v,bis=.004); [cil('al',.0585,.012,(0,.20+i*.052,.62),b,R,28,pai=v) for i in range(13)]; cil('boca',.026,.16,(0,.96,.62),b,R,pai=v); cil('boca2',.036,.05,(0,1.02,.62),a,R,pai=v); caixa('caixa',(.085,.46,.13),(0,-.02,.61),a,pai=v); cil('prato',.155,.055,(0,.06,.715),b,pai=v,n=40,bis=.006); cil('prato2',.12,.02,(0,.06,.75),a,pai=v,n=40); [cil('bala',.012,.012,(math.cos(k*.52)*.135,.06+math.sin(k*.52)*.135,.745),mat('latao','#E0B040',rug=.3,met=.8),pai=v,n=10) for k in range(12)]
    caixa('coronha',(.05,.34,.12),(0,-.42,.57),w,(-.16,0,0),pai=v,bis=.02); caixa('punho',(.04,.07,.15),(0,-.20,.49),w,(-.25,0,0),pai=v,bis=.012); caixa('mira',(.012,.02,.05),(0,.86,.70),a,pai=v)
    if tripe: [tubo('pe',[(0,.60,.58),(x,y,0)],.017,a,10,v) for x,y in ((-.34,.80),(.34,.80),(0,-.15))]
    return v
def roda(p,r=.42,l=.16,pai=None,q=None,ang=None):
    v=vazio('roda',p,pai); pn=mat('pneu','#2E2A34',rug=.9); ar=mat('aro','#C8A24A',rug=.5); R=(0,math.pi/2,0); torno('pneu',[(r*.72,-l/2),(r*.93,-l/2),(r,-l*.3),(r,l*.3),(r*.93,l/2),(r*.72,l/2),(r*.72,-l/2)],(0,0,0),pn,R,40,pai=v); cil('cubo',r*.20,l*1.25,(0,0,0),ar,R,20,pai=v,bis=.01); torno('aro',[(r*.62,-l*.36),(r*.75,-l*.40),(r*.75,l*.40),(r*.62,l*.36),(r*.62,-l*.36)],(0,0,0),ar,R,40,pai=v)
    for k in range(10): a=k*math.pi/5; o=caixa('raio',(l*.34,.035,r*.56),(0,math.sin(a)*r*.42,math.cos(a)*r*.42),ar,(-a,0,0),pai=v,bis=.004)
    return v
def caminhao(cor='#7A8A52',arma=True,pai=None):
    """anda para +x. devolve (raiz, carroceria, rodas)"""
    v=vazio('caminhao',(0,0,0),pai); k=vazio('car',(0,0,0),v); m=mat('lata'+cor,cor,rug=.42,esp=.55); m2=mat('lata2','#8E1E1C' if cor=='#E8402E' else '#4E5A36',rug=.5,esp=.5); pr=mat('preto_c','#2A2730',rug=.5,esp=.5); cr=mat('cromo','#D9D2C2',rug=.22,met=.85,esp=.8); md=mtex('mad_c','tabuado9',(.8,.8),alt='tabuado9_alt',fb=.6,rug=.85,tinta='#C89A62',cor_mul=1.8); vd=mat('vidro_c','#9CC4E0',rug=.1,esp=.9,emi=.12); lz=mat('farol_c','#FFF0B8',emi=1.2)
    caixa('chassi',(4.1,.16,.16),(.1,.42,.62),pr,pai=k); caixa('chassi',(4.1,.16,.16),(.1,-.42,.62),pr,pai=k); caixa('capo',(1.15,.86,.60),(1.45,0,1.05),m,pai=k,bis=.09); caixa('grade',(.07,.78,.66),(2.04,0,1.03),cr,pai=k,bis=.03); [caixa('gr',(.03,.02,.54),(2.085,-.30+i*.10,1.03),pr,pai=k,bis=0) for i in range(7)]; [caixa('lv',(.05,.012,.30),(1.15+i*.10,s_*.435,1.05),m2,pai=k,bis=0) for i in range(7) for s_ in (-1,1)]
    for s_ in (-1,1): torno('farol',[(.02,-.10),(.10,-.06),(.135,.05),(.135,.08)],(2.0,s_*.52,1.22),cr,(0,math.pi/2,0),24,pai=k); cil('luzf',.125,.02,(2.07,s_*.52,1.22),lz,(0,math.pi/2,0),24,pai=k)
    caixa('piso_cab',(1.05,1.36,.12),(.42,0,.82),m2,pai=k); caixa('porta',(1.0,1.40,.62),(.42,0,1.15),m,pai=k,bis=.05); caixa('teto',(1.22,1.52,.09),(.40,0,2.18),m2,pai=k,bis=.04); [caixa('col',(.07,.07,.78),(x,y,1.80),m,pai=k) for x in (.90,-.05) for y in (-.66,.66)]; caixa('fundo_c',(.05,1.36,.78),(-.05,0,1.80),m,pai=k); caixa('para',(.03,1.28,.66),(.92,0,1.80),vd,pai=k,bis=0)
    caixa('carga',(2.0,1.62,.10),(-1.12,0,.98),md,pai=k,eixo=0); 
    for s_ in (-1,1): [caixa('ripa',(2.0,.05,.13),(-1.12,s_*.80,1.14+i*.20),md,pai=k,eixo=0) for i in range(2)]; [caixa('mont',(.07,.09,.52),(-2.02+i*.60,s_*.83,1.22),m2,pai=k) for i in range(4)]
    caixa('tras',(.05,1.62,.13),(-2.12,0,1.14),md,pai=k,eixo=1); caixa('tras',(.05,1.62,.13),(-2.12,0,1.34),md,pai=k,eixo=1)
    rs=[]
    for x in (1.42,-1.35):
        for s_ in (-1,1):
            a=vazio('eixo',(x,s_*.78,.44),v); a.rotation_euler=(0,0,math.pi/2); rs.append(roda((0,0,0),.44,.18,a)); n=14; T=np.linspace(-.15,math.pi+.15,n); c=[((x+math.cos(t)*.58,s_*.80,.48+math.sin(t)*.56),(0,1,0)) for t in T]; varre('para_l',[(-.16,-.02),(.16,-.02),(.16,.02),(-.16,.02)],c,m2,pai=k,liso=True)
    caixa('estribo',(1.5,.26,.05),(.10,-.86,.55),pr,pai=k); caixa('estribo',(1.5,.26,.05),(.10,.86,.55),pr,pai=k)
    if arma: metralha((-1.0,0,1.03),-math.pi/2,k,1.05)
    return v,k,rs
def move_cam(v,k,rs,pos,q0,q1):
    """pos(q)->(x,y,rumo,balanco z,inclinacao)"""
    s=0; ant=None
    for q in range(q0-2,q1+3):
        x,y,r,z,i=pos(q); s+=0 if ant is None else math.hypot(x-ant[0],y-ant[1])*(1 if (x-ant[0])*math.cos(r)+(y-ant[1])*math.sin(r)>=0 else -1); ant=(x,y); v.location=(x,y,0); v.rotation_euler=(0,0,r); v.keyframe_insert('location',frame=q); v.keyframe_insert('rotation_euler',frame=q); k.location=(0,0,z); k.rotation_euler=(0,i,0); k.keyframe_insert('location',frame=q); k.keyframe_insert('rotation_euler',frame=q)
        for w in rs: w.rotation_euler=(-s/.44,0,0); w.keyframe_insert('rotation_euler',frame=q)
    [reta(o) for o in (v,k,*rs)]
def cai(o,q,h=4.,z=0.,dur=9):
    """entra caindo e quica"""
    K=[(q-1,z+h+60),(q,z+h)]+[(q+i,z+h*(1-(i/dur)**2)) for i in range(1,dur+1)]; t=dur
    for a,d in ((.22,8),(.07,6),(.02,4)): K+=[(q+t+i,z+h*a*.45*4*(i/d)*(1-i/d)) for i in range(1,d+1)]; t+=d
    x,y=o.location[:2]
    for a,b in K: o.location=(x,y,b); o.keyframe_insert('location',frame=a)
    reta(o)

# ---- v02: plantas novas (verde.py) no lugar das de blocos
import verde as VD
arvore_v1,trigo_v1=arvore,trigo
arvore,trigo=VD.arvore,VD.trigo
