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
  ".svg": "image/svg+xml",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".png": "image/png",
  ".webp": "image/webp",
  ".woff2": "font/woff2"
};

const server = http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split("?")[0]);
  const file = path.join(root, url === "/" ? "index.html" : url);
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

await new Promise((resolve) => server.listen(4179, resolve));
console.log("QA server on http://127.0.0.1:4179");

const browser = await chromium.launch();
const base = "http://127.0.0.1:4179/";
const problems = [];
const results = {};

function attach(page, label) {
  page.on("pageerror", (error) => problems.push(`${label}: page error — ${error.message}`));
  page.on("console", (message) => {
    if (message.type() !== "error") return;
    const text = message.text();
    if (/tile\.openstreetmap|Failed to load resource|net::ERR/.test(text)) return;
    problems.push(`${label}: console — ${text}`);
  });
}

async function waitImages(page) {
  await page.evaluate(async () => {
    const height = document.documentElement.scrollHeight;
    for (let y = 0; y < height; y += 760) {
      window.scrollTo(0, y);
      await new Promise((r) => setTimeout(r, 25));
    }
    window.scrollTo(0, 0);
  });
  await page.waitForTimeout(160);
}

/* -------------------------------------------------------------------------
   1. Every public page: DCL, h1, overflow, console errors
   ------------------------------------------------------------------------- */
const allFiles = fs.readdirSync(root).filter((f) => f.endsWith(".html"));
const publicFiles = allFiles.filter((f) => !["custom.html"].includes(f)).sort();
const context = await browser.newContext({
  viewport: { width: 1440, height: 1000 },
  reducedMotion: "reduce"
});
const page = await context.newPage();
attach(page, "page-pass");

for (const file of publicFiles) {
  const label = `page:${file}`;
  const errorsBefore = problems.length;
  let info = null;
  try {
    await page.goto(base + file, { waitUntil: "domcontentloaded", timeout: 60000 });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(120);
    info = await page.evaluate(() => ({
      title: document.title,
      h1: (document.querySelector("h1")?.innerText || "").replace(/\s+/g, " ").trim(),
      overflow: document.documentElement.scrollWidth - window.innerWidth,
      ready: document.readyState
    }));
    if (!info.title) problems.push(`${label}: missing title`);
    if (!info.h1) problems.push(`${label}: missing h1`);
    if (info.overflow > 2) problems.push(`${label}: horizontal overflow ${info.overflow}px`);
    results[file] = info;
  } catch (error) {
    problems.push(`${label}: navigation — ${error.message.split("\n")[0]}`);
  }
  if (problems.length > errorsBefore) {
    for (let i = errorsBefore; i < problems.length; i++) console.log("PROBLEM", problems[i]);
  }
}
console.log(`Page pass complete: ${publicFiles.length} pages`);

/* Core screenshots and lazy-image check */
const screens = [
  "index.html",
  "destinations.html",
  "mapa.html",
  "seasonal.html",
  "pacotes.html",
  "pacote-imersao.html",
  "journal.html",
  "interests.html",
  "plan.html",
  "news.html",
  "forum.html",
  "newsletter.html",
  "sobre.html",
  "contacto.html",
  "credits.html",
  "404.html",
  "report.html"
];
for (const file of screens) {
  const errorsBefore = problems.length;
  try {
    await page.goto(base + file, { waitUntil: "domcontentloaded", timeout: 60000 });
    await page.evaluate(() => document.fonts.ready);
    await waitImages(page);
    const info = await page.evaluate(() => {
      const images = Array.from(document.images);
      const broken = images
        .filter((img) => img.complete && img.naturalWidth === 0)
        .map((img) => img.getAttribute("src"));
      return {
        broken,
        overflow: document.documentElement.scrollWidth - window.innerWidth,
        images: images.length
      };
    });
    if (info.broken.length) problems.push(`${file}: broken images — ${info.broken.join(", ")}`);
    if (info.overflow > 2) problems.push(`${file}: screenshot pass overflow ${info.overflow}px`);
    await page.screenshot({ path: path.join(outDir, `final-${file.replace(".html", "")}.png`), fullPage: false });
    results[file] = { ...(results[file] || {}), ...info };
  } catch (error) {
    problems.push(`${file}: screenshot pass — ${error.message.split("\n")[0]}`);
  }
  if (problems.length > errorsBefore) console.log("PROBLEM", problems.slice(errorsBefore).join("\nPROBLEM "));
}
console.log("Screenshot pass complete");

