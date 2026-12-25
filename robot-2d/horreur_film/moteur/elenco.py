# elenco.py : personagens das quatro historias (somados ao elenco base de bonecos.py)
import bonecos as B; from bonecos import *
KK=('#C2A468','#A5874E','#8B7040','#5E4A2A')
def slouch(c,p): redondo(c,p,('#C9A468','#EACB92','#8E6E3C'),faixa='#7A2A24',ab=.60,cp=.385,h=.300,curl=.075)
def panama(c,p): redondo(c,p,('#EFE4C8','#FFF9E8','#C4B48E'),faixa='#1E1B22',ab=.585,cp=.375,h=.235,curl=.060)
def capa(c,p): plana(c,p,('#3E5C86','#6484B0','#263C5E'))
B.HAT.update(slouch=slouch,panama=panama,capazul=capa); B.YH.update(slouch=-.315,panama=-.325,capazul=-.300)
def uni(c,w,h,t,k):
    simples(c,w,h,t,k,KK,cinto='#5A3A24',bolso=True,botoes='#E8CF8A'); a,b=w
    if not k: x=t*.6; q=pol([(-a*.9,-.02),(-a*.55,-.06),(b*.95,.72*h),(b*.70,.76*h)]); c.drawPath(q,F('#6B4428')); c.drawPath(q,S(.014)); g=pol([(x-.07,-.05),(x+.07,-.05),(x,.10)]); c.drawPath(g,F('#8B7040')); c.drawPath(g,S(.014))
def unif(cor,faixa,cinto):
    def f(c,w,h,t,k):
        simples(c,w,h,t,k,cor,cinto=cinto,bolso=True,botoes='#FFDF7A'); a,b=w
        if not k: x=t*.6; q=pol([(-a*.9,-.02),(-a*.55,-.06),(b*.95,.72*h),(b*.70,.76*h)]); c.drawPath(q,F(faixa)); c.drawPath(q,S(.014)); g=pol([(x-.07,-.05),(x+.07,-.05),(x,.10)]); c.drawPath(g,F(cor[0])); c.drawPath(g,S(.014))
    return f
AZM=unif(('#6C9CF0','#3468D8','#2650AE','#16306E'),'#F6F0E4','#8A3A24'); VDM=unif(('#6CC878','#3A9E54','#2C7E42','#1A5229'),'#8A4A2A','#5A3420')
def macacao(c,w,h,t,k):
    a,b=w; c.drawPath(ret(-b*1.2,-.35,b*1.2,h*1.2),F('#D8CFC0',1,gl((-b,0),(b,0),['#F2ECE0','#D8CFC0','#A89C8C'],None))); q=pol([(-b*1.2,.40*h),(b*1.2,.40*h),(b*1.2,h*1.2),(-b*1.2,h*1.2)]); c.drawPath(q,F('#3E68A4',1,gl((-b,0),(b,0),['#6088C2','#3E68A4','#27467A'],None))); c.drawPath(q,S(.020)); x=t*.6
    if not k: g=ret(x-.15,.14*h,x+.15,.46*h,.02); c.drawPath(g,F('#4470AE')); c.drawPath(g,S(.018))
    for s in (-1,1): c.drawLine(x+s*.13,.16*h,x+s*.17,-.1,S(.062)); c.drawLine(x+s*.13,.16*h,x+s*.17,-.1,S(.038,'#4470AE')); (botao(c,x+s*.12,.18*h,.020,'#EBC552') if not k else None)
def avental(c,w,h,t,k):
    a,b=w; c.drawPath(ret(-b*1.2,-.35,b*1.2,h*1.3),F('#F1EDE6',1,gl((-b,0),(b,0),['#FFFFFF','#F3EFE9','#DAD3DA','#ADA4B8'],[0,.30,.66,1]))); x=t*.6; c.drawLine(x,.02,x,h,S(.014,'#A79CAE')); [botao(c,x+.02,y*h,.017,'#D8D0DC') for y in (.16,.34,.52,.70)]
    for s in (-1,1): g=ret(x+s*.17-.06,.62*h,x+s*.17+.06,.80*h,.01); c.drawPath(g,S(.013,'#A79CAE'))
    [c.drawPath(cur([(u*b,.55*h),(u*b*1.06,.78*h),(u*b*1.1,h)]),S(.011,'#C4BAC8',.8)) for u in (-.7,-.3,.35,.72)]
