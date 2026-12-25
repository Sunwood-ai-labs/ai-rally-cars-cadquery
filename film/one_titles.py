"""one_titles.py CAR still ID:t ... | seg ID OUT   v5の文字。v3と同じ見出し(中央1行)と、下の数字だけ"""
import sys,subprocess; from importlib import import_module; _a=sys.argv; import story_titles as Y; from titles import *
cn=_a[1]; O1=import_module("one_"+cn); D5={b[0]:b[2] for b in O1.B}; KD={b[0]:b for b in O1.B}; T5={}; a_=0
for b in O1.B: T5[b[0]]=a_; a_+=b[2]
w=(255,255,255); FR=Y.FR; ts=Y.ts; DD=dict(DUR); DD.update(D5); DD["rethink"]=9.5; DD["eng"]=5.6; HS=66
def shade(im,o):
    sh=o.getchannel("A").resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(14)).point(lambda v:min(165,int(v*1.6))).resize((W,H),3); g=Image.new("RGBA",(W,H),(0,0,0,0)); g.putalpha(sh); im=im.convert("RGBA"); im.alpha_composite(g); im.alpha_composite(o); return im.convert("RGB")
CODE=getattr(O1,"CODE",[(2.6,0),(3.4,1),(4.0,2),(4.5,3),(5.0,4),(5.7,6),(6.9,10)])
def state(id,t):
    """その時刻の部品数と経過（秒）。記録の値の間を短くつなぐ"""
    k=KD[id][3]; u=cb((t-.2)/1.2)
    if id=="code": return (ts[1][0] if t>8.3 else 0),0
    if KD[id][1]=="f": p,q=(ts[k["a"]],ts[k["b"]]); v=cb((t-KD[id][2]*.47)/.7); return round(p[0]+(q[0]-p[0])*v),p[1]+(q[1]-p[1])*v
    ks=[b for b in O1.B if b[0]!="shots"]; i=[b[0] for b in ks].index(id); pr=ks[i-1][3]; p=ts[pr.get("b",pr.get("cp"))]; q=ts[k["cp"]]; return round(p[0]+(q[0]-p[0])*u),p[1]+(q[1]-p[1])*u
def draw(id,t,src=None):
    n=int(round(t*30)); im=Image.open(src or f"{FR}{id}_{n:04d}.jpg"); o=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(o)
    if id in("reveal","close","drive","asm","cabin","end"): return Y.T0.draw(im,id,t)
    if id=="rethink":
        for a,b,h,s in O1.RE: Y.T0.head(d,h,s,fade(t,a,b),w,sz=HS+6)
    elif id=="eng": Y.T0.head(d,getattr(O1,"ENG","力は、後ろだけへ。"),"",fade(t,.5,DD[id]+1),w,sz=HS+6)
    elif id=="shots":
        u=D5[id]/len(O1.LOOPS); i=min(len(O1.LOOPS)-1,int(t/u+1e-6)); c,g=O1.LOOPS[i]; Y.T0.head(d,"撮って、見て、直す。","毎回15枚を自分で撮り、開いて確かめる",cb((t-.1)/.4),w,sz=HS+6); Y.T0.specs(d,[(str(i+1),f"/ {len(O1.LOOPS)}","回目"),(str(c),"","重い指摘"),((g,"mm","重心の高さ") if cn=="opus" else (g,"","中くらいの指摘"))],1.,w)
    else:
        G=T5[id]+t
        for a,b,h,s in O1.TXT:
            al=fade(G,a,b)
            if s!="CODE": Y.T0.head(d,h,s,al,w,sz=HS+6); continue
            Y.T0.head(d,h,"",al,w,sz=HS+6); cur=[(x,k) for x,k in CODE if x<=G]
            if cur and al>.004: x,k=cur[-1]; z=Y.ST.CODE[k][0].strip(); m=int((G-x)/.45*62); z=z[:min(m,62)]+("…" if len(z)>62 and m>62 else ""); d.text((W/2-31*Y.MONO.getlength("0"),212),z,font=Y.MONO,anchor="ls",fill=(*getattr(O1,'CC',(255,206,140)),int(225*al)))
        p,s=state(id,t); A=cb((G-.5)/.5); L=[(str(p),"","部品")]+([(str(max(1,round(s/60))),"分","設計を始めてから")] if G>10.5 and getattr(O1,'LAP',True) else []); Y.T0.specs(d,L,A,w)
    return shade(im,o)
if __name__=="__main__":
    if _a[2]=="still":
        for z in _a[3:]: i,t=z.split(":"); draw(i,float(t),f"test/o_{cn}_{i}_{t}.jpg").save(f"test/q_{i}_{t}.jpg",quality=92)
        sys.exit()
    i,out=_a[3:5]; N=int(round(DD[i]*30)); p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-preset","slow","-crf","17","-threads","4","-g","60","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",out],stdin=subprocess.PIPE)
    for n in range(N):
        im=draw(i,n/30); g=1.
        if i=="reveal": g=min(1,n/18)
        elif i=="code": g=min(1,n/20)
        elif i=="rethink": g=min(1,n/12)
        elif i in getattr(O1,"IN",()): g=min(1,n/10)
        elif i=="eng": g=min(1,n/8)
        elif i in("cabin","end"): g=min(1,n/12)
        elif i=="drive": g=min(1,(n+1)/5)
        elif i=="close": g=min(1,(n+1)/5)
        if i in getattr(O1,"OUT",("close","f3","cabin")): g=min(g,(N-1-n)/12)
        if i=="end": g=min(g,(N-1-n)/26)
        if g<1: im=Image.blend(Image.new("RGB",im.size),im,max(0.,g))
        p.stdin.write(im.tobytes())
    p.stdin.close(); assert p.wait()==0; print("SEG",i,N)
