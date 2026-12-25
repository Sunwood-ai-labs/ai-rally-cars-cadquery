"""KAGARI 86 2巡目: 駆動方式と配置を決める計算。  python engineering.py  で ENGINEERING.md の表と同じ数字が出る
質量は1行=1つの点（review.py eng と同じ数え方）。x=前+ / y=左+ / z=上+ (mm)。質量・効率・整備時間・摩擦係数は設計用の仮定で、実測ではない"""
import math
G=9.81; L=2.600; XF,XR=1300,-1300; TRK=1.496
# ---- 走る場所の仮定 ----
MU_DRY,MU_DAMP,MU_LEAF=.90,.45,.25     # 冷えた乾燥舗装 / 湿った舗装 / 濡れ落ち葉
GRADE=.12                              # 峠のいちばんきつい所
SIGHT=70.                              # 直線で、灯りにより路面を読める距離 m
BEND=38.                               # 半径60mの見えない曲がりで、内側の壁まで3mのときの見通し sqrt(8*60*3) m
T_REACT=.9                             # 見つけてからブレーキが効くまで s
T_CATCH=.70                            # 滑りを体で感じて(0.45s)、逆ハンドルが効き始めるまで(+0.25s)
R1,LEN=25.,110.                        # 代表のコーナー半径と、次の曲がりまでの距離 m
P_ENG=155e3; 
def two(n,kg,x,y,z): return [(n+"L",kg/2,x,y,z),(n+"R",kg/2,x,-y,z)]
def common(dx=0,fuel=(-1010,560),spare=(-1500,590),nose=0):
    """全案で同じ物。dx=乗員まわりの前後の移動"""
    r=[("外板 前(ボンネット込み)",38,1250,0,620),("外板 後ろ",34,-1250,0,640),("屋根・柱・ガラス",46,-450+dx,0,1130),
       ("床・トンネル・隔壁",62,-60+dx,0,300),("前の骨格",42,1250,0,390),("後ろの骨格・荷室床",40,-1340,0,420),("ロールケージ",48,-440+dx,0,790),
       ("座席2",24,-590+dx,0,520),("ダッシュ・計器・電装",24,190+dx,0,720),("操作系",15,110+dx,0,520),("安全装備・足置き",13,-250+dx,0,430),
       ("運転者(装備込み)",80,-520+dx,-360,600),("コドライバー(装備込み)",80,-520+dx,360,600),
       ("燃料40L",30,fuel[0],0,fuel[1]),("燃料タンク",9,fuel[0],0,fuel[1]),("スペア・工具・ジャッキ",26,spare[0],0,spare[1]),
       ("灯り籠・灯火",13,1950,0,450),("空力・下面の板",14,150,0,230),("操舵ラック",8,1412+nose,0,300)]
    r+=two("ドア",44,-200+dx,790,650)
    for n,x in (("前",XF),("後",XR)): r+=two(n+"輪",38,x,748,320)+two(n+"足回り・制動",56,x,560,330)
    return r
