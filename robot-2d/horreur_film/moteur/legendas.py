# legenda palavra a palavra: junta o roteiro com o tempo ouvido de cada palavra e desenha no padrao medido
# (centro x=540, linha de base y=1376, branco com contorno preto, 1 a 3 palavras, sem animacao)
import json,re,sys,os,unicodedata,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); FPS=30; NQ=1955
def n_(w): w=unicodedata.normalize('NFD',w.lower()); return re.sub(r'[^a-z0-9]','',''.join(c for c in w if unicodedata.category(c)!='Mn'))
GRUDA=set('o a os as um uma de do da dos das no na nos nas em e que ao pro pra com sem por seu sua se nao so ele ela cada mais ate num la feito vai eh é foi'.split())
def dist(a,b):
    if a==b: return 0
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        c=[i]
        for j,y in enumerate(b,1): c.append(min(c[-1]+1,p[j]+1,p[j-1]+(x!=y)))
        p=c
    return p[-1]/max(len(a),len(b),1)
def alinha(tx,W,a,b):
    """tempo de cada palavra do roteiro, casando com as palavras ouvidas"""
    P=tx.split(); O=[w for w in W if a-.12<=w[0]<b-.02]; n,m=len(P),len(O); M=np.full((n+1,m+1),1e9); M[0]=np.arange(m+1)*.6; M[:,0]=np.arange(n+1)*.6; V={}
    for i in range(1,n+1):
        for j in range(1,m+1):
            c=[(M[i-1,j-1]+dist(n_(P[i-1]),n_(O[j-1][2])),'c'),(M[i-1,j]+.6,'p'),(M[i,j-1]+.6,'o')]; M[i,j],V[i,j]=min(c)
    i,j=n,m; t=[None]*n
    while i and j:
        v=V[i,j]
        if v=='c': t[i-1]=O[j-1][0]; i-=1; j-=1
        elif v=='p': i-=1
        else: j-=1
    t[0]=t[0] if t[0] is not None else a+.03; ks=[k for k in range(n) if t[k] is not None]; cs=np.cumsum([0]+[len(p)+1 for p in P]); fim=b-.05
    for k in range(n):
        if t[k] is None: e=max(x for x in ks if x<k); d=min([x for x in ks if x>k],default=n); t1=t[d] if d<n else fim; t[k]=t[e]+(t1-t[e])*(cs[k]-cs[e])/(cs[d]-cs[e])
    return list(zip(P,t))
def blocos(PT):
    R=[]; i=0; fecha=lambda w:bool(re.search(r'[.,!?;:]$',w))
    while i<len(PT):
        b=[PT[i]]; i+=1
        while i<len(PT) and not fecha(b[-1][0]) and n_(b[-1][0]) in GRUDA and len(b)<3 and len(' '.join(x[0] for x in b)+' '+PT[i][0])<=14: b.append(PT[i]); i+=1
        if len(b)==1 and i<len(PT) and not fecha(b[0][0]) and PT[i][1]-b[0][1]<.17 and len(b[0][0]+PT[i][0])<=12: b.append(PT[i]); i+=1
        R.append([b[0][1],' '.join(x[0] for x in b)])
    return R
def gera():
    L=[l.rstrip('\n').split('\t') for l in open(D+'/som/roteiro.tsv',encoding='utf-8') if l.strip()]; W=json.load(open(D+'/som/tmp/ouvido.json')); B=[]
    for l in L: B+=blocos(alinha(l[3],W,float(l[0]),float(l[1])))
    q=[max(0,int(round(b[0]*FPS))-1) for b in B]; q[0]=0; J=[]
    for k in range(len(B)): J.append([q[k],(q[k+1] if k+1<len(B) else NQ),B[k][1]])
    # bloco curto demais encosta no vizinho
    K=[]
    for j in J:
        if K and j[1]-j[0]<5 and len(K[-1][2]+j[2])<=15 and not re.search(r'[.,!?;:]$',K[-1][2]): K[-1][1]=j[1]; K[-1][2]+=' '+j[2]
        else: K.append(j)
    open(D+'/som/legendas.tsv','w',encoding='utf-8').write('\n'.join(f'{a}\t{b}\t{t}' for a,b,t in K)+'\n'); return K
def le():
    return [(int(a),int(b),t) for a,b,t in (l.rstrip('\n').split('\t') for l in open(D+'/som/legendas.tsv',encoding='utf-8') if l.strip())]
def desenha(t,esc=1.0,cond=.92):
    """devolve (x0,y0,rgb,alfa) ja no tamanho do quadro"""
    f=ImageFont.truetype(__import__('fontes').legenda(),77); w=int(f.getlength(t))+60; h=130; b=88
    im=Image.new('RGBA',(w,h),(0,0,0,0)); s=im.copy(); ImageDraw.Draw(s).text((w/2+1,b+3),t,font=f,anchor='ms',fill=(0,0,0,255),stroke_width=6,stroke_fill=(0,0,0,255)); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(2.2)))
    ImageDraw.Draw(im).text((w/2,b),t,font=f,anchor='ms',fill=(255,255,255,255),stroke_width=6,stroke_fill=(0,0,0,255)); W=max(2,int(round(w*cond*esc))); H=max(2,int(round(h*esc))); a=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    return int(round(540*esc-W/2)),int(round((1376-b)*esc)),a[...,:3],a[...,3:4]
if __name__=='__main__':
    K=gera(); d=sorted(k[1]-k[0] for k in K); print(len(K),'blocos, mediana',d[len(d)//2],'quadros, menor',d[0],'maior',d[-1]); print(' | '.join(k[2] for k in K))
