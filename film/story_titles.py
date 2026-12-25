"""story_titles.py CAR still ID:t ... | seg ID OUT.mp4   ゼロから育つ物語の文字の層"""
import sys,os,re,json,glob,subprocess,datetime; from importlib import import_module; import titles as Q; from titles import *; from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
cn=sys.argv[1]; ST=import_module("story_"+cn); K=CARS[cn]; BEAT={b[0]:b for b in ST.B}; FR=f"{R}film/fr/{cn}/"; w=(255,255,255); b=(23,26,32); RED=(206,30,18); AMB=(176,108,22); AMBL=(255,196,120); T0=T(cn); IDS=[x[0] for x in ST.B]
ts={}; acc=0; pv=None
for d in sorted(glob.glob(f"{R}cars/{DIR[cn]}/checkpoints/*")):
    if os.path.isfile(d+"/parts.json"):
        j=json.load(open(d+"/parts.json",encoding="utf8")); t_=datetime.datetime.fromisoformat(j["t"]); g=(t_-pv).total_seconds() if pv else 0; acc+=g if g<2400 else 0; pv=t_; ts[int(os.path.basename(d))]=(len(j["parts"]),acc)
hm=lambda s:f"{int(s//3600)}:{int(s%3600//60):02d}"
MONO=ImageFont.truetype("C:/Windows/Fonts/consola.ttf",23); BG=None
def bottom(d,L,al,col,prog=None): T0.specs(d,L,al,col)
def draw(id,t):
    global BG
    _,kind,D,k=BEAT[id]; n=int(round(t*30)); o=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(o); dark=True
    if kind=="old": return T0.draw(Image.open(f"{FR}{id}_{n:04d}.jpg"),id,t)
    if kind=="text":
        if BG is None: BG=ImageEnhance.Brightness(Image.open(f"{FR}empty.jpg").convert("RGB")).enhance(.55)
        im=BG.copy(); a=fade(t,.4,3.7); put(d,W/2,500,"依頼",28,400,w,a*.7); put(d,W/2,580,ST.BRIEF,56,500,w,a)
        a=fade(t,4.0,10.0); put(d,W/2,270,"最初に書いたのは、形ではなく困りごと。",50,500,w,a)
        for i,s in enumerate(ST.WORRY): u=min(a if t>9 else 1,cb((t-4.9-i*.75)/.6)); put(d,W/2,424+i*84+(1-u)*12,s,36,400,w,u*.92)
        for i,s in enumerate(ST.IDEA): a=fade(t,10.3+i*.7,D+.05,.5,.3); put(d,W/2,510+i*92,s,64,500,w,a)
        T0.specs(d,[("0","","部品")],fade(t,.4,D+9),w)
    elif kind=="code":
        im=Image.open(f"{FR}{id}_{n:04d}.jpg"); al=1-cb((t-8.4)/.7) if t>8.4 else 1.; tm={"HW":.6,"ZB":2.1,"ZS":3.1,"ZP":4.0,"ZC":4.8,"R":5.7,"S":7.2}; q=dict(tm); y=300; cur=max([v for v in tm.values() if v<=t],default=0)
        put(d,120,206,"形は、数字の列から始まる。",44,500,w,fade(t,.2,8.4),"l")
        for s,g in ST.CODE:
            if s:
                t0=q[g]; q[g]=t0+.3; m=int((t-t0)/.55*54); z=s if len(s)<=54 else s[:53]+"…"; z=z[:max(0,m)]; hot=tm[g]==cur and t<8.2
                if z and al>0: d.text((120,y),z,font=MONO,anchor="ls",fill=(*(AMBL if hot else (200,205,214)),int(255*al*(1 if hot else .62))))
            y+=41
        T0.head(d,"最初の形は、2つの塊","長いノーズと、後ろ寄りの客室。比率だけを決める",fade(t,9.2,D+1),w); T0.specs(d,[("2" if t>8.9 else "0","","部品")],1.,w)
    elif kind=="grow":
        dark=False; im=Image.open(f"{FR}{id}_{n:04d}.jpg"); put(d,W/2,170,k["say"],52,500,b,fade(t,.08,D-.02,.25,.15)); p1,s1=ts[k["cp"]]; p0,s0=ts[k.get("base",k["cp"]-1)]; u=cb(t/.8); T0.specs(d,[(str(round(p0+(p1-p0)*u)),"","部品"),(str(round((s0+(s1-s0)*u)/60)),"分","設計を始めてから")],1.,b)
    elif kind=="fail":
        dark=False; im=Image.open(f"{FR}{id}_{n:04d}.jpg"); h=D/2; F_=[x[0] for x in ST.B if x[1]=="fail"].index(id)+1
        a=fade(t,.1,h,.3,.2); put(d,W/2,112,f"失敗 {F_}",28,600,RED,a); put(d,W/2,190,k["bad"],62,500,RED,a); put(d,W/2,248,k["bads"],31,400,b,a*.88)
        a=fade(t,h+.05,D+1,.3); put(d,W/2,112,"直し",28,600,AMB,a); put(d,W/2,190,k["fix"],62,500,b,a); put(d,W/2,248,k["fixs"],31,400,b,a*.88)
        p,s=ts[k["b"] if t>h else k["a"]]; T0.specs(d,[(str(p),"","部品"),(str(round(s/60)),"分","設計を始めてから")],1.,b)
    elif kind=="rethink":
        im=Image.open(f"{FR}{id}_{n:04d}.jpg"); T0.head(d,"一度できた。でも、四輪駆動でいいのか","どんな車にしたいかへ戻って、6つの配置を計算で比べた",fade(t,.2,3.3),w,sz=66); T0.head(d,"見えない曲がりでは、差が2%しかない","湿った登りの直線なら9%速い。見通し38mの夜道では、力を使い切れない",fade(t,3.5,6.6),w,sz=66); T0.head(d,"前輪の駆動を、捨てる","",fade(t,6.8,D+1),w)
    elif kind=="look":
        dark=False; im=Image.new("RGB",(W,H),(234,235,236)); u=D/len(ST.LOOPS); i=min(len(ST.LOOPS)-1,int(t/u)); fs=lambda i:sorted(glob.glob(f"{R}{cn}/review/p{i+1:02d}/[01][0-9]_*.png")); f=((t-i*u)/.22)
        for q,(a_,x) in enumerate(zip(tiles(max(0,i-1)),tiles(i))): im.paste(Image.blend(a_,x,min(1.,max(0.,f*1.6-q*.04))),(74+(q%5)*358,258+(q//5)*206))
        put(d,W/2,128,"自分で15枚撮り、開いて、直す",58,500,b,cb((t-.1)/.4)); put(d,W/2,186,"直した画像を次の回で撮り直し、指摘がなくなるまで繰り返す",30,400,b,.85*cb((t-.3)/.4)); a,c,g=ST.LOOPS[i]
        T0.specs(d,[(str(i+1),f"/ {len(ST.LOOPS)}","回目"),(str(a),"","重い指摘"),(str(c),"","中くらいの指摘"),(g,"mm","重心の高さ（目標500以下）")],1.,b,y=968)
    c=(0,0,0) if dark else (232,233,234); sh=o.getchannel("A").resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(14)).point(lambda v:min(150,int(v*1.5))).resize((W,H),3); g=Image.new("RGBA",(W,H),(*c,0)); g.putalpha(sh); im=im.convert("RGBA")
    if kind!="look": im.alpha_composite(g)
    im.alpha_composite(o); return im.convert("RGB")
_t={}
def tiles(i):
    if i not in _t: _t[i]=[Image.open(f).convert("RGB").resize((340,191),1) for f in sorted(glob.glob(f"{R}{cn}/review/p{i+1:02d}/[01][0-9]_*.png"))]
    return _t[i]
if __name__=="__main__":
    if sys.argv[2]=="still":
        for z in sys.argv[3:]:
            i,t=z.split(":"); f=f"{FR}{i}_{int(round(float(t)*30)):04d}.jpg"; te=f"test/{cn}_{i}_{t}.jpg"
            if BEAT[i][1] not in("text","look","old") : _o=Image.open; Image.open=lambda p,*a,_o=_o,te=te,**k:_o(te if "/fr/" in str(p) else p)
            draw(i,float(t)).save(f"test/ti_{i}_{t}.jpg",quality=92)
            if BEAT[i][1] not in("text","look","old"): Image.open=_o
        sys.exit()
    i,out=sys.argv[3:5]; kind=BEAT[i][1]; N=int(round(BEAT[i][2]*30)); p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-preset","slow","-crf","17","-threads","4","-g","60","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",out],stdin=subprocess.PIPE)
    for n in range(N):
        im=draw(i,n/30); g=1.
        if i in("reveal","end","zero"): g=min(1,n/16)
        if i in("cabin","rethink"): g=min(1,n/10)
        if i in("close","drive"): g=min(1,(n+1)/5)
        if i=="code": g=min(g,(N-1-n)/8)
        if i=="cabin": g=min(g,(N-1-n)/10)
        if i=="end": g=min(g,(N-1-n)/26)
        if g<1: im=Image.blend(Image.new("RGB",im.size),im,max(0.,g))
        p.stdin.write(im.tobytes())
    p.stdin.close(); assert p.wait()==0; print("SEG",i,N)
