"""sfx.py CAR OUT.wav : 曲(Lyria) + 場面に合わせた効果音（計算で作った音）"""
import sys,subprocess,numpy as np; from scipy.signal import butter,sosfilt; sys.path.insert(0,"."); from titles import T,DUR; from cars import SEG
SR=48000; L=sum(d for _,d in SEG); N=int(L*SR); r=np.random.default_rng(7); st={}; a=0
for s,d in SEG: st[s]=a; a+=d
fl=lambda y,lo,hi:sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),y); fx=np.zeros((N,2))
def put(t,y,g=1.,pan=0.):
    i=int(t*SR); n=min(len(y),N-i)
    if n>0 and i>=0: fx[i:i+n,0]+=y[:n]*g*(1-max(0,pan)); fx[i:i+n,1]+=y[:n]*g*(1+min(0,pan))
E=lambda n,a_,d_:np.minimum(1,np.arange(n)/(a_*SR))*np.exp(-np.arange(n)/(d_*SR))
def click(f,d=.02): n=int(.12*SR); return (np.sin(2*np.pi*f*np.arange(n)/SR)+.6*fl(r.normal(size=n),2000,9000))*E(n,.0005,d)
def whoosh(d,lo=250,hi=2600): n=int(d*SR); x=np.linspace(0,1,n); return fl(r.normal(size=n),lo,hi)*np.sin(np.pi*x)**2
def thud(f=52,d=.35): n=int(1.2*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(f*t+18*(1-np.exp(-t*30))/30*3))*E(n,.002,d)
for k,t in enumerate((2.2,2.31,2.42,2.56)): put(st["reveal"]+t,click(1900-150*k),.10)          # 灯りがつく
put(st["drive"]+.5,whoosh(2.3),.55)                                                             # 走査
q=T(sys.argv[1]); n=len(q.E); D=DUR["evo"]
for i in range(n): put(st["evo"]+i*(D-1.8)/n,click(2600 if i%4 else 3300,.008),.055 if i%4 else .09,(-1)**i*.25)      # 改訂の刻み
import json,glob; P=json.load(open(sorted(glob.glob(f"../cars/{DIR[sys.argv[1]]}/checkpoints/*"))[-1]+"/parts.json",encoding="utf8"))["parts"]; S=sorted({p["stage"] for p in P})
for i,p in enumerate(P):                                                                        # 部品がはまる（描画と同じ時刻）
    t=1.3+4.9*S.index(p["stage"])/len(S)+.35*((i*37)%17)/17+1.35; m=(p["min"][1]+p["max"][1])/2; z=np.prod([max(1,b-a) for a,b in zip(p["min"],p["max"])])**(1/3); put(st["asm"]+t,click(float(np.clip(2.2e5/max(z,40),500,4200)),.012),.018,float(np.clip(-m/900,-.8,.8)))
put(st["asm"]+.1,whoosh(1.4,200,1500),.30); put(st["asm"]+8.45,thud(),.5)
put(st["cabin"]+.05,click(700,.03),.22,.2); put(st["cabin"]+.15,whoosh(1.4,120,700),.22); put(st["cabin"]+1.6,thud(80,.10),.16)
m=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","music/t1.wav","-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,"f4").reshape(-1,2)[:N]; m=np.pad(m,((0,N-len(m)),(0,0)))
y=m*.8+fx; e=np.ones(N); k=int(1.2*SR); e[-k:]=np.cos(np.linspace(0,np.pi/2,k)); y*=e[:,None]; y*=.85/np.abs(y).max(); from scipy.io import wavfile; wavfile.write(sys.argv[2],SR,y.astype("f4")); print("dur",N/SR,"starts",st)
