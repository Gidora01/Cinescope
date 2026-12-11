// Offline Frame importer. Creates native Figma text, image and shape layers.
// Existing user content is never modified. All assets arrive from embedded UI data.
figma.showUI(__html__, {
  width: 480,
  height: 470,
  themeColors: true
});
let importing = false;
let imported = false;
const fonts = new Map();
const images = new Map();

function color(css) {
  const values = (css.match(/[\d.]+/g) || ['0', '0', '0']).map(Number);
  return {
    type: 'SOLID',
    color: {
      r: values[0] / 255,
      g: values[1] / 255,
      b: values[2] / 255
    },
    opacity: values.length > 3 ? values[3] : 1
  };
}

function decode(data) {
  const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
  const value = data.slice(data.indexOf(',') + 1).replace(/=+$/, '');
  const bytes = new Uint8Array(Math.floor(value.length * 6 / 8));
  let buffer = 0,
    bits = 0,
    offset = 0;
  for (const char of value) {
    const number = chars.indexOf(char);
    if (number < 0) continue;
    buffer = (buffer << 6) | number;
    bits += 6;
    if (bits >= 8) {
      bits -= 8;
      bytes[offset++] = (buffer >> bits) & 255;
    }
  }
  return bytes;
}
async function resolveFont(layer, available) {
  const key = `${layer.font}/${layer.weight}`;
  if (fonts.has(key)) return fonts.get(key);
  let selected;
  for (const family of [layer.font, 'Inter', 'Arial', 'Noto Sans']) {
    const choices = available.filter(item => item.fontName.family.toLowerCase() === family
      .toLowerCase());
    if (!choices.length) continue;
    const desired = layer.weight >= 700 ? /^(bold|black|heavy)$/i : layer.weight >= 600 ?
      /semi.?bold|demi/i : /regular|normal|book/i;
    selected = choices.find(item => desired.test(item.fontName.style)) || choices.find(item => !
      /italic/i.test(item.fontName.style)) || choices[0];
    break;
  }
  if (!selected) throw new Error('No usable font. Enable Inter or Arial and retry.');
  await figma.loadFontAsync(selected.fontName);
  fonts.set(key, selected.fontName);
  return selected.fontName;
}
async function layerNode(layer, parent, group, available, assets) {
  let node;
  if (layer.type === 'text') {
    const fontName = await resolveFont(layer, available);
    node = figma.createText();
    parent.appendChild(node);
    node.fontName = fontName;
    node.fontSize = layer.size;
    node.characters = layer.text;
    // Browsers use fallback fonts for stars/arrows; preserve that in native text.
    if (/[★↗←→●✓▾]/.test(layer.text)) {
      const symbolFont = await resolveFont({
        font: 'Segoe UI Symbol',
        weight: 400
      }, available);
      for (let i = 0; i < layer.text.length; i++) {
        if (/[★↗←→●✓▾]/.test(layer.text[i])) node.setRangeFontName(i, i + 1, symbolFont);
      }
    }
    node.lineHeight = {
      unit: 'PIXELS',
      value: layer.lineHeight || layer.size * 1.5
    };
    node.letterSpacing = {
      unit: 'PIXELS',
      value: layer.letterSpacing || 0
    };
    node.fills = [color(layer.fill)];
    node.textAutoResize = 'NONE';
    node.resize(Math.max(layer.width + 2, 1), Math.max(layer.height, layer.size));
    node.textAutoResize = 'HEIGHT';
  } else {
    node = figma.createRectangle();
    parent.appendChild(node);
    node.resize(Math.max(layer.width, 0.1), Math.max(layer.height, 0.1));
    node.cornerRadius = Math.min(layer.radius || 0, layer.width / 2, layer.height / 2);
    if (layer.type === 'image') {
      const asset = assets[layer.asset];
      if (!asset || !asset.data) throw new Error(`Missing artwork: ${layer.asset}`);
      let hash = images.get(layer.asset);
      if (!hash) {
        hash = figma.createImage(decode(asset.data)).hash;
        images.set(layer.asset, hash);
      }
      node.fills = [{
        type: 'IMAGE',
        imageHash: hash,
        scaleMode: 'FILL'
      }];
    } else {
      node.fills = [color(layer.fill || 'rgba(0,0,0,0)')];
      if (layer.stroke && layer.strokeWidth) {
        node.strokes = [color(layer.stroke)];
        node.strokeWeight = layer.strokeWidth;
        node.strokeAlign = 'INSIDE';
      }
    }
  }
  node.name = layer.name || layer.type;
  node.x = layer.x - (group ? group.x : 0);
  node.y = layer.y - (group ? group.y : 0);
  return node;
}

