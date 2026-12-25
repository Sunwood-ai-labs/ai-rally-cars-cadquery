"""外板: 殻を作り、輪郭の角柱で切り分ける。継ぎ目は4mm"""
from base import *
GAP=4
def shell(): return lower().cut(lower(14.,None,NOSE-14))
def cshell(): return cabin().cut(cabin(28,z0=780))
def pr(pts,g=0,y0=300,y1=1100,fil=0):
    w=W("XZ",origin=(0,y1,0)).polyline(pts).close()
    if g: w=w.offset2D(g,"intersection")
    s=w.extrude(y1-y0); return (s.edges("|Y").fillet(fil) if fil else s).val()
def px(pts,x0,x1,g=0,fil=0):
    """YZの輪郭をX方向へ"""
    w=W("YZ",origin=(min(x0,x1),0,0)).polyline(pts).close()
    if g: w=w.offset2D(g,"intersection")
    s=w.extrude(abs(x1-x0)); return (s.edges("|X").fillet(fil) if fil else s).val()
def pz(pts,z0=500,z1=1000,g=0,fil=0):
    w=W("XY",origin=(0,0,z0)).polyline(pts).close()
    if g: w=w.offset2D(g,"intersection")
    s=w.extrude(z1-z0); return (s.edges("|Z").fillet(fil) if fil else s).val()
sym=lambda p:p+[(a,-b) for a,b in p[::-1]]            # (x,+y)の列を左右対称の輪郭に
symy=lambda p:p+[(-a,b) for a,b in p[::-1]]
DOOR=[(338,338),(330,868),(272,882),(-28,Zc(1238)),(-742,Zc(1246)),(-742,338)]
WIN_D=[(228,890),(-40,Zc(1206)),(-692,Zc(1212)),(-692,890)]
WIN_Q=[(-800,892),(-800,Zc(1210)),(-1368,Zc(1182)),(-1628,914)]
WIN_F=symy([(690,884),(566,Zc(1222))]); WIN_R=symy([(540,918),(432,Zc(1140))])
GATE=symy([(574,560),(592,905),(476,Zc(1172))])
BANDT=symy([(700,592),(722,770)])       # 尾のくぼみ
TVENT=[(196,394),(366,397),(356,448),(206,448)]    # 尾の下の熱の出口
HVENT=[(1572,-168),(1572,168),(1372,186),(1372,-186)]        # ラジエーターの熱の出口（ボンネット）
VENTF=[(868,470),(842,640),(786,640),(812,470)]   # 前フェンダー後ろの熱の出口
HOOD=sym([(560,590),(1120,600),(1755,420)]); BAND=sym([(560,330),(1755,215)])
B0=lambda z0,z1:box(-2200,-1400,-1000,1000,z0,z1)
def solids(s,keep=3e3):
    """小さな切れ端を除く"""
    v=[q for q in s.Solids() if q.Volume()>keep]; return v[0] if len(v)==1 else comp(*v)
