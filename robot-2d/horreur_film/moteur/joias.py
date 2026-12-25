# joias.py : objetos 3D de destaque, para ficar perto da lente (primeiro plano) e receber o foco. Tamanho em metros, um pouco maiores que o real
from kit import *
R90=(math.pi/2,0,0)
def LATAO(): return mat('latao_j','#E2AC44',rug=.26,met=.9,esp=.7)
def ACO(): return mat('aco_j','#8E96A8',rug=.28,met=.9,esp=.7)
def PRETO(): return mat('preto_j','#2C2A36',rug=.42,esp=.6)
def COURO(c='#7A4428'): return mtex('couro'+c,'lona',(9,9),alt='lona',fb=.25,rug=.55,esp=.45,tinta=c,cor_mul=1.25)
def MADE(t='#C08450'): return mtex('made'+t,'dormente',(2.2,2.2),alt='dormente_alt',fb=.5,rug=.55,esp=.4,tinta=t,cor_mul=1.25)
def VID(): return mat('vidro_j','#8EB8D8',rug=.06,esp=1.,emi=.10)
def no(p,rot=(0,0,0),s=1.,pai=None): v=vazio('j',p,pai); v.rotation_euler=rot; v.scale=(s,)*3; return v
def anel(R,r,p,m,rot=(0,0,0),pai=None,n=48,ar=0.,fim=2*math.pi): a=np.linspace(ar,fim,n); o=tubo('anel',[(R*math.cos(t),R*math.sin(t),0) for t in a],r,m,12,pai); o.location=p; o.rotation_euler=rot; return o
def binoculo(p,rot=(0,0,0),s=1.):
    v=no(p,rot,s); c=COURO('#4A3230'); l=LATAO()
    for x in (-.085,.085): torno('tb',[(.040,-.16),(.046,-.15),(.046,-.10),(.056,-.06),(.062,.02),(.070,.10),(.078,.13),(.078,.17),(.068,.17)],(x,0,.08),c,R90,40,pai=v); [torno('ar',[(r,z-.008),(r+.007,z-.006),(r+.007,z+.006),(r,z+.008)],(x,0,.08),l,R90,40,pai=v) for r,z in ((.077,.16),(.060,.0),(.045,-.13),(.040,-.165))]; cil('le',.068,.006,(x,-.158,.08),VID(),R90,36,pai=v); cil('lo',.036,.006,(x,.163,.08),VID(),R90,30,pai=v)
    cil('eixo',.014,.20,(0,.02,.085),l,R90,24,pai=v); cil('roda',.030,.035,(0,.07,.085),l,R90,28,pai=v,bis=.004); [caixa('pt',(.13,.022,.018),(0,y,.085),l,pai=v,bis=.004) for y in (-.05,.10)]; return v
def cartucho(p,rot=(0,0,0),s=1.):
    v=no(p,rot,s); torno('c',[(.001,0),(.030,0),(.030,.008),(.024,.012),(.024,.018),(.030,.024),(.029,.150),(.020,.178),(.020,.205)],(0,0,0),LATAO(),n=32,pai=v); torno('b',[(.019,.200),(.019,.225),(.014,.258),(.006,.282),(.001,.288)],(0,0,0),mat('cobre_j','#C46A3C',rug=.25,met=.9,esp=.7),n=32,pai=v); return v
def cartuchos(p,n=9,seed=1,s=1.,raio=.35):
    r=np.random.default_rng(seed); [cartucho((p[0]+r.uniform(-raio,raio),p[1]+r.uniform(-raio,raio)*.7,p[2]+.030*s),(math.pi/2,0,r.uniform(0,6.28)),s) for _ in range(n)]
