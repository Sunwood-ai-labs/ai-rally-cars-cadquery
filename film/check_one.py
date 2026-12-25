"""check_one.py CAR FILE : 通しの一覧と、場面の境目以外での急な変化を調べる"""
import sys,subprocess,numpy as np; from importlib import import_module as I; from PIL import Image; import cars
c,f=sys.argv[1:3]; o=I("one_"+c); D=dict(cars.SEG); D.update({b[0]:b[2] for b in o.B}); D.update(rethink=9.5,eng=5.6); st=[]; a=0
for i in o.ORDER: st.append((a,i)); a+=round(D[i]*30)
p=subprocess.Popen(["ffmpeg","-v","error","-i",f,"-vf","scale=320:180","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE); F=np.frombuffer(p.stdout.read(),"u1").reshape(-1,180,320,3); print("frames",len(F),"expected",a)
d=np.abs(np.diff(F[:,::2,::2].astype("i2"),axis=0)).mean((1,2,3)); at=lambda n:[(i,round((n-s)/30,2)) for s,i in st if s<=n][-1]; m=[(at(n+1),round(float(v),1)) for n,v in enumerate(d) if v>4 and v>2.2*max(d[max(0,n-3)],d[min(len(d)-1,n+3)])]; print("jumps",m)
import os; os.makedirs("test",exist_ok=True)
for k in range(2):
    T=np.linspace(k*len(F)/2+8,(k+1)*len(F)/2-8,48).astype(int); im=Image.new("RGB",(1920,1440)); [im.paste(Image.fromarray(F[t]),(n%6*320,n//6*180)) for n,t in enumerate(T)]; im.save(f"test/all_{c}_{k}.jpg",quality=90)
