import numpy as np
low=[(-2230,[(0,560),(800,560),(880,1100),(0,1100)]),(0,[(0,430),(900,430),(900,1100),(0,1100)]),(2250,[(0,640),(650,640),(650,830),(0,830)])]
hump=[(-2150,[(0,1080),(780,1080),(560,1150),(0,1150)]),(-450,[(0,1080),(850,1080),(640,1700),(0,1700)]),(450,[(0,1080),(850,1080),(630,1620),(0,1620)]),(1000,[(0,1060),(830,1060),(700,1120),(0,1120)])]
def at(S,x): X=[s[0] for s in S]; P=np.array([s[1] for s in S],float); return np.array([[np.interp(x,X,P[:,i,k]) for k in(0,1)] for i in range(4)])
def rail(S,i,m,z=None): return np.array([(x,m*at(S,x)[i][0],at(S,x)[i][1] if z is None else z) for x in np.linspace(S[0][0],S[-1][0],60)])
D={}
for q,m in enumerate((1,-1)): D[f"HW_{q}"]=rail(low,1,m,4); D[f"ZB_{q}"]=rail(low,1,m); D[f"ZS_{q}"]=rail(low,2,m); D[f"ZP_{q}"]=rail(hump,2,m); D[f"ZP_{q+2}"]=rail(hump,1,m)
D["ZC_0"]=rail(hump,3,1)
def ring(S,x,n=96):
    p=at(S,x); q=np.r_[p,(p*[-1,1])[::-1][1:-1]]; q=np.r_[q,q[:1]]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; s=np.linspace(0,d[-1],n,endpoint=False); return np.c_[np.full(n,x),np.interp(s,d,q[:,0]),np.interp(s,d,q[:,1])]
R=[ring(low,x) for x in np.linspace(-2230,2250,13)]+[ring(hump,x) for x in np.linspace(-2150,1000,9)]; R.sort(key=lambda r:r[0,0]); D["R"]=np.array(R); np.savez("src/sonnet_curves.npz",**D); print(D["R"].shape)
