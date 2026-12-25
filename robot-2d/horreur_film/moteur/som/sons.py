# sons.py : efeitos sintetizados por codigo (nenhum som baixado)
import os,sys; D0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D0,os.path.dirname(D0)]
from sint import *
def norm(x): return x/(np.abs(x).max()+1e-9)
# ------------------------------------------------ geradores
def vento(d,sem=0,fc=(260,760),q_=.45):
    g=np.random.default_rng(sem); k=int(d*1.4)+4; tt=np.linspace(0,d,k); a=g.uniform(.35,1,k); f=np.exp(g.uniform(np.log(fc[0]),np.log(fc[1]),k)); from scipy.interpolate import PchipInterpolator as PI; fa,ff=PI(tt,a),PI(tt,f); return molda(d,lambda t,fr: banda(t,fr,ff(np.clip(t,0,d)),q_)*fa(np.clip(t,0,d)),sem)
def passa(d,pico,f0=300,f1=1800,lar=.75,sem=0,p=2.2):
    def g(t,f):
        a=np.where(t<pico,np.clip(t/pico,0,1)**p,np.clip(1-(t-pico)/(d-pico),0,1)**(p*.8)); return a*banda(t,f,f0*(f1/f0)**a,lar)
    return norm(molda(d,g,sem))
def baforada(d=.16,sem=0,v=1.): t=T(d); return (pf(branco(d,sem),140,1500)*np.exp(-t/.045)+.45*pf(branco(d,sem+1),1800,6500)*np.exp(-t/.028))*np.minimum(1,t/.006)
def vapor(d,sem=0,a=.02,q_=.2): t=T(d); return norm(molda(d,lambda tt,f: banda(tt,f,5200*np.exp(-tt*.9),.9),sem))*np.minimum(1,t/a)*np.exp(-t/q_)*np.clip((d-t)/.03,0,1)
def apito(d,ms=(76,79,83,88),sem=0,cai=1.,dop=None):
    t=T(d); f=np.ones_like(t)*(1-.09*np.exp(-t/.05)); f=f*(dop if dop is not None else 1); y=sum(np.sin(2*np.pi*np.cumsum(nota(m)*f*(1+.004*np.sin(2*np.pi*6.1*t+i)))/SR)*(.9**i) for i,m in enumerate(ms)); y+=.35*sum(np.sin(4*np.pi*np.cumsum(nota(m)*f)/SR+i) for i,m in enumerate(ms)); y+=pf(branco(d,sem),1200,5200)*.55; return norm(y)*np.minimum(1,t/.035)*np.clip((d-t)/.09,0,1)
def pancada(f0=180,d=1.2,br=.8,sem=0,corpo=1.): return norm(barra(d,f0,1.,.55,br,8,sem)+clique(d,900,9000,.004,sem)*2.2+corpo*np.sin(2*np.pi*np.cumsum(48+90*np.exp(-T(d)/.02))/SR)*np.exp(-T(d)/.10)*1.6)
def bigorna(d=1.6,f0=640,sem=0): return norm(modos(d,[(f0*r,a,q_) for r,a,q_ in ((1,.7,.5),(1.62,.5,.42),(2.41,.8,.5),(3.88,.6,.33),(5.15,.42,.22),(7.3,.3,.12),(9.8,.2,.07))],sem)+clique(d,1500,12000,.003,sem)*2.6+clique(d,120,600,.02,sem+1)*1.2)
def tinido(f=2600,d=.7,sem=0): return norm(modos(d,[(f,1,.18),(f*1.52,.6,.12),(f*2.31,.45,.07),(f*3.47,.25,.04)],sem)+clique(d,3000,14000,.002,sem)*.9)
def crepita(d,taxa=60,sem=0,cai=.4,a=2500,b=12000):
    g=np.random.default_rng(sem); x=np.zeros(n(d)); k=g.poisson(taxa*d*2.2); tt=g.exponential(cai,k); tt=tt[tt<d-.01]
    for u in tt: i=n(u); l=g.integers(20,160); l=min(l,len(x)-i); x[i:i+l]+=g.standard_normal(l)*np.exp(-np.arange(l)/(l*.25))*g.uniform(.2,1)**2
    return norm(pf(x,a,b))
