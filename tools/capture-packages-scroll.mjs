import { chromium } from "playwright";

const base = process.env.MOCKUP_BASE_URL || "https://i-am-just-a-little-stone.github.io/kuroki-tours/";
const browser = await chromium.launch({ args: ["--disable-gpu"] });
for (const y of [1100, 1500]) {
  const page = await browser.newPage({
    viewport: { width: 1440, height: 1000 },
    deviceScaleFactor: 2,
    reducedMotion: "reduce",
    locale: "en-GB"
  });
  await page.goto(base + "pacotes.html", {
    waitUntil: "domcontentloaded",
    timeout: 60000
  });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(1000);
  await page.evaluate((scroll) => window.scrollTo(0, scroll), y);
  await page.addStyleTag({
    content: "*,*::before,*::after{animation:none!important;transition:none!important;}"
  });
  await page.waitForTimeout(800);
  await page.screenshot({
    path: `mockups/raw/packages-desktop-scroll-${y}.png`,
    animations: "disabled",
    caret: "hide",
    timeout: 120000
  });
  console.log(`captured packages-desktop-scroll-${y}.png`);
  await page.close();
}
await browser.close();
