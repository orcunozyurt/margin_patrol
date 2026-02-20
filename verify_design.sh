#!/bin/bash
set -e

BASE_DIR=$(pwd)

# FIGMA_TOKEN must be set in your shell environment, or in a .env file.
# Never commit a token value to git.

if [ -f .env ]; then
  export $(cat .env | xargs)
fi

if [ -z "$FIGMA_TOKEN" ]; then
  echo "Error: FIGMA_TOKEN is not set. See README for setup instructions."
  exit 1
fi

# Ensure we have a compatible Node version for pixelmatch
source ~/.nvm/nvm.sh || true
nvm use 20 || true

if [ -z "$1" ]; then
  echo "Error: Please provide the Simulator UDID as the first argument."
  echo "Usage: ./verify_design.sh <SIMULATOR_UDID>"
  echo "You can find your simulator UDID using: xcrun simctl list devices"
  exit 1
fi

UDID="$1"

echo "==> [1/4] Fetching Figma references..."
./.venv/bin/python scripts/fetch_figma.py

echo "==> [2/4] Capturing iOS Simulator screenshots..."
bash scripts/screenshot_ios.sh "$UDID"

echo "==> [3/4] Sanitizing and masking images..."
bash scripts/sanitize.sh
./.venv/bin/python scripts/apply_masks.py

echo "==> [4/4] Running perceptual diff..."
node scripts/diff.js
./.venv/bin/python scripts/ssim_check.py

echo ""
echo "All screens passed design verification."
