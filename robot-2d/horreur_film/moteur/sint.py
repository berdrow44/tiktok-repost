# sint.py : instrumentos e texturas feitos so com numpy/scipy (nenhum som baixado). Tudo em 48 kHz.
import numpy as np
from scipy.signal import lfilter, butter, sosfilt, sosfiltfilt, fftconvolve, stft, istft
SR=48000; FPS=30.0
def s(q): return q/FPS                                  # quadro -> segundos
def n(t): return int(round(t*SR))
def T(d): return np.arange(n(d))/SR
def nota(m): return 440.0*2**((m-69)/12)
_N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def mid(x):
    """'F#4' -> 66"""
    if not isinstance(x,str): return x
    k=_N[x[0]]; r=x[1:]
    if r[0]=='#': k+=1; r=r[1:]
    elif r[0]=='b': k-=1; r=r[1:]
    return 12*(int(r)+1)+k
def db(x): return 10**(x/20)
def env(t,a=.005,d=.2,su=0.,r=.05,dur=None):
    """ataque, queda, sustentacao, soltura"""
    dur=t[-1] if dur is None else dur; e=np.minimum(1,t/max(a,1e-4))*(su+(1-su)*np.exp(-np.maximum(t-a,0)/max(d,1e-4))); return e*np.clip((dur-t)/max(r,1e-4),0,1)
