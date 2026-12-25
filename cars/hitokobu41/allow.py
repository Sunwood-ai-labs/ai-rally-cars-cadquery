"""総当たりで残してよい接触の一覧。(部品A, 部品B, 接合の種類, 理由)。
名前は正規表現の全体一致。{0} は A の括弧に対応する。

体積の上限は測った値に合わせず、2本の管の半径 a≤b と中心線の交わる角度 θ から計算する（joint_cap）。
  両方とも通り抜ける（X 字）: V = (4/sinθ)∫[-a,a] √((a²−y²)(b²−y²)) dy      … a=b なら 16a³/(3 sinθ)
  片方が相手の軸で止まる（T 字・角）: その半分                              … a≪b なら πa²b/sinθ
  角度が10度より小さい（突き合わせ）: πa²(a+b)                               … 短い差し込みの分だけ
  端どうしが集まる角（端の距離が太い方の半径未満）: 切り口が斜めに出るので、交差の半分まで
  折れ点の継ぎ目が相手に届くときは、外側のくさび (2/3)r³φ を足す（φ は折れ角）
部品に管が何本もあるときは、近い組の和（和の体積の上限）。上限を超えた組は violations に出る。
式の値と比べるときは、体積の数値誤差 0.5 % だけを見込む。
管でない部品（板・箱）との接触は、式が無いので理由と固定の上限を5番目に書く。"""
import re,math
W="溶接"; B="ボルト止め"
NUM=0.005      # 体積の数値誤差の分だけ
ALLOW=[
# ---- ロールケージの節点 ----
(r"Cage_a_pillar_([LR])", r"Cage_(door_bar_high|door_bar_low)_{0}", W, "ドアの横棒の端を A ピラーに突き合わせて溶接"),
(r"Cage_a_pillar_([LR])", r"Cage_roof_rail_{0}", W, "A ピラー上端と屋根の縦管の節点"),
(r"Cage_a_pillar_[LR]", r"Cage_front_crossbar|Cage_roof_diagonal", W, "A ピラー上端の屋根の節点"),
(r"Cage_a_pillar_[LR]", r"Cage_dash_bar", W, "ダッシュの横管の端を A ピラーに溶接"),
(r"Cage_door_bar_high_([LR])", r"Cage_door_bar_low_{0}", W, "ドアの X 字の筋交いの交点"),
(r"Cage_door_bar_(high|low)_[LR]", r"Cage_main_hoop", W, "ドアの横棒の後ろ端を主輪に溶接"),
(r"Cage_front_crossbar", r"Cage_roof_rail_[LR]|Cage_roof_diagonal", W, "屋根の前の横管の節点"),
(r"Cage_roof_diagonal", r"Cage_roof_rail_[LR]|Cage_rear_stay_L|Cage_hoop_diagonal", W, "屋根の斜めの管の節点"),
(r"Cage_hoop_diagonal", r"Cage_rear_stay_[LR]|Cage_roof_rail_L", W, "主輪の斜めの管の上端の節点"),
(r"Cage_harness_bar", r"Cage_main_hoop|Cage_hoop_diagonal", W, "ベルトの横管を主輪と斜めの管に溶接"),
(r"Cage_rear_stay_([LR])", r"Cage_roof_rail_{0}", W, "後ろの支柱の上端の節点"),
# ---- ケージの足と、予備タイヤの受け ----
(r"Cage_a_pillar_([LR])", r"Chassis_(mid_rail|front_rail)_{0}|Chassis_mid_cross3_{0}", W, "A ピラーの足を骨格の管に溶接"),
(r"Cage_main_hoop", r"Chassis_(mid_rail|mid_sill)_[LR]", W, "主輪の足を中央の骨格に溶接"),
(r"Cage_rear_stay_([LR])", r"Chassis_rear_rail_{0}", W, "後ろの支柱の足を後ろの骨格レールに溶接"),
(r"Cage_rear_stay_[LR]", r"Trim_spare_hump_bar_(front|rear)", W, "予備タイヤの受けの横管の端を後ろの支柱に溶接"),
(r"Trim_spare_hump_bar_(front|rear)", r"Trim_spare_hump_spine", W, "予備タイヤの受けの縦管と横管の節点"),
# ---- 骨格の管の節点 ----
(r"Chassis_front_rail_([LR])", r"Chassis_front_pickup_{0}", W, "腕の付け根の支柱を前の骨格レールに溶接"),
(r"Chassis_front_rail_([LR])", r"Chassis_front_tower_{0}", W, "ダンパー塔の柱の足を前の骨格レールに溶接"),
(r"Chassis_front_rail_[LR]", r"Chassis_front_crossmember_(cab|nose)", W, "前の横管の節点"),
(r"Chassis_front_rail_([LR])", r"Chassis_mid_(rail|cross3)_{0}", W, "前の骨格レールと中央の骨格の継ぎ目"),
(r"Chassis_front_rail_[LR]", r"Trim_spare_nose_cradle", W, "鼻の予備タイヤの受け台を前の骨格レールに溶接"),
(r"Chassis_rear_rail_([LR])", r"Chassis_rear_pickup_{0}", W, "腕の付け根の支柱を後ろの骨格レールに溶接"),
(r"Chassis_rear_rail_([LR])", r"Chassis_rear_tower_{0}", W, "ダンパー塔の柱の足を後ろの骨格レールに溶接"),
(r"Chassis_rear_rail_[LR]", r"Chassis_rear_crossmember_(mid|tail)", W, "後ろの横管の節点"),
(r"Chassis_(front|rear)_pickup_([LR])", r"Chassis_{0}_tower_{1}", W, "塔の柱の足と付け根の支柱の節点"),
(r"Chassis_mid_rail_([LR])", r"Chassis_mid_(cross\d|outrigger\d)_{0}", W, "中央の横管と張り出しを中央レールに溶接"),
(r"Chassis_mid_sill_([LR])", r"Chassis_mid_outrigger[23]_{0}", W, "張り出しの先に敷居の管を溶接"),
(r"Cage_main_hoop", r"Chassis_mid_outrigger1_[LR]", W, "主輪の足の斜めの補強を足に溶接"),
(r"Cage_hoop_diagonal", r"Cage_main_hoop", W, "斜めの管の両端を主輪の右足と左上の角に溶接"),
(r"Cage_main_hoop", r"Cage_(roof_rail_[LR]|rear_stay_[LR]|roof_diagonal)", W, "主輪の上の角に屋根の管と後ろの支柱を溶接"),
(r"Chassis_front_crossmember_nose", r"Chassis_skid_hanger_f_[LR]", W, "保護板の吊り金具を鼻の横管に溶接"),
(r"Chassis_rear_crossmember_tail", r"Chassis_skid_hanger_r_[LR]", W, "保護板の吊り金具を後端の横管に溶接"),
(r"Chassis_front_battery_tray", r"Chassis_front_rail_[LR]", W, "蓄電池の台の吊り管を前の骨格レールに溶接"),
# ---- 外装の取り付け ----
(r"Aero_front_bumper", r"Chassis_front_rail_[LR]|Chassis_front_crossmember_nose", B, "前バンパーの支柱を骨格の先端に止める"),
(r"Aero_rear_bumper", r"Chassis_rear_rail_[LR]|Chassis_rear_crossmember_tail", B, "後ろバンパーの支柱を骨格の後端に止める"),
(r"Aero_(front|rear)_bumper", r"Trim_tow_hook_{0}_[LR]", W, "けん引の輪をバンパーに溶接"),
(r"Aero_mudflap_R_stay_([LR])", r"Chassis_rear_rail_{0}", W, "後ろの泥よけの管を後ろの骨格に溶接"),
(r"Cool_radiator_stay_([LR])", r"Chassis_rear_rail_{0}", W, "水冷器の支柱を後ろの骨格に溶接"),
(r"Fender_F_stay_([LR])", r"Chassis_front_tower_{0}", B, "前の泥よけの支柱をダンパー塔に止める"),
]

