# guincho3.py : elevador de Otis para ser visto de todo lado. Cor por funcao: corda dourada, mola turquesa, gancho laranja, trilho azul-escuro com dente amarelo
from industria import *; from pecas3 import *
import bmesh
AZ=lambda:tinta3('#2C4478','trilho',.40,.15); AM=lambda:tinta3('#FFC62E','dente',.38,.1); TQ=lambda:tinta3('#12B8C4','mola',.32,.1,.7); LA=lambda:tinta3('#FF5A24','gancho',.36,0,.6); LT=lambda:tinta3('#F0B43C','latao',.26,.7,.8); FE3=lambda:tinta3('#46527A','ferro',.42,.25)
MC=lambda:mtex('madC','dormente',(.7,.7),alt='dormente_alt',rug=.6,esp=.35,tinta='#F0C48E',cor_mul=1.75)
def fora(o):
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); return o
def elevador3(zf,af,q0,q1,corta=9999,altura=11.4,X=1.55,zc=9.62,tomba=1):
    md=MC(); az,am,tq,la,lt,fe=AZ(),AM(),TQ(),LA(),LT(),FE3()
    for s in (-1,1):
        caixa('post',(.24,.34,altura),(s*(X+.20),0,altura/2),md,eixo=2,bis=.03); contorna(caixa('tri',(.12,.26,altura-.6),(s*(X+.03),0,altura/2),az,bis=.01),3.4)
        V=[];F=[]
        for i in range(int((altura-1.4)/.30)):
            z=.55+i*.30; v,f=prisma([(0,z),(-s*.20,z+.07),(-s*.20,z+.21),(0,z+.27)],.24,(s*(X-.02),0,0)); n=len(V); V+=v.tolist(); F+=[tuple(k+n for k in g) for g in f]
        contorna(fora(malha('dente3',V,F,am)),3.2)
        for y in (-1,1): caixa('esc',(.15,.15,3.4),(s*(X+.20),y*.85,1.45),md,(y*.52,0,0),eixo=2)
        caixa('sap',(.5,2.6,.14),(s*(X+.20),0,.07),md,eixo=1)
    contorna(caixa('trav',(4.0,.40,.36),(0,0,altura),md,eixo=0,bis=.04),3.4)
    pol=torno('pol',[(.10,-.11),(.44,-.11),(.36,-.035),(.36,.035),(.44,.11),(.10,.11)],(0,.36,altura-.72),lt,(0,math.pi/2,0),44); contorna(pol,4.4); [contorna(caixa('sup',(.05,.20,.80),(k*.16,.36,altura-.48),fe),3.) for k in (-1,1)]; contorna(cil('eix',.07,.44,(0,.36,altura-.72),fe,(0,math.pi/2,0),18),3.); [caixa('raio',(.10,.10,.62),(0,.36,altura-.72),lt,(a,0,0)) for a in (0,1.05,2.09)]
    # passarela do ajudante
    caixa('pas',(2.7,1.5,.13),(2.45,.10,8.62),TB('#E8C294',1.7),eixo=0,bis=.01); [caixa('pp',(.16,.16,8.6),(x,y,4.3),md,eixo=2) for x in (3.6,) for y in (-.52,.72)]; [caixa('dg',(.08,1.1,.07),(3.72,.10,z),md) for z in np.arange(.5,8.6,.42)]; caixa('cr',(1.9,.07,.09),(2.8,.80,9.62),md,eixo=0); [caixa('cp',(.08,.08,1.05),(x,.80,9.12),md) for x in (1.95,2.8,3.65)]
    v=vazio('plat'); chaves(v,'location',[(q,(0,0,zf(q))) for q in range(q0-2,q1+3)]); contorna(caixa('piso',(2.75,2.0,.16),(0,0,-.08),TB('#F0C890',1.8),pai=v,eixo=0,bis=.015),3.4); [caixa('vg',(2.8,.15,.17),(0,y,-.23),md,pai=v,eixo=0) for y in (-.88,0,.88)]
    for s in (-1,1): caixa('mont',(.14,.22,2.82),(s*1.25,0,1.33),md,pai=v,eixo=2,bis=.02); caixa('cant',(.09,.11,.80),(s*.98,0,2.38),fe,(0,s*.8,0),pai=v,bis=.01); [caixa('luva',(.22,.38,.18),(s*1.33,0,z),fe,pai=v,bis=.02) for z in (2.60,.12)]
    contorna(caixa('trv',(2.66,.28,.22),(0,0,2.74),md,pai=v,eixo=0,bis=.03),3.4)
    ax=lambda q:min(af(q),1.2); c=vazio('cen',(0,0,3.12),v); chaves(c,'location',[(q,(0,0,3.14-.20*ax(q))) for q in range(q0-2,q1+3)]); contorna(torno('olh',[(.10,-.045),(.16,-.045),(.16,.045),(.10,.045),(.10,-.045)],(0,0,.24),fe,(math.pi/2,0,0),26,pai=c),4.); contorna(caixa('blo',(.32,.36,.18),(0,0,.0),fe,pai=c,bis=.02),4.)
    for s in (-1,1):   # mola de laminas: a corda puxa o meio e curva; sem corda ela abre e empurra o gancho
        b=vazio('br',(s*.10,0,0),c); chaves(b,'rotation_euler',[(q,(0,s*(.30-.38*af(q)),0)) for q in range(q0-2,q1+3)])
        for k,(l,h) in enumerate(((1.14,0.),(.88,.072),(.60,.144))): contorna(fora(varre('lam',[(-.14,-.032),(.14,-.032),(.14,.032),(-.14,.032)],[((s*l*t,0,h+.10*math.sin(math.pi*t)-.04*t),(0,1,0)) for t in np.linspace(0,1,9)],tq,pai=b)),4.4)
        g=vazio('gan',(s*1.10,0,2.96),v); chaves(g,'location',[(q,(s*(1.13+.20*min(af(q),1.1)),0,2.96)) for q in range(q0-2,q1+3)]); vv,f=prisma([(s*a,z) for a,z in ((-.22,-.08),(.06,-.13),(.24,.07),(.19,.14),(-.22,.08))],.22); contorna(fora(malha('gc',vv,f,la,pai=g)),4.6); contorna(cil('pino',.045,.30,(-s*.13,0,0),lt,(math.pi/2,0,0),18,pai=g),3.4)
    # carga no fundo do elevador, longe do Otis
    N.caixote((-.86,.62,0),(.62,.55,.55),.12,pai=v); N.caixote((-.82,.62,.55),(.44,.40,.36),-.2,pai=v); barril((.90,.58,0),v,.95)
    # corda: pela roldana, ate o tambor no chao la atras. Cortada, a ponta de baixo tomba e a de cima chicoteia
    topo=altura-.72; olho_=lambda q:zf(q)+3.12-.20*ax(q)+.34
    @pontos(30)
    def inteira(q): a=olho_(q); return np.c_[np.zeros(30),np.zeros(30),np.linspace(a,topo,30)]
    @pontos(26)
    def baixo(q):
        t=max(q-corta,0); a=olho_(q); L=max(.75,zc-(zf(corta)+3.46)); P=[np.array([0,0,a])]; ds=L/25
        for i in range(25): s_=(i+1)/25; f=tomba*((1-math.exp(-t*.15*(.6+s_)))*(2.7*s_+.30)+.30*math.sin(t*.5-4*s_)*math.exp(-t*.07)*s_); P.append(P[-1]+ds*np.array([math.sin(f),-.22*s_*min(1,t/8),math.cos(f)]))
        return np.array(P)
    @pontos(22)
    def cima(q): t=max(q-corta,0); u=np.linspace(0,1,22); A=.34*math.exp(-t*.045); z=topo-(topo-zc-.10*min(1,t/3))*u; return np.c_[A*np.sin(t*.42-u*2.2)*u**1.4*min(1,t/3),A*.5*np.cos(t*.35)*u**2*min(1,t/4),z]
    corda('cinteira',inteira,.060,vis=lambda q:q<corta)
    if corta<9999: corda('cbaixo',baixo,.060,vis=lambda q:q>=corta); corda('ccima',cima,.060,vis=lambda q:q>=corta)
    @pontos(34)
    def volta(q): a=np.linspace(0,math.pi,16); u=np.linspace(0,1,19)[1:]; A_=np.c_[np.zeros(16),.36-.36*np.cos(a),topo+.36*np.sin(a)]; B_=np.c_[np.zeros(18),.72+(3.3-.72)*u,topo+(1.0-topo)*u-.35*np.sin(math.pi*u)*(q>=corta)]; return np.r_[A_,B_]
    corda('cvolta',volta,.060); contorna(cil('tamb',.42,1.0,(0,3.55,.75),md,(0,math.pi/2,0),30),3.6); [contorna(cil('disc',.60,.08,(k*.55,3.55,.75),lt,(0,math.pi/2,0),36),3.6) for k in (-1,1)]; [caixa('cav',(.12,.9,.85),(k*.72,3.55,.42),md) for k in (-1,1)]
    return v
def palco3(l=6.4,d=4.4,h=.45):
    pn=mtex('sai3','lona',(1.,1.),rug=.9,tinta='#2F63B8',cor_mul=1.7); caixa('pal',(l,d,h),(0,0,h/2-.01),TB('#E2B888',1.6),eixo=0,bis=.02)
    for k in (-1,1): caixa('sai',(l+.04,.05,h-.06),(0,k*(d/2+.02),h/2-.04),pn,bis=.01); caixa('sai2',(.05,d+.04,h-.06),(k*(l/2+.02),0,h/2-.04),pn,bis=.01); caixa('bor',(l+.12,.12,.07),(0,k*(d/2+.03),h-.03),FD(),eixo=0,bis=.02)
