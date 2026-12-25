"""内装: ダッシュ、計器、操作系、座席、ハーネス、コドライバー用品、荷室"""
from base import *
from chassis import FL,DECK,HX
CDROP=20; DY=-360; CY=360               # 右席=ドライバー、左席=コドライバー
BL="#2a282c"; CH="#413d42"; CREAM="#efe6cf"; CLOTH="#8a1526"; CLOTH2="#5e101d"; AMB="#ffb347"
def pl(o,n): return cq.Plane(origin=o,xDir=(0,-1,0),normal=n)      # 後ろを向いた面。x=右、y=上
def on(p,s): return s.moved(p.location) if isinstance(s,cq.Shape) else s
def gauge(add,name,p,r,frac,red=True):
    """文字盤。frac=針の位置 0..1"""
    w=lambda:W(p)
    add(f"Meter_{name}_bezel","dash",8,GOLD,w().circle(r+5).circle(r-1).extrude(9),"metal"); add(f"Meter_{name}_face","dash",8,"#141316",w().circle(r-1).extrude(3),"plastic")
    t=[]
    for i in range(11):
        a=225-27*i; L=r*.22 if i%2==0 else r*.13
        t.append(W(p).transformed(rotate=(0,0,a)).center(r*.88-L/2,0).rect(L,r*.045).extrude(4).val())
    add(f"Meter_{name}_scale","dash",8,CREAM,comp(*t),"light")
    if red: add(f"Meter_{name}_redzone","dash",8,"#ff4a3a",comp(*[W(p).transformed(rotate=(0,0,225-27*i)).center(r*.62,0).rect(r*.07,r*.2).extrude(4).val() for i in (8.6,9.3,10)]),"light")
    add(f"Meter_{name}_needle","dash",8,AMB,W(p).transformed(rotate=(0,0,225-270*frac)).center(r*.33,0).rect(r*.86,r*.06).extrude(6).union(W(p).circle(r*.12).extrude(7)).val(),"light")
def dash(add):
    main=prism_y([(150,640),(98,690),(110,790),(150,818),(418,834),(418,700),(300,640)],-655,655)
    main=W(obj=main).edges("|Y and <X").fillet(12).val().cut(cyl((286,-700,690),(286,700,690),23)).cut(box(290,430,-420,-300,630,700))
    main=main.cut(cabin(-3,fil=0).cut(cabin(34,z0=780,fil=0)))     # 前ガラス下の枠に沿わせて角を落とす
    main=max(main.Solids(),key=lambda q:q.Volume())
    add("Dash_main","dash",8,BL,main,"plastic")
    add("Dash_knee_pad","dash",8,CLOTH,comp(prism_y([(92,694),(145,642),(136,634),(84,688)],-650,-112),prism_y([(92,694),(145,642),(136,634),(84,688)],112,650)),"fabric")
    add("Dash_center_stack","dash",8,CH,prism_y([(100,688),(160,688),(70,430),(-22,430)],-104,104),"plastic")
    add("Dash_night_strip","dash",8,GOLD,prism_y([(98.5,704),(94.5,704),(95.8,712),(99.8,712)],106,650),"metal")
    # 計器のひさし: 計器面より90mm手前まで伸びる
    v=W("YZ",origin=(42,DY,0)).moveTo(0,866).rect(392,132).extrude(200).edges("|X and >Z").fillet(46); v=v.cut(W("YZ",origin=(40,DY,0)).moveTo(0,865).rect(374,116).extrude(92).edges("|X and >Z").fillet(38))
    v=v.cut(W().box(400,500,60).translate((342,DY,790)))
    add("Dash_visor","dash",8,"#1d1c1f",v,"rubber")
    n=(-1,0,.0); X=130
    gauge(add,"rpm",pl((X,DY,858),n),45,.62); gauge(add,"water",pl((X,DY+112,858),n),34,.55); gauge(add,"oil",pl((X,DY-112,858),n),34,.35)
    add("Meter_shift_lights","dash",8,AMB,comp(*[W(pl((X,DY-30+i*15,801),n)).circle(4).extrude(5).val() for i in range(5)]),"light")
    # コドライバー側の画面と、中央の小画面
    p=pl((101,CY,752),(-.986,0,.164)); add("Display_codriver_case","electronics",8,BL,W(p).rect(196,70).extrude(16),"plastic")
    q=pl((101-16*.986,CY,752+16*.164),(-.986,0,.164)); add("Display_codriver_screen","electronics",8,"#33260f",W(q).rect(180,56).extrude(1.5),"gloss")
    r=pl((101-17.5*.986,CY,752+17.5*.164),(-.986,0,.164)); add("Display_codriver_digits","electronics",8,AMB,W(r).transformed(offset=(-46,7,0)).text("08.6",32,1.2,font="Arial",kind="bold").union(W(r).transformed(offset=(44,9,0)).text("12:46",20,1.2,font="Arial",kind="bold")).union(W(r).center(0,-19).rect(160,4).extrude(1.2)),"light")