def _v(p): return (float(p[0]),float(p[1]),float(p[2]))
def _sub(a,b): return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def _dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def _len(a): return math.sqrt(_dot(a,a))
def _clamp(x,lo=0.,hi=1.): return max(lo,min(hi,x))
def _volume(ra,rb,sin,lo,hi):
    """半径 ra の管のうち、軸方向の範囲 lo〜hi（相手の軸との交点が0）が、半径 rb の相手に入る体積"""
    m=min(ra,rb); n=4000; h=2*m/n; out=0.
    for i in range(n):
        y=-m+h*(i+.5); w=math.sqrt(max(0.,rb*rb-y*y))/sin
        out+=2*math.sqrt(max(0.,ra*ra-y*y))*max(0.,min(hi,w)-max(lo,-w))*h
    return out
def _lines(p,u,q,v):
    """2直線の最も近い点の、始点からの距離（u, v は単位ベクトル）"""
    w=_sub(p,q); c=_dot(u,v); d=_dot(u,w); e=_dot(v,w); den=1-c*c
    s=(c*e-d)/den; t=(e-c*d)/den
    return s,t
def _point_segment(x,p,q):
    u=_sub(q,p); t=_clamp(_dot(_sub(x,p),u)/_dot(u,u)); return _len(_sub(x,(p[0]+u[0]*t,p[1]+u[1]*t,p[2]+u[2]*t)))
