"""駆動方式の比較計算。  python engineering.py  で ENGINEERING.md の表がそのまま出る。
python engineering.py json  で engineering.json（検査の宣言）を書く。
単位: kg, mm（位置）, N。座標は +X=前、原点はホイールベース中央の地面。"""
import math,sys,json,pathlib
G=9.81
L=3100; XF,XR=L/2,-L/2                      # 選んだ案のホイールベース
# ---------- 走る場所の仮定 ----------
SAND=dict(n=1.1,kc=0.99e3,kphi=1528e3,c=1.04e3,phi=28,K=0.025)   # 乾いた砂（Wong の代表値、SI）
SLIP=0.2            # 砂を掘らずに進めるすべり率の上限
FOOT=0.50           # 空気圧を落としたタイヤの接地長 m
DEFL=1.5            # 空気を抜いたタイヤは直径がこの倍の剛体車輪と同じ沈み方をするとみなす
PASS2=0.5           # 後輪は前輪の轍を通るので締固め抵抗が半分
MU_DRY,CRR_DRY=0.95,0.02
MU_SLIP,CRR_SLIP=0.45,0.04                  # 砂をかぶった硬い路面・濡れた土
FUEL_L=280; RHO=0.74

def compaction(W,D,b):
    """1輪の締固め抵抗 N（Bekker, 剛体車輪の式。W は1輪荷重 N、D,b は m）"""
    s=SAND; k=s["kc"]/b+s["kphi"]; n=s["n"]
    z=(3*W/((3-n)*b*k*math.sqrt(D*DEFL)))**(2/(2*n+1))
    return b*k*z**(n+1)/(n+1)

def thrust(W,b):
    """1輪が砂から引き出せる推力 N（Janosi-Hanamoto）"""
    s=SAND; j=SLIP*FOOT/s["K"]; f=1-(1-math.exp(-j))/j
    return (b*FOOT*s["c"]+W*math.tan(math.radians(s["phi"])))*f

def loads(m,front,h,L_,th):
    """勾配 th（rad, 登り正）での前後軸荷重 N"""
    W=m*G
    f=W*(front*math.cos(th)-math.sin(th)*h/L_)
    return max(f,0),min(W*math.cos(th),W*math.cos(th)-f)

def sand_net(c,m,front,h,th):
    """砂の上で坂 th を登るときに余る力 N（正なら登れる）"""
    Wf,Wr=loads(m,front,h,c["L"],th); D,b=c["D"],c["b"]
    R=2*compaction(Wf/2,D,b)+2*PASS2*compaction(Wr/2,D,b)
    H=2*thrust(Wr/2,b)+(2*thrust(Wf/2,b) if c["awd"] else 0)
    return H-R-m*G*math.sin(th)

def solve(fn,lo=0.0,hi=math.radians(50)):
    if fn(lo)<=0: return 0.0
    for _ in range(50):
        md=(lo+hi)/2
        if fn(md)>0: lo=md
        else: hi=md
    return math.degrees(lo)

def launch_g(c,front,h,mu,crr):
    """平地の発進加速度の上限 g（荷重移動込み）"""
    if c["awd"]: return mu-crr
    return (mu*(1-front)-crr)/(1-mu*h/c["L"])

