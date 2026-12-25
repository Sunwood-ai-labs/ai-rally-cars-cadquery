"""studio.py : CadQueryの記録(mesh.npz, parts.json)をBlenderのスタジオに置く共通部品"""
import bpy,json,math,re,rig,numpy as np
from mathutils import Vector,Matrix
ROOT=str(__import__("pathlib").Path(__file__).resolve().parents[1]).replace("\\","/")+"/"; sc=bpy.context.scene; DEVICE=__import__("os").environ.get("DEVICE","OPTIX")   # OPTIX, CUDA, HIP, METAL, ONEAPI, CPU
lin=lambda h:[(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[k:k+2],16)/255 for k in(1,3,5))]
OUT=re.compile("^(body|door_|hood|trunk|roof|glass|livery|aero)"); MATS={}
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)
def P(nt,**k):
    n=nt.nodes.new("ShaderNodeBsdfPrincipled")
    for a,v in k.items(): n.inputs[a.replace("_"," ")].default_value=v
    return n
def mat(m,h,outer=False,glow=1.):
    """素材。outer=True は走査面(SCAN_X)より前だけ見え、GHOSTで透ける"""
    key=(m,h,outer)
    if key in MATS: return MATS[key]
    M=bpy.data.materials.new("_".join(map(str,key))); M.use_nodes=True; nt=M.node_tree; nt.nodes.clear(); L=nt.links; o=nt.nodes.new("ShaderNodeOutputMaterial"); c=(*lin(h),1); lum=sum(c[:3])/3
    if m=="paint": b=P(nt,Base_Color=c,Metallic=.0 if lum<.03 or lum>.6 else .35,Roughness=.38,Coat_Weight=1.,Coat_Roughness=.035)
    elif m=="gloss": b=P(nt,Base_Color=c,Roughness=.22,Coat_Weight=1.,Coat_Roughness=.03)
    elif m=="metal": b=P(nt,Base_Color=c,Metallic=1.,Roughness=.27)
    elif m=="rubber": b=P(nt,Base_Color=c,Roughness=.72)
    elif m=="fabric": b=P(nt,Base_Color=c,Roughness=.92,Sheen_Weight=.35)
    elif m=="plastic": b=P(nt,Base_Color=c,Roughness=.48)
    elif m=="carbon": b=P(nt,Base_Color=c,Roughness=.34,Coat_Weight=.7,Coat_Roughness=.08)
    elif m=="light": b=P(nt,Base_Color=c,Roughness=.3,Emission_Color=c,Emission_Strength=1.); b.name="LAMP"
    else:   # 薄いガラス: 透過 + 斜めほど強い反射
        t=nt.nodes.new("ShaderNodeBsdfTransparent"); k=.62 if m=="glass" else .92; t.inputs[0].default_value=[k+(1-k)*.25*x for x in c[:3]]+[1] if m=="glass" else [.55+.45*x for x in c[:3]]+[1]
        g=nt.nodes.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value=.02; f=nt.nodes.new("ShaderNodeFresnel"); f.inputs[0].default_value=1.45; b=nt.nodes.new("ShaderNodeMixShader"); L.new(f.outputs[0],b.inputs[0]); L.new(t.outputs[0],b.inputs[1]); L.new(g.outputs[0],b.inputs[2])
    out=b.outputs[0]
    if outer:
        G=group(); g=nt.nodes.new("ShaderNodeGroup"); g.node_tree=G; L.new(out,g.inputs[0]); out=g.outputs[0]
    L.new(out,o.inputs[0]); MATS[key]=M; return M
