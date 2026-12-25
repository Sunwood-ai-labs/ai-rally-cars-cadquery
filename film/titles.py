"""titles.py still CAR SEG t SRC OUT | film CAR FRAMESDIR OUT.mp4   文字の層。枠や帯は置かない"""
import sys,json,re,glob,os,subprocess,datetime; from PIL import Image,ImageDraw,ImageFont,ImageFilter; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from cars import C as CARS,SEG,DIR
R=str(__import__("pathlib").Path(__file__).resolve().parents[1]).replace("\\","/")+"/"; W,H=1920,1080; DUR=dict(SEG); _f={}; FONT=os.environ.get("FONT","kaisei"); NUM=os.environ.get("NUM","kaisei")
def F(sz,w=500,jp=False):
    k=(sz,w,jp)
    if k not in _f:
        
        if FONT=="kaisei" and (jp or NUM=="kaisei"): f=ImageFont.truetype(R+f"film/fonts/KaiseiDecol-{'Bold' if w>=600 else 'Medium' if w>=450 or sz<34 else 'Regular'}.ttf",sz)   # 解星デコール（Google Fonts, OFL）
        else: f=ImageFont.truetype("C:/Windows/Fonts/NotoSansJP-VF.ttf" if jp else R+"film/fonts/Inter.ttf",sz); f.set_variation_by_axes([w] if jp else [32 if sz>=32 else 14,w])
        _f[k]=f
    return _f[k]
def mono(sz):
    """コードを打つ場面の等幅の文字。無ければ解星デコールで代える"""
    for f in("C:/Windows/Fonts/consola.ttf","DejaVuSansMono.ttf","Menlo.ttc"):
        try: return ImageFont.truetype(f,sz)
        except OSError: pass
    return F(sz,500,True)
isj=lambda c:ord(c)>0x2fff
def runs(s): return re.findall(r"[\u3000-\uffff]+|[^\u3000-\uffff]+",s)
def tw(s,sz,w,tr=0): return sum(F(sz,w,isj(x[0])).getlength(x)+tr*len(x) for x in runs(s))
def put(d,x,y,s,sz,w,col,al,an="m",tr=0):
    """和文=Noto Sans JP、欧文と数字=Inter を同じ基準線で組む"""
    if al<.004: return
    L=tw(s,sz,w,tr)-tr; x=x-(L/2 if an=="m" else L if an=="r" else 0); c=(*col,int(255*al))
    for q in runs(s):
        f=F(sz,w,isj(q[0]))
        if tr:
            for ch in q: d.text((x,y),ch,font=f,anchor="ls",fill=c); x+=f.getlength(ch)+tr
        else: d.text((x,y),q,font=f,anchor="ls",fill=c); x+=f.getlength(q)
