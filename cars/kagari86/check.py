"""食い込みの検査。部品を作り直し、K.clash を組ごとに分けて並列で走らせ、clash.json に書く。
python check.py
必須の3組: wheel_vs_outer / interior_vs_shell / drive_vs_cabin_body。
参考の2組: extra_drive_vs_frame（駆動と骨格・足回り）、extra_cabin_vs_frame（内装・ケージと床・骨格。支えや継ぎ手の接触が出るので、中身を見て判断する）"""
import sys,json,time,pickle,tempfile,os,re; sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[2]/"kit")); import rallykit as K
from concurrent.futures import ProcessPoolExecutor
OUT="^(body|hood|door|aero|lights|chassis)"; SH="^(body|roof|door|glass)"; IN="^(seat|dash|controls|electronics)"
CAB="^(seat|dash|controls|electronics|safety|cage|glass|body|hood|door|trunk|trim)"
N=8     # 部品をN個の束に分ける。調べる組は K.clash(parts,ga,gb) を一度に呼ぶのと同じ
JOBS=[("wheel_vs_outer",f"^wheel_{w}",OUT,0,1) for w in("FL","FR","RL","RR")]+[("interior_vs_shell",IN,SH,i,N) for i in range(N)]+[("drive_vs_cabin_body","^drive",CAB,i,4) for i in range(4)]+[("extra_cabin_vs_frame","^(seat|safety|controls|electronics|cage|dash)","^chassis",i,6) for i in range(6)]+[("extra_drive_vs_frame","^drive","^(chassis|suspension)",i,4) for i in range(4)]
def job(a):
    f,(k,ga,gb,i,n)=a; t=time.time(); P=pickle.load(open(f,"rb"))
    A=[p for p in P if re.search(ga,p["group"])][i::n]; r=K.clash(A+[p for p in P if re.search(gb,p["group"])],ga,gb); return k,f"{ga}[{i}]",len(A),r,round(time.time()-t,1)
if __name__=="__main__":
    import car; parts=car.build(); f=os.path.join(tempfile.gettempdir(),f"kagari_{os.getpid()}.pkl"); pickle.dump(parts,open(f,"wb")); res={j[0]:[] for j in JOBS}
    try:
        with ProcessPoolExecutor(6) as ex:
            for k,ga,n,r,t in ex.map(job,[(f,j) for j in JOBS]): print(k,ga,n,"部品",r,t,"s",flush=True); res[k]+=r
    finally: os.remove(f)
    json.dump(res,open(car.ROOT+"/clash.json","w",encoding="utf-8"),ensure_ascii=False,indent=1); print("total",{k:len(v) for k,v in res.items()})