def group():
    if "SCAN" in bpy.data.node_groups: return bpy.data.node_groups["SCAN"]
    G=bpy.data.node_groups.new("SCAN","ShaderNodeTree"); G.interface.new_socket("S",in_out="INPUT",socket_type="NodeSocketShader"); G.interface.new_socket("S",in_out="OUTPUT",socket_type="NodeSocketShader"); N,L=G.nodes,G.links; i=N.new("NodeGroupInput"); o=N.new("NodeGroupOutput")
    geo=N.new("ShaderNodeNewGeometry"); sx=N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"],sx.inputs[0]); v=N.new("ShaderNodeValue"); v.name="SCAN_X"; v.outputs[0].default_value=9.
    d=N.new("ShaderNodeMath"); d.operation="SUBTRACT"; L.new(v.outputs[0],d.inputs[0]); L.new(sx.outputs[0],d.inputs[1])     # >0 見える
    vis=N.new("ShaderNodeMath"); vis.operation="GREATER_THAN"; vis.inputs[1].default_value=0; L.new(d.outputs[0],vis.inputs[0])
    ed=N.new("ShaderNodeMath"); ed.operation="LESS_THAN"; ed.inputs[1].default_value=.012; L.new(d.outputs[0],ed.inputs[0])
    em=N.new("ShaderNodeEmission"); em.name="EDGE"; em.inputs[1].default_value=9.
    lw=N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.22; ge=N.new("ShaderNodeEmission"); ge.name="GHOSTC"; ge.inputs[0].default_value=(.75,.85,1,1); tr=N.new("ShaderNodeBsdfTransparent"); gm=N.new("ShaderNodeMixShader"); pw=N.new("ShaderNodeMath"); pw.operation="MULTIPLY"; pw.name="GHOSTK"; pw.inputs[1].default_value=.32; L.new(lw.outputs["Facing"],pw.inputs[0]); L.new(pw.outputs[0],gm.inputs[0]); L.new(tr.outputs[0],gm.inputs[1]); L.new(ge.outputs[0],gm.inputs[2])
    a=N.new("ShaderNodeMixShader"); L.new(ed.outputs[0],a.inputs[0]); L.new(i.outputs[0],a.inputs[1]); L.new(em.outputs[0],a.inputs[2])
    b=N.new("ShaderNodeMixShader"); L.new(vis.outputs[0],b.inputs[0]); L.new(gm.outputs[0],b.inputs[1]); L.new(a.outputs[0],b.inputs[2]); L.new(b.outputs[0],o.inputs[0]); return G
def load(d):
    z=np.load(d+"/mesh.npz"); j=json.load(open(d+"/parts.json",encoding="utf8")); return j,z["P"].reshape(-1,3,3)/1000.,z["N"].astype(np.float32).reshape(-1,3,3),z["I"].reshape(-1,3)[:,0]
def obj(name,V,N,mats,mi=None):
    v,inv=np.unique(np.round(V.reshape(-1,3),6),axis=0,return_inverse=True); T=inv.reshape(-1,3); g=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]); S=np.sort(T,1); _,u=np.unique(S,axis=0,return_index=True); w=np.zeros(len(T),bool); w[u]=1; g&=w; inv=T[g]; N=N[g]; mi=None if mi is None else mi[g]; n=len(inv); me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set("co",v.astype("f4").ravel()); me.loops.add(n*3); me.loops.foreach_set("vertex_index",inv.ravel().astype("i4")); me.polygons.add(n); me.polygons.foreach_set("loop_start",np.arange(0,n*3,3,dtype="i4"))
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index",mi.astype("i4"))
    me.polygons.foreach_set("use_smooth",np.ones(n,bool)); me.update(calc_edges=True); M=N.reshape(-1,3); M=M/np.maximum(np.linalg.norm(M,axis=1,keepdims=True),1e-9)
    if len(me.loops)==len(M): me.normals_split_custom_set(M.tolist())
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
def car(d,split=True,outer=None):
    j,V,N,I=load(d); O=[]; X=[]; isout=outer or (lambda p:bool(OUT.match(p['group'])))
    if split:
        for q,p in enumerate(j["parts"]):
            k=I==q; W=rig.pieces(p["name"],V[k]) if p["name"] in rig.SPLIT else [slice(None)]; p["obj"]=len(O); O.append(obj(p["name"],V[k][W[0]],N[k][W[0]],[mat(p["mat"],p["color"],isout(p))])); X+=[(p,V[k][m],N[k][m],i+1) for i,m in enumerate(W[1:])]
        for p,v,n,i in X: j["parts"].append({**p,"name":f"{p['name']}#{i}"}); O.append(obj(f"{p['name']}#{i}",v,n,[mat(p["mat"],p["color"],isout(p))]))
        return j,O
    ks=sorted({(p["mat"],p["color"],isout(p)) for p in j["parts"]}); mp=np.array([ks.index((p["mat"],p["color"],isout(p))) for p in j["parts"]]); return j,[obj("CAR",V,N,[mat(*k) for k in ks],mp[I])]
