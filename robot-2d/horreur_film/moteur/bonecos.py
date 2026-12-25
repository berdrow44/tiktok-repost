# elenco proprio desenhado em vetor (skia). Unidade = diametro da cabeca; origem = centro da cabeca; y para baixo.
import skia, numpy as np, math
TR='#3A2B33'; E=.047
def hx(h,a=1.0): h=h.lstrip('#'); return skia.Color(int(h[:2],16),int(h[2:4],16),int(h[4:6],16),int(round(255*max(0,min(1,a)))))
def F(c='#FFFFFF',a=1.0,sh=None):
    p=skia.Paint(AntiAlias=True,Color=hx(c,a))
    if sh: p.setShader(sh)
    return p
def S(w=E,c=TR,a=1.0,reta=False): return skia.Paint(AntiAlias=True,Color=hx(c,a),Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kButt_Cap if reta else skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join)
def gl(a,b,cs,ps=None): return skia.GradientShader.MakeLinear([skia.Point(*a),skia.Point(*b)],[hx(c) if isinstance(c,str) else hx(*c) for c in cs],ps)
def gr(c,r,cs,ps=None): return skia.GradientShader.MakeRadial(skia.Point(*c),r,[hx(k) if isinstance(k,str) else hx(*k) for k in cs],ps)
def pol(P,fecha=True):
    p=skia.Path(); p.moveTo(*map(float,P[0])); [p.lineTo(*map(float,q)) for q in P[1:]]
    if fecha: p.close()
    return p
def cur(P,fecha=False,t=.5):
    """curva suave (Catmull-Rom) que passa pelos pontos"""
    P=[np.array(q,float) for q in P]; n=len(P); p=skia.Path(); p.moveTo(*P[0])
    for i in range(n if fecha else n-1):
        a=P[(i-1)%n] if (fecha or i>0) else P[0]; b=P[i]; c=P[(i+1)%n]; d=P[(i+2)%n] if (fecha or i<n-2) else P[-1]; c1=b+(c-a)*t/3*1.0; c2=c-(d-b)*t/3*1.0; p.cubicTo(*c1,*c2,*c)
    if fecha: p.close()
    return p
def el(x,y,rx,ry): p=skia.Path(); p.addOval(skia.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry)); return p
def ret(x0,y0,x1,y1,r=0): p=skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(x0,y0,x1,y1),r,r); return p
def casco(P):
    P=sorted(map(tuple,np.round(P,5))); 
    def meia(Q):
        h=[]
        for p in Q:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0: h.pop()
            h.append(p)
        return h
    a,b=meia(P),meia(P[::-1]); return a[:-1]+b[:-1]
def traco(c,P,W,cor='#2E2028',a=1.0,n=26):
    """traco de largura variavel (pincel): passa suave pelos pontos P com as larguras W"""
    P=np.array(P,float); W=np.array(W,float); m=len(P); u=np.linspace(0,m-1,n); i=np.clip(u.astype(int),0,m-2); f=(u-i)[:,None]; A=P[np.maximum(i-1,0)]; B=P[i]; C=P[i+1]; E_=P[np.minimum(i+2,m-1)]
    Q=.5*(2*B+(C-A)*f+(2*A-5*B+4*C-E_)*f**2+(3*B-A-3*C+E_)*f**3); w=np.interp(u,np.arange(m),W)/2; d=np.gradient(Q,axis=0); d/=np.hypot(*d.T)[:,None]+1e-9; N=np.c_[-d[:,1],d[:,0]]*w[:,None]; c.drawPath(pol(np.r_[Q+N,(Q-N)[::-1]]),F(cor,a)); [c.drawPath(el(*Q[k],w[k],w[k]),F(cor,a)) for k in (0,-1)]
def torto(P,amp=.008,passo=.034,sem=1.0,fecha=True):
    """borda recortada a mao: subdivide o contorno e desloca de leve, sempre igual"""
    P=[np.array(p,float) for p in P]; O=[]; k=0; m=len(P)
    for i in range(m if fecha else m-1):
        a,b=P[i],P[(i+1)%m]; L=np.hypot(*(b-a)); z=max(1,int(L/passo)); nn=np.array([-(b-a)[1],(b-a)[0]])/(L+1e-9)
        for j in range(z): O.append(a+(b-a)*j/z+nn*(amp*(math.sin(k*2.31+sem)+.8*math.sin(k*3.97+sem*2.3)) if j else 0)); k+=1
    if not fecha: O.append(P[-1])
    return O
REG=[]; CLIPE=[None]; TAM=[]
def SOMB(a=.46,r=.020): p=F('#2A0F2E',a); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,r)); return p
class D(dict):
    __getattr__=lambda s,k: s.get(k); __setattr__=dict.__setitem__
# ------------------------------------------------------------------ rosto
def olho(c,t,x,y,s,g=(0,0),inc=0,k=1.0,pu=.031):
    """s=-1 olho esquerdo, +1 direito; inc = inclinacao da palpebra (graus, positivo = bravo)"""
    c.save(); c.translate(x,y); c.scale(k,k); T='#2E2028'
    if t=='sono':   # palpebra a meio caminho (1 quadro antes/depois da piscada)
        c.rotate(s*-inc); c.drawPath(el(g[0]*.03,.036,.050,.030),F(T)); traco(c,[(s*.092,-.001),(s*.050,-.009),(0,-.009),(-s*.050,-.009),(-s*.088,-.004)],[.016,.027,.030,.030,.022],T)
    elif t=='lido':
        c.rotate(-s*inc if False else s*-inc); c.save(); c.clipRect(skia.Rect.MakeLTRB(-.2,-.010,.2,.3),doAntiAlias=True); c.drawPath(el(g[0]*.03,.026,.049,.068),F(T)); c.restore(); traco(c,[(s*.092,-.001),(s*.050,-.009),(0,-.009),(-s*.050,-.009),(-s*.088,-.004)],[.016,.027,.030,.030,.022],T)
    elif t=='anel': c.drawPath(el(0,0,.102,.102),F('#FFFFFF')); c.drawPath(el(0,0,.102,.102),S(.025,T)); c.drawPath(el(g[0]*.045,g[1]*.045,pu,pu),F(T))
    elif t=='meio': c.drawPath(el(0,.004,.100,.046),F('#FFFFFF')); c.save(); c.clipPath(el(0,.004,.100,.046),doAntiAlias=True); c.drawPath(el(g[0]*.045,.004+g[1]*.02,pu,pu),F(T)); c.restore(); c.drawPath(el(0,.004,.100,.046),S(.024,T))
    elif t=='dorme': p=skia.Path(); p.moveTo(-.076,-.010); p.quadTo(0,.026,.076,-.010); c.drawPath(p,S(.031,T))
    elif t=='ponto': c.drawPath(el(g[0]*.02,g[1]*.02,.047,.063),F(T))
    elif t=='pontinho': c.drawPath(el(0,.006,.046,.028),F(T))
    elif t=='feliz': p=skia.Path(); p.moveTo(-.076,.022); p.cubicTo(-.045,-.045,.045,-.045,.076,.022); c.drawPath(p,S(.031,T))
    elif t=='fecho': c.drawLine(-.080,.004,.080,.004,S(.031,T))
    elif t=='cerrado': c.drawLine(-.072,.020*s,.072,-.020*s,S(.031,T))
    elif t=='xis': traco(c,[(s*.086,.006),(s*.020,-.010),(-s*.072,.020)],[.022,.030,.026],T)
    c.restore()
def sobr(c,x,y,s,inc=0,curva=.03,w=.034,comp=.078):
    """cunha recortada. neutra: base reta e topo arqueado; brava: grossa por fora, ponta fina no meio da testa"""
    c.save(); c.translate(x,y); c.rotate(s*-inc); u=np.array([0,.06,.22,.45,.70,.90,1.0]); brava=float(np.clip((inc-9)/12,0,1)); L=.082+.008*brava; W=.036+.010*brava
    pf=np.array([.42,.62,.90,1.0,.92,.70,.52])*(1-brava)+np.array([.62,.86,1.0,.98,.74,.44,.20])*brava; X=s*(1-2*u)*L; base=.012-(.012*(1-brava)+.006*brava)*np.sin(np.pi*u); T_=np.c_[X,base-W*pf]; B_=np.c_[X,base]; q=pol(np.r_[T_,B_[::-1]]); c.drawPath(q,F('#2E2028')); c.drawPath(q,S(.006,'#2E2028')); c.restore()
