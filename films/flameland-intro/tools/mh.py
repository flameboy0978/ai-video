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
    for n,w in (('head/head-scale-horiz-incr',.35),('head/head-scale-vert-incr',.35),('head/head-scale-depth-incr',.35),('head/head-oval',.4),('chin/chin-width-incr',.25),('eyes/l-eye-scale-incr',.55),('eyes/r-eye-scale-incr',.55),('nose/nose-scale-horiz-decr',.3),('mouth/mouth-angles-up',.45),('mouth/mouth-lowerlip-volume-incr',.4),('mouth/mouth-upperlip-volume-incr',.3)):
        if os.path.exists(D+'targets/'+n+'.target'): tgt(V,n,w)
        else: print('missing',n)
    return V,F,G,UV,FU
def joint(V,G,F,name): # centre of a joint helper cube
    ids=sorted({i for f,g in zip(F,G) if g==name for i in f}); return V[ids].mean(0)