def pb(x,f,o=2): return sosfilt(butter(o,min(f,SR*.49),'low',fs=SR,output='sos'),x)
def pa(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def pf(x,a,b,o=2): return sosfilt(butter(o,[a,min(b,SR*.49)],'band',fs=SR,output='sos'),x)
def branco(d,sem=0): return np.random.default_rng(sem).standard_normal(n(d))
def suave(x,k): k=max(3,int(k)); w=np.hanning(k); return np.convolve(np.pad(x,k,mode='edge'),w/w.sum(),'same')[k:-k]
# ---- texturas de ruido com filtro que anda no tempo
def molda(d,fn,sem=0,nf=1024):
    """ruido branco esculpido no espectro: fn(t,f)->ganho, t e f em grade"""
    x=branco(d+.1,sem); f,t,Z=stft(x,SR,nperseg=nf,noverlap=nf*3//4); G=fn(t[None],np.maximum(f,1.)[:,None]); _,y=istft(Z*G,SR,nperseg=nf,noverlap=nf*3//4); y=y[:n(d)]; return np.pad(y,(0,n(d)-len(y)))
def banda(t,f,fc,lar): return np.exp(-.5*(np.log2(f/fc)/lar)**2)
def curva(t,P): k=sorted(P); return np.interp(t,k,[P[i] for i in k])
def lcurva(t,P): k=sorted(P); return np.exp(np.interp(t,k,[np.log(P[i]) for i in k]))
# ---- modos (metal, madeira, vidro)
def modos(d,L,sem=0):
    """L=[(freq,amp,queda s)]"""
    t=T(d); g=np.random.default_rng(sem); return sum(a*np.sin(2*np.pi*f*t+g.uniform(0,.6))*np.exp(-t/q_) for f,a,q_ in L)
def barra(d,f0,am=1.,q0=.8,br=.75,k=8,sem=0):
    """barra de aco solta: parciais fora da serie harmonica"""
    r=[1,2.756,5.404,8.933,13.34,18.64,24.81,31.87][:k]; g=np.random.default_rng(sem); return modos(d,[(f0*x*g.uniform(.994,1.006),am*br**i,q0/(1+.55*i)) for i,x in enumerate(r) if f0*x<SR*.45],sem)
def clique(d,a,b,q_,sem=0): t=T(d); return pf(branco(d,sem),a,b)*np.exp(-t/q_)
# ---- instrumentos
_c={}
def memo(f):
    def g(*a,**k):
        ch=(f.__name__,a,tuple(sorted(k.items())))
        if ch not in _c: _c[ch]=f(*a,**k)
        return _c[ch]
    return g
@memo
def pizz(m,d=.55,v=1.):
    t=T(d); f=nota(m); y=np.zeros_like(t)
    for h in range(1,15):
        if f*h>16000: break
        y+=np.sin(2*np.pi*f*h*(1+.00006*h*h)*t+h*.7)*h**-(1.55-.35*v)*np.exp(-t*(6.5+2.6*h+f*.004))
    b=pf(branco(d,int(m)),300,2600)*np.exp(-t/.006)*.35; y=y+b*v; y+=.35*pf(y,180,420); return y*np.minimum(1,t/.0015)*np.clip((d-t)/.03,0,1)
@memo
def banjo(m,d=.7,v=1.):
    f=nota(m); N=int(SR/f-.5); x=np.zeros(n(d)); g=np.random.default_rng(int(m)*3); b=g.uniform(-1,1,N); b=lfilter([1-.35*v,.35*v],[1],b); x[:N]=b; a=np.zeros(N+2); a[0]=1; r=.5**(1/(f*.16)); a[N]=-r*.56; a[N+1]=-r*.44; y=lfilter([1],a,x); y=pa(y,170); y=y+.7*pf(y,650,1500)+.35*pf(y,2400,4200); t=T(d); return y*np.clip((d-t)/.04,0,1)*np.exp(-t/.42)*.42
@memo
def viola(m,d=1.4,v=1.):
    f=nota(m); N=int(SR/f-.5); x=np.zeros(n(d)); g=np.random.default_rng(int(m)*7+1); b=g.uniform(-1,1,N); b=lfilter([.45],[1,-.55],b); x[:N]=b; a=np.zeros(N+2); a[0]=1; r=.5**(1/(f*.75)); a[N]=-r*.5; a[N+1]=-r*.5; y=lfilter([1],a,x); y=pa(y,75); y+=.5*pf(y,90,230); t=T(d); return y*np.clip((d-t)/.08,0,1)*.6
@memo
def baixo(m,d=.6,v=1.):
    t=T(d); f=nota(m)*(1+.018*np.exp(-t/.02)); ph=2*np.pi*np.cumsum(f)/SR; y=sum(np.sin(ph*h)*a*np.exp(-t*(2.6+1.9*h)) for h,a in ((1,1.),(2,.62),(3,.34),(4,.18),(5,.10),(6,.06))); y+=pf(branco(d,int(m)),500,1800)*np.exp(-t/.008)*.14; return y*np.minimum(1,t/.003)*np.clip((d-t)/.05,0,1)
@memo
def arco(m,d,v=1.,corte=2600,at=.12,so=.18,trem=0.,sem=0,vib=1.):
    """naipe de cordas: 6 serras desafinadas"""
    t=T(d); f=nota(m); g=np.random.default_rng(int(m)*11+sem); y=np.zeros_like(t); L=np.zeros_like(t)
    for i in range(6):
        fi=f*2**(g.uniform(-9,9)/1200)*(1+vib*.0032*np.sin(2*np.pi*g.uniform(4.7,5.9)*t+g.uniform(0,6))*np.minimum(1,t/.35)); ph=(np.cumsum(fi)/SR+g.uniform())%1; dt=f/SR; w=2*ph-1; b=np.where(ph<dt,-(ph/dt-1)**2,0)+np.where(ph>1-dt,((ph-1)/dt+1)**2,0); y+=(w+b)
    y=pb(y/6,corte*(1+.6*(v-1)),2); y=pb(y,min(corte*2.2,14000),1); y+=.5*pf(y,250,520)+.25*pf(y,900,1500)
    e=np.minimum(1,t/at)**1.3*np.clip((d-t)/so,0,1)
    if trem: k=suave(np.repeat(g.uniform(.25,1,int(d*trem)+3),int(SR/trem)+1)[:len(t)],SR/trem*.55); e=e*k
    return y*e
@memo
def fagote(m,d=.4,v=1.):
    t=T(d); f=nota(m)*(1+.004*np.sin(2*np.pi*5*t)); ph=2*np.pi*np.cumsum(f)/SR; fz=nota(m); y=np.zeros_like(t)
    for h in range(1,22):
        k=fz*h
        if k>7000: break
        y+=np.sin(ph*h+h*.4)*(h**-.75)*(.25+1.3*np.exp(-.5*((k-480)/190)**2)+.55*np.exp(-.5*((k-1150)/260)**2))*np.exp(-k/3600)
    y+=.05*pf(branco(d,int(m)),500,2500); return y*np.minimum(1,t/.018)*np.clip((d-t)/.05,0,1)*(.75+.25*np.exp(-t/.09))*.5
@memo
def celesta(m,d=1.4,v=1.):
    t=T(d); f=nota(m); return (np.sin(2*np.pi*f*t)*np.exp(-t/.55)+.45*np.sin(2*np.pi*f*3.99*t)*np.exp(-t/.16)+.16*np.sin(2*np.pi*f*9.1*t)*np.exp(-t/.05)*(f*9.1<20000)+.25*np.sin(2*np.pi*f*2.0*t)*np.exp(-t/.3))*np.minimum(1,t/.001)*np.clip((d-t)/.1,0,1)
@memo
def sino(m,d=2.,v=1.):
    f=nota(m); return modos(d,[(f,1,.9),(f*2.756,.55,.45),(f*5.404,.3,.22),(f*8.93,.12,.1)],int(m))
@memo
def piano(m,d=.6,v=1.):
    """piano de saloon: duas cordas levemente fora de tom"""
    t=T(d); f=nota(m); y=np.zeros_like(t)
    for de in (-7,6):
        fz=f*2**(de/1200)
        for h in range(1,17):
            k=fz*h*np.sqrt(1+.0005*h*h)
            if k>15000: break
            y+=np.sin(2*np.pi*k*t+h+de)*h**-(1.25-.25*v)*np.exp(-t*(1.6+.55*h+f*.0022))*abs(np.sin(np.pi*h/7.6))
    y+=pf(branco(d,int(m)),900,4200)*np.exp(-t/.004)*.35; return y*np.minimum(1,t/.0012)*np.clip((d-t)/.05,0,1)*.55
@memo
def assobio(m,d=.6,v=1.,de=0):
    """assobio humano, com escorregada curta no comeco (de = semitons)"""
    t=T(d); f=nota(m)*2**(de/12*np.exp(-t/.045))*(1+.0065*np.sin(2*np.pi*5.4*t)*np.clip((t-.12)/.2,0,1)); ph=2*np.pi*np.cumsum(f)/SR; y=np.sin(ph)+.06*np.sin(2*ph)+.015*np.sin(3*ph); sp=pf(branco(d,int(m)),nota(m)*.86,min(nota(m)*1.16,20000))*.10+pf(branco(d,int(m)+9),4000,9000)*.012; e=np.minimum(1,t/.035)*np.clip((d-t)/.07,0,1); return (y+sp)*e*(.86+.14*np.sin(2*np.pi*5.4*t))
@memo
def metal_(m,d=.5,v=1.):
    """metais abafados (naipe pequeno)"""
    t=T(d); f=nota(m)*(1-.010*np.exp(-t/.03)); ph=2*np.pi*np.cumsum(f)/SR; b=np.minimum(1,t/.05)*(.55+.45*np.exp(-t/.18)); y=np.zeros_like(t)
    for h in range(1,18):
        if nota(m)*h>12000: break
        y+=np.sin(ph*h+.2*h)*np.exp(-(h-1)*(.42-.20*b*v))
    return y*np.minimum(1,t/.022)*np.clip((d-t)/.06,0,1)*(.7+.3*np.exp(-t/.12))*.5
# ---- percussao
@memo
def bloco(hz=1050,d=.16,v=1.): t=T(d); return (np.sin(2*np.pi*hz*t)*np.exp(-t/.020)+.5*np.sin(2*np.pi*hz*1.51*t)*np.exp(-t/.012)+.18*pf(branco(d,int(hz)),1500,6000)*np.exp(-t/.003))
@memo
def bumbo(d=.45,v=1.): t=T(d); f=46+78*np.exp(-t/.032); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.15)+.10*pf(branco(d,3),1200,4000)*np.exp(-t/.004)
@memo
def vassoura(d=.18,v=1.,sem=0): t=T(d); return pf(branco(d,sem+40),1800,9500)*np.exp(-t/.055)*np.minimum(1,t/.004)
@memo
def ganza(d=.07,v=1.,sem=0): t=T(d); return pa(branco(d,sem+60),6200)*np.minimum(1,t/.012)*np.exp(-t/.020)
@memo
def caixa_(d=.2,v=1.,sem=0): t=T(d); return pf(branco(d,sem+80),900,9000)*np.exp(-t/.060)*.8+np.sin(2*np.pi*(185+60*np.exp(-t/.01))*t)*np.exp(-t/.045)*.7
@memo
def timpano(m,d=1.5,v=1.): f=nota(m); return modos(d,[(f,1,.42),(f*1.504,.55,.30),(f*1.742,.35,.22),(f*2.0,.30,.18),(f*2.245,.18,.14)],int(m))+clique(d,120,900,.010,int(m))*.5
def prato(d,pico,sem=0): t=T(d); x=pa(branco(d,sem+90),3800); a=np.where(t<pico,(t/pico)**2.6,np.exp(-(t-pico)/.9)); return x*a*np.clip((d-t)/.05,0,1)
# ---- espaco
def sala(d=1.5,q_=.42,sem=5,corte=5200,pre=.014):
    t=T(d); L=[]
    for k in (0,1): x=pb(branco(d,sem+k*17),corte)*np.exp(-t/q_); x=pa(x,160); x[:n(pre)]=0; L.append(x/np.sqrt((x**2).sum()))
    return np.stack(L,1)
def reverbera(x,ir): return np.stack([fftconvolve(x[:,k],ir[:,k])[:len(x)] for k in (0,1)],1)
class Pista:
    """pista estereo da duracao do video, com mandada de reverberacao"""
    def __init__(p,dur): p.N=n(dur); p.a=np.zeros((p.N,2)); p.r=np.zeros((p.N,2))
    def poe(p,x,t,g=0.,pan=0.,rev=-14.,larg=0.):
        """t em segundos, g em dB, pan -1..1, larg: atraso entre lados em ms"""
        x=np.asarray(x,float); a=(pan+1)*np.pi/4; L=(np.cos(a)*1.414,np.sin(a)*1.414) if x.ndim==1 else (1,1); i=n(t)
        for k in (0,1):
            y=(x if x.ndim==1 else x[:,k])*L[k]*db(g); j=i+(n(larg/1000) if k else 0); a0=max(0,-j); b0=min(len(y),p.N-j)
            if b0<=a0: continue
            p.a[j+a0:j+b0,k]+=y[a0:b0]
            if rev>-60: p.r[j+a0:j+b0,k]+=y[a0:b0]*db(rev)
    def sai(p,ir): return p.a+reverbera(p.r,ir)
def lufs(x):
    """volume integrado (ITU-R BS.1770, com porta)"""
    f0,G,Q=1681.974450955533,3.999843853973347,.7071752369554196; K=np.tan(np.pi*f0/SR); Vh=10**(G/20); Vb=Vh**.4996667741545416; a0=1+K/Q+K*K; b=[(Vh+Vb*K/Q+K*K)/a0,2*(K*K-Vh)/a0,(Vh-Vb*K/Q+K*K)/a0]; a=[1,2*(K*K-1)/a0,(1-K/Q+K*K)/a0]; y=lfilter(b,a,x,axis=0); f0,Q=38.13547087602444,.5003270373238773; K=np.tan(np.pi*f0/SR); a=[1,2*(K*K-1)/(1+K/Q+K*K),(1-K/Q+K*K)/(1+K/Q+K*K)]; y=lfilter([1,-2,1],a,y,axis=0)
    if y.ndim==1: y=y[:,None]
    N=n(.4); H=n(.1); P=np.array([(y[i:i+N]**2).mean(0).sum() for i in range(0,max(1,len(y)-N),H)]); L=-.691+10*np.log10(np.maximum(P,1e-12)); m=L>-70
    if not m.any(): return -99.
    g=-.691+10*np.log10(P[m].mean())-10; m&=L>g; return float(-.691+10*np.log10(P[m].mean()))
