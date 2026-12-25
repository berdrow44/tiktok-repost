# interior.py : salas, molduras, moveis, porta, bau
from kit import *; import natureza as N
def rg(s): return np.random.default_rng(s)
OURO=lambda: mat('ouro_m','#E0A83E',rug=.32,met=.55,esp=.8)
OURO2=lambda: mat('ouro_e','#B47A24',rug=.40,met=.5,esp=.7)
def perfil(a,b,pf,m,vira=(0,-1,0),pai=None):
    """rodape/sanca reta de a ate b; pf=[(saliencia, z)]; vira=para onde salta"""
    a=np.array(a,float); b=np.array(b,float); return varre('perf',pf,[(a,vira),(b,vira)],m,pai=pai,uvm=.5)
def moldura(p,w,h,esp=.12,rot=0,tela=None,pai=None):
    v=vazio('mold',p,pai); v.rotation_euler=(0,0,rot); o,o2=OURO(),OURO2()
    for sx in (-1,1): caixa('m',(esp,.09,h+2*esp),(sx*(w/2+esp/2),0,0),o,pai=v,bis=.025); caixa('m2',(esp*.35,.12,h+.02),(sx*(w/2+esp*.18),0,0),o2,pai=v,bis=.012); caixa('m3',(esp*.3,.12,h+2*esp),(sx*(w/2+esp*.88),0,0),o2,pai=v,bis=.012)
    for sz in (-1,1): caixa('m',(w+2*esp,.09,esp),(0,0,sz*(h/2+esp/2)),o,pai=v,bis=.025); caixa('m2',(w+.02,.12,esp*.35),(0,0,sz*(h/2+esp*.18)),o2,pai=v,bis=.012); caixa('m3',(w+2*esp,.12,esp*.3),(0,0,sz*(h/2+esp*.88)),o2,pai=v,bis=.012)
    for sx in (-1,1):
        for sz in (-1,1): s=pedras('canto',np.array([[0,0,0.]]),np.array([esp*.62]),1,2,mat_=o,irr=(.1,.05)); s.parent=v; s.location=(sx*(w/2+esp/2),-.04,sz*(h/2+esp/2)-.02)
    if tela: t=mtex('tela_'+tela[0],tela[0],(1,1),rug=.5,esp=.3,tinta=tela[2] if len(tela)>2 else None) if isinstance(tela[0],str) else tela[0]; u0,v0,u1,v1=tela[1]; malha('tela',[(-w/2,-.01,-h/2),(w/2,-.01,-h/2),(w/2,-.01,h/2),(-w/2,-.01,h/2)],[(0,1,2,3)],t,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],pai=v)
    return v
def painel(x0,x1,y,h=1.05,face=-1,m=None,ex=0):
    """lambri de madeira com almofadas numa parede de frente para y=face"""
    m=m or mtex('lambri','dormente',(.7,.7),alt='dormente_alt',rug=.55,esp=.35,tinta='#B86E48',cor_mul=1.15); m2=mtex('lambri2','dormente',(.9,.9),alt='dormente_alt',rug=.5,esp=.4,tinta='#9A5638',cor_mul=1.05); L_=x1-x0; n=max(1,round(L_/.95)); w=L_/n
    caixa('lb',(L_,.06,h),((x0+x1)/2,y+face*.03,h/2),m,eixo=0,bis=0); caixa('rp',(L_,.10,.20),((x0+x1)/2,y+face*.05,.10),m2,eixo=0,bis=.02); caixa('tp',(L_,.13,.08),((x0+x1)/2,y+face*.06,h),m2,eixo=0,bis=.025)
    for i in range(n): x=x0+(i+.5)*w; caixa('al',(w*.74,.05,h*.56),(x,y+face*.065,h*.53),m2,eixo=2,bis=.022)
def quadros(L_,y=3.94):
    """[(x,z,w,h,(tex,(u0,v0,u1,v1),tinta))]"""
    for x,z,w,h,t in L_: moldura((x,y,z),w,h,.11,tela=t)
