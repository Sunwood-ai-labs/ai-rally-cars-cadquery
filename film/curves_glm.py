"""最初の carbody.py（checkpoint 001）をそのまま読み、線と断面の点を取り出す"""
import sys,numpy as np; sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[1]/"cars/kirisame13/checkpoints/001/src")); import carbody as B
D={}; X=np.linspace(B.XR,B.XF,90); G=np.linspace(-1870,755,70); L=[B.par(x) for x in X]; U=[B.gpar(x) for x in G]
for q,m in enumerate((1,-1)):
    D[f"HW_{q}"]=np.array([(x,m*p["hw"],4) for x,p in zip(X,L)]); D[f"ZB_{q}"]=np.array([(x,m*(p["hw"]-p["rb"]),p["zb"]) for x,p in zip(X,L)]); D[f"ZS_{q}"]=np.array([(x,m*p["yh"],p["zt"]) for x,p in zip(X,L)]); D[f"ZP_{q}"]=np.array([(x,m*p["yr"],p["zt"]-p["crown"]) for x,p in zip(G,U)])
D["ZC_0"]=np.array([(x,0,p["zt"]) for x,p in zip(G,U)])
def ring(S,x,n=96):
    h=np.array([p for s in S for p in s],float); q=np.r_[h,(h*[-1,1])[::-1]]; q=np.r_[q,q[:1]]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; k=np.r_[True,np.diff(d)>1e-6]; s=np.linspace(0,d[-1],n,endpoint=False); return np.c_[np.full(n,x),np.interp(s,d[k],q[k,0]),np.interp(s,d[k],q[k,1])]
R=[ring(B.d_lower(x),x) for x in B.XL[::2]+[B.XL[-1]]]+[ring(B.d_glass(x),x) for x in B.XG[1::2]]; R.sort(key=lambda r:r[0,0]); D["R"]=np.array(R); np.savez("src/glm_curves.npz",**D); print(D["R"].shape)