def lampiao(p,rot=(0,0,0),s=1.,luz_=30):
    v=no(p,rot,s); m=mat('verdelamp','#2F6A58',rug=.4,met=.4,esp=.6); l=LATAO(); torno('b',[(.001,0),(.105,0),(.112,.02),(.105,.085),(.070,.105),(.050,.115)],(0,0,0),m,n=44,pai=v); torno('q',[(.052,.112),(.056,.12),(.056,.14),(.045,.15)],(0,0,0),l,n=36,pai=v); g=torno('vid',[(.050,.145),(.078,.20),(.080,.25),(.052,.32)],(0,0,0),mat('globo_j','#FFE2A0',rug=.1,esp=1.,emi=1.1),n=40,pai=v); torno('t',[(.058,.315),(.075,.325),(.060,.35),(.030,.37),(.030,.40),(.050,.41),(.001,.43)],(0,0,0),m,n=40,pai=v)
    [tubo('ar',[(x,0,.09),(x*1.12,0,.20),(x*1.0,0,.34),(x*.6,0,.39)],.007,l,10,v) for x in (-.105,.105)]; [anel(.088,.0045,(0,0,z),l,pai=v) for z in (.19,.27)]; anel(.12,.006,(0,0,.38),l,R90,v,30,0,math.pi)
    if luz_: luz(tuple(np.array(p)+[0,0,.24*s]),luz_*s*s,'#FFB850',.05,True)
    return v
def cantil(p,rot=(0,0,0),s=1.):
    v=no(p,rot,s); c=COURO('#A88A54'); torno('c',[(.001,-.045),(.10,-.045),(.135,-.028),(.145,0),(.135,.028),(.10,.045),(.001,.045)],(0,0,.145),c,R90,48,pai=v); anel(.137,.007,(0,-.030,.145),COURO('#6A3E26'),R90,v); anel(.137,.007,(0,.030,.145),COURO('#6A3E26'),R90,v); torno('g',[(.026,.27),(.026,.31),(.034,.312),(.034,.345),(.001,.352)],(0,0,0),ACO(),n=28,pai=v); tubo('al',[(-.145,0,.14),(-.21,0,.22),(-.16,.03,.40),(.05,.05,.44),(.20,.03,.34),(.145,0,.14)],.010,COURO('#6A3E26'),10,v); return v
def chapeu(p,rot=(0,0,0),s=1.,cor='#A98A5C',fita='#6A2A2A'):
    v=no(p,rot,s); m=COURO(cor); torno('ch',[(.001,.150),(.06,.158),(.105,.150),(.128,.10),(.138,.02),(.142,.008),(.20,.0),(.265,.012),(.268,.018),(.20,.008),(.14,.016)],(0,0,0),m,n=56,pai=v); torno('f',[(.139,.018),(.143,.018),(.140,.052),(.136,.052)],(0,0,0),mat('fita'+fita,fita,rug=.7),n=48,pai=v); return v
def medalha(p,rot=(0,0,0),s=1.):
    v=no(p,rot,s); l=LATAO(); torno('d',[(.001,.012),(.070,.012),(.078,.016),(.086,.014),(.088,0),(.086,-.012),(.001,-.012)],(0,0,.10),l,R90,56,pai=v); S5=[]; [S5.append((math.sin(a)*r_,-.016,.10+math.cos(a)*r_)) for a,r_ in [(i*math.pi/5,(.052,.022)[i%2]) for i in range(10)]]; malha('es',S5+[(0,-.030,.10)],[(i,(i+1)%10,10) for i in range(10)],l,pai=v); anel(.016,.004,(0,0,.200),l,R90,v); k=.052
    [malha('ft',[(x0,0,.212),(x1,0,.212),(x1,.004,.36),(x0,.004,.36)],[(0,1,2,3)],mat('ft'+c,c,rug=.75),pai=v) for x0,x1,c in ((-k,-k*.4,'#2A4E9A'),(-k*.4,k*.4,'#E8D9B8'),(k*.4,k,'#B02A34'))]; caixa('br',(.12,.018,.022),(0,0,.365),l,pai=v,bis=.005); return v