# 案ごとの動力系: (名前,kg,x,y,z)。drive=駆動輪, eff=伝達効率, fix=路肩でなく整備場での交換時間 h(仮定)
def layouts():
    FRONT=[("冷却",18,1750,0,430)]
    q={
     "A 前置き・変速機も前・後輪駆動":dict(d="R",eff=.88,fix=(3.0,1.5),rows=common()+FRONT+[("機関",122,955,0,430),("変速機",46,420,0,320),("推進軸",11,-500,0,310),("後ろの差動",28,XR,0,310),("後ろ駆動軸",12,XR,0,315),("排気",20,-450,0,290),("蓄電池",14,-1650,0,520)]),
     "B 前置き・変速機は後ろ・後輪駆動":dict(d="R",eff=.88,fix=(2.5,2.0),rows=common()+FRONT+[("機関",122,955,0,430),("クラッチと覆い",13,620,0,310),("推進軸",13,-230,0,310),("変速機と差動",68,-1210,0,320),("後ろ駆動軸",12,XR,0,315),("排気",20,-450,0,290),("蓄電池",14,-1650,0,520)]),
     "C 前置き・縦・四輪駆動(前40:後60)":dict(d="4",eff=.81,split=.40,fix=(5.0,3.5),rows=common()+FRONT+[("機関",122,955,0,470),("変速機と分配",74,380,0,335),("前推進軸",7,900,90,300),("前の差動",22,XF,0,300),("前駆動軸",12,XF,0,315),("推進軸",11,-500,0,310),("後ろの差動",28,XR,0,310),("後ろ駆動軸",12,XR,0,315),("排気",20,-450,0,290),("蓄電池",14,-1650,0,520)]),
     "C2 同上・後ろ寄り(前25:後75)":None,
     "D 座席の後ろ・横置き・後輪駆動":dict(d="R",eff=.90,fix=(4.5,3.0),rows=common(330,(-560,430),(1450,520))+[("冷却",24,1700,0,420),("機関",122,-1080,0,480),("変速機と差動",60,-1290,0,340),("後ろ駆動軸",12,XR,0,330),("排気",13,-1650,0,400),("蓄電池",14,1000,0,480)]),
     "E 座席の後ろ・四輪駆動":dict(d="4",eff=.82,split=.35,fix=(6.0,4.0),rows=common(330,(-560,430),(1450,560))+[("冷却",24,1700,0,420),("機関",122,-1000,0,490),("変速機と分配",88,-1280,0,350),("推進軸",11,100,0,310),("前の差動",24,XF,0,300),("前駆動軸",12,XF,0,315),("後ろ駆動軸",12,XR,0,330),("排気",13,-1650,0,400),("蓄電池",14,1000,0,480)]),
     "F 前置き・横置き・前輪駆動":dict(d="F",eff=.91,fix=(2.5,2.5),rows=common(120)+[("冷却",18,1800,0,430),("機関",118,1390,-130,470),("変速機と差動",52,1290,300,350),("前駆動軸",14,XF,0,315),("排気",18,-300,0,280),("蓄電池",14,-1650,0,520)])}
    k=list(q); q[k[3]]=dict(q[k[2]],split=.25); return q
def body(rows):
    m=sum(r[1] for r in rows); x,y,z=(sum(r[1]*r[k] for r in rows)/m for k in (2,3,4))
    I=sum(r[1]*((r[2]-x)**2+(r[3]-y)**2) for r in rows)/1e6; f=(x-XR)/(XF-XR); return dict(m=m,x=x,h=z/1e3,f=f,I=I,a=L*(1-f),b=L*f)
def loads(c,t):
    """t=路面での前後の力/重さ(加速+登り)。前後の輪の荷重/重さ"""
    return c["f"]-t*c["h"]/L, 1-c["f"]+t*c["h"]/L
def tmax(c,d,mu,split=.4):
    """路面に伝えられる前後の力の上限/重さ。四輪駆動は差動制限で配分が±0.2動くとする"""
    if d=="R": return mu*(1-c["f"])/(1-mu*c["h"]/L)
    if d=="F": return mu*c["f"]/(1+mu*c["h"]/L)
    best=0
    for i in range(41):
        k=split-.2+.01*i; t=0
        for j in range(3000):
            t+=.0005; f,r=loads(c,t)
            if k*t>mu*f or (1-k)*t>mu*r: break
        best=max(best,t)
    return best
def yaw_on_power(c,d,mu,dt,split=.4):
    """限界で旋回中に踏み増して前後の力を dt 増やしたときのヨーモーメント N・m。+ = 曲がり込む側"""
    W=c["m"]*G
    def M(t):
        f,r=loads(c,t); k={"R":0,"F":1,"4":split}[d]; q=lambda N,x:math.sqrt(max((mu*N)**2-x*x,0)); return W*(c["a"]*q(f,k*t)-c["b"]*q(r,(1-k)*t))
    return M(dt)-M(0)
def steer_left(c,d,mu,t,split=.4):
    """前後の力 t のとき、前輪に残る横の力の割合"""
    f,_=loads(c,t); k={"R":0,"F":1,"4":split}[d]; return math.sqrt(max(1-(k*t/(mu*f))**2,0))
def slip_time(c,deg=10):
    """後輪だけが落ち葉に乗ってから、車の向きが deg 度ずれるまで"""
    M=(MU_DAMP-MU_LEAF)*c["m"]*G*(1-c["f"])*c["b"]; return math.sqrt(2*math.radians(deg)*c["I"]/M)
def slip_peak(c):
    """T_CATCH 秒後に逆ハンドルが同じ大きさのモーメントで効いたときの、向きのずれの最大"""
    return 2*10*(T_CATCH/slip_time(c))**2