/* -------------------------------------------------------------------------
   2. All 69 destination guides: h1, corruption, images, overflow
   ------------------------------------------------------------------------- */
const guides = publicFiles.filter((f) => /^dest-.+\.html$/.test(f));
let guideOk = 0;
for (const file of guides) {
  const errorsBefore = problems.length;
  try {
    await page.goto(base + file, { waitUntil: "domcontentloaded", timeout: 60000 });
    await page.evaluate(() => document.fonts.ready);
    const info = await page.evaluate(() => ({
      h1: (document.querySelector("h1")?.innerText || "").replace(/\s+/g, " ").trim(),
      text: document.querySelector("main")?.innerText || "",
      overflow: document.documentElement.scrollWidth - window.innerWidth,
      title: document.title
    }));
    if (!info.h1) problems.push(`${file}: guide missing h1`);
    if (/â€|Ã|�/.test(info.text)) problems.push(`${file}: mojibake in main copy`);
    if (info.overflow > 2) problems.push(`${file}: guide overflow ${info.overflow}px`);
    if (!info.title.includes("Kuroki")) problems.push(`${file}: title missing brand`);
    guideOk++;
  } catch (error) {
    problems.push(`${file}: guide navigation — ${error.message.split("\n")[0]}`);
  }
  if (problems.length > errorsBefore) {
    for (let i = errorsBefore; i < problems.length; i++) console.log("PROBLEM", problems[i]);
  }
}
console.log(`Guide pass complete: ${guideOk}/${guides.length}`);

/* -------------------------------------------------------------------------
   3. Homepage carousel + season
   ------------------------------------------------------------------------- */
await context.clearCookies();
try {
  await page.goto(base + "index.html", { waitUntil: "domcontentloaded" });
  await page.waitForTimeout(700);
  const before = await page.evaluate(() => ({
    active: Array.from(document.querySelectorAll("[data-hero-slide]")).findIndex((el) => el.classList.contains("is-active")),
    caption: document.querySelector("[data-hero-caption]")?.textContent.trim(),
    season: document.documentElement.getAttribute("data-season"),
    label: document.querySelector("[data-season-label]")?.textContent.trim()
  }));
  await page.locator("[data-hero-next]").click();
  await page.waitForTimeout(900);
  const after = await page.evaluate(() => ({
    active: Array.from(document.querySelectorAll("[data-hero-slide]")).findIndex((el) => el.classList.contains("is-active")),
    caption: document.querySelector("[data-hero-caption]")?.textContent.trim()
  }));
  if (before.active === after.active) problems.push("home: hero carousel next did not change slide");
  if (before.caption === after.caption) problems.push("home: hero caption did not change with slide");
  if (!["spring", "summer", "autumn", "winter"].includes(before.season)) problems.push("home: invalid default season");
  results.home = { carouselBefore: before, carouselAfter: after };
  console.log("Home carousel", results.home);
} catch (error) {
  problems.push("home interaction: " + error.message.split("\n")[0]);
}

/* -------------------------------------------------------------------------
   4. Seasonal tabs
   ------------------------------------------------------------------------- */