def relogio(p,rot=(0,0,0),s=1.,hora=(10,9)):
    v=no(p,rot,s); l=LATAO(); torno('cx',[(.001,-.022),(.092,-.022),(.108,-.012),(.112,0),(.108,.014),(.098,.022),(.092,.018)],(0,0,0),l,R90,64,pai=v); cil('mo',.094,.004,(0,-.014,0),mat('esmalte','#FBF6EA',rug=.25,esp=.6),R90,56,pai=v)
    for i in range(60): a=i*math.pi/30; g=i%5==0; caixa('tr',(.006 if g else .0022,.002,.014 if g else .006),(math.sin(a)*.082,-.0175,math.cos(a)*.082),PRETO(),(0,a,0),pai=v,bis=0)
    h=(hora[0]+hora[1]/60)*math.pi/6; m_=hora[1]*math.pi/30; ps=[]; 
    for a,L_,w in ((h,.048,.009),(m_,.070,.006)): e=no((0,-.020,0),(0,a,0),1.,v); caixa('pt',(w,.002,L_),(0,0,L_/2-.006),mat('azulp','#22345E',rug=.3,met=.5),pai=e,bis=0); ps.append(e)
    cil('pn',.007,.008,(0,-.021,0),l,R90,20,pai=v); torno('co',[(.012,.110),(.012,.120),(.020,.124),(.020,.146),(.001,.150)],(0,0,0),l,n=24,pai=v); anel(.026,.0055,(0,0,.168),l,R90,v); return v,ps