def sight_speed(mu,S=SIGHT): a=1/(2*mu*G); return (-T_REACT+math.sqrt(T_REACT**2+4*a*S))/(2*a)
def segment(c,d,mu,eff,split=.4,grade=.06,S=SIGHT):
    """コーナー(半径R1)から次の同じコーナーまで LEN m の登り。灯りの届く距離で止まれる速度を上限にした最短時間"""
    v0=math.sqrt(mu*G*R1*.9); vs=sight_speed(mu,S); T=tmax(c,d,mu,split); n=440; ds=LEN/n; s=[v0]
    for i in range(n): v=s[-1]; F=min(T*c["m"]*G,P_ENG*eff*.9/v); a=F/c["m"]-G*grade-.45*v*v/c["m"]; s.append(min(vs,math.sqrt(max(v*v+2*a*ds,1))))
    s[-1]=v0
    for i in range(n,0,-1): s[i-1]=min(s[i-1],math.sqrt(s[i]**2+2*(.95*mu+grade)*G*ds))
    return sum(ds/((s[i]+s[i+1])/2) for i in range(n))
def critical_rpm(length,od=.060,idd=.054): return 60*(math.pi/2)*math.sqrt(206e9/7850)*math.sqrt(od**2+idd**2)/4/length**2
def table(mu_leaf=MU_LEAF,out=True):
    sn=math.sin(math.atan(GRADE)); R={}
    for n,q in layouts().items():
        c=body(q["rows"]); d=q["d"]; sp=q.get("split",.4); r=dict(c=c,q=q); R[n]=r
        r["dry"],r["damp"],r["leaf"]=(tmax(c,d,m,sp)-sn for m in (MU_DRY,MU_DAMP,mu_leaf))
        fb,rb=loads(c,-(.40+sn)); r["brake"]=100*fb; r["t10"]=slip_time(c); r["peak"]=slip_peak(c); r["yaw"]=[yaw_on_power(c,d,MU_DAMP,t,sp) for t in (.1,.2,.3)]; r["steer"]=steer_left(c,d,MU_DAMP,.20,sp)
        r["seg"]=[segment(c,d,m,q["eff"],sp,g,S) for m,g,S in ((MU_DAMP,.06,SIGHT),(MU_DAMP,.06,BEND),(MU_DAMP,-.06,BEND),(MU_DRY,.06,BEND))]
        r["ok"]=(r["leaf"]>=.015,min(r["yaw"])>0,r["steer"]>=.97)
    return R
