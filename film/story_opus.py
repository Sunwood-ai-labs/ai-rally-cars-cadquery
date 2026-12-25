"""KAGARI 86 の物語。言葉は opus/worklog.jsonl・REVIEW.md・報告書の記録から。数字も同じ"""
OPEN="^(body|door_|hood|trunk|roof|glass|livery)"
B=[ # id, 種類, 秒, 設定
 ("zero","text",13.0,{}),
 ("code","code",11.5,dict(cp=1)),
 ("g02","grow",2.8,dict(cp=2,say="塊を中空の殻にし、ドアと窓を切り分ける")),
 ("g03","grow",2.2,dict(cp=3,open=1,say="座る位置を決める、床と骨格")),
 ("g04","grow",2.2,dict(cp=4,open=1,say="乗員を守るロールケージ")),
 ("f1","fail",5.2,dict(a=4,b=5,show="^(Floor_pan|Center_tunnel|Rocker|Firewall|Toe|Rear_|Front_|Cross|Side)",grp="^(chassis|cage)$",red="^Floor_pan$",cam=((1.75,3.0,3.3),(-.1,0,.55),32),bad="床に、大きな穴があいた",bads="車体の内側の形で切ったら、床まで削れてしまった",fix="切らずに、1枚の板へ",fixs="高さを236mmに上げ、幅758mmの1枚板に作り替えた")),
 ("g05","grow",2.3,dict(cp=5,open=1,say="エンジンと、四輪駆動の動力系")),
 ("g06","grow",1.8,dict(cp=6,open=1,say="足回りとブレーキ")),
 ("g07","grow",1.8,dict(cp=7,open=1,say="タイヤを履いて、接地する")),
 ("g08","grow",2.4,dict(cp=8,open=1,say="計器と、光をガラスに映さないひさし")),
 ("g10","grow",2.3,dict(cp=10,base=8,open=1,say="ハンドル、ペダル、2脚の座席")),
 ("f2","fail",5.2,dict(a=10,b=11,show="^Seat_R",grp="^seat$",red="^Seat_R_shell$",cam=((2.65,-3.48,1.72),(-.36,-.36,.69),52),bad="座面が、170mm伸びすぎた",bads="断面をなめらかにつなぐ計算が、端でふくらんでいた",fix="断面を12枚から37枚に",fixs="ふくらみが消え、設計どおりの長さに収まった")),
 ("g13","grow",2.2,dict(cp=13,base=11,say="灯りを、車体の前へ吊る")),
 ("g15","grow",2.5,dict(cp=15,base=13,say="ゼッケンと、火の粉の模様")),
 ("f3","fail",5.6,dict(a=19,b=20,show="^Lamp_(main|basket)",grp="^lights$",red="^Lamp_main",new="hanger",cam=((3.35,-.95,.82),(2.0,0,.45),50),bad="ライトが4つとも、宙に浮いていた",bads="完成のつもりで見直したら、どこにも留まっていなかった",fix="籠から、金の腕で吊る",fixs="見えない所も、実際に組める形にする")),
 ("rethink","rethink",9.5,dict(cp=21,keep="(?i)^(engine|prop|front_diff|rear_trans|drive_shaft|lower_arm|upper_arm|upright|damper|coil|brake)",front="^(Front_differential|Drive_shaft_front)",flow="(?i)^(engine_(block|head|cam|bell)|prop|front_diff|rear_trans|drive_shaft)")),
 ("drive","old",10.0,{}),
 ("look","look",10.0,{}),
 ("f4","fail",5.6,dict(a=25,b=26,ghost="^(Seat_L_|Seat_R_)(?!mount)",show="^(Exhaust|Seat_L|Harness_L_anchor)",grp="^(drive|seat|safety|chassis)$",red="^(Exhaust_pipe|Seat_L_mount|Harness_L_anchor_b)$",hide="^Center_tunnel",cam=((-.42,-.04,1.75),(-.42,.16,.36),58),bad="排気管が、座席の留め具を貫いていた",bads="見た目では気づきにくい。部品どうしの食い込み検査で見つかった",fix="トンネルを細くし、排気を逃がす",fixs="ベルトの留め具は、トンネルの上へ移した")),
 ("asm","old",11.0,{}),("reveal","old",7.0,{}),("close","old",7.2,{}),("cabin","old",9.0,{}),("end","old",6.5,{})]
BRIEF="夜の山道を走るラリーカーを、内装まで。"
WORRY=["霧に自分の灯りが当たり、目の前が白くなる","灯りは前しか照らさず、曲がった先が見えない","暗い道では、車の端がどこか分からない","冷え込んで、ガラスが曇る"]
IDEA=("灯りは低く前へ。","人は後ろの暗がりに。")
CODE=[('HW =_c((TAIL,770),(-1650,835),(XR,872),(-800,846),(-200,828),(400,838),(850,862),(XF,878),(1600,842),(1800,770),(1890,690),(NOSE,610))', 'HW'), ('ZB =_c((TAIL,400),(-1650,300),(-900,215),(0,205),(850,215),(1600,235),(1850,270),(NOSE,300))', 'ZB'), ('ZS =_c((TAIL,868),(-1650,868),(XR,872),(-700,842),(0,822),(450,806),(900,770),(XF,752),(1600,690),(1800,632),(1890,590),(NOSE,555))', 'ZS'), ('ZP =_c((TAIL,905),(-1650,915),(XR,925),(-700,878),(0,860),(450,862),(900,868),(XF,858),(1550,785),(1800,680),(1890,625),(NOSE,580))', 'ZP'), ('ZC =_c((TAIL,910),(-1650,918),(XR,925),(-700,890),(0,880),(450,862),(900,812),(XF,765),(1600,705),(1800,650),(1890,615),(NOSE,578))', 'ZC'), ('', ''), ('def section(x,d=0.):', 'R'), ('    s,t=half(x)', 'R'), ('', ''), ('def lower(d=0.,x0=None,x1=None):', 'S'), ('    return cq.Solid.makeLoft([section(x,d) for x in xs],False)', 'S'), ('', ''), ('add("Body_block","body",1,RED,lower())', 'S')]   # 最初に書いた base.py / car.py の行そのもの
LOOPS=[(4,8,"528"),(1,7,"504"),(1,5,"503"),(1,2,"499"),(0,1,"499"),(0,1,"499"),(0,0,"499"),(0,1,"499"),(0,0,"499"),(0,0,"499")]