try {
  await page.goto(base + "index.html", { waitUntil: "domcontentloaded" });
  await page.waitForTimeout(350);
  const tab = page.locator('[data-season-tab="summer"]');
  if (await tab.count()) {
    await tab.click();
    await page.waitForTimeout(350);
    const state = await page.evaluate(() => ({
      selected: document.querySelector('[data-season-tab="summer"]')?.getAttribute("aria-selected"),
      panelHidden: document.querySelector('[data-season-panel="summer"]')?.hidden
    }));
    if (state.selected !== "true" || state.panelHidden !== false) {
      problems.push("seasonal: summer tab did not activate its panel");
    }
    results.seasonal = state;
    console.log("Seasonal tab", state);
  } else {
    problems.push("seasonal: summer tab not found");
  }
} catch (error) {
  problems.push("seasonal interaction: " + error.message.split("\n")[0]);
}

/* -------------------------------------------------------------------------
   5. Atlas: rows, filters, popup, transport dialog, deep link
   ------------------------------------------------------------------------- */
try {
  await page.goto(base + "mapa.html", { waitUntil: "domcontentloaded", timeout: 45000 });
  await page.waitForTimeout(1800);
  const start = await page.evaluate(() => ({
    rows: document.querySelectorAll(".map-row").length,
    count: document.querySelector("[data-map-count]")?.textContent.trim(),
    canvas: !!document.querySelector("#atlas-map .leaflet-pane")
  }));
  if (start.rows !== 209) problems.push(`map: expected 209 rows, got ${start.rows}`);
  if (!start.canvas) problems.push("map: Leaflet canvas missing");
  await page.selectOption("[data-map-region]", "kansai");
  await page.waitForTimeout(800);
  const filtered = await page.evaluate(() => ({
    rows: document.querySelectorAll(".map-row").length,
    count: document.querySelector("[data-map-count]")?.textContent.trim()
  }));
  if (filtered.rows !== 20) problems.push(`map: Kansai filter expected 20 rows, got ${filtered.rows}`);
  await page.locator(".map-row").first().click();
  await page.waitForTimeout(1200);
  const popup = await page.locator(".leaflet-popup").count();
  if (!popup) problems.push("map: clicking a row did not open a popup");
  const transport = page.locator("[data-transport]").first();
  if (await transport.count()) {
    await transport.click();
    await page.waitForTimeout(350);
    const open = await page.locator("[data-transport-dialog]").evaluate((el) => el.open);
    if (!open) problems.push("map: transport dialog did not open");
    await page.locator("[data-modal-close]").click();
  } else {
    problems.push("map: transport trigger missing in popup");
  }
  results.map = { start, filtered, popup };
  await page.screenshot({ path: path.join(outDir, "final-map-popup.png"), fullPage: false });

  await page.goto(base + "mapa.html?region=kansai", { waitUntil: "domcontentloaded", timeout: 45000 });
  await page.waitForTimeout(1400);
  const deep = await page.evaluate(() => ({
    value: document.querySelector("[data-map-region]")?.value,
    rows: document.querySelectorAll(".map-row").length
  }));
  if (deep.value !== "kansai" || deep.rows !== 20) problems.push("map: region deep link did not apply");
  results.mapDeepLink = deep;
  console.log("Map", results.map, results.mapDeepLink);
} catch (error) {
  problems.push("map interaction: " + error.message.split("\n")[0]);
}

/* -------------------------------------------------------------------------
   6. Mobile: overflow + menu
   ------------------------------------------------------------------------- */
