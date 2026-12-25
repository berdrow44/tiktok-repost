# lente.py : desfoque de lente a partir do mapa de distancia. Disco de verdade (bokeh), brilho estoura em bolinha, frente vaza por cima do foco
import numpy as np,cv2
def _disco(r):
    n=int(np.ceil(r))*2+1; y,x=np.mgrid[:n,:n]-n//2; k=np.clip(r+.5-np.hypot(x,y),0,1).astype(np.float32); return k/k.sum()
def _bl(a,r,e2):
    if e2>1: h,w=a.shape[:2]; b=cv2.resize(a,(w//e2,h//e2),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.filter2D(b,-1,_disco(r/e2),borderType=cv2.BORDER_REPLICATE),(w,h),interpolation=cv2.INTER_LINEAR)
    return cv2.filter2D(a,-1,_disco(r),borderType=cv2.BORDER_REPLICATE)
def coc(z,F,ab): return ab*np.clip((z-F)/np.maximum(z,.03),-1.5,1.)   # negativo = na frente do foco
def desfoca(a,z,F,ab,e,folga=.10):
    """ab = raio em px (1080) do que esta no infinito; folga = faixa nitida em volta do foco"""
    c=coc(z,F,ab*e); c=np.sign(c)*np.maximum(np.abs(c)-folga*ab*e,0); fr=np.clip(-c,0,34*e); fu=np.clip(c,0,34*e); lin=np.maximum(a,0)**2.2; y=lin@np.array([.3,.59,.11],np.float32); lin=lin*(1+2.2*np.clip((y-.62)/.38,0,1)**2)[...,None]; out=lin.copy(); R=[r*e for r in (1.6,3.2,6,10.5,17,27)]
    # fundo: cada nivel so junta quem tambem esta desfocado (o personagem nitido nao vaza)
    m=fu.max()
    for i,r in enumerate(R):
        ant=R[i-1] if i else 0.
        if m<=ant*1.02: break
        w=np.clip((fu-ant*.45)/(r*.35+1e-3),0,1)+1e-4; e2=1 if r<5 else 2 if r<14 else 4; n=_bl(np.dstack([lin*w[...,None],w]).astype(np.float32),r,e2); g=n[...,:3]/n[...,3:]; k=np.clip((fu-ant)/(r-ant),0,1)[...,None]; out=out*(1-k)+g*k
    # frente: espalha por cima
    if fr.max()>1.2*e:
        for lo,r in ((1.2,5.),(6.,12.),(13.,24.)):
            w=np.clip((fr-lo*e)/(2.5*e),0,1)*(np.clip((r*1.9*e-fr)/(3*e),0,1) if r<20 else 1)
            if w.max()<.02: continue
            n=_bl(np.dstack([lin*w[...,None],w]).astype(np.float32),r*e,2 if r<14 else 4); al=np.clip(n[...,3:]*1.15,0,1); out=out*(1-al)+n[...,:3]/np.maximum(n[...,3:],1e-3)*al
    s=np.maximum(out,0)**(1/2.2); return np.where(s>.92,.92+.08*(1-np.exp(-(s-.92)/.08)),s).astype(np.float32)
def mapa(z,zmin=.6,zmax=120.):
    """cinza para o video de profundidade: perto claro, longe escuro"""
    return np.clip((np.log(zmax)-np.log(np.clip(z,zmin,zmax)))/(np.log(zmax)-np.log(zmin)),0,1)
