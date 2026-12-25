"""sfx_one.py CAR OUT.wav MUSIC DELAY : v5の音"""
import sys,re,glob,json,subprocess,numpy as np; from importlib import import_module; cn,OUTW,MU,DL=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]); O=import_module("one_"+cn); from cars import SEG,DIR; from scipy.signal import butter,sosfilt
D=dict(SEG); D.update({b[0]:b[2] for b in O.B}); D["rethink"]=9.5; D["eng"]=5.6; SR=48000; st={}; a=0
for i in O.ORDER: st[i]=a; a+=D[i]
L=a; N=int(L*SR); r=np.random.default_rng(7); src=open("sfx.py",encoding="utf8").read(); i=src.index("fl=lambda"); j=src.index("for k,t in enumerate((2.2"); exec(src[i:j]); KD={b[0]:b for b in O.B}
def tone(fs,d): n=int(d*1.6*SR); t=np.arange(n)/SR; return sum(np.sin(2*np.pi*f*t) for f in fs)/len(fs)*E(n,.012,d*.45)
parts=lambda c:json.load(open(f"../cars/{DIR[cn]}/checkpoints/{c:03d}/parts.json",encoding="utf8"))["parts"]
c=st["code"]; put(c+.5,thud(44,.5),.35)
for x in [q[0] for q in getattr(O,"CODE",[(v,) for v in(2.6,3.4,4.0,4.5,5.0,5.7,6.9)])]:
    for q in range(8): put(c+x+q*.055+r.uniform(0,.02),click(float(r.uniform(1500,2600)),.006),float(r.uniform(.03,.055)),float(r.uniform(-.3,.3)))
put(c+7.8,whoosh(1.6,180,1800),.42); put(c+9.1,thud(50,.35),.45)
for id,kind,d,k in O.B:
    t0=st[id]
    if kind=="b":
        sh=k.get("shell"); d0=1.0 if sh=="down" else .55 if sh=="up" else .15 if k.get("block") else .02; bs=k.get("base",k["cp"]-1); old={p["name"] for p in parts(bs)} if bs else set(); n=min(36,sum(p["name"] not in old for p in parts(k["cp"]))); sp=min(.75,d-d0-1.0)
        for q in range(n): put(t0+d0+.45+sp*q/max(n,1),click(float(r.uniform(700,3000)),.010),.028,float(r.uniform(-.6,.6)))
        put(t0+d0+.5+sp,thud(74,.10),.2)
        if sh in("up","down"): put(t0,whoosh(1.4,150,1400),.36)
        if sh=="down": put(t0+1.1,thud(56,.25),.4)
    elif kind=="f": h=d*.47; put(t0+.1,whoosh(.9,500,4000),.20); put(t0+.6,tone((110,116.5,164.8),1.2),.30); put(t0+h-.5,whoosh(.8,300,2400),.22); put(t0+h+.6,click(900,.03),.2); put(t0+h+.65,tone((587.3,880,1174.7),1.),.09)
    elif kind=="shots":
        u=d/len(k["cps"])
        for q in range(len(k["cps"])): put(t0+q*u,click(2100,.006),.20); put(t0+q*u+.055,click(1300,.010),.16); put(t0+q*u+.01,fl(r.normal(size=int(.16*SR)),1500,9000)*E(int(.16*SR),.001,.03),.05)
z=st["rethink"]; put(z+3.3,tone((98,103.8,146.8),1.6),.34); put(z+5.2,whoosh(1.7,150,1500),.42); put(z+6.8,thud(46,.4),.5)
def hum(d,f0,f1,up,dn=.6):      # 回転の低いうなり
    n=int(d*SR); t=np.arange(n)/SR; f=np.interp(t,[0,up,d],[f0,f1,f1]); ph=2*np.pi*np.cumsum(f)/SR; y=sum(np.sin(k*ph)/k for k in(1,2,3,4.5)); return fl(y+.25*r.normal(size=n),40,900)*np.minimum(1,t/.4)*np.minimum(1,(d-t)/dn)
put(st["reveal"]+2.8,whoosh(2.3,120,700),.18); put(st["close"]+.3,whoosh(1.0,140,900),.25); put(st["close"]+1.2,whoosh(1.1,140,900),.25); put(st["close"]+2.5,hum(2.3,38,120,1.4),.13)
bt=getattr(O,"BT",(24.3,30.7)); ks=[b for b in O.B if b[0] in getattr(O,"MOVE",())]; put(st[ks[0][0]]+.2 if ks else st["code"]+24.3,hum(bt[1]-bt[0]+1.2,34,72,.9,1.2),.07); put(st["rethink"]+.2,hum(5.2,36,84,1.),.09); put(st["rethink"]+4.7,hum(4.8,84,84,.1),.06); put(st["eng"],hum(5.6,60,132,2.2,.3),.15); put(st["drive"]+.8,hum(9.2,40,128,3.),.12)
put(st["cabin"]+4.3,whoosh(.7,900,5000),.10); put(st["cabin"]+4.95,click(1500,.02),.12); put(st["end"]+3.9,hum(2.6,46,190,2.3,.5),.24); put(st["end"]+4.0,whoosh(2.4,120,1600),.30)
exec("\n".join(l for l in src[j:].split("\n") if l.startswith(("for k,t in enumerate((2.2","import json,glob","for i,p in enumerate(P)")) or 'st["drive"]' in l or 'st["asm"]' in l or 'st["cabin"]' in l))
m=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",MU,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,"f4").reshape(-1,2); m=np.concatenate([np.zeros((int(DL*SR),2)),m])[:N]; m=np.pad(m,((0,N-len(m)),(0,0)))
tt=np.arange(N)/SR; cb=st["cabin"]; g=np.interp(tt,[0,cb-.2,cb+.8,st["end"]-.6,st["end"]+.1,L],[1,1,.42,.42,1,1]); y=m*g[:,None]*.8+fx; k=int(1.4*SR); e=np.ones(N); e[-k:]=np.cos(np.linspace(0,np.pi/2,k)); y*=e[:,None]; y*=.85/np.abs(y).max(); from scipy.io import wavfile; wavfile.write(OUTW,SR,y.astype("f4")); print("dur",N/SR)
