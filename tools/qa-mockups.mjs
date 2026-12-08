import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { chromium } from "playwright";

const here = path.dirname(fileURLToPath(import.meta.url));
const index = path.resolve(here, "..", "mockups", "index.html");
const out = path.resolve(here, "..", "mockups", "assets", "qa");
fs.mkdirSync(out, { recursive: true });

const browser = await chromium.launch();
const errors = [];

const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 1 });
const page = await context.newPage();
page.on("console", (msg) => {
  if (msg.type() === "error") errors.push(`console: ${msg.text()}`);
});
page.on("pageerror", (err) => errors.push(`pageerror: ${err.message}`));

await page.goto(pathToFileURL(index).href, { waitUntil: "load" });
await page.evaluate(() => document.fonts.ready);
await page.waitForTimeout(1200);

const report = await page.evaluate(() => {
  const images = Array.from(document.images).map((img) => ({
    src: img.getAttribute("src"),
    ok: img.complete && img.naturalWidth > 0,
    width: img.naturalWidth,
    height: img.naturalHeight
  }));
  return {
    title: document.title,
    images,
    cards: document.querySelectorAll(".card").length,
    h1: document.querySelector("h1")?.innerText,
    bodyWidth: document.body.scrollWidth,
    viewport: window.innerWidth
  };
});

console.log(JSON.stringify(report, null, 2));
console.log("errors:", errors.length ? errors : "none");

await page.screenshot({ path: path.join(out, "index-desktop-top.png") });
await page.evaluate(() => window.scrollTo(0, 760));
await page.waitForTimeout(400);
await page.screenshot({ path: path.join(out, "index-desktop-grid.png") });

const mobile = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
const mobilePage = await mobile.newPage();
await mobilePage.goto(pathToFileURL(index).href, { waitUntil: "load" });
await mobilePage.evaluate(() => document.fonts.ready);
await mobilePage.waitForTimeout(800);
await mobilePage.screenshot({ path: path.join(out, "index-mobile-top.png") });
const mobileWidth = await mobilePage.evaluate(() => ({ scroll: document.body.scrollWidth, viewport: window.innerWidth }));
console.log("mobile width:", mobileWidth);

await browser.close();