cb=lambda x:1-(1-min(1.,max(0.,x)))**3
fade=lambda t,a,b,i=.45,o=.35:min(cb((t-a)/i),cb((b-t)/o))
class T:
    def __init__(s,car):
        s.k=CARS[car]; E=[]; ts=[]; dirs=[d for d in sorted(glob.glob(R+"cars/"+DIR[car]+"/checkpoints/*")) if os.path.isfile(d+"/parts.json")]
        for i,d in enumerate(dirs):
            j=json.load(open(d+"/parts.json",encoding="utf8")); ts.append(datetime.datetime.fromisoformat(j["t"])); m=sum(g for g in((y-x).total_seconds() for x,y in zip(ts,ts[1:])) if g<2400)
            if i==len(dirs)-1 or j["added"] or j["changed"] or j["removed"]: E.append((s.k.get("notes",{}).get(int(os.path.basename(d)),re.split("。",re.sub("（[^（）]*）","",re.sub("（[^（）]*）","",j["note"])))[0].strip()),len(j["parts"]),m))
        s.E=E; s.n=E[-1][1]
    def specs(s,d,L,al,col,y=960,t=9.,gap=430):
        n=len(L); x0=W/2-(n-1)*gap/2
        for i,(v,u,l) in enumerate(L):
            a=al*cb((t-i*.12)/.5)
            if a<.004: continue
            x=x0+i*gap; dy=(1-a)*14 if t<1.5 else 0; a1=tw(v,60,500); a2=tw(u,28,500)+8 if u else 0; put(d,x-(a1+a2)/2,y+dy,v,60,500,col,a,"l")
            if u: put(d,x-(a1+a2)/2+a1+8,y+dy,u,28,500,col,a,"l")
            put(d,x,y+48+dy,l,28,500,col,a*.9)
            if i: d.line([(x-gap/2,y-46),(x-gap/2,y+46)],fill=(*col,int(255*a*.28)),width=1)
    def head(s,d,t1,t2,al,col,y=150,sz=88):
        put(d,W/2,y+(1-al)*10,t1,sz,500,col,al)
        if t2: put(d,W/2,y+64+(1-al)*10,t2,33,500,col,al*.94)
    def draw(s,im,seg,t):
        k=s.k; D=DUR[seg]; o=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(o); w=(255,255,255); b=(23,26,32)
        if seg=="reveal": s.head(d,k["name"],k["sub"],fade(t,3.1,D+1),w,190,104)
        elif seg=="close":
            i=min(2,int(t/2.4)); u=t-i*2.4; put(d,120,968,k["close"][i][1],54,500,w,fade(u,.25,2.4+(9 if i==2 else 0),.4,.2),"l")
        elif seg=="drive":
            s.head(d,*k["drive"],fade(t,.8,5.4),w); s.head(d,*k["why"],fade(t,5.8,D+1),w); s.specs(d,k["spec"],fade(t,2.9,D+1),w,t=t-2.9)
        elif seg=="evo":
            n=len(s.E); i=min(n-1,int(t/((D-1.8)/n))); N,p,m=s.E[i]; al=fade(t,.1,D+1); sz=46
            while tw(N,sz,500)>1500: sz-=2
            put(d,W/2,128,f"{n}回の改訂",31,400,b,al*.8); put(d,W/2,196,N if N!="最終保存" else "検査を通した版",sz,500,b,al); s.specs(d,[(str(i+1),f"/ {n}","改訂"),(str(p),"","部品"),(f"{int(m//3600)}:{int(m%3600//60):02d}","","設計を始めてから（休止を除く）")],al,b)
            d.line([(W/2-430,1050),(W/2+430,1050)],fill=(*b,int(46*al)),width=2); d.line([(W/2-430,1050),(W/2-430+860*min(1,t/(D-1.8)),1050)],fill=(*b,int(255*al)),width=2)
        elif seg=="asm": s.head(d,f"{s.n}の部品","設計データの部品を、実車を組む順に重ねる",fade(t,.35,3.3),b); s.head(d,f"{s.n}の部品で、1台。","",fade(t,8.7,D+1),b)
        elif seg=="cabin": s.head(d,"運転席","",fade(t,.3,2.3),w)
        elif seg=="end": s.head(d,k["name"],f"{k['model']} が CadQuery で設計",fade(t,.5,D+1),w,170,104); s.specs(d,k["spec"],fade(t,1.2,D+1),w,t=t-1.2)
        # 文字のすぐ後ろだけを、わずかに落とす（枠を見せない）
        sh=o.getchannel("A").resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(14)).point(lambda v:min(150,int(v*1.5))).resize((W,H),3); c=(0,0,0) if seg not in("evo","asm") else (232,233,234); g=Image.new("RGBA",(W,H),(*c,0)); g.putalpha(sh); im=im.convert("RGBA"); im.alpha_composite(g); im.alpha_composite(o); return im.convert("RGB")
if __name__=="__main__":
    a=sys.argv; q=T(a[2])
    if a[1]=="still": q.draw(Image.open(a[5]),a[3],float(a[4])).save(a[6],quality=92); sys.exit()
    if a[1]=="seg":
        s=a[3]; N=int(round(DUR[s]*30)); p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-preset","slow","-crf","17","-threads","4","-g","60","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",a[4]],stdin=subprocess.PIPE); K=[x for x,_ in SEG]
        dark={"reveal","close","drive","cabin","end"}
        for n in range(N):
            im=q.draw(Image.open(f"{R}film/fr/{a[2]}/{s}_{n:04d}.jpg"),s,n/30); i=K.index(s); g=1.   # 場面の変わり目: 暗い場面は黒へ短く沈めてつなぐ
            if s=="reveal": g=min(1,n/18)
            if s=="end": g=min(1,n/14,(N-1-n)/26)
            elif s=="cabin": g=min(1,n/10,(N-1-n)/10)
            elif s in("close","drive"): g=min(1,(n+1)/5)
            if g<1: im=Image.blend(Image.new("RGB",im.size),im,max(0.,g))
            p.stdin.write(im.tobytes())
        p.stdin.close(); assert p.wait()==0
