"""Toutes les images d'un épisode : une(i) = image i. NE PAS MODIFIER."""
import sys,os;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/animaux']
import json,importlib
from outils import *
import ep as Z;from ep import T,TK,A0,G2,CUT,NOM,NS,PL,SUB,E,RAC,d,fin,m,mh
AN=importlib.import_module(E['animal']);_c={}
IM=json.load(open(RAC+'/bibliotheque/images.json',encoding='utf-8'))
for k,v in E.get('images',{}).items():IM[k]=dict(v,_d=f'{RAC}/episodes/{Z.NOMEP}/images')
def chemin(n):
    if n not in IM:raise SystemExit(f'IMAGE INCONNUE : {n}')
    b=IM[n].get('_d',RAC+'/bibliotheque');p=[f'{b}/{n}.{x}' for x in('jpg','webp')];p=[x for x in p if os.path.exists(x)]
    if not p:raise SystemExit(f'IMAGE PAS ENCORE FABRIQUÉE : {n}')
    return p[0]
def L(n):
    if n not in _c:
        a=cv2.imread(chemin(n),-1).astype(np.float32)[...,[2,1,0,3]];_c[n]=a[:int(np.where((a[...,3]>128).any(1))[0][-1])+4]
    return _c[n].copy()
def dec(n,g=1.):
    if ('d',n) not in _c:_c['d',n]=cv2.resize(cv2.imread(chemin(n))[...,::-1].astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
    return _c['d',n]*g
def coup(u,n):
    x=u-(fin(n)-T[n]-.5)
    if x<0:return 0.
    k=min(1,x/.14);return (1-(1-k)**3)*(1+.10*math.exp(-12*max(0,x-.14))*math.sin(55*max(0,x-.14)))+.10*max(0,x-.14)/.36
def coups(n,p):
    """instants (absolus) où l'on frappe à la porte"""
    o=[]
    for r in (p.get('porte')or{}).get('frappe',[]):q=T[n]+m(n,r,p['_a']);o+=[q+.12+.27*i for i in range(3)]
    return o
def plan(n,k,u):
    """le plan k de la scène n à l'instant u (secondes depuis le début de la scène) -> image, centre, zoom, tremblement"""
    p=PL[n][k];a0=p['_a'];v=u-a0;q=lambda r:m(n,r,a0);t=T[n]+u;f=dec(p['decor'],p.get('lum',1.15));tr=p.get('tremble',.2);e=0.
    b=p.get('corps')
    if b:
        i=IM[b['image']];a=L(b['image']);fy=0.
        if b.get('grouille') is not None:
            g=q(b['grouille']);fy=li(u,g-.1,g+.4);gx,gy=i.get('ventre',(a.shape[1]/2,a.shape[0]*.55))
            for j in range(3):z=(u*1.15+j*.33)%1;a=bosse(a,gx+130*math.sin(z*6.28+j),gy-130+430*z,120,(.42+.12*math.sin(u*17+j))*fy)
        if b.get('yeux') is not None:
            g=q(b['yeux']);fo=li(u,g,g+.4)
            for x,y,r in i.get('yeux',[]):a=oeil(a,x,y,r,u+x*.01,fo,.42)
            tr+=.2*fo
        if b.get('etire'):
            e=coup(u,n);y0,y1=i['etire'];a=tire_cou(a,i['cou'],(y1-y0)*b.get('force',1.4)*e) if i.get('cou') else tire(a,y0,y1,b.get('force',1.4)*e)
        if b.get('respire'):a=cv2.resize(a,(a.shape[1],int(a.shape[0]*(1+.012*math.sin(u*3.6)))))
        if b.get('penche') is not None:g=q(b['penche']);z=li(u,g,g+1.7);a=penche(a,a.shape[0]*.8,-70*z*math.sin(1+u*.7),1.6);tr+=.2*z
        s=b.get('taille',.35)+b.get('approche',.0)*v;x,y=b['x'],b['y'];te=b.get('teinte',(1.,.97,.88));g=b.get('lum',.62);bas_=b.get('cache_sous')
        if bas_:                                          # le bas du corps passe derrière un lit, un meuble, un rebord
            o=colle(f.copy(),lum(a,te,g,1.15,b.get('couleur',.5)),x,y,s,1.3);Yy=np.mgrid[0:H,0:W][0];mk=np.clip((bas_-Yy)/18,0,1)[...,None].astype(np.float32);f=f*(1-mk)+o*mk
        else:f=pose(f,a,x,y,s,te,g,b.get('contraste',1.15),b.get('couleur',.5),.9,b.get('ombre',.85),b.get('large_ombre',a.shape[1]*s*.4))
    po=p.get('porte')
    if po:
        j=0
        for c_ in coups(n,p):
            z=t-c_
            if 0<=z<.16:j=max(j,1-z/.16)
        kr=0
        if po.get('gratte') is not None:g=q(po['gratte']);kr=g<u<g+.9
        dx=(9*j if int(u*30)%2 else -7*j)+1.6*kr*math.sin(u*70);x0,y0,x1,y1=po['cadre']
        if dx:z=f[y0:y1,x0:x1].copy();f[y0:y1,x0:x1]=cv2.warpAffine(z,np.float32([[1,0,dx],[0,1,0]]),(x1-x0,y1-y0),borderMode=cv2.BORDER_REPLICATE)
        if po.get('pieds'):
            px,py=po['pieds'];Yy,Xx=np.mgrid[py-25:py+25,0:W].astype(np.float32);pa=px+70*math.sin(u*1.7)
            for z in(pa,pa+105):f[py-25:py+25]*=(1-.93*np.exp(-((Xx-z)/24)**4))[...,None]
        tr+=.5*j
    te_=p.get('telephone')
    if te_:                                              # écran du téléphone : sonne (vibre), puis en ligne
        s0,s1=q(te_['sonne']),q(te_['decroche']);so=s0<=u<s1;x0,y0,l_,h_=0,0,460,1000;vi=so and (u-s0)%.9<.5;_k=('tel',0 if u<s0 else 1 if so else 2,int(max(0,u-s1)))
        if _k not in _c:
            def ec(c):
                c.clear(0);c.drawRoundRect(skia.Rect.MakeXYWH(x0,y0,l_,h_),46,46,P('0a0d12' if _k[1]==0 else '24304a'));c.drawRoundRect(skia.Rect.MakeXYWH(l_*.24,-20,l_*.53,62),20,20,P('050505'))
                if _k[1]==0:return
                mx=x0+l_/2;mono(c,te_['texte'][0] if _k[1]==1 else 'EN LIGNE 00:%02d'%_k[2],mx,y0+h_*.13,l_*.092,'c9d2e6')
                c.drawCircle(mx,y0+h_*.29,l_*.17,P('3a4458'));c.drawCircle(mx,y0+h_*.265,l_*.06,P('8b96ad'));c.drawOval(skia.Rect.MakeXYWH(mx-l_*.10,y0+h_*.315,l_*.20,h_*.045),P('8b96ad'));mono(c,te_['texte'][1],mx,y0+h_*.49,l_*.23,'ffffff')
                if _k[1]==1:c.drawCircle(mx-l_*.23,y0+h_*.66,l_*.11,P('c62a2a'));c.drawCircle(mx+l_*.23,y0+h_*.66,l_*.11,P('2fa84f'))
                else:c.drawCircle(mx,y0+h_*.66,l_*.11,P('c62a2a'))
            _c[_k]=cv2.warpPerspective(calque(ec),cv2.getPerspectiveTransform(np.float32([[0,0],[l_,0],[l_,h_],[0,h_]]),np.float32(te_['coins'])),(W,H),flags=cv2.INTER_AREA)
        o=_c[_k];al=o[...,3:]/255;f=f*(1-al)+o[...,:3]*.95
        if vi:f=cv2.warpAffine(f.astype(np.float32),np.float32([[1,0,5*math.sin(u*150)],[0,1,2*math.cos(u*170)]]),(W,H),borderMode=cv2.BORDER_REPLICATE);tr+=.15
    if p.get('noir') and v<.08 and k:f=f*.05
    cx,cy,z=p.get('camera',[540,960,1.15])
    for c_ in p.get('zooms',[]):g=q(c_[0]);h_=li(u,g,g+c_[4] if len(c_)>4 else g+.35);cx+=(c_[1]-cx)*h_;cy+=(c_[2]-cy)*h_;z+=(c_[3]-z)*h_
    return f,(cx,cy-120*e*min(1,.34/max(.2,(b or {}).get('taille',.35)))),z*(1-.32*e),min(1.,tr)
def scene(n,u):
    k=max(j for j,p in enumerate(PL[n]) if u>=p['_a']-1e-6);return plan(n,k,u)
VN,VS_=E['piege'].get('visage','homme'),E['piege'].get('sourire','homme_sourire')
def visage(k,t,pulse,so=0.):
    i=IM[VS_ if k else VN];a=L(VS_ if k else VN);bx,by=i.get('bouche',(458,785))
    if so:
        h_,w_=a.shape[:2];Y_,X_=np.mgrid[0:h_,0:w_].astype(np.float32);q=np.exp(-((Y_-by)/75)**2);x=X_-bx;a=cv2.remap(a,bx+x/(1+.38*so*q*np.exp(-(x/230)**4)),(Y_+52*so*np.minimum(1,np.abs(x)/150)**2*q).astype(np.float32),cv2.INTER_LINEAR)
    for j,(x,y,r) in enumerate(i['yeux']):
        if k:a[...,:3]=bosse_plate(a[...,:3],x,y,60,.22)
        a=oeil(a,x,y,r+5*pulse,t+j*.6,min(1,pulse),.30)
    if pulse>.3:q=(t*.55)%1;a=bosse(a,250+60*math.sin(q*5),420+430*q,75,.30*pulse)
    return a
def oe(j):x,y,_=IM[VS_]['yeux'][j%2];return 540+(x-450)*1.18,1990-(1600-y)*1.18
def gros(a,g=.66):
    f=np.zeros((H,W,3),np.float32)+12;f=colle(f,lum(a,(1.,.97,.88),g,1.4,.5),540,1990,1.18,1.);Yy,Xx=np.mgrid[0:H,0:W].astype(np.float32);return f*(1/(1+(np.hypot(Xx-540,(Yy-800)*.8)/500)**4)+.02)[...,None]
def cherche_sourire():return E['piege'].get('moment','sourit')
BASC=m('gesicht',E['piege']['bascule'])-.05
def gesicht(u):
    p=BASC;q=m('gesicht',cherche_sourire());k=u>=p;f=gros(visage(k,u,.15*li(u,p,p+.4)+.85*li(u,q-.1,q+.4),.9*li(u,q-.2,q+.8) if k else 0));e=li(u,q,q+.7);return f,(540+75*e,860-90*e),1.+.75*e,.35
def cadre(f,cx,cy,z):
    lw=W/z;hh=H/z;cx=min(max(cx,lw/2),W-lw/2);cy=min(max(cy,hh/2),H-hh/2);s=lw/540
    return cv2.warpAffine(f.astype(np.float32),np.float32([[s,0,cx-lw/2],[0,s,cy-hh/2]]),(540,960),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
def ecran(i,u,ov):
    if ov>0:x0,y0=oe(i);g=gros(visage(1,u+i*.4,1.));return cv2.resize(g[int(y0-190):int(y0+190),int(x0-107):int(x0+107)],(540,960))
    n=f's{i%NS}';f,(cx,cy),z,_=scene(n,(fin(n)-T[n])*(.45+.5*((u*.22+i*.13)%1)));return cadre(f,cx,cy,max(z,1.3))
def wand(u):
    f=np.zeros((H,W,3),np.float32);p=m('wand',E['reveil']['moment'])
    for i in range(4):g=cv2.resize(ecran(i,u,u-p-.16*i),(528,948));x,y=(i%2)*540+6,(i//2)*960+6;f[y:y+948,x:x+528]=g*(1.25 if (int(u*30)+i*7)%41 else .5)
    return f,(540,960),1.,.02
def auge(u):
    g=gros(visage(1,u,1.,.5),.9);e=li(u,0,2.8);x,y=oe(0);y+=34*e;r=150-62*e;f=cv2.resize(cv2.getRectSubPix(g.astype(np.float32),(int(2*r),int(2*r*16/9)),(x,y)),(W,H),interpolation=cv2.INTER_CUBIC);return f*1.15,(540,960),1.,.12
def bandeau(n,h_):
    if ('h',n) in _c:return _c['h',n]
    def g(c):c.clear(0);mono(c,f'VIDÉO TÉLÉPHONE {n}  {h_}',70,230,42,'dfe6df',False);sceau(c,975,214,52)
    _c['h',n]=calque(g);return _c['h',n]
def signes(c,t):
    """les cinq signes : cinq pupilles qui se remplissent de rouge"""
    if not Z.SIG or t<DSIG:return
    for i,q in enumerate(Z.SIG):
        x=W/2+(i-(len(Z.SIG)-1)/2)*92;k=1+1.1*math.exp(-7*(t-q)) if t>=q else 1.;c.save();c.translate(x,1312);c.scale(k,k);a=skia.Path();a.moveTo(0,-34);a.quadTo(24,0,0,34);a.quadTo(-24,0,0,-34)
        c.drawPath(a,P('000000',14));c.drawPath(a,P('e02828' if t>=q else '3a3436'));c.drawPath(a,P('ffffff',4));c.restore()
def elan(t):return 1+sum(.13*math.exp(-6*(t-q)) for q in Z.SIG if t>=q)      # petit coup de zoom à chaque signe
AL=E.get('alerte',{});DSIG=T['karte']+m('karte',AL['chiffre']) if 'chiffre' in AL else A0
def sous(c,t):
    signes(c,t)
    for a,b,x in SUB:
        if a<=t<b:
            n=int((t-a)*38)+1
            for i,q in enumerate(x.split('|')):mono(c,q[:max(0,n)],W/2,1420+i*78,60);n-=len(q)
def fond_carte(c,titre):c.clear(C('16050a'));c.drawRect(skia.Rect(70,250,W-70,1230),P('c9d2e6',7));c.drawRect(skia.Rect(70,250,W-70,410),P('a81420'));mono(c,titre,W/2,356,94,'ffffff')
def carte(c,u):
    fond_carte(c,"MESSAGE D'URGENCE")
    if AL.get('grand') and u>=DSIG-T['karte']:
        z=u-(DSIG-T['karte']);c.save();c.translate(W/2,820);k=1+.6*math.exp(-9*z)+.03*z;c.scale(k,k);mono(c,AL['grand'][0],0,60,430,'e02828');mono(c,AL['grand'][1],0,240,130,'ffffff');c.restore();return
    sceau(c,W/2,680,225)
    for i,x in enumerate(('SOCIÉTÉ DE PROTECTION','CONTRE LES CRÉATURES','INTERDITES')):mono(c,x,W/2,985+i*68,60)
    if u>1.6 and int((9+u%1)*4)%2==0:c.drawRect(skia.Rect(150,1155,W-150,1215),P('a81420'));mono(c,'ALERTE NIVEAU 5',W/2,1203,50,'ffffff')
def silh(n,h_):
    """silhouette d'un corps : « homme », « animal » (celui du début) ou une image de corps"""
    if ('s',n) not in _c:
        if n=='homme':
            a=np.zeros((700,250),np.float32);cv2.circle(a,(125,62),58,255,-1);cv2.rectangle(a,(105,110),(145,150),255,-1);cv2.ellipse(a,(125,270),(92,140),0,0,360,255,-1);cv2.rectangle(a,(62,330),(188,430),255,-1)
            for x in(88,162):cv2.line(a,(x,420),(x,690),255,52)
            for x in(38,212):cv2.line(a,(x,220),(x,430),255,34)
        elif n=='animal':a=calque(lambda c:(c.clear(0),c.translate(540,1200),AN.silhouette(c) if hasattr(AN,'silhouette') else bestiole(c,0,ombre=False)))[...,3]
        else:a=L(n)[...,3]
        y=np.where((a>128).any(1))[0];x=np.where((a>128).any(0))[0];_c['s',n]=a[y[0]:y[-1]+1,x[0]:x[-1]+1]
    a=_c['s',n];l_=int(a.shape[1]*h_/a.shape[0]);k=min(1,270/l_);return cv2.resize(a,(int(l_*k),int(h_*k)),interpolation=cv2.INTER_AREA)
def schema(t):
    u=t-T['schema'];o=calque(lambda c:(fond_carte(c,E['parasite'].get('nom','LE LOCATAIRE').upper()),sceau(c,W/2,140,96)))[...,:3];CO=E['parasite']['corps'];e=[m('schema',x['moment']) for x in CO[1:]];k=sum(u>=x for x in e);HT=(90,230,430,700);X=(185,365,590,840)
    for i,x in enumerate(CO[:4]):
        if i>k:continue
        q=silh(x['image'],x.get('haut',HT[i]));h_,w_=q.shape;y0,x0=1190-h_,int(np.clip(X[i]-w_/2,84,996-w_));vide=i<k;al=(q/255)[...,None];ap=min(1,(u-(0 if i==0 else e[i-1]))/.15);col=np.float32([70,80,110]) if vide else ver(t,h_,w_,5+h_/90.,2.)*.95
        if vide:al=al*(1-.55*(cv2.GaussianBlur(q,(0,0),5)/255)[...,None])
        z=o[y0:y0+h_,x0:x0+w_];z[:]=z*(1-al*ap)+col*al*ap
    q=calque(lambda c:(c.clear(0),sous(c,t)));a=q[...,3:]/255;return np.clip(o*(1-a)+q[...,:3],0,255).astype(np.uint8)
def horreur(t,i):
    k=max(j for j,x in enumerate(CUT) if t>=x-1e-6);n=NOM[k];u=t-CUT[k]
    if n=='karte':return vhs(calque(lambda c:(carte(c,u),sous(c,t)))[...,:3].astype(np.uint8),i,3.6 if u<.10 else .8)
    if n=='schema':return vhs(schema(t),i,3.6 if u<.10 else .8)
    if n=='bug':return np.zeros((H,W,3),np.uint8)
    f,(cx,cy),z,p=dict(gesicht=gesicht,wand=wand,auge=auge)[n](u) if n in('gesicht','wand','auge') else scene(n,u)
    f=telephone(cadre(f,cx,cy,z*elan(t)),u+k*9.3,i,0,k+1,p,False).astype(np.float32)
    def ex(c):
        c.clear(0);sous(c,t)
        if n=='auge':mono(c,'VOUS REGARDEZ DEPUIS %02d:%02d'%divmod(int(t),60),W/2,230,52,'ff5a4a')
        if n=='wand':
            for j in range(4):
                if int(t*2+j)%2:c.drawCircle((j%2)*540+490,(j//2)*960+60,14,P('e02828'))
    B=[] if n in('wand','auge') else [bandeau('%02d'%(NS+1),'???') if n=='gesicht' else bandeau('%02d'%(int(n[1:])+1),E['scenes'][int(n[1:])]['heure'].upper())]
    for o in B+[calque(ex)]:q=o[...,3:]/255;f=f*(1-q)+o[...,:3]
    f=np.clip(f,0,255).astype(np.uint8);ch=[0.]+([p['_a'] for p in PL[n][1:]] if n in PL else [BASC] if n=='gesicht' else []);return vhs(f,i,3.6) if any(0<=u-x<.07 for x in ch) else f
# ---------- début et fin mignons
def bestiole(c,t,app=(9,9,9,9,9),mou=0.,regard=0.,ver_=0.,rond=0.,loge=0.,ombre=True):
    e=dict(mou=mou,regard=regard,ver=ver_)
    for j in AN.ORDRE:
        a=app[j]
        if a<=0:continue
        k=clamp(a/.26)**2.2;dx,dy=AN.DEPART[j];c.save();c.translate(lerp(dx,0,k),lerp(dy,0,k));c.rotate(lerp(-70,0,k));AN.PIECES[j](c,t,e);c.restore()
    if rond<=0:return
    x,y,r=AN.FENETRE;c.save();c.translate(x,y);c.scale(r/128,r/128);c.drawCircle(0,0,116,P('ffe9c0',a=int(225*rond)))
    if not loge:                                          # personne : un petit lit et une pancarte
        c.drawRect(skia.Rect(-72,40,60,66),P('d9702c'));c.drawRect(skia.Rect(-72,40,60,66),P(TRAIT,6));c.drawRect(skia.Rect(-70,20,-30,42),P('ffffff'));c.drawRect(skia.Rect(-70,20,-30,42),P(TRAIT,5))
        c.save();c.rotate(-6+3*math.sin(t*5));c.drawRect(skia.Rect(-76,-62,76,-8),P('fff6d8'));c.drawRect(skia.Rect(-76,-62,76,-8),P(TRAIT,6));texte(c,'À LOUER',0,-22,31,'ff4a3d');c.restore()
    else:                                                 # le locataire, tout content
        w_=[(-70,52),(-20,72),(44,50),(38,6),(-22,4),(-40,-36),(10,-58)];pa=courbe([(px,py+4*math.sin(t*8+i)) for i,(px,py) in enumerate(w_)],False);s=.4+.6*rond;c.save();c.scale(s,s);c.drawPath(pa,P(TRAIT,56));q=skia.Path();P('000000',42).getFillPath(pa,q);bandes(c,q,-90,100,t,1.,7);hx,hy=14,-60+4*math.sin(t*8+6);c.drawCircle(hx,hy,34,P(TRAIT));c.drawCircle(hx,hy,27,P('e2433a'))
        for z in(-11,11):c.drawCircle(hx+z,hy-6,9,P('ffffff'));c.drawCircle(hx+z+2,hy-5,5,P('000000'))
        c.drawPath(courbe([(hx-11,hy+9),(hx,hy+17),(hx+11,hy+9)],False),P(TRAIT,5));c.restore()
    c.drawCircle(0,0,122,P(TRAIT,9));c.restore()
DEB=E['debut'];FN=E['fin']
SUBH={'h':Z.titres('h',18,1),'t':Z.titres('t',18,1)}
def sous_titre(c,u,fin_):
    B=SUBH['t' if fin_ else 'h']+[(99,'')]
    for (a_,x),(b_,_) in zip(B,B[1:]):
        if a_<=u<b_:
            if not fin_ and a_==B[-2][0]:x=E['debut'].get('coupe',x)
            texte(c,x,W/2,1420,98,'ffffff',.8+.2*ressort(u-a_,4,14))
def scene_propre(t,fin_):
    """animal qui a sa propre mise en scène (oiseau_os)"""
    if 'gr' not in _c:_c['gr']=grain()
    u=t-TK if fin_ else t;f=AN.fin(u,mh(FN['moment'],'t'),d('t')+.05,_c['gr']) if fin_ else AN.debut(u,mh(DEB['vole']),mh(DEB['tombe']),Z.C0,_c['gr'])
    q=calque(lambda c:(c.clear(0),sous_titre(c,u,fin_)));a=q[...,3:].astype(np.float32)/255;return np.clip(f*(1-a)+q[...,:3],0,255).astype(np.uint8)
def mignon(t,fin_=False):
    if hasattr(AN,'debut'):return scene_propre(t,fin_)
    if 'gr' not in _c:_c['gr']=grain()
    s=skia.Surface(W,H);c=s.getCanvas();u=t-TK if fin_ else t;X=-1000;fx,fy,_=AN.FENETRE;tx,ty=AN.TETE
    if fin_:
        q=mh(FN['moment'],'t');k=li(u,q-.15,q+.1);z2=li(u,d('t')+.05,d('t')+.5);cx,cy,z=X+20+(tx-20)*z2,-200+(ty+200)*z2,1.45+.35*k+1.5*z2;g=lambda:bestiole(c,u,mou=0.,regard=z2,ver_=li(u,q,q+.25),rond=k*(1-z2),loge=1)
    else:
        a=[mh(x) for x in DEB['pieces']];n,p=mh(DEB['mais']),mh(DEB['dedans']);y=li(u,p-.15,p+.1);sh=lambda x:9*math.exp(-9*(u-x))*math.sin((u-x)*70) if u>x else 0
        cx,cy,z=X+20+(fx-17)*y,-190+30*y+sum(map(sh,a)),1.35+.15*li(u,a[1]-.1,a[1]+.1)+.2*li(u,n,n+.2)+.75*y
        D0=a[0]-.42;q=mh(DEB['pas']);avant=u<a[0]-.24      # d'abord l'animal fini mais sans vie, puis on le refait pièce par pièce
        if avant:cx,cy,z=X+15,-190+(4*math.sin(u*60)*math.exp(-6*(u-q)) if u>q else 0),1.62-.16*li(u,0,.35)+.22*li(u,q-.05,q+.12)-.3*li(u,D0,a[0]-.24)
        def g():
            if avant:
                k=clamp((u-D0)/.18)
                if k>=1:return
                c.save();c.translate(0,-150);c.scale(1-k,1-k);c.rotate(160*k);c.translate(0,150);bestiole(c,0,mou=1.);c.restore()
                if u<D0:texte(c,'?',-58,-335-10*abs(math.sin(u*7)),150,'ffffff',.8+.2*ressort(u,4,10))
            else:bestiole(c,0 if u>n else u,app=[u-x+.22 for x in a],mou=li(u,n-.05,n+.25),rond=y)
    prairie(c,cx,cy,z,u);c.save();c.translate(W/2,H/2);c.scale(z,z);c.translate(-cx,-cy);c.save();c.translate(X,-6);g();c.restore()
    if not fin_:
        for x,(ex,ey) in zip(a,AN.ECLATS):eclat(c,X+ex,ey,u-x)
    c.restore();B=SUBH['t' if fin_ else 'h']+[(99,'')]
    for (a_,x),(b_,_) in zip(B,B[1:]):
        if a_<=u<b_:
            if not fin_ and a_==B[-2][0]:x=E['debut'].get('coupe',x)
            texte(c,x,W/2,1420,98,'ffffff',.8+.2*ressort(u-a_,4,14))
    im=s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].astype(np.float32);return np.clip(im+_c['gr'],0,255).astype(np.uint8)
def une(i):
    t=i/30;return mignon(t) if t<A0-1e-6 else mignon(t,True) if t>=TK-1e-6 else horreur(t,i)
