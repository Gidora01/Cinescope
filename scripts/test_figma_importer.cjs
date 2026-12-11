/* Contract smoke test for native editable import, navigation, and rollback.
   This does not replace running the plugin inside the Figma application. */
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const dir = path.join(root, 'artifacts', 'frame-figma', 'figma_export');
const screens = JSON.parse(fs.readFileSync(path.join(dir, 'screens.json'), 'utf8'));
const assets = JSON.parse(fs.readFileSync(path.join(dir, 'assets.json'), 'utf8'));
const code = fs.readFileSync(path.join(dir, 'editable-importer', 'code.js'), 'utf8');

function environment(rejectReactions = false) {
  let serial = 0;
  const nodes = [];
  const reports = [];

  function node(type) {
    const n = {
      id: String(++serial),
      type,
      x: 0,
      y: 0,
      width: 0,
      height: 0,
      children: [],
      removed: false,
      appendChild(child) {
        if (child.parent) {
          child.parent.children = child.parent.children.filter(n => n !== child);
        }
        child.parent = this;
        this.children.push(child);
      },
      resize(w, h) {
        assert(Number.isFinite(w) && w > 0);
        assert(Number.isFinite(h) && h > 0);
        this.width = w;
        this.height = h;
      },
      async setReactionsAsync(reactions) {
        let frame = this;
        while (frame.parent && frame.parent.type !== 'PAGE') frame = frame.parent;
        const target = nodes.find(n => n.id === reactions[0].actions[0].destinationId);
        assert(target && target.parent?.type === 'PAGE', 'Destination must be top-level');
        assert.notEqual(target.id, frame.id, 'NAVIGATE must not target its own frame');
        if (rejectReactions) throw new Error('Simulated prototype API rejection');
        this.reactions = reactions;
      },
      setRangeFontName(start, end, font) {
        assert(start >= 0 && end <= this.characters.length);
        this.symbolRuns = (this.symbolRuns || 0) + 1;
      },
      remove() {
        this.removed = true;
        if (this.parent) this.parent.children = this.parent.children.filter(n => n !== this);
      }
    };
    nodes.push(n);
    return n;
  }
  const page = node('PAGE');
  const existing = node('FRAME');
  existing.x = 50;
  existing.width = 200;
  page.appendChild(existing);
  const figma = {
    currentPage: page,
    ui: {
      postMessage(m) {
        reports.push(m);
      }
    },
    showUI() {},
    notify() {},
    closePlugin() {},
    viewport: {
      scrollAndZoomIntoView() {}
    },
    async listAvailableFontsAsync() {
      return [...['Regular', 'SemiBold', 'Bold'].map(style => ({
        fontName: {
          family: 'Segoe UI',
          style
        }
      })), {
        fontName: {
          family: 'Segoe UI Symbol',
          style: 'Regular'
        }
      }];
    },
    async loadFontAsync(font) {
      assert(['Segoe UI', 'Segoe UI Symbol'].includes(font.family));
    },
    createFrame() {
      const n = node('FRAME');
      page.appendChild(n);
      return n;
    },
    createRectangle() {
      const n = node('RECTANGLE');
      page.appendChild(n);
      return n;
    },
    createText() {
      const n = node('TEXT');
      page.appendChild(n);
      return n;
    },
    createImage(bytes) {
      assert(bytes instanceof Uint8Array);
      assert(bytes.length > 100);
      return {
        hash: 'image-' + bytes.length
      };
    }
  };
  vm.runInNewContext(code, {
    figma,
    __html__: '',
    Uint8Array,
    Map,
    console
  });
  return {
    figma,
    nodes,
    reports,
    page,
    existing
  };
}
(async () => {
  assert.equal(screens.length, 10);
  assert.equal(Object.keys(assets).length, 10);
  for (const screen of screens) {
    assert(screen.layers.some(l => l.type === 'text'));
    assert(screen.width === 390 || screen.width === 1440);
    const ids = new Set(screen.groups.map(g => g.id));
    for (const layer of screen.layers) {
      assert(ids.has(layer.group));
      assert(Number.isFinite(layer.x) && Number.isFinite(layer.y));
      assert(layer.y >= 0 && layer.y + layer.height <= screen.height + 2,
        `${screen.slug}: vertical overflow ${layer.name}`);
      assert(layer.x >= 0 && layer.x + layer.width <= screen.width + 2,
        `${screen.slug}: horizontal overflow ${layer.name}`);
      if (layer.type === 'image') assert(assets[layer.asset]);
      if (layer.type === 'text') assert(layer.lineHeight > 0);
    }
  }
  const e = environment();
  await e.figma.ui.onmessage({
    type: 'import',
    screens,
    assets,
    prototype: true
  });
  const complete = e.reports.find(m => m.type === 'complete');
  assert(complete, JSON.stringify(e.reports.at(-1)));
  assert.equal(complete.report.length, 10);
  const textNodes = e.nodes.filter(n => n.type === 'TEXT');
  assert.equal(textNodes.length, screens.reduce((n, s) => n + s.layers.filter(l => l.type ===
    'text').length, 0));
  assert(textNodes.every(n => n.textAutoResize === 'HEIGHT' && typeof n.characters ===
    'string'));
  assert(e.nodes.some(n => n.fills?.[0]?.type === 'IMAGE'));
  assert(e.nodes.filter(n => n.reactions).length > 100);
  const count = e.nodes.length;
  await e.figma.ui.onmessage({
    type: 'import',
    screens,
    assets,
    prototype: true
  });
  assert.equal(e.nodes.length, count, 'Duplicate click must be ignored');
  assert(!e.existing.removed, 'Existing content must remain');
  const partial = environment(true);
  await partial.figma.ui.onmessage({
    type: 'import',
    screens,
    assets,
    prototype: true
  });
  const warningResult = partial.reports.find(m => m.type === 'complete');
  assert(warningResult, 'Prototype rejection must preserve imported design');
  assert(warningResult.warnings.length > 0);
  assert.equal(partial.page.children.length, 11);
  const fail = environment();
  const imageScreen = screens.find(s => s.layers.some(l => l.type === 'image'));
  await fail.figma.ui.onmessage({
    type: 'import',
    screens: [imageScreen],
    assets: {},
    prototype: false
  });
  assert(fail.reports.some(m => m.type === 'error'));
  assert.deepEqual(fail.page.children, [fail.existing],
    'Failed import removes only its new frame');
  console.log(
    `PASS: ${screens.length} screens, ${textNodes.length} native text layers, image fills, navigation, duplicate prevention and rollback.`
  );
})().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
