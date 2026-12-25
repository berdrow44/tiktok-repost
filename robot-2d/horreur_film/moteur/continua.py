# continua.py : mede se a camera anda o tempo todo. Quanto os pontos na distancia de foco (e ao fundo) andam na tela por quadro, em px de 1080x1920
import sys,os,subprocess,numpy as np
if len(sys.argv)<2:
    for h in ('h1_emus','h2_dumont','h3_monalisa','h4_otis'): print(h); subprocess.run([sys.executable,__file__,h])
    sys.exit()
D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D,os.path.abspath(sys.argv[1])]; import camera as CM,plano
for c,P in plano.CLIPES.items():
    q0,q1=P['q']; V=[]
    for q in range(q0,q1):
        C,R,f,F=CM.posec(P,q); C2,R2,f2,_=CM.posec(P,q+1); s=np.array(P['segue'](q+1),float)-np.array(P['segue'](q),float) if P.get('segue') else 0; C2=C2-s; d=[]
        for z in (F,F*2.5):
            for x in (-300,0,300):
                for y in (-500,0,500): W=C+R@np.array([x/f*z,y/f*z,z]); p=(W-C2)@R2; d.append(np.hypot(p[0]/max(p[2],.05)*f2-x,p[1]/max(p[2],.05)*f2-y))
        V.append(np.median(d))
    V=np.array(V); tr=[q for t in P.get('treme',()) for q in range(t[0]-1,t[0]+t[2]*4)]; em=[e[2] for e in plano.EMENDAS]; ok=np.array([q not in tr and all(abs(q-e)>10 for e in em) for q in range(q0,q1)]); a=np.abs(np.diff(V))[ok[1:]]; i=int(np.argmin(np.where(ok,V,9e9))); print(f'  {c:3} minimo {V[ok].min():5.2f} (q{q0+i})  mediana {np.median(V):5.1f}  maximo {V[ok].max():6.1f} (q{q0+int(np.argmax(np.where(ok,V,-1)))})  maior tranco {a.max():5.2f}')
