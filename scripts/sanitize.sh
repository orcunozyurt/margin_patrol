#!/bin/bash
set -e

CONFIG="figma_map.yaml"
mkdir -p sanitized

# Parse screen names and viewports from YAML
./.venv/bin/python - <<'EOF'
import yaml, subprocess, sys

with open('figma_map.yaml') as f:
    config = yaml.safe_load(f)

for screen in config['screens']:
    name = screen['name']
    w    = screen['viewport']['width']
    h    = screen['viewport']['height']
    geo  = f"{w}x{h}!"   # ! = ignore aspect ratio, force exact

    for src_dir in ('figma_renders', 'flutter_renders'):
        src  = f"{src_dir}/{name}.png"
        dst  = f"sanitized/{src_dir.split('_')[0]}_{name}.png"
        cmd  = [
            'magick', src,
            '-colorspace', 'RGB',
            '-alpha', 'remove',
            '-resize', geo,
            '-blur', '0x0.5',
            dst
        ]
        subprocess.run(cmd, check=True)
        print(f'[OK] sanitized: {dst}')
EOF