def boca(c,t,x,y,k=1.0,fala=0.0,lw=1.0):
    c.save(); c.translate(x,y); c.scale(k*lw,k); T='#2E2028'; p=skia.Path()
    if t=='reta': p.moveTo(-.058,.008); p.quadTo(0,-.030,.058,.008); p.quadTo(0,.026,-.058,.008); c.drawPath(p,F(T)); c.drawPath(p,S(.012,T))
    elif t=='linha': c.drawLine(-.065,0,.065,0,S(.030,T))
    elif t=='triste': p.moveTo(-.071,.022); p.cubicTo(-.046,-.036,.046,-.036,.071,.022); p.cubicTo(.040,.006,-.040,.006,-.071,.022); c.drawPath(p,F(T)); c.drawPath(p,S(.011,T))
    elif t=='sorriso': p.moveTo(-.082,-.030); p.cubicTo(-.052,.026,-.022,.038,.002,.038); p.cubicTo(.032,.038,.060,.016,.082,-.014); p.cubicTo(.046,.008,-.030,.010,-.082,-.030); c.drawPath(p,F(T)); c.drawPath(p,S(.010,T))
    elif t=='canto': p.moveTo(-.064,-.038); p.cubicTo(-.050,.008,-.012,.038,.022,.036); p.cubicTo(.042,.034,.057,.024,.063,.010); p.cubicTo(.040,.013,.010,.010,-.012,-.005); p.cubicTo(-.034,-.018,-.050,-.028,-.064,-.038); c.drawPath(p,F(T)); c.drawPath(p,S(.010,T))
    elif t=='cantoe': p.moveTo(.064,-.038); p.cubicTo(.050,.008,.012,.038,-.022,.036); p.cubicTo(-.042,.034,-.057,.024,-.063,.010); p.cubicTo(-.040,.013,-.010,.010,.012,-.005); p.cubicTo(.034,-.018,.050,-.028,.064,-.038); c.drawPath(p,F(T)); c.drawPath(p,S(.010,T))
    elif t=='folha': p.moveTo(-.052,-.056); p.cubicTo(-.030,-.030,.012,-.020,.046,.006); p.cubicTo(.048,.034,.026,.052,.004,.054); p.cubicTo(-.026,.050,-.050,.004,-.052,-.056); c.drawPath(p,F('#38202A')); c.drawPath(p,S(.012,T)); c.drawLine(-.002,.036,.014,.036,S(.008,'#A8505A',.8))
    elif t=='bigode': traco(c,[(-.147,.058),(-.092,.022),(-.044,-.030),(-.004,-.044),(.046,-.018),(.100,.004),(.147,-.004)],[.012,.028,.040,.046,.038,.026,.010],T,n=40)
    elif t=='bigodes': traco(c,[(-.147,.048),(-.090,.026),(-.042,-.026),(0,-.044),(.042,-.026),(.090,.026),(.147,.048)],[.012,.028,.038,.044,.038,.028,.012],T,n=40)
    elif t=='onda': traco(c,[(-.137,-.002),(-.104,.018),(-.056,-.002),(-.010,-.028),(.036,-.010),(.080,.018),(.108,.021),(.138,-.004)],[.012,.027,.036,.041,.038,.033,.026,.010],T,n=44)
    elif t=='dentes':
        c.scale(1,.92); w=.176; p.moveTo(-w,-.042); p.cubicTo(-w*.5,.004,w*.5,.004,w,-.042); p.cubicTo(w*.70,.116,-w*.70,.116,-w,-.042); c.drawPath(p,F(T)); q=skia.Path(); q.moveTo(-w*.76,-.012); q.cubicTo(-w*.4,.012,w*.4,.012,w*.76,-.012); q.lineTo(w*.60,.028); q.cubicTo(w*.3,.052,-w*.3,.052,-w*.60,.028); q.close(); c.save(); c.clipPath(p,doAntiAlias=True); c.clipPath(q,doAntiAlias=True); c.drawPath(q,F('#FFFFFF')); [c.drawLine(a,-.04,a*.92,.10,S(.012,T)) for a in (-.066,0,.066)]; c.restore(); c.drawPath(p,S(.021,T))
    elif t=='dentese':   # sorriso torto com dentes
        w=.146; c.rotate(-7); c.scale(1,.92); p.moveTo(-w,-.034); p.cubicTo(-w*.4,.006,w*.5,.004,w,-.038); p.cubicTo(w*.74,.092,-w*.62,.092,-w,-.034); c.drawPath(p,F(T)); q=skia.Path(); q.moveTo(-w*.72,-.010); q.cubicTo(-w*.3,.010,w*.4,.010,w*.76,-.014); q.lineTo(w*.60,.022); q.cubicTo(w*.3,.040,-w*.3,.040,-w*.58,.022); q.close(); c.save(); c.clipPath(p,doAntiAlias=True); c.clipPath(q,doAntiAlias=True); c.drawPath(q,F('#FFFFFF')); [c.drawLine(a,-.03,a*.94,.08,S(.011,T)) for a in (-.050,.004,.058)]; c.restore(); c.drawPath(p,S(.020,T))
    elif t=='aberta':
        w,h=.105,.105; p.moveTo(-w,-.030); p.cubicTo(-w*.4,.004,w*.4,.004,w,-.030); p.cubicTo(w*.9,h,-w*.9,h,-w,-.030); c.drawPath(p,F('#4A1A24')); c.save(); c.clipPath(p,doAntiAlias=True); c.drawPath(el(0,.078,.062,.040),F('#C8485A')); c.restore(); c.drawPath(p,S(.024,T))
    elif t=='bico': p=el(0,0,.040,.052); c.drawPath(p,F('#4A1A24')); c.drawPath(p,S(.022,T))
    elif t=='o': p.moveTo(-.104,-.012); p.cubicTo(-.074,-.096,.070,-.096,.104,-.012); p.cubicTo(.092,.052,.050,.082,.004,.082); p.cubicTo(-.046,.082,-.094,.046,-.104,-.012); c.drawPath(p,F('#43202A')); c.drawPath(p,S(.020,T)); c.drawLine(-.006,.060,.020,.059,S(.007,'#C79AA2',.8))
    elif t=='falo':   # boca que acompanha a voz: fala=abertura 0..1
        if fala<.10: c.drawLine(-.066,.004,.066,.004,S(.028,T))
        else:
            w,h=.104+.050*min(1,fala*1.4),.018+.074*fala; p.moveTo(-w,0); p.cubicTo(-w*.66,-h*1.33,w*.66,-h*1.33,w,0); p.cubicTo(w*.70,h*1.33,-w*.70,h*1.33,-w,0); c.drawPath(p,F('#46202E'))
            if fala>.42: c.drawLine(-w*.24,-h*.74,w*.24,-h*.76,S(.008,'#F6EFEF')); c.drawLine(-w*.20,h*.72,w*.18,h*.70,S(.006,'#D9A9B4',.8))
            c.drawPath(p,S(.019,T))
    elif t=='grade':
        p=ret(-.095,-.066,.095,.066,.048); c.drawPath(p,F('#FFFFFF')); c.save(); c.clipPath(p,doAntiAlias=True); [c.drawLine(a,-.08,a,.08,S(.014,T)) for a in (-.048,0,.048)]; c.drawLine(-.1,0,.1,0,S(.014,T)); c.restore(); c.drawPath(p,S(.030,T))
    elif t=='grito':
        a=.60+.40*fala; w,h=.105,.030+.062*a; p.moveTo(-w,0); p.cubicTo(-w*.95,-h*1.15,w*.95,-h*1.15,w,0); p.cubicTo(w*.95,h*1.2,-w*.95,h*1.2,-w,0); c.drawPath(p,F('#4A1A24')); c.save(); c.clipPath(p,doAntiAlias=True); c.drawRect(skia.Rect.MakeLTRB(-w*.8,-h*1.2,w*.8,-h*.42),F('#F6EFEF')); c.drawPath(el(0,h*.95,.070,.034),F('#C8485A')); c.restore(); c.drawPath(p,S(.024,T))
    c.restore()
OFF=dict(lido=.024,sono=.024,feliz=-.010,dorme=.004)
def rosto(c,p):
    """olhos, sobrancelhas e boca. p.alvo=(olho x,y, angulo, boca x,y) poe o rosto num ponto medido; senao vale vira/sobe + correcoes"""
    pp=p.reb or (1,1,0,1); m,n=p.vira or 0,p.sobe or 0; f=p.cara or {}; o=f.get('o','lido'); oe,od=o if isinstance(o,tuple) else (o,o); g=f.get('g',(0,0)); inc=f.get('inc',0); k=f.get('k',1.0); pu=f.get('pu',.031); anel_=oe in('anel','meio'); sep=(f.get('sep') or (.262 if anel_ else .285))*(1-.55*abs(m))+(p.dsep or 0); M=m; c.save()
    if p.alvo:
        a=p.alvo; kc=p.kc or 1; ky=p.ky or 0; d=a[2]-(p.ang or 0); R=math.radians(-a[2]); cs,sn=math.cos(R),math.sin(R); r=lambda x,y:((x*cs-(y-ky)*sn)/kc,(x*sn+(y-ky)*cs)/kc); c.rotate(d); m,y=r(a[0],a[1]); y-=OFF.get(oe,0); bx,by=r(a[3],a[4]); by+=f.get('by',0)
    else:
        c.rotate(p.dang or 0); y=.035+n+(p.dey or 0); m=m+(p.dex or 0); bx,by=M*1.12+f.get('bx',0)+(p.dbx or 0),.205+n*.8+f.get('by',0)+(p.dby or 0)
    by+=.045 if p.bigo else 0
    b=f.get('s'); vis=p.sbv or (1,1)
    if b is not None:   # (dy esq, inc esq, dy dir, inc dir)
        a=b if len(b)==4 else (b[0],b[1],b[0],b[1]); base=-.152 if anel_ else -.112; dso=(p.dsoe or 0,p.dsod or 0)
        for i,s in enumerate((-1,1)):
            br=float(np.clip((a[2*i+1]-9)/12,0,1)); (sobr(c,m+s*(sep/2*1.04*(1-br)+.092*br),y+base+a[2*i]+dso[i]+pp[2]+br*(.012 if not anel_ else 0),s,a[2*i+1]) if vis[i] else None)
    for s,t in ((-1,oe),(1,od)): olho(c,t,m+s*sep/2,y,s,g,inc,k*pp[0]*(float(np.clip(1-1.3*s*M,.80,1.05)) if t in('anel','meio') else 1),pu)
    boca(c,f.get('b','reta'),bx,by,f.get('bk',1.0)*pp[1],f.get('fala',0),p.dbw or 1.0); c.restore()
# ------------------------------------------------------------------ cabelo
CONT=np.array([0.493, 0.497, 0.493, 0.489, 0.488, 0.484, 0.477, 0.469, 0.466, 0.472, 0.484, 0.493, 0.495, 0.492, 0.484, 0.477, 0.478, 0.481, 0.483, 0.476, 0.473, 0.474, 0.476, 0.478, 0.48, 0.481, 0.482, 0.483, 0.485, 0.488, 0.491, 0.494, 0.496, 0.497, 0.497, 0.496])/.4905*.487
def contorno(p,k=1.0):
    """contorno da cabeca: raio medido por angulo na TELA (nao gira com a cabeca)"""
    a=np.radians(np.arange(0,360,5)); th=np.degrees(a)+(p.ang or 0); r=np.interp(th%360,np.arange(0,361,10),np.r_[CONT,CONT[0]])*k; r=(np.roll(r,1)+2*r+np.roll(r,-1))/4; return cur(np.c_[r*np.cos(a),r*np.sin(a)],True,1.0)
