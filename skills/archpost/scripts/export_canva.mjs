import fs from "node:fs/promises";
import path from "node:path";
import { createRequire } from "node:module";

const [input, output] = process.argv.slice(2);
if (!input || !output) {
  throw new Error("Usage: node export_canva.mjs composition.json output.pptx");
}
const localRequire = createRequire(import.meta.url);
const bundled = process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES
  ?? path.resolve(path.dirname(process.execPath), "..", "node_modules");
const bundleRequire = createRequire(path.join(bundled, "archpost-runtime.cjs"));

function dependency(name) {
  let location;
  try {
    location = localRequire.resolve(name);
  } catch (error) {
    if (error.code !== "MODULE_NOT_FOUND") throw error;
    try {
      location = bundleRequire.resolve(name);
    } catch {
      throw new Error("Install PPTX dependencies with npm install --prefix skills/archpost.");
    }
  }
  return localRequire(location);
}

const PptxGenJS = dependency("pptxgenjs");
const sharp = dependency("sharp");
const source = path.resolve(input);
const root = await fs.realpath(path.dirname(source));
const spec = JSON.parse((await fs.readFile(source, "utf8")).replace(/^\uFEFF/, ""));
const format = spec.format ?? "carousel";
if (!["carousel", "infographic", "static"].includes(format)) {
  throw new Error("PPTX export supports carousel, infographic and static compositions.");
}
const [width, height] = spec.size ?? [1080, 1350];
const inch = (px) => px / 96;
const points = (px) => px * 0.75;
const pptx = new PptxGenJS();
pptx.defineLayout({ name: "Archpost", width: inch(width), height: inch(height) });
pptx.layout = "Archpost";

const fonts = {
  sans: "Segoe UI", "sans-bold": "Segoe UI", serif: "Georgia", "serif-bold": "Georgia",
};

function box([x, y, w, h]) {
  return { x: inch(x), y: inch(y), w: inch(w), h: inch(h) };
}

function fill(value) {
  let hex = value.replace(/^#/, "");
  if (/^[0-9a-f]{3}$/i.test(hex)) hex = [...hex].map((x) => x.repeat(2)).join("");
  if (!/^(?:[0-9a-f]{6}|[0-9a-f]{8})$/i.test(hex)) {
    throw new Error("Invalid hexadecimal color: " + value);
  }
  return {
    color: hex.slice(0, 6),
    ...(hex.length === 8 ? { transparency: 100 * (1 - parseInt(hex.slice(6), 16) / 255) } : {}),
  };
}

async function picture(layer, alternateText) {
  const file = await fs.realpath(path.resolve(root, layer.path));
  const relative = path.relative(root, file);
  if (relative === ".." || relative.startsWith(".." + path.sep) || path.isAbsolute(relative)) {
    throw new Error("Image paths must stay inside the composition folder.");
  }
  const original = sharp(file);
  const info = await original.metadata();
  if (!["png", "jpeg"].includes(info.format)) {
    throw new Error("PPTX export accepts PNG and JPEG images.");
  }
  const normalized = await original.autoOrient().png().toBuffer({ resolveWithObject: true });
  const [x, y, w, h] = layer.box;
  const fit = layer.fit ?? "cover";
  const raster = sharp(normalized.data);
  if (fit === "cover") {
    const [cx, cy] = layer.crop ?? [0.5, 0.5];
    const srcW = normalized.info.width;
    const srcH = normalized.info.height;
    const scale = Math.max(w / srcW, h / srcH);
    const cropW = Math.max(1, Math.min(srcW, Math.round(w / scale)));
    const cropH = Math.max(1, Math.min(srcH, Math.round(h / scale)));
    const left = Math.round((srcW - cropW) * cx);
    const top = Math.round((srcH - cropH) * cy);
    const clipped = await raster.extract({ left, top, width: cropW, height: cropH })
      .resize(w, h, { fit: "fill" }).png().toBuffer();
    return { ...box(layer.box), data: "image/png;base64," + clipped.toString("base64"), altText: alternateText };
  }
  if (fit === "contain") {
    const contained = await raster.resize(w, h, { fit: "inside" }).png()
      .toBuffer({ resolveWithObject: true });
    const pw = contained.info.width;
    const ph = contained.info.height;
    return {
      ...box([x + (w - pw) / 2, y + (h - ph) / 2, pw, ph]),
      data: "image/png;base64," + contained.data.toString("base64"), altText: alternateText,
    };
  }
  throw new Error("Unsupported picture fit: " + fit);
}

function addLine(slide, layer, objectName) {
  const x = Math.min(...layer.points.map(([x]) => x));
  const y = Math.min(...layer.points.map(([, y]) => y));
  const w = Math.max(1, ...layer.points.map(([px]) => px - x));
  const h = Math.max(1, ...layer.points.map(([, py]) => py - y));
  slide.addShape("custGeom", {
    ...box([x, y, w, h]), objectName,
    line: { ...fill(layer.fill), width: points(layer.width ?? 1) },
    points: layer.points.map(([px, py], i) => ({
      x: inch(px - x), y: inch(py - y), ...(i === 0 ? { moveTo: true } : {}),
    })),
  });
}

for (const scene of spec.slides) {
  const slide = pptx.addSlide();
  slide.background = fill(scene.background ?? "#FFFFFF");
  if (scene.alt) slide.addNotes(scene.alt);
  let imageCount = 0;
  for (const [index, layer] of scene.layers.entries()) {
    const objectName = layer.type + "-" + (index + 1);
    if (layer.type === "image") {
      const photo = await picture(layer, imageCount++ === 0 ? scene.alt : undefined);
      slide.addImage({ ...photo, objectName });
    } else if (layer.type === "rect") {
      slide.addShape("rect", {
        ...box(layer.box), objectName, fill: fill(layer.fill), line: { transparency: 100 },
      });
    } else if (layer.type === "text") {
      const fontKey = layer.font ?? "sans";
      const fontFace = fonts[fontKey];
      if (!fontFace || spec.fonts?.[fontKey]) {
        throw new Error("Map custom fonts to a supported family before PPTX export.");
      }
      slide.addText(layer.text, {
        ...box(layer.box), objectName, margin: 0, fontFace,
        fontSize: Math.round(points(layer.size) * 2) / 2,
        bold: fontKey.endsWith("-bold"), color: fill(layer.color ?? "#222222").color,
        align: layer.align ?? "left", valign: "top", wrap: true,
        lineSpacingMultiple: 1 + (layer.line_gap ?? 0) / (layer.size * 1.2),
      });
    } else if (layer.type === "line") {
      addLine(slide, layer, objectName);
    } else {
      throw new Error("Unsupported PPTX layer: " + layer.type);
    }
  }
}

const destination = path.resolve(output);
await fs.mkdir(path.dirname(destination), { recursive: true });
await pptx.writeFile({ fileName: destination, compression: true });
