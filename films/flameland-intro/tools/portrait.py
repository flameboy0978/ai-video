# Studio portrait of the avatar in Blender (Cycles). usage: python portrait.py <tools dir> <out dir> view[,view] [samples] [scale]
import sys,os; S0,OD,VW=sys.argv[1:4]; SP=int(sys.argv[4]) if len(sys.argv)>4 else 48; SC=float(sys.argv[5]) if len(sys.argv)>5 else 1
sys.path.insert(0,S0); exec(open(S0+'/avatar.py').read())
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; W=lambda v:np.stack([np.asarray(v)[:,0],-np.asarray(v)[:,2],np.asarray(v)[:,1]],1)
def mat(n,col,rough=.8,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
def bump(m,scale,strength,dist=.01,detail=6,kind='noise',stretch=None):
    t=m.node_tree; N_=t.nodes; tc=N_.new('ShaderNodeTexCoord'); x=N_.new('ShaderNodeTexNoise' if kind=='noise' else 'ShaderNodeTexVoronoi'); x.inputs['Scale'].default_value=scale
    if kind=='noise': x.inputs['Detail'].default_value=detail
    b=N_.new('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist; src=tc.outputs['Object']
    if stretch: mp=N_.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; t.links.new(src,mp.inputs[0]); src=mp.outputs[0]
    t.links.new(src,x.inputs['Vector']); t.links.new(x.outputs[0],b.inputs['Height']); pb=N_['Principled BSDF']; old=pb.inputs['Normal'].links
    if old: t.links.new(old[0].from_socket,b.inputs['Normal'])
    t.links.new(b.outputs[0],pb.inputs['Normal'])
wool=mat('wool',(.012,.012,.015),.92,Sheen_Weight=.35,Sheen_Roughness=.45); wool.node_tree.nodes['Principled BSDF'].inputs['Sheen Tint'].default_value=(.35,.36,.42,1); bump(wool,26,.35,.02); bump(wool,140,.5,.006)
suit=mat('suit',(.010,.010,.012),.7,Sheen_Weight=.12); bump(suit,170,.35,.004)
cot=mat('cotton',(.72,.71,.69),.78,Subsurface_Weight=.15); bump(cot,6,.25,.03,3); bump(cot,220,.2,.003)
silk=mat('silk',(.008,.008,.010),.42,Sheen_Weight=.2); bump(silk,190,.25,.003)
lea=mat('leather',(.010,.009,.009),.33,Coat_Weight=.3,Coat_Roughness=.2); bump(lea,40,.15,.01)
skin=mat('skin',(.5,.3,.2),.46,Subsurface_Weight=1,Subsurface_Scale=.03,Specular_IOR_Level=.45,Coat_Weight=.06,Coat_Roughness=.35); skin.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(1,.32,.16); bump(skin,30,.35,.02,10); bump(skin,60,.45,.010,kind='voronoi')
at=skin.node_tree.nodes.new('ShaderNodeAttribute'); at.attribute_name='col'; nz=skin.node_tree.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=5; nz.inputs['Detail'].default_value=8; tc=skin.node_tree.nodes.new('ShaderNodeTexCoord'); mx=skin.node_tree.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='SOFT_LIGHT'; mx.inputs[0].default_value=.45
t=skin.node_tree; t.links.new(tc.outputs['Object'],nz.inputs['Vector']); t.links.new(at.outputs['Color'],mx.inputs[6]); t.links.new(nz.outputs['Fac'],mx.inputs[7]); t.links.new(mx.outputs[2],t.nodes['Principled BSDF'].inputs['Base Color'])
hm=bpy.data.materials.new('hair'); hm.use_nodes=True; t=hm.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); h=t.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='MELANIN'; h.inputs['Melanin'].default_value=.93; h.inputs['Melanin Redness'].default_value=.55; h.inputs['Roughness'].default_value=.28; h.inputs['Radial Roughness'].default_value=.4; h.inputs['Random Color'].default_value=.25; t.links.new(h.outputs[0],o.inputs[0])
fz_=mat('fuzz',(.007,.004,.003),.55)
SOL=dict(coat=.05,lapel=.035,blapel=.025,ccollar=.045,bcollar=.025,collar=.022,cuffs=.025,blazer=.025); MM=dict(head=skin,hands=skin,coat=wool,lapel=wool,ccollar=wool,bcollar=suit,belt=wool,blazer=suit,blapel=suit,trousers=suit,shirt=cot,collar=cot,cuffs=cot,knot=silk,tie=silk,boots=lea,soles=lea,buttons=lea,lashes=fz_,brows=fz_,scalp=fz_)
mix=lambda a,b,t:a+(np.array(b)-a)*np.clip(t,0,1)[:,None]
def skincol(P):
    x,y,z=P.T; ax=abs(x); c=np.tile([.40,.205,.125],(len(P),1)); g=lambda dx,sx,dy,sy:np.exp(-((dx/sx)**2+(dy/sy)**2))*(z>.5)*(y>7)
    c=mix(c,[.50,.19,.125],g(ax,.16,y-eyeY+.42,.15)*.45+g(ax-.5,.22,y-eyeY+.42,.2)*.35); c=mix(c,[.27,.125,.09],g(ax-ex,.2,y-eyeY+.14,.07)*.35+g(ax-ex,.25,y-eyeY-.07,.09)*.30)
    u=ax/(LIP*.92); hh=y-MY; lim=np.where(hh>0,.062*(1-u*u)*(1-.3*np.exp(-(ax/.05)**2)),.085*(1-u*u)); c=mix(c,[.30,.11,.09],np.where((u<1)&(z>1.0),np.clip((lim*1.25-abs(hh))/(lim*.5+1e-6),0,1),0)*.8)
    dn=np.array([dens(*p) if p[2]>.2 and p[1]>6.5 else 0 for p in P]); return mix(c,[.10,.065,.055],dn*.62)
# arms down: rotate everything below the shoulder, blended with the rig's weights
aw=np.zeros(len(V))
for i in BN: aw[i]=sum(w for b,w in BN[i].items() if any(q in b for q in('upperarm','lowerarm','wrist','finger','metacarpal')))/max(sum(BN[i].values()),1e-6)
from mathutils.kdtree import KDTree
rf=[(p,aw[s_]) for n in('coat','shirt','blazer') for p,s_ in zip(OUT[n].v,OUT[n].src)]; kd=KDTree(len(rf)); [kd.insert(tuple(p),i) for i,(p,_) in enumerate(rf)]; kd.balance(); SJ=J('l-shoulder')
for n,m in OUT.items():
    if n in('head','hair','eye_l','eye_r','brows','lashes','scalp','boots','soles','trousers','collar','knot','tie'): continue
    w=np.array([aw[i] for i in m.src]) if m.src is not None else np.array([rf[kd.find(tuple(p))[1]][1] for p in m.v]); sg=np.sign(m.v[:,0]); an=-math.radians(36)*np.clip(w,0,1); x=abs(m.v[:,0])-SJ[0]; y=m.v[:,1]-SJ[1]; m.v[:,0]=np.where(w>0,sg*(SJ[0]+x*np.cos(an)-y*np.sin(an)),m.v[:,0]); m.v[:,1]=np.where(w>0,SJ[1]+x*np.sin(an)+y*np.cos(an),m.v[:,1])
for n,m in OUT.items():
    if n in('hair','eye_l','eye_r') or not len(m.f): continue
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in W(m.v)],[],[list(f) for f in m.f]); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(MM[n]); me.shade_smooth()
    if n in SOL: d=o.modifiers.new('t','SOLIDIFY'); d.thickness=SOL[n]; d.offset=-1
    if n not in('brows','lashes','soles','buttons'): d=o.modifiers.new('s','SUBSURF'); d.levels=d.render_levels=3 if n=='head' else 2; d.boundary_smooth='PRESERVE_CORNERS'
    if n in('head','hands'):
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='s'); Q=np.array([v.co[:] for v in me.vertices]); C_=skincol(np.stack([Q[:,0],Q[:,2],-Q[:,1]],1)); a=me.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[C_,np.ones(len(C_))].astype(np.float32).ravel()); me.shade_smooth()
hc=bpy.data.hair_curves.new('hair'); hc.add_curves([NS]*len(STR)); hc.points.foreach_set('position',W(np.concatenate([s_[0] for s_ in STR])).astype(np.float32).ravel()); hc.points.foreach_set('radius',np.concatenate([s_[1]*.62*np.minimum(1,1.2-u_[:,0]**3) for s_ in STR]).astype(np.float32)); ho=bpy.data.objects.new('hair',hc); hc.materials.append(hm); sc.collection.objects.link(ho)
# eyes: white with veins, iris, pupil, wet cornea
em=mat('eye',(.6,.56,.53),.12,Coat_Weight=1,Coat_Roughness=.02,Subsurface_Weight=.2,Subsurface_Scale=.03); at=em.node_tree.nodes.new('ShaderNodeAttribute'); at.attribute_name='col'; em.node_tree.links.new(at.outputs['Color'],em.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
for s_ in 'lr':
    q=OUT['eye_'+s_].v; c=(q.min(0)+q.max(0))/2; r=(q.max(0)-q.min(0)).max()/2*.985; bpy.ops.mesh.primitive_uv_sphere_add(segments=160,ring_count=120,radius=r,location=W([c])[0]); e=bpy.context.object; me=e.data; me.shade_smooth(); me.materials.append(em); Q=np.array([v.co[:] for v in me.vertices]); an=np.arccos(np.clip(-Q[:,1]/r,-1,1)); th=np.arctan2(Q[:,2],Q[:,0]); C_=np.tile([.40,.36,.33],(len(Q),1)); C_=mix(C_,[.45,.20,.16],np.clip((an-.7)/.7,0,1)*.6)
    ir=.46; st=.5+.5*np.sin(th*37+3*np.sin(th*11)); iris=np.stack([.045+.05*st,.020+.024*st,.009+.009*st],1)*np.clip(1.5-an/ir*1.1,.25,1)[:,None]; k=np.clip((ir+.03-an)/.05,0,1)[:,None]; C_=C_*(1-k)+iris*k; k=np.clip((.20-an)/.02,0,1)[:,None]; C_=C_*(1-k)+.002*k; a=me.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[C_,np.ones(len(C_))].astype(np.float32).ravel())
