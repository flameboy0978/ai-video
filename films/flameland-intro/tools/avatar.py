# Builds the avatar: CC0 MakeHuman base, tailored clothes, sculpted hair. Units: decimetres, y up, z forward.
import sys, numpy as np, math; sys.path.insert(0,'.'); from mh import *
from collections import defaultdict, Counter
import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
rs=np.random.RandomState(7)
V,F,G,UV,FU=human()
W=json.load(open(D+'rigs/default_weights.mhw'))['weights']; BN=defaultdict(dict)
for b,l in W.items():
    for i,w in l: BN[i][b]=w
V0=V; V=lower(V,G,F,BN)
J=lambda n: joint(V,G,F,'joint-'+n)
class Mesh:
    def __init__(s,v,f,src=None,uv=None): s.v=np.array(v,float); s.f=[list(x) for x in f]; s.src=src; s.uv=uv   # src: base vertex per vertex, for skin weights
def sub(faces,uvs=None):
    ids=sorted({i for f in faces for i in f}); m={a:i for i,a in enumerate(ids)}; return Mesh(V[ids],[[m[i] for i in f] for f in faces],np.array(ids),uvs)
def nbrs(m):
    N=[set() for _ in m.v]
    for f in m.f:
        for a,b in zip(f,f[1:]+f[:1]): N[a].add(b); N[b].add(a)
    return N
def bedges(m):
    c=Counter(tuple(sorted(e)) for f in m.f for e in zip(f,f[1:]+f[:1])); return [e for e,n in c.items() if n==1]
def normals(m):
    n=np.zeros_like(m.v)
    for f in m.f:
        p=m.v[f]; k=np.cross(p[2%len(f)]-p[0],p[-1]-p[1]); 
        for i in f: n[i]+=k
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def smooth(m,it,w=.5,mask=None):
    N=nbrs(m); B=defaultdict(set)
    for a,b in bedges(m): B[a].add(b); B[b].add(a)
    for _ in range(it):
        q=m.v.copy()
        for i,n in enumerate(N):
            k=B[i] if i in B else n
            if k: q[i]=m.v[i]+(m.v[list(k)].mean(0)-m.v[i])*w*(1 if mask is None else mask[i])
        m.v=q
def offset(m,d): m.v=m.v+normals(m)*(d if np.isscalar(d) else np.asarray(d)[:,None])
def compact(m):
    ids=sorted({i for f in m.f for i in f}); k={a:i for i,a in enumerate(ids)}; m.v=m.v[ids]; m.f=[[k[i] for i in f] for f in m.f]; m.src=m.src[ids] if m.src is not None else None; return m
def bvh(m): return BVHTree.FromPolygons([tuple(p) for p in m.v],m.f)
OUT={}
TF=[f for f,g in zip(F,G) if g=='helper-tights']; SF=[f for f,g in zip(F,G) if g=='helper-skirt']
ti=np.array(sorted({i for f in TF for i in f})); skm=sub(SF); ring=[i for e in bedges(skm) for i in e]; ring=sorted({i for i in ring if skm.v[i][1]>-2}); near={int(skm.src[i]):int(ti[np.argmin(np.linalg.norm(V[ti]-skm.v[i],axis=1))]) for i in ring}
EF=defaultdict(list); TN=defaultdict(set)
for k,f in enumerate(TF):
    for e in zip(f,f[1:]+f[:1]): EF[tuple(sorted(e))].append(k); TN[e[0]].add(e[1]); TN[e[1]].add(e[0])
import heapq
def path(a,b):
    D0={a:0}; P={}; h=[(0,a)]
    while h:
        d,i=heapq.heappop(h)
        if i==b: break
        if d>D0[i]: continue
        for j in TN[i]:
            q=d+np.linalg.norm(V[i]-V[j])
            if q<D0.get(j,1e9): D0[j]=q; P[j]=i; heapq.heappush(h,(q,j))
    r=[b]
    while r[-1]!=a: r.append(P[r[-1]])
    return r
BL=set(); multi=0
rs_=set(ring)
for x,y_ in bedges(skm):
    if x in rs_ and y_ in rs_:
        p=path(near[int(skm.src[x])],near[int(skm.src[y_])]); multi+=len(p)!=2
        for e in zip(p,p[1:]): BL.add(tuple(sorted(e)))
seed=max(range(len(TF)),key=lambda k:V[TF[k]].mean(0)[1]); UP={seed}; st=[seed]
while st:
    f=TF[st.pop()]
    for e in zip(f,f[1:]+f[:1]):
        e=tuple(sorted(e))
        if e in BL: continue
        for k in EF[e]:
            if k not in UP: UP.add(k); st.append(k)
