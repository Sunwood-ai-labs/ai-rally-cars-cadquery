"""足回り・ブレーキ・車輪"""
from base import *
ARM="#4d4c52"
def helix(c0,c1,R,r,n):
    a,b=V(*c0),V(*c1); d=b-a; H=d.Length; pts=[V(R*math.cos(t),R*math.sin(t),H*t/(2*math.pi*n)) for t in np.linspace(0,2*math.pi*n,int(n*10)+1)]
    e=cq.Edge.makeSpline(pts); s=cq.Solid.sweep(cq.Wire.makeCircle(r,pts[0],e.tangentAt(0)),[],cq.Wire.assembleEdges([e]),True,True)
    z=V(0,0,1); k=z.cross(d.normalized()); s=s.rotate(V(0,0,0),k,math.degrees(math.acos(d.normalized().z))) if k.Length>1e-6 else s
    return s.translate(a)
def corners(add):
    for x0,fr in ((XF,"front"),(XR,"rear")):
        P={}
        dx=0 if fr=="front" else 75; F=fr=="front"; tx=112 if F else -112
        lb,ub=(x0,648,212),(x0,634,452)
        P["Lower_arm"]=(5,ARM,fuse(tube([lb,(x0+145,330,232)],15),tube([lb,(x0-145,330,232)],15),tube([(x0+60,500,222),(x0-60,500,222)],10),cyl((x0+170,330,232),(x0+120,330,232),20),cyl((x0-170,330,232),(x0-120,330,232),20)))
        yi=440 if F else 505; zi=457 if F else 440
        P["Upper_arm"]=(5,ARM,fuse(tube([ub,(x0+(178 if F else 150),yi,zi)],12),tube([ub,(x0-(110 if F else 150),yi,zi)],12),cyl((x0+(196 if F else 168),yi,zi),(x0+(156 if F else 130),yi,zi),16),cyl((x0-(130 if F else 170),yi,zi),(x0-(90 if F else 130),yi,zi),16)))
        P["Upright"]=(5,"#8b8a8e",fuse(cone((x0,648,212),(x0,650,320),22,48),cone((x0,650,320),(ub[0],634,452),48,20),cyl((x0,625,320),(x0,672,320),52),cone((x0+tx*.2,647,316),(x0+tx*1.05,647,315),19,11)).cut(cyl((x0,600,320),(x0,700,320),23)).cut(cyl((x0,600,320),(x0,646,320),45)))
        ya,yb=(430,522) if F else (466,545); at=lambda z:(x0+dx,yb+(ya-yb)*(z-250)/446,z); top,bot,mid=at(696),at(250),at(472)
        P["Damper"]=(5,GOLD,fuse(cyl(bot,mid,25),cyl(mid,top,11),cyl(at(318),at(324),46),cyl(at(684),at(692),46)))
        P["Coil_spring"]=(5,RED,helix(at(330),at(680),39,6.5,7))
        yt=(x0+tx,650,315); P["Tie_rod" if fr=="front" else "Toe_link"]=(5,ARM,fuse(tube([yt,(x0+tx,300 if F else 316,300 if F else 246)],9),cyl((x0+tx,640,315),(x0+tx,662,315),15)))
        rr=168 if fr=="front" else 158
        d=rev([(678,72),(678,rr),(702,rr),(702,72)],(x0,0,320)).cut(rev([(686,80),(686,rr+5),(694,rr+5),(694,80)],(x0,0,320)))
        d=d.cut(*[cyl((x0+math.cos(a)*q,670,320+math.sin(a)*q),(x0+math.cos(a)*q,710,320+math.sin(a)*q),5) for k in range(18) for q in (105+(k%3)*18,) for a in (k*math.pi/9,)])
        P["Brake_disc"]=(6,"#b9b7b4",d); P["Brake_hat"]=(6,"#2b2a2e",rev([(672,45),(672,72),(704,72),(712,60),(712,45)],(x0,0,320)))
        cs=1 if fr=="front" else -1    # 前輪は後ろ側、後輪は前側にキャリパー
        ring=rev([(660,98),(660,rr+13),(720,rr+13),(720,98)],(x0,0,320)).cut(rev([(676,90),(676,rr+6),(704,rr+6),(704,90)],(x0,0,320)))
        P["Brake_caliper"]=(6,GOLD,ring.intersect(prism_y([(x0,320),(x0-cs*260,320+120),(x0-cs*260,320-120)],600,760)))
        for n,(st,c,s) in P.items():
            for t in "LR": add(f"{n}_{fr}_{t}","suspension",st,c,s if t=="L" else mir(s),"metal")
    add("Steering_rack","suspension",5,ARM,fuse(cyl((XF+112,-300,300),(XF+112,300,300),18),box(XF+86,XF+140,-190,-130,278,340)),"metal")
    YB=dict(front=462,rear=520)
    for x,n in ((XF+190,"front"),(XR-190,"rear")): 
        s=1 if n=="front" else -1
        add("Antiroll_bar_"+n,"suspension",5,GOLD,tube([(x-s*130,YB[n],262),(x+s*20,YB[n]-20,262),(x+s*20,20-YB[n],262),(x-s*130,-YB[n],262)],11,50),"metal")
