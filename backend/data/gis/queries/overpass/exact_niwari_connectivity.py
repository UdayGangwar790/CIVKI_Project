import json

path = "backend/data/gis/raw/modinagar_highways.json"

with open(path, encoding="utf-8") as f:
    data = json.load(f)

target_ids = {1063809079, 1063809080}

roads = [
    e for e in data["elements"]
    if e.get("tags", {}).get("highway")
]

# Exact endpoint matching
endpoint_map = {}

for e in roads:
    geom = e.get("geometry", [])
    if not geom:
        continue

    start = (geom[0]["lon"], geom[0]["lat"])
    end = (geom[-1]["lon"], geom[-1]["lat"])

    endpoint_map.setdefault(start, []).append(e)
    endpoint_map.setdefault(end, []).append(e)

print("\nNIWARI ROAD EXACT CONNECTIVITY\n")

for e in roads:
    if e["id"] not in target_ids:
        continue

    tags = e.get("tags", {})
    geom = e["geometry"]

    print("WAY:", e["id"])
    print("NAME:", tags.get("name", ""))
    print("REF :", tags.get("ref", ""))

    for label, p in [
        ("START", geom[0]),
        ("END", geom[-1])
    ]:
        point = (p["lon"], p["lat"])
        connected = endpoint_map.get(point, [])

        print(f"\n{label}: {point}")

        for c in connected:
            ct = c.get("tags", {})
            print(
                f"  -> {c['id']} | "
                f"name={ct.get('name','')} | "
                f"ref={ct.get('ref','')} | "
                f"highway={ct.get('highway','')}"
            )

    print("\n" + "-" * 70)
