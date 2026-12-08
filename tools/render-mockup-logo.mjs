import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const here = path.dirname(fileURLToPath(import.meta.url));
const brand = path.resolve(here, "..", "figma", "brand");
const outDir = path.resolve(here, "..", "mockups", "assets");
fs.mkdirSync(outDir, { recursive: true });

const jobs = [
  { name: "logo-ink", file: "kuroki-logo-horizontal.svg", width: 870, height: 290 },
  { name: "logo-paper", file: "kuroki-logo-horizontal-reversed.svg", width: 870, height: 290 },
  { name: "symbol-ink", file: "kuroki-symbol.svg", width: 256, height: 256 },
  { name: "symbol-paper", file: "kuroki-symbol-reversed.svg", width: 256, height: 256 }
];

const browser = await chromium.launch();

for (const job of jobs) {
  const svg = fs.readFileSync(path.join(brand, job.file), "utf8");
  const page = await browser.newPage({
    viewport: { width: job.width, height: job.height },
    deviceScaleFactor: 3
  });
  await page.setContent(
    `<style>html,body{margin:0;background:transparent;overflow:hidden}svg{display:block;width:${job.width}px;height:${job.height}px}</style>${svg}`,
    { waitUntil: "load" }
  );
  await page.screenshot({
    path: path.join(outDir, `${job.name}.png`),
    omitBackground: true
  });
  console.log(`${job.name} ${job.width}x${job.height} @3x`);
  await page.close();
}

await browser.close();