# ---------- 重さの表 ----------
# (項目, kg, x, y, z)。x は前車軸 +1550 / 後車軸 -1550 の座標。選んだ案（C）を基準にする
def base_items():
    fuel=FUEL_L*RHO
    return {
     "engine":("機関と補機（直4ターボ）",175,-1090,90,690),
     "exhaust":("排気管と消音器",22,-1750,330,730),
     "intake":("吸気の箱と導管",8,-900,-520,1100),
     "gearbox":("6段変速機",68,-650,90,560),
     "transfer":("中央の差動装置",42,-370,-20,510),
     "props":("推進軸と継手",24,100,-120,460),
     "diff_f":("前の差動装置",40,XF,0,470),
     "diff_r":("後ろの差動装置",40,XR,0,470),
     "halfshafts":("駆動軸4本",40,0,0,470),
     "susp_f":("前の足回り",110,XF,0,560),
     "susp_r":("後ろの足回り",105,XR,0,560),
     "wheels_f":("前輪2つ",124,XF,0,470),
     "wheels_r":("後輪2つ",124,XR,0,470),
     "rack":("操舵装置",14,1730,0,570),
     "cooling":("水冷器と冷却水",38,-1930,0,930),
     "tank":("燃料タンクの殻",30,-590,0,690),
     "fuel":("燃料",round(fuel),-590,0,690),
     "water":("水と水タンク",22,-650,-740,620),
     "tools":("工具とジャッキ",45,-640,730,620),
     "battery":("蓄電池",22,1960,0,620),
     "frame_f":("骨格の前部",60,1550,0,650),
     "frame_m":("床と中央の骨格",130,100,0,520),
     "frame_r":("骨格の後部",70,-1550,0,650),
     "skid":("下の保護板",35,0,0,390),
     "cage":("ロールケージ",70,0,0,1180),
     "body_f":("鼻とふた・前の泥よけ",45,1600,0,900),
     "body_m":("客室の外板とドア",55,300,0,1000),
     "body_r":("後ろの外板",55,-1300,0,1000),
     "glass":("窓",30,400,0,1350),
     "spare_nose":("予備タイヤ（鼻）",55,1590,0,832),
     "spare_hump":("予備タイヤ（コブ）",55,-900,0,1240),
     "seats":("座席とハーネス",30,-30,0,800),
     "driver":("運転者",80,10,380,860),
     "codriver":("助手",80,10,-380,860),
     "dash":("計器と操作系",40,620,0,900),
     "safety":("消火器",8,-180,0,700),
     "lights":("灯火と空力部品",18,200,0,800),
     "trim":("内張りと外の小物",20,0,0,900),
    }

def mass(items,drop_fuel=0.0):
    v=[[n,k*((1-drop_fuel) if key=="fuel" else 1),x,y,z] for key,(n,k,x,y,z) in items.items()]
    T=sum(i[1] for i in v); cg=[sum(i[1]*i[j] for i in v)/T for j in (2,3,4)]
    Iz=sum(i[1]*((i[2]-cg[0])**2+(i[3]-cg[1])**2) for i in v)/1e6
    return T,cg,Iz

def variant(move=None,kg=None,drop=()):
    it=base_items()
    for k,p in (move or {}).items(): n,m,*_=it[k]; it[k]=(n,m,*p)
    for k,m in (kg or {}).items(): n,_,*p=it[k]; it[k]=(n,m,*p)
    for k in drop: del it[k]
    return it

# ---------- 候補 ----------
def candidates():
    C=[]
    def add(key,name,items,awd,eta,D=0.94,b=0.32,L_=L,eye=(150,1430),nose=(2200,880),**note):
        C.append(dict(key=key,name=name,items=items,awd=awd,eta=eta,D=D,b=b,L=L_,eye=eye,nose=nose,**note))
    add("A","前寄り縦置き直4＋四駆（1巡目の型）",
        variant(move=dict(engine=(1020,0,720),gearbox=(500,0,560),transfer=(120,-40,510),cooling=(2050,0,800),exhaust=(-900,430,520),intake=(1200,-300,1000),
                          spare_nose=(-2150,0,1000),spare_hump=(-1500,0,1150),battery=(1900,300,700),fuel=(-700,0,690),tank=(-700,0,690),
                          driver=(-250,380,850),codriver=(-250,-380,850),seats=(-280,0,800),dash=(400,0,900),cage=(-200,0,1180),body_m=(0,0,1000))),
        True,0.82,eye=(-190,1385),nose=(2300,1000),
        cabin="床に推進軸と排気のトンネル。座席は後ろ寄り",cargo="後ろが荷室。予備2本を後端に背負う",cool="鼻先の水冷器。走行風は取れるが砂が直撃",access="ボンネットを開ければ機関と変速機に手が届く")
    add("B","中央後ろ置き直4＋後輪駆動（軽いバギー）",
        variant(move=dict(gearbox=(-1520,90,560),engine=(-1000,90,690)),kg=dict(gearbox=82,halfshafts=22,susp_f=95,frame_m=122),drop=("transfer","props","diff_f")),
        False,0.88,
        cabin="トンネル不要で床が平ら",cargo="鼻に予備1本、コブに1本",cool="後ろの水冷器",access="後ろのカウルで機関と変速機に届く")
    add("B+","B の大径版（外径1020のタイヤと長い足）",
        variant(move=dict(gearbox=(-1520,90,590),engine=(-1000,90,720)),kg=dict(gearbox=82,halfshafts=22,susp_f=105,susp_r=115,wheels_f=138,wheels_r=138,spare_nose=62,spare_hump=62,frame_m=122),drop=("transfer","props","diff_f")),
        False,0.875,D=1.02,
        cabin="トンネル不要。車高とドア敷居が上がる",cargo="予備2本が大きく、コブが高くなる",cool="後ろの水冷器",access="同上")
    add("C","中央後ろ置き直4＋四駆（前向き変速機＋中央差動）",base_items(),True,0.82,
        cabin="低い中央トンネル（推進軸1本）。客室が前へ出る",cargo="鼻に予備1本、コブに1本。側面に工具と水",cool="後ろの水冷器。配管が短く、熱は乗員の後ろ",access="後ろのカウルと鼻のふた。変速機は燃料タンクの下で奥まる")
    add("D","後車軸より後ろの水平対向4＋四駆",
        variant(move=dict(engine=(-1900,0,640),gearbox=(-1150,0,560),transfer=(-850,-60,520),cooling=(1950,0,780),fuel=(-500,0,690),tank=(-500,0,690),exhaust=(-2100,200,600),
                          spare_hump=(-350,0,1300)),kg=dict(cooling=48,frame_r=82)),
        True,0.82,
        cabin="床の下に推進軸。客室は広い",cargo="機関が後端を占め、予備の置き場が高くなる",cool="鼻の水冷器まで配管が約4 m",access="後端の機関は外しやすい")
    add("E","前寄り直4＋後ろトランスアクスルの後輪駆動",
        variant(move=dict(engine=(950,0,720),gearbox=(-1450,0,560),cooling=(2050,0,800),exhaust=(-900,430,520),intake=(1100,-300,1000),spare_hump=(-2000,0,1100),
                          driver=(-200,380,850),codriver=(-200,-380,850),seats=(-230,0,800),dash=(450,0,900),props=(-250,0,520),fuel=(-800,0,720),tank=(-800,0,720)),
                kg=dict(gearbox=82,halfshafts=22,susp_f=95,props=16),drop=("transfer","diff_f")),
        False,0.87,eye=(-140,1385),nose=(2300,1000),
        cabin="トンネル（トルクチューブ）と床下排気",cargo="後ろは変速機の上に燃料と予備",cool="鼻先の水冷器",access="機関は前、変速機は後ろで別々に触れる")
    return C

