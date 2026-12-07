import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const toolsDir = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(toolsDir, "..", "site");
const outDir = path.join(toolsDir, "qa");
fs.mkdirSync(outDir, { recursive: true });
const types = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".json": "application/json",
  ".svg": "image/svg+xml",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".png": "image/png",
  ".webp": "image/webp",
  ".woff2": "font/woff2"
};
const server = http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split("?")[0]);
  let file = path.join(root, url === "/" ? "index.html" : url);
  if (!file.startsWith(root)) {
    res.writeHead(403);
    res.end();
    return;
  }
  fs.readFile(file, (error, data) => {
    if (error) {
      res.writeHead(404);
      res.end("not found");
      return;
    }
    res.writeHead(200, { "content-type": types[path.extname(file)] || "application/octet-stream" });
    res.end(data);
  });
});
await new Promise((resolve) => server.listen(4174, resolve));

const browser = await chromium.launch();
const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, reducedMotion: "reduce" });
const page = await context.newPage();
const pages = [
  "index.html",
  "destinations.html",
  "region-kansai.html",
  "dest-kyoto.html",
  "interests.html",
  "interest-onsen.html",
  "plan.html",
  "plan-itineraries.html",
  "journal.html",
  "series-wild-japan.html",
  "news.html",
  "news-cherry-2026.html",
  "seasonal.html",
  "mapa.html",
  "forum.html",
  "sumo.html",
  "newsletter.html",
  "pacotes.html",
  "sobre.html",
  "contacto.html",
  "admin.html"
];

for (const file of pages) {
  const errors = [];
  const onError = (error) => errors.push("PAGE " + error.message);
  const onConsole = (message) => {
    if (message.type() === "error") errors.push("CONSOLE " + message.text());
  };
  page.on("pageerror", onError);
  page.on("console", onConsole);
  await page.goto("http://127.0.0.1:4174/" + file, { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(600);
  const info = await page.evaluate(() => {
    const images = Array.from(document.images);
    return {
      title: document.title,
      overflow: document.documentElement.scrollWidth - window.innerWidth,
      broken: images.filter((img) => !img.complete || img.naturalWidth === 0).map((img) => img.getAttribute("src")).slice(0, 6),
      h1: document.querySelector("h1")?.innerText.replace(/\n/g, " ").slice(0, 100),
      season: document.documentElement.getAttribute("data-season")
    };
  });
  console.log(file, JSON.stringify(info), errors.length ? errors.join(" | ") : "OK");
  page.off("pageerror", onError);
  page.off("console", onConsole);
  if (["index.html", "mapa.html", "admin.html", "dest-kyoto.html", "seasonal.html"].includes(file)) {
    await page.screenshot({ path: path.join(outDir, "new-" + file.replace(".html", "") + ".png"), fullPage: false });
  }
}

/* Admin flow */
const admin = await context.newPage();
const adminErrors = [];
admin.on("pageerror", (error) => adminErrors.push(error.message));
admin.on("console", (message) => { if (message.type() === "error") adminErrors.push(message.text()); });
await admin.goto("http://127.0.0.1:4174/admin.html", { waitUntil: "load" });
await admin.locator('[data-login-form] [name="password"]').fill("kuroki");
await admin.locator("[data-login-form] button[type=submit]").click();
await admin.waitForTimeout(700);
const appVisible = await admin.locator("[data-admin-app]").isVisible();
const stats = await admin.evaluate(() => ({
  pages: document.querySelector("[data-stat-pages]")?.textContent,
  season: document.querySelector("[data-admin-season-label]")?.textContent,
  rows: document.querySelectorAll(".admin-row").length,
  custom: document.querySelector("[data-stat-custom]")?.textContent
}));
console.log("ADMIN", { appVisible, stats, errors: adminErrors });

await admin.locator('[data-view-link="pages"]').click();
await admin.waitForTimeout(300);
await admin.locator("[data-page-new]").click();
await admin.waitForTimeout(250);
await admin.locator('[data-page-form] [name="title"]').fill("A slower Kyoto");
await admin.locator('[data-page-form] [name="summary"]').fill("A four-day Kyoto route for people who would rather sit down than tick boxes.");
await admin.locator('[data-page-form] [name="body"]').fill("Kyoto rewards the second visit.\n\n## Slow mornings\nStart before the buses. A temple garden at seven is a different building.\n\n- Walk the Philosopher's Path\n- Book one ryokan night\n\n> The point is not to see more. It is to notice more.");
await admin.locator("[data-page-submit]").click();
await admin.waitForTimeout(500);
const customStats = await admin.evaluate(() => ({
  custom: document.querySelector("[data-stat-custom]")?.textContent,
  rows: document.querySelectorAll(".admin-row").length,
  firstTitle: document.querySelector(".admin-row__title strong")?.textContent,
  customPages: JSON.parse(localStorage.getItem("kuroki.pages.custom") || "[]").length
}));
console.log("ADMIN ADD", customStats);
await admin.screenshot({ path: path.join(outDir, "new-admin-pages.png"), fullPage: false });

/* Season save */
await admin.locator('[data-view-link="season"]').click();
await admin.locator('[data-season-choice="autumn"]').click();
await admin.locator('[data-season-year]').fill("2027");
await admin.locator("[data-season-save]").click();
await admin.waitForTimeout(500);
const seasonState = await admin.evaluate(() => ({
  season: localStorage.getItem("kuroki.season"),
  year: localStorage.getItem("kuroki.year"),
  label: document.querySelector("[data-season-preview]")?.textContent
}));
console.log("ADMIN SEASON", seasonState);

/* Custom page render */
await admin.goto("http://127.0.0.1:4174/custom.html?slug=a-slower-kyoto", { waitUntil: "load" });
await admin.waitForTimeout(400);
const custom = await admin.evaluate(() => ({
  title: document.title,
  h1: document.querySelector("[data-custom-title]")?.textContent,
  paragraphs: document.querySelectorAll("[data-custom-body] p").length,
  h2: document.querySelector("[data-custom-body] h2")?.textContent,
  season: document.documentElement.getAttribute("data-season"),
  footerLinks: document.querySelectorAll(".site-footer__custom a").length
}));
console.log("CUSTOM", custom);
await admin.screenshot({ path: path.join(outDir, "new-custom.png"), fullPage: false });

/* Home reflects season, reviews and custom footer */
await admin.goto("http://127.0.0.1:4174/index.html", { waitUntil: "load" });
await admin.waitForTimeout(500);
const homeState = await admin.evaluate(() => ({
  season: document.documentElement.getAttribute("data-season"),
  label: document.querySelector("[data-season-label]")?.textContent,
  footerCustom: Array.from(document.querySelectorAll(".site-footer__custom a")).map((a) => a.textContent),
  reviews: document.querySelectorAll(".review-card").length
}));
console.log("HOME STATE", homeState);
await admin.screenshot({ path: path.join(outDir, "new-home-autumn.png"), fullPage: false });

await browser.close();
server.close();
