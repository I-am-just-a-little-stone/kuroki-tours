import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..", "behance");
const outDir = path.join(root, "exports");
fs.mkdirSync(outDir, { recursive: true });

const mime = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".svg": "image/svg+xml",
  ".ttf": "font/ttf"
};

const server = http.createServer((req, res) => {
  const urlPath = decodeURIComponent(req.url.split("?")[0]);
  const rel = urlPath === "/" ? "index.html" : urlPath.replace(/^\/+/, "");
  const file = path.resolve(root, rel);
  if (!file.startsWith(root) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
    res.writeHead(404);
    res.end("not found");
    return;
  }
  res.writeHead(200, { "Content-Type": mime[path.extname(file).toLowerCase()] || "application/octet-stream" });
  fs.createReadStream(file).pipe(res);
});

await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const port = server.address().port;

const browser = await chromium.launch();
const context = await browser.newContext({
  viewport: { width: 1500, height: 1200 },
  deviceScaleFactor: 1,
  reducedMotion: "reduce",
  locale: "en-GB"
});
const page = await context.newPage();
await page.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: "networkidle", timeout: 60000 });
await page.evaluate(() => document.fonts.ready);
await page.evaluate(async () => {
  await Promise.all(Array.from(document.images).map((img) => {
    if (img.complete) return Promise.resolve();
    return new Promise((resolve) => {
      img.addEventListener("load", resolve, { once: true });
      img.addEventListener("error", resolve, { once: true });
      setTimeout(resolve, 8000);
    });
  }));
});
await page.waitForTimeout(500);

const boards = await page.$$(".board");
for (const board of boards) {
  const id = await board.getAttribute("data-export");
  const box = await board.boundingBox();
  const file = path.join(outDir, `${id}.jpg`);
  await board.screenshot({ path: file, type: "jpeg", quality: 95 });
  const size = fs.statSync(file).size;
  console.log(`${id}  ${Math.round(box.width)}x${Math.round(box.height)}  ${(size / 1024 / 1024).toFixed(2)} MB`);
}

await browser.close();
server.close();
console.log(`\nExported ${boards.length} boards to ${outDir}`);
