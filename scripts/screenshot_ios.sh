#!/bin/bash
set -e

UDID=${1:-"2FF11BD8-C28D-441C-ACB8-3F76C28B99FD"}
mkdir -p flutter_renders

# Using python to parse yaml and capture screenshots for each defined screen
./.venv/bin/python - <<EOF
import yaml, os, subprocess

with open('figma_map.yaml') as f:
    config = yaml.safe_load(f)

for screen in config['screens']:
    name = screen['name']
    path = f"flutter_renders/{name}.png"
    
    # Take screenshot of whatever is currently on the screen.
    cmd = ['xcrun', 'simctl', 'io', '$UDID', 'screenshot', path]
    subprocess.run(cmd, check=True)
    
    print(f"[OK] {name}  ->  {path}")
EOF
