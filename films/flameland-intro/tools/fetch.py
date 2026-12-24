# Downloads the CC0 Poly Haven assets the film uses into assets/ph (not committed). python3 tools/fetch.py
import json,os,sys,urllib.request,concurrent.futures as cf
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','ph'); UA={'User-Agent':'asset-fetch/1.0'}
HD=dict(goegap='2k',kloofendal_43d_clear_puresky='2k',dikhololo_night='2k',kloppenheim_02='2k',snowy_field='2k',belfast_sunset_puresky='2k',kloofendal_48d_partly_cloudy_puresky='2k',industrial_sunset_puresky='2k')
TX='sandstone_blocks_05 painted_plaster_wall sand_01 rocky_trail_02 white_sandstone_blocks_02 asphalt_02 red_brick_03 factory_brick concrete_floor_worn_001 concrete_wall_003 snow_02 snow_field_aerial rock_face_03 stone_tiles_02 marble_01 metal_plate rusty_metal_02 leafy_grass brown_mud_leaves_01 bark_brown_02 oak_veneer_01 weathered_brown_planks cobblestone_floor_08 clay_roof_tiles_02 rubber_tiles gray_rocks large_floor_tiles_02 medieval_blocks_03'.split()
MD='wooden_crate_01 wooden_crate_02 Barrel_01 Barrel_02 concrete_road_barrier concrete_road_barrier_02 covered_car brass_pan_01 street_lamp_01 street_lamp_02 metal_trash_can old_tyre trashbag boulder_01 namaqualand_boulder_02 service_pistol lion_head old_military_crate ammo_box Lantern_01 grass_medium_01 bolt_action_rifle_7_62 machete hatchet portable_generator rusted_wheel_rim_01'.split()
def get(u,p):
    if os.path.exists(p) and os.path.getsize(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for k in range(3):
        try: d=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read(); open(p+'.part','wb').write(d); os.replace(p+'.part',p); return
        except Exception as e: err=e
    print('FAIL',u,err)
def info(a): return json.load(urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/'+a,headers=UA),timeout=60))
def one(k,a,res='1k'):
    try: j=info(a)
    except Exception as e: return print('no info',a,e)
    if k=='h': get(j['hdri'][res]['hdr']['url'],f'{R}/hdri/{a}.hdr')
    elif k=='t':
        for m,n in(('Diffuse','diff'),('diffuse','diff'),('nor_gl','nor'),('arm','arm')):
            if m in j: get(j[m]['1k']['jpg']['url'],f'{R}/tex/{a}_{n}.jpg')
    else:
        g=j['gltf']['1k']['gltf']; get(g['url'],f'{R}/models/{a}/{a}.gltf')
        for q,v in g['include'].items():
            if '..' in q: continue
            get(v['url'],f'{R}/models/{a}/{q}')
with cf.ThreadPoolExecutor(12) as ex: list(ex.map(lambda x:one(*x),[('h',a,r) for a,r in HD.items()]+[('t',a) for a in TX]+[('m',a) for a in MD]))

# fir twigs: only the texture of this heavy scanned tree is used (the trees are built from cards in w_snow.js)
g=info('fir_sapling_medium')['gltf']['1k']['gltf']['include']
for q,v in g.items():
    if q.endswith('.jpg') and '_diff_' in q and '..' not in q: get(v['url'],f'{R}/fir_tex/{os.path.basename(q)}')