print('ring',len(ring),'non-edge steps',multi,'upper',len(UP),'of',len(TF))
up=[TF[k] for k in sorted(UP)]; low=[TF[k] for k in range(len(TF)) if k not in UP]
W=json.load(open(D+'rigs/default_weights.mhw'))['weights']; BN=defaultdict(dict)
for b,l in W.items():
    for i,w in l: BN[i][b]=w
armw=np.zeros(len(V))
for i in BN:
    armw[i]=sum(w for b,w in BN[i].items() if any(q in b for q in('upperarm','lowerarm','wrist','shoulder01','finger','metacarpal')))
SHY=J('l-shoulder')[1]
# ---------- body parts that show
handf=[k for k,(f,g) in enumerate(zip(F,G)) if g=='body' and all(abs(V0[i][0])>4.35 and V0[i][1]<3.3 and V0[i][1]>0 for i in f)]
headf=[k for k,(f,g) in enumerate(zip(F,G)) if g=='body' and all(V[i][1]>5.2 and abs(V[i][0])<1.5 for i in f)]
OUT['hands']=sub([F[k] for k in handf],[FU[k] for k in handf]); OUT['head']=sub([F[k] for k in headf],[FU[k] for k in headf])
for s in 'lr': k=[i for i,g in enumerate(G) if g=='helper-%s-eye'%s]; OUT['eye_'+s]=sub([F[i] for i in k],[FU[i] for i in k])
ey_=V[[i for f,g in zip(F,G) if g=='helper-l-eye' for i in f]][:,1].mean(); lk=[k for k,g in enumerate(G) if 'eyelashes' in g and V[F[k]].mean(0)[1]>ey_+.02]; OUT['lashes']=sub([F[k] for k in lk])
# ---------- trousers and boots
tr=sub([f for f in low if V[f].mean(0)[1]>-7.25]); smooth(tr,6); offset(tr,.11+.11*np.clip((-1-tr.v[:,1])/5,0,1)); smooth(tr,3)
a=np.arctan2(tr.v[:,2],tr.v[:,0]); tr.v+=normals(tr)*(.035*np.sin(tr.v[:,1]*5.2+a*2)*np.exp(-((tr.v[:,1]+3.1)/.8)**2)+.05*np.sin(tr.v[:,1]*7+a)*np.clip((-6.2-tr.v[:,1]),0,1))[:,None]; OUT['trousers']=tr
bt=sub([f for f in low if V[f].mean(0)[1]<-6.5]); smooth(bt,7); offset(bt,.15); t=np.clip((bt.v[:,2]-.9)/1.3,0,1); bt.v[:,1]-=t*.0; bt.v[:,2]+=t*t*.28; smooth(bt,2); fl=bt.v[:,1].min()+.10; bt.v[:,1]=np.maximum(bt.v[:,1],fl); OUT['boots']=bt
sv,sf=[],[]
for s in(-1,1):
    p=bt.v[(bt.v[:,0]*s>0)&(bt.v[:,1]<fl+.12)][:,[0,2]]; c=p.mean(0); K=40; o=[]
    for i in range(K):
        d=np.array([math.cos(i/K*2*math.pi),math.sin(i/K*2*math.pi)]); q=(p-c)@d; o.append(c+d*(np.sort(q)[-3:].mean()-.02))
    o=np.array(o); 
    for _ in range(3): o=(np.roll(o,1,0)+2*o+np.roll(o,-1,0))/4
    zmin=o[:,1].min(); heel=lambda z:.20 if z<zmin+.85 else .0; b=len(sv)
    for ly in range(4):
        for q in o: y=fl+.05 if ly<1 else fl-.10; y=[fl+.20,fl-.02,fl-.02,fl-.02][ly]; sv.append((c[0]+(q[0]-c[0])*(1 if ly<2 else .02),y,c[1]+(q[1]-c[1])*(1 if ly<2 else .02)))
    for ly in range(2):
        for i in range(K): j=(i+1)%K; sf.append([b+ly*K+i,b+ly*K+j,b+(ly+1)*K+j,b+(ly+1)*K+i])
    # heel block
    h=[q for q in o if q[1]<zmin+.95]; hc=np.mean(h,0); b=len(sv); H=20
    for y in(fl-.01,fl-.24):
        for i in range(H):
            an=i/H*2*math.pi; d=np.array([math.cos(an),math.sin(an)]); r=((np.array(h)-hc)@d).max(); q=hc+d*r*.97; sv.append((q[0],y,q[1]))
    sv.append((hc[0],fl-.24,hc[1]))
    for i in range(H): j=(i+1)%H; sf.append([b+i,b+j,b+H+j,b+H+i]); sf.append([b+H+i,b+H+j,b+2*H])