const mobile = await browser.newContext({
  viewport: { width: 390, height: 844 },
  isMobile: true,
  hasTouch: true,
  reducedMotion: "reduce"
});
const mpage = await mobile.newPage();
attach(mpage, "mobile");
try {
  await mpage.goto(base + "index.html", { waitUntil: "domcontentloaded" });
  await mpage.waitForTimeout(500);
  const overflow = await mpage.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  if (overflow > 2) problems.push(`mobile home: overflow ${overflow}px`);
  await mpage.locator("[data-menu-toggle]").click();
  await mpage.waitForTimeout(350);
  const opened = await mpage.evaluate(() => ({
    open: document.querySelector("[data-menu]")?.classList.contains("is-open"),
    locked: document.body.classList.contains("is-locked"),
    expanded: document.querySelector("[data-menu-toggle]")?.getAttribute("aria-expanded")
  }));
  if (!opened.open || !opened.locked || opened.expanded !== "true") problems.push("mobile menu: did not open correctly");
  await mpage.screenshot({ path: path.join(outDir, "final-mobile-menu.png"), fullPage: false });
  await mpage.locator("[data-menu-toggle]").click();
  await mpage.waitForTimeout(300);
  const closed = await mpage.evaluate(() => document.querySelector("[data-menu]")?.classList.contains("is-open"));
  if (closed) problems.push("mobile menu: did not close");
  await mpage.goto(base + "mapa.html", { waitUntil: "domcontentloaded", timeout: 45000 });
  await mpage.waitForTimeout(1200);
  const mapOverflow = await mpage.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  if (mapOverflow > 2) problems.push(`mobile map: overflow ${mapOverflow}px`);
  await mpage.screenshot({ path: path.join(outDir, "final-mobile-map.png"), fullPage: false });
  const packageOverflow = {};
  for (const file of ["pacotes.html", "pacote-essencial.html", "pacote-explorador.html", "pacote-imersao.html"]) {
    await mpage.goto(base + file, { waitUntil: "domcontentloaded", timeout: 60000 });
    await mpage.waitForTimeout(150);
    packageOverflow[file] = await mpage.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    if (packageOverflow[file] > 2) problems.push(`mobile ${file}: overflow ${packageOverflow[file]}px`);
  }
  results.mobile = { overflow, opened, closed, mapOverflow, packageOverflow };
  console.log("Mobile", results.mobile);
} catch (error) {
  problems.push("mobile interaction: " + error.message.split("\n")[0]);
}
await mobile.close();

/* -------------------------------------------------------------------------
   7. Admin: login, season, hide page, custom page, review, settings, reset
   ------------------------------------------------------------------------- */
