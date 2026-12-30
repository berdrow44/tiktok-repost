"""Le minutage d'un épisode, calculé depuis son fichier et ses voix. NE PAS MODIFIER.
Un « moment » s'écrit : un nombre (secondes depuis le début du plan ou de la scène), "mot" ou "mot#2" (2e fois que ce mot est dit)."""
import os,json,re,difflib,unicodedata
from scipy.io import wavfile
ICI=os.path.dirname(os.path.abspath(__file__));RAC=os.path.dirname(ICI);W_=os.environ.get('TRAVAIL','.');NOMEP=os.environ['EPISODE']
E=json.load(open(f'{RAC}/episodes/{NOMEP}.json',encoding='utf-8'));DV=f'{RAC}/episodes/{NOMEP}/voix'
nu=lambda s:re.sub(r'\[[^]]*\]','',s).strip()
def norme(s):s=''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('œ','oe')) if unicodedata.category(c)!='Mn');return re.sub(r'[^a-z0-9]','',s)
def lignes():
    """toutes les voix : nom -> (qui, texte)"""
    r={'h':('conteur',E['debut']['texte']),'a1':('alerte',E['alerte']['texte'] if 'alerte' in E else "Message de la société de protection contre les créatures interdites. Ceci n'est pas un exercice."),'a2':('alerte',E['parasite']['texte'])}
    for i,s in enumerate(E['scenes']):
        for k,v in enumerate(s['voix']):r[f's{i}_{k}']=(v['qui'],v['texte'])
    r['p2']=('creature',E['piege']['creature']);r['s6']=('alerte',E['piege']['texte']);r['e1']=('alerte',E['reveil']['texte']);r['e2']=('alerte',E['oeil']['texte']);r.update({'e3':('creature',E['oeil']['creature'])} if E['oeil'].get('creature') else {});r['t']=('conteur',E['fin']['texte']);return r
LI=lignes();decoupe=lambda s:[m for m in re.split(r"[\s]+|(?<=['’])",re.sub(r'\s+([?!:;])','\x01\\1',nu(s))) if norme(m)]
def aligne(texte,ents):
    """instant de chaque mot écrit, d'après les mots entendus"""
    a=[norme(m) for m in decoupe(texte)];b=[];tb=[]
    for m,t in ents:
        for q in re.split(r"(?<=['’])|\s",m):
            if norme(q):b.append(norme(q));tb.append(t)
    T=[None]*len(a)
    for i,j,n in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
        for k in range(n):T[i+k]=tb[j+k]
    if T[0] is None:T[0]=0.
    fin=tb[-1]+.3 if tb else 1.;i=0
    while i<len(T):
        if T[i] is None:
            j=i
            while j<len(T) and T[j] is None:j+=1
            z=T[j] if j<len(T) else max(fin,T[i-1]+.2)
            for k in range(i,j):T[k]=T[i-1]+(z-T[i-1])*(k-i+1)/(j-i+1)
            i=j
        i+=1
    return T
MOTS=json.load(open(DV+'/mots.json',encoding='utf-8'));TM={n:aligne(x,MOTS[n]) for n,(q,x) in LI.items()}
def d(n):r,x=wavfile.read(f'{DV}/{n}.wav');return len(x)/r
def cherche(ref,noms):
    """(voix, instant dans la voix)"""
    f,_,k=str(ref).partition('#');k=int(k or 1);f=norme(f)
    for n in noms:
        mo=decoupe(LI[n][1])
        for i,(m,t) in enumerate(zip(mo,TM[n])):
            z=norme(m)+(norme(mo[i+1]) if m[-1] in "'’" and i+1<len(mo) else '')
            if f in(norme(m),z) or len(f)>2 and (norme(m).startswith(f) or z.startswith(f)):
                k-=1
                if not k:return n,t
    raise SystemExit(f"MOT INTROUVABLE : « {ref} » n'est pas dit dans {[nu(LI[n][1]) for n in noms]}")
