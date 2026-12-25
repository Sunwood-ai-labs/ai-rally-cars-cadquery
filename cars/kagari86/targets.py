"""A-2 で決めた目標と車輪の動き。形を作る前に固定した値"""
TARGETS=[dict(name="総重量",key="total_kg",max=1180),dict(name="前の重さの割合",key="front_pct",min=44,max=48),dict(name="重心の高さ",key="cg_z",max=500),dict(name="ヨー慣性",key="yaw_inertia_kgm2",min=1205,max=1380),
 dict(name="動力部品の地上高",key="drive_min_z",min=150),dict(name="車体の地上高",key="belly_z",min=150),dict(name="ホイールベース",key="wheelbase",min=2595,max=2605)]
MOTION=dict(steer_deg_front=42,steer_deg_rear=0,bump_mm=90,droop_mm=90)