def evaluate(c):
    T,cg,Iz=mass(c["items"]); Te,cge,_=mass(c["items"],drop_fuel=0.9)
    front=(cg[0]-(-c["L"]/2))/c["L"]; front_e=(cge[0]+c["L"]/2)/c["L"]; h=cg[2]
    r=dict(key=c["key"],name=c["name"],total=T,front=100*front,front_empty=100*front_e,cg_z=h,iz=Iz,
           di=Iz*1e6/(T*(front*c["L"])*((1-front)*c["L"])))
    r["sand_grade"]=solve(lambda th: sand_net(c,T,front,h,th))
    r["dry_g"]=min(launch_g(c,front,h,MU_DRY,CRR_DRY),MU_DRY)
    r["slip_g"]=launch_g(c,front,h,MU_SLIP,CRR_SLIP)
    for tag,mu,crr in (("dry",MU_DRY,CRR_DRY),("slip",MU_SLIP,CRR_SLIP)):
        def net(th,mu=mu,crr=crr):
            Wf,Wr=loads(T,front,h,c["L"],th)
            return mu*(Wr+(Wf if c["awd"] else 0))-crr*T*G*math.cos(th)-T*G*math.sin(th)
        r[tag+"_grade"]=solve(net,hi=math.radians(60))
    r["brake_dry"]=100*(front+0.8*h/c["L"]); r["brake_sand"]=100*(front+0.4*h/c["L"])
    th=math.radians(30); deficit=-sand_net(c,T,front,h,th)/(T*G)
    r["dune30"]=(70/3.6)**2/(2*G*deficit) if deficit>0 else float("inf")
    tt=math.tan(math.radians(25))*h/c["L"]; r["climb_front"]=100*(front-tt); r["desc_front"]=100*(front+tt)
    v=70/3.6; F=T*G*(0.15+0.25); r["power"]=F*v/1000/c["eta"]
    (xe,ze),(xn,zn)=c["eye"],c["nose"]; r["hidden"]=(xn-xe)*zn/(ze-zn)/1000
    r.update(eta=100*c["eta"],awd=c["awd"],cabin=c["cabin"],cargo=c["cargo"],cool=c["cool"],access=c["access"])
    return r

