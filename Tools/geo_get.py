# Fetches open map data for the play area. City of Paris (ODbL), IGN BD TOPO (Licence Ouverte), OpenStreetMap (ODbL).
import json,gzip,urllib.request as u,urllib.parse as p,os,sys,concurrent.futures as cf
S,W,N,E=48.8652,2.3592,48.8728,2.3694
R=os.path.join(os.path.dirname(__file__),'../Geo/raw'); B='https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/'
def g(x,data=None):
    r=u.Request(x,data=data,headers={'User-Agent':'pave-game'}); b=u.urlopen(r,timeout=120).read()
    return gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
L="""plan-de-voirie-trottoirs plan-de-voirie-trottoirs-emprises plan-de-voirie-chaussees plan-de-voirie-terre-pleins plan-de-voirie-ilots-directionnels plan-de-voirie-aires-mixtes-vehicules-et-pietons plan-de-voirie-voies-en-escalier plan-de-voirie-passages-pietons plan-de-voirie-portes-cocheres plan-de-voirie-murs plan-de-voirie-details-de-batis0 plan-de-voirie-emprises-ilots-prives plan-de-voirie-emprises-espaces-verts plan-de-voirie-voies-deau plan-de-voirie-pistes-cyclables-et-couloirs-de-bus plan-de-voirie-separateurs-franchisssement-stationnement plan-de-voirie-mobiliers-urbains-jardinieres-bancs-corbeilles-de-rue plan-de-voirie-mobiliers-urbains-kiosques-toilettes-publiques-panneaux-publicita plan-de-voirie-mobiliers-urbains-bornes-barrieres-potelets plan-de-voirie-mobiliers-urbains-abris-voyageurs-points-darrets-bus plan-de-voirie-acces-pietons-metro-et-parkings plan-de-voirie-points-de-nivellement-etiquettes plan-de-voirie-points-de-nivellement-reperes les-arbres eclairage-public signalisation-tricolore volumesbatisparis volumesnonbatisparis emprise-batie-et-non-batie stationnement-sur-voie-publique-emprises denominations-emprises-voies-actuelles fontaines-a-boire kiosques-de-presse""".split()
def ds(n):
    try:
        f=[x['name'] for x in json.loads(g(B+n))['fields'] if x['type'] in('geo_shape','geo_point_2d')]
        fp=next((x['name'] for x in json.loads(g(B+n))['fields'] if x['type']=='geo_point_2d'),f[0])
        b=g(B+n+'/exports/geojson?'+p.urlencode({'where':f'in_bbox({fp},{S},{W},{N},{E})'})); open(f'{R}/{n}.json','wb').write(b)
        d=json.loads(b)['features']; return n,len(d),len(b)//1024,{q['geometry']['type'] for q in d if q['geometry']},(d[0]['properties'] if d else None)
    except Exception as e: return n,'ERR',str(e)[:200]
with cf.ThreadPoolExecutor(5) as ex:
    for r in ex.map(ds,L): print(*r)
b=g(f"https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES=BDTOPO_V3:batiment&OUTPUTFORMAT=application/json&SRSNAME=EPSG:4326&BBOX={S},{W},{N},{E},urn:ogc:def:crs:EPSG::4326&COUNT=5000"); open(R+'/ign_bat.json','wb').write(b); print('ign',len(b)//1024)
b=g('https://overpass-api.de/api/interpreter',p.urlencode({'data':f'[out:json][timeout:90];nwr({S},{W},{N},{E});out geom tags;'}).encode()); open(R+'/osm.json','wb').write(b); print('osm',len(b)//1024)
