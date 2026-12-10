import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const here = path.dirname(fileURLToPath(import.meta.url));
const outDir = path.resolve(here, "..", "mockups", "raw");
fs.mkdirSync(outDir, { recursive: true });

const base = process.env.MOCKUP_BASE_URL || "https://i-am-just-a-little-stone.github.io/kuroki-tours/";
const jobs = [
  { name: "home-desktop", page: "", width: 1440, height: 1000, scale: 2 },
  { name: "home-mobile", page: "", width: 390, height: 844, scale: 3, mobile: true },
  { name: "destinations-desktop", page: "destinations.html", width: 1440, height: 1000, scale: 2 },
  { name: "guide-kyoto-mobile", page: "dest-kyoto.html", width: 390, height: 844, scale: 3, mobile: true },
  { name: "map-desktop", page: "mapa.html", width: 1440, height: 1000, scale: 2 },
  { name: "packages-desktop", page: "pacotes.html", width: 1440, height: 1000, scale: 2 },
  { name: "package-imersao-mobile", page: "pacote-imersao.html", width: 390, height: 844, scale: 3, mobile: true },
  { name: "seasonal-tablet", page: "seasonal.html", width: 834, height: 1112, scale: 2, mobile: true },
  { name: "admin-desktop", page: "admin.html", width: 1440, height: 1000, scale: 2, admin: true },
  { name: "journal-mobile", page: "journal.html", width: 390, height: 844, scale: 3, mobile: true },
  { name: "contacto-desktop", page: "contacto.html", width: 1440, height: 1000, scale: 2 },
  { name: "guide-kyoto-desktop", page: "dest-kyoto.html", width: 1440, height: 1000, scale: 2 }
];

const browser = await chromium.launch({ args: ["--disable-gpu"] });

for (const job of jobs) {
  const context = await browser.newContext({
    viewport: { width: job.width, height: job.height },
    deviceScaleFactor: job.scale,
    isMobile: Boolean(job.mobile),
    hasTouch: Boolean(job.mobile),
    reducedMotion: "reduce",
    locale: "en-GB"
  });
  const page = await context.newPage();
  await page.goto(base + job.page, { waitUntil: "domcontentloaded", timeout: 60000 });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(1200);

  if (job.admin) {
    await page.fill('[data-login-form] [name="password"]', "kuroki");
    await page.click('[data-login-form] button[type="submit"]');
    await page.waitForSelector("[data-admin-app]:not([hidden])", { timeout: 15000 });
    await page.waitForTimeout(900);
  }

  await page.evaluate(async () => {
    const pending = Array.from(document.images)
      .filter((img) => !img.complete)
      .map((img) => new Promise((resolve) => {
        img.addEventListener("load", resolve, { once: true });
        img.addEventListener("error", resolve, { once: true });
        setTimeout(resolve, 5000);
      }));
    await Promise.all(pending);
  });
  await page.addStyleTag({
    content: "*,*::before,*::after{animation:none!important;transition:none!important;}"
  });
  await page.waitForTimeout(500);

  const file = path.join(outDir, `${job.name}.png`);
  await page.screenshot({
    path: file,
    fullPage: false,
    animations: "disabled",
    caret: "hide",
    timeout: 120000
  });
  const size = fs.statSync(file).size;
  console.log(`${job.name} ${job.width}x${job.height}@${job.scale} ${(size / 1024 / 1024).toFixed(2)} MB`);
  await context.close();
}

await browser.close();
