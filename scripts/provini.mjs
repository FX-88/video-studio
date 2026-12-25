// Cattura alcuni fotogrammi di una scena con il browser di explainer-video.
// Uso: node provini.mjs <motore> <scena.html> <formato> <cartella> <t1,t2,...>
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const [motore, scena, formato, cartella, tempi] = process.argv.slice(2);
const importa = (f) => import(pathToFileURL(path.join(motore, "core/render", f)));
const { startStaticServer } = await importa("server.mjs");
const { launchHeadlessBrowser, resolveTargetUrl } = await importa("browser.mjs");

const r = resolveTargetUrl(scena, "", motore);
const server = await startStaticServer({ rootDir: motore, extraMount: r.extraMount });
const browser = await launchHeadlessBrowser();
try {
  const [width, height] = formato === "9:16" ? [1080, 1920] : [1920, 1080];
  const page = await browser.newPage({ viewport: { width, height } });
  const errori = [];
  page.on("pageerror", (e) => errori.push(e.message));
  await page.goto(`${server.baseUrl}${r.urlPath}?aspect=${encodeURIComponent(formato)}&capture=1`, { waitUntil: "networkidle" });
  await page.waitForFunction(() => window.READY === true, null, { timeout: 15000 }).catch(() => {
    throw new Error(`la scena non si è avviata: ${errori.join("; ") || "manca window.READY"}`);
  });
  for (const [i, t] of tempi.split(",").entries()) {
    await page.evaluate((s) => window.seekTo(s), Number(t));
    fs.writeFileSync(path.join(cartella, `p-${String(i).padStart(3, "0")}.jpg`), await page.screenshot({ type: "jpeg", quality: 88 }));
  }
  if (errori.length) throw new Error(errori.join("; "));
} catch (e) {
  console.error(e.message);
  process.exitCode = 1;
} finally {
  await browser.close();
  await server.close();
}