def titres(n,large=24,lignes_=2):
    """sous-titres automatiques : [(instant, texte)]"""
    mo=decoupe(LI[n][1]);o=[];q=lambda l:''.join(x if x[-1] in "'’" else x+' ' for x in l).strip().replace('\x01',' ')
    def tient(l):
        n_=1;x=0
        for m in l:
            z=len(m)+(m[-1] not in "'’")
            if x+z-1>large and x:n_+=1;x=0
            x+=z
        return n_<=lignes_
    def coupe(l):
        """phrase trop longue : coupée à la virgule, sinon près du milieu, jamais après un petit mot"""
        if tient(l) and not(lignes_>1 and any(m[-1]==',' and len(q(l[:i+1]))>=18 and len(q(l[i+1:]))>=8 for i,m in enumerate(l[:-1]))) or len(l)<2:return [l]
        t=len(q(l));k=min(range(1,len(l)),key=lambda i:abs(len(q(l[:i]))-t/2)-(t*.35 if l[i-1][-1]==',' else 0)+(60 if l[i-1][-1] in "'’" else 9 if len(norme(l[i-1]))<4 else 0));return coupe(l[:k])+coupe(l[k:])
    c=[]
    for m in mo:
        c.append(m)
        if m[-1] in '.?!:…' or m is mo[-1]:o+=coupe(c);c=[]
    if c:o+=coupe(c)
    r=[];i=0
    for l in o:
        s=q(l).upper().replace("'",'’');s=s.rstrip('.,:')
        if lignes_>1 and len(s)>large:
            esp=[j for j,x in enumerate(s) if x==' '];j=min(esp,key=lambda j:abs(j-len(s)/2)) if esp else 0
            if j:s=s[:j]+'|'+s[j+1:]
        r.append((TM[n][i],s));i+=len(l)
    if LI[n][0] in('temoin','creature'):r[0]=(r[0][0],'« '+r[0][1]);r[-1]=(r[-1][0],r[-1][1]+' »')
    r[0]=(0.,r[0][1]);return r
CF=int((d('h')-E['debut'].get('coupe_avant',.30))*30);C0=CF/30;NB=42;A0=(CF+NB)/30;GAP=.08;NS=len(E['scenes'])
VS=[('karte',.06,['a1'],0),('schema',0,['a2'],0)]+[(f's{i}',0,[f's{i}_{k}' for k in range(len(s['voix']))],s.get('apres',.12)) for i,s in enumerate(E['scenes'])]+[('bug',1.4,[],0),('gesicht',.05,['p2','s6'],.1),('wand',0,['e1'],0),('auge',0,['e2']+['e3']*('e3' in LI),.3)]
T={};SUB=[];CUT=[];NOM=[];VO={};t=A0
for n,av,vs,ap in VS:
    T[n]=t;CUT.append(t);NOM.append(n);VO[n]=vs;t+=av
    for v in vs:
        T[v]=t;L_=titres(v)
        for i,(x,s) in enumerate(L_):SUB.append((t+x,t+(L_[i+1][0] if i+1<len(L_) else d(v)+GAP-.02),s))
        t+=d(v)+GAP
    t+=ap
G2=int(round(t*30))/30;TK=G2+27/30;FIN=TK+d('t')+1.3;F=lambda x:int(round(x*30))
def fin(n):return (CUT+[G2])[NOM.index(n)+1]
def m(n,ref,base=0.):
    """moment -> secondes depuis le début de la scène n"""
    if ref is None:return 0.
    if isinstance(ref,(int,float)):return base+ref
    v,x=cherche(ref,VO[n]);return T[v]+x-T[n]
def mh(ref,v='h'):return cherche(ref,[v])[1]
SIG=[T[n]+m(n,q) for n,q in E.get('signes',[])]      # instants des signes comptés à l'écran
PL={}
if 'alerte' in E and C0>3.7 and not os.environ.get('LIBRE'):raise SystemExit(f'DEBUT TROP LONG : le bug arrive à {C0:.1f} s, il doit arriver à 3 s. Raccourcis debut.texte (13 mots environ).')
for i,s in enumerate(E['scenes']):
    n=f's{i}';PL[n]=[]
    for k,p in enumerate(s['plans']):
        a=0. if k==0 else max(0,m(n,p['debut'])-.06);q=dict(p);q['_a']=a;PL[n].append(q)
    for a,b in zip(PL[n],PL[n][1:]):
        assert b['_a']>a['_a']+.4,f'{n} : plans trop courts ou dans le mauvais ordre'
if __name__=='__main__':
    print('DUREE %.1f s'%FIN,{k:round(v,2) for k,v in T.items()})
    for a,b,s in SUB:print(round(a,2),s)