def listra(c,w,h,t,k):
    terno(c,w,h,t,k,('#5A5A78','#3E3E5A','#30304A','#1E1E32')); a,b=w; x0=t*.6
    for u in np.arange(-.42,.45,.07):
        if k or abs(u-x0)>.15: c.drawLine(u,.0,u*1.05,h,S(.006,'#A9A9C8',.5))
def casaca_v(c,w,h,t,costas,cor=('#F0565A','#D8262F','#C41E28','#8A121E'),col='#F2B632'):
    a,b=w; c.drawPath(ret(-b*1.2,-.35,b*1.2,h*1.2),F(cor[1],1,gl((-b,0),(b,0),list(cor),[0,.25,.62,1]))); e=cor[3]
    if costas: c.drawPath(cur([(-t*.5,.02),(-t*.5-.02,.5*h),(-t*.5,h)]),S(.016,e)); [c.drawPath(cur([(s*.22-t*.4,.03),(s*.18-t*.4,.45*h),(s*.13-t*.4,.80*h)]),S(.012,e)) for s in (-1,1)]; [botao(c,s*.07-t*.5,.78*h,.024,'#EBC552') for s in (-1,1)]; return
    x=t*.6; q=pol([(x-.105,-.04),(x+.105,-.04),(x+.092,.38*h),(x,.53*h),(x-.092,.38*h)]); c.drawPath(q,F('#FFFFFF')); g=pol([(x-.097,.16*h),(x+.097,.16*h),(x+.092,.38*h),(x,.53*h),(x-.092,.38*h)]); c.drawPath(g,F(col)); c.drawPath(q,S(.018)); [botao(c,x,y*h,.013,'#7A4A1E') for y in (.25,.34,.43)]
    for s in (-1,1): g=pol([(x+s*.095,-.04),(x+s*.205,.05),(x+s*.175,.16*h),(x+s*.215,.19*h),(x+s*.012,.56*h),(x+s*.090,.38*h)]); c.drawPath(g,F(cor[2])); c.drawPath(g,S(.018))
    for y in (.66,.82): [botao(c,x+s*.120,y*h,.027,'#EBC552') for s in (-1,1)]
    corrente(c,(x+.03,.58*h),(x+.245,.60*h),.045,11)
def bigode(c,ch,p):
    cor,k,tp=ch.bigode; x=(p.vira or 0)*1.12; y=.150+(p.sobe or 0)*.8; c.save(); c.translate(x,y); c.scale(k,k*float((p.reb or (1,1))[1])**.5)
    if tp=='guidao': L=[[(0,-.01),(s*.07,.012),(s*.15,.018),(s*.215,-.045)] for s in (-1,1)]; W_=[.050,.062,.040,.010]
    elif tp=='escova': L=[[(0,-.005),(s*.05,.004),(s*.105,.026)] for s in (-1,1)]; W_=[.052,.058,.030]
    else: L=[[(0,-.02),(s*.08,.005),(s*.15,.055),(s*.17,.100)] for s in (-1,1)]; W_=[.060,.085,.060,.018]
    for l in L: traco(c,l,[w+.026 for w in W_],TR)
    for l in L: traco(c,l,W_,cor)
    c.restore()