OUT['soles']=Mesh(sv,sf)
# ---------- shirt
sh=sub(up); smooth(sh,4); offset(sh,.06); hi=[f for f in sh.f if sh.v[f].mean(0)[1]<6.3 and armw[sh.src[f]].mean()<.35]; sh.f=hi; OUT['shirt']=compact(sh)
# ---------- open-front garments
def split(m,ylo,yhi):
    c=[i for i in range(len(m.v)) if abs(m.v[i][0])<.02 and m.v[i][2]>.2 and ylo<m.v[i][1]<yhi]; cp={}; v=list(m.v); src=list(m.src)
    for i in c: cp[i]=len(v); v.append(m.v[i].copy()); src.append(m.src[i])
    side=np.array([0.]*len(v)); f2=[]
    for f in m.f:
        x=np.mean([m.v[i][0] for i in f]); f2.append([cp[i] if (i in cp and x<0) else i for i in f])
    m.v=np.array(v); m.src=np.array(src); m.f=f2; s=np.sign(m.v[:,0]); 
    for i in c: s[i]=1; s[cp[i]]=-1
    m.side=s; m.edge=set(c)|set(cp.values()); return m
def part(m,w,fall=1.1):
    fr=np.clip((m.v[:,2]-.0)/.6,0,1)*(1-np.clip(armw[m.src]*1.5,0,1)); ww=np.array([w(y) for y in m.v[:,1]]); m.v[:,0]+=m.side*ww*np.exp(-np.abs(m.v[:,0])/fall)*fr
I=lambda pts:(lambda y:float(np.interp(y,[p[0] for p in pts],[p[1] for p in pts])))
bz=sub([f for f in up if armw[f].mean()<.35]+[[near.get(i,i) for i in f] for f in SF if V[f].mean(0)[1]>.4]); smooth(bz,8); offset(bz,.115); split(bz,-9,9); part(bz,I([(0,.35),(1.2,.12),(2.2,-.01),(2.9,-.01),(6.4,.95)])); smooth(bz,1); OUT['blazer']=bz
yb=min(V[skm.src][:,1]); HEM=-4.75
el=J('l-elbow'); wr=J('l-hand'); d=(el-wr)/np.linalg.norm(el-wr)
def along(p): x=np.array([abs(p[0]),p[1],p[2]]); return (x-wr)@d
ct=sub(up+[[near.get(i,i) for i in f] for f in SF])
isk=np.array([i in set(skm.src) for i in ct.src]); print('coat verts',len(ct.v),'boundary',len(bedges(ct)))
y=ct.v[:,1].copy(); k=isk; ct.v[k,1]=2.12+(y[k]-2.12)*(HEM-2.12)/(yb-2.12) if yb<2 else y[k]
al=np.array([along(V[i]) for i in ct.src]); AW_=np.clip(armw[ct.src],0,1); smooth(ct,14,mask=np.where(AW_>.9,np.clip((al-.1)/1.2,0,1)*.8,1)); sl=np.clip(armw[ct.src]*1.6,0,1); 
dn=np.clip((2.4-ct.v[:,1])/6,0,1); offset(ct,.25*(1-sl)+.155*sl)
c=ct.v[:,[0,2]]-np.array([0,.15]); ct.v[:,[0,2]]+=c/np.maximum(np.linalg.norm(c,axis=1,keepdims=True),.01)*(-dn*(1-sl)*.10)[:,None]
AW_=np.clip(armw[ct.src],0,1); smooth(ct,4,mask=np.where(AW_>.9,np.clip((al-.1)/1.2,0,1)*.8,1)); split(ct,-9,9); sl=np.clip(armw[ct.src]*1.6,0,1); dn=np.clip((2.4-ct.v[:,1])/6,0,1); part(ct,I([(-4,1.25),(0,.95),(1.6,.62),(2.4,.52),(6.4,1.2)]),1.5)
a=np.arctan2(ct.v[:,0],ct.v[:,2]); n=normals(ct); ct.v+=n*((.10*np.sin(a*7+.6)+.05*np.sin(a*13+ct.v[:,1]*.4))*dn**1.3*(1-sl))[:,None]*1.0
# sleeves: folds around the elbow
el=J('l-elbow'); e=np.abs(ct.v[:,1]-el[1]); q=np.abs(ct.v[:,0]); ct.v+=n*(sl*(.045*np.sin((q-ct.v[:,1])*6.5+np.arctan2(ct.v[:,2],ct.v[:,1]-el[1]))*np.exp(-(e/1.1)**2)+.02*np.sin((q-ct.v[:,1])*11)))[:,None]
# square the shoulders a touch
s=np.exp(-((np.abs(ct.v[:,0])-1.95)/.5)**2)*np.clip((ct.v[:,1]-5.2)/.4,0,1); ct.v[:,1]+=.16*s; ct.v[:,0]+=np.sign(ct.v[:,0])*.10*np.exp(-((ct.v[:,1]-5.35)/.65)**2)*np.clip((np.abs(ct.v[:,0])-.9)/.9,0,1); sl2=np.clip(armw[ct.src]*1.6,0,1); ct.v[:,0]+=np.sign(ct.v[:,0])*(1-sl2)*.12*np.exp(-((ct.v[:,1]-2.7)/1.3)**2)*np.clip(np.abs(ct.v[:,0])/1.2,0,1); OUT['coat']=ct
ct.f=[f for f in ct.f if not(np.mean([sl[i] if i<len(sl) else 0 for i in f])>.5 and np.mean([along(ct.v[i]) for i in f])<-.02)]; 
cf=sub([f for f in up if abs(V0[f].mean(0)[0])>3.6 and np.mean([along(V[i]) for i in f])<.8]); offset(cf,.085); OUT['cuffs']=cf
cut=lambda p,rx,rz:p[1]>5.3 and (p[0]/rx)**2+((p[2]-.28)/rz)**2<1
ct.f=[f for f in ct.f if not cut(ct.v[f].mean(0),.93,1.0)]; bz.f=[f for f in bz.f if not cut(bz.v[f].mean(0),.98,.98)]
T=bvh(ct); TB=bvh(bz); TS=bvh(OUT['shirt'])
# edge curve of an open garment, bottom to neck
def edge(m,s):
    e=[i for i in m.edge if m.side[i]==s and any(i in f for f in m.f)]; e.sort(key=lambda i:m.v[i][1]); return m.v[e]
