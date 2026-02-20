# Margin Patrol

A lightweight, highly portable design verification pipeline that ensures your mobile app matches its Figma designs perfectly. Originally built for Flutter, but works for any mobile framework running on the iOS Simulator natively!

## Prerequisites
- **Node.js**: (v18+) For running the perceptual diff.
- **Python**: (v3.10+) For fetching Figma references and SSIM processing.
- **macOS**: The pipeline uses `xcrun simctl` and `sips` for native, lightning-fast simulator processing.

## Setup

1. Install Node dependencies:
   ```bash
   npm install
   ```
2. Initialize and install Python dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r scripts/requirements.txt
   ```
3. Set your Figma Personal Access Token. This must not be committed:
   ```bash
   export FIGMA_TOKEN="your_personal_access_token"
   # or create a .env file with FIGMA_TOKEN="your_personal_access_token"
   ```
4. Copy `figma_map.yaml.example` to `figma_map.yaml` and configure your target screens.

## Usage

1. Launch your mobile app on an iOS Simulator and navigate to the screen you wish to verify.
2. Find the Simulator UDID using:
   ```bash
   xcrun simctl list devices
   ```
3. Run the Margin Patrol verification script:
   ```bash
   ./verify_design.sh <SIMULATOR_UDID>
   ```

The script will fetch the reference from Figma, snap a native screenshot from the running Simulator, apply any configured exclusion masks to dynamic content, and print pass/fail metric scores for both local pixel deviation and global structural drift (SSIM).

## How it Works
1. `scripts/fetch_figma.py`: Downloads the canonical 2x PNG from Figma.
2. `scripts/screenshot_ios.sh`: Snags the current screen buffer using `xcrun simctl`.
3. `scripts/sanitize.sh`: Normalizes the screenshots into the same resolution footprint via `sips`, stripping metadata profiles.
4. `scripts/apply_masks.py`: Blacks out variable UI parts like avatars or timestamps configured in `figma_map.yaml`.
5. `scripts/diff.js`: Perceptual check via `pixelmatch`.
6. `scripts/ssim_check.py`: Structural drift check via `scikit-image`.