const adminContext = await browser.newContext({ viewport: { width: 1440, height: 1000 }, reducedMotion: "reduce" });
const admin = await adminContext.newPage();
attach(admin, "admin");
try {
  await admin.goto(base + "admin.html", { waitUntil: "domcontentloaded" });
  await admin.fill('[data-login-form] [name="user"]', "studio");
  await admin.fill('[data-login-form] [name="password"]', "kuroki");
  await admin.locator('[data-login-form] button[type="submit"]').click();
  await admin.waitForSelector("[data-admin-app]:not([hidden])", { timeout: 5000 });
  const login = await admin.evaluate(() => ({
    app: !document.querySelector("[data-admin-app]").hidden,
    login: !document.querySelector("[data-admin-login]").hidden,
    pages: document.querySelector("[data-page-count]")?.textContent.trim()
  }));
  if (!login.app || login.login) problems.push("admin: login did not reveal the app");
  if (login.pages !== "133 pages") problems.push(`admin: registry count is ${login.pages}`);
  await admin.screenshot({ path: path.join(outDir, "final-admin-overview.png"), fullPage: false });

  /* Season save */
  await admin.locator('[data-view-link="season"]').click();
  await admin.locator('[data-season-choice="autumn"]').click();
  await admin.fill("[data-season-year]", "2027");
  await admin.locator("[data-season-save]").click();
  await admin.waitForTimeout(250);
  const seasonStore = await admin.evaluate(() => ({
    season: JSON.parse(localStorage.getItem("kuroki.season") || "null"),
    year: JSON.parse(localStorage.getItem("kuroki.year") || "null"),
    preview: document.querySelector("[data-season-preview]")?.textContent.trim()
  }));
  if (seasonStore.season !== "autumn" || Number(seasonStore.year) !== 2027) problems.push("admin: season/year did not save");

  /* Hide Kyoto */
  await admin.locator('[data-view-link="pages"]').click();
  await admin.fill("[data-page-search]", "Kyoto");
  await admin.waitForTimeout(200);
  const kyotoRow = admin.locator(".admin-row").filter({ hasText: "dest-kyoto.html" }).first();
  if (await kyotoRow.count()) {
    await kyotoRow.locator('input[type="checkbox"]').uncheck();
    await admin.waitForTimeout(200);
    const hidden = await admin.evaluate(() => JSON.parse(localStorage.getItem("kuroki.pages.hidden") || "[]"));
    if (!hidden.includes("dest-kyoto.html")) problems.push("admin: hiding Kyoto did not persist");
  } else {
    problems.push("admin: Kyoto row not found");
  }

  /* Custom page */
  await admin.fill("[data-page-search]", "");
  await admin.locator("[data-page-new]").click();
  await admin.waitForSelector("[data-page-dialog][open]");
  await admin.fill('[data-page-form] [name="title"]', "QA studio note");
  await admin.fill('[data-page-form] [name="slug"]', "qa-studio-note");
  await admin.selectOption('[data-page-form] [name="section"]', "Studio");
  await admin.selectOption('[data-page-form] [name="status"]', "published");
  await admin.fill('[data-page-form] [name="summary"]', "A page created by the verification pass.");
  await admin.fill('[data-page-form] [name="body"]', "## A quiet test\n\nThis page proves that the custom page shell reads admin state.\n\n> Created by the QA script.");
  await admin.locator("[data-page-form] [data-page-submit]").click();
  await admin.waitForTimeout(350);
  const custom = await admin.evaluate(() => JSON.parse(localStorage.getItem("kuroki.pages.custom") || "[]"));
  if (!custom.some((p) => p.slug === "qa-studio-note")) problems.push("admin: custom page was not saved");

  await admin.goto(base + "custom.html?slug=qa-studio-note", { waitUntil: "domcontentloaded" });
  await admin.waitForTimeout(300);
  const customPage = await admin.evaluate(() => ({
    h1: document.querySelector("h1")?.innerText.trim(),
    body: document.querySelector("main")?.innerText || ""
  }));
  if (!customPage.h1?.includes("QA studio note")) problems.push("custom page: title did not render");
  if (!customPage.body.includes("custom page shell reads admin state")) problems.push("custom page: body did not render");
  await admin.screenshot({ path: path.join(outDir, "final-custom-page.png"), fullPage: false });

  /* Review */
  await admin.goto(base + "admin.html", { waitUntil: "domcontentloaded" });
  await admin.waitForSelector("[data-admin-app]:not([hidden])");
  await admin.locator('[data-view-link="reviews"]').click();
  const reviewForm = admin.locator("[data-review-form]");
  await reviewForm.locator('[name="name"]').fill("QA Traveller");
  await reviewForm.locator('[name="city"]').fill("Test City");
  await reviewForm.locator('[name="rating"]').selectOption("5");
  await reviewForm.locator('[name="quote"]').fill("The verification pass left this note behind.");
  await reviewForm.locator('button[type="submit"]').click();
  await admin.waitForTimeout(250);
  const reviews = await admin.evaluate(() => JSON.parse(localStorage.getItem("kuroki.reviews") || "[]"));
  if (!reviews.some((r) => r.name === "QA Traveller")) problems.push("admin: review was not saved");

  /* Settings: announcement + maintenance */
  await admin.locator('[data-view-link="settings"]').click();
  await admin.locator('[data-setting-announcement-on]').check();
  await admin.fill('[data-settings-form] [name="announcement"]', "QA announcement: the studio is testing the notice strip.");
  await admin.locator('[data-settings-form] button[type="submit"]').click();
  await admin.waitForTimeout(250);
  await admin.goto(base + "index.html", { waitUntil: "domcontentloaded" });
  await admin.waitForTimeout(400);
  const onHome = await admin.evaluate(() => ({
    season: document.documentElement.getAttribute("data-season"),
    notice: document.querySelector(".site-notice")?.innerText.trim(),
    customFooter: document.querySelector(".site-footer__custom")?.innerText || "",
    review: document.querySelector("[data-reviews-grid]")?.innerText || ""
  }));
  if (onHome.season !== "autumn") problems.push("home from admin: season override did not apply");
  if (!onHome.notice?.includes("QA announcement")) problems.push("home from admin: announcement did not appear");
  if (!onHome.customFooter.toLowerCase().includes("qa studio note")) problems.push("home from admin: custom page missing from footer");
  if (!onHome.review.includes("QA Traveller")) problems.push("home from admin: new review missing");
  await admin.screenshot({ path: path.join(outDir, "final-home-admin-state.png"), fullPage: false });

  await admin.goto(base + "region-kansai.html", { waitUntil: "domcontentloaded" });
  await admin.waitForTimeout(250);
  const hiddenKyoto = await admin.evaluate(() => {
    const links = Array.from(document.querySelectorAll('a[href="dest-kyoto.html"]'));
    return { count: links.length, hidden: links.filter((a) => a.hidden).length };
  });
  if (!hiddenKyoto.count) problems.push("region from admin: no Kyoto links to test hidden state");
  else if (hiddenKyoto.hidden !== hiddenKyoto.count) problems.push("region from admin: hidden Kyoto links still visible");

  await admin.goto(base + "admin.html", { waitUntil: "domcontentloaded" });
  await admin.waitForSelector("[data-admin-app]:not([hidden])");
  await admin.locator('[data-view-link="settings"]').click();
  await admin.locator('[data-setting-maintenance]').check();
  await admin.locator('[data-settings-form] button[type="submit"]').click();
  await admin.waitForTimeout(250);
  await admin.goto(base + "index.html", { waitUntil: "domcontentloaded" });
  await admin.waitForTimeout(300);
  const maintenance = await admin.evaluate(() => ({
    overlay: !!document.querySelector(".site-maintenance"),
    locked: document.body.classList.contains("is-locked")
  }));
  if (!maintenance.overlay) problems.push("settings: maintenance overlay did not appear");
  if (!maintenance.locked) problems.push("settings: maintenance overlay did not lock the page");

  /* Admin remains accessible during maintenance; reset everything */
  await admin.goto(base + "admin.html", { waitUntil: "domcontentloaded" });
  await admin.waitForSelector("[data-admin-app]:not([hidden])");
  await admin.locator('[data-view-link="data"]').click();
  await admin.locator("[data-reset]").click();
  await admin.waitForSelector("[data-confirm-dialog][open]");
  await admin.locator("[data-confirm-action]").click();
  await admin.waitForTimeout(400);
  const cleared = await admin.evaluate(() => ({
    custom: localStorage.getItem("kuroki.pages.custom"),
    season: localStorage.getItem("kuroki.season"),
    maintenance: localStorage.getItem("kuroki.settings")
  }));

  results.admin = {
    login,
    seasonStore,
    customPage,
    customCount: custom.length,
    reviews: reviews.length,
    onHome,
    maintenance,
    cleared
  };
  console.log("Admin", JSON.stringify(results.admin, null, 2));
  await admin.screenshot({ path: path.join(outDir, "final-admin-data.png"), fullPage: false });
} catch (error) {
  problems.push("admin flow: " + error.message.split("\n")[0]);
}
await adminContext.close();

await context.close();
await browser.close();
server.close();

const report = {
  when: new Date().toISOString(),
  pagesChecked: publicFiles.length,
  guidesChecked: guideOk,
  problems,
  results
};
fs.writeFileSync(path.join(outDir, "report.json"), JSON.stringify(report, null, 2), "utf8");
console.log("\n=========================");
console.log(`Pages: ${publicFiles.length} · Guides: ${guideOk}/${guides.length} · Problems: ${problems.length}`);
if (problems.length) console.log(problems.join("\n"));
console.log("Report: tools/qa/report.json");
process.exitCode = problems.length ? 1 : 0;