def galeria(larg=14.,fundo=4.,alt=5.6,luz_=1.,noite=False,quadro=True,porta_=True):
    fl=mtex('piso','parquet',(.42,.42),alt='parquet',fb=.25,rug=.30,esp=.5,tinta='#F4DCC8',cor_mul=1.15); pr=mtex('par','damasco_no' if noite else 'damasco_az',(.42,.42),alt='damasco_no' if noite else 'damasco_az',fb=.3,rug=.75,esp=.15,cor_mul=1.12); br=mat('sanca','#F4E6D0',rug=.7); mm=mtex('marm','marmore',(.5,.5),rug=.3,esp=.5)
    x=larg/2; malha('piso',[(-x-6,-9,0),(x+6,-9,0),(x+6,fundo,0),(-x-6,fundo,0)],[(0,1,2,3)],fl,[(-x-6,-9),(x+6,-9),(x+6,fundo),(-x-6,fundo)]); caixa('par',(larg+12,.2,alt),(0,fundo+.1,alt/2),pr,eixo=0,bis=0); painel(-x-6,x+6,fundo)
    perfil((-x-6,fundo,alt-.75),(x+6,fundo,alt-.75),[(0,0),(.06,.03),(.10,.12),(.22,.20),(.26,.34),(.42,.46),(.46,.60),(0,.62)],br); perfil((-x-6,fundo,1.10),(x+6,fundo,1.10),[(0,0),(.05,.02),(.05,.07),(0,.09)],OURO()); perfil((-x-6,fundo,alt-.92),(x+6,fundo,alt-.92),[(0,0),(.05,.02),(.05,.07),(0,.09)],OURO())
    for s in (-1,1):   # colunas de marmore
        X=s*(4.4); torno('col',[(.36,0),(.36,.14),(.30,.20),(.33,.28),(.25,.38),(.23,.6),(.21,alt-1.4),(.24,alt-1.3),(.22,alt-1.24),(.34,alt-1.0),(.36,alt-.8),(.36,alt-.7)],(X,fundo-.42,0),mm,n=36); caixa('plin',(.86,.86,.12),(X,fundo-.42,.06),mm,bis=.02); caixa('cap',(.9,.9,.14),(X,fundo-.42,alt-.72),OURO(),bis=.03)
    te=mat('teto','#FFF4E0',rug=.9); caixa('teto',(larg+12,1.8,.2),(0,fundo-.8,alt+.05),te,bis=0); caixa('espelho',(larg+12,.12,.9),(0,fundo-1.68,alt+.40),te,bis=0); caixa('teto2',(larg+12,8,.2),(0,fundo-8.9,alt+.45),te,bis=0); vd=mat('claraboia','#DCEBFF' if not noite else '#40508E',emi=.9 if not noite else .45); caixa('clar',(larg+12,3.4,.05),(0,fundo-3.3,alt+.35),vd,bis=0); [caixa('mont',(.09,3.4,.12),(-12+i*1.5,fundo-3.3,alt+.28),te) for i in range(17)]
def corda(xs,y,h=.98):
    m=OURO(); c=mat('veludo','#B01E30',rug=.8,esp=.1)
    for x in xs: torno('po',[(.17,0),(.17,.03),(.05,.07),(.03,.12),(.03,h-.08),(.05,h-.06),(.06,h),(.03,h+.05),(.001,h+.06)],(x,y,0),m,n=24)
    for a,b in zip(xs[:-1],xs[1:]): tubo('cd',[(a+(b-a)*t,y,h-.05-.22*4*t*(1-t)) for t in np.linspace(0,1,14)],.030,c,12)
def banco(p,w=1.7):
    m=mtex('lambri','dormente',(.7,.7),alt='dormente_alt',rug=.55,esp=.35,tinta='#B86E48',cor_mul=1.15); caixa('as',(w,.55,.14),(p[0],p[1],.46),mat('veludo2','#8E2030',rug=.85),bis=.05); caixa('ar',(w+.04,.58,.10),(p[0],p[1],.37),m,eixo=0,bis=.02); [caixa('pe',(.09,.09,.34),(p[0]+sx*(w/2-.1),p[1]+sy*.2,.17),m,bis=.02) for sx in (-1,1) for sy in (-1,1)]
def porta(p,w=1.15,h=2.25,K=None,cor='#8A5A3A',lado=1,rot=0):
    """porta com ferragens; K=[(q,angulo)]. devolve a folha"""
    v=vazio('porta',p); v.rotation_euler=(0,0,rot); m=mtex('pt'+cor,'tabuado9',(.7,.7),alt='tabuado9_alt',fb=.6,rug=.7,tinta=cor,cor_mul=2.0); f=mat('ferro_p','#3A3E4C',rug=.45,met=.6); g=mtex('marmp','marmore',(.6,.6),tinta='#D8C4B4',rug=.6)
    for sx in (-1,1): caixa('u',(.20,.40,h+.2),(sx*(w/2+.10),0,(h+.2)/2),g,pai=v,bis=.03)
    caixa('v',(w+.62,.44,.26),(0,0,h+.26),g,pai=v,bis=.04); d=vazio('dob',(-lado*w/2,-.06,0),v); caixa('f',(w,.08,h),(lado*w/2,0,h/2+.02),m,pai=d,eixo=2,bis=.015)
    for z in (.35,h*.5,h-.35): caixa('b',(w*.86,.11,.09),(lado*w*.46,0,z),f,pai=d,bis=.01); [cil('rb',.018,.13,(lado*(.12+i*w*.19),0,z),f,(math.pi/2,0,0),14,pai=d) for i in range(5)]
    caixa('fe',(.15,.13,.26),(lado*(w-.14),0,h*.46+.12),f,pai=d,bis=.015); mc=vazio('mac',(lado*(w-.14),-.09,h*.46+.18),d); torno('mac',[(.02,0),(.02,.06),(.055,.08),(.06,.12),(.03,.15),(.001,.155)],(0,0,0),OURO(),(math.pi/2,0,0),20,pai=mc); cil('bur',.022,.14,(lado*(w-.14),0,h*.46+.05),mat('pretob','#14101A'),(math.pi/2,0,0),12,pai=d)
    if K: chaves(d,'rotation_euler',[(q,(0,0,-lado*a)) for q,a in K])
    return d,mc
