import numpy as np
def camadas(seed=1,n=42):
    """lista de estratos (v0,v1,tipo,rec): v de cima (0) para baixo (1); tipo 0 saliente, 1 recuado; rec 0..1 = quanto sai para o vao"""
    r=np.random.default_rng(seed); e=r.lognormal(0,.62,n); t=np.array([i%2 for i in range(n)]); e=np.where(t==1,e*.55,e*1.15); e/=e.sum(); v=np.r_[0,np.cumsum(e)]; rec=np.where(t==1,r.uniform(0,.28,n),r.uniform(.45,1,n)); return [(float(v[i]),float(v[i+1]),int(t[i]),float(rec[i])) for i in range(n)]