def table(rows,cols):
    out=["| 項目 | "+" | ".join(r["key"] for r in rows)+" |","|---|"+"---|"*len(rows)]
    for label,key,fmt in cols: out.append(f"| {label} | "+" | ".join(fmt.format(r[key]) for r in rows)+" |")
    return "\n".join(out)

# ---------- 段ごとの速度 ----------
GEARS=(3.17,2.24,1.69,1.33,1.08,0.90); TRANSFER=1.20; FINAL=4.86
RPM=6000; TQ=600; POWER=260
def gear_table(D=0.94,m=2236,eta=0.82):
    rr=D/2*0.975; out=["| 段 | 変速比 | 総減速比 | 6000回転の速度 km/h | 600 Nm での駆動力 kN |","|---|---|---|---|---|"]
    for i,g in enumerate(GEARS):
        o=g*TRANSFER*FINAL; v=RPM/o*2*math.pi*rr*60/1000
        out.append(f"| {i+1} | {g:.2f} | {o:.2f} | {v:.0f} | {TQ*o*eta/rr/1000:.1f} |")
    return "\n".join(out)

def report():
    rows=[evaluate(c) for c in candidates()]
    print("## 候補"); [print(f"- **{r['key']}** {r['name']}") for r in rows]
    print("\n## 同じ式で計算した比較表\n")
    print(table(rows,[("総重量 kg（満タン・乗員2人）","total","{:.0f}"),("前の重さの割合 %（満タン）","front","{:.1f}"),("同（燃料1割）","front_empty","{:.1f}"),
        ("重心の高さ mm","cg_z","{:.0f}"),("ヨー慣性 kg·m²","iz","{:.0f}"),("ヨー慣性指数 I/(m·a·b)","di","{:.2f}"),
        ("砂: 止まった状態から登れる勾配 度","sand_grade","{:.1f}"),("砂: 70 km/h で入った30度の斜面を登る距離 m","dune30","{:.0f}"),
        ("滑る路面の発進 g","slip_g","{:.2f}"),("滑る路面で登れる勾配 度","slip_grade","{:.1f}"),("乾いた路面の発進 g","dry_g","{:.2f}"),("乾いた路面で登れる勾配 度","dry_grade","{:.1f}"),
        ("ブレーキ 0.8g の前荷重 %（乾）","brake_dry","{:.0f}"),("ブレーキ 0.4g の前荷重 %（砂）","brake_sand","{:.0f}"),
        ("25度の登りで前に残る荷重 %","climb_front","{:.1f}"),("25度の下りで前に載る荷重 %","desc_front","{:.1f}"),
        ("駆動の効率 %（仮定）","eta","{:.0f}"),("勾配25%の砂を70 km/hで走る機関出力 kW","power","{:.0f}"),("鼻先の先で路面が見えない長さ m","hidden","{:.1f}")]))
    print("\n## 使い勝手\n")
    print(table(rows,[("客室","cabin","{}"),("荷室","cargo","{}"),("冷却","cool","{}"),("直しやすさ","access","{}")]))
    print("\n## 段ごとの速度（選んだ案）\n"); print(gear_table())
    c=[x for x in candidates() if x["key"]=="C"][0]; T,cg,_=mass(c["items"])
    print("\n## 前後配分を動かしたときの砂の登坂（C の車、重心高さそのまま）\n")
    print("| 前の割合 % | 登れる勾配 度 | 25度の登りで前 % | 25度の下りで前 % |\n|---|---|---|---|")
    tt=100*math.tan(math.radians(25))*cg[2]/L
    for f in (35,40,43,45,47,50,55,60):
        print(f"| {f} | {solve(lambda th: sand_net(c,T,f/100,cg[2],th)):.1f} | {f-tt:.0f} | {f+tt:.0f} |")
    empty=mass(c["items"],drop_fuel=1.0)
    print(f"\n燃料を使い切ったときの前の割合: {100*(empty[1][0]+L/2)/L:.1f} %（満タン {100*(cg[0]+L/2)/L:.1f} %）")

# ---------- 検査の宣言 ----------
TARGETS=[("総重量","total_kg",2050,2300),("前の重さの割合","front_pct",43,47),("重心の高さ","cg_z",None,800),
    ("ヨー慣性","yaw_inertia_kgm2",None,3700),("駆動部品の地上高","drive_min_z",330,None),("腹下の地上高","belly_z",330,None),
    ("ホイールベース","wheelbase",3050,3150),("前トレッド","track_front",1700,1790),("後ろトレッド","track_rear",1700,1790),
    ("全長","length",None,4900),("全幅","width",None,2150),("全高","height",None,1750)]
