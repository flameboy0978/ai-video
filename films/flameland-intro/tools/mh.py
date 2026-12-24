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
    L=[('head/head-scale-horiz-incr',.06),('head/head-scale-vert-incr',.10),('head/head-fat-decr',.35),('head/head-angle-out',.12),('head/head-rectangular',.22),
       ('chin/chin-width-incr',.22),('chin/chin-prominent-incr',.28),('chin/chin-bones-incr',.35),('chin/chin-height-incr',.12),
       ('nose/nose-scale-horiz-decr',.30),('nose/nose-scale-vert-decr',.45),('nose/nose-width3-decr',.35),('nose/nose-hump-incr',.18),('nose/nose-point-width-decr',.25),
       ('forehead/forehead-scale-vert-decr',.55),('eyebrows/eyebrows-trans-down',.35),('eyebrows/eyebrows-trans-forward',.30),('eyebrows/eyebrows-angle-down',.45),
       ('mouth/mouth-scale-horiz-incr',.12),('mouth/mouth-lowerlip-volume-incr',.05),('mouth/mouth-upperlip-volume-decr',.15),('mouth/mouth-angles-up',.60),('neck/neck-scale-horiz-incr',.35),('torso/torso-vshape-incr',.25)]
    L+=both('eyes/*-eye-scale-incr',.12)+both('eyes/*-eye-height2-decr',.30)+both('eyes/*-eye-corner2-up',.75)+both('eyes/*-eye-corner1-down',.25)+both('eyes/*-eye-bag-decr',.3)+both('cheek/*-cheek-bones-incr',.45)+both('cheek/*-cheek-volume-decr',.35)
    for n,w in L:
        if os.path.exists(D+'targets/'+n+'.target'): tgt(V,n,w)
        else: print('missing',n)
    return V,F,G,UV,FU
def joint(V,G,F,name): # centre of a joint helper cube
    ids=sorted({i for f,g in zip(F,G) if g==name for i in f}); return V[ids].mean(0)
