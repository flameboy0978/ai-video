import numpy as np, json, os
D='/home/user/makehumancommunity/makehuman/makehuman/data/'   # clone of github.com/makehumancommunity/makehuman (CC0 assets)
def load():
    V=[];F=[];G=[];UV=[];FU=[];g=None
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': UV.append([float(x) for x in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f':
            a=[q.split('/') for q in p[1:]]; F.append([int(q[0])-1 for q in a]); FU.append([int(q[1])-1 for q in a]); G.append(g)
    return np.array(V),F,np.array(G),np.array(UV),FU
def tgt(V,name,w):
    for l in open(D+'targets/'+name+'.target'):
        if l[0]=='#' or not l.strip(): continue
        p=l.split(); V[int(p[0])]+=w*np.array([float(x) for x in p[1:4]])
def human():
    V,F,G,UV,FU=load()
    for r in ('african','asian','caucasian'): tgt(V,'macrodetails/%s-male-young'%r,1/3)
    M='macrodetails/universal-male-young-'
    for a,w in (('averagemuscle-averageweight',.55),('maxmuscle-averageweight',.25),('averagemuscle-minweight',.2)): tgt(V,M+a,w)
    both=lambda n,w:[(n.replace('*',c),w) for c in 'lr']
    L=[('head/head-scale-horiz-incr',.14),('head/head-scale-vert-incr',.06),('head/head-round',.18),('head/head-square',.15),('chin/chin-width-incr',.30),('chin/chin-prominent-incr',.15),('forehead/forehead-scale-vert-decr',.45),
       ('nose/nose-scale-vert-decr',.25),('nose/nose-point-width-incr',.10),('eyebrows/eyebrows-trans-down',.55),('eyebrows/eyebrows-trans-forward',.35),('eyebrows/eyebrows-angle-down',.15),
       ('mouth/mouth-lowerlip-volume-incr',.35),('mouth/mouth-upperlip-volume-incr',.20),('mouth/mouth-scale-horiz-decr',.10),('mouth/mouth-angles-up',.15),('neck/neck-scale-horiz-incr',.45),('torso/torso-vshape-incr',.25)]
    L+=both('eyes/*-eye-height2-decr',.60)+both('eyes/*-eye-corner2-up',.25)+both('eyes/*-eye-eyefold-down',.4)+both('cheek/*-cheek-bones-incr',.20)
    for n,w in L:
        if os.path.exists(D+'targets/'+n+'.target'): tgt(V,n,w)
        else: print('missing',n)
    return V,F,G,UV,FU
ARM=28                      # degrees the arms are lowered before the clothes are cut, so shoulders hang naturally
def lower(V,G,F,BN):
    p=joint(V,G,F,'joint-l-shoulder'); w=np.zeros(len(V)); K_=('upperarm','lowerarm','wrist','finger','metacarpal')
    for i in BN:
        t=sum(BN[i].values()); w[i]=sum(x for b,x in BN[i].items() if any(q in b for q in K_))/t if t else 0
    for f,g in zip(F,G):
        if g.startswith('joint-') and any(q in g for q in('elbow','hand','finger')): w[f]=1
    a=-np.radians(ARM)*w; s=np.sign(V[:,0]); x=np.abs(V[:,0])-p[0]; y=V[:,1]-p[1]; o=V.copy(); k=w>0
    o[k,0]=(s*(p[0]+x*np.cos(a)-y*np.sin(a)))[k]; o[k,1]=(p[1]+x*np.sin(a)+y*np.cos(a))[k]; return o
def joint(V,G,F,name): # centre of a joint helper cube
    ids=sorted({i for f,g in zip(F,G) if g==name for i in f}); return V[ids].mean(0)