def drape(P,tree,h):
    q,n,_,_=tree.find_nearest(Vector(P)); 
    if n.dot(Vector((P[0],0,P[2]-.1)))<0: n=-n
    return np.array(q)+np.array(n)*h
def lapel(m,tree,y0,y1,width,h,name):
    v,f=[],[]
    for s in(1,-1):
        E=edge(m,s); ys=np.linspace(y0,y1,22); b=len(v); K=7
        for i,yy in enumerate(ys):
            u=i/21; p=np.array([np.interp(yy,E[:,1],E[:,k]) for k in range(3)]); w=width(u); 
            for k in range(K):
                t=k/(K-1); q=p+np.array([s*w*t,.10*t*u-.0,-.12*t*w]); r=drape(q,tree,h*(1+.9*math.sin(math.pi*t)*(1-u*.3)) if k else .02); 
                if k==0: r=p+np.array([-s*.03,0,.02+h*.6])
                v.append(r)
        for i in range(21):
            for k in range(K-1): q=[b+i*K+k,b+i*K+k+1,b+(i+1)*K+k+1,b+(i+1)*K+k]; f.append(q if s>0 else q[::-1])
    OUT[name]=Mesh(v,f)
lapel(ct,T,1.55,5.24,I([(0,.04),(.15,.40),(.74,.98),(.84,1.06),(.86,.62),(1,.46)]),.045,'lapel')
lapel(bz,TB,2.75,5.5,I([(0,.03),(.2,.30),(.72,.62),(.78,.64),(.80,.42),(1,.3)]),.032,'blapel')