def area(n,loc,to,sx,sy,w,col=(1,1,1)):
    l=bpy.data.lights.new(n,"AREA"); l.shape="RECTANGLE"; l.size,l.size_y,l.energy,l.color=sx,sy,w,col; o=bpy.data.objects.new(n,l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
def world(c,s=1.,refl=None):
    w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; b=[n for n in w.node_tree.nodes if n.type=="BACKGROUND"][0]; b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=s
    if refl is not None:   # 画面に写る背景と、車に映り込む明るさを分ける
        nt=w.node_tree; o=[n for n in nt.nodes if n.type=="OUTPUT_WORLD"][0]; b2=nt.nodes.new("ShaderNodeBackground"); b2.inputs[0].default_value=(*c,1); b2.inputs[1].default_value=refl; lp=nt.nodes.new("ShaderNodeLightPath"); x=nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"],x.inputs[0]); nt.links.new(b2.outputs[0],x.inputs[1]); nt.links.new(b.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs[0])
    return w
def floor(col,rough,far,spec=.5):
    """床。遠くは背景の色へ溶かす（地平線を出さない）"""
    m=bpy.data.materials.new("FLOOR"); m.use_nodes=True; nt=m.node_tree; b=[n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"][0]; o=[n for n in nt.nodes if n.type=="OUTPUT_MATERIAL"][0]; b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Specular IOR Level"].default_value=spec
    g=nt.nodes.new("ShaderNodeNewGeometry"); l=nt.nodes.new("ShaderNodeVectorMath"); l.operation="LENGTH"; r=nt.nodes.new("ShaderNodeMapRange"); r.interpolation_type="SMOOTHSTEP"; r.inputs[1].default_value,r.inputs[2].default_value=3.2,11.; e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*far,1); x=nt.nodes.new("ShaderNodeMixShader"); L=nt.links; L.new(g.outputs["Position"],l.inputs[0]); L.new(l.outputs["Value"],r.inputs[0]); L.new(r.outputs[0],x.inputs[0]); L.new(b.outputs[0],x.inputs[1]); L.new(e.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0])
    me=bpy.data.meshes.new("F"); s=80; me.from_pydata([(-s,-s,0),(s,-s,0),(s,s,0),(-s,s,0)],[],[(0,1,2,3)]); me.materials.append(m); o=bpy.data.objects.new("FLOOR",me); sc.collection.objects.link(o); return o
def dark():
    B=(.0045,.005,.0065); world(B); floor((.011,.011,.013),.36,B,.26)
    return dict(TOP=area("TOP",(-.2,0,4.0),(-.2,0,0),4.6,.7,190),SIDE_L=area("SIDE_L",(1.2,5.2,1.7),(0,0,.6),5.5,.3,120),SIDE_R=area("SIDE_R",(0,-5.4,2.),(0,0,.6),6.,.5,170,(.82,.9,1.)),BACK=area("BACK",(-6.5,0,2.6),(0,0,.8),4.,.6,200,(.8,.88,1.)),NOSE=area("NOSE",(7.,1.8,2.2),(1.2,0,.5),2.6,.4,55),CAB=area("CAB",(-.1,0,1.12),(-.2,0,0),.7,.5,3.))
def light():
    B=(.80,.81,.82); world(B,1.,.38); floor((.70,.71,.72),.5,B,.3); return dict(TOP=area("TOP",(0,0,5),(0,0,0),6,3,300),SIDE_L=area("SIDE_L",(2,6,3),(0,0,.5),5,1.6,230),SIDE_R=area("SIDE_R",(0,-6,3),(0,0,.5),5,1.6,60),CAB=area("CAB",(-.1,0,1.12),(-.2,0,0),.7,.5,6.))
def camera():
    c=bpy.data.cameras.new("C"); o=bpy.data.objects.new("C",c); sc.collection.objects.link(o); sc.camera=o; c.sensor_width=36; c.clip_start=.02; return o
def aim(o,e,t,lens): o.location=e; o.rotation_euler=(Vector(t)-Vector(e)).to_track_quat("-Z","Y").to_euler(); o.data.lens=lens
def engine(kind,spp=64,res=(1920,1080)):
    r=sc.render; r.resolution_x,r.resolution_y=res; r.resolution_percentage=int(__import__("os").environ.get("PCT","100")); r.fps=30; r.image_settings.file_format="JPEG"; r.image_settings.quality=95; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; r.film_transparent=False
    if kind=="C":
        r.engine="CYCLES"; p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="NONE" if DEVICE=="CPU" else DEVICE; p.refresh_devices()
        for d in p.devices: d.use=d.type==DEVICE
        c=sc.cycles; c.device="CPU" if DEVICE=="CPU" else "GPU"; c.samples=spp; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser="OPTIX" if DEVICE=="OPTIX" else "OPENIMAGEDENOISE"; c.max_bounces=6; c.transparent_max_bounces=24; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False; r.use_persistent_data=True
    else:
        r.engine="BLENDER_EEVEE_NEXT"; e=sc.eevee; e.taa_render_samples=spp; e.use_raytracing=True; e.ray_tracing_options.resolution_scale="1"
