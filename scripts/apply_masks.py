import yaml, cv2, numpy as np, os

with open('figma_map.yaml') as f:
    config = yaml.safe_load(f)

for screen in config['screens']:
    name   = screen['name']
    zones  = screen.get('exclusion_zones', [])
    if not zones:
        continue

    for prefix in ('figma', 'flutter'):
        path = f'sanitized/{prefix}_{name}.png'
        img  = cv2.imread(path)
        if img is None:
            raise FileNotFoundError(f'Missing: {path}')

        for zone in zones:
            x, y, w, h = zone['x'], zone['y'], zone['w'], zone['h']
            img[y:y+h, x:x+w] = 0  # black out the region

        cv2.imwrite(path, img)
        print(f'[OK] masked {len(zones)} zone(s) in {path}')
