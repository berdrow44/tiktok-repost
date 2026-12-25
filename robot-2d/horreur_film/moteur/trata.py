# trata.py : tratamento da voz (corpo, presenca, ar, compressao, sala curta) -> tmp/voz.wav estereo
import sys,os; D_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D_)
from sint import *
import soundfile as sf
from scipy.signal import firwin2
def eq(x,P):
    k=sorted(P); f=[0]+k+[SR/2]; g=[db(P[k[0]])]+[db(P[i]) for i in k]+[db(P[k[-1]])]; h=firwin2(4095,f,g,fs=SR); return fftconvolve(np.pad(x,(0,4094)),h)[2047:2047+len(x)]
def segue(x,at,so):
    """envelope com ataque e soltura, em blocos de 1 ms"""
    k=SR//1000; m=np.sqrt(np.convolve(x**2,np.ones(k*8)/(k*8),'same')[::k]+1e-12); e=np.zeros_like(m); v=0.; a,b=np.exp(-1/at),np.exp(-1/so)
    for i,u in enumerate(m): c=a if u>v else b; v=c*v+(1-c)*u; e[i]=v
    return np.interp(np.arange(len(x)),np.arange(len(m))*k,e)
def comp(x,lim,raz,at=6,so=90,joelho=6): e=20*np.log10(segue(x,at,so)+1e-9); o=np.clip(e-lim+joelho/2,0,None); o=np.where(o<joelho,o*o/(2*joelho),o-joelho/2); return x*db(-o*(1-1/raz))
def essa(x,a=4800,b=9500,lim=-34,raz=4): s_=pf(x,a,b); e=20*np.log10(segue(s_,1.5,40)+1e-9); return x-s_*(1-db(-np.clip(e-lim,0,None)*(1-1/raz)))
def ar(x,g=-15):
    """a voz do sistema acaba em 11 kHz: cria harmonicos acima disso"""
    u=pf(x,3800,8200,3); h=pa(np.tanh(u*14)/14+np.abs(u)*.9,9500,3); return x+pb(h,17500,1)*db(g+14)
def nivela(x,alvo=-20):
    """deixa cada frase no mesmo volume"""
    k=int(SR*.02); m=np.sqrt(np.convolve(x**2,np.ones(k)/k,'same')); on=m>.006; on=np.convolve(on,np.ones(int(SR*.12)),'same')>0; b=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0])); y=x.copy(); g=np.ones(len(x))
    for a,c in zip(b[::2],b[1::2]):
        r=np.sqrt((x[a:c][m[a:c]>.02]**2).mean()) if (m[a:c]>.02).any() else 0
        if r: g[a:c]=np.clip(db(alvo)/r,.4,3)
    return y*suave(g,SR*.03)
def casa(x,forca=.85,mi=-9,ma=10):
    """equaliza a voz para o equilibrio medido (tercos de oitava), com limite para nao forcar"""
    import json; from scipy.signal import welch
    A=json.load(open(D_+'/alvo_timbre.json')); k=[int(i) for i in A]; F,Q=welch(x,SR,nperseg=8192); m=np.array([10*np.log10(Q[(F>=i*2**(-1/6))&(F<i*2**(1/6))].sum()+1e-15) for i in k]); a=np.array([A[str(i)] for i in k]); g=a-m; w=np.array([200<=i<=5000 for i in k]); g=g-g[w].mean(); g=np.convolve(np.pad(g,1,mode='edge'),[.25,.5,.25],'valid')*forca; g=np.clip(g,mi,ma); print('eq',{i:round(float(z),1) for i,z in zip(k,g)}); return eq(x,{i:float(z) for i,z in zip(k,g)})
if __name__=='__main__':
    v,_=sf.read(D_+'/tmp/narrador.wav'); c,_=sf.read(D_+'/tmp/chefe.wav')
    v=nivela(pa(v,78,3)); v=casa(v); v=essa(v,lim=-31); v=comp(v,-25,2.6); v=comp(v,-17,4,2,45); v=ar(v,-15); v=np.tanh(v*1.6)/1.6
    c=nivela(pa(c,58,3)); c=casa(c,.8,-8,11); c=eq(c,{60:0,110:2.5,200:1.5,420:0,3000:1.5,6000:0}); c=essa(c,4200,9000,-29); c=comp(c,-26,3.4); c=ar(c,-14); c=np.tanh(c*2.7)/2.4
    t=np.arange(len(v))/SR; ir=sala(.30,.07,31,6500,.006); irc=sala(.55,.13,33,4800,.012)
    def est(x,ir,g): m=np.stack([x,x],1); return m+reverbera(m,ir)*db(g)
    V=est(v,ir,-20); C=est(c,irc,-15)
    # o grito ecoa no canion (so a primeira fala do chefe)
    e=c*(t<20.2); 
    for k,(dl,g,co) in enumerate(((.27,-13,2600),(.55,-19,1900),(.84,-25,1400))): z=pb(np.roll(e,n(dl)),co)*db(g); C+=np.stack([z*(1.3 if k%2 else .6),z*(.6 if k%2 else 1.3)],1)
    X=V+C; X=X/np.abs(X).max()*.9; sf.write(D_+'/tmp/voz.wav',X.astype(np.float32),SR,subtype='FLOAT'); print('voz lufs %.1f'%lufs(X),'pico',round(float(np.abs(X).max()),2),'| narrador %.1f chefe %.1f'%(lufs(V),lufs(C)))
