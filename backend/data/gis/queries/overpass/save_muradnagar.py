from pathlib import Path
import requests
q = '[out:json][timeout:120]; way["highway"](28.73,77.44,28.83,77.56); out geom;'
r = requests.post('https://overpass-api.de/api/interpreter',data={'data':q},headers={'User-Agent':'CVKI-GIS-Audit/1.0'},timeout=180)
r.raise_for_status()
Path(r'backend\data\gis\raw\muradnagar_bbox_highways.json').write_bytes(r.content)
print('Saved:',len(r.content),'bytes')