CABC={('C1','eng'):('#6B4A28','#3E2A14'),('C4','eng'):('#94683C','#5C3E22'),('C5','eng'):('#66452A','#3C2814'),('C10','eng'):('#704E30','#42301C'),('C11','eng'):('#744E30','#442C18'),('C13','eng'):('#84573A','#4C321E'),('C16','eng'):('#543823','#30200F'),('C8','chefe'):('#4E4852','#38323C'),('C5','chefe'):('#4C454E','#363038'),('C5a','chefe'):('#8C878D','#6A656C')}
FRANJA=dict(C13=.065,C16=.085,C4=.050,C5f=.055)
def cabelo(c,ch,p):
    cor=ch.cab
    if not cor: return
    cl=CLIPE[0]; tipo='eng' if ch.chapeu=='bone' else 'chefe' if ch.chapeu=='coco' and ch.w[1]>.45 else None; qq=p.q or 0; c2=CABC.get(('C5a' if cl=='C5' and tipo=='chefe' and 425<=qq<=468 else cl,tipo)); esc_=None
    if c2: cor,esc_=c2
    if ch.tufo:
        c.save(); c.clipPath(contorno(p),doAntiAlias=True); q=pol([(-.56,-.30),(-.30,-.26),(-.23,-.17),(-.31,-.02),(-.335,.10),(-.40,.055),(-.46,.09),(-.56,.06)]); c.drawPath(q,F('#4A454A',1,gl((-.5,-.2),(-.2,.1),['#3A353B','#565056'],None))); c.drawPath(q,S(.024)); c.drawPath(cur([(-.24,-.18),(-.17,-.32),(-.075,-.455)]),S(.022)); c.drawPath(cur([(-.36,-.10),(-.26,-.12)]),S(.02,'#FFFFFF',.9)); c.restore(); return
    m=p.vira or 0; circ=contorno(p); c.save(); c.clipPath(circ,doAntiAlias=True); esc=esc_ or ch.cab2 or TR
    if p.costas:   # nuca: cabelo cobre de cima ate uma linha torta
        s=p.costas; P=[(-.6*s,-.7),(-.6*s,.22),(-.32*s,.27),(-.04*s,.24),(.20*s,.17),(.36*s,.03),(.39*s,-.36),(.42*s,-.7)] if p.nuca else [(-.6*s,-.7),(-.6*s,.13),(-.30*s,.15),(-.04*s,.05),(.18*s,.03),(.33*s,-.03),(.36*s,-.36),(.40*s,-.7)]
        q=pol(torto(P,.007,.034,2.0)); c.drawPath(q,F(cor,1,gl((-.4,-.4),(.4,.2),[cor,cor,esc],[0,.6,1]))); c.drawPath(q,S(.026)); [c.drawLine(x*s,-.06,(x+.03)*s,.02,S(.012,esc,.7)) for x in (-.32,-.18)]; c.restore(); return
    fr=FRANJA.get('C5f' if cl=='C5' and tipo=='eng' and 571<=qq<597 else cl if tipo=='eng' and cl!='C5' else None)
    if fr and not p.semchapeu:   # franja escura escapando do bone
        y0=YH['bone']-(p.hdy or 0)+.075+fr; q=pol(torto([(-.44,y0-.02),(-.22,y0+.004),(-.02,y0-.012),(.20,y0+.006),(.44,y0-.02)],.012,.034,.4,False)+[(.5,-.7),(-.5,-.7)]); c.drawPath(q,F(esc)); c.drawPath(q,S(.016))
    if ch.franjao:   # mecha escura caida para a esquerda (magnata na ponte)
        q=pol(torto([(.02,-.62),(.02,-.25),(-.08,-.16),(-.16,-.11),(-.215,.0),(-.30,.03),(-.38,.065),(-.62,.12),(-.62,-.62)],.008,.034,1.0)); c.drawPath(q,F(cor,1,gl((-.4,-.3),(-.1,.1),[esc,cor],None))); c.drawPath(q,S(.021)); c.restore(); return
    ek={'C4':-.035,'C13':.0,'C16':.06}.get(cl,0) if tipo=='eng' else .10 if tipo=='chefe' and cl=='C5' and 425<=qq<=468 else 0
    for s in (-1,1):
        if tipo=='chefe' and s<0 and (cl=='C8' or (cl=='C5' and 425<=qq<=468)): continue
        k=-s*m*(ch.cabk or 1.0)-((-.075 if s>0 else .2) if tipo=='chefe' and cl=='C8' else 0 if cl=='C3' else (ch.cabr or 0))+ek; wt=float(np.interp(k,[-.07,0,.055,.145,.25],[.03,.19,.31,.41,.62])); wb=float(np.interp(k,[-.03,0,.055,.145,.25],[-.05,.06,.23,.31,.55])); y0=float(np.interp(k,[-.06,0,.055,.145,.25],[-.10,-.01,.09,.14,.16]))*(ch.caby or 1.0); xt=.5-wt; xb=.5-wb; tp=-.6
        if tipo=='chefe': tp=-.200 if cl=='C8' or qq>=586 else -.245; y0=.035
        P=[(xt,tp),(xt,-.17),(xt+(xb-xt)*.45,-.06+y0*.25),(xb-.010,y0*.70),(xb,y0),(xb+.075,y0+.018),(.62,y0-.01),(.62,tp-.02)]; L=[(x*s,y) for x,y in P]; q=pol(torto(L,.008,.030,1.0+s)); c.drawPath(q,F(cor,1,gl((0,-.32),(0,max(y0,.02)+.02),[esc,cor],None))); c.drawPath(q,S(.021))
        if wb>.05: [c.drawLine(s*(xb+.07+i*.05),y0-.10-i*.05,s*(xb+.095+i*.05),y0-.035-i*.05,S(.013,esc,.65)) for i in range(2)]
        if cl=='C4' and tipo=='eng' and s>0: c.drawPath(cur([(.425,-.20),(.462,-.10),(.468,.02)]),S(.026,'#FFFFFF',.70))
        if not tipo: c.drawLine(s*.445,-.16,s*.455,-.02,S(.018,'#FFFFFF',.28))
    c.restore()
# ------------------------------------------------------------------ chapeus (solidos de revolucao vistos com pitch)
def anel(r,y,tau,n=48,a0=-180,a1=180,curl=0,pw=2.0,yaw=0):
    f=np.radians(np.linspace(a0,a1,n)+yaw); x=r*np.sin(f); z=r*np.cos(f); yy=y-curl*np.abs(np.sin(f))**pw; return np.c_[x,yy*math.cos(tau)+z*math.sin(tau)]
def solido(niveis,tau): return pol(casco(np.vstack([anel(r,y,tau) for r,y in niveis])))
def faixa_anel(r0,y0,r1,y1,tau,a=92): return pol(np.vstack([anel(r0,y0,tau,30,-a,a),anel(r1,y1,tau,30,-a,a)[::-1]]))
def bone(c,p,cores,x0=0):
    """bone de maquinista: copa fofa com gomos que saem do botao, faixa e aba"""
    tau=math.radians(9+(p.hp or 0)); yaw=(p.vira or 0)*330+(p.hy or 0); az,br,esc=cores; a,h=.446,.236; niv=[(.002,-.236),(.14,-.233),(.27,-.218),(.355,-.192),(.412,-.158),(.440,-.122),(.446,-.088),(.432,-.050),(.402,-.016),(.374,.006)]
    copa=pol(casco(np.vstack([anel(r,y,tau,19,-180,180,yaw=yaw) for r,y in niv]))); aba=lambda r,dy,k=78: anel(r,.052+dy,tau,40,-k+yaw,k+yaw)
    def pala():
        f=np.linspace(-80,80,40); ro=.374+.128*np.clip(np.cos(np.radians(f*1.08)),0,1)**.62; fo=np.radians(f+yaw); X=ro*np.sin(fo); Z=ro*np.cos(fo); Y=.052+.030*(ro-.374)/.128; ex=np.c_[X,Y*math.cos(tau)+Z*math.sin(tau)]; inn=anel(.374,.050,tau,40,-80+yaw,80+yaw); q=pol(np.vstack([ex,inn[::-1]])); c.drawPath(q,F(esc,1,gl((-.4,0),(.5,.1),['#41609E','#2C4478','#1C2A4C'],[0,.45,1]))); c.save(); c.clipPath(q,doAntiAlias=True); [c.drawPath(pol(ex*w+inn*(1-w),False),S(.0115,'#B4C6EA',o)) for w,o in ((.26,.95),(.50,.90),(.74,.70))]; c.restore(); c.drawPath(q,S(E*.86))
    if tau>=0:
        fx=faixa_anel(.370,-.004,.374,.056,tau); c.drawPath(fx,F('#3D5C96')); [c.drawPath(pol(anel(.374,y,tau,30,-88,88),False),S(.0115,'#B4C6EA',.9)) for y in (.016,.036)]; c.drawPath(fx,S(E*.66)); pala()
    c.drawPath(copa,F(az,1,gl((-.4,-.2),(.45,.1),['#5A7DBE',az,'#2C4270'],[0,.45,1]))); c.save(); c.clipPath(copa,doAntiAlias=True); n=26
    for i in range(n):
        f0=360/n*i+yaw*.9; L=[];R=[]
        for r,y in niv:
            for f,A in ((f0,L),(f0+360/n*.33,R)):
                w=math.radians(f); X=r*math.sin(w); Z=r*math.cos(w); nz=(Z/(a*a))*math.cos(tau)-((y+.13)/(.13*.13)*.5)*math.sin(tau); A.append((X,y*math.cos(tau)+Z*math.sin(tau),nz))
        k=[j for j in range(len(L)) if L[j][2]>-.35 or R[j][2]>-.35]
        if len(k)<2: continue
        c.drawPath(pol([L[j][:2] for j in k]+[R[j][:2] for j in k[::-1]]),F(br))
    c.drawPath(copa,F('#000000',1,gl((-.46,0),(.46,.05),[('#FFFFFF',.08),('#1A2040',.06),('#1A2040',.40)],[0,.45,1]))); c.restore(); c.drawPath(copa,S(E*.84))
    b=(0,-h*math.cos(tau)); c.drawPath(el(b[0],b[1]+.004,.028,.017),F('#F4F2F4')); c.drawPath(el(b[0],b[1]+.004,.028,.017),S(.013))
    if tau<0:
        q=pol(anel(.378,.045,tau)); c.drawPath(q,F('#33539A',1,gl((-.4,0),(.4,0),['#3A5CA6','#22396E'],None))); c.drawPath(q,S(E*.9)); pala()
def redondo(c,p,cor=('#403A46','#5C5460','#2A242E'),aba=None,faixa='#17161B',ab=.546,cp=.408,h=.302,curl=.026,reto=False):
    """chapeu-coco (ou de aba): copa larga de topo achatado, fita escura e aba fina em forma de barco"""
    tau=math.radians(12+(p.hp or 0)); aba=aba or cor; st=math.sin(tau); ct=math.cos(tau); eh=E*.60; e1,e2=(.34,.62) if reto else (.60,.86)
    t=np.radians(np.linspace(0,90,16)); bx=cp*np.cos(t)**e1*(1+(0 if reto else .035)*np.sin(np.pi*np.minimum(np.sin(t)**e2*1.6,1))); by=-h*np.sin(t)**e2; niv=[(float(max(x,.002)),float(y)) for x,y in zip(bx,by)]
    u=np.linspace(-1,1,60); X=ab*u; bo=curl*np.abs(u)**3; L=np.clip(1-np.abs(u)**2.6,0,1)**.50; yf=(ab*abs(st)*.98+.013)*L-bo+.002; yb=-(ab*abs(st)*.42+.013)*L-bo-.002
    if st<0: yf,yb=-yb*1.0,-yf*.9
    def abas():
        q=pol(np.r_[np.c_[X,yf],np.c_[X,yb][::-1]]); c.drawPath(q,F(aba[0],1,gl((-.52,0),(.52,0),[aba[0],aba[1],aba[0],aba[2],aba[0]],[0,.16,.42,.80,1]))); c.drawPath(q,S(eh*1.15)); k=slice(4,56); c.drawPath(pol(np.c_[X*.975,yf-.022*L][k],False),S(.010,'#0C0B10',.70)); [c.drawPath(pol(np.c_[X*.962,yf-.034*L-.003][w],False),S(.009,'#FFFFFF',.34)) for w in (slice(3,22),slice(42,57))]
    def copa():
        q=solido(niv,tau); c.drawPath(q,F(cor[0],1,gl((-cp,0),(cp,0),([cor[1],cor[1],cor[0],cor[0],cor[2]] if not p.luzd else [cor[2],cor[2],cor[0],cor[1],cor[1]]),([0,.20,.42,.66,1] if not p.luzd else [0,.16,.52,.80,1])))); c.save(); c.clipPath(q,doAntiAlias=True); c.drawPath(q,F('#000000',1,gl((0,-h*ct),(0,.09),[(cor[2],0),(cor[2],.05),(cor[2],.45)],[0,.55,1])))
        fx=faixa_anel(cp*1.03,.02,cp*1.03,-.048,tau); c.drawPath(fx,F(faixa)); m=pol([(-cp*.90,-h*.30),(-cp*.80,-h*.62),(-cp*.55,-h*.86),(-cp*.20,-h*.965)],False); m2=cur([(-cp*.90,-h*.34),(-cp*.80,-h*.64),(-cp*.55,-h*.87),(-cp*.18,-h*.975)]); c.drawPath(m2,S(.017,'#C9C8D2' if not reto else '#FFFFFF',.62)); c.restore(); c.drawPath(q,S(eh*1.1))
    if tau>=0: abas(); copa()
    else:
        copa(); abas(); q=pol(anel(cp*.94,.0,tau)); c.drawPath(q,F('#0B0A0E')); c.drawPath(q,S(eh*.6,'#3A3842'))
