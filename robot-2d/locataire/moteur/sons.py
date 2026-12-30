"""Tout le son de l'épisode, posé tout seul sur les moments de l'image. NE PAS MODIFIER."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json,math,subprocess,numpy as np,ep as Z
from ep import *
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve;from scipy.ndimage import uniform_filter1d;from math import gcd
SR=44100;N=int(FIN*SR);o=np.zeros(N);v=np.zeros(N);r=np.random.default_rng(2);BP=lambda a,b:butter(2,[a,b],'band',fs=SR,output='sos')
def lit(p):
    s,x=wavfile.read(p);x=x.astype(float);x=x if x.ndim==1 else x.mean(1);q=gcd(SR,s);x=resample_poly(x,SR//q,s//q) if s!=SR else x;return x/(abs(x).max()+1e-9)
_l={}
def y(n,a=0,b=99,fi=.005,fo=.1,g=None):
    if n not in _l:_l[n]=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f'{RAC}/sons/{n}.ogg','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(float)
    x=_l[n][int(a*SR):int(b*SR)].copy()
    if g:x=resample_poly(x,int(g*100),100)
    x/=abs(x).max()+1e-9;i,j=int(fi*SR)+1,int(fo*SR)+1;x[:i]*=np.linspace(0,1,i);x[-j:]*=np.linspace(1,0,j);return x
def p(x,t,g,z=None):
    z=o if z is None else z;i=max(0,int(t*SR));x=x[:max(0,N-i)];z[i:i+len(x)]+=x*g
def bruit(d_,a,b):q=sosfilt(BP(a,b),r.normal(0,1,int(d_*SR)))*np.hanning(int(d_*SR));return q/abs(q).max()
def loin(x,m_=.5):ir=r.normal(0,1,int(1.4*SR))*np.exp(-np.arange(int(1.4*SR))/SR*4.5);w=fftconvolve(x,sosfilt(BP(200,3500),ir));w*=m_/abs(w).max();w[:len(x)]+=x*(1-m_);return w
def pop(f0,f1,n=.11):t=np.arange(int(n*SR))/SR;return np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/(2*n)))*np.exp(-t*22)
def puce(d_,s=1):
    """parasite numérique : carrés et bruit tenus, par petits paquets"""
    g=np.random.default_rng(s);n=int(d_*SR);t=np.arange(n)/SR;k=(t/.017).astype(int);f=g.choice([90,180,430,1200,2600,0],k.max()+1)[k];x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*(f>0);b=np.repeat(g.normal(0,1,n//9+1),9)[:n];x=x*.6+b*.5*g.choice([0,1],k.max()+1)[k];return x/abs(x).max()*np.minimum(1,(d_-t)/.01)
def radio(d_):n=int(d_*SR);t=np.arange(n)/SR;x=sosfilt(BP(500,3800),r.normal(0,1,n))*(.5+.5*np.abs(np.sin(t*9)));x=x/abs(x).max()+.35*np.sin(2*np.pi*(900*t+500*np.sin(t*5)/5))*(np.sin(t*13)>.2);return x/abs(x).max()*np.minimum(1,np.minimum(t/.05,(d_-t)/.3))
def griffe(d_):
    x=np.zeros(int(d_*SR))
    for k in range(int(d_/.17)):q=bruit(.13,1500,7000)*(1+.6*np.sign(np.sin(np.arange(int(.13*SR))/SR*2*np.pi*95)));i=int(k*.17*SR);x[i:i+len(q)]+=q[:len(x)-i]*r.uniform(.6,1)
    return x/abs(x).max()
def humide(n,s):
    x=np.zeros(int(n*SR));g=np.random.default_rng(s)
    for _ in range(int(n*13)):q=pop(g.uniform(120,260),g.uniform(260,620),.06)+.4*bruit(.06,400,2600)[:int(.06*SR)];k=g.integers(0,len(x)-len(q));x[k:k+len(q)]+=q*g.uniform(.3,1)
    return x/abs(x).max()
def toc(f):n=int(.16*SR);t=np.arange(n)/SR;x=np.sin(2*np.pi*f*t)*np.exp(-t*38)+.5*np.sin(2*np.pi*f*2.7*t)*np.exp(-t*70)+.25*r.normal(0,1,n)*np.exp(-t*160);return x/abs(x).max()
# début mignon
for f_ in E['debut']['pieces']:p(bruit(.4,500,3500),mh(f_)-.24,.30);p(bruit(.08,300,2500),mh(f_)+.02,.5)
for k in range(4):p(pop(500+120*k,900+160*k),.05+k*.16,.15)
p(pop(420,90,.4),mh(E['debut']['mais'])+.1,.3);p(pop(700,1200),mh(E['debut']['dedans']),.2)
hk=lit(DV+'/h.wav');hk*=.13/np.sqrt((hk**2).mean());hk=hk[:int((C0-.02)*SR)];v[int(.02*SR):int(.02*SR)+len(hk)]+=hk
c=int(C0*SR);deb=np.tanh(o+v);o[c:]=0;v[c:]=0;q=c
for lg,k in((.052,6),(.11,2)):
    n=int(lg*SR)
    for _ in range(k):o[q:q+n]+=deb[c-n:c];q+=n
p(y('bug_c',fo=.01),C0+.2,.55);p(y('bug_a',fo=.005),C0+.55,.5);p(y('bug_d',fo=.005),C0+.77,.5);o[int((C0+1.18)*SR):]=0      # vrais sons de fichier abîmé, puis plus rien
p(y('cassette',fo=.3),A0,.5);p(radio(1.2),A0+.05,.14);p(loin(y('cloche',fo=.5,g=1.35),.35),A0+.1,.45)
n_=np.zeros(N);k=A0
while k<G2:p(y('nappe',0,16,2,2),k,.32,n_);k+=13.5
o+=n_*(np.arange(N)<G2*SR)
for q in[T['schema']+.05]+[T['schema']+m('schema',x['moment']) for x in E['parasite']['corps'][1:]]:p(y('bug_d',0,.22,.003,.03),q,.32);p(y('os',0,.45),q+.03,.35)
R=T['s0'];w=sosfilt(BP(90,900),r.normal(0,1,int((G2-R)*SR)));w*=(.6+.4*np.sin(np.arange(len(w))/SR*1.7))/abs(w).max();p(w,R,.10)
for t in CUT[2:]:p(y('clic',fo=.05),t,.35);p(bruit(.13,60,700),t+1.1,.09)
t=R
while t<T['bug']:p(bruit(.42,500,2600),t,.05+.09*max(0,min(1,(t-R)/25)));t+=.72 if t<T[f's{NS-1}'] else .5          # le témoin respire
for n in PL:
    for j,a in enumerate(PL[n]):
        t0=T[n]+a['_a'];b=a.get('corps')or{};mm=lambda q:T[n]+m(n,q,a['_a']);fi=T[n]+PL[n][j+1]['_a'] if j+1<len(PL[n]) else fin(n)
        if j:p(y('clic',fo=.05),t0,.35);p(y('bug_d',0,.2,.003,.03),t0-.02,.32)
        if b and (j or b.get('surprise')):p(y('choc',fo=.6),t0,.4);p(y('os'),t0-.05,.35)
        if b.get('grouille') is not None:q=mm(b['grouille']);p(humide(max(.5,fi-q),1),q,.42);p(y('choc',0,1.5,.002,.4),q+.1,.4)
        if b.get('yeux') is not None and mm(b['yeux'])>t0+.3:q=mm(b['yeux']);p(humide(.8,2),q,.28);p(y('montee',2.2,3.1,.05,.1),q,.16)
        if b.get('respire'):
            for k in range(int((fi-t0)/.62)):p(bruit(.5,250,1400),t0+.3+k*.62,.2)
        if b.get('etire'):q=fin(n)-.5;p(bruit(.16,700,6000),q-.05,.4);p(y('os',0,.5,.003,.08,.8),q,.85);p(y('os',0,.5,.003,.1),q+.03,.65);p(y('choc',0,.5,.002,.08),q,.4)
        po=a.get('porte')or{}
        if po.get('gratte') is not None:p(griffe(.85),mm(po['gratte'])+.1,.4)
        for i in range(3*len(po.get('frappe',[]))):q=mm(po['frappe'][i//3])+.12+.27*(i%3);p(loin(toc(165 if i<3 else 95),.3),q,.7 if i<3 else .9)
        te_=a.get('telephone')
        if te_:
            q=mm(te_['sonne']);z=mm(te_['decroche'])
            while q<z-.1:n=int(min(.5,z-q)*SR);w=np.arange(n)/SR;p((np.sign(np.sin(2*np.pi*155*w))*.5+.5*np.sin(2*np.pi*310*w))*np.minimum(1,np.minimum(w/.02,(n/SR-w)/.03)),q,.10);q+=.9
            p(y('clic',fo=.05),z-.05,.5)
        for q in a.get('coups',[]):p(loin(toc(110),.4),mm(q),.7)
q=T['bug'];n=int(.07*SR);x=(o+v)[int(q*SR)-n:int(q*SR)].copy();x/=abs(x).max()+1e-9;ge=int(T['gesicht']*SR)
VOIX=[k for k in LI if k not in('h','t')]
for t in SIG:p(y('choc',0,1.4,.002,.5),t,.42);p(pop(95,38,.5),t,.5)
t=T['s0']
while SIG and t<T['auge']:                      # le cœur accélère jusqu'à la fin
    if not T['bug']-.1<t<T['gesicht']:b_=pop(75,42,.2);p(b_,t,.3);p(b_,t+.17,.18)
    t+=1.05-.5*(t-T['s0'])/(T['auge']-T['s0'])
def tel(x,a_,b_):x=sosfilt(BP(a_,b_),x);return x/abs(x).max()
EF=dict(temoin=lambda x:loin(tel(x,250,3400),.15),creature=lambda x:loin(tel(x,120,2300),.22),alerte=lambda x:x)
def pose_voix(n_):
    x=lit(f'{DV}/{n_}.wav');x=sosfilt(butter(2,90,'high',fs=SR,output='sos'),x);x=(lambda q:tel(q,200,3600)*(1+.25*np.sin(np.arange(len(q))/SR*2*np.pi*31)))(x) if n_=='p2' else EF[LI[n_][0]](x);p(x*.185/np.sqrt((x**2).mean()),T[n_],1,v)
AV=[k for k in VOIX if T[k]<q];[pose_voix(k) for k in AV]
o[int((q+.02)*SR):ge]=0;v[int((q+.02)*SR):ge]=0
for k in range(5):p(x,q+k*.07,.55)
p(y('bug_c',fo=.01)[:int(1.*SR)],q+.2,.55);p(y('bug_a',fo=.005),q+.55,.5);o[int((q+1.18)*SR):ge]=0;[pose_voix(k) for k in VOIX if k not in AV]
q=T['gesicht']+m('gesicht',E['piege']['bascule'])-.05;p(y('bug_d',0,.22,.003,.03),q,.32);p(y('choc',0,2,.002,.6),q,.4);q=T['gesicht']+m('gesicht',E['piege'].get('moment','sourit'));p(humide(1.3,4),q,.42);p(y('os',0,1.1,.01,.1,1.3),q+.1,.35)
for k in range(4):p(y('bug_d',0,.14,.003,.03),T['wand']+m('wand',E['reveil']['moment'])+.16*k,.32)
q=T['auge'];p(y('montee',0,3.14,1.2,.01),q,.22);p(humide(fin('auge')-q,5),q,.13)
for k in range(int((fin('auge')-q)/.7)):b_=pop(75,42,.2);p(b_,q+k*.7,.42);p(b_,q+k*.7+.2,.26)
o[int(G2*SR):]=0;p(y('bug_b',fo=.01),G2,.6);p(y('bug_d',0,.4,fo=.005),G2+.45,.45);o[int(TK*SR):]=0
for k in range(7):p(pop(420+60*(k%3),900+90*(k%3)),TK+mh(E['fin']['moment'],'t')+k*.25,.14)
q=TK+d('t')+.12;p(y('choc',0,1.2,.002,.3),q,.3);p(y('bug_d',0,.4,fo=.005),FIN-.45,.45)
x=lit(DV+'/t.wav');p(x*.14/np.sqrt((x**2).mean()),TK,1,v)
e=uniform_filter1d(abs(v),5000);o[c:]*=(1-.72*np.clip(e/.07,0,1))[c:];z=np.tanh(o+v);z[:c]=deb[:c];z[int((FIN-.05)*SR):]=0
wavfile.write(W_+'/sons.wav',SR,(np.clip(z,-1,1)*31000).astype(np.int16))
db=lambda s:20*np.log10(np.sqrt((s**2).mean())+1e-9);print('voix devant le fond (dB) :',{n:round(db(v[int(T[n]*SR):int((T[n]+d(n))*SR)])-db(o[int(T[n]*SR):int((T[n]+d(n))*SR)]),1) for n in VOIX})