figma.ui.onmessage = async message => {
  if (message.type === 'close') {
    figma.closePlugin();
    return;
  }
  if (message.type !== 'import' || importing || imported) return;
  importing = true;
  const created = [];
  const mapped = new Map();
  const report = [];
  const warnings = [];
  try {
    if (!Array.isArray(message.screens) || !message.screens.length) throw new Error(
      'No screens selected.');
    const available = await figma.listAvailableFontsAsync();
    const existing = figma.currentPage.children;
    const startX = existing.reduce((max, node) => Math.max(max, node.x + node.width), 0) + 160;
    let x = startX,
      y = 100,
      rowHeight = 0;
    for (let i = 0; i < message.screens.length; i++) {
      const screen = message.screens[i];
      if (i && i % 3 === 0) {
        x = startX;
        y += rowHeight + 180;
        rowHeight = 0;
      }
      const frame = figma.createFrame();
      created.push(frame);
      frame.name = `${screen.slug} / ${screen.viewport} / ${screen.state}`;
      frame.resize(screen.width, screen.height);
      frame.x = x;
      frame.y = y;
      frame.fills = [color('rgb(18,18,18)')];
      frame.clipsContent = true;
      mapped.set(`${screen.viewport}:${screen.slug}`, frame);
      const groups = new Map();
      for (const group of screen.groups) {
        const container = figma.createFrame();
        frame.appendChild(container);
        container.name = group.name;
        container.resize(Math.max(1, group.width), Math.max(1, group.height));
        container.x = group.x;
        container.y = group.y;
        container.fills = [];
        container.clipsContent = false;
        groups.set(group.id, {
          node: container,
          data: group
        });
      }
      for (const layer of screen.layers) {
        const group = groups.get(layer.group);
        await layerNode(layer, group ? group.node : frame, group ? group.data : null, available,
          message.assets);
      }
      x += screen.width + 160;
      rowHeight = Math.max(rowHeight, screen.height);
      report.push({
        name: frame.name,
        id: frame.id,
        layers: screen.layers.length
      });
      figma.ui.postMessage({
        type: 'progress',
        text: `${i + 1}/${message.screens.length} — ${screen.name}`
      });
    }
    if (message.prototype) {
      for (const screen of message.screens) {
        const frame = mapped.get(`${screen.viewport}:${screen.slug}`);
        for (const link of screen.links || []) {
          const target = mapped.get(`${screen.viewport}:${link.target}`);
          // NAVIGATE requires another top-level frame on the same page.
          if (!target || target.id === frame.id) continue;
          if (target.parent !== figma.currentPage || frame.parent !== figma.currentPage)
            continue;
          const hotspot = figma.createRectangle();
          frame.appendChild(hotspot);
          hotspot.name = `↗ ${link.label}`;
          hotspot.resize(link.width, link.height);
          hotspot.x = link.x;
          hotspot.y = link.y;
          hotspot.fills = [{
            type: 'SOLID',
            color: {
              r: 0,
              g: 0,
              b: 0
            },
            opacity: 0
          }];
          try {
            await hotspot.setReactionsAsync([{
              trigger: {
                type: 'ON_CLICK'
              },
              actions: [{
                type: 'NODE',
                destinationId: target.id,
                navigation: 'NAVIGATE',
                transition: null,
                preserveScrollPosition: false
              }]
            }]);
          } catch (error) {
            // An optional prototype failure must not discard editable designs.
            hotspot.remove();
            warnings.push(`${screen.slug}: ${link.label} — ${error.message || String(error)}`);
          }
        }
      }
    }
    imported = true;
    figma.currentPage.selection = created;
    figma.viewport.scrollAndZoomIntoView(created);
    figma.ui.postMessage({
      type: 'complete',
      report,
      warnings
    });
    figma.notify(`Frame: ${created.length} editable screens imported.`);
  } catch (error) {
    created.forEach(frame => {
      if (!frame.removed) frame.remove();
    });
    images.clear();
    figma.ui.postMessage({
      type: 'error',
      text: error.message || String(error)
    });
  } finally {
    importing = false;
  }
};