def build(add):
    lo,ca=shell(),cshell()
    for x in (XF,XR):
        for q in wheel_well(x,452 if x>0 else 596): lo=lo.cut(q,mir(q))
    q=box(XF-374,XF+374,436,640,60,300); lo=lo.cut(q,mir(q))      # 伸びきって42度切ったタイヤの内側の端が通る所。外の縁の形は変えない
    lo=lo.cut(box(-1760,-985,-430,430,100,480))        # 変速機と排気の下は開ける
    lo=lo.cut(cq.Solid.makeLoft([plan(z,34) for z in (780,860,1000)],False))
    from ext import NOSE_CUT,corner_cut
    k=corner_cut(62); lo=lo.cut(NOSE_CUT()).cut(k).cut(mir(k))
    lo=lo.cut(px(BANDT,-2100,-1500,fil=34)).cut(px([(-142,250),(142,250),(118,424),(-118,424)],-2100,-1690,fil=22)).cut(px(TVENT,-2100,-1690,fil=12),mir(px(TVENT,-2100,-1690,fil=12))); vent=pz(HVENT,fil=14)
    for s in (1,-1): lo=lo.cut(pr(VENTF,fil=12) if s>0 else mir(pr(VENTF,fil=12)))
    # 外板の色分け: 下まわりは黒
    skirt=pr([(-2100,490),(-1735,490),(-1640,336),(-900,318),(900,318),(1700,372),(2100,372),(2100,0),(-2100,0)],y0=-1100)
    hood=pz(HOOD,fil=30); hoodg=pz(HOOD,g=GAP,fil=30); band=pz(BAND); cowl=box(430,560-GAP,-590,590,700,1000)
    h=lo.intersect(hood); add("Hood_side","hood",17,RED,solids(h.cut(band))); add("Hood_night_band","hood",17,BLK,solids(h.intersect(band).cut(vent)),"rubber")
    lo=lo.cut(hoodg); add("Cowl","body",13,BLK,solids(lo.intersect(cowl)),"rubber"); lo=lo.cut(cowl)
    gate,gateg=px(GATE,-2100,-1540,fil=30),px(GATE,-2100,-1540,g=GAP,fil=30)
    wf,wr=px(WIN_F,-60,800,fil=35),px(WIN_R,-2100,-1540,fil=35)
    add("Gate_lower","trunk",17,RED,solids(lo.intersect(gate))); add("Gate_frame","trunk",17,BLK,solids(ca.intersect(gate).cut(wr))); lo=lo.cut(gateg); ca=ca.cut(gateg).cut(wf)
    # 後ろの扉の水よけのゴム。継ぎ目の奥で受け、荷室に水と土ぼこりを入れない
    ring=px(GATE,-2100,-1540,g=GAP+10,fil=30).cut(px(GATE,-2100,-1540,g=-10,fil=30)).intersect(B0(500,Zc(900))); bt=px(BANDT,-2100,-1500,g=-1,fil=30)
    add("Gate_seal","body",17,BLK,solids(ring.intersect(lower(14.5)).cut(lower(20.)).cut(px(BANDT,-2100,-1500,g=1,fil=34)).fuse(ring.intersect(bt).intersect(tailsolid(46.5)).cut(tailsolid(52))),200),"rubber")
    pane=cabin(7).cut(cabin(12,z0=780))
    add("Windshield","glass",16,"#a9c0c4",solids(pane.intersect(wf)),"glass"); add("Gate_glass","trunk",17,"#a9c0c4",solids(pane.intersect(wr)),"glass")
    for s,t in ((1,"L"),(-1,"R")):
        m=m0=(lambda q:q) if s>0 else mir
        # ドアの水よけのゴム。継ぎ目の奥で受ける（窓より下。上は窓枠が受ける）
        dr=pr(DOOR,g=GAP+10).cut(pr(DOOR,g=-10)).intersect(box(-900,500,690,1200,0,862)).intersect(lower(14.5)).cut(lower(20.)); add(f"Door_seal_{t}","body",17,BLK,m0(solids(dr,200)),"rubber")
        d,dg,wd,wq=m(pr(DOOR,fil=0)),m(pr(DOOR,g=GAP)),m(pr(WIN_D,fil=22)),m(pr(WIN_Q,fil=35))
        add(f"Door_skin_{t}",f"door_{t}",15,RED,solids(lo.intersect(d))); add(f"Door_frame_{t}",f"door_{t}",15,BLK,solids(ca.intersect(d).cut(wd))); add(f"Door_glass_{t}",f"door_{t}",15,"#a9c0c4",solids(pane.intersect(wd)),"glass")
        add(f"Quarter_glass_{t}","glass",16,"#a9c0c4",solids(pane.intersect(wq)),"glass"); lo=lo.cut(dg); ca=ca.cut(dg).cut(wq)
    # 実車の板割りに合わせて分ける。ノーズと前フェンダーの間だけ3mmの継ぎ目を見せる
    sk,sh=lo.intersect(skirt),lo.cut(skirt); B=lambda x0,x1,y0=-1200,y1=1200,z0=0,z1=1500:box(x0,x1,y0,y1,z0,z1)
    add("Body_skirt_front","body",13,BLK,solids(sk.intersect(B(900,2100))),"plastic"); add("Body_skirt_rear","body",13,BLK,solids(sk.intersect(B(-2100,-900))),"plastic"); add("Body_skirt_floor","body",13,BLK,solids(sk.intersect(B(-899.5,899.5))),"plastic")
    add("Body_nose","body",14,RED,solids(sh.intersect(B(1662,2100)))); tail=B(-2100,-1700,-640,640,0,560); add("Body_tail_panel","body",14,RED,solids(sh.intersect(tail))); sh=sh.cut(tail)
    for y0,y1,t in ((0,1200,"L"),(-1200,0,"R")):
        add("Fender_front_"+t,"body",13,RED,solids(sh.intersect(B(-200,1659,y0,y1)))); add("Body_quarter_"+t,"body",13,RED,solids(sh.intersect(B(-2100,-200,y0,y1))))
    top=pr([(700,Zc(1290)),(20,Zc(1244)),(-742,Zc(1252)),(-1100,Zc(1236)),(-1500,Zc(1192)),(-2100,Zc(1090)),(-2100,1600),(700,1600)],y0=-1100)
    add("Roof_skin","roof",14,RED,solids(ca.intersect(top))); add("Pillars","roof",14,BLK,solids(ca.cut(top)))
