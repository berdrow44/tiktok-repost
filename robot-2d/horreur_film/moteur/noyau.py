# noyau.py : ombrage et pose des personnages en une seule passe (compile une fois, garde en cache)
import numba as nb,numpy as np
o=dict(cache=True,fastmath=True,nogil=True)
@nb.njit(**o)
def pose(A,top,zf,Z,p,es,cl,vol,occ,x0,y0,ce,cz,am,seuil,f,zval):
    h,w=p.shape[:2]; k=np.float32(1/255.)
    for y in range(h):
        Y=y+y0
        for x in range(w):
            a8=p[y,x,3]
            if a8==0: continue
            X=x+x0; a=a8*k; r0=p[y,x,0]*k; r1=p[y,x,1]*k; r2=p[y,x,2]*k
            if vol:
                e=es[y,x]*a; c=cl[y,x]*a; r0=r0*(1-e*ce[0]); r1=r1*(1-e*ce[1]); r2=r2*(1-e*ce[2]); r0=(r0+(a-r0)*c*cz[0])*am[0]; r1=(r1+(a-r1)*c*cz[1])*am[1]; r2=(r2+(a-r2)*c*cz[2])*am[2]
            if occ:
                u=(Z[Y,X]-seuil)/np.float32(.06)
                if u<=0: continue
                if u<1: a*=u; r0*=u; r1*=u; r2*=u
            q=1-a*f; A[Y,X,0]=A[Y,X,0]*q+r0*f; A[Y,X,1]=A[Y,X,1]*q+r1*f; A[Y,X,2]=A[Y,X,2]*q+r2*f
            for j in range(4): top[Y,X,j]*=q
            if a*f>.4: zf[Y,X]=zval
@nb.njit(**o)
def ombre(A,Z,s2,x0,y0,occ,R0,R1,R2,f,e,dz,zc,g,t0,t1,t2):
    h,w=s2.shape
    for y in range(h):
        Y=y+y0
        for x in range(w):
            s=s2[y,x]
            if s<.002: continue
            X=x+x0
            if occ:
                dw=R0*((X/e-540)/f)+R1*((Y/e-960)/f)+R2; zg=dz/dw if dw<-1e-4 else 1e6; u=1-(abs(Z[Y,X]-zg)/(.10*zg+.12)-1)*2
                if u<=0: continue
                if u<1: s*=u
            s*=g; A[Y,X,0]*=1-s*t0; A[Y,X,1]*=1-s*t1; A[Y,X,2]*=1-s*t2
