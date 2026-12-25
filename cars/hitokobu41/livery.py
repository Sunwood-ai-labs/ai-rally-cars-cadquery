"""塗り分け: ドアのゼッケン41、空色の砂丘の帯、鼻のふたの墨色の防眩塗装"""
from geom import *
import body

def clip(skin,pts,k,name):
    y0,y1=sorted((k*500,k*1100))
    return keep(skin.intersect(xzprism(pts,y0,y1)),name,60)

def digit(ch,x0,z0,w,h,d,mirror):
    """7セグ風の数字。x0 は読み始め側、mirror=+1 は左面（読む向きが -X）"""
    seg={"4":"fgbc","1":"bc"}[ch]; u=lambda a: x0-a if mirror>0 else x0+a
    R={"b":(w-d,w,h/2,h),"c":(w-d,w,0,h/2),"f":(0,d,h/2,h),"g":(0,w,h/2-d/2,h/2+d/2)}
    out=[]
    for c in seg:
        a0,a1,b0,b1=R[c]; xs=sorted((u(a0),u(a1)))
        out.append([(xs[0],z0+b0),(xs[1],z0+b0),(xs[1],z0+b1),(xs[0],z0+b1)])
    return out

def build():
    P=[]
    def add(n,group,col,shape,mat="paint"): P.append(P_(n,group,10,col,shape,mat))
    o=body.main_loft()
    base=body.main_loft(-6.0).cut(body.main_loft(-1.2)); plate=body.main_loft(-7.0).cut(body.main_loft(-1.2)); num=body.main_loft(-10.0).cut(body.main_loft(-6.9))
    wave=[(-250,585),(956,585),(958,610),(760,700),(590,640),(360,735),(160,655),(-60,720),(-250,665)]
    belt=[(-255,1052),(952,1070),(953,1096),(-256,1078)]
    for k,n in((1,"L"),(-1,"R")):
        add("Livery_dune_rear_"+n,"body",SKY,clip(base,[(-1056,585),(-282,585),(-282,668),(-430,640),(-640,725),(-840,650),(-1056,668)],k,"dune_rear"))
        add("Livery_belt_rear_"+n,"body",INK,clip(base,[(-1090,1040),(-283,1052),(-283,1078),(-1090,1066)],k,"belt_rear"))
        add("Livery_belt_front_"+n,"body",INK,clip(base,[(983,1070),(1036,1071),(1036,1097),(983,1096)],k,"belt_front"))
        g="door_"+n
        add("Livery_dune_"+n,g,SKY,clip(base,wave,k,"dune"))
        add("Livery_belt_"+n,g,INK,clip(base,belt,k,"belt"))
        add("Livery_number_plate_"+n,g,CREAM,clip(plate,[(120,765),(555,765),(585,1035),(150,1035)],k,"plate"))
        start=500 if k>0 else 200
        for i,ch in enumerate("41"):
            x0=start-i*170 if k>0 else start+i*170
            if ch=="1": x0=x0+(30 if k>0 else -30)
            used=[]
            for j,q in enumerate(digit(ch,x0,805,130,190,36,k)):
                seg=clip(num,q,k,"num")
                add(f"Livery_number_{ch}_{n}_{j}",g,INK,keep(seg.cut(*used),"num",60) if used else seg); used.append(seg)
    shell=o.cut(body.main_loft(body.T))
    def tail(y0,y1,z0,z1,dx):      # 後ろの面に沿う薄板（外板の穴をそのまま受け継ぐ）
        return shell.intersect(box(-2230,-2228,y0,y1,z0,z1)).translate(V(dx,0,0))
    low=tail(-700,700,664,712,-2.2).cut(tube([(-2150,420,760),(-2285,440,600)],28),tube([(-2150,-420,760),(-2285,-440,600)],28))
    add("Livery_tail_band","body",INK,keep(low,"tailband",200))
    add("Livery_tail_number_plate","body",CREAM,keep(tail(-556,-438,724,852,-2.2),"tailplate",200))
    R={"b":(34,46,48,92),"c":(34,46,8,52),"f":(0,12,48,92),"g":(0,46,44,56)}
    for i,ch in enumerate("41"):
        for c in {"4":"fgbc","1":"bc"}[ch]:
            a0,a1,b0,b1=R[c]; y0=-446-i*56
            add(f"Livery_tail_number_{ch}_{c}","body",INK,keep(tail(y0-a1,y0-a0,734+b0,734+b1,-4.4),"tailnum",100))
    nl=body.nose_loft(-3.0).cut(body.nose_loft())
    hood=[(1140,-300),(2060,-230),(2060,230),(1140,300)]
    add("Livery_hood_antiglare","hood",INK,keep(nl.intersect(xyprism(hood,830,1300)),"antiglare",60),"fabric")
    return P
