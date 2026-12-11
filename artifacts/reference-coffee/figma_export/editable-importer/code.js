// Offline importer: creates real Figma text, image and shape nodes.
// Import is append-only; existing user content is never removed.
figma.showUI(__html__, { width: 440, height: 340 });
let importing = false;
const fontCache = new Map();
const imageCache = new Map();

function parseColor(css) {
    const channels = css.match(/[\d.]+/g) || [0, 0, 0];
    return {
        color: { r: Number(channels[0]) / 255, g: Number(channels[1]) / 255, b: Number(channels[2]) / 255 },
        opacity: channels.length > 3 ? Number(channels[3]) : 1,
    };
}

function solidPaint(css) {
    const value = parseColor(css);
    return { type: 'SOLID', color: value.color, opacity: value.opacity };
}

function decodeBase64(value) {
    const alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
    const text = value.split(',')[1].replace(/=+$/, '');
    const output = new Uint8Array(Math.floor(text.length * 6 / 8));
    let buffer = 0;
    let bits = 0;
    let offset = 0;
    for (let index = 0; index < text.length; index += 1) {
        const number = alphabet.indexOf(text[index]);
        if (number < 0) continue;
        buffer = (buffer << 6) | number;
        bits += 6;
        if (bits >= 8) {
            bits -= 8;
            output[offset++] = (buffer >> bits) & 255;
        }
    }
    return output;
}

async function resolveFont(layer, availableFonts) {
    const key = `${layer.font}/${layer.weight}/${layer.italic}`;
    if (fontCache.has(key)) return fontCache.get(key);
    const serif = /Georgia|Times/i.test(layer.font);
    const families = [layer.font, serif ? 'Georgia' : 'Arial', serif ? 'Times New Roman' : 'Noto Sans', 'Inter'];
    let selected;
    for (const family of families) {
        const candidates = availableFonts.filter(item => item.fontName.family.toLowerCase() === family.toLowerCase());
        if (!candidates.length) continue;
        const desired = layer.italic ? /italic/i : layer.weight >= 600 ? /bold|semibold|semi bold/i : /regular|normal|book/i;
        selected = candidates.find(item => desired.test(item.fontName.style)) || candidates[0];
        break;
    }
    if (!selected) throw new Error(`No suitable font for ${layer.font}.`);
    await figma.loadFontAsync(selected.fontName);
    fontCache.set(key, selected.fontName);
    return selected.fontName;
}

async function createLayer(layer, parent, group, availableFonts) {
    let node;
    if (layer.type === 'text') {
        const font = await resolveFont(layer, availableFonts);
        node = figma.createText();
        node.fontName = font;
        node.fontSize = layer.size;
        node.characters = layer.text;
        node.textAutoResize = 'WIDTH_AND_HEIGHT';
        node.lineHeight = { unit: 'PIXELS', value: Math.max(layer.height, layer.size) };
        node.letterSpacing = { unit: 'PIXELS', value: layer.letterSpacing || 0 };
        node.fills = [solidPaint(layer.fill)];
    } else {
        node = figma.createRectangle();
        node.resize(Math.max(layer.width, 0.1), Math.max(layer.height, 0.1));
        if (layer.type === 'image' && layer.data) {
            let hash = imageCache.get(layer.src);
            if (!hash) {
                hash = figma.createImage(decodeBase64(layer.data)).hash;
                imageCache.set(layer.src, hash);
            }
            node.fills = [{ type: 'IMAGE', imageHash: hash, scaleMode: 'FILL' }];
        } else {
            node.fills = [solidPaint(layer.fill || 'rgba(0,0,0,0)')];
            node.cornerRadius = Math.min(layer.radius || 0, layer.width / 2, layer.height / 2);
            if (layer.stroke && layer.strokeWidth) {
                node.strokes = [solidPaint(layer.stroke)];
                node.strokeWeight = layer.strokeWidth;
                node.strokeAlign = 'INSIDE';
            }
        }
    }
    node.name = layer.name || layer.type;
    parent.appendChild(node);
    node.x = layer.x - (group ? group.x : 0);
    node.y = layer.y - (group ? group.y : 0);
    return node;
}

figma.ui.onmessage = async message => {
    if (message.type !== 'import' || importing) return;
    importing = true;
    const created = [];
    const report = [];
    try {
        const availableFonts = await figma.listAvailableFontsAsync();
        const existing = figma.currentPage.children;
        const startX = existing.length ? Math.max(...existing.map(node => node.x + node.width)) + 200 : 100;
        for (let index = 0; index < message.screens.length; index += 1) {
            const screen = message.screens[index];
            const frame = figma.createFrame();
            frame.name = `${screen.slug} / ${screen.name}`;
            frame.resize(screen.width, screen.height);
            frame.x = startX + (index % 3) * 1640;
            frame.y = 100 + Math.floor(index / 3) * 2200;
            frame.fills = [{ type: 'SOLID', color: { r: 246 / 255, g: 243 / 255, b: 235 / 255 } }];
            frame.clipsContent = true;
            created.push(frame);
            const groups = new Map();
            for (const group of screen.groups) {
                const container = figma.createFrame();
                container.name = group.name;
                container.resize(Math.max(group.width, 1), Math.max(group.height, 1));
                container.fills = [];
                container.clipsContent = false;
                frame.appendChild(container);
                container.x = group.x;
                container.y = group.y;
                groups.set(group.id, { node: container, data: group });
            }
            for (const layer of screen.layers) {
                if (layer.group < 0 && layer.name === 'body') continue;
                const group = groups.get(layer.group);
                await createLayer(layer, group ? group.node : frame, group ? group.data : null, availableFonts);
            }
            report.push({ id: frame.id, name: frame.name, layers: screen.layers.length });
            figma.ui.postMessage({ type: 'progress', text: `${index + 1}/6 — ${screen.name}` });
        }
        figma.currentPage.selection = created;
        figma.viewport.scrollAndZoomIntoView(created);
        figma.ui.postMessage({ type: 'complete', report });
        figma.notify('coffee_bean: 6 editable screens imported.');
    } catch (error) {
        // Remove only frames made by this failed attempt, never existing designs.
        created.forEach(frame => { if (!frame.removed) frame.remove(); });
        figma.ui.postMessage({ type: 'error', text: error.message || String(error) });
    } finally {
        importing = false;
    }
};