hv=OUT['head'].v; q=hv[(np.abs(hv[:,1]-6.62)<.10)&(np.linalg.norm(hv[:,[0,2]]-[0,.1],axis=1)<1.3)]; NC=np.array([0,(q[:,2].min()+q[:,2].max())/2]); NR=np.array([(q[:,0].max()-q[:,0].min())/2,(q[:,2].max()-q[:,2].min())/2]); print('neck',NC,NR)
def collar(name,rx,rz,y,prof,gap,tilt,point,K=48,cz=0):
    """fold-over collar round the neck: prof = (outward, height) from the inside base over the fold to the outer edge; point drops and spreads the front tips"""
    v,f=[],[]; k=len(prof)
    for i in range(K+1):
        t=-1+2*i/K; a=t*(math.pi-gap)            # a=0 back, +-pi front
        o=np.array([math.sin(a),0,-math.cos(a)]); front=(1-math.cos(a))/2; tip=max(0,(abs(t)-.72)/.28)**1.6
        b=np.array([rx*math.sin(a),y+tilt*(1-front)-.0,NC[1]+cz-rz*math.cos(a)])
        for j,(q,h) in enumerate(prof):
            u=max(0,(j-k//2)/(k-1-k//2)); v.append(b+o*(q+u*tip*point[0])+np.array([0,h-u*tip*point[1],u*tip*point[2]]))
    for i in range(K):
        for j in range(k-1): f.append([i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j])
    OUT[name]=Mesh(v,f)
collar('collar',NR[0]-.055,NR[1]-.03,6.20,[(0,0),(.0,.16),(.01,.31),(.03,.36),(.075,.33),(.11,.20),(.15,.03),(.17,-.05)],.045,.26,(.03,.30,.06))
def notched(name,m,tree,y1,wide,h,back,grow_):
    """collar that folds over at the neck and lies on the garment, down to the top of the lapel"""
    v,f=[],[]; K=26; J_=9
    for s in(1,-1):
        E=edge(m,s); e=np.array([np.interp(y1,E[:,1],E[:,k]) for k in range(3)]); r1=math.hypot(e[0],e[2]-NC[1]); a1=math.atan2(abs(e[0]),-(e[2]-NC[1])); b0=len(v)
        for i in range(K+1):
            t=i/K; a=a1*t; k=t**1.5; rr=1/math.sqrt((math.sin(a)/(NR[0]+grow_))**2+(math.cos(a)/(NR[1]+grow_))**2); rr=rr+(r1-rr)*k; o=np.array([s*math.sin(a),0,-math.cos(a)]); F=np.array([0,back+(y1-back)*(t**1.35),NC[1]])+o*rr
            down=np.array([0,-1.,0]); out=o*(1-.35*k)+np.array([s*.55*k,0,0]); wd=wide*(1-.10*k)
            v.append(F-o*.05+down*.26); v.append(F-o*.035+down*.08); v.append(F+np.array([0,.02,0]))
            for j in range(1,J_-2):
                q=j/(J_-3); p=F+out*wd*q*(.72+.15*k)+down*wd*q*(.62-.30*k); r=drape(p,tree,h*(1+.8*math.sin(math.pi*q))); z=min(1,q*2.2); v.append((F+out*.06*q)*(1-z)+r*z)
        n=J_
        for i in range(K):
            for j in range(n-1): q=[b0+i*n+j,b0+i*n+j+1,b0+(i+1)*n+j+1,b0+(i+1)*n+j]; f.append(q if s>0 else q[::-1])
    OUT[name]=Mesh(v,f)
notched('ccollar',ct,T,5.22,.50,.05,6.30,.05)
notched('bcollar',bz,TB,5.35,.30,.035,6.18,.0)
# tie: knot and blade draped on the shirt
def slab(name,pts,wid,th,seg=8):
    v,f=[],[]; n=len(pts); 
    for i,p in enumerate(pts):
        for j in range(seg):
            a=j/seg*2*math.pi; ca,sa=math.cos(a),math.sin(a); v.append(np.array(p)+np.array([wid[i]*np.sign(ca)*abs(ca)**.6,0,th[i]*np.sign(sa)*abs(sa)**.6]))
    for i in range(n-1):
        for j in range(seg): j2=(j+1)%seg; f.append([i*seg+j,i*seg+j2,(i+1)*seg+j2,(i+1)*seg+j])
    v+= [np.array(pts[0]),np.array(pts[-1])]; b=n*seg
    for j in range(seg): j2=(j+1)%seg; f.append([b,j2,j]); f.append([b+1,(n-1)*seg+j,(n-1)*seg+j2])
    OUT[name]=Mesh(v,f)
def front(y,off,tree): h=tree.ray_cast(Vector((0,y,6)),Vector((0,0,-1))); return [0,y,(h[0][2] if h[0] else 1)+off]
kz=NC[1]+NR[1]+.10; slab('knot',[[0,6.27,kz-.04],[0,6.21,kz+.03],[0,6.09,kz+.07],[0,5.93,kz+.10],[0,5.86,kz+.08]],[.10,.21,.19,.13,.10],[.05,.10,.11,.09,.05])
ys=np.linspace(5.90,2.35,22); pz=[front(y,.05,TS) for y in ys]; pz[0][2]=kz+.05
for _ in range(4): pz=[pz[0]]+[[0,pz[i][1],max(pz[i][2],(pz[i-1][2]+pz[i+1][2])/2)] for i in range(1,len(pz)-1)]+[pz[-1]]
slab('tie',pz,[float(np.interp(y,[2.35,2.6,5.90],[.03,.29,.115])) for y in ys],[.035]*22)
# buttons, back belt
def disc(p,n,r,h,seg=14):
    n=np.array(n)/np.linalg.norm(n); a=np.cross(n,[0,1,0]); a/=np.linalg.norm(a); b=np.cross(n,a); v,f=[],[]
    for q,t in((r,0),(r,h),(r*.82,h*1.45),(r*.72,h*.8)):
        for i in range(seg): w=i/seg*2*math.pi; v.append(np.array(p)+n*t+(a*math.cos(w)+b*math.sin(w))*q)
    v.append(np.array(p)+n*h*.8)
    for l in range(3):
        for i in range(seg): j=(i+1)%seg; f.append([l*seg+i,l*seg+j,(l+1)*seg+j,(l+1)*seg+i])
    for i in range(seg): f.append([3*seg+i,3*seg+(i+1)%seg,4*seg])
    return v,f
bv,bf=[],[]
def button(p,n,r): v,f=disc(p,n,r,.05); k=len(bv); bv.extend(v); bf.extend([[i+k for i in x] for x in f])
E1=edge(ct,1); E2=edge(ct,-1)
for y in(1.35,.1,-1.15):
    for E_,s_ in((E1,1),(E2,-1)):
        if s_<0 and y!=1.35: continue
        p=np.array([np.interp(y,E_[:,1],E_[:,k]) for k in range(3)]); h=T.ray_cast(Vector((p[0]+s_*.24,y,6)),Vector((0,0,-1)))
        if h[0]: button(h[0],h[1] if h[1][2]>0 else -h[1],.13)
EB=edge(bz,-1)
for y in(2.45,1.75):
    h=TB.ray_cast(Vector((.10,y,6)),Vector((0,0,-1))); 
    if h[0]: button(h[0],h[1] if h[1][2]>0 else -h[1],.085)
v,f=[],[]; K=26
for i in range(K+1):
    x=-1.35+2.7*i/K; r=.25*min(1,math.sqrt(max(0,1-max(0,(abs(x)-1.15)/.2)**2))+.05)
    for j,(dy,off) in enumerate(((-1,0),(-1,.06),(-.8,.09),(.8,.09),(1,.06),(1,0))):
        h=T.ray_cast(Vector((x,2.55+dy*r,-6)),Vector((0,0,1))); v.append([x,2.55+dy*r,(h[0][2] if h[0] else -1)-off])
for i in range(K):
    for j in range(5): f.append([i*6+j,i*6+j+1,(i+1)*6+j+1,(i+1)*6+j])
OUT['belt']=Mesh(v,f)
for x in(-1.12,1.12): h=T.ray_cast(Vector((x,2.55,-6)),Vector((0,0,1))); button(np.array(h[0])-[0,0,.09],[0,0,-1],.12)
OUT['buttons']=Mesh(bv,bf)
# ---------- hair: tapered locks flowing from a parting, kept off the skull, with waves
HD=OUT['head']; HT=bvh(HD); HC=np.array([0,8.35,.25]); top=HD.v[:,1].max(); print('head top',top)
HX=max(abs(p[0]) for p in HD.v if p[1]>7.5); ear=[p for p in HD.v if p[1]>7.5 and abs(p[0])>HX-.10]; EY=np.mean(ear,0)[1]; EZ=np.mean(ear,0)[2]; print('ear',EY,EZ); eyeY=OUT['eye_l'].v[:,1].mean(); print('eye y',eyeY,'z',OUT['eye_l'].v[:,2].max())
def skull(d): h=HT.ray_cast(Vector(HC+np.array(d)*4),Vector(-np.array(d))); return np.array(h[0])
PX=.06; NS=16; STR=[]      # parting; points per strand; strands: (points, radius, tone)
def push(P,want):
    for i in range(1,len(P)):
        h=HT.find_nearest(Vector(P[i])); q=np.array(h[0]); n=np.array(h[1]); n=n if n@(q-HC)>0 else -n; e=(P[i]-q)@n
        if e<want: P[i]=P[i]+n*(want-e)
    return P
def guide(d,ly,rng):
    p=skull(d); n=p-HC; n/=np.linalg.norm(n); sd=1. if p[0]>PX+.05*math.sin(p[2]*7) else -1.; front=np.clip((p[2]-.15)/.8,0,1); top_=np.clip((p[1]-8.5)/.8,0,1); back=np.clip((-p[2]+.15)/.8,0,1)
    end=(eyeY-.30-.35*rng.rand())*front+(1-front)*(7.25+.35*rng.rand()+.25*(1-back)); L=np.clip((p[1]-end)*1.12+.55*top_+.25,.55,2.7)*(.72+.33*ly); want=.07+.24*ly*(.6+.4*top_); P=[p-n*.03]; ds=L/(NS-1); v=n*(.9*top_+.35)+np.array([sd*.25*top_,0,.15*front])
    for i in range(1,NS):
        u=i/(NS-1); q=P[-1]; o=q-HC; o/=np.linalg.norm(o)+1e-9; s_=np.clip(abs(q[0])/.9,0,1)
        f=np.array([sd*(.95-.75*s_)*(.45+.55*top_),-.25-1.1*s_-.9*back-.95*u,(.22*front-.30*(1-front))*(1-u)-.35*back*top_]); f-=o*(f@o)*(1 if u<.6 else .55); f/=np.linalg.norm(f)+1e-9
        v=v*.6+f*.55; v/=np.linalg.norm(v); r=q+v*ds; h=HT.find_nearest(Vector(r)); hp=np.array(h[0]); m_=np.array(h[1]); m_=m_ if m_@(hp-HC)>0 else -m_; e=(r-hp)@m_; w_=want*(1+.55*top_*math.sin(min(1,u*1.7)*math.pi))
        r=r+m_*np.clip(w_-e,-.05,.4)*(.9 if e<w_ else (.32 if r[1]>7.8 else .10)); P.append(r)
    P=np.array(P); T_=np.gradient(P,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9; O=P-HC; O/=np.linalg.norm(O,axis=1,keepdims=True); B_=np.cross(T_,O); u=np.linspace(0,1,NS)[:,None]; ph=2.6*math.sin(p[0]*3.7+1)+2.4*math.cos(p[2]*3.3)+p[1]*2+rng.normal(0,.9); k=L*rng.uniform(3.6,5.4); am=rng.uniform(.06,.14)*u**.8
    P=P+B_*np.sin(ph+u*k)*am+O*np.cos(ph*1.2+u*k*.9)*am*.75+O*(.16*(1-front)+.05)*u**4; return push(P,.04)
def hairy(p):
    if p[2]>.35: return p[1]>eyeY+.70-.22*min(1,abs(p[0])/.75)**2 or (p[2]<.75 and p[1]>eyeY+.0 and abs(p[0])>.70)
    return p[1]>EY+.20-.80*np.clip((EZ-.10-p[2])/.55,0,1.3)
N=1500; gold=math.pi*(3-math.sqrt(5)); GD=[]
for i in range(N):
    z=1-1.66*(i+.5)/N; r=math.sqrt(max(0,1-z*z)); a=i*gold; d=np.array([r*math.cos(a),z,r*math.sin(a)])+rs.normal(0,.025,3); d/=np.linalg.norm(d); p=skull(d)
    if hairy(p): GD.append((guide(d,rs.rand(),rs),rs.rand()))
u_=np.linspace(0,1,NS)[:,None]
def kids(P,tone,n,spread,rad):
    T_=np.gradient(P,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9; O=P-HC; O/=np.linalg.norm(O,axis=1,keepdims=True); B_=np.cross(T_,O)
    for _ in range(n):
        a=rs.uniform(0,6.283); q=math.sqrt(rs.rand())*spread; cl=1-.70*u_**1.1; w=rs.uniform(.80,1.04); f=rs.normal(0,.010)+0; k=int(NS)
        X=P+B_*(math.cos(a)*q*cl)+O*(math.sin(a)*q*cl*.6)+B_*np.sin(u_*rs.uniform(4,9)+rs.uniform(0,6))*.012*u_+O*f*u_
        x=np.linspace(0,min(1,w),NS)*(NS-1); X=np.stack([np.interp(x,np.arange(NS),X[:,c]) for c in range(3)],1); STR.append((X,rad*rs.uniform(.75,1.2),float(np.clip(tone*.6+rs.rand()*.4,0,1))))
KD=int(__import__('os').environ.get('KIDS','15'))
for P,tone in GD: kids(P,tone,KD,.085,.0064)
for q_ in range(16):      # loose strands that fall over the forehead
    x0=rs.uniform(-.42,.30); d=np.array([x0*.62,.80,.60]); d/=np.linalg.norm(d); p=skull(d); sd=1. if x0>.06 else -1.; L=rs.uniform(.85,1.45); sw=rs.uniform(.20,.48); u=u_; ph=rs.uniform(0,6)
    P=p+np.concatenate([sd*(.10*u+sw*u*u)+.05*np.sin(u*6+ph)*u,.20*np.sin(u*2.6)-.70*L*u**1.9,.26*np.sin(u*2.2)+.03*u],1); kids(push(P,.05),rs.rand(),7,.030,.0055)
print('guides',len(GD),'strands',len(STR))
# film version: flat ribbons that face away from the skull
hvv,hff,hu=[],[],[]
for X,r,tone in STR:
    T_=np.gradient(X,axis=0); O=X-HC; B_=np.cross(T_,O); B_/=np.linalg.norm(B_,axis=1,keepdims=True)+1e-9; w=r*1.7*np.minimum(1,1.25-u_**3*1.15); k=len(hvv); hvv.extend(X-B_*w); hvv.extend(X+B_*w); hu.extend([tone]*(2*NS)); hff.extend([[k+i,k+i+1,k+NS+i+1,k+NS+i] for i in range(NS-1)])
OUT['hair']=Mesh(hvv,hff)
# scalp cap under the locks
sc=Mesh(HD.v.copy(),HD.f,HD.src); keep=[]
for f in sc.f:
    p=sc.v[f].mean(0)
    if (p[2]>.35 and p[1]>eyeY+.72-.24*min(1,abs(p[0])/.75)**2) or (p[2]<=.35 and p[1]>EY+.22-.75*np.clip((EZ-.12-p[2])/.55,0,1.3) and abs(p[0])<HX-.10): keep.append(f)
nn=normals(sc); sc.v=sc.v+nn*.035; sc.f=keep; OUT['scalp']=compact(sc)
# eyebrows, moustache, beard: short hairs on the skin
dv,df=[],[]
def bristle(p,dirv,L,w):
    p=np.array(p); h=HT.find_nearest(Vector(p)); q=np.array(h[0]); n=np.array(h[1]); 
    if n@(q-HC)<0: n=-n
    dirv=np.array(dirv,float); dirv-=n*(dirv@n); dirv/=np.linalg.norm(dirv)+1e-9; b=np.cross(dirv,n); k=len(dv)
    dv.extend([q-n*.008-b*w,q-n*.008+b*w,q+dirv*L*.55+n*L*.30+b*w*.7,q+dirv*L*.55+n*L*.30-b*w*.7,q+dirv*L+n*L*.32]); df.extend([[k,k+1,k+2,k+3],[k+3,k+2,k+4]])
ex=abs(OUT['eye_l'].v[:,0].mean()); print('eye x',ex); fz=lambda x,y:(lambda h:np.array(h[0]) if h[0] else None)(HT.ray_cast(Vector((x,y,6)),Vector((0,0,-1))))
for s_ in(-1,1):
    for i in range(900):
        u=rs.rand(); x=s_*(ex-.225+.50*u); y=eyeY+.135+.075*math.sin(u*2.2)+.005*u+rs.normal(0,.020*(1-.60*u)*(.55+.45*min(1,u*5))*1.25); p=fz(x,y)
        if p is not None: bristle(p,(s_*1,.75-1.15*u if u>.12 else 1.4,0),.052+.026*rs.rand(),.0019)

MY=eyeY-.745; LIP=.40        # mouth line, half width
def dens(x,y,z):
    ax=abs(x); m=0
    if -.12<=y-MY<.30 and ax<.50: m=max(m,np.clip((y-MY-(.075-.30*max(0,ax-.20)))/.04,0,1)*np.clip((.235-.30*max(0,ax-.12)-(y-MY))/.07,0,1)*(.6 if ax<.04 else 1))     # moustache
    jaw=MY+.02+1.0*max(0,ax-.45)**1.15                                                       # beard line rises to the sideburns
    if y<jaw and y>MY-.66+.25*min(1,ax/.8) and not(ax<LIP*.9 and y>MY-.115): m=max(m,np.clip((jaw-y)/.16,0,1)*(.75 if ax>.5 else .95))
    if ax<.12 and MY-.30<y<MY-.12: m=max(m,.8)
    if ax>.72 and y<EY+.25 and z>EZ+.12 and y>MY: m=max(m,.75*np.clip((ax-.68)/.1,0,1))
    return m
nb=0
for i in range(60000):
    a=rs.uniform(-1.9,1.9); y=rs.uniform(MY-.85,EY+.3); h=HT.ray_cast(Vector((math.sin(a)*4,y,.45+math.cos(a)*4)),Vector((-math.sin(a),0,-math.cos(a))))
    if not h[0]: continue
    p=np.array(h[0]); 
    dq=dens(*p); mo=p[1]>MY and abs(p[0])<.5
    if rs.rand()<dq*(.62 if mo else .34): bristle(p,(np.sign(p[0])*(.9 if mo else .35),-1,.1),(.030 if mo else .018)+.018*rs.rand(),.0017); nb+=1
print('beard hairs',nb); OUT['brows']=Mesh(dv,df)