def cartola(c,p,h=.50):
    tau=math.radians(10+(p.hp or 0)); pr=('#2B2831','#5A5764','#18161C'); ou='#D6B042'; fo=anel(.555,0,tau,60,curl=.085)
    def aba(): q=pol(fo); c.drawPath(q,F(pr[0],1,gl((-.5,0),(.5,0),[pr[2],pr[1],pr[0],pr[2]],[0,.35,.65,1]))); c.drawPath(q,S(E)); c.drawPath(pol(anel(.535,-.006,tau,50,-88,88,curl=.082),False),S(.020,ou)); 
    def copa():
        q=solido([(.375,0),(.372,-h*.4),(.405,-h)],tau); c.drawPath(q,F(pr[0],1,gl((-.4,0),(.4,0),['#5A5462','#7E7882','#3A343F','#2C2831','#1D1A21'],[0,.22,.40,.62,1]))); c.save(); c.clipPath(q,doAntiAlias=True); c.drawPath(faixa_anel(.380,.0,.378,-.075,tau),F(ou,1,gl((-.38,0),(.38,0),['#A87E1E','#F2D878','#D2A93A','#9A7016'],[0,.3,.6,1]))); c.drawPath(pol(anel(.380,-.078,tau,30,-90,90),False),S(.014)); c.drawPath(pol(anel(.375,-h+.035,tau,30,-80,72),False),S(.013,'#FFFFFF',.55)); c.restore(); c.drawPath(q,S(E))
        if tau>.05: t=pol(anel(.405,-h,tau)); c.drawPath(t,F('#3C3944')); c.drawPath(t,S(E*.75))
    if tau>=0: aba(); copa()
    else:
        copa(); aba(); q=pol(anel(.375,.002,tau)); c.drawPath(q,F('#121016'))
def quepe(c,p):
    """quepe do funcionario da ferrovia de luxo"""
    tau=math.radians(20+(p.hp or 0)); az='#2C4E92'; yaw=(p.vira or 0)*260; ou='#E2BB4A'
    f=np.linspace(-80,80,40); ro=.42+.17*np.cos(np.radians(f*.98))**.8; fo=np.radians(f+yaw); ex=np.c_[ro*np.sin(fo),.128*math.cos(tau)+ro*np.cos(fo)*math.sin(tau)]; inn=anel(.41,.03,tau,40,-80+yaw,80+yaw); q=pol(np.vstack([ex,inn[::-1]])); c.drawPath(q,F('#1E1B22',1,gl((-.4,0),(.4,.1),['#4A4652','#1E1B22','#0E0C10'],[0,.4,1]))); c.save(); c.clipPath(q,doAntiAlias=True); c.drawPath(pol(ex*.45+inn*.55,False),S(.020,'#6A6674',.55)); c.restore(); c.drawPath(q,S(E*.9))
    q=solido([(.415,.03),(.428,-.05),(.476,-.180)],tau); c.drawPath(q,F(az,1,gl((-.45,0),(.45,0),['#3E66B2','#2C4E92','#213C74'],[0,.45,1]))); c.save(); c.clipPath(q,doAntiAlias=True)
    for y in (.022,-.022): c.drawPath(pol(anel(.42,y,tau,34,-92,92),False),S(.032)); c.drawPath(pol(anel(.42,y,tau,34,-92,92),False),S(.018,ou))
    c.restore(); c.drawPath(q,S(E)); t=pol(anel(.476,-.180,tau)); c.drawPath(t,F('#3D67B4',1,gl((-.4,-.2),(.4,0),['#4E7CCB','#3560AA'],None))); c.drawPath(t,S(E*.85))
    a=math.radians(yaw); X=.42*math.sin(a); Y=.0*math.cos(tau)+.42*math.cos(a)*math.sin(tau); c.save(); c.translate(X,Y)
    for s in (-1,1): w=pol([(s*.03,-.018),(s*.125,-.050),(s*.105,-.018),(s*.085,.004),(s*.03,.022)]); c.drawPath(w,F(ou)); c.drawPath(w,S(.010))
    c.drawPath(el(0,0,.040,.040),F(ou)); c.drawPath(el(0,0,.040,.040),S(.012)); fo=skia.Font(skia.Typeface('Didot',skia.FontStyle.Bold()),.052); t='EP'; c.drawString(t,-fo.measureText(t)/2,.018,fo,F('#4A3410')); c.restore()
def palheta(c,p,cor=('#D9B45C','#F2D88E','#B08A38'),fx='#4A2F22'): redondo(c,p,cor,cor,fx,ab=.56,cp=.36,h=.20,curl=.02,reto=True)
def plana(c,p,cor=('#4A4C46','#767A70','#2E302C')):
    tau=math.radians(16+(p.hp or 0)); q=solido([(.42,.03),(.43,-.05),(.485,-.16),(.40,-.215)],tau); f=np.linspace(-80,80,30); ro=.42+.15*np.cos(np.radians(f))**.8; fo=np.radians(f+(p.vira or 0)*260); ex=np.c_[ro*np.sin(fo),.075*math.cos(tau)+ro*np.cos(fo)*math.sin(tau)]; a=pol(np.vstack([ex,anel(.42,.03,tau,30,-80+(p.vira or 0)*260,80+(p.vira or 0)*260)[::-1]])); c.drawPath(a,F(cor[2])); c.drawPath(a,S(E*.9)); c.drawPath(q,F(cor[0],1,gl((-.45,-.1),(.45,0),[cor[1],cor[0],cor[2]],[0,.4,1]))); c.drawPath(q,S(E)); c.drawPath(pol(anel(.44,-.05,tau,30,-88,88),False),S(.014,cor[2]))
def touca(c,p,cor=('#8A5AA0','#EADFF0')):
    q=cur([(-.52,.18),(-.60,-.12),(-.44,-.50),(0,-.66),(.44,-.50),(.60,-.12),(.52,.18),(.36,.40),(.40,.05),(.30,-.28),(0,-.36),(-.30,-.28),(-.40,.05),(-.36,.40)],True,1.0); c.drawPath(q,F(cor[1])); c.save(); c.clipPath(q,doAntiAlias=True); [c.drawLine(0,-.1,math.sin(a)*.8,-.1-math.cos(a)*.8,S(.012,'#B79CC4')) for a in np.linspace(-1.9,1.9,14)]; c.restore(); c.drawPath(q,S(E*.8))
def coque(c,p,cor='#C9C4CC'): q=el(.05,-.52,.15,.13); c.drawPath(q,F(cor)); c.drawPath(q,S(E*.8)); c.drawPath(cur([(-.05,-.55),(.05,-.50),(.14,-.56)]),S(.014))
# ------------------------------------------------------------------ corpo e roupas (origem no pescoco; w=(topo,base), h)
def forma(w,h,sino=False):
    a,b=w; p=skia.Path(); u=.15; p.moveTo(-a*.60,-u); p.cubicTo(-a*.82,-u,-a*.96,-.05*h,-a*1.04,.14*h); p.cubicTo(-a*1.10,.36*h,-b,.50*h,-b,.78*h)
    if sino: p.cubicTo(-b*1.02,.95*h,-b*1.02,h,-b*.98,h); p.quadTo(0,h*1.05,b*.98,h); p.cubicTo(b*1.02,h,b*1.02,.95*h,b,.78*h)
    else: p.cubicTo(-b,.96*h,-b*.72,h,0,h); p.cubicTo(b*.72,h,b,.96*h,b,.78*h)
    p.cubicTo(b,.50*h,a*1.10,.36*h,a*1.04,.14*h); p.cubicTo(a*.96,-.05*h,a*.82,-u,a*.60,-u); p.close(); return p
def botao(c,x,y,r=.022,cor='#F4F2F0'): c.drawPath(el(x,y,r,r),F(cor)); c.drawPath(el(x,y,r,r),S(.012)); (c.drawPath(el(x-.006,y,.0035,.0035),F(TR)),c.drawPath(el(x+.006,y,.0035,.0035),F(TR))) if cor=='#F4F2F0' else c.drawPath(el(x-r*.3,y-r*.35,r*.25,r*.25),F('#FFFFFF',.8))
def corrente(c,a,b,q=.10,n=9):
    for i in range(n):
        t=i/(n-1); x=a[0]+(b[0]-a[0])*t; y=a[1]+(b[1]-a[1])*t+q*4*t*(1-t); c.drawPath(el(x,y,.024,.020),S(.026)); c.drawPath(el(x,y,.024,.020),S(.013,'#E9BE4A'))
def barra_baixo(c,b,h,y,cor):
    q=skia.Path(); q.moveTo(-b*1.2,y*h); q.quadTo(0,(y+.055)*h,b*1.2,y*h); q.lineTo(b*1.2,h*1.2); q.lineTo(-b*1.2,h*1.2); q.close(); c.drawPath(q,F(cor)); r=skia.Path(); r.moveTo(-b*1.2,y*h); r.quadTo(0,(y+.055)*h,b*1.2,y*h); c.drawPath(r,S(.022))
