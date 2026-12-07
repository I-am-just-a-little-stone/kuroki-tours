import { chromium } from "playwright";
const b = await chromium.launch();
const p = await b.newPage();
p.on("console", m => console.log("CONSOLE", m.type(), m.text().slice(0,200)));
p.on("pageerror", e => console.log("PAGEERROR", e.message));
p.on("response", r => { if (r.url().includes("leaflet")) console.log("RESP", r.status(), r.url()); });
await p.goto("file:///C:/Main%20file%20docx/New%20folder%20(2)/kuroki-tours/site/index.html", { waitUntil: "load" });
console.log(await p.evaluate(() => ({
  Lstr: String(window.L).slice(0,300),
  leafletType: typeof window.leaflet,
  leafletKeys: window.leaflet ? Object.keys(window.leaflet).slice(0,10) : null,
  leafletMap: window.leaflet ? typeof window.leaflet.map : null,
  scripts: Array.from(document.scripts).map(s => s.src.split("/").pop() || "(inline)")
})));
await b.close();