def gente_(d,nv=26,sem=0,ale=0.,f=(105,235)):
    """burburinho: varias vozes falsas, cada uma com pulso e vogais que mudam"""
    g=np.random.default_rng(sem); t=T(d); L=np.zeros((len(t),2)); VO=((700,1150),(480,1850),(320,2250),(520,950),(360,820))
    for v in range(nv):
        f0=g.uniform(*f)*(1+.35*ale); k=int(d*4.6)+4; tt=np.sort(g.uniform(0,d,k)); m=np.interp(t,tt,g.uniform(.86,1.22,k)); ph=np.cumsum(f0*m)/SR%1; src=pb((ph<.12).astype(float)-.12,3200)+.05*branco(d,sem*100+v)[:len(t)]; y=np.zeros_like(t); si=np.interp(t,tt,g.uniform(0,1,k)**1.4)
        a,b=VO[g.integers(5)]; c,e=VO[g.integers(5)]; mx=np.interp(t,tt,g.uniform(0,1,k)); y=(pf(src,a*.86,a*1.16)*1.+pf(src,b*.9,b*1.1)*.6)*mx+(pf(src,c*.86,c*1.16)+pf(src,e*.9,e*1.1)*.6)*(1-mx); p=g.uniform(-.9,.9); y=pb(y,g.uniform(1600,4200))*si; L[:,0]+=y*np.cos((p+1)*np.pi/4); L[:,1]+=y*np.sin((p+1)*np.pi/4)
    return L/np.abs(L).max()
def papel(d,sem=0,taxa=90):
    x=crepita(d,taxa,sem,d*.7,1400,9500); t=T(d); y=pf(branco(d,sem+5),2200,8200)*suave(np.random.default_rng(sem).uniform(0,1,int(d*28)+2).repeat(n(1/28.)+1)[:n(d)],1500)**2; return norm(x*.9+y*.8)*np.clip((d-t)/.05,0,1)*np.minimum(1,t/.01)
def gemido(d,f0=92,sobe=1.2,sem=0,pico=.6):
    """aco sendo empurrado: atrito que prende e solta, passando pelas ressonancias da barra"""
    t=T(d); g=np.random.default_rng(sem); k=int(d*5)+4; m=np.interp(t,np.linspace(0,d,k),g.uniform(.93,1.08,k)); f=f0*sobe**(t/d)*m; ph=np.cumsum(f)/SR%1; x=pb((2*ph-1)*(.6+.4*np.sin(2*np.pi*np.cumsum(f*.5)/SR)),6000)+.10*branco(d,sem)[:len(t)]
    k=sobe**.3; y=sum(pf(x,c*min(1,k)*.965,c*max(1,k)*1.035)*a for c,a in ((310,1.),(520,.9),(905,1.),(1480,.8),(2350,.6),(3500,.35))); a=np.interp(t,[0,d*pico,d],[0,1,0])**1.2; return norm(y)*a
def bolinha(d,sem=0):
    t=T(d); v=np.clip(np.minimum(t/.10,1),0,1)*np.interp(t,[0,d*.75,d],[1,.8,.35]); r=np.cumsum(11+15*v)/SR; am=.62+.38*np.sin(2*np.pi*r)**2; x=branco(d,sem); y=pf(x,1180,1420)+.8*pf(x,2720,3080)+.45*pf(x,5000,5600)+.8*pf(x,240,420); return norm(y*am*v)*np.clip((d-t)/.03,0,1)
def cigarra(d,sem=0,f=4700):
    t=T(d); am=(.5+.5*np.sign(np.sin(2*np.pi*58*t)))*(.75+.25*np.sin(2*np.pi*.7*t+sem)); return norm(pf(branco(d,sem),f*.93,f*1.07)*suave(am,120))
def moeda(d=.8,f=3150,sem=0): return norm(modos(d,[(f,1,.22),(f*1.34,.8,.19),(f*2.08,.5,.11),(f*2.9,.3,.06)],sem)+clique(d,5000,15000,.0015,sem)*.6)
def moeda_gira(d=.55,sem=0):
    x=np.zeros(n(d)); u=.0; p=.085; i=0
    while u<d-.03: m=moeda(.10,2500+130*(i%3),i)*(.9*(1-u/d)+.1); k=n(u); l=min(len(m),len(x)-k); x[k:k+l]+=m[:l]; u+=p; p=max(.016,p*.86); i+=1
    return norm(x)