def colete_eng(c,w,h,t,costas):
    a,b=w; c.drawPath(ret(-b*1.2,-.35,b*1.2,h*1.2),F('#27A08F',1,gl((-b,0),(b,0),['#55D2BA','#2BAE9A','#27A08F','#1B7C70'],[0,.22,.62,1]))); barra_baixo(c,b,h,.865,'#5A443B')
    if costas:
        x=-t*.6; c.drawPath(cur([(x,.0),(x-.02,.45*h),(x,.87*h)]),S(.045,'#2C2430')); c.drawPath(cur([(x-.10,.05),(x-.12,.45*h),(x-.11,.86*h)]),S(.014,'#1B7C70')); return
    for s in (-1,1):
        x=s*.118+t*.55; q=cur([(x*.92,-.02),(x,.42*h),(x*1.05,.865*h)]); c.drawPath(q,S(.066,TR,1,True)); c.drawPath(q,S(.048,'#4A3830',1,True)); d=S(.010,'#E2CDA8'); d.setPathEffect(skia.DashPathEffect.Make([.030,.024],0)); c.drawPath(q,d)
        for y in (.80*h,.13*h): g=ret(x*1.04-.032,y-.026,x*1.04+.032,y+.026,.006); c.drawPath(g,F('#E0B040')); c.drawPath(g,S(.012)); c.drawRect(skia.Rect.MakeLTRB(x*1.04-.014,y-.010,x*1.04+.014,y+.010),F('#5A3A20'))
    for y in (.33*h,.60*h,.79*h): botao(c,t*.62,y)
    x=-.225+t*.35; g=ret(x-.048,.36*h,x+.048,.53*h,.006); c.drawPath(g,S(.014,'#176B60')); c.drawLine(x-.048,.40*h,x+.048,.40*h,S(.012,'#176B60')); x=.215+t*.35; c.drawPath(ret(x-.036,.20*h,x+.036,.32*h,.006),S(.012,'#176B60'))
    x=t*.5; q=pol([(x-.135,-.03),(x+.135,-.03),(x+.085,.10),(x+.022,.215),(x-.050,.12)]); c.drawPath(q,F('#C22B38',1,gl((x-.1,0),(x+.1,.1),['#D83C46','#9E1F2C'],None))); c.save(); c.clipPath(q,doAntiAlias=True); [c.drawPath(el(x+i,j,.0095,.0095),F('#FFFFFF')) for i,j in ((-.09,.02),(-.04,.045),(.01,.02),(.055,.05),(.095,.02),(-.045,.095),(.005,.085),(.045,.115),(.012,.15))]; c.restore(); c.drawPath(q,S(.022))
def colete_chefe(c,w,h,t,costas):
    a,b=w; c.drawPath(ret(-b*1.2,-.35,b*1.2,h*1.2),F('#C8981F',1,gl((-b,0),(b,0),['#E4BE3C','#CDA024','#C8981F','#9C7414'],[0,.22,.62,1])))
    for i in range(9):
        for j in range(8): c.drawPath(el(-b+.06+i*.115+(j%2)*.055,.08+j*.115,.0085,.0085),F('#A87A14',.55))
    barra_baixo(c,b,h,.900,'#40363F')
    if costas: c.drawPath(cur([(-t*.6,0),(-t*.6-.02,.5*h),(-t*.6,.9*h)]),S(.014,'#8A6512')); return
    x=t*.62; q=pol([(x-.150,-.04),(x+.150,-.04),(x+.01,.34*h)]); c.drawPath(q,F('#F7F4F6')); c.drawPath(q,S(.022)); c.drawLine(x+.01,.34*h,x+.01,.90*h,S(.014,'#8A6512'))
    for s in (-1,1): g=pol([(x,.095),(x+s*.082,.050),(x+s*.082,.140)]); c.drawPath(g,F('#2A2228')); c.drawPath(g,S(.012))
    c.drawPath(ret(x-.018,.075,x+.018,.115,.008),F('#2A2228'))
    for y in (.41,.525,.64,.755,.862): botao(c,x+.012,y*h,.031,'#EBC552')
    for x1,x2,y in ((-.40,-.25,.60),(.18,.33,.60),(-.33,-.21,.25)): g=ret(x1+t*.3,y*h-.018,x2+t*.3,y*h+.018,.004); c.drawPath(g,F('#A87C18')); c.drawPath(g,S(.014))
    corrente(c,(x+.02,.53*h),(.285+t*.3,.575*h),.085); botao(c,.285+t*.3,.575*h,.024,'#EBC552')
def casaca(c,w,h,t,costas,modo='preta'):
    a,b=w
    if modo=='roxa': c.drawPath(ret(-b*1.2,-.35,b*1.2,h*1.2),F('#7F4F86',1,gl((-b,0),(b,0),['#A878AE','#86558E','#77497E','#55305E'],[0,.25,.62,1]))); [c.drawLine(-b*1.1,y,b*1.1,y+.004,S(.006,'#5E3A68',.45)) for y in np.arange(.04,h,.026)]
    else: c.drawPath(ret(-b*1.2,-.35,b*1.2,h*1.2),F('#2A2630',1,gl((-b,0),(b,0),['#524E5C','#312D38','#28242D','#1A171E'],[0,.22,.6,1]))); c.drawPath(cur([(-b*.86,.20*h),(-b*.93,.5*h),(-b*.90,.78*h)]),S(.014,'#FFFFFF',.35))
    if costas: c.drawPath(cur([(-t*.5,.02),(-t*.5-.02,.5*h),(-t*.5,h)]),S(.014,'#17141A')); return
    x=t*.6
    if modo=='roxa':
        q=pol([(x-.105,-.04),(x+.105,-.04),(x+.085,.40*h),(x,.52*h),(x-.085,.40*h)]); c.drawPath(q,F('#3E2A44')); c.drawPath(q,S(.022)); q=pol([(x-.06,-.04),(x+.06,-.04),(x,.36*h)]); c.drawPath(q,F('#F4F0F4')); c.drawPath(q,S(.014)); c.drawLine(x,.10,x,.44*h,S(.030)); [botao(c,x,y*h,.026,'#3A2C3C') for y in (.60,.75)]
        for s in (-1,1): g=pol([(x,.055),(x+s*.075,.015),(x+s*.075,.10)]); c.drawPath(g,F('#2A2228')); g=ret(x+s*.20-.075,.695*h-.016,x+s*.20+.075,.695*h+.016,.004); c.drawPath(g,F('#6A3F72')); c.drawPath(g,S(.014))
        return
    q=pol([(x-.080,-.04),(x+.080,-.04),(x,.36*h)]); c.drawPath(q,F('#F7F3F4')); g=pol([(x-.050,.045),(x+.050,.045),(x,.36*h)]); c.drawPath(g,F('#7A3A2E')); c.drawPath(q,S(.018)); [botao(c,x,y*h,.013,'#EBC552') for y in (.10,.18,.26)]
    for s in (-1,1): g=pol([(x+s*.080,-.04),(x+s*.175,.05),(x+s*.150,.15*h),(x+s*.185,.18*h),(x+s*.012,.50*h),(x,.36*h)]); c.drawPath(g,F('#3B3642')); c.drawPath(g,S(.018))
    for y in (.60,.77): [botao(c,x+s*.115,y*h,.027,'#EBC552') for s in (-1,1)]
    corrente(c,(x+.03,.545*h),(x+.255,.555*h),.045,11)
    if modo=='palco':
        q=pol([(x+.115,-.03),(x+.185,.03),(x-.155,.72*h),(x-.215,.66*h)]); c.drawPath(q,F('#F4EEF0')); c.save(); c.clipPath(q,doAntiAlias=True); c.drawLine(x+.150,0,x-.185,.69*h,S(.030,'#B22C44')); c.restore(); c.drawPath(q,S(.016)); g=el(x-.175,.70*h,.045,.045); c.drawPath(g,F('#C2304A')); c.drawPath(g,S(.014)); c.drawPath(el(x+.15,.04,.03,.03),F('#C2304A'))
def farda(c,w,h,t,costas):
    a,b=w; c.drawPath(ret(-b*1.2,-.35,b*1.2,h*1.2),F('#2C5294',1,gl((-b,0),(b,0),['#4A76C2','#305A9E','#2A4E8C','#1E3868'],[0,.22,.6,1]))); x=t*.6
    q=pol([(-b*1.2,.58*h),(b*1.2,.60*h),(b*1.2,.70*h),(-b*1.2,.68*h)]); c.drawPath(q,F('#26222A')); c.drawPath(q,S(.012))
    if costas: c.drawPath(cur([(-x,.0),(-x-.02,.5*h),(-x,h)]),S(.016,'#1C3260')); c.drawPath(cur([(.22-x,.0),(.26-x,.35*h),(.24-x,.58*h)]),S(.014,'#1C3260')); return
    c.drawLine(x,0,x,h,S(.014,'#1C3260')); [botao(c,x+.004,y*h,.025,'#EBC552') for y in (.10,.25,.41,.53)]; g=ret(x-.052,.595*h,x+.052,.700*h,.008); c.drawPath(g,F('#E2BB4A')); c.drawPath(g,S(.016)); c.drawPath(ret(x-.022,.622*h,x+.022,.672*h,.004),F('#7A5A1E'))
    g=ret(.17+t*.3,.30*h,.27+t*.3,.48*h,.006); c.drawPath(g,F('#5C86C6')); c.drawPath(g,S(.014,'#1C3260')); [botao(c,s*.20+t*.3,.055,.016,'#EBC552') for s in (-1,1)]
def terno(c,w,h,t,costas,cor=('#8C6E5E','#6E5246','#5E453B','#46322A')):
    a,b=w; c.drawPath(ret(-b*1.2,-.35,b*1.2,h*1.2),F(cor[1],1,gl((-b,0),(b,0),list(cor),[0,.25,.62,1])))
    if costas: c.drawPath(cur([(-b*.80,.10*h),(-b*.93,.45*h),(-b*.92,.80*h)]),S(.022,'#E8D0B8',.55)); return
    x=t*.6; q=pol([(x-.085,-.04),(x+.085,-.04),(x,.40*h)]); c.drawPath(q,F('#EFE8E6')); c.drawPath(q,S(.018)); g=pol([(x-.022,.02),(x+.022,.02),(x+.030,.28*h),(x,.38*h),(x-.030,.28*h)]); c.drawPath(g,F('#2E2630')); c.drawPath(g,S(.010))
    for s in (-1,1): g=pol([(x+s*.085,-.04),(x+s*.160,.05),(x+s*.120,.42*h),(x+s*.060,.58*h),(x,.40*h)]); c.drawPath(g,F(cor[0])); c.drawPath(g,S(.020))
    botao(c,x,.66*h,.022,'#3A2C2C'); [c.drawLine(x+s*.13,.74*h,x+s*.26,.73*h,S(.014,cor[3])) for s in (-1,1)]
def simples(c,w,h,t,costas,cor=('#8AB84E','#5E9A3A','#4E8430','#386222'),cinto=None,barra=None,bolso=True,botoes='#E8D8B0'):
    a,b=w; c.drawPath(ret(-b*1.2,-.35,b*1.2,h*1.2),F(cor[1],1,gl((-b,0),(b,0),list(cor),[0,.25,.62,1]))); x=t*.6
    if barra: barra_baixo(c,b,h,.84,barra)
    if cinto: q=pol([(-b*1.2,.76*h),(b*1.2,.77*h),(b*1.2,.85*h),(-b*1.2,.84*h)]); c.drawPath(q,F(cinto)); c.drawPath(q,S(.012)); c.drawPath(ret(x-.04,.755*h,x+.04,.855*h,.006),F('#E0B040')); c.drawPath(ret(x-.04,.755*h,x+.04,.855*h,.006),S(.014))
    if costas: return
    c.drawLine(x,.0,x,.76*h,S(.014,cor[3])); [botao(c,x,y*h,.016,botoes) for y in (.18,.36,.54)] if botoes else None
    if bolso: c.drawPath(ret(x+.08,.26*h,x+.21,.42*h,.006),S(.014,cor[3])); c.drawLine(x+.08,.31*h,x+.21,.31*h,S(.012,cor[3]))