if __name__=="__main__":
    R=table()
    print("## 表1 大まかな重さから出した車の素性（乗員2人・燃料40L込み）\n| 案 | 総重量 kg | 前の割合 % | 重心高 mm | ヨー慣性 kg m2 | 慣性/(m a b) | 下り12%で0.4g制動時の前荷重 % | 伝達効率 |\n|---|---|---|---|---|---|---|---|")
    for n,r in R.items(): c=r["c"]; print(f"| {n} | {c['m']:.0f} | {100*c['f']:.1f} | {1e3*c['h']:.0f} | {c['I']:.0f} | {c['I']/(c['m']*c['a']*c['b']):.2f} | {r['brake']:.0f} | {r['q']['eff']:.2f} |")
    print(f"\n## 表2 登り{100*GRADE:.0f}%で残る加速の上限 g と、110 m 区間の時間\n| 案 | 乾燥 μ{MU_DRY} | 湿り μ{MU_DAMP} | 濡れ葉 μ{MU_LEAF} | 湿り登り・見通し{SIGHT:.0f}m s | 湿り登り・見通し{BEND:.0f}m s | 湿り下り・{BEND:.0f}m s | 乾燥登り・{BEND:.0f}m s |\n|---|---|---|---|---|---|---|---|")
    for n,r in R.items(): print(f"| {n} | {r['dry']:+.3f} | {r['damp']:+.3f} | {r['leaf']:+.3f} | "+" | ".join(f"{t:.2f}" for t in r["seg"])+" |")
    print("\n## 表3 滑り始めと修正（湿り）\n| 案 | 後輪が落ち葉に乗り10度ずれるまで s | 0.7秒で逆ハンドルが効いたときの最大のずれ 度 | 踏み増し0.1/0.2/0.3gのヨー N m (+は曲がり込む) | 踏み増し中に前輪へ残る横力 % | 整備 h（変速機/クラッチ） |\n|---|---|---|---|---|---|")
    for n,r in R.items(): print(f"| {n} | {r['t10']:.2f} | {r['peak']:.0f} | "+" / ".join(f"{y:+.0f}" for y in r['yaw'])+f" | {100*r['steer']:.0f} | {r['q']['fix'][0]:.1f} / {r['q']['fix'][1]:.1f} |")
    print(f"\n## 表4 関門（濡れ葉の登坂余り>=0.015g / 踏み増し0.1〜0.3gで曲がる向きが一度も逆転せず内向き / 前輪の横力の残り>=97%）\n| 案 | 登坂 | 踏むと必ず内へ向く | 前輪は操舵だけ | 判定 |\n|---|---|---|---|---|")
    for n,r in R.items(): print(f"| {n} | "+" | ".join("○" if k else "×" for k in r["ok"])+f" | {'残る' if all(r['ok']) else '落ちる'} |")
    print("\n## 表5 落ち葉の摩擦を変えたときの登坂の余り g\n| 案 | "+" | ".join(f"μ{m}" for m in (.20,.25,.30,.35))+" |\n|---|---|---|---|---|")
    T=[table(m) for m in (.20,.25,.30,.35)]
    for n in R: print(f"| {n} | "+" | ".join(f"{t[n]['leaf']:+.3f}" for t in T)+" |")
    c=R[[k for k in R if k[0]=='B'][0]]["c"]; W=c["m"]*G
    print("\n## 必要な数字の計算"); vs,vd=sight_speed(MU_DAMP),sight_speed(MU_DRY)
    print(f"灯り{SIGHT:.0f}mで止まれる速度: 湿り {3.6*vs:.0f} km/h / 乾燥 {3.6*vd:.0f} km/h")
    for t,m,v in (("湿り",MU_DAMP,vs),("乾燥",MU_DRY,sight_speed(MU_DRY,BEND))): F=tmax(c,"R",m)*W; print(f"{t}で後輪が路面へ伝えられる力 {F:.0f} N → その見通しの上限速度で使える機関出力 {F*v/.88/1e3:.0f} kW")
    sn=math.sin(math.atan(GRADE)); need=(sn+.015)*(1-MU_LEAF*c["h"]/L)/MU_LEAF; print(f"濡れ葉の{100*GRADE:.0f}%を登り出すのに要る後ろの割合 {100*need:.1f}% → 前は {100*(1-need):.1f}% 以下")
    fst=G/(2*math.pi*1.9)**2*1e3; dive=.9*c['h']/L/c['f']*fst; print(f"縮み側: 固有振動数1.9Hzの静たわみ {fst:.0f} mm、0.9g制動の沈み {dive:.0f} mm + 旋回の沈み {.9*c['h']/TRK*fst*.5:.0f} mm + 60mm段差のうちタイヤが呑む15mmを引いた45 mm = {dive+.9*c['h']/TRK*fst*.5+45:.0f} mm")
    print(f"地上高: 段差60 + 縮み90 = 150 mm"); print(f"切れ角42度の前輪の旋回半径 {L/math.sin(math.radians(42)):.2f} m、逆ハンドル: 最大のずれ {slip_peak(c):.0f}度 + 前輪の滑り角8度 = {slip_peak(c)+8:.0f}度")
    print(f"燃料: 競技60km×45L/100km + 移動60km×12L/100km = {60*.45+60*.12:.0f} L ×1.15 = {1.15*(60*.45+60*.12):.0f} L")
    print(f"最大のずれを34度以下にするヨー慣性 {20*T_CATCH**2/34*(MU_DAMP-MU_LEAF)*W*(1-c['f'])*c['b']/(2*math.radians(10)):.0f} kg m2 以上 / 0.2gの踏み増しで0.5 rad/s2向きを変える慣性 {R[[k for k in R if k[0]=='B'][0]]['yaw'][1]/.5:.0f} 以下")
    print(f"前後の割合: タイヤ幅205/225で単位幅の荷重が前<=後 → 前 {100*205/430:.1f}% 以下、後ろ/前<=1.15 → 前 {100/(1+1.15*225/205):.1f}% 以上")
    print(f"重心高: 0.9g旋回で左右の荷重移動を30%以下 → {.30*TRK/.9*1e3:.0f} mm 以下")
    print(f"推進軸(外径60内径54)の危険回転数: 1本もの1.52m {critical_rpm(1.52):.0f} rpm / 2本もの各0.74m {critical_rpm(.74):.0f} rpm（機関の最高 7200 rpm、軸は機関と同じ回転）")
    print("\n## 変速（最終減速 4.30、タイヤ外径 640 mm、7200 rpm）\n| 段 | 変速比 | 速度 km/h | 後輪の駆動力 N（240 N m、効率0.88） |\n|---|---|---|---|")
    for i,g in enumerate((2.85,2.05,1.60,1.32,1.12),1): print(f"| {i} | {g:.2f} | {7200/60/(g*4.3)*math.pi*.64*3.6:.0f} | {240*g*4.3*.88/.32:.0f} |")
