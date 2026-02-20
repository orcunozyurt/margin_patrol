const fs = require('fs');
const path = require('path');
const { PNG } = require('pngjs');
const yaml = require('js-yaml');

const config = yaml.load(fs.readFileSync('figma_map.yaml', 'utf8'));
const THRESHOLD = parseFloat(process.env.PIXEL_THRESHOLD || '0.02');

fs.mkdirSync('diffs', { recursive: true });

(async () => {
    const pixelmatchModule = await import('pixelmatch');
    const pixelmatch = pixelmatchModule.default || pixelmatchModule;

    let anyFailed = false;

    for (const screen of config.screens) {
        const { name } = screen;
        const figmaImg = PNG.sync.read(fs.readFileSync(`sanitized/figma_${name}.png`));
        const flutterImg = PNG.sync.read(fs.readFileSync(`sanitized/flutter_${name}.png`));
        const { width, height } = figmaImg;
        const diff = new PNG({ width, height });

        const numDiff = pixelmatch(
            figmaImg.data, flutterImg.data, diff.data, width, height,
            { threshold: 0.15, includeAA: false, alpha: 0.3 }
        );

        const diffPct = (numDiff / (width * height) * 100).toFixed(2);
        fs.writeFileSync(`diffs/${name}_diff.png`, PNG.sync.write(diff));

        if (numDiff / (width * height) > THRESHOLD) {
            console.error(`[FAIL] ${name}: ${diffPct}% pixels differ (limit: ${THRESHOLD * 100}%)`);
            anyFailed = true;
        } else {
            console.log(`[PASS] ${name}: ${diffPct}% pixel deviation`);
        }
    }

    process.exit(anyFailed ? 1 : 0);
})();
