"""検査用の追跡。car を import する前に install() する（形は変えない。結合の記録と、部品ごとの管の中心線を集める）。
REG[部品名]  = その部品を作った管の一覧 (始点, 終点, 半径)
FUSES        = .fuse() を呼ぶたびの記録（記録は形と一緒に運び、その形から作った部品の名前を parts に入れる）
SWEEPS       = 掃引で作った管の体積と、半径と中心線の長さから計算した体積
CLEANS = 結合した形の clean() で体積が 1 % を超えて減った記録
OPERATOR_UNIONS = .fuse() を通らない演算子の結合（+ と |）が呼ばれた回数"""
import math,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[2]/"kit"))
import cadquery as cq
import geom, rallykit as K

V=cq.Vector
REG={}; FUSES=[]; SWEEPS=[]; CLEANS=[]; OPERATOR_UNIONS=[]; _installed=False

def _t(s): return getattr(s,"_tubes",[])
def _m(s): return getattr(s,"_recs",[])
def _set(s,t,m=()):
    if t: s._tubes=list(t)
    if m: s._recs=list(m)
    return s
def _like(r,*src): return _set(r,[t for x in src for t in _t(x)],[m for x in src for m in _m(x)])
def _bbhit(a,b,m=0.):
    return not(a.xmax+m<b.xmin or b.xmax+m<a.xmin or a.ymax+m<b.ymin or b.ymax+m<a.ymin or a.zmax+m<b.zmin or b.zmax+m<a.zmin)

def measure(inputs,result):
    """結合の抜けを調べる。expected = 入力の体積の合計 − 入力どうしの2つずつの重なり（和の体積の下限）"""
    sols=[s for x in inputs for s in (x.Solids() or [x])]
    vol=[s.Volume() for s in sols]; bb=[s.BoundingBox() for s in sols]; over=0.
    for i in range(len(sols)):
        for j in range(i+1,len(sols)):
            if _bbhit(bb[i],bb[j]): over+=cqi(sols[i],sols[j]).Volume()
    rv=result.Volume(); rs=result.Solids()
    contain=min((cqi(s,result).Volume()/v for s,v in zip(sols,vol) if v>1.),default=1.)
    loose=0                                  # 結合の結果なのに、接したまま別々に残った立体の組
    rb=[s.BoundingBox() for s in rs]
    for i in range(len(rs)):
        for j in range(i+1,len(rs)):
            if _bbhit(rb[i],rb[j],.01) and rs[i].distance(rs[j])<.01: loose+=1
    return dict(inputs=len(sols),sum=round(sum(vol)),overlap=round(over),expected=round(max(0.,sum(vol)-over)),actual=round(rv),
                contain=round(contain,4),solids=len(rs),loose=loose,valid=bool(result.isValid()))

_orig={}
def cqi(a,b): return _orig["intersect"](a,b)

