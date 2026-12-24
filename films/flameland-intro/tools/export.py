import sys; S0=sys.argv[1]; OUTF=sys.argv[2]; sys.path.insert(0,S0); exec(open(S0+'/avatar.py').read())
sk=json.load(open(D+'rigs/default.mhskel')); B=sk['bones']; JV={k:V[v].mean(0) for k,v in sk['joints'].items()}
face=('levator','oculi','oris','orbicularis','risorius','temporalis','special','tongue','eye.','jaw','breast')
keep=[b for b in B if not any(q in b for q in face)]+['jaw','orbicularis03.L','orbicularis03.R']
def up1(b):
    while b not in keep: b=B[b]['parent']
    return b
order=[]
def visit(b):
    if b in order: return
    p=B[b]['parent']
    if p is not None: p=up1(p); visit(p)
    order.append(b)
for b in keep: visit(b)
ix={b:i for i,b in enumerate(order)}; bones=[[b.replace('.','_'),(ix[up1(B[b]['parent'])] if B[b]['parent'] else -1),[round(float(x),5) for x in JV[B[b]['head']]],[round(float(x),5) for x in JV[B[b]['tail']]]] for b in order]
def wts(i):
    r=defaultdict(float)
    for b,w in BN[int(i)].items(): r[ix[up1(b)]]+=w
    t=sum(r.values()); return {b:w/t for b,w in r.items()} if t else {ix['head']:1}
from mathutils.kdtree import KDTree
def near_w(m,refs):
    pts=[(p,wts(s_)) for n in refs for p,s_ in zip(OUT[n].v,OUT[n].src)]; kd=KDTree(len(pts)); [kd.insert(tuple(p),i) for i,(p,_) in enumerate(pts)]; kd.balance(); r=[]
    for p in m.v:
        q=defaultdict(float)
        for _,i,d in kd.find_n(tuple(p),4):
            for b,w in pts[i][1].items(): q[b]+=w/(d+.03)
        t=sum(q.values()); r.append({b:w/t for b,w in q.items()})
    return r
REF=dict(lapel=['coat'],blapel=['blazer'],ccollar=['coat'],bcollar=['blazer'],collar=['shirt'],knot=['shirt'],tie=['shirt'],belt=['coat'],buttons=['coat','blazer'],soles=['boots'])
RIGID=('hair','scalp','brows'); LV=dict(head=1,hands=1,coat=1,blazer=1,trousers=1,boots=1,shirt=1,lapel=1,blapel=1,ccollar=1,bcollar=1,collar=1,knot=2,tie=1,belt=1,cuffs=1,soles=0,buttons=0)
SOL=dict(coat=.05,lapel=.04,blapel=.03,ccollar=.05,bcollar=.03,collar=.03,cuffs=.03,blazer=.03)
bpy.ops.wm.read_factory_settings(use_empty=True); sc_=bpy.context.scene
allv=[];allf=[]
for n in('head','hands','coat','blazer','shirt','trousers','boots','collar','ccollar','lapel','scalp'):
    k=len(allv); allv+= [tuple(p) for p in OUT[n].v]; allf+=[[i+k for i in f] for f in OUT[n].f]
AT=BVHTree.FromPolygons(allv,allf); dirs=[]; 
for i in range(26): z=1-(i+.5)/26; r=math.sqrt(1-z*z); a=i*gold; dirs.append((r*math.cos(a),r*math.sin(a),z))
def ao(P,N,R=1.4):
    o=np.ones(len(P))
    for i,(p,n) in enumerate(zip(P,N)):
        n=Vector(n); t=n.orthogonal().normalized(); b=n.cross(t); q=Vector(p)+n*.035; h=0
        for x,y,z in dirs:
            r=AT.ray_cast(q,t*x+b*y+n*z,R)
            if r[0]: h+=1-r[3]/R*.6
        o[i]=max(.12,1-h/26*1.15)
    return o
blob=bytearray(); parts={}
def put(a): 
    while len(blob)%4: blob.append(0)
    o=len(blob); blob.extend(a.tobytes()); return o
for n,m in OUT.items():
    if n in('eye_l','eye_r'): continue
    if n in RIGID: P=m.v; T3=[[f[0],f[i],f[i+1]] for f in m.f for i in range(1,len(f)-1)]; tri=np.array(T3); NM=normals(m); WT=None
    else:
        w=[wts(i) for i in m.src] if m.src is not None and n not in REF else near_w(m,REF[n]); me=bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in m.v],[],m.f); o=bpy.data.objects.new(n,me); sc_.collection.objects.link(o)
        for b in range(len(order)): o.vertex_groups.new(name=str(b))
        for i,q in enumerate(w):
            for b,x in q.items(): o.vertex_groups[b].add([i],x,'REPLACE')
        if n in SOL: md=o.modifiers.new('t','SOLIDIFY'); md.thickness=SOL[n]; md.offset=-1; md.use_even_offset=False
        if LV.get(n,0): md=o.modifiers.new('s','SUBSURF'); md.levels=LV[n]; md.boundary_smooth='PRESERVE_CORNERS'
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); P=np.array([v.co[:] for v in e.vertices]); tri=np.array([t.vertices[:] for t in e.loop_triangles]); q=Mesh(P,tri); NM=np.array([v.normal[:] for v in e.vertices])
        WT=np.zeros((len(P),4),np.float32); WI=np.zeros((len(P),4),np.uint8)
        for i,v in enumerate(e.vertices):
            g=sorted([(x.weight,x.group) for x in v.groups],reverse=True)[:4]; t=sum(x for x,_ in g) or 1
            for k,(x,b) in enumerate(g): WT[i,k]=x/t; WI[i,k]=b
    # head normals can come out flipped on open parts: point them away from the body axis
    A=ao(P,NM) if n not in('hair','brows','lashes','buttons') else np.ones(len(P))
    X=np.zeros(len(P))                 # spare channel: hair tone / beard shadow
    if n=='hair': X=np.array(hu); dd=np.array([HT.find_nearest(Vector(p))[3] for p in P[::5]]).repeat(5)[:len(P)]; A=np.clip(.30+dd*2.6,.3,1)
    if n=='head':
        X=np.array([dens(*p) if p[2]>.2 else 0 for p in P])
    parts[n]=dict(n=len(P),t=len(tri),pos=put(P.astype(np.float32)),nor=put(NM.astype(np.float32)),aox=put(np.stack([A,X],1).astype(np.float32)),idx=put(tri.astype(np.uint32)))
    if WT is not None: parts[n]['wt']=put(WT); parts[n]['wi']=put(WI)
eyes=[]
for s_ in 'lr': q=OUT['eye_'+s_].v; eyes.append([((q.min(0)+q.max(0))/2).round(4).tolist(),round(float((q.max(0)-q.min(0)).max()/2),4)])
import os; os.makedirs(os.path.dirname(OUTF),exist_ok=True); open(OUTF+'.bin','wb').write(blob); json.dump(dict(bones=bones,parts=parts,eyes=eyes,mouth=[MY,LIP],floor=float(OUT['soles'].v[:,1].min())),open(OUTF+'.json','w'),separators=(',',':'))
print(len(blob)/1e6,'MB',{k:(p['n'],p['t']) for k,p in parts.items()},'bones',len(bones),eyes)