def xadrez(c,w,h,t,costas):
    a,b=w; c.drawPath(ret(-b*1.2,-.35,b*1.2,h*1.2),F('#93303A',1,gl((-b,0),(b,0),['#B84850','#93303A','#7A242E','#561820'],[0,.25,.62,1]))); [c.drawLine(x+t*.4,-.1,x*1.08+t*.4,h,S(.036,'#3A1620',.62)) for x in np.arange(-.42,.45,.14)]; [c.drawLine(-b*1.2,y,b*1.2,y+.01,S(.030,'#3A1620',.55)) for y in np.arange(.06,h,.13)]; [c.drawLine(x+t*.4,-.1,x*1.08+t*.4,h,S(.007,'#F0C8B0',.6)) for x in np.arange(-.35,.45,.14)]; [c.drawLine(-b*1.2,y,b*1.2,y+.01,S(.007,'#F0C8B0',.5)) for y in np.arange(.125,h,.13)]; barra_baixo(c,b,h,.85,'#3E343C'); None if costas else c.drawLine(t*.6,.1,t*.6,.85*h,S(.014))
def vestido(c,w,h,t,costas,cor=('#A878C0','#8250A0','#6E4088','#4C2A60'),blusa=None):
    a,b=w; c.drawPath(ret(-b*1.2,-.35,b*1.2,h*1.3),F(cor[1],1,gl((-b,0),(b,0),list(cor),[0,.25,.62,1]))); [c.drawPath(cur([(x*.55,.40*h),(x*.8,.7*h),(x,1.05*h)]),S(.014,cor[3],.8)) for x in (-.28,-.12,.05,.20,.32)]
    if blusa: q=ret(-b*1.2,-.35,b*1.2,.40*h); c.drawPath(q,F(blusa)); c.drawLine(-b*1.2,.40*h,b*1.2,.40*h,S(.024)); [botao(c,t*.6,y*h,.012,'#C8B8A8') for y in (.12,.22,.32)]
def xale(c,w,h,t,costas): vestido(c,w,h,t,costas,('#5A5466','#38323E','#2C2632','#1C171F')); a,b=w; q=pol([(-b*1.3,-.1),(b*1.3,-.1),(b*1.2,.34*h),(0,.52*h),(-b*1.2,.34*h)]); c.drawPath(q,F('#2F7A4E',1,gl((-b,0),(b,0),['#4EA06C','#2F7A4E','#1E5234'],None))); c.drawPath(q,S(.022)); [c.drawLine(x,.36*h+(.10*h if abs(x)<.12 else .02),x,.43*h+(.12*h if abs(x)<.12 else .02),S(.012,'#1E5234')) for x in np.arange(-.3,.32,.075)]
# ------------------------------------------------------------------ membros e objetos
LUZ=[(-.6,-.62)]   # lado da luz no sistema do boneco (o ator atualiza)
def _eixo(A,B,J,k,arco,n=22):
    """eixo macio do membro: arco que passa perto do cotovelo ou joelho, sem quina"""
    A,B=np.array(A,float),np.array(B,float); d=B-A; L=np.hypot(*d)+1e-6; n_=np.array([-d[1],d[0]])/L; M=np.array(J,float) if J is not None else (A+B)/2+n_*k; C=M+(M-(A+B)/2)*arco; t=np.linspace(0,1,n)[:,None]
    Q=A*(1-t)**2+C*2*t*(1-t)+B*t*t; m=np.clip(np.hypot(*(M-(A+B)/2))/L*2.2,0,1); a1=A+(M-A)*np.clip(t*2,0,1); b1=M+(B-M)*np.clip(t*2-1,0,1); return Q*(1-.18*m)+(a1+b1-M)*.18*m
def tubo2(c,Q,W,cor=TR,meio='#5C4552',luz='#B08E96',f=1.):
    """membro roliço: base escura, meio-tom do lado da luz, fio de brilho. W = largura ao longo do eixo"""
    n=len(Q); d=np.gradient(Q,axis=0); d/=np.hypot(*d.T)[:,None]+1e-9; N=np.c_[-d[:,1],d[:,0]]; w=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(W)),W)/2; l=np.array(LUZ[0],float); l/=np.hypot(*l)+1e-9; s_=(N@l)
    def faixa(a,b): return pol(np.r_[Q+N*(w*a)[:,None],(Q+N*(w*b)[:,None])[::-1]])
    base=pol(np.r_[Q+N*w[:,None],(Q-N*w[:,None])[::-1]]); base.addPath(el(*Q[0],w[0],w[0])); base.addPath(el(*Q[-1],w[-1],w[-1])); base.setFillType(skia.PathFillType.kWinding); c.drawPath(base,F(cor)); c.save(); c.clipPath(base,doAntiAlias=True)
    pa=F(meio,.85*f); pa.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,float(w.mean()*.30))); c.drawPath(faixa(.95*s_,.10*s_),pa); pb=F(luz,.60*f); pb.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,float(w.mean()*.14))); u=np.linspace(0,1,n); fo=np.sin(np.pi*np.clip(u*1.02,0,1))**.5; c.drawPath(faixa(.60*s_+.13*fo,.60*s_-.13*fo),pb); c.restore(); return d
_tm={}
def _hex(v): return '#%02X%02X%02X'%tuple(int(max(0,min(255,x*255))) for x in v)
def tons(cor):
    """(sombra, base, luz) de um tecido, com a sombra puxada para o vinho e a luz para o quente"""
    if cor not in _tm: h=cor.lstrip('#'); v=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]); _tm[cor]=(_hex(v*.52+np.array([.05,.01,.04])),cor,_hex(v+(1-v)*.34*np.array([1.,.93,.78])))
    return _tm[cor]
def pano(ch,roupa=None):
    """cor da manga e da calca tiradas da propria roupa do personagem"""
    k=(id(ch),id(roupa)); 
    if k in _tm: return _tm[k]
    Sf=skia.Surface(120,160); c=Sf.getCanvas(); c.clear(0); c.translate(60,25); c.scale(120,120); w,h=ch.w,ch.h; c.save(); c.clipPath(forma(w,h,bool(ch.sino))); (roupa or ch.roupa)(c,w,h,0,None); c.restore(); a=np.array(Sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)).astype(float)/255; y0,y1=int(25+.10*h*120),int(25+.50*h*120); r=a[y0:y1,int(60-w[0]*108):int(60-w[0]*62)].reshape(-1,4); r=r[r[:,3]>.9][:,:3]; v=np.median(r,0) if len(r) else np.array([.35,.3,.35]); l=v@[.3,.59,.11]; v=v*(1.22 if l<.55 else 1.04)+(.035 if l<.3 else 0); q=a[int(25+.70*h*120):int(25+.90*h*120),45:75].reshape(-1,4); q=q[q[:,3]>.9][:,:3]; u=np.median(q,0) if len(q) else v; u=u*.80 if u@[.3,.59,.11]>.22 else u*1.25+.05; _tm[k]=(ch.manga or _hex(np.clip(v,0,1)),ch.calca or _hex(np.clip(u,0,1))); return _tm[k]
def tubo3(c,Q,W,cor,borda=.017):
    """manga ou perna: contorno escuro da casa, tecido com volume e brilho"""
    W=np.array(W,float); so,ba,lu=tons(cor); n=len(Q); w=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(W)),W+borda*2)/2; d=np.gradient(Q,axis=0); d/=np.hypot(*d.T)[:,None]+1e-9; N=np.c_[-d[:,1],d[:,0]]; o=pol(np.r_[Q+N*w[:,None],(Q-N*w[:,None])[::-1]]); o.addPath(el(*Q[0],w[0],w[0])); o.setFillType(skia.PathFillType.kWinding); c.drawPath(o,F(TR)); c.save(); return tubo2(c,Q,W,so,ba,lu,1.15),c.restore()
def mao2(c,P,ang,s,ab=.4,lado=1,cor=TR):
    """mao: palma, tres dedos em leque e polegar. ab=0 fechada, 1 aberta"""
    c.save(); c.translate(float(P[0]),float(P[1])); c.rotate(ang); c.scale(s,s*lado); De=[(-.46,.92+.20*ab),(0.,1.08+.22*ab),(.46,.90+.16*ab)]; cl='#FBF4F2'; so='#D9C4D0'; lq=5+25*ab; b=.21
    def passa(ex,cr):
        if ab<.12: c.drawPath(ret(-.52-ex,-.80-ex,.92+ex,.84+ex,.66),F(cr)); c.drawLine(-.02,-.66,.56,-.58,S(.46+ex*2,cr))
        else:
            c.drawPath(ret(-.60-ex,-.74-ex,.62+ex,.76+ex,.60),F(cr))
            for y,l in De: a=math.radians(y/.46*lq); c.drawLine(.28,y*.9,.28+l*math.cos(a),y*.9+l*math.sin(a),S(.46+ex*2,cr))
            a=math.radians(-50-34*ab); c.drawLine(-.14,-.44,-.14+.98*math.cos(a),-.44+.98*math.sin(a),S(.44+ex*2,cr))
    passa(b,TR); passa(0,cl)
    g=S(.10,'#7A5A68',.75)
    if ab<.12: [c.drawLine(.50,y,.86,y*1.02,g) for y in (-.20,.30)]
    else: [c.drawLine(.46,y,.74,y*1.25,g) for y in (-.23,.23)]
    q=F(so,.75); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,.10)); c.drawPath(el(-.10,.46,.46,.20),q); c.restore()
def sapato(c,P,pe,ang=0.,k=1.,cor='#5A3A34'):
    """botina: cano, bico redondo, sola e brilho. P = ponto do chao; ang levanta o calcanhar (+) ou o bico (-)"""
    c.save(); c.translate(float(P[0]),float(P[1])); c.scale(k*(1 if pe>=0 else -1)*max(.55,abs(pe)),k)
    if ang: x0=.105 if ang>0 else -.045; c.translate(x0,0); c.rotate(ang); c.translate(-x0,0)
    p=skia.Path(); p.moveTo(-.050,-.112); p.lineTo(.034,-.114); p.cubicTo(.040,-.086,.062,-.082,.092,-.076); p.cubicTo(.140,-.066,.160,-.040,.156,-.010); p.lineTo(-.056,-.010); p.cubicTo(-.066,-.040,-.052,-.070,-.050,-.112); p.close(); c.drawPath(p,S(.030)); c.drawPath(p,F(cor,1,gl((0,-.11),(.03,0),['#8A5E4E',cor,'#3C2428'],[0,.5,1]))); c.drawPath(ret(-.064,-.016,.164,.012,.012),F('#2A1A20')); c.drawPath(ret(-.056,-.012,.156,-.004,.004),F('#9A7A66',.7)); c.drawPath(el(.104,-.054,.030,.011),F('#FFE9D2',.62)); [c.drawLine(.030+i*.016,-.098+i*.010,.052+i*.016,-.086+i*.007,S(.009,'#E8D2B8',.85)) for i in range(2)]; c.restore()
