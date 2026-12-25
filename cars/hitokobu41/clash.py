"""最終部品の食い込み検査を clash.json に保存する: python clash.py"""
import json,car
import rallykit as K
def run(P):
    return dict(wheel_vs_body=K.clash(P,"^wheel","^(body|hood|door|aero|lights|chassis)"),
        interior_vs_body=K.clash(P,"^(seat|dash|controls|electronics)","^(body|roof|door|glass)"),
        drive_vs_others=K.clash(P,"^drive","^(seat|dash|controls|electronics|safety|cage|glass|body|hood|door|trunk|trim)"))
if __name__=="__main__":
    r=run(car.build())
    json.dump(r,open(car.ROOT/"clash.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    for k,v in r.items(): print(k,len(v),v[:12])