def bau(p,rot=0,K=None,s=1.):
    v=vazio('bau',p); v.rotation_euler=(0,0,rot); v.scale=(s,)*3; m=mtex('baum','tabuado9',(1.0,1.0),alt='tabuado9_alt',fb=.6,rug=.7,tinta='#A8683E',cor_mul=1.9); f=mat('ferrob','#D0A044',rug=.4,met=.55,esp=.7); i_=mat('dentrob','#6E1E34',rug=.95); w,d,h=1.35,.72,.58
    caixa('fr',(w,.05,h),(0,-d/2,h/2),m,eixo=0,pai=v); caixa('tr',(w,.05,h),(0,d/2,h/2),m,eixo=0,pai=v); [caixa('la',(.05,d,h),(s_*w/2,0,h/2),m,eixo=1,pai=v) for s_ in (-1,1)]; caixa('fu',(w,d,.04),(0,0,.04),i_,pai=v); caixa('fo',(w-.08,.02,h),(0,d/2-.04,h/2),i_,pai=v)
    for sx in (-1,0,1): caixa('ci',(.09,d+.07,h+.01),(sx*w*.36,0,h/2),f,pai=v,bis=.01) if False else (caixa('ci',(.09,.02,h),(sx*w*.36,-d/2-.03,h/2),f,pai=v,bis=.006),)
    for sx in (-1,1): caixa('cq',(.07,.07,h),(sx*w/2,-d/2,h/2),f,pai=v,bis=.012)
    t=vazio('tampa',(0,d/2,h),v); n=9; A=[(-d/2+math.cos(a)*d/2,math.sin(a)*.26) for a in np.linspace(0,math.pi,n)]; varre('tp',A+[(-d,-.02),(0,-.02)],[((-w/2-.01,0,0),(0,1,0)),((w/2+.01,0,0),(0,1,0))],m,pai=t); 
    for sx in (-1,1): malha('lt',[(sx*(w/2),y,z) for y,z in A],[tuple(range(n))],m,[(y,z) for y,z in A],pai=t)
    for sx in (-1,0,1): varre('ci',[(y*1.0-(.0),z+.012) for y,z in A]+[(y,z-.01) for y,z in A[::-1]],[((sx*w*.36-.045,0,0),(0,1,0)),((sx*w*.36+.045,0,0),(0,1,0))],f,pai=t)
    caixa('fch',(.14,.05,.18),(0,-d-.03,-.02),f,pai=t,bis=.012)
    if K: chaves(t,'rotation_euler',[(q,(a,0,0)) for q,a in K])
    return v,t
def cama(p,rot=0,cor='#4A78A8'):
    v=vazio('cama',p); v.rotation_euler=(0,0,rot); m=mtex('lambri','dormente',(.7,.7),alt='dormente_alt',rug=.55,esp=.35,tinta='#B86E48',cor_mul=1.15); co=mtex('colcha','lona',(1.2,1.2),rug=.95,tinta=cor,cor_mul=1.5)
    caixa('est',(1.05,2.0,.12),(0,0,.36),m,pai=v,eixo=1); caixa('col',(1.0,1.95,.24),(0,0,.52),mat('lencol','#F4EEE6',rug=.95),pai=v,bis=.08); caixa('cob',(1.10,1.35,.30),(0,-.32,.52),co,pai=v,bis=.10); caixa('tra',(.72,.40,.20),(0,.72,.70),mat('fronha','#FFFFFF',rug=.95),(.15,0,0),pai=v,bis=.09)
    for y,h in ((1.0,1.15),(-1.0,.72)): [torno('pc',[(.04,0),(.04,h),(.06,h+.03),(.05,h+.09),(.001,h+.11)],(sx*.52,y,0),m,n=16,pai=v) for sx in (-1,1)]; caixa('cb',(1.0,.05,h-.45),(0,y,h*.5+.18),m,pai=v,eixo=0)
    return v
