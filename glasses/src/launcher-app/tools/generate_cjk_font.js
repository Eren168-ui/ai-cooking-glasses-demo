const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');

const root = path.resolve(__dirname, '..');
const size = process.argv[2] || '30';
const fontName = `ui_font_cjk_${size}`;
const output = path.join(root, 'ui', 'fonts', `${fontName}.c`);
const sourceFont = path.join(root, 'tools', 'fonts', 'SourceHanSansSC-Regular.otf');
const symbols = fs.readFileSync(path.join(root, 'tools', 'gb2312_chars.txt'), 'utf8');

function findConverter() {
  try {
    return require.resolve('lv_font_conv/lv_font_conv.js', { paths: [root] });
  } catch (_) {
    const npmCache = process.env.LOCALAPPDATA &&
      path.join(process.env.LOCALAPPDATA, 'npm-cache', '_npx');
    if (!npmCache || !fs.existsSync(npmCache)) {
      return null;
    }
    const stacks = fs.readdirSync(npmCache, { withFileTypes: true })
      .filter(entry => entry.isDirectory())
      .map(entry => path.join(npmCache, entry.name));
    for (const dir of stacks) {
      const candidate = path.join(dir, 'node_modules', 'lv_font_conv', 'lv_font_conv.js');
      if (fs.existsSync(candidate)) {
        return candidate;
      }
    }
    return null;
  }
}

const converter = findConverter();
if (!converter) {
  console.error('lv_font_conv is not installed. Run: npx --yes lv_font_conv --help');
  process.exit(1);
}

const result = spawnSync(process.execPath, [
  converter,
  '--size', size,
  '--bpp', '2',
  '--format', 'lvgl',
  '--lv-font-name', fontName,
  '--output', output,
  '--font', sourceFont,
  '--symbols', symbols,
], {
  cwd: root,
  stdio: 'inherit',
});

if (result.error) {
  console.error(result.error.message);
}

process.exit(result.status === null ? 1 : result.status);
