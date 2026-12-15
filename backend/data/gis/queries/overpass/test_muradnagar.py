import requests
q = '[out:json][timeout:120]; way["highway"](28.73,77.44,28.83,77.56); out geom;'
r = requests.post('https://overpass-api.de/api/interpreter',data={'data':q},headers={'User-Agent':'CVKI-GIS-Audit/1.0'},timeout=180)
print('HTTP:',r.status_code)
print('Bytes:',len(r.content))
print(r.text[:300])
