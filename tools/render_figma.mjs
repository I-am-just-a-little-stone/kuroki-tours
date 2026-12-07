import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const toolsDir = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(toolsDir, "..");
const pagesDir = path.join(root, "figma", "pages");
const outDir = path.join(toolsDir, "qa");
fs.mkdirSync(outDir, { recursive: true });

const fontFiles = [
  ["Fraunces", "normal", "300 700", "fraunces-variable-latin.woff2"],
  ["Fraunces", "italic", "300 700", "fraunces-italic-variable-latin.woff2"],
  ["Plus Jakarta Sans", "normal", "300 800", "plus-jakarta-sans-variable-latin.woff2"],
  ["IBM Plex Mono", "normal", "400", "ibm-plex-mono-400.woff2"],
  ["IBM Plex Mono", "normal", "500", "ibm-plex-mono-500.woff2"]
];

const fonts = fontFiles
  .map(([family, style, weight, file]) => {
    const base = path.join(root, "site", "assets", "fonts", file);
    if (!fs.existsSync(base)) {
      console.log("missing font", base);
      return "";
    }
    const data = fs.readFileSync(base).toString("base64");
    return `@font-face{font-family:"${family}";font-style:${style};font-weight:${weight};src:url(data:font/woff2;base64,${data}) format("woff2");}`;
  })
  .join("\n");

const css = `
${fonts}
html,body{margin:0;background:#111;}
svg{display:block;width:1440px;height:1024px;}
`;

const files = fs
  .readdirSync(pagesDir)
  .filter((file) => file.endsWith(".svg"))
  .sort();

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 1024 }, deviceScaleFactor: 1 });
for (const file of files) {
  const svg = fs.readFileSync(path.join(pagesDir, file), "utf8").replace(/^<\?xml[^>]*>\s*/, "");
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body>${svg}</body></html>`, {
    waitUntil: "domcontentloaded",
    timeout: 90000
  });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(250);
  const out = path.join(outDir, `figma-${file.replace(".svg", ".png")}`);
  await page.screenshot({ path: out });
  console.log(out);
}
await browser.close();