def install():
    global _installed
    if _installed: return
    _installed=True
    S=cq.Shape
    for n in ("fuse","cut","intersect","clean","mirror","rotate","translate","Solids"): _orig[n]=getattr(S,n)
    _orig["cfuse"]=cq.Compound.fuse
    def mkfuse(key):
        def fuse(self,*o,**k):
            r=_orig[key](self,*o,**k)
            if o:
                m=measure((self,)+o,r); FUSES.append(m); _like(r,self,*o); r._recs=_m(r)+[m]
            return r
        return fuse
    _orig["ccut"]=cq.Compound.cut; _orig["cint"]=cq.Compound.intersect      # Compound は独自の cut / intersect を持つ
    def ccut(self,*a,**k): return _like(_orig["ccut"](self,*a,**k),self)
    def cint(self,*a,**k): return _like(_orig["cint"](self,*a,**k),self)
    S.fuse=mkfuse("fuse"); cq.Compound.fuse=mkfuse("cfuse"); cq.Compound.cut=ccut; cq.Compound.intersect=cint
    torus=cq.Solid.makeTorus.__func__
    def makeTorus(cls,r1,r2,pnt=None,dir=None,**k):          # けん引の輪は8角の管として数える
        s=torus(cls,r1,r2,pnt,dir,**k); c=pnt; d=dir.normalized()
        u=d.cross(cq.Vector(1,0,0) if abs(d.x)<.9 else cq.Vector(0,0,1)).normalized(); w=d.cross(u)
        q=[(c+u*(r1*math.cos(i*math.pi/4))+w*(r1*math.sin(i*math.pi/4))).toTuple() for i in range(9)]
        return _set(s,[(a,b,float(r2)) for a,b in zip(q,q[1:])])
    cq.Solid.makeTorus=classmethod(makeTorus)
    def keep_self(n):
        def f(self,*a,**k): return _like(_orig[n](self,*a,**k),self)
        return f
    for n in ("cut","intersect","clean","Solids"):
        if n=="Solids":
            def solids(self):
                out=_orig["Solids"](self)
                for s in out: _like(s,self)
                return out
            S.Solids=solids
        else:
            setattr(S,n,keep_self(n))
    def clean(self,*a,**k):
        r=_like(_orig["clean"](self,*a,**k),self)
        if _m(self) and r.Volume()<.99*self.Volume(): CLEANS.append(dict(before=round(self.Volume()),after=round(r.Volume()),_recs=_m(self)))
        return r
    S.clean=clean
    for n in ("__add__","__or__"):
        def mk(f=getattr(S,n),n=n):
            def op(self,o): OPERATOR_UNIONS.append(n); return f(self,o)
            return op
        setattr(S,n,mk())
    def mirror(self,plane="XY",base=(0,0,0)):
        r=_orig["mirror"](self,plane,base)
        assert plane=="XZ" or not _t(self),"追跡は XZ の鏡写しだけに対応"
        flip=lambda p:(p[0],2*(base[1] if not hasattr(base,"y") else base.y)-p[1],p[2])
        return _set(r,[(flip(a),flip(b),rad) for a,b,rad in _t(self)],_m(self))
    S.mirror=mirror
    def rotate(self,a,b,deg):
        r=_orig["rotate"](self,a,b,deg); t=_t(self)
        if t:
            def turn(p):
                v=_orig["rotate"](cq.Vertex.makeVertex(*p),a,b,deg).Center(); return (v.x,v.y,v.z)
            _set(r,[(turn(x),turn(y),rad) for x,y,rad in t],_m(self))
        else: _set(r,(),_m(self))
        return r
    S.rotate=rotate
    mk=cq.Compound.makeCompound.__func__
    def makeCompound(cls,items):
        items=list(items); return _like(mk(cls,items),*items)
    cq.Compound.makeCompound=classmethod(makeCompound)
    cyl=geom.cyl
    def cyl2(p0,p1,r): return _set(cyl(p0,p1,r),[(tuple(map(float,p0)),tuple(map(float,p1)),float(r))])
    geom.cyl=cyl2
    if hasattr(geom,"sweep_tube"):
        sw=geom.sweep_tube
        def sweep2(pts,r):
            s=sw(pts,r); L=sum((cq.Vector(*b)-cq.Vector(*a)).Length for a,b in zip(pts,pts[1:]))
            SWEEPS.append(dict(pts=[list(p) for p in pts],radius=r,expected=round(math.pi*r*r*L),actual=round(s.Volume()),ratio=round(s.Volume()/(math.pi*r*r*L),4),solids=len(s.Solids()),valid=bool(s.isValid())))
            return _set(s,[(tuple(map(float,a)),tuple(map(float,b)),float(r)) for a,b in zip(pts,pts[1:])])
        geom.sweep_tube=sweep2
    bent=geom.bent
    def bent2(pts,r):
        return _set(bent(pts,r),[(tuple(map(float,a)),tuple(map(float,b)),float(r)) for a,b in zip(pts,pts[1:])])
    geom.bent=bent2
    part=K.part
    def part2(name,group,stage,color,shape,mat="paint"):
        p=part(name,group,stage,color,shape,mat)
        REG[name]=list(_t(shape))
        for m in _m(shape): m.setdefault("parts",[]).append(name)
        return p
    K.part=part2