def _segment_gap(p,u,L,q,v,M):
    """線分どうしの最短距離（端と相手、内側どうしの小さい方）"""
    pe=(p[0]+u[0]*L,p[1]+u[1]*L,p[2]+u[2]*L); qe=(q[0]+v[0]*M,q[1]+v[1]*M,q[2]+v[2]*M)
    d=min(_point_segment(p,q,qe),_point_segment(pe,q,qe),_point_segment(q,p,pe),_point_segment(qe,p,pe))
    if 1-_dot(u,v)**2>1e-6:
        s,t=_lines(p,u,q,v)
        if 0<=s<=L and 0<=t<=M: d=min(d,_len(_sub((p[0]+u[0]*s,p[1]+u[1]*s,p[2]+u[2]*s),(q[0]+v[0]*t,q[1]+v[1]*t,q[2]+v[2]*t))))
    return d
def _pair(a0,a1,ra,b0,b1,rb):
    u=_sub(a1,a0); v=_sub(b1,b0); L=_len(u); M=_len(v)
    u=(u[0]/L,u[1]/L,u[2]/L); v=(v[0]/M,v[1]/M,v[2]/M)
    if _segment_gap(a0,u,L,b0,v,M)>=ra+rb: return 0.
    sin=math.sqrt(max(0.,1-_dot(u,v)**2)); small=min(ra,rb)
    if sin<math.sin(math.radians(10)): return math.pi*small*small*(ra+rb)
    s,t=_lines(a0,u,b0,v)
    cap=min(_volume(ra,rb,sin,-s,L-s),_volume(rb,ra,sin,-t,M-t))      # それぞれの管の端で切れる分を引く
    ends=((a0,a1),(b0,b1))
    if any(_len(_sub(p,q))<max(ra,rb) for p in ends[0] for q in ends[1]):   # 端どうしが集まる角: 斜めの切り口が出る分、交差の半分まで
        cap=max(cap,_volume(ra,rb,sin,-1e9,1e9)/2)
    return cap
def _wedges(A,B):
    out=0.
    for i,(a0,a1,r) in enumerate(A):
        for b0,b1,r2 in A[i+1:]:
            for n,o in ((a0,a1),(a1,a0)):
                for m,o2 in ((b0,b1),(b1,b0)):
                    if _len(_sub(n,m))>.5: continue
                    x=_sub(n,o); y=_sub(o2,n); phi=math.acos(_clamp(_dot(x,y)/_len(x)/_len(y),-1,1))
                    if any(_point_segment(n,p,q)<r+rr for p,q,rr in B): out+=2/3*r**3*phi
    return out
def joint_cap(A,B):
    """A, B = 部品を作る管の一覧 [(始点, 終点, 半径)]"""
    return sum(_pair(_v(a0),_v(a1),ra,_v(b0),_v(b1),rb) for a0,a1,ra in A for b0,b1,rb in B)+_wedges(A,B)+_wedges(B,A)

def classify(a,b,v,reg):
    """(許可できるか, 理由, 上限)。一覧に無い組は (False, None, None)"""
    for x,y in((a,b),(b,a)):
        for pa,pb,joint,reason,*fixed in ALLOW:
            m=re.fullmatch(pa,x)
            if not m or not re.fullmatch(pb.format(*m.groups()) if m.groups() else pb,y): continue
            if fixed: cap=fixed[0]; how="固定"
            else: cap=joint_cap(reg.get(a,[]),reg.get(b,[])); how="管の式"
            return v<=cap*(1+NUM), f"{joint}: {reason}（上限 {cap:.0f}、{how}）", round(cap)
    return False,None,None
