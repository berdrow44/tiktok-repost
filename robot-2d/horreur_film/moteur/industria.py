# industria.py : palacio de ferro e vidro, elevador de Otis, armazem, oficina, loja de 1857, cidade
from kit import *; import natureza as N, interior as I
FE=lambda: mat('ferroA','#DCE6EE',rug=.5,met=.05,esp=.5)
FD=lambda: mat('ferroD','#E4B44A',rug=.35,met=.5,esp=.7)
MD=lambda: mtex('madV','dormente',(.7,.7),alt='dormente_alt',rug=.6,esp=.35,tinta='#C4956E',cor_mul=1.45)
TB=lambda t='#C89A78',m=1.5: mtex('tbl'+t,'tabuado9',(.45,.45),alt='tabuado9_alt',fb=.5,rug=.7,tinta=t,cor_mul=m)
def juntas(nome,L_,m,pai=None):
    """muitas caixas numa malha so: L_=[((dx,dy,dz),(x,y,z))]"""
    V=[];F=[];uv=[]
    for d,p in L_:
        n=len(V); x,y,z=[a/2 for a in d]; C=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]; V+=[(c[0]+p[0],c[1]+p[1],c[2]+p[2]) for c in C]
        for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): F.append(tuple(i+n for i in f)); P=[V[i+n] for i in f]; k=int(np.argmin([max(c[a] for c in P)-min(c[a] for c in P) for a in range(3)])); ax=[a for a in range(3) if a!=k]; uv+=[(c[ax[0]],c[ax[1]]) for c in P]
    return malha(nome,V,F,m,uv,pai=pai)
def palacio(fundo=24.,larg=11.,alt=9.):
    fe,fd=FE(),mat('ferroD2','#9FB6CC',rug=.45,met=.2,esp=.5); vi=mat('vidroP','#8CC4EA',emi=.80,cor_emi='#8CC6F0'); fl=mtex('pisoP','paver',(.35,.35),alt='paver',fb=.25,rug=.55,esp=.4,tinta='#C9D2E4',cor_mul=1.5); malha('piso',[(-18,-18,0),(18,-18,0),(18,fundo,0),(-18,fundo,0)],[(0,1,2,3)],fl,[(-18,-16),(-18,16),(fundo,16),(fundo,-16)]); ys=np.arange(-14,fundo+.1,4.)
    for s in (-1,1):
        for y in ys: torno('col',[(.34,0),(.34,.25),(.24,.35),(.17,.5),(.15,alt-.9),(.20,alt-.8),(.17,alt-.7),(.34,alt-.25),(.34,alt)],(s*larg,y,0),fe,n=20); torno('an',[(.19,-.05),(.24,0),(.19,.05)],(s*larg,y,1.4),fd,n=20); torno('an',[(.19,-.05),(.24,0),(.19,.05)],(s*larg,y,alt-1.),fd,n=20)
        caixa('gal',(4.2,fundo+18,.22),(s*(larg+2.0),(fundo-18)/2,4.6),TB('#A8B4C8'),eixo=1,bis=0); caixa('gab',(.18,fundo+18,.5),(s*(larg-.08),(fundo-18)/2,4.55),fe,eixo=1,bis=.03); caixa('fri',(.08,fundo+18,.09),(s*(larg-.20),(fundo-18)/2,4.70),fd,eixo=1,bis=.02); caixa('cor',(.10,fundo+18,.10),(s*(larg-.05),(fundo-18)/2,5.75),fd,eixo=1,bis=.03); juntas('bal',[((.05,.05,.95),(s*(larg-.05),y,5.2)) for y in np.arange(-17.8,fundo,.35)],fe)
        caixa('par',(.1,fundo+18,alt),(s*(larg+4.2),(fundo-18)/2,alt/2),vi,bis=0); juntas('mon',[((.12,.12,alt),(s*(larg+4.1),y,alt/2)) for y in np.arange(-18,fundo,1.33)]+[((.12,fundo+18,.12),(s*(larg+4.1),(fundo-18)/2,z)) for z in (1.6,3.2,6.4,8.0)],fe); caixa('vig',(.3,fundo+18,.35),(s*larg,(fundo-18)/2,alt+.1),fe,eixo=1,bis=.04)
    n=22; A=[(larg*math.cos(a),alt+.25+larg*.86*math.sin(a)) for a in np.linspace(0,math.pi,n)]
    for y in ys: tubo('arc',[(x,y,z) for x,z in A],.13,fe,10); tubo('arc2',[(x*.93,y,alt+.25+(z-alt-.25)*.93) for x,z in A],.05,fd,8)
    for x,z in A[2:-2:2]: caixa('ter',(.10,fundo+18,.10),(x,(fundo-18)/2,z),fe,eixo=1,bis=0)
    V=[(x*1.02,y,z+.12) for y in (-18,fundo) for x,z in A]; malha('ceuv',V,[(i,i+1,n+i+1,n+i) for i in range(n-1)],vi)
    for fim in (fundo,-18):
        V=[(x*1.3,fim+(.2 if fim>0 else -.2),z) for x,z in A]+[(-larg*1.6,fim+(.2 if fim>0 else -.2),0),(larg*1.6,fim+(.2 if fim>0 else -.2),0)]; malha('fimv',V,[tuple(range(len(V)))],vi)
        for r in (.35,.65,.98): tubo('leque',[(x*r,fim,alt+.25+(z-alt-.25)*r) for x,z in A],.10,fe,8)
        for a in np.linspace(0,math.pi,9): caixa('rai',(larg*.98,.12,.10),(larg*.49*math.cos(a),fim,alt+.25+larg*.42*math.sin(a)),fe,(0,-a,0),bis=0)
        juntas('mf',[((.12,.12,alt),(x,fim,alt/2)) for x in np.arange(-12,12.1,1.5)]+[((24,.12,.12),(0,fim,z)) for z in (2,4.6,7,9.1)],fe)
    for i,y in enumerate(ys[2:]):   # bandeirolas nas colunas
        for s in (-1,1): c=('#7FA6D0','#EEF2F8','#A8BEDC')[i%3]; caixa('ban',(.04,1.0,2.2),(s*(larg-.35),y+2.,7.2),mtex('ban'+c,'lona',(.8,.8),rug=.9,tinta=c,cor_mul=1.6),bis=.01)
    mundo('ceu4_dia',amb='#93A8F4',forca=.95,chao='#C8A08A'); sol((.42,.62,-.70),4.3,'#FFE6BE',1.2); [setattr(o,'visible_shadow',False) or setattr(o,'visible_diffuse',False) for o in bpy.data.objects if any(s.material and s.material.name=='vidroP' for s in o.material_slots)]; luz((0,-4,8),260,'#FFF2DC',1.2)
