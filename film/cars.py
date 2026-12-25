"""車ごとの言葉と数字。数字はすべて報告書と engineering.json の値"""
C=dict(opus=dict(name="KAGARI 86",sub="夜の山道を走るラリーカー",model="Opus 5.6",acc=(1.,.62,.22),close=[("wheel_F","前輪は、曲げるだけ。"),("wheel_R","後輪は、押すだけ。"),("lamp","暗闇では、手と腰で路面を読む。")],
  drive=("後輪駆動","エンジンは前輪の後ろ、変速機は後輪の前"),why=("踏み足すと、内へ向く","見通し38mの夜道では、四輪駆動との差は2%だけ。6案から選んだ配置"),spec=[("44.8 : 55.2","","前後の重さの割合"),("1157","kg","車重"),("2.4","L","自然吸気エンジン")],eng_x=.75,notes={32:"使えない点検口を外す"}),
 sonnet=dict(name="HITOKOBU DR41",sub="砂漠を何日も走るラリーカー",model="Sonnet 5.6",acc=(1.,.66,.20),sz=1.2,look=.40,cab=(.30,0,1.52),lit=dict(close=1.35,cabin=1.9,eng=1.25),enghide="Engine_(duct|air_filter|muffler|tailpipe|exhaust_pipe)|Susp_R._damper._reservoir",door=1.25,cx=.25,close=[("wheel_F","前輪も、掻く。"),("wheel_R","後輪も、掻く。"),("lamp","鼻は短く、軽く。")],
  drive=("四輪駆動","エンジンは座席の後ろ、変速機は前向き"),why=("止まっても、また登れる","砂で止まった所から登れる坂は17度。二輪駆動なら8度"),spec=[("44.3 : 55.7","","前後の重さの割合"),("2236","kg","満タン、2人乗り"),("338","mm","地面とのすき間")],eng_x=-1.125,
  engcam=([(-2.15,-.22,.98),(-1.45,-.40,1.62),(-.1,-.95,1.10),(.72,-.72,1.02)],[(-1.30,.06,.62),(-.75,.0,.52),(.35,-.1,.42),(1.50,-.02,.47)])),
 glm=dict(name="KIRISAME 13",sub="雨の林道を走るラリーカー",model="GLM 5.4",acc=(.55,1.,.12),look=.30,cab=(.10,0,1.27),lit=dict(close=1.15,cabin=1.6,eng=1.1),enghide="Fuel_|Exhaust_(tail|muff)|Airbox|Intake_|Coolant",pt="|(?i:center_diff|viscous|rear_diff|front_diff|driveshaft|engine_sump)",close=[("wheel_F","滑る道を、4輪でつかむ。"),("wheel_R","床は、水たまりより高く。"),("lamp","灯りも、泥より高く。")],
  drive=("四輪駆動","エンジンは横向き、前輪の上"),why=("泥の坂も、登りきる","泥で登れる坂は22%。二輪駆動なら5〜10%"),spec=[("56.6 : 43.4","","前後の重さの割合"),("1572","kg","満タン、2人乗り"),("250","mm","地面とのすき間")],eng_x=1.42,
  glow=.3,engcam=([(2.25,1.45,1.25),(3.4,-1.2,1.75),(1.2,-2.5,1.45),(-.35,-1.35,.95)],[(1.42,.22,.50),(1.35,-.15,.45),(.2,-.3,.38),(-1.15,-.28,.34)])))
SEG=[("reveal",7.),("close",7.2),("drive",10.),("evo",11.),("asm",11.),("cabin",9.),("end",6.5)]

DIR=dict(opus="kagari86",sonnet="hitokobu41",glm="kirisame13")   # 設計したモデルの短い名前 → 車のフォルダ