def tyre(w=TW):
    h=w/2; o=[(-h+14,222),(-h+2,240),(-h-2,270),(-h+6,300),(-h+22,316),(-h+45,TR),(h-45,TR),(h-22,316),(h-6,300),(h+2,270),(h-2,240),(h-14,222)]
    s=rev(o,(0,0,0))
    for y,w in ((-38,9),(0,11),(38,9)): s=s.cut(rev([(y-w/2,TR-9),(y-w/2,TR+4),(y+w/2,TR+4),(y+w/2,TR-9)],(0,0,0)))
    cut=[]
    for k in range(30):
        for e in (1,-1): cut.append(box(-3.5,3.5,h-54,h+8,TR-9,TR+6).rotate(V(0,h-23,TR),V(0,h-23,TR+1),16) if e>0 else mir(box(-3.5,3.5,h-54,h+8,TR-9,TR+6).rotate(V(0,h-23,TR),V(0,h-23,TR+1),16)).rotate(V(0,0,0),V(0,1,0),6)); cut[-1]=cut[-1].rotate(V(0,0,0),V(0,1,0),k*12)
    return s.cut(*cut)
def rim(e0=0):
    """外側が+Y。細い二本組のスポーク7組"""
    b=rev([(-88-e0,222),(-88-e0,232),(-80-e0,234),(-72-e0,222),(-30,214),(60,216),(80,222),(88,234),(97,234),(97,224),(88,212),(60,206),(-30,204),(-80-e0,212)],(0,0,0))
    sp=[]
    for k in range(7):
        for e in (-1,1):
            w=lambda r,x,hw,y,t:cq.Wire.makePolygon([V(x-hw,y,r),V(x+hw,y,r),V(x+hw*.55,y-t,r),V(x-hw*.55,y-t,r)],close=True)
            s=cq.Solid.makeLoft([w(45,e*13,11,64,34),w(110,e*17,8.5,70,28),w(170,e*25,8,80,22),w(212,e*34,10,88,20)],False); sp.append(s.rotate(V(0,0,0),V(0,1,0),k*360/7))
    hub=rev([(22,0),(22,58),(50,60),(66,48),(66,0)],(0,0,0)); return hub.fuse(b,*sp)
def wheels(add):
    T,R=tyre(),rim(); wheels.TR_=(T,R); T2,R2=tyre(TWR),rim(10); sp=rev([(-12,58),(-12,22),(0,22),(0,58)],(0,0,0)).fuse(cyl((0,-112,0),(0,-6,0),21.5),cyl((0,-112,0),(0,-104,0),40)); lip=rev([(90,226),(97.5,226),(97.5,233),(90,233)],(0,0,0)); nut=fuse(rev([(66,0),(66,34),(84,28),(84,0)],(0,0,0)),W("XZ",origin=(0,98,0)).polygon(6,40).extrude(16).val())
    let=[]
    for x,a in ((XF,"F"),(XR,"R")):
        for s,b in ((1,"L"),(-1,"R")):
            g="wheel_"+a+b; f=lambda q:(q if s>0 else mir(q)).translate(V(x,s*YT,TR))
            add("Tyre_"+a+b,g,7,"#1c1b1e",f(T if a=="F" else T2),"rubber"); add("Rim_"+a+b,g,7,GOLD,f(R if a=="F" else R2),"metal"); add("Rim_lip_"+a+b,g,7,"#efe2bd",f(lip),"metal"); add("Center_nut_"+a+b,g,7,RED,f(nut),"metal"); add("Wheel_hub_"+a+b,g,7,"#b9b7b4",f(sp),"metal")