def dentes(x,s,z0,z1,m,pai=None,passo=.24,y=0):
    """trilho com dentes de serra virados para dentro (s=lado para onde aponta)"""
    V=[];F=[];uv=[]
    for i in range(int((z1-z0)/passo)):
        z=z0+i*passo; n=len(V); P=[(x,z),(x+s*.13,z+passo*.06),(x+s*.13,z+passo*.20),(x,z+passo)]
        for yy in (y-.09,y+.09): V+=[(a,yy,b) for a,b in P]
        for f in ((0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3)): F.append(tuple(k+n for k in f)); uv+=[(V[k+n][0]+V[k+n][1],V[k+n][2]) for k in f]
    return malha('dent',V,F,m,uv,pai=pai)
def elevador(zf,af,q0,q1,corta=9999,altura=11.,carga=True,topo=True):
    """guincho de Otis. zf(q)=altura do piso; af(q)=mola aberta 0..1; corta=quadro em que a corda parte"""
    md,fe,fd=MD(),mat('ferroE','#5E6678',rug=.4,met=.6,esp=.7),FD(); de=mat('dente','#E8A83A',rug=.35,met=.5,esp=.8,emi=.06); X=1.42
    for s in (-1,1): caixa('post',(.26,.30,altura),(s*(X+.13),0,altura/2),md,eixo=2,bis=.03); dentes(s*X,-s,.55,altura-.6,de); [caixa('esc',(.16,.16,3.2),(s*(X+.75),.55,1.2),md,(-.32,s*.42,0),eixo=2) for _ in (0,)]
    if topo:
        caixa('trav',(3.6,.36,.34),(0,0,altura),md,eixo=0,bis=.04); torno('pol',[(.10,-.09),(.30,-.09),(.24,-.03),(.24,.03),(.30,.09),(.10,.09)],(0,0,altura-.42),fd,(math.pi/2,0,0),32); caixa('sup',(.10,.34,.5),(0,0,altura-.3),fe)
        caixa('pas',(2.7,1.1,.12),(2.15,.05,8.62),TB(),eixo=0,bis=.01); [caixa('pp',(.14,.14,8.6),(x,y,4.3),md,eixo=2) for x in (3.4,) for y in (-.42,.50)]; caixa('cr',(1.9,.06,.08),(2.5,.58,9.55),md,eixo=0); [caixa('cp',(.07,.07,1.),(x,.58,9.1),md) for x in (1.7,2.55,3.4)]; [caixa('dg',(.08,.5,.06),(3.52,.04,z),md) for z in np.arange(.5,8.6,.42)]
    v=vazio('plat'); chaves(v,'location',[(q,(0,0,zf(q))) for q in range(q0-2,q1+3)]); caixa('piso',(2.55,1.75,.14),(0,0,-.07),TB('#D8A878',1.7),pai=v,eixo=0,bis=.015); [caixa('vg',(2.6,.14,.16),(0,y,-.20),md,pai=v,eixo=0) for y in (-.78,0,.78)]
    for s in (-1,1): caixa('mont',(.13,.20,2.72),(s*1.17,0,1.30),md,pai=v,eixo=2,bis=.02); caixa('cant',(.08,.10,.75),(s*.92,0,2.32),fe,(0,s*.8,0),pai=v,bis=.01); caixa('luva',(.20,.34,.16),(s*1.24,0,2.60),fe,pai=v,bis=.02); caixa('luva2',(.20,.34,.16),(s*1.24,0,.10),fe,pai=v,bis=.02)
    caixa('trv',(2.5,.24,.20),(0,0,2.66),md,pai=v,eixo=0,bis=.03); c=vazio('cen',(0,0,2.95),v); chaves(c,'location',[(q,(0,0,2.98-.16*min(af(q),1.2))) for q in range(q0-2,q1+3)]); torno('olh',[(.07,-.03),(.11,-.03),(.11,.03),(.07,.03),(.07,-.03)],(0,0,.17),fe,(math.pi/2,0,0),22,pai=c); caixa('blo',(.24,.26,.13),(0,0,.0),fe,pai=c,bis=.02)
    for s in (-1,1):   # laminas da mola: tensionada curva para baixo e recolhe; solta, abre e empurra o gancho
        b=vazio('br',(s*.08,0,0),c); chaves(b,'rotation_euler',[(q,(0,s*(.30-.36*af(q)),0)) for q in range(q0-2,q1+3)])
        for k,(l,h) in enumerate(((1.10,0.),(.84,.045),(.56,.09))): varre('lam',[(-.09,-.020),(.09,-.020),(.09,.020),(-.09,.020)],[((s*l*t,0,h+.10*math.sin(math.pi*t)*(1-.0)-.04*t),(0,1,0)) for t in np.linspace(0,1,9)],mat('aco%d'%k,('#5A6E9A','#46587E','#364566')[k],rug=.5,met=.15,esp=.4),pai=b)
        g=vazio('gan',(s*1.10,0,2.90),v); chaves(g,'location',[(q,(s*(1.08+.17*min(af(q),1.1)),0,2.90)) for q in range(q0-2,q1+3)]); go=mat('gancho','#E0483A',rug=.4,met=.2,esp=.7,emi=.05)
        P=[(-.16,-.05),(.04,-.09),(.17,.055),(.13,.095),(-.16,.05)]; malha('gc',[(s*a,y,z) for y in (-.075,.075) for a,z in P],[(0,1,2,3,4),(9,8,7,6,5)]+[(i,5+i,5+(i+1)%5,(i+1)%5) for i in range(5)],go,pai=g); cil('pino',.032,.22,(-s*.10,0,0),fd,(math.pi/2,0,0),16,pai=g)
    if carga: N.caixote((-.72,.45,0),(.62,.55,.55),.12,pai=v); N.caixote((-.66,.46,.55),(.46,.42,.38),-.2,pai=v); barril((.78,.42,0),v); barril((.42,.60,0),v,.85)
    cd=mtex('corda','lona',(3,3),rug=.95,tinta='#E8C68A',cor_mul=1.5); zc=9.42
    for nome,za in (('baixo',None),('cima',(zc,altura-.45))):
        if nome=='cima': cil('cor',.036,za[1]-za[0],(0,0,(za[0]+za[1])/2),cd,n=12)
        else:
            o=cil('corb',.036,1.,(0,0,0),cd,n=12); L_=[]
            for q in range(q0-2,q1+3):
                a=zf(q)+3.2-.16*af(q); z=zc if q<corta else a+.02; o.location=(0,0,(a+z)/2); o.scale=(1,1,max(z-a,.01)); o.keyframe_insert('location',frame=q); o.keyframe_insert('scale',frame=q); o.hide_render=q>=corta; o.keyframe_insert('hide_render',frame=q)
            reta(o)
    return v