def corrente(pts,p=(0,0,0),pai=None,m=None,r=.012,e=.0032):
    P=np.array(pts,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=int(L[-1]/(r*1.55)); m=m or LATAO()
    for i in range(n): s_=L[-1]*(i+.5)/n; a,b=[np.array([np.interp(x,L,P[:,k]) for k in range(3)]) for x in (s_-.004,s_+.004)]; o=anel(r*.72,e,tuple((a+b)/2+np.array(p)),m,pai=pai,n=18); o.scale=(1.35,1,1); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(b-a).to_track_quat('X','Z')@Quaternion((1,0,0),(i%2)*math.pi/2)
def chave(p,rot=(0,0,0),s=1.,m=None):
    v=no(p,rot,s); m=m or LATAO(); anel(.046,.010,(0,0,.22),m,R90,v); anel(.016,.007,(0,0,.262),m,R90,v,24); torno('h',[(.010,-.02),(.013,.0),(.010,.02),(.010,.14),(.018,.15),(.012,.16),(.012,.175)],(0,0,0),m,n=24,pai=v); [caixa('d',(.045,.012,h),(.030,0,z),m,pai=v,bis=.002) for h,z in ((.016,-.006),(.012,.018),(.018,.040))]; return v
def molho(p,n=5,s=1.):
    v=no(p,s=s); anel(.075,.006,(0,0,0),ACO(),R90,v)
    for i in range(n): a=(i-(n-1)/2)*.30; c=chave((math.sin(a)*.075+math.sin(a)*.27,.012*(i-2),-math.cos(a)*.075-math.cos(a)*.262),(0,-a,0),1.,(LATAO(),ACO())[i%2]); c.parent=v
    return v
def cadeado(p,rot=(0,0,0),s=1.):
    v=no(p,rot,s); l=LATAO(); caixa('c',(.20,.075,.17),(0,0,.085),l,pai=v,bis=.022); caixa('c2',(.205,.080,.022),(0,0,.150),mat('ferro_j','#5A4A4E',rug=.45,met=.8,esp=.6),pai=v,bis=.004); tubo('g',[(-.062,0,.16),(-.062,0,.25)]+[(-.062*math.cos(t),0,.25+.062*math.sin(t)) for t in np.linspace(0,math.pi,14)]+[(.062,0,.25),(.062,0,.16)],.015,ACO(),16,v); cil('fu',.016,.006,(0,-.040,.080),PRETO(),R90,20,pai=v); caixa('fu2',(.011,.006,.034),(0,-.040,.060),PRETO(),pai=v,bis=0); [cil('rb',.009,.010,(x,-.038,z),l,R90,14,pai=v) for x in (-.080,.080) for z in (.025,.125)]; return v
def engrenagem(p,R=.25,n=18,esp=.06,rot=R90,m=None,pai=None,raios=5):
    v=no(p,rot,1.,pai); m=m or LATAO(); a=np.linspace(0,2*np.pi,n*8,endpoint=False); f=(a*n/(2*np.pi))%1; r=np.where((f>.12)&(f<.55),R*1.0,R*.86); r=np.convolve(np.r_[r[-2:],r,r[:2]],[.1,.2,.4,.2,.1],'valid'); N=len(a); ri=R*.66; V=np.concatenate([np.c_[np.cos(a)*q,np.sin(a)*q,np.full(N,z)] for q,z in ((r,-esp/2),(r,esp/2),(np.full(N,ri),esp/2),(np.full(N,ri),-esp/2))]); F=np.array([(j*N+i,j*N+(i+1)%N,((j+1)%4)*N+(i+1)%N,((j+1)%4)*N+i) for j in range(4) for i in range(N)]); bisel(malha('eng',V,F,m,pai=v),.004,2,35); torno('cub',[(R*.07,-esp*.8),(R*.20,-esp*.8),(R*.22,-esp*.6),(R*.22,esp*.6),(R*.20,esp*.8),(R*.07,esp*.8)],(0,0,0),m,n=36,pai=v); cil('ei',R*.075,esp*2.6,(0,0,0),ACO(),n=24,pai=v,bis=.004)
    for k in range(raios): t=k*2*math.pi/raios; caixa('ra',(R*.52,R*.12,esp*.5),(math.cos(t)*R*.44,math.sin(t)*R*.44,0),m,(0,0,t),pai=v,bis=.006)
    return v
def helice(p,rot=(0,0,0),s=1.,pai=None):
    v=no(p,rot,s,pai); m=MADE('#B8743C'); n=26; V=[]
    for lado in (1,-1):
        V=[]; T=np.linspace(0,1,n)
        for t in T: x=.03+.62*t; w=.045+.055*math.sin(math.pi*min(1,t*1.12)**.8)*(1-.35*t); g=math.radians(52*(1-t)+14); e=.020*(1-.7*t); C_=[(-w,-e*.2),(-w*.4,e),(w*.3,e),(w,0),(w*.3,-e*.6),(-w*.4,-e*.6)]; V+=[(lado*x,(a*math.sin(g)+b*math.cos(g)),lado*(a*math.cos(g)-b*math.sin(g))) for a,b in C_]
        F=[(i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j) for i in range(n-1) for j in range(6)]+[tuple(range((n-1)*6,n*6))]; malha('pa',V,F,m,[(q*.3,w_*.3) for f in F for q,w_ in [(k//6*.1,k%6*.1) for k in f]],True,pai=v)
    torno('cu',[(.001,-.07),(.03,-.066),(.05,-.04),(.055,0),(.05,.03),(.001,.035)],(0,0,0),LATAO(),R90,36,pai=v); return v
def lupa(p,rot=(0,0,0),s=1.): v=no(p,rot,s); anel(.11,.012,(0,0,.30),LATAO(),R90,v,64); cil('l',.105,.006,(0,0,.30),mat('lente_j','#D6ECF8',rug=.03,esp=1.,emi=.15),R90,56,pai=v); torno('cb',[(.012,.185),(.020,.17),(.022,.15),(.018,.05),(.022,-.02),(.001,-.035)],(0,0,0),MADE('#7A4028'),n=28,pai=v); return v
def moedas(p,L_=((0,0,7),(.13,.03,4),(-.12,.05,10),(.04,-.12,3)),s=1.):
    v=no(p,s=s); r=np.random.default_rng(3)
    for x,y,n in L_: [torno('m',[(.001,.004),(.046,.004),(.050,.007),(.054,.006),(.054,-.006),(.001,-.006)],(x+r.uniform(-.006,.006),y+r.uniform(-.006,.006),.007+i*.0135),LATAO(),n=36,pai=v) for i in range(n)]
    return v
def camera_antiga(p,rot=(0,0,0),s=1.,tripe=1.25):
    v=no(p,rot,s); w=MADE('#A8643A'); l=LATAO(); f=COURO('#3A2A3A'); z=tripe+.14; caixa('co',(.34,.16,.30),(0,.14,z),w,pai=v,bis=.012)
    for i in range(9): caixa('fo',(.28-.006*i,.016,.25-.006*i),(0,.05-i*.022,z),f,pai=v,bis=.006); caixa('fi',(.265-.006*i,.012,.235-.006*i),(0,.039-i*.022,z),f,pai=v,bis=.004)
    caixa('fr',(.27,.035,.26),(0,-.16,z),w,pai=v,bis=.010); torno('le',[(.075,-.02),(.082,0),(.070,.012),(.062,.07),(.072,.085),(.072,.12),(.060,.12)],(0,-.17,z),l,R90,44,pai=v); cil('vi',.060,.008,(0,-.270,z),VID(),R90,40,pai=v); [cil('pf',.016,.03,(x,-.185,z+.09),l,R90,18,pai=v) for x in (-.10,.10)]; caixa('ba',(.30,.40,.03),(0,-.02,z-.165),w,pai=v,bis=.008); [tubo('tr',[(x*.1,y*.1,z-.18),(x,y,0)],.020,w,12,v) for x,y in ((-.36,-.22),(.36,-.22),(0,.42))] if tripe else None; return v
def rolo_corda(p,R=.20,s=1.):
    v=no(p,s=s); m=mtex('corda_j','lona',(6,6),alt='lona',fb=.6,rug=.95,tinta='#E0B878',cor_mul=1.4); P=[((R+.030*math.sin(t*.37))*math.cos(t),(R+.030*math.sin(t*.37))*math.sin(t),.03+.0085*t) for t in np.linspace(0,2*math.pi*5.3,230)]; tubo('rc',P,.028,m,14,v); return v
def ferradura(p,rot=(0,0,0),s=1.): v=no(p,rot,s); return v
def flor(p,s=1.,cor='#E8524A',seed=1):
    import verde as VD; r=np.random.default_rng(seed); v=no(p,s=s); h=r.uniform(.22,.34); tubo('ha',[(0,0,0),(.01,.01,h*.5),(.03,.0,h)],.006,mat('hastef','#4E7A3A',rug=.7),8,v); pt=mat('pet'+cor,cor,rug=.6); [torno('p',[(.001,-.03),(.014,-.018),(.017,0),(.012,.018),(.001,.024)],(.03+math.cos(a)*.030,math.sin(a)*.030,h+.004),pt,(0,1.25,a),12,pai=v) for a in np.linspace(0,6.28,9)[:-1]]; torno('mi',[(.001,-.01),(.018,-.004),(.016,.012),(.001,.016)],(.03,0,h+.008),mat('miolo','#F2C23E',rug=.8),n=16,pai=v); return v
def frente(tipo,L_,seed=1):
    """mato alto rente a lente, para a camera passar por tras"""
    import verde as VD
    P=np.array([(x,y,0) for x,y,*_ in L_],float); h=np.array([q[2] if len(q)>2 else .5 for q in L_]); pal={'seco':('#C9A650','#A8964A','#DCC070','#8A9450'),'verde':('#5E8E3E','#7AAA4C','#4A7434','#9CC05E'),'trigo':('#D99A32','#FFD873','#B87A28','#F0B848')}[tipo]; return VD.capim(P,h,seed,pal,(26,44),.010,.09)