def membro(c,A,B,k=0.0,w=.060,mao=0.0,cor=TR,joelho=None,raio=None,ab=.4,arco=.42,manga=None):
    """braco: roliço, mais grosso no ombro, com mao de dedos. k = quanto o meio sai para o lado; joelho = ponto explicito"""
    Q=_eixo(A,B,joelho,k,arco); W=np.array([1.42,1.34,1.20,1.10,1.16])*w; d=tubo3(c,Q,W,manga or '#6A5160')[0]; e=Q[-1]; u=d[-1]; n=np.array([-u[1],u[0]])*w*.72; r=e-u*w*.55
    if mao: c.drawLine(*(e-n),*(e+n),S(w*.98)); c.drawLine(*(e-n*.92),*(e+n*.92),S(w*.50,tons(manga or '#6A5160')[2])); a=math.degrees(math.atan2(u[1],u[0])); mao2(c,e+u*mao*.95,a,mao*.98,ab,1 if math.cos(math.radians(a))>=0 else -1,cor)
def perna(c,A,B,k=0.0,pe=1,w=.058,cor=TR,joelho=None,pr=0.,calca=None):
    A,B=np.array(A,float),np.array(B,float); T=B+np.array([0.,-.085]) if pe else B
    if pe and pr: r=math.radians(pr*(1 if pe>=0 else -1)); x0=(.105 if pr>0 else -.045)*(1 if pe>=0 else -1); v=np.array([-x0,-.085]); T=B+np.array([x0+v[0]*math.cos(r)-v[1]*math.sin(r),v[0]*math.sin(r)+v[1]*math.cos(r)])
    J=None if joelho is None else np.array(joelho,float)+(T-B)*.5; tubo3(c,_eixo(A,T,J,k,.30),np.array([1.62,1.50,1.34,1.22,1.18])*w,calca or '#4E3E4C')
    if pe: sapato(c,B,pe,pr,w/.058*1.16)
def gota(c,x,y,k=1.0,a=1.0): c.save(); c.translate(x,y); c.scale(k,k); p=skia.Path(); p.moveTo(0,-.075); p.cubicTo(.020,-.030,.045,-.005,.045,.028); p.cubicTo(.045,.062,.022,.075,0,.075); p.cubicTo(-.022,.075,-.045,.062,-.045,.028); p.cubicTo(-.045,-.005,-.020,-.030,0,-.075); p.close(); c.drawPath(p,F('#CBE8F6',.92*a,None)); c.drawPath(p,S(.016,'#6E8CA8',a)); c.drawPath(el(-.012,.022,.010,.018),F('#FFFFFF',.9*a)); c.restore()
def bengala(c,A,B,w=.036):
    A,B=np.array(A,float),np.array(B,float); u=(B-A)/(np.hypot(*(B-A))+1e-6); c.drawLine(*A,*B,S(w+.020)); c.drawLine(*A,*B,S(w,'#8A5C2C')); c.drawLine(*(A+[-.004,0]),*(B+[-.004,0]),S(w*.30,'#C89456',.8)); c.drawLine(*(B-u*.11),*B,S(w+.020)); c.drawLine(*(B-u*.10),*B,S(w,'#E2BB4A')); q=el(A[0],A[1],.050,.050); c.drawPath(q,F('#E8C04E')); c.drawPath(q,S(.020)); c.drawPath(el(A[0]-.014,A[1]-.016,.012,.012),F('#FFFFFF',.85))
# ------------------------------------------------------------------ elenco
EL=dict(
 eng=D(cab='#93643A',cab2='#6E4726',chapeu='bone',roupa=colete_eng,w=(.268,.305),h=.98,perna=.105),
 chefe=D(cabr=.05,caby=.30,cab='#6C6872',cab2='#D8D6DE',chapeu='coco',roupa=colete_chefe,w=(.355,.500),h=1.02,perna=.15),
 magn=D(cabr=.022,cab='#CFCACF',cab2='#A09AA4',chapeu='cartola',roupa=lambda *a:casaca(*a),w=(.285,.375),h=1.0,perna=.12),
 func=D(cabr=-.045,cab='#D4D0D4',cab2='#A8A2AC',chapeu='quepe',roupa=farda,w=(.300,.390),h=.90,perna=.11),
 leitor=D(cab='#7A512E',cab2='#54361E',chapeu='coco2',roupa=terno,w=(.262,.335),h=1.0,perna=.11),
 velho1=D(cab='#A8A2AA',cab2='#7E7882',chapeu='aba',roupa=lambda *a:simples(*a,cor=('#9A745A','#74523E','#5E4232','#442E22')),w=(.245,.33),h=.93,perna=.11),
 velho2=D(cab='#A8683A',cab2='#7E4A26',chapeu='plana',roupa=lambda *a:simples(*a,cinto='#4A3A34'),w=(.255,.345),h=.92,perna=.11),
 barba=D(cab='#CFCACF',cab2='#A09AA4',chapeu='cocom',roupa=xadrez,w=(.255,.345),h=.93,perna=.11,barba='#D9D6D8'),
 op=D(cab='#8A5C3A',cab2='#5E3C24',chapeu='cocom',roupa=xadrez,w=(.255,.345),h=.93,perna=.11),
 pal=D(cab='#A8683A',cab2='#7E4A26',chapeu='palheta',roupa=lambda *a:simples(*a,cor=('#7C9CC0','#54749C','#446088','#2E4464'),barra='#8A6A48'),w=(.24,.31),h=.86,perna=.10),
 verm=D(cab='#8A5C3A',cab2='#5E3C24',chapeu='coco2',roupa=lambda *a:simples(*a,cor=('#D85048','#B0302E','#942426','#6A1818')),w=(.24,.31),h=.86,perna=.10),
 roxa=D(cab='#8A5C3A',cab2='#5E3C24',chapeu='touca',roupa=vestido,w=(.22,.40),h=1.28,perna=.10,sino=1),
 xale=D(cab='#C9C4CC',cab2='#9A949E',chapeu='coque',roupa=xale,w=(.23,.40),h=1.36,perna=.10,sino=1),
 ruiva=D(cab='#D8702E',cab2='#A04A1A',chapeu='palheta2',roupa=lambda *a:vestido(*a,cor=('#5C86CC','#2E5AA6','#264C8C','#183362'),blusa='#F4F0F2'),w=(.22,.38),h=1.30,perna=.10,sino=1),
 marrom=D(cab='#C89250',cab2='#8E6230',chapeu='plana2',roupa=lambda *a:simples(*a,cor=('#9A8066','#745E48','#5E4C3A','#443628')),w=(.235,.30),h=.84,perna=.10),
)
HAT=dict(bone=lambda c,p:bone(c,p,('#40639F','#F1F4FA','#3A5A96')),coco=lambda c,p:redondo(c,p),coco2=lambda c,p:redondo(c,p,('#9A9692','#B8B3AF','#716E69'),faixa='#4A4548',ab=.590,cp=.434,h=.305),cocom=lambda c,p:redondo(c,p,('#5A4234','#8A6A54','#3A2A20'),faixa='#2E2018'),aba=lambda c,p:redondo(c,p,('#6E5038','#9A7454','#483222'),faixa='#3A2618',ab=.62,cp=.40,h=.28,curl=.10),cartola=lambda c,p:cartola(c,p),quepe=quepe,palheta=palheta,palheta2=lambda c,p:palheta(c,p,('#33508E','#5C7CC0','#223764'),'#E8D8B0'),plana=plana,plana2=lambda c,p:plana(c,p,('#5E4A3A','#8A705A','#3E3026')),touca=touca,coque=coque)
YH=dict(bone=-.285,coco=-.325,coco2=-.325,cocom=-.325,aba=-.330,cartola=-.300,quepe=-.310,palheta=-.36,palheta2=-.38,plana=-.300,plana2=-.300)
def chapeu(c,ch,p,nome=None):
    n=nome or ch.chapeu
    if not n or p.semchapeu: return
    c.save()
    if n in ('touca','coque'): HAT[n](c,p); c.restore(); return
    dx,dy,r=p.solta or (0,0,0); p=D(p,vira=max(-.18,min(.18,p.vira or 0))); c.translate(p.vira*.55+dx,YH[n]+dy-(p.hdy or 0)); c.rotate(r+(p.dha or 0)); HAT[n](c,p); c.restore()
def cabeca(c,ch,p):
    c.save(); c.translate(0,p.ky or 0); c.rotate(p.ang or 0); (c.scale(p.kc,p.kc) if p.kc else None); (c.translate(0,.46),c.scale(2-p.reb[3],p.reb[3]),c.translate(0,-.46)) if p.reb else None; circ=contorno(p)
    if ch.chapeu in ('coque',): chapeu(c,ch,p)
    if p.hatras and ch.chapeu not in ('touca','coque'): chapeu(c,ch,p)
    c.drawPath(circ,F('#FCFAF7',1,gr((-.10,-.12),.66,['#FFFDFB','#FBF7F5','#E9DEEC'] if CLIPE[0]!='C16' else ['#FFF1E8','#FCE8DE','#EFCFCC'],[0,.58,1]))); 
    if p.roxo:
        c.save(); c.clipPath(circ,doAntiAlias=True); c.rotate(-(p.ang or 0)); y=.50-1.02*min(p.roxo,1); on=.024 if p.roxo<1 else 0; q=skia.Path(); q.moveTo(-.6,y); [q.lineTo(x,y+on*math.sin(x*14+(p.q or 0)*.55)+on*.6*math.sin(x*23-(p.q or 0)*.8)) for x in np.linspace(-.6,.6,40)]; q.lineTo(.6,.7); q.lineTo(-.6,.7); q.close(); c.drawPath(q,F('#A152D4',1,gr((-.10,-.14),.66,['#B86CE6','#A050D2','#7A34B0'],[0,.58,1])))
        for i in range(6): a=(i*.37+(p.q or 0)*.018)%1; x=-.33+.13*i+.02*math.sin((p.q or 0)*.2+i); yb=.46-a*.9; (c.drawPath(el(x,yb,.013,.013),S(.007,'#D8A8F4',.75)) if yb>y+.03 and ((p.q or 0)<530 or 590<=(p.q or 0)<=609) else None)
        c.restore()
    cabelo(c,ch,p)
    if not p.costas and not p.semrosto: rosto(c,p)
    if ch.bigode and not p.costas and not p.semrosto: bigode(c,ch,p)
    if p.costas and p.fresta: rosto(c,p)
    if ch.topo and not p.topo: p.topo=ch.topo; p.topocor=ch.cab
    if p.topo:
        c.save(); c.clipPath(circ,doAntiAlias=True); tp=p.topo; q=pol(torto([(-.6,tp+.13),(-.40,tp+.05),(-.20,tp-.02),(0,tp-.045),(.20,tp-.03),(.40,tp+.05),(.6,tp+.14)],.009,.036,.7,False)+[(.6,-.8),(-.6,-.8)]); c.drawPath(q,F(p.topocor or ch.cab)); c.drawPath(q,S(.024)); c.restore()
    c.drawPath(circ,S(E)); (c.save(),c.rotate(-(p.ang or 0)),c.drawPath(cur([(-.395,-.135),(-.365,-.185),(-.320,-.230)]),S(.018,'#FFFFFF',.85)),c.restore()) if p.roxo and p.roxo>.75 else None
    if p.fumo_borda: pass
    if not p.hatras and ch.chapeu not in ('coque',): chapeu(c,ch,p)
    if ch.barba and not p.costas:
        m=p.vira or 0; q=cur([(-.44+m*.2,.10),(-.30+m,.13),(-.10+m*1.2,.115),(m*1.2,.135),(.10+m*1.2,.115),(.30+m,.13),(.44+m*.2,.10),(.40,.42),(.23,.60),(m*.6,.69),(-.23,.60),(-.40,.42)],True,1.0); c.drawPath(q,F(ch.barba,1,gl((-.4,0),(.4,.5),ch.barbat or ['#F2F0F2','#D6D2D6','#ACA6AE'],None))); c.drawPath(q,S(E*.8)); [c.drawPath(cur([(x,.26+abs(x)*.2),(x+.02,.40),(x-.01,.54-abs(x)*.3)]),S(.014,(ch.barbat or ['','','#A29CA6'])[2])) for x in (-.24,-.12,.0,.12,.24)]; boca(c,(p.cara or {}).get('b','reta'),m*1.1,.225,.9)
    c.restore()