def barril(p,pai=None,s=1.):
    v=vazio('bar',p,pai); v.scale=(s,)*3; m=mtex('barm','tabuado9',(1.4,1.4),alt='tabuado9_alt',fb=.6,rug=.7,tinta='#C8804A',cor_mul=1.8); torno('b',[(.001,0),(.20,0),(.255,.18),(.27,.34),(.255,.50),(.20,.68),(.19,.66),(.001,.65)],(0,0,0),m,n=26,pai=v); [torno('ar',[(r,z-.025),(r+.012,z-.025),(r+.012,z+.025),(r,z+.025)],(0,0,0),mat('ferroE','#5E6678',rug=.4,met=.6,esp=.7),n=26,pai=v) for r,z in ((.232,.10),(.262,.24),(.262,.46),(.232,.58))]; return v
def palco(l=5.6,d=3.4,h=.45): caixa('pal',(l,d,h),(0,0,h/2-.01),TB('#B07A58',1.4),eixo=0,bis=.02); caixa('sai',(l+.04,.05,h-.06),(0,-d/2-.02,h/2-.04),mtex('sai','lona',(1.,1.),rug=.9,tinta='#C8323A',cor_mul=1.7),bis=.01); caixa('bor',(l+.12,.12,.07),(0,-d/2-.03,h-.03),FD(),eixo=0,bis=.02)
def predio(p,w,d,h,tex='arranha',tinta=None,topo=0,q0=None,seed=0):
    """predio que brota do chao com mola (q0) ; textura nao estica"""
    v=vazio('pre',p); m=mtex('ar_'+tex+str(tinta),tex,(.085,.085),alt=tex,fb=.05,rug=.6,esp=.4,tinta=tinta,cor_mul=1.1); c=mat('corn_'+str(tinta),tinta or '#F0DCC0',rug=.7); W=[(w,d,h)]
    if topo==1: W=[(w,d,h*.62),(w*.74,d*.74,h*.26),(w*.48,d*.48,h*.12)]
    if topo==4: W=[(w,d,h*.8),(w*.7,d*.7,h*.2)]
    z=0
    for a,b,e in W: caixa('c',(a,b,e),(0,0,z+e/2),m,pai=v,bis=0,eixo=0); z+=e; caixa('k',(a+.5,b+.5,.5),(0,0,z),c,pai=v,bis=.08)
    if topo==1: torno('ag',[(w*.16,0),(w*.10,2.2),(.12,5.),(.001,9.)],(0,0,z),mat('zincoP','#8FB8C0',rug=.4,met=.4),n=12,pai=v)
    if topo==2: torno('cx',[(1.1,0),(1.1,2.2),(1.25,2.2),(.001,3.4)],(w*.1,0,z+1.1),TB('#A8704A'),n=18,pai=v); [caixa('pc',(.14,.14,1.3),(w*.1+sx*.7,sy*.7,z+.6),FE(),pai=v) for sx in (-1,1) for sy in (-1,1)]
    if topo==3: V=[(-w/2,-d/2,z),(w/2,-d/2,z),(w/2,d/2,z),(-w/2,d/2,z),(0,0,z+w*.8)]; malha('pi',V,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat('zincoP','#8FB8C0',rug=.4,met=.4),pai=v)
    if q0 is not None: T=z+12; chaves(v,'location',[(q0-1,(p[0],p[1],p[2]-T))]+[(q,(p[0],p[1],p[2]-T*math.exp(-(q-q0)*.17)*math.cos((q-q0)*.21)*.985)) for q in range(q0,q0+34)]+[(q0+34,p)])
    return v,z