B.bigode=bigode
EL.update(
 major=D(cab='#8A5A34',cab2='#5E3A1E',chapeu='slouch',roupa=AZM,w=(.300,.395),h=.98,perna=.13,bigode=('#7A4A26',1.15,'guidao')),
 sold=D(cab='#A8683A',cab2='#7E4A26',chapeu='slouch',roupa=VDM,w=(.235,.300),h=.86,perna=.10),
 sold2=D(cab='#4E3A30',cab2='#33241E',chapeu='slouch',roupa=VDM,w=(.250,.320),h=.92,perna=.11),
 fazend=D(cab='#C9B08A',cab2='#94784E',chapeu='aba',roupa=macacao,w=(.265,.350),h=.92,perna=.11,barba=None),
 dumont=D(cab='#3A2A24',cab2='#221814',chapeu='panama',roupa=listra,w=(.225,.285),h=.90,perna=.10,bigode=('#33241E',.92,'escova')),
 juiz=D(cab='#CFCACF',cab2='#A09AA4',chapeu='cartola',roupa=lambda *a:casaca(*a),w=(.300,.420),h=.98,perna=.13,bigode=('#D9D6D8',1.2,'morsa')),
 juiz2=D(cab='#6C6872',cab2='#444048',chapeu='coco',roupa=lambda *a:terno(*a),w=(.24,.30),h=1.02,perna=.10,bigode=('#5E5862',.95,'guidao')),
 mec=D(cab='#94683C',cab2='#5C3E22',chapeu='capazul',roupa=macacao,w=(.25,.32),h=.90,perna=.11),
 vinc=D(cab='#2E2428',cab2='#1C1418',chapeu=None,roupa=avental,w=(.255,.345),h=1.02,perna=.11,bigode=('#2A2024',1.12,'guidao'),topo=-.262),
 vinct=D(cab='#2E2428',cab2='#1C1418',chapeu=None,roupa=lambda *a:terno(*a,cor=('#FFD868','#F2B32E','#C98A18','#80520C')),w=(.255,.335),h=.98,perna=.11,bigode=('#2A2024',1.12,'guidao'),topo=-.262),
 guarda=D(cab='#6C6872',cab2='#444048',chapeu='quepe',roupa=farda,w=(.290,.385),h=.94,perna=.12,bigode=('#6A646E',1.15,'morsa')),
 encan=D(cab='#94683C',cab2='#5C3E22',chapeu='capazul',roupa=macacao,w=(.27,.36),h=.90,perna=.12),
 otis=D(cab='#5A3E2C',cab2='#38261A',chapeu='cartola',roupa=casaca_v,w=(.270,.350),h=1.0,perna=.12,barba='#7A5638',barbat=['#A47A52','#7A5638','#4E3420']),
 ajud=D(cab='#8A5C3A',cab2='#5E3C24',chapeu='cocom',roupa=lambda *a:simples(*a,cor=('#4CC8A8','#1FA383','#178468','#0E5442'),cinto='#3A2A24'),w=(.27,.35),h=.92,perna=.12,bigode=('#6A4426',1.1,'escova')),
 moderna=D(cab='#5A3424',cab2='#3A2018',chapeu='coque',roupa=lambda *a:vestido(*a,cor=('#F2A04A','#DD7A2E','#BE5E22','#84380F')),w=(.22,.34),h=1.05,perna=.10,sino=1),
)
# os tres que riem do Otis: cada um com a sua cor, longe do vermelho dele e do chao
EL['riso1']=D(EL['juiz2'],roupa=lambda *a:terno(*a,cor=('#A06AD8','#7A44B8','#5E3296','#3C1E66')))
EL['riso2']=D(EL['magn'],roupa=lambda *a:casaca_v(*a,cor=('#4AA8E8','#2280C8','#1A64A2','#0E3E6A'),col='#F4F0E6'))
EL['trab1']=D(EL['marrom'],roupa=lambda *a:simples(*a,cor=('#5CB4F0','#2E8FD8','#2070B0','#124672')))
EL['trab2']=D(EL['op'],roupa=lambda *a:simples(*a,cor=('#FFDC6A','#F4BE2C','#D09A18','#8A620A'),cinto='#4A3A24'))
EL['riso3']=D(EL['leitor2'],roupa=lambda *a:terno(*a,cor=('#6CC86A','#3E9E48','#2F7E3A','#1C5426')))

# guarda de vermelho: mesma farda e mesmo quepe, com o azul trocado
import inspect as _in
def _troca(fn,M,nome):
    t=_in.getsource(fn)
    for a,b in M.items(): t=t.replace(a,b)
    d=vars(B); loc={}; exec(t,d,loc); f=list(loc.values())[0]; d[fn.__name__]=fn; setattr(B,nome,f); return f
VMF={'#2C5294':'#C8302E','#4A76C2':'#F0655A','#305A9E':'#D83A36','#2A4E8C':'#B82A2C','#1E3868':'#741820','#1C3260':'#6E161C','#5C86C6':'#F08A78','#2C4E92':'#C8302E','#3E66B2':'#F0655A','#213C74':'#8A1E22'}
farda_v=_troca(B.farda,VMF,'farda_v'); quepe_v=_troca(B.quepe,VMF,'quepe_v'); B.HAT['quepev']=quepe_v; B.YH['quepev']=B.YH.get('quepe',-.3)
EL['guarda']=D(EL['guarda'],roupa=farda_v,chapeu='quepev')
EL['dumont']=D(EL['dumont'],roupa=lambda *a:terno(*a,cor=('#F2606A','#D8303E','#B02232','#6A1220')))
for k in ('eng','chefe','chefeblk','chefecareca','barbacostas','funccostas','magnpreto','magnsol'): EL.pop(k,None)