fl_=OUT['soles'].v[:,1].min(); bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,fl_)); bpy.context.object.data.materials.append(mat('floor',(.02,.018,.018),.35))
def area(loc,tgt,size,pw,col):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=pw; l.color=col; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
def lights(ty,k):
    area((-9*k,-13*k,ty+6*k),(0,0,ty),6*k,3000*k*k,(1,.92,.84)); area((11*k,-7*k,ty+1*k),(0,0,ty),9*k,700*k*k,(.62,.74,1)); area((9*k,10*k,ty+6*k),(0,0,ty),4*k,6500*k*k,(1,.42,.14)); area((-10*k,9*k,ty+4*k),(0,0,ty),4*k,3000*k*k,(1,.55,.28))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.010,.009,.010,1)
sc.render.engine='CYCLES'; sc.cycles.samples=SP; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.image_settings.file_format='PNG'
VS=dict(face=((0,-1),8.05,9.5,85,(900,1000),8.05,1),q=((-.55,-.85),8.0,9.8,85,(900,1000),8.0,1),side=((-1,-.05),8.1,10,80,(900,1000),8.0,1),backh=((.5,.9),8.1,11,80,(900,1000),8.0,1),bust=((-.28,-.96),6.6,17,75,(1100,1200),6.8,1.25),full=((-.25,-.97),.2,42,70,(800,1300),1.5,2.2),back=((.35,.95),.2,42,70,(800,1300),1.5,2.2))
for v in VW.split(','):
    d,ty,dist,ln,res,lt,k=VS[v]
    for o in [o for o in sc.objects if o.type in('LIGHT','CAMERA')]: bpy.data.objects.remove(o)
    lights(lt,k); d=np.array(d)/np.linalg.norm(d); cd=bpy.data.cameras.new('c'); cd.lens=ln; cd.sensor_width=36; c=bpy.data.objects.new('c',cd); c.location=(d[0]*dist,d[1]*dist,ty+dist*.03); c.rotation_euler=(Vector((0,0,ty))-c.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(c); sc.camera=c; sc.render.resolution_x=int(res[0]*SC); sc.render.resolution_y=int(res[1]*SC); sc.render.filepath=f'{OD}/{v}.png'; bpy.ops.render.render(write_still=True)
if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE'])