N=(-.9,0,.436)
def stack(u,v): return (39+.436*v-.9*1.5+1.0,-u,559+.9*v+.7)         # 中央パネル面上の点（u=右、v=上）
def controls(add):
    a=V(math.cos(math.radians(20)),0,-math.sin(math.radians(20))); c=V(-165,DY,724); n=(-a.x,0,-a.z)
    P=pl(c.toTuple(),n); w=lambda d=0:W(pl((c-a*d).toTuple(),n))
    ang=math.asin(122/165); e0,e1=(165*math.cos(ang),-122),(-165*math.cos(ang),-122)
    path=w().moveTo(*e0).threePointArc((0,165),e1).close().wire()
    prof=cq.Workplane(cq.Plane(origin=P.toWorldCoords((0,165,0)).toTuple(),xDir=n,normal=(0,1,0))).circle(14.5)
    add("Steering_rim","controls",9,"#232125",prof.sweep(cq.Workplane(obj=w().moveTo(0,165).threePointArc((165*math.cos(-ang/3),165*math.sin(-ang/3)),e0).lineTo(*e1).threePointArc((-165*math.cos(-ang/3),165*math.sin(-ang/3)),(0,165)).wire().val()),transition="round"),"fabric")
    mk=[]
    m=cq.Solid.makeTorus(165,15.6,V(0,0,0),V(0,0,1)).intersect(box(-14,14,100,200,-30,30)).moved(P.location); add("Steering_top_mark","controls",9,GOLD,m,"metal")
    sp=w(-3).polyline([(-158,16),(-40,26),(40,26),(158,16),(158,-10),(44,-22),(24,-118),(-24,-118),(-44,-22),(-158,-10)]).close().extrude(6).cut(w(-5).pushPoints([(95,2),(-95,2),(118,3),(-118,3),(72,1),(-72,1)]).circle(7).extrude(12)).cut(w(-5).pushPoints([(0,-60),(0,-85)]).circle(9).extrude(12))
    add("Steering_spokes","controls",9,"#8f8b86",sp,"metal"); add("Steering_hub","controls",9,BL,w(2).circle(36).extrude(26).faces("<X").edges().fillet(6),"plastic"); add("Steering_hub_ring","controls",9,GOLD,w(3).circle(41).circle(36.5).extrude(8),"metal")
    add("Steering_column","controls",9,"#5d5b61",fuse(cyl((c+a*4).toTuple(),(c+a*560).toTuple(),16),cyl((c+a*6).toTuple(),(c+a*50).toTuple(),30)),"metal")
    add("Steering_column_shroud","controls",9,CH,cone((c+a*70).toTuple(),(c+a*250).toTuple(),36,44),"plastic")
    add("Steering_wheel_Switch_pods","controls",9,CH,comp(*[w(4).center(s*62,4).rect(22,30).extrude(9).val() for s in (1,-1)]),"plastic"); add("Steering_wheel_Switch_buttons","controls",9,AMB,comp(*[w(13).center(s*62,4+k*8).circle(5).extrude(4).val() for s in (1,-1) for k in (1,-1)]),"plastic")
    e=(c+a*560); g1=(600,-290,468); g2=(1230,-196,338); g3=(1396,-160,318)
    add("Steering_intermediate_shaft","controls",9,"#8f8b86",comp(*[tube([p,q],10) for p,q in ((e.toTuple(),g1),(g1,g2),(g2,g3))],*[cq.Solid.makeSphere(17,V(0,0,0),V(0,0,1),-90,90,360).translate(V(*p)) for p in (e.toTuple(),g1,g2)]),"metal")
    s=(c+a*110); add("Steering_stalk_dip","controls",9,GOLD,fuse(tube([(s.x,DY-30,s.z),(s.x-12,DY-120,s.z+22),(s.x-24,DY-150,s.z+26)],5,20),cyl((s.x-24,DY-150,s.z+26),(s.x-30,DY-172,s.z+28),8)),"metal")
    for y,nm,wd,h in ((-280,"clutch",56,66),(-392,"brake",62,60),(-478,"throttle",44,120)):
        pn=pl((335,y,345),(-.94,0,.34)); pad=W(pn).rect(wd,h).extrude(7).edges("|X or >Z or <Z").fillet(2).cut(W(pn).transformed(offset=(0,0,5)).pushPoints([((i-1)*wd*.28,(j-1)*h*.28) for i in range(3) for j in range(3)]).circle(4).extrude(5))
        add("Pedal_"+nm,"controls",9,GOLD if nm=="brake" else "#b3b0ab",pad,"metal"); add(f"Pedal_{nm}_arm","controls",9,"#5d5b61",tube([(340,y,345),(385,y,440),(420,y,590)],9,60),"metal")
    add("Pedal_box","controls",9,CH,fuse(cyl((420,-250,590),(420,-510,590),13),box(405,590,-300,-270,572,608),box(405,590,-505,-478,572,608)),"metal")
    # 手で探す物は金。変速レバーとサイドブレーキの握りを同じ高さにそろえる
    add("Shifter_base","controls",9,CH,box(-150,-20,-76,30,428,450,10,"|Z"),"plastic"); add("Shifter_boot","controls",9,BL,cone((-85,-30,449),(-96,-48,505),40,14),"rubber")
    add("Shifter_lever","controls",9,"#8f8b86",tube([(-85,-30,455),(-100,-55,540),(-140,-122,690)],8,60),"metal"); add("Shifter_knob","controls",9,GOLD,cq.Solid.makeSphere(26,V(0,0,0),V(0,0,1),-90,90,360).translate(V(-146,-130,712)),"metal")
    add("Shifter_linkage","controls",9,"#8f8b86",comp(tube([(-85,-30,452),(-85,-30,392),(-120,0,386),(-1034,0,386)],8,14),*[box(x-9,x+9,-15,15,376,420) for x in (-300,-640)]),"metal")     # 後ろの変速機まで、軸の上を通す操作棒
    add("Handbrake_base","controls",9,CH,fuse(box(-330,-210,-70,-10,428,446),box(-300,-240,-62,-50,440,500),cyl((-330,-40,470),(-230,-40,470),15)),"metal"); add("Handbrake_lever","controls",9,"#8f8b86",tube([(-262,-66,470),(-262,-80,540),(-270,-122,620)],9,50),"metal"); add("Handbrake_grip","controls",9,GOLD,cyl((-268,-118,606),(-277,-138,728),16),"metal")
    # 中央のスイッチ盤
    W0=lambda u,v,d=0:W(pl(tuple(np.array(stack(u,v))+np.array(N)*d),N))
    add("Switch_panel","electronics",9,"#8a857e",W0(0,30).rect(190,176).extrude(3),"metal")
    names=["lamp_basket","lamp_corner","lamp_fog","wiper","defrost","shutter","fan","pump_a","pump_b","horn","map_light","radio"]
    for i,k in enumerate(names):
        u=-66+(i%4)*44; v=54-(i//4)*36; add("Switch_"+k,"electronics",9,CREAM if i>2 else AMB,fuse(W0(u,v,3).circle(8).extrude(4).val(),W0(u,v+3,3).circle(3.4).extrude(20).val(),W0(u,v-13,3).rect(20,4).extrude(1.2).val()),"plastic")
    add("Switch_main_power","electronics",9,GOLD,fuse(W0(-50,88,0).circle(19).extrude(7).val(),W0(-50,88,7).rect(9,34).extrude(16).val()),"metal"); add("Switch_start","electronics",9,RED,W0(20,88,8).circle(14).extrude(8),"gloss"); add("Switch_start_ring","electronics",9,GOLD,W0(20,88,0).circle(20).circle(15).extrude(10),"metal"); add("Switch_start_stem","electronics",9,BL,W0(20,88,0).circle(14.5).extrude(8),"plastic")
# ---- 座席 ----
SP=np.array([(-225,392),(-330,352),(-450,318),(-560,303),(-645,330),(-690,420),(-716,560),(-738,700),(-755,830),(-764,930),(-770,1010),(-772,1090)],float)-np.array([0,40.])
SH=[60,84,104,122,135,140,128,150,150,78,120,96]; SB=[232,240,246,248,246,238,240,262,262,168,168,140]
def seatsec(i,kind,f=0.):
    """通り道に沿った断面。i=実数の位置"""
    k=np.arange(len(SP)); g=lambda a:float(PC(k,a)(i)); P=np.array([g(SP[:,0]),g(SP[:,1])]); d=np.array([PC(k,SP[:,0]).derivative()(i),PC(k,SP[:,1]).derivative()(i)]); d/=np.linalg.norm(d); n=np.array([d[1],-d[0]])   # nは人の側
    if n[1]<0 and i<3: n=-n
    B,H=g(SB),g(SH); t=13
    if kind=="shell": q=[(-B,H),(-B+4,H*.45),(-B+38,0),(B-38,0),(B-4,H*.45),(B,H),(B-t,H),(B-4-t,H*.45+3),(B-44-t*.3,t),(-B+44+t*.3,t),(-B+4+t,H*.45+3),(-B+t,H)]
    elif kind=="pad": q=[(-B+52,t+1),(B-52,t+1),(B-62,t+34-f),(0,t+40-f),(-B+62,t+34-f)]
    else: q=[(B-t-1,H*.96),(B-5-t,H*.45+3),(B-50,t+1),(B-60,t+30),(B-t-30,H*.5+10),(B-t-22,H*.96)]
    return [V(P[0]+n[0]*b,a,P[1]+n[1]*b) for a,b in q]
def seat(add):
    lof=lambda kind,ii,f=0:cq.Solid.makeLoft([cq.Wire.makePolygon(seatsec(i,kind,f),close=True) for i in ii],False)
    sh=lof("shell",np.linspace(0,11,37)); 
    for s in (1,-1): sh=sh.cut(box(-830,-700,s*52,s*128,788,832,8,"|X"))
    r=lambda a,b,n=8:np.linspace(a,b,n)
    pads={"cushion_front":("pad",r(.15,1.75)),"cushion_rear":("pad",r(1.85,3.6)),"lumbar":("pad",r(4.9,5.95)),"back":("pad",r(6.05,7.3)),"shoulder":("pad",r(7.4,7.85)),"head":("pad",r(9.5,10.9))}
    for t,y in (("R",DY),("L",CY)):
        mv=lambda s:s.translate(V(0,y,0 if t=="R" else -CDROP)); add(f"Seat_{t}_shell","seat",10,"#2b2a2e",mv(sh),"carbon")
        for k,(kd,ii) in pads.items(): add(f"Seat_{t}_{k}","seat",10,CLOTH if k!="lumbar" else CLOTH2,mv(lof(kd,ii)),"fabric")
        for k,a,b in (("thigh",.2,3.9),("side",4.6,8.6),("headwing",9.7,10.9)):
            q=lof("bol",r(a,b,13)); add(f"Seat_{t}_bolster_{k}","seat",10,CLOTH2 if k!="side" else CLOTH,mv(comp(q,mir(q))),"fabric")
        pp=tube([seatsec(i,"shell")[5].toTuple() for i in r(.05,8.7,22)],5,200); add(f"Seat_{t}_edge_piping","seat",10,GOLD,mv(comp(pp,mir(pp))),"fabric")
        if t=="R": add("Seat_R_mount","seat",10,CH,mv(comp(*[fuse(box(-640,-240,s*196,s*204,FL+20,290),box(-680,-220,s*180,s*220,FL,FL+22)) for s in (1,-1)])),"metal")
        else:       # 左席は前後に動かさない。滑り台をなくし、横の板でじかに床へ留めて低くする
            add("Seat_L_mount","seat",10,CH,comp(*[fuse(box(-640,-300,*sorted((y+s*247,y+s*252)),FL,322),box(-650,-290,*sorted((y+s*226,y+s*252)),FL,FL+5),*[cyl((x,y+s*238,303),(x,y+s*257,303),9) for x in (-600,-340)]) for s in (1,-1)]),"metal")
def harness(add):
    for t,y in (("R",DY),("L",CY)):
        dz=0 if t=="R" else CDROP; o=lambda q:[(a,y+b,c-40-(dz if a!=-800 else 0)) for a,b,c in q]; col=GOLD if False else "#7c7a80"
        for s,n in ((1,"a"),(-1,"b")):
            add(f"Harness_{t}_shoulder_{n}","safety",11,"#b7ab93",ribbon(o([(-800,s*96,790),(-772,s*92,846),(-712,s*90,850),(-684,s*86,800),(-655,s*76,680),(-634,s*52,540),(-598,s*22,442)]),(0,1,0),46),"fabric")
            add(f"Harness_{t}_lap_{n}","safety",11,"#b7ab93",comp(ribbon(o([(-622,s*266,470),(-608,s*200,456),(-592,s*110,434),(-585,s*30,424)]),(.6,0,-.8),46),ribbon(o([(-622,s*268,482),(-645,s*268,295)] if s*y>0 else [(-622,s*266,480),(-645,s*298,484+dz)]),(1,0,0),46)),"fabric")
            add(f"Harness_{t}_adjuster_{n}","safety",11,GOLD,ribbon(o([(-660,s*77.5,700),(-647,s*70,640)]),(0,1,0),58,12),"metal")
            add(f"Harness_{t}_anchor_{n}","safety",11,GOLD,cyl((-645,y+s*256,262),(-645,y+s*284,262),18) if s*y>0 else cyl((-645,y+s*298,428),(-645,y+s*298,452),16),"metal")     # 内側はトンネルの上に留める
        add(f"Harness_{t}_crotch","safety",11,"#b7ab93",ribbon(o([(-580,0,416),(-530,0,384),(-470,0,376),(-430,0,372)]),(0,1,0),46),"fabric")
        n=V(.7,0,.72).normalized(); add(f"Harness_{t}_buckle","safety",11,GOLD,cyl((-592,y,378-dz),(-592+n.x*24,y,378-dz+n.z*24),34),"metal"); add(f"Harness_{t}_buckle_release","safety",11,RED,cyl((-592+n.x*24,y,378-dz+n.z*24),(-592+n.x*30,y,378-dz+n.z*30),20),"gloss")

# ---- コドライバー用品・安全装備・荷室 ----
def codriver(add):
    n=(-.8,0,.6); p=pl((470,CY,330),n); W1=lambda d=0:W(pl((470-.8*d,CY,330+.6*d),n))
    ft=W1().rect(330,210).extrude(8).cut(W1(-1).pushPoints([(u,v) for u in (-110,-55,0,55,110) for v in (-60,0,60)]).circle(14).extrude(12)); add("Codriver_footrest","controls",12,"#8f8b86",ft,"metal")
    add("Codriver_footrest_ribs","controls",12,GOLD,comp(*[W1(8).center(0,v).rect(320,8).extrude(5).val() for v in (-90,-30,30,90)]),"metal")
    add("Codriver_footrest_legs","controls",12,CH,comp(*[fuse(cyl((503,CY+u,370),(549,CY+u,370),9),tube([(410,CY+u,250),(420,CY+u,FL+1)],9)) for u in (-130,130)]),"metal")
    n=(-.62,0,.785); O=np.array([-120,CY,610.]); N1=np.array(n); w=lambda d=0:W(pl(tuple(O+N1*d),n))
    add("Codriver_map_board","controls",12,CH,w().rect(330,225).extrude(7),"carbon"); add("Codriver_board_arm","controls",12,"#8f8b86",tube([(-112,CY,604),(-40,CY,580),(60,CY,640),(125,CY,690)],10,50),"metal")
    add("Codriver_notebook_pages","controls",12,CREAM,comp(w(7).center(-73,0).rect(140,195).extrude(9).val(),w(7).center(73,0).rect(140,195).extrude(7).val()),"plastic")
    ln=[w(16 if u<0 else 14).center(u+dx/2-55+0,v).rect(ll,5).extrude(1).val() for u in (-73,73) for v,ll in ((70,90),(45,110),(20,70),(-5,105),(-30,85),(-55,110),(-78,60)) for dx in (ll,)]
    add("Codriver_notebook_lines","controls",12,"#3a3336",comp(*ln),"plastic"); add("Codriver_notebook_rings","controls",12,GOLD,comp(*[w(7).center(0,v).rect(12,6).extrude(12).val() for v in range(-80,81,20)]),"metal")
    add("Codriver_map_light","electronics",12,BL,fuse(tube([(104,560,755),(60,560,830),(-40,520,870),(-90,480,830)],5,50),cone((-86,484,834),(-106,462,806),10,26)),"metal"); add("Codriver_map_light_bulb","electronics",12,AMB,cyl((-105,463,807),(-109,459,802),22),"light")
    add("Codriver_intercom","electronics",12,CH,box(-520,-400,-55,55,428,470,8,"|Z"),"plastic"); add("Codriver_intercom_dials","electronics",12,GOLD,comp(*[cyl((-460,y,470),(-460,y,482),13) for y in (-28,28)]),"metal")
    add("Codriver_intercom_cable","electronics",12,RED,tube([(-520,30,450),(-600,40,452),(-700,60,520),(-792,110,740)],5,60),"rubber")
    add("Ecu_box","electronics",12,"#8f8b86",box(-874,-800,-450,-250,FL+4,FL+134,5,"|X"),"metal"); add("Fuse_box","electronics",12,CH,fuse(box(-790,-735,-450,-250,FL+4,FL+96),*[box(-785,-740,-440+i*24,-426+i*24,FL+96,FL+104) for i in range(8)]),"plastic")
def safety(add):
    y=CY; a,b=(-120,y-165,FL+70),(-120,y+110,FL+70)
    add("Extinguisher_bottle","safety",12,"#c02a22",fuse(cyl(a,b,56),cone(b,(-120,y+140,FL+70),56,22),cone(a,(-120,y-180,FL+70),56,40)),"gloss"); add("Extinguisher_valve","safety",12,GOLD,fuse(cyl((-120,y+138,FL+70),(-120,y+172,FL+70),16),box(-130,-110,y+150,y+168,FL+70,FL+112)),"metal")
    add("Extinguisher_straps","safety",12,"#8f8b86",comp(*[fuse(cyl((-120,q-12,FL+70),(-120,q+12,FL+70),59).cut(cyl((-120,q-13,FL+70),(-120,q+13,FL+70),56.2)),box(-175,-65,q-12,q+12,FL,FL+15)) for q in (y-100,y+50)]),"metal")
def luggage(add,tyre,rim):
    c=(-1470,0,DECK+112)
    f=lambda s:s.rotate(V(0,0,0),V(1,0,0),90).translate(V(*c)); add("Spare_tyre","trim",12,"#1c1b1e",f(tyre),"rubber"); add("Spare_rim","trim",12,GOLD,f(rim),"metal")
    add("Spare_strap","trim",12,RED,comp(ribbon([(-1470,-345,DECK+2),(-1470,-332,DECK+219),(-1470,332,DECK+219),(-1470,345,DECK+2)],(1,0,0),50,5)),"fabric"); add("Spare_buckle","trim",12,GOLD,box(-1500,-1440,-30,30,DECK+179,DECK+234),"metal")
    add("Fuel_cell","chassis",12,"#8f8b86",box(-1130,-905,-555,555,DECK,DECK+180,18),"metal"); add("Fuel_cell_cap","chassis",12,GOLD,cyl((-1010,-330,DECK+179),(-1010,-330,DECK+196),40),"metal"); add("Fuel_cell_straps","chassis",12,CH,comp(*[fuse(box(-1134,-901,q-15,q+15,DECK+180.5,DECK+185),box(-1135,-1130.5,q-15,q+15,DECK,DECK+184),box(-904.5,-900,q-15,q+15,DECK,DECK+184)) for q in (-180,180)]),"metal")
    add("Fuel_lines","chassis",12,CH,tube([(-1010,300,DECK+175),(-1010,300,DECK+208),(-1010,430,DECK+208),(-1010,430,DECK+182)],9,18),"rubber")
    add("Tool_roll","trim",12,CLOTH,cyl((-1690,480,DECK+48),(-1480,590,DECK+48),0.1) if False else cyl((-1700,350,DECK+46),(-1700,580,DECK+46),45),"fabric"); add("Tool_roll_straps","trim",12,GOLD,comp(*[cyl((-1700,q-9,DECK+46),(-1700,q+9,DECK+46),47).cut(cyl((-1700,q-10,DECK+46),(-1700,q+10,DECK+46),45.2)) for q in (400,530)]),"fabric")
    add("Jack","trim",12,CLOTH2,fuse(box(-1745,-1645,-600,-380,DECK,DECK+45),cyl((-1695,-590,DECK+62),(-1695,-390,DECK+62),16),box(-1715,-1675,-520,-460,DECK+45,DECK+75)),"metal")
def trims(add):
    from body import pr,DOOR,solids
    sk=lower(26.).cut(lower(38.,None,NOSE-38)); top=pr([(700,Zc(1262)),(-20,Zc(1232)),(-742,Zc(1240)),(-1100,Zc(1222)),(-1430,Zc(1190)),(-1430,1600),(700,1600)],y0=-1100)
    add("Headliner","roof",14,"#232125",solids(cabin(28.5).cut(cabin(31,z0=780)).intersect(top)),"fabric")
    for t,m in (("L",lambda q:q),("R",mir)):
        g="door_"+t; I=pr([(310,358),(310,808),(-720,808),(-720,358)],fil=25); k=pr([(230,400),(230,480),(-480,480),(-420,400)],fil=20)
        s=sk.intersect(I); add("Door_trim_"+t+"_panel",g,15,CLOTH2,m(solids(s.cut(pr([(310,560),(310,585),(-720,585),(-720,560)])).cut(k))),"fabric")
        add("Door_trim_"+t+"_strip",g,15,GOLD,m(solids(s.intersect(pr([(308,563),(308,582),(-718,582),(-718,563)])))),"metal"); add("Door_trim_"+t+"_pocket",g,15,BL,m(solids(s.intersect(k))),"plastic")
        yy=HW(-450)-36; add("Door_trim_"+t+"_pull",g,15,GOLD,m(tube([(-560,yy,690),(-545,yy-32,690),(-395,yy-32,690),(-380,yy,690)],9,22)),"fabric"); add("Door_trim_"+t+"_latch",g,15,RED,m(cyl((-650,yy+2,700),(-650,yy-16,700),18)),"metal")
        # ドアミラー
        b=W().box(105,185,112).edges().fillet(26).translate((212,905,952)).val(); add("Mirror_door_"+t+"_shell",g,15,BLK,m(b.cut(box(150,166,825,985,905,999))),"gloss"); add("Mirror_door_"+t+"_glass",g,15,"#cfd8da",m(box(165,168,830,980,910,994)),"metal"); add("Mirror_door_"+t+"_arm",g,15,GOLD,m(ribbon([(215,792,868),(212,835,905),(212,880,925)],(1,0,0),44,10)),"metal")
    add("Mirror_room_body","trim",13,BL,W().box(26,270,62).edges("|X").fillet(18).translate((22,0,1098)).val(),"plastic"); add("Mirror_room_glass","trim",13,"#cfd8da",W().box(2,254,48).edges("|X").fillet(12).translate((8.5,0,1098)).val(),"metal"); add("Mirror_room_stem","trim",13,CH,tube([(24,0,1121),(10,0,1156),(-45,0,Zc(1196))],7,15),"metal")
def vents(add):
    t=lambda x:818+(x-150)*16/268
    fr=box(318,376,-446,446,t(318)-6,t(376)+4).cut(*[box(325,369,-440+i*73.6,-440+i*73.6+68,800,860) for i in range(12)]); add("Vent_defrost_frame","dash",13,CH,fr,"metal")
    add("Vent_defrost_fins","dash",13,GOLD,comp(*[box(x,x+4,-440,440,t(x)-1,t(x)+4) for x in (333,346,359)]),"metal")
    n=(-.986,0,.164)
    for i,y in enumerate((595,175,-150-22,-610)):
        o=np.array([98+(752-690)*12/100,y,752.]); w=lambda d=0:W(pl(tuple(o+np.array(n)*d),n)); add(f"Vent_round_{i}_ring","dash",13,CH,w().circle(36).circle(29).extrude(12),"metal"); add(f"Vent_round_{i}_fins","dash",13,GOLD if i>1 else "#8f8b86",comp(*[w(1).center(0,v).rect(2*math.sqrt(28.5**2-v*v),3).extrude(8).val() for v in (-18,-6,6,18)]),"metal")
