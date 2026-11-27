import requests,json
u='https://data-gis.unep-wcmc.org/server/rest/services/ProtectedSites/The_World_Database_of_Protected_Areas/FeatureServer/1/query'
g={'xmin':35.3,'ymin':32.1,'xmax':37.2,'ymax':33.6,'spatialReference':{'wkid':4326}}
p={'f':'json','where':'1=1','geometry':json.dumps(g),'geometryType':'esriGeometryEnvelope','inSR':4326,'spatialRel':'esriSpatialRelIntersects','returnCountOnly':'true'}
r=requests.get(u,params=p,timeout=60);print(r.status_code,r.text[:500])
