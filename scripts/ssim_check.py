import yaml, cv2, sys, os
from skimage.metrics import structural_similarity as ssim

with open('figma_map.yaml') as f:
    config = yaml.safe_load(f)

THRESHOLD = float(os.environ.get('SSIM_THRESHOLD', '0.95'))
failed    = []

for screen in config['screens']:
    name = screen['name']
    a    = cv2.imread(f'sanitized/figma_{name}.png',    cv2.IMREAD_GRAYSCALE)
    b    = cv2.imread(f'sanitized/flutter_{name}.png',  cv2.IMREAD_GRAYSCALE)

    if a is None or b is None:
        sys.exit(f'Missing sanitized images for {name}')

    score, _ = ssim(a, b, full=True)

    if score < THRESHOLD:
        print(f'[FAIL] {name}: SSIM={score:.4f}  (minimum: {THRESHOLD})')
        failed.append(name)
    else:
        print(f'[PASS] {name}: SSIM={score:.4f}')

sys.exit(1 if failed else 0)