def assobio_cai(d,f0=1900,f1=520,sem=0,vib=7.): t=T(d); f=f0*(f1/f0)**((t/d)**1.35)*(1+.012*np.sin(2*np.pi*vib*t)); return (np.sin(2*np.pi*np.cumsum(f)/SR)+.05*np.sin(4*np.pi*np.cumsum(f)/SR))*np.minimum(1,t/.03)*np.clip((d-t)/.03,0,1)
def estalo(f0=320,f1=1050,d=.09): t=T(d); f=f0*(f1/f0)**(t/d); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.035)*np.minimum(1,t/.002)
def roda(sem=0,v=1.): return norm(clique(.22,140,900,.030,sem)*1.2+clique(.22,900,4200,.010,sem+3)*.9+barra(.22,410,.5,.06,.8,5,sem))
def rolar(d,sem=0,f=(70,340)): t=T(d); return norm(pf(branco(d,sem),*f)*(.8+.2*np.sin(2*np.pi*6.8*t))+.12*pf(branco(d,sem+1),900,2600))
def freada(d,sem=0):
    t=T(d); g=np.random.default_rng(sem); m=np.interp(t,np.linspace(0,d,12),g.uniform(.985,1.02,12)); y=sum(a*np.sin(2*np.pi*np.cumsum(f*m*(1+.0025*np.sin(2*np.pi*31*t)))/SR+i) for i,(f,a) in enumerate(((2210,1),(2935,.7),(3710,.5),(5150,.28)))); return norm(y*(.75+.25*pb(branco(d,sem),60)[:len(t)]*6)+.35*pf(branco(d,sem+2),2500,7000))*np.minimum(1,t/.12)*np.clip((d-t)/.25,0,1)
def explode(d=1.6,sem=0):
    t=T(d); f=44+90*np.exp(-t/.09); sub=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.62)*np.minimum(1,t/.004); co=norm(molda(d,lambda tt,fr: 1/(1+(fr/(260+7200*np.exp(-tt/.16)))**4)*np.exp(-tt/.52),sem)); es=clique(d,700,12000,.012,sem)*.8; det=crepita(d,120,sem+4,.45,500,7000)*.35; y=np.tanh(2.2*(sub*.62+co*1.25+norm(pf(branco(d,sem+8),90,420))*np.exp(-t/.4)*.9+es))+det; return norm(y)*np.minimum(1,t/.002)

# ------------------------------------------------ novos desta serie
def tiro(sem=0): d=.42; t=T(d); return norm(clique(d,900,13000,.010,sem)*2.4+pf(branco(d,sem+1),180,1500)*np.exp(-t/.045)*1.4+np.sin(2*np.pi*np.cumsum(55+150*np.exp(-t/.018))/SR)*np.exp(-t/.060)*1.6)
def baque(d=.5,f=52,sem=0,seco=1.): t=T(d); return norm(np.sin(2*np.pi*np.cumsum(f+95*np.exp(-t/.022))/SR)*np.exp(-t/(.12*seco))*1.6+pf(branco(d,sem),150,1600)*np.exp(-t/.035)+clique(d,900,5000,.006,sem+2)*.5)
def madeira(f=310,d=.35,sem=0): return norm(modos(d,[(f,1,.05),(f*1.83,.7,.035),(f*2.9,.5,.022),(f*4.3,.25,.014)],sem)+clique(d,300,3800,.010,sem)*1.1)
def passo(sem=0,f=200): d=.12; t=T(d); return norm(pf(branco(d,sem),f*.6,f*7)*np.exp(-t/.018)+np.sin(2*np.pi*f*.55*t)*np.exp(-t/.022)*.7)
def capim(d,sem=0): return papel(d,sem,140)
def zunido(d=.25,f0=900,f1=2400,sem=0): return passa(d,d*.55,f0,f1,.6,sem,1.6)
def pop(f0=300,f1=900): return estalo(f0,f1,.11)
def boing(d=.55,f=190,v=13.): t=T(d); fr=f*(1+.45*np.exp(-t/.16)*np.sin(2*np.pi*v*t)); p=2*np.pi*np.cumsum(fr)/SR; return norm((np.sin(p)+.5*np.sin(2*p)+.28*np.sin(3*p))*np.exp(-t/.20))*np.minimum(1,t/.003)
def brilho_(ms=('C6','E6','G6','C7','E7'),passo_=.045,d=1.3):
    x=np.zeros(n(d))
    for i,m in enumerate(ms): y=celesta(mid(m),d-i*passo_-.01); k=n(i*passo_); x[k:k+len(y)]+=y*(1-.08*i)
    return norm(x)