_AJ={}
SO_ROSTO={'bos5','lei9','eng1'}   # nestas, a inclinacao medida e so do rosto (chapeu ja estava certo)
VIS=dict(eng1=[(0,(1,0)),(17,(0,0)),(25,(1,0)),(68,(0,1)),(93,(1,1))],eng4=[(0,(0,0)),(370,(0,1)),(385,(0,0))],bos5=[(0,(1,1)),(432,(0,1)),(468,(1,1))],eng5b=[(0,(1,1)),(596,(1,0))],eng10=[(0,(1,1)),(1134,(0,1)),(1135,(0,0))],eng11=[(0,(0,1)),(1354,(1,1)),(1417,(1,0))],bos11=[(0,(1,1)),(1343,(0,1)),(1348,(1,1)),(1361,(0,1))],mag12=[(0,(1,1)),(1594,(0,0)),(1615,(0,1)),(1618,(0,0))],eng13=[(0,(1,1)),(1641,(0,0))],eng13b=[(0,(0,0))],eng16=[(0,(0,0))],vp6=[(0,(0,0))])
# rosto lido no original quando a deteccao automatica falha: q:(olho x,y, angulo, boca x,y) em cabecas
ALVO=dict(eng1={88:(-.100,.030,1,-.125,.205),91:(-.093,.030,1,-.120,.205),92:(-.110,-.012,3,-.125,.220),93:(-.117,.020,3,-.128,.212),94:(-.112,.048,4,-.128,.230),96:(-.124,.037,4,-.135,.220),99:(-.114,.020,4,-.128,.212),106:(-.120,.010,5,-.130,.212)},
r_bos5b={502:(-.120,-.050,4,-.140,.155),505:(-.075,-.035,2,-.066,.185),512:(-.080,-.043,2,-.068,.174),520:(-.045,-.032,1,-.036,.182),530:(-.012,-.020,1,-.006,.190),545:(-.030,.006,1,-.025,.220),555:(-.034,-.012,1,-.050,.205),560:(-.050,-.020,1,-.060,.220),566:(-.093,-.020,1,-.100,.230),575:(-.143,-.020,1,-.143,.228),586:(-.157,.022,1,-.155,.222),612:(-.139,.002,3,-.163,.200),618:(-.139,-.019,3,-.163,.180),630:(-.124,-.050,3,-.168,.178)},
bos8={858:(-.087,.087,0,-.060,.280),868:(-.105,.032,0,-.100,.218),876:(-.115,.026,0,-.115,.218),882:(-.110,.130,0,-.117,.280),888:(-.118,.045,-3,-.105,.244),896:(-.116,.077,-4,-.107,.257),902:(-.100,.080,-8,-.070,.270),910:(-.103,.061,-9,-.026,.237),920:(-.104,.148,-12,-.027,.280),930:(-.092,.058,-8,-.022,.231),942:(-.092,.066,-8,-.022,.240)},
bos11={1334:(-.010,-.034,0,-.010,.165),1342:(.0,-.003,-1,-.005,.190),1346:(.006,.026,-1,-.006,.230),1352:(.0,-.020,0,.0,.190),1362:(.0,-.006,0,.0,.205),1370:(.006,.014,-1,.0,.210),1380:(.0,.0,0,-.010,.190),1390:(.0,-.006,-2,-.013,.190),1400:(-.018,-.010,-1,-.014,.205),1420:(-.020,-.003,-3,-.032,.190),1443:(-.020,-.004,-3,-.032,.192)})
def _alvo(n,q,_c={}):
    if n not in _c:
        from scipy.interpolate import PchipInterpolator; k=sorted(ALVO[n]); _c[n]=(k,PchipInterpolator(k,[ALVO[n][i] for i in k]))
    k,f=_c[n]; return tuple(float(v) for v in f(min(max(q,k[0]),k[-1])))
def ajusta(p,x,y,Dm):
    """soma a correcao medida (original menos nosso) da trilha de cabeca que gerou esta posicao"""
    if not _AJ:
        import json,os; f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'rosto_adj.json'); _AJ['_']=json.load(open(f)) if os.path.exists(f) else {}
    for n,q,X,Y in reversed(REG[-30:]):
        if abs(X-x)<1e-6 and abs(Y-y)<1e-6:
            p=D(p)
            for q0,v in VIS.get(n,()):
                if q>=q0: p.sbv=v
            if n in ALVO and q>=dict(r_bos5b=502,eng1=88).get(n,0): p.alvo=_alvo(n,q)
            j=_AJ['_'].get(n)
            if not j: return p
            i=min(max(int(q)-j['q0'],0),len(j['ang'])-1)
            if n in SO_ROSTO: p.dang=(p.dang or 0)+j['ang'][i]
            else: p.ang=(p.ang or 0)+j['ang'][i]
            for k in ('dex','dey','dsep','dbx','dby','hdy','dsoe','dsod','dha'): p[k]=(p.get(k) or 0)+(j.get(k) or [0]*(i+1))[i]
            p.dbw=(p.dbw or 1.0)*(j.get('dbw') or [1.0]*(i+1))[i]; return p
    return p
def boneco(c,nome,p,x,y,Dm):
    """p: ang, vira, sobe, cara, corpo=(dx,dy,ang), giro (vira do corpo), pernas, bracos, frente (func), tras (func)"""
    ch=EL[nome] if isinstance(nome,str) else nome; p=ajusta(p,x,y,Dm); c.save(); c.translate(x,y); c.scale(Dm,Dm)
    if p.alfa is not None and p.alfa<1: c.saveLayerAlpha(None,int(255*p.alfa))
    bx,by,ba=p.corpo or (0,.45,0); t=p.giro if p.giro is not None else (p.vira or 0); w,h=(p.w or ch.w),(p.h or ch.h); R=math.radians(ba); cs,sn=math.cos(R),math.sin(R); b2c=lambda q:(bx+q[0]*cs-q[1]*sn,by+q[0]*sn+q[1]*cs); px=lambda q:((q[0]-x)/Dm,(q[1]-y)/Dm)
    def pt(q): return b2c(q[1:]) if q[0]=='c' else px(q[1:]) if q[0]=='px' else tuple(q)
    TAM.append(Dm)
    if p.sombra:
        for g in p.pernas or []: P=pt(g['b']); c.drawPath(el(P[0]+.03,P[1]+.012,.21,.040),SOMB())
    if p.tras: p.tras(c,D(pt=pt,b2c=b2c,px=px))
    for g in p.pernas or []: perna(c,pt(g['a']) if 'a' in g else b2c((g['s']*ch.perna,h*.95)),pt(g['b']),g.get('k',0),g.get('pe',1),g.get('w',.058),g.get('cor',TR),pt(g['j']) if g.get('j') else None,g.get('pr',0.),pano(ch,p.roupa)[1])
    def braco(g): membro(c,pt(g['a']) if 'a' in g else b2c((g['s']*w[0]*.93,.085)),pt(g['b']),g.get('k',0),g.get('w',.060),g.get('mao',.060),joelho=pt(g['j']) if g.get('j') else None,raio=g.get('r'),ab=g.get('ab',.4),manga=pano(ch,p.roupa)[0])
    [braco(g) for g in p.bracos or [] if g.get('z',1)<0]
    c.save(); c.translate(bx,by); c.rotate(ba); f=forma(w,h,bool(ch.sino)); c.save(); c.clipPath(f,doAntiAlias=True); (p.roupa or ch.roupa)(c,w,h,t,p.costasc if p.costasc is not None else p.costas); c.restore(); c.drawPath(f,S(E)); c.drawPath(cur([(-w[0]*.90,.17*h),(-w[1]*.86,.48*h),(-w[1]*.90,.74*h)]),S(.018,'#FFFFFF',.30)); c.restore()
    if p.meio: p.meio(c,D(pt=pt,b2c=b2c,px=px))
    [braco(g) for g in p.bracos or [] if g.get('z',1)==1]
    cabeca(c,ch,p)
    if p.suor: gota(c,*p.suor)
    [braco(g) for g in p.bracos or [] if g.get('z',1)==2]
    if p.frente: p.frente(c,D(pt=pt,b2c=b2c,px=px))
    if p.alfa is not None and p.alfa<1: c.restore()
    c.restore()
EL.update(
 magnpreto=D(EL['magn'],cab='#483D49',cab2='#2A222E',cabr=0,caby=.80,franjao=1),
 barbacostas=D(EL['barba'],cab='#F1EEEE',cab2='#8E8894'),
 funccostas=D(EL['func'],cab='#DAD7D6',cab2='#8E8894'),
 chefeblk=D(EL['marrom'],chapeu='coco',cab='#3A3034',cab2='#1E1A1E',roupa=lambda *a:terno(*a,cor=('#5A5462','#38343E','#2A262E','#1A171E'))),
 espec1=D(EL['marrom'],chapeu='coco',roupa=lambda *a:terno(*a,cor=('#8C6E5E','#6E5246','#5E453B','#46322A'))),
 espec2=D(EL['roxa'],chapeu='cartola'),
)
EL.update(
 marrom2=D(EL['marrom'],chapeu='palheta',cab='#8A5C3A',cab2='#5E3C24',roupa=lambda *a:terno(*a,cor=('#7A5E48','#58422F','#483424','#332418'))),
 leitor2=D(EL['velho1'],chapeu='palheta',cab='#D8D4D8',cab2='#A8A2AC',roupa=lambda *a:terno(*a,cor=('#A88A5A','#86693C','#6E552E','#4E3C20'))),
 magnsol=D(EL['magn'],cabr=.05,cab='#2A262E',cab2='#17141A'),
 chefecareca=D(EL['chefe'],tufo=1),
)
