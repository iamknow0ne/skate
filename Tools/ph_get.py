# CC0 surfaces and props from Poly Haven
import json,urllib.request as u,os,concurrent.futures as cf
H={'User-Agent':'pave-game'}; A=os.path.join(os.path.dirname(__file__),'../Assets/Pave/Art')
def g(a): return json.load(u.urlopen(u.Request('https://api.polyhaven.com/files/'+a,headers=H),timeout=30))
T="asphalt_02 asphalt_04 clean_asphalt cobblestone_pavement square_cobblestone granite_tile_03 granite_tile_04 concrete_pavement brushed_concrete marble_01 beige_wall_001 beige_wall_002 plastered_wall_04 white_plaster_02 worn_planks plywood gravel_concrete_02 bark_platanus green_metal_rust precast_stone_paving".split()
M="street_lamp_01 street_lamp_02 metal_trash_can covered_car utility_box_01 utility_box_02 planter_box_01 planter_box_02 shrub_01 shrub_02 shrub_04 island_tree_01 tree_small_02 security_camera_01 exterior_aircon_unit concrete_road_barrier outdoor_table_chair_set_01 plastic_crate_02 cardboard_box_01 trashbag rollershutter_door modular_metal_gutter gothic_statue large_iron_gate standing_chalkboard_01 street_rat boombox potted_plant_01 potted_plant_02 modular_chainlink_fence lifebuoy WetFloorSign_01".split()
J=[]
for a in T:
    d=g(a)
    for k,s in (('Diffuse','d'),('nor_gl','n'),('arm','m')):
        if k in d:
            r=d[k].get('4k') or d[k]['2k']; J.append((r['jpg']['url'],f'{A}/Tex/{a}_{s}.jpg',r['jpg']['size']))
        else: print('missing',a,k)
for a in M:
    d=g(a); q=(d['fbx'].get('2k') or d['fbx']['1k'])['fbx']; J.append((q['url'],f'{A}/Props/{a}/{a}.fbx',q['size']))
    for n,i in q.get('include',{}).items(): J.append((i['url'],f'{A}/Props/{a}/{n}',i['size']))
print(len(T),len(M),len(J),sum(j[2] for j in J)/1e6,'MB',flush=True)
def dl(j):
    if os.path.exists(j[1]) and os.path.getsize(j[1])==j[2]: return 0
    os.makedirs(os.path.dirname(j[1]),exist_ok=True)
    for k in range(4):
        try:
            b=u.urlopen(u.Request(j[0],headers=H),timeout=120).read(); open(j[1],'wb').write(b); return len(b)
        except Exception as e: err=e
    print('FAIL',j[0],err); return 0
with cf.ThreadPoolExecutor(12) as ex: print('done',sum(ex.map(dl,J))/1e6)