def motor(d,f0=26,sem=0,var=None,at=.05,so=.08):
    """motor a explosao: estouros regulares com escape"""
    t=T(d); f=np.full_like(t,f0) if var is None else np.interp(t,np.linspace(0,d,len(var)),var); ph=np.cumsum(f)/SR; fr=ph%1; g=np.random.default_rng(sem); amp=g.uniform(.65,1,int(ph[-1])+2)[ph.astype(int)]; e=np.exp(-fr*7)*amp; x=pf(branco(d,sem),70,900)*e*1.3+pf(branco(d,sem+1),1200,4200)*np.exp(-fr*16)*amp*.35+np.sin(2*np.pi*np.cumsum(f*2)/SR)*.5*e; return norm(np.tanh(1.6*norm(x)))*np.minimum(1,t/at)*np.clip((d-t)/so,0,1)
def helice(d,f0=13,sem=0,var=None): t=T(d); f=np.full_like(t,f0) if var is None else np.interp(t,np.linspace(0,d,len(var)),var); return norm(pf(branco(d,sem),120,1100)*(.25+.75*np.clip(np.sin(2*np.pi*np.cumsum(f)/SR),0,1)**2))*np.minimum(1,t/.1)*np.clip((d-t)/.1,0,1)
def aplauso(d,sem=0,dens=95):
    g=np.random.default_rng(sem); x=np.zeros((n(d),2)); 
    for _ in range(int(dens*d)):
        u=g.uniform(0,max(d-.05,.01)); y=pf(g.standard_normal(n(.045)),g.uniform(600,1100),g.uniform(2400,5200))*np.exp(-T(.045)/.008)*g.uniform(.2,1); k=n(u); l=min(len(y),len(x)-k); p=g.uniform(0,1); x[k:k+l,0]+=y[:l]*(1-p); x[k:k+l,1]+=y[:l]*p
    t=T(d); return x/np.abs(x).max()*(np.minimum(1,t/.25)*np.clip((d-t)/.5,0,1))[:,None]
def viva(d,sem=0,nv=34): t=T(d); return gente_(d,nv,sem,1.15,(170,330))*(np.minimum(1,t/.10)*np.clip((d-t)/(d*.55),0,1)**1.2)[:,None]
def espanto(d=.9,sem=0,nv=26): t=T(d); return gente_(d,nv,sem,.8,(190,340))*(np.minimum(1,t/.05)*np.exp(-t/.28))[:,None]
def ronco(d=1.0,sem=0): t=T(d); f=44+10*np.sin(np.pi*t/d); ph=np.cumsum(f)/SR%1; return norm(pf((ph<.2)-.2+.35*branco(d,sem),160,900))*np.sin(np.pi*t/d)**1.4
def risada(d=1.2,sem=0,f0=165,pas=.17):
    x=np.zeros(n(d)); u=.02; i=0; g=np.random.default_rng(sem)
    while u<d-.16: t=T(.13); f=f0*(1.18-.03*i)*g.uniform(.96,1.05)*(1-.12*t/.13); ph=np.cumsum(f)/SR%1; s_=(ph<.16)-.16; y=(pf(s_,620,1000)*1.2+pf(s_,1150,1700)*.8+pf(branco(.13,sem+i),1500,5000)*.10)*np.minimum(1,t/.012)*np.exp(-t/.055); k=n(u); l=min(len(y),len(x)-k); x[k:k+l]+=y[:l]*(1-.06*i); u+=pas*g.uniform(.92,1.08); i+=1
    return norm(x)
def grasnido(d=.35,f=118,sem=0): t=T(d); return norm(np.sin(2*np.pi*f*(1+.10*np.exp(-t/.05))*t)*np.exp(-t/.10)+.4*np.sin(4*np.pi*f*t)*np.exp(-t/.06)+.10*pf(branco(d,sem),200,900)*np.exp(-t/.05))
def fibra(d=.35,sem=0): return norm(crepita(d,150,sem,.10,900,7000)+.5*gemido(d,180,1.25,sem,.8))
def corta_(sem=0): d=.7; return norm(clique(d,1800,14000,.012,sem)*1.5+baque(d,70,sem)*.9+np.pad(passa(.4,.05,2600,500,.6,sem),(0,n(.3)))[:n(d)]*.55)
def fanfarra(P,b,ch,d,g=-12): pass