MOTION=dict(steer_deg_front=30,steer_deg_rear=0,bump_mm=150,droop_mm=150)
# 検査の重さの表: (項目キー, 部品名の正規表現)。kg は base_items と同じ値
PARTS={"engine":"Engine_(?!exhaust_pipe|muffler|tailpipe|air_filter|duct).*","exhaust":"Engine_(exhaust_pipe|muffler|tailpipe).*",
 "intake":"Engine_(air_filter|duct).*","gearbox":"Gearbox_.*","transfer":"Transfer_.*","props":"Prop_.*","diff_f":"Diff_front.*","diff_r":"Diff_rear.*",
 "halfshafts":"Halfshaft_.*","susp_f":"Susp_F.*","susp_r":"Susp_R.*","wheels_f":"Wheel_F.*","wheels_r":"Wheel_R.*","rack":"Rack_.*",
 "cooling":"Cool_.*","tank":"Tank_fuel.*","water":"Tank_water.*","tools":"Tool_.*","battery":"Battery.*",
 "frame_f":"Chassis_front.*","frame_m":"Chassis_mid.*","frame_r":"Chassis_rear.*","skid":"Chassis_skid.*","cage":"Cage_.*",
 "body_f":"(Body_nose|Body_front|Hood_|Fender_F).*","body_m":"(Body_cab|Body_roof|Door_panel).*","body_r":"(Body_rear|Trunk_|Fender_R).*",
 "glass":"Glass_.*","spare_nose":"Spare_nose_.*","spare_hump":"Spare_hump_.*","seats":"(Seat_|Harness_).*",
 "dash":"(Dash_|Meter_|Display_|Steering_|Pedal_|Shifter_|Handbrake_|Switch_|Vent_|Codriver_).*","safety":"Extinguisher_.*",
 "lights":"(Light_|Aero_).*","trim":"(Trim_|Mirror_|Door_trim|Door_hinge|Livery_).*"}
BASIS={"engine":"2.5L直4ターボ単体約150 kg＋補機","gearbox":"横並びでない6段シーケンシャルの実勢値の目安","transfer":"遊星式の中央差動と減速の箱",
 "diff_f":"板式差動制限つきの最終減速機","diff_r":"前と同じ部品","fuel":f"{FUEL_L} L × 0.74 kg/L","wheels_f":"37インチ級のタイヤ・ホイール・ブレーキで1輪62 kg","wheels_r":"前と同じ",
 "frame_m":"鋼管骨格と床板の見積もり","spare_nose":"予備の車輪1本","spare_hump":"予備の車輪1本"}
def write_json():
    it=base_items(); H=[f"Halfshaft_{w}" for w in ("FL","FR","RL","RR")]
    head=["Engine_block","Engine_bellhousing","Gearbox_case","Transfer_case"]
    paths=[head+["Prop_joint_front_0","Prop_front_1","Prop_joint_front_1","Prop_front_2","Prop_joint_front_2","Diff_front",f"Halfshaft_{w}",f"Wheel_{w}_Hub_bell"] for w in ("FL","FR")]
    paths+=[head+["Prop_joint_rear_0","Prop_rear","Prop_joint_rear_1","Diff_rear",f"Halfshaft_{w}",f"Wheel_{w}_Hub_bell"] for w in ("RL","RR")]
    rows=[]
    for key,(n,kg,x,y,z) in it.items():
        b=BASIS.get(key,"部品の見積もり（engineering.py の重さの表）")
        if key in PARTS: rows.append(dict(item=n,parts=PARTS[key],kg=kg,basis=b))
        else: rows.append(dict(item=n,pos=[x,y,z],kg=kg,basis=b))
    E=dict(driven_wheels=["FL","FR","RL","RR"],power_paths=paths,half_shafts=H,prop_shafts=["Prop_front_1","Prop_front_2","Prop_rear"],
        max_half_shaft_deg=12,max_prop_shaft_deg=5,mass=rows,
        targets=[dict({"name":n,"key":k},**({} if lo is None else {"min":lo}),**({} if hi is None else {"max":hi})) for n,k,lo,hi in TARGETS],
        wheel_motion=MOTION)
    p=pathlib.Path(__file__).with_name("engineering.json"); json.dump(E,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=1); print("->",p.name,len(rows),"項目",sum(r["kg"] for r in rows),"kg")

if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:]==["json"]: write_json()
    else: report()